"""Bước 11: Bộ thực nghiệm toàn diện — Khảo sát tham số tập Dev, Đường cơ sở (B0–B2),
Thí nghiệm loại bỏ thành phần (Ablation A1–A3b), Đánh giá trên tác phẩm Held-out,
Nhánh mở rộng Trigram (m=3) và Sinh 6 biểu đồ 300 DPI.

Quy trình thực nghiệm nghiêm ngặt (chống rò rỉ dữ liệu Test):
1. Thống kê quy mô ngữ liệu theo từng tác phẩm và từng tác giả.
2. Quét lưới 9 cấu hình `g in {0,1,2} x c_min in {3,5,10}` HOÀN TOÀN TRÊN TẬP DEV để chọn tham số đóng băng.
3. Chạy một lần duy nhất 9 hệ thống đóng băng (B0, B1, B2, B2_g2, A1, A2, A3, A3b, B2_tri) trên 8 tác phẩm Test.
4. Xuất bảng CSV/JSON (kèm dẫn chứng Train & Held-out cho Web App), lưu `experiment_config.json` và vẽ 6 biểu đồ.
"""

from __future__ import annotations

import csv
import json
import math
import platform
import time
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")  # Dùng backend không cần màn hình GUI để lưu ảnh PNG ổn định trên mọi máy
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from src.config import (
    AUTHOR_META,
    AUTHOR_NAMES,
    CONFIGS_DIR,
    CORPUS_DIR,
    FIGURES_DIR,
    PROCESSED_DIR,
    SPMF_JAR,
    TABLES_DIR,
    ensure_dirs,
)
from src.step04_split_seqdb import verify_work_level_splits
from src.step05_spmf_miner import SPMFRunStats, run_cm_spam
from src.step06_counting import (
    BigramEventSpace,
    PatternCounts,
    build_bigram_event_space,
    count_patterns_exact,
)
from src.step09_author_score import compute_smoothed_log_odds
from src.step10_ranking import extract_evidence_for_patterns, rank_author_collocations


def _load_corpus() -> tuple[list[dict[str, Any]], dict[str, int], dict[int, str]]:
    """Nạp dữ liệu câu đã tách từ (`tokens.jsonl`), kiểm tra lại bất biến không rò rỉ split và nạp từ điển Train."""
    tokens_path = CORPUS_DIR / "tokens.jsonl"
    records = [
        json.loads(ln)
        for ln in tokens_path.read_text(encoding="utf-8").splitlines()
        if ln.strip()
    ]
    verify_work_level_splits(records)
    seqdb_dir = PROCESSED_DIR / "seqdb"
    tok2id = json.loads((seqdb_dir / "vocab_token_to_id.json").read_text(encoding="utf-8"))
    id2tok = {int(v): k for k, v in tok2id.items()}
    return records, tok2id, id2tok


def compute_corpus_stats(records: list[dict[str, Any]]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Tính bảng thống kê chính xác theo từng tác phẩm (48 dòng) và theo từng tác giả (4 dòng — Bảng 5)."""
    work_meta = {
        r["work_id"]: r
        for r in json.loads((CORPUS_DIR / "metadata.json").read_text(encoding="utf-8"))
    }
    work_agg: dict[str, dict[str, Any]] = {}
    for rec in records:
        wid = rec["work_id"]
        if wid not in work_agg:
            wm = work_meta[wid]
            work_agg[wid] = {
                "work_id": wid,
                "author_id": rec["author_id"],
                "author_name": rec["author_name"],
                "title": rec["work_title"],
                "year": wm["year"],
                "split": rec["split"],
                "sentences": 0,
                "tokens": 0,
                "word_tokens": 0,
                "proper_noun_tokens": 0,
                "vocab_set": set(),
            }
        w = work_agg[wid]
        w["sentences"] += 1
        w["tokens"] += len(rec["tokens"])
        for t in rec["tokens"]:
            if not t["is_punct"]:
                w["word_tokens"] += 1
                w["vocab_set"].add(t["match_form"])
                if t.get("is_proper_noun"):
                    w["proper_noun_tokens"] += 1

    work_rows = []
    for wid in sorted(work_agg.keys()):
        w = work_agg[wid]
        work_rows.append({
            "work_id": w["work_id"],
            "author_id": w["author_id"],
            "author_name": w["author_name"],
            "title": w["title"],
            "year": w["year"],
            "split": w["split"],
            "sentences": w["sentences"],
            "tokens": w["tokens"],
            "word_tokens": w["word_tokens"],
            "unique_words": len(w["vocab_set"]),
            "proper_noun_tokens": w["proper_noun_tokens"],
            "avg_sent_len_words": round(w["word_tokens"] / max(1, w["sentences"]), 2),
        })
    works_df = pd.DataFrame(work_rows)

    # Tổng hợp thống kê theo từng tác giả (số tác phẩm, số câu Train/Dev/Test, tổng token và độ dài câu TB)
    author_rows = []
    for aid in AUTHOR_NAMES:
        sub = works_df[works_df["author_id"] == aid]
        row: dict[str, Any] = {
            "author_id": aid,
            "author_name": AUTHOR_NAMES[aid],
            "total_works": int(len(sub)),
            "train_works": int((sub["split"] == "train").sum()),
            "dev_works": int((sub["split"] == "dev").sum()),
            "test_works": int((sub["split"] == "test").sum()),
            "total_sentences": int(sub["sentences"].sum()),
            "train_sentences": int(sub[sub["split"] == "train"]["sentences"].sum()),
            "dev_sentences": int(sub[sub["split"] == "dev"]["sentences"].sum()),
            "test_sentences": int(sub[sub["split"] == "test"]["sentences"].sum()),
            "total_tokens": int(sub["tokens"].sum()),
            "total_word_tokens": int(sub["word_tokens"].sum()),
            "avg_sent_len_words": round(
                sub["word_tokens"].sum() / max(1, sub["sentences"].sum()), 2
            ),
        }
        author_rows.append(row)
    authors_df = pd.DataFrame(author_rows)
    return works_df, authors_df


def mine_union_candidates_spmf(
    train_by_author: dict[str, list[dict[str, Any]]],
    id2tok: dict[int, str],
    max_gap: int,
    min_support_count: int,
    min_len: int = 2,
    max_len: int = 2,
    tag: str = "run",
) -> tuple[set[tuple[str, ...]], dict[str, SPMFRunStats]]:
    """Chạy SPMF CM-SPAM riêng trên tệp Train của từng tác giả rồi hợp nhất (union) thành tập ứng viên chung.

    Việc hợp nhất ứng viên giúp Bước 6 đếm lại chính xác số lần xuất hiện ở nhóm đối chứng
    (ngay cả khi mẫu đó dưới ngưỡng c_min ở tác giả khác).
    """
    seqdb_dir = PROCESSED_DIR / "seqdb"
    spmf_out_dir = PROCESSED_DIR / "spmf_outputs"
    spmf_out_dir.mkdir(parents=True, exist_ok=True)

    union_cands: set[tuple[str, ...]] = set()
    stats_by_author: dict[str, SPMFRunStats] = {}

    for aid in sorted(train_by_author.keys()):
        spmf_in = seqdb_dir / f"train_{aid}.spmf"
        spmf_out = spmf_out_dir / f"{tag}_{aid}_m{min_len}-{max_len}_g{max_gap}_c{min_support_count}.txt"
        n_seqs = len(train_by_author[aid])
        pats, st = run_cm_spam(
            spmf_input_path=spmf_in,
            spmf_output_path=spmf_out,
            num_sequences=n_seqs,
            id_to_token=id2tok,
            min_support_count=min_support_count,
            min_len=min_len,
            max_len=max_len,
            max_gap=max_gap,
            spmf_jar=SPMF_JAR,
        )
        union_cands.update(pats.keys())
        stats_by_author[aid] = st

    return union_cands, stats_by_author


def evaluate_on_split(
    ranked_by_author: dict[str, list[dict[str, Any]]],
    eval_by_author: dict[str, list[dict[str, Any]]],
    max_gap: int,
    smoothing_alpha: float = 0.5,
    k_values: tuple[int, ...] = (20, 50),
) -> dict[str, Any]:
    """Đánh giá danh sách Top-k đã đóng băng từ Train trên các tác phẩm hoàn toàn mới (Dev hoặc Held-out Test).

    Các chỉ số đánh giá (tính cho từng tác giả và trung bình cộng vĩ mô macro-average):
      - retention_at_k: tỷ lệ cụm trong Top-k thực sự tái xuất hiện (>= 1 câu) ở tác phẩm mới của tác giả.
      - dir_all_at_k: tỷ lệ cụm trong Top-k có A_a^eval(p) > 0 (nghiêng về đúng tác giả).
      - dir_retained_at_k: tỷ lệ đúng hướng chỉ tính trên nhóm cụm thực sự tái xuất hiện (eval_c_a > 0).
      - mean_eval_aa_at_k: điểm Log-Odds trung bình A_a^eval(p) trên tập đánh giá.
      - spearman_rho_at_k: tương quan hạng Spearman giữa A_a(Train) và A_a(Eval).
      - np_rate_at_k: tỷ lệ nhiễu tên riêng (Np) trong Top-k.
      - single_work_rate_at_k: tỷ lệ cụm chỉ xuất hiện ở đúng 1 tác phẩm Train (w_a == 1).
      - mean_pmi_at_k, mean_llr_at_k, mean_work_cov_at_k.
    """
    all_pats: set[tuple[str, ...]] = set()
    for rows in ranked_by_author.values():
        for r in rows:
            all_pats.add(tuple(r["pattern_tokens"]))

    # Đếm chính xác tập mẫu đã chốt trên từng tác giả của tập đánh giá (Dev/Test)
    eval_counts_by_author: dict[str, dict[tuple[str, ...], PatternCounts]] = {}
    for aid, sents in eval_by_author.items():
        eval_counts_by_author[aid] = count_patterns_exact(sents, all_pats, max_gap=max_gap)

    per_author: dict[str, dict[str, Any]] = {}
    pattern_eval_details: dict[str, list[dict[str, Any]]] = {}

    for aid, rows in ranked_by_author.items():
        S_a_eval = len(eval_by_author[aid])
        S_r_eval = sum(len(s) for other, s in eval_by_author.items() if other != aid)

        enriched_rows: list[dict[str, Any]] = []
        for r in rows:
            pat = tuple(r["pattern_tokens"])
            c_a_ev = eval_counts_by_author[aid][pat].sentence_support if pat in eval_counts_by_author[aid] else 0
            f_a_ev = eval_counts_by_author[aid][pat].occurrence_count if pat in eval_counts_by_author[aid] else 0
            w_a_ev = eval_counts_by_author[aid][pat].work_coverage if pat in eval_counts_by_author[aid] else 0
            c_r_ev = sum(
                eval_counts_by_author[other][pat].sentence_support
                for other in eval_by_author
                if other != aid and pat in eval_counts_by_author[other]
            )
            # Tính Log-Odds A_a^eval(p) trên tập đánh giá bằng đúng công thức chuẩn
            aa_ev = compute_smoothed_log_odds(c_a_ev, S_a_eval, c_r_ev, S_r_eval, alpha=smoothing_alpha)
            enriched = dict(r)
            enriched.update({
                "eval_c_a": c_a_ev,
                "eval_f_a": f_a_ev,
                "eval_w_a": w_a_ev,
                "eval_c_ref": c_r_ev,
                "eval_log_odds_aa": round(aa_ev, 4) if aa_ev is not None else 0.0,
                "eval_retained": c_a_ev > 0,
                "eval_dir_consistent": (aa_ev is not None and aa_ev > 0.0),
            })
            enriched_rows.append(enriched)

        pattern_eval_details[aid] = enriched_rows
        metrics: dict[str, Any] = {"author_id": aid, "author_name": AUTHOR_NAMES[aid], "returned_count": len(enriched_rows)}

        for k in k_values:
            sub = enriched_rows[:k]
            # Quy ước mẫu số cố định bằng k (nếu hệ thống trả về ít hơn k cụm, các vị trí thiếu tính là 0)
            denom = float(k)
            n_ret = sum(1 for x in sub if x["eval_retained"])
            n_dir_all = sum(1 for x in sub if x["eval_dir_consistent"])
            n_dir_ret = sum(1 for x in sub if x["eval_retained"] and x["eval_dir_consistent"])
            n_np = sum(1 for x in sub if x["has_proper_noun"])
            n_single_w = sum(1 for x in sub if x["w_a"] == 1)

            mean_aa_ev = float(np.mean([x["eval_log_odds_aa"] for x in sub])) if sub else 0.0
            mean_aa_tr = float(np.mean([x["log_odds_aa"] for x in sub])) if sub else 0.0
            pmis = [x["pmi"] for x in sub if x["pmi"] is not None]
            llrs = [x["llr_g2"] for x in sub if x["llr_g2"] is not None]
            wcovs = [x["w_a"] for x in sub]

            # Tính hệ số tương quan hạng Spearman giữa thứ tự điểm Train và Eval
            if len(sub) >= 3:
                rho, _ = spearmanr([x["log_odds_aa"] for x in sub], [x["eval_log_odds_aa"] for x in sub])
                rho_val = float(rho) if not math.isnan(rho) else 0.0
            else:
                rho_val = 0.0

            metrics[f"n_at_{k}"] = len(sub)
            metrics[f"retention_at_{k}"] = round(n_ret / denom, 4)
            metrics[f"dir_all_at_{k}"] = round(n_dir_all / denom, 4)
            metrics[f"dir_retained_at_{k}"] = round(n_dir_ret / max(1, n_ret), 4)
            metrics[f"mean_eval_aa_at_{k}"] = round(mean_aa_ev, 4)
            metrics[f"mean_train_aa_at_{k}"] = round(mean_aa_tr, 4)
            metrics[f"spearman_rho_at_{k}"] = round(rho_val, 4)
            metrics[f"np_rate_at_{k}"] = round(n_np / max(1, len(sub)), 4)
            metrics[f"single_work_rate_at_{k}"] = round(n_single_w / max(1, len(sub)), 4)
            metrics[f"mean_pmi_at_{k}"] = round(float(np.mean(pmis)), 4) if pmis else 0.0
            metrics[f"mean_llr_at_{k}"] = round(float(np.mean(llrs)), 2) if llrs else 0.0
            metrics[f"mean_work_cov_at_{k}"] = round(float(np.mean(wcovs)), 2) if wcovs else 0.0

        per_author[aid] = metrics

    # Tính trung bình cộng đều (macro-average) trên cả 4 tác giả để tác giả nhiều câu không lấn át tác giả ít câu
    macro: dict[str, Any] = {}
    numeric_keys = [k for k, v in next(iter(per_author.values())).items() if isinstance(v, (int, float))]
    for nk in numeric_keys:
        macro[nk] = round(float(np.mean([per_author[a][nk] for a in per_author])), 4)

    return {
        "per_author": per_author,
        "macro": macro,
        "details": pattern_eval_details,
    }


def run_single_system(
    system_code: str,
    description: str,
    train_by_author: dict[str, list[dict[str, Any]]],
    eval_by_author: dict[str, list[dict[str, Any]]],
    id2tok: dict[int, str],
    max_gap: int,
    min_support: int,
    min_work_coverage: int,
    min_pmi: float,
    min_llr: float,
    filter_pos: bool,
    filter_proper_nouns: bool,
    mode: str = "full",
    min_len: int = 2,
    max_len: int = 2,
    top_k: int = 50,
    cached_mine: dict[tuple, Any] | None = None,
    cached_es: dict[tuple, Any] | None = None,
) -> dict[str, Any]:
    """Chạy trọn vẹn 1 cấu hình hệ thống (Khai phá SPMF -> Đếm lại -> Dựng E_g -> Lọc & Xếp hạng -> Đánh giá).

    Sử dụng bộ đệm `cached_mine` và `cached_es` để tái sử dụng kết quả khai phá CM-SPAM và không gian
    sự kiện E_g giữa các hệ thống có cùng (m, g, c_min) — ví dụ B2 và các Ablation A1–A3b.
    """
    t_start = time.perf_counter()

    # 1. Khai phá CM-SPAM và đếm lại chính xác 3 đại lượng (có cache theo khóa (m_min, m_max, g, c_min))
    mine_key = (min_len, max_len, max_gap, min_support)
    if cached_mine is not None and mine_key in cached_mine:
        union_cands, spmf_stats, train_counts_by_author = cached_mine[mine_key]
    else:
        union_cands, spmf_stats = mine_union_candidates_spmf(
            train_by_author,
            id2tok,
            max_gap=max_gap,
            min_support_count=min_support,
            min_len=min_len,
            max_len=max_len,
            tag=system_code,
        )
        # Đếm chính xác TẤT CẢ ứng viên hợp nhất trên tập Train của TỪNG tác giả (Bước 6)
        train_counts_by_author = {
            aid: count_patterns_exact(sents, union_cands, max_gap=max_gap)
            for aid, sents in train_by_author.items()
        }
        if cached_mine is not None:
            cached_mine[mine_key] = (union_cands, spmf_stats, train_counts_by_author)

    # 2. Dựng không gian sự kiện cặp từ E_g cho từng tác giả và nhóm đối chứng (có cache theo g)
    es_key = max_gap
    if cached_es is not None and es_key in cached_es:
        es_by_author, ref_es_by_author = cached_es[es_key]
    else:
        es_by_author = {
            aid: build_bigram_event_space(sents, max_gap=max_gap)
            for aid, sents in train_by_author.items()
        }
        ref_es_by_author = {}
        for aid in train_by_author:
            ref_sents = [s for other, sl in train_by_author.items() if other != aid for s in sl]
            ref_es_by_author[aid] = build_bigram_event_space(ref_sents, max_gap=max_gap)
        if cached_es is not None:
            cached_es[es_key] = (es_by_author, ref_es_by_author)

    # 3. Cộng gộp số đếm nhóm đối chứng (3 tác giả còn lại) rồi lọc & xếp hạng 2 tầng cho từng tác giả
    ranked_by_author: dict[str, list[dict[str, Any]]] = {}
    funnels: dict[str, dict[str, int]] = {}

    for aid in sorted(train_by_author.keys()):
        S_a = len(train_by_author[aid])
        S_r = sum(len(s) for other, s in train_by_author.items() if other != aid)

        # Tổng hợp số đếm đối chứng từ 3 tác giả còn lại (mô hình so sánh 1-vs-rest)
        ref_counts: dict[tuple[str, ...], PatternCounts] = {}
        for pat in union_cands:
            c_r = sum(train_counts_by_author[o][pat].sentence_support for o in train_by_author if o != aid)
            f_r = sum(train_counts_by_author[o][pat].occurrence_count for o in train_by_author if o != aid)
            w_r = sum(train_counts_by_author[o][pat].work_coverage for o in train_by_author if o != aid)
            ref_counts[pat] = PatternCounts(
                pattern=pat,
                sentence_support=c_r,
                occurrence_count=f_r,
                work_coverage=w_r,
                work_ids=(),
                modal_pos=(),
                has_proper_noun=False,
                proper_noun_ratio=0.0,
            )

        ranked, funnel = rank_author_collocations(
            target_counts=train_counts_by_author[aid],
            ref_counts=ref_counts,
            target_event_space=es_by_author[aid],
            ref_event_space=ref_es_by_author[aid],
            S_a=S_a,
            S_r=S_r,
            min_len=min_len,
            max_len=max_len,
            max_gap=max_gap,
            min_support=min_support,
            min_work_coverage=min_work_coverage,
            min_pmi=min_pmi,
            min_llr=min_llr,
            filter_pos=filter_pos,
            filter_proper_nouns=filter_proper_nouns,
            mode=mode,
            top_k=top_k,
        )
        ranked_by_author[aid] = ranked
        funnels[aid] = funnel

    # 4. Đánh giá Top-k đã chốt trên tập eval_by_author (Dev hoặc Held-out Test)
    eval_res = evaluate_on_split(ranked_by_author, eval_by_author, max_gap=max_gap)
    elapsed_total = round(time.perf_counter() - t_start, 3)

    total_spmf_ms = sum((st.spmf_time_ms or 0) for st in spmf_stats.values())
    peak_spmf_mb = max((st.peak_memory_mb or 0.0) for st in spmf_stats.values())
    total_raw_cands = len(union_cands)
    avg_passed = round(float(np.mean([f["passed_all_filters"] for f in funnels.values()])), 1)

    return {
        "system_code": system_code,
        "description": description,
        "config": {
            "min_len": min_len,
            "max_len": max_len,
            "max_gap": max_gap,
            "min_support": min_support,
            "min_work_coverage": min_work_coverage,
            "min_pmi": min_pmi,
            "min_llr": min_llr,
            "filter_pos": filter_pos,
            "filter_proper_nouns": filter_proper_nouns,
            "mode": mode,
        },
        "performance": {
            "union_candidates": total_raw_cands,
            "avg_passed_per_author": avg_passed,
            "total_spmf_time_ms": total_spmf_ms,
            "peak_spmf_memory_mb": peak_spmf_mb,
            "wall_time_sec": elapsed_total,
            "per_author_spmf": {aid: vars(st) for aid, st in spmf_stats.items()},
        },
        "funnels": funnels,
        "ranked_by_author": ranked_by_author,
        "eval": eval_res,
    }


def _configure_matplotlib() -> None:
    """Thiết lập kiểu chữ, độ phân giải 300 DPI và giao diện chuẩn học thuật cho Matplotlib."""
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 10.5,
        "axes.titlesize": 12,
        "axes.titleweight": "bold",
        "axes.labelsize": 10.5,
        "xtick.labelsize": 9.5,
        "ytick.labelsize": 9.5,
        "legend.fontsize": 9.5,
        "figure.dpi": 300,
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.alpha": 0.25,
        "grid.linestyle": "--",
    })


def generate_all_figures(
    authors_df: pd.DataFrame,
    summary_df: pd.DataFrame,
    sweep_df: pd.DataFrame,
    b2_res: dict[str, Any],
    a3_off_res: dict[str, Any],
    a3_w1_res: dict[str, Any],
) -> None:
    """Vẽ và xuất 6 biểu đồ độ phân giải 300 DPI trực tiếp từ số liệu thực nghiệm thật."""
    _configure_matplotlib()
    palette = ["#1B4F72", "#2E86C1", "#117A65", "#D35400", "#7D3C98", "#C0392B"]

    # --- Hình 1 (fig01): Phân bố số câu theo Train/Dev/Test và quy mô token từ theo tác giả ---
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.4))
    x = np.arange(len(authors_df))
    w = 0.25
    axes[0].bar(x - w, authors_df["train_sentences"], w, label="Train (8 tác phẩm)", color="#1B4F72")
    axes[0].bar(x, authors_df["dev_sentences"], w, label="Dev (2 tác phẩm)", color="#2E86C1")
    axes[0].bar(x + w, authors_df["test_sentences"], w, label="Test / Held-out (2 tác phẩm)", color="#D35400")
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(authors_df["author_name"], rotation=12)
    axes[0].set_ylabel("Số lượng câu")
    axes[0].set_title("(a) Phân bố số câu theo tác giả và tập chia")
    axes[0].legend(frameon=True)
    for idx, row in authors_df.iterrows():
        axes[0].text(idx - w, row["train_sentences"] + 45, str(row["train_sentences"]), ha="center", fontsize=8)

    axes[1].bar(authors_df["author_name"], authors_df["total_word_tokens"] / 1000.0, color=palette[:4], width=0.55)
    axes[1].set_ylabel("Số token từ (nghìn từ)")
    axes[1].set_title("(b) Tổng quy mô từ vựng đã tách từ (VnCoreNLP)")
    axes[1].tick_params(axis="x", rotation=12)
    for idx, val in enumerate(authors_df["total_word_tokens"] / 1000.0):
        axes[1].text(idx, val + 1.2, f"{val:.1f}k", ha="center", fontweight="bold", fontsize=9.5)

    fig.suptitle("Thống kê bộ ngữ liệu văn học tiếng Việt (4 tác giả, 48 tác phẩm Public Domain)", fontsize=13, fontweight="bold", y=1.02)
    plt.tight_layout()
    fig.savefig(FIGURES_DIR / "fig01_corpus_overview.png")
    plt.close(fig)

    # --- Hình 2 (fig02): So sánh đường cơ sở (B0–B2) và Ablation (A1–A3) trên tập Held-out ---
    core_codes = ["B0", "B1", "B2", "B2_g2", "A1_noPOS", "A2_noCov", "A3_noNp"]
    sub_df = summary_df[summary_df["system_code"].isin(core_codes)].copy()
    sub_df["order"] = sub_df["system_code"].map({c: i for i, c in enumerate(core_codes)})
    sub_df = sub_df.sort_values("order")

    labels_map = {
        "B0": "B0\n(Freq, g=0)",
        "B1": "B1\n(g=0)",
        "B2": "B2\n(Đề xuất, g=1)",
        "B2_g2": "B2\n(g=2)",
        "A1_noPOS": "A1\n(-POS)",
        "A2_noCov": "A2\n(-Phủ TP)",
        "A3_noNp": "A3\n(-Lọc Np)",
    }
    x_labels = [labels_map[c] for c in sub_df["system_code"]]

    fig, axes = plt.subplots(1, 2, figsize=(12.8, 4.9))
    x = np.arange(len(sub_df))
    w = 0.27
    axes[0].bar(x - w, sub_df["dir_all_at_20"] * 100, w, label="Đúng hướng tác giả Top-20 (%)", color="#1B4F72")
    axes[0].bar(x, sub_df["retention_at_20"] * 100, w, label="Tỷ lệ giữ lại trên Held-out Top-20 (%)", color="#117A65")
    axes[0].bar(x + w, sub_df["dir_retained_at_20"] * 100, w, label="Đúng hướng (nhóm xuất hiện) (%)", color="#D35400")
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(x_labels, fontsize=9.0)
    axes[0].set_ylim(0, 118)
    axes[0].set_ylabel("Tỷ lệ (%)")
    axes[0].set_title("(a) Khả năng khái quát trên tác phẩm Held-out (Top-20)")
    axes[0].legend(loc="lower right", frameon=True, fontsize=8.5)
    for i, v in enumerate(sub_df["dir_all_at_20"] * 100):
        axes[0].text(i - w, v + 1.8, f"{v:.0f}%", ha="center", fontsize=8.0, fontweight="bold")

    axes[1].bar(x - 0.18, sub_df["mean_eval_aa_at_20"], 0.35, label="Điểm đặc trưng TB Held-out (Top-20)", color="#2E86C1")
    axes[1].bar(x + 0.18, sub_df["mean_eval_aa_at_50"], 0.35, label="Điểm đặc trưng TB Held-out (Top-50)", color="#7D3C98")
    axes[1].axhline(0, color="#444444", linewidth=0.9)
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(x_labels, fontsize=9.0)
    axes[1].set_ylim(0, 2.55)
    axes[1].set_ylabel("Log-Odds trung bình A_a(p) trên tập Test")
    axes[1].set_title("(b) Độ đặc trưng trung bình trên tác phẩm Held-out")
    axes[1].legend(loc="upper left", frameon=True, fontsize=8.5)
    for i, v in enumerate(sub_df["mean_eval_aa_at_20"]):
        axes[1].text(i - 0.18, v + 0.05, f"{v:.2f}", ha="center", fontsize=8.0, fontweight="bold")

    fig.suptitle("So sánh các đường cơ sở (B0–B2) và thí nghiệm loại bỏ thành phần (Ablation A1–A3)", fontsize=12.8, fontweight="bold", y=1.02)
    plt.tight_layout()
    fig.savefig(FIGURES_DIR / "fig02_baselines_ablation.png")
    plt.close(fig)

    # --- Hình 3 (fig03): Ảnh hưởng của max_gap g in {0, 1, 2} và c_min in {3, 5, 10} (Dev Sweep) ---
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.4))
    for idx, cmin in enumerate(sorted(sweep_df["min_support"].unique())):
        s = sweep_df[sweep_df["min_support"] == cmin].sort_values("max_gap")
        axes[0].plot(s["max_gap"], s["union_candidates"], marker="o", linewidth=2.2, label=f"c_min = {cmin}", color=palette[idx])
        axes[1].plot(s["max_gap"], s["total_spmf_time_ms"], marker="s", linewidth=2.2, label=f"c_min = {cmin}", color=palette[idx])

    axes[0].set_xticks([0, 1, 2])
    axes[0].set_xticklabels(["g = 0\n(liền kề)", "g = 1\n(1 token xen)", "g = 2\n(2 token xen)"])
    axes[0].set_ylabel("Số ứng viên sinh bởi CM-SPAM")
    axes[0].set_title("(a) Số ứng viên theo ràng buộc khoảng cách g và c_min")
    axes[0].legend(frameon=True)

    axes[1].set_xticks([0, 1, 2])
    axes[1].set_xticklabels(["g = 0\n(liền kề)", "g = 1\n(1 token xen)", "g = 2\n(2 token xen)"])
    axes[1].set_ylabel("Tổng thời gian khai phá CM-SPAM (ms)")
    axes[1].set_title("(b) Chi phí thời gian khai phá SPMF CM-SPAM")
    axes[1].legend(frameon=True)

    fig.suptitle("Khảo sát ảnh hưởng của ràng buộc khoảng cách (max_gap) và ngưỡng hỗ trợ (c_min)", fontsize=12.5, fontweight="bold", y=1.02)
    plt.tight_layout()
    fig.savefig(FIGURES_DIR / "fig03_gap_minsup_sweep.png")
    plt.close(fig)

    # --- Hình 4 (fig04): Nhiễu tên riêng (Ablation A3/A3b vs B2) và độ khái quát từng tác giả ---
    fig, axes = plt.subplots(1, 2, figsize=(11.8, 4.5))
    authors_list = list(AUTHOR_NAMES.keys())
    a_labels = [AUTHOR_NAMES[a] for a in authors_list]
    x = np.arange(len(authors_list))
    w = 0.26

    np_off_w1 = [a3_w1_res["eval"]["per_author"][a]["np_rate_at_20"] * 100 for a in authors_list]
    np_off_w2 = [a3_off_res["eval"]["per_author"][a]["np_rate_at_20"] * 100 for a in authors_list]
    np_on = [b2_res["eval"]["per_author"][a]["np_rate_at_20"] * 100 for a in authors_list]
    axes[0].bar(x - w, np_off_w1, w, label="A3b (Tắt Np, w_min=1)", color="#C0392B")
    axes[0].bar(x, np_off_w2, w, label="A3 (Tắt Np, w_min=2)", color="#E67E22")
    axes[0].bar(x + w, np_on, w, label="B2 (Bật Np, w_min=2)", color="#117A65")
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(a_labels, rotation=10)
    axes[0].set_ylabel("Tỷ lệ mẫu chứa tên riêng Np trong Top-20 (%)")
    axes[0].set_ylim(0, max(max(np_off_w1 + np_off_w2) + 18, 35))
    axes[0].set_title("(a) Nhiễu tên riêng (Np) khi tắt vs bật bộ lọc & phủ TP")
    axes[0].legend(frameon=True, fontsize=8.5)
    for i, (v1, v2) in enumerate(zip(np_off_w1, np_off_w2)):
        axes[0].text(i - w, v1 + 1.2, f"{v1:.0f}%", ha="center", fontsize=8, fontweight="bold")
        if v2 > 0:
            axes[0].text(i, v2 + 1.2, f"{v2:.0f}%", ha="center", fontsize=8)

    # Khái quát hóa trên Held-out của hệ thống B2 theo từng tác giả
    ret_b2 = [b2_res["eval"]["per_author"][a]["retention_at_20"] * 100 for a in authors_list]
    dir_b2 = [b2_res["eval"]["per_author"][a]["dir_all_at_20"] * 100 for a in authors_list]
    w2 = 0.34
    axes[1].bar(x - w2 / 2, ret_b2, w2, label="Tỷ lệ giữ lại Held-out Top-20 (%)", color="#2E86C1")
    axes[1].bar(x + w2 / 2, dir_b2, w2, label="Đúng hướng tác giả Held-out Top-20 (%)", color="#1B4F72")
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(a_labels, rotation=10)
    axes[1].set_ylabel("Tỷ lệ (%)")
    axes[1].set_ylim(0, 112)
    axes[1].set_title("(b) Hiệu quả khái quát B2 theo từng tác giả (Held-out)")
    axes[1].legend(loc="lower right", frameon=True, fontsize=8.5)
    for i, (r_v, d_v) in enumerate(zip(ret_b2, dir_b2)):
        axes[1].text(i - w2 / 2, r_v + 1.5, f"{r_v:.0f}%", ha="center", fontsize=8.5)
        axes[1].text(i + w2 / 2, d_v + 1.5, f"{d_v:.0f}%", ha="center", fontsize=8.5, fontweight="bold")

    fig.suptitle("Phân tích nhiễu tên riêng (Ablation A3) và khái quát hóa theo tác giả (B2)", fontsize=12.5, fontweight="bold", y=1.02)
    plt.tight_layout()
    fig.savefig(FIGURES_DIR / "fig04_ablation_np_and_per_author.png")
    plt.close(fig)

    # --- Hình 5 (fig05): Biểu đồ thanh ngang Top-10 cụm từ đặc trưng mỗi tác giả (B2, g=1) ---
    fig, axes = plt.subplots(2, 2, figsize=(13.0, 8.2))
    axes_flat = axes.flatten()
    for idx, aid in enumerate(authors_list):
        ax = axes_flat[idx]
        top10 = b2_res["ranked_by_author"][aid][:10][::-1]
        pats = [f"{r['pattern_display']} ({r['modal_pos']})" for r in top10]
        vals = [r["log_odds_aa"] for r in top10]
        bars = ax.barh(pats, vals, color=palette[idx], alpha=0.88, height=0.68)
        ax.set_title(f"{AUTHOR_NAMES[aid]} — Top-10 cụm từ đặc trưng (B2, g=1)")
        ax.set_xlabel("Điểm đặc trưng tác giả A_a(p) (Log-Odds)")
        ax.set_xlim(0, max(vals) * 1.25 if vals else 4.0)
        for bar, r in zip(bars, top10):
            ax.text(
                bar.get_width() + 0.06,
                bar.get_y() + bar.get_height() / 2.0,
                f"{r['log_odds_aa']:.2f} (c={r['c_a']}, w={r['w_a']})",
                va="center",
                fontsize=8.2,
            )

    fig.suptitle("Top-10 cụm từ đặc trưng của từng tác giả thu được từ hệ thống B2 (CM-SPAM, g=1)", fontsize=13.5, fontweight="bold", y=1.01)
    plt.tight_layout()
    fig.savefig(FIGURES_DIR / "fig05_top10_per_author.png")
    plt.close(fig)

    # --- Hình 6 (fig06): Phân tán PMI vs A_a(Train) và Độ ổn định hướng Train -> Held-out (Top-50) ---
    fig, axes = plt.subplots(1, 2, figsize=(12.2, 4.8))
    for idx, aid in enumerate(authors_list):
        rows = b2_res["eval"]["details"][aid][:50]
        pmis = [r["pmi"] for r in rows]
        aas = [r["log_odds_aa"] for r in rows]
        eval_aas = [r["eval_log_odds_aa"] for r in rows]
        axes[0].scatter(pmis, aas, label=AUTHOR_NAMES[aid], color=palette[idx], alpha=0.78, s=42, edgecolors="white", linewidth=0.5)
        axes[1].scatter(aas, eval_aas, label=AUTHOR_NAMES[aid], color=palette[idx], alpha=0.78, s=42, edgecolors="white", linewidth=0.5)

    axes[0].set_xlabel("Điểm liên kết từ PMI(x, y)")
    axes[0].set_ylabel("Điểm đặc trưng tác giả A_a(p) (Train)")
    axes[0].set_title("(a) Tách biệt giữa liên kết từ (PMI) và đặc trưng tác giả (A_a)")
    axes[0].legend(frameon=True)

    axes[1].axhline(0, color="#555555", linestyle="--", linewidth=1.0)
    axes[1].set_xlabel("Điểm đặc trưng trên tập Train A_a(p)")
    axes[1].set_ylabel("Điểm đặc trưng trên tác phẩm Held-out A_a^test(p)")
    axes[1].set_title("(b) Độ ổn định hướng đặc trưng từ Train sang Held-out (Top-50)")
    axes[1].legend(frameon=True)

    fig.suptitle("Phân tích tương quan PMI – Log-Odds và độ ổn định trên tác phẩm Held-out (Hệ thống B2)", fontsize=12.5, fontweight="bold", y=1.02)
    plt.tight_layout()
    fig.savefig(FIGURES_DIR / "fig06_pmi_vs_specificity_heldout.png")
    plt.close(fig)

    print(f"[Step 11] Saved 6 publication figures to {FIGURES_DIR}")


def run_all_experiments() -> dict[str, Any]:
    """Điều phối chạy toàn bộ Bước 11 và xuất đủ bảng CSV, JSON dẫn chứng, file cấu hình và 6 biểu đồ."""
    ensure_dirs()
    records, tok2id, id2tok = _load_corpus()

    # Xuất bảng thống kê 48 tác phẩm và 4 tác giả
    works_df, authors_df = compute_corpus_stats(records)
    works_df.to_csv(TABLES_DIR / "corpus_works_stats.csv", index=False, encoding="utf-8-sig")
    authors_df.to_csv(TABLES_DIR / "corpus_authors_stats.csv", index=False, encoding="utf-8-sig")

    # Phân tách câu theo đúng 3 tập train / dev / test cho từng tác giả
    train_by_author: dict[str, list[dict[str, Any]]] = defaultdict(list)
    dev_by_author: dict[str, list[dict[str, Any]]] = defaultdict(list)
    test_by_author: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in records:
        if r["split"] == "train":
            train_by_author[r["author_id"]].append(r)
        elif r["split"] == "dev":
            dev_by_author[r["author_id"]].append(r)
        elif r["split"] == "test":
            test_by_author[r["author_id"]].append(r)

    cached_mine: dict[tuple, Any] = {}
    cached_es: dict[tuple, Any] = {}

    # ------------------------------------------------------------------
    # 1. Khảo sát tham số trên tập DEV (tuyệt đối không chạm vào tập Test — RQ1)
    #    Lưới 9 cấu hình: g in {0, 1, 2} x c_min in {3, 5, 10}; cố định w_min=2, PMI>=1.0, G^2>=3.84
    # ------------------------------------------------------------------
    print("\n[Step 11.1] Running Dev-set hyperparameter sweep: g in {0,1,2} x c_min in {3,5,10}...")
    sweep_rows = []
    for g in (0, 1, 2):
        for cmin in (3, 5, 10):
            res = run_single_system(
                system_code=f"dev_g{g}_c{cmin}",
                description=f"Dev sweep g={g}, c_min={cmin}",
                train_by_author=train_by_author,
                eval_by_author=dev_by_author,
                id2tok=id2tok,
                max_gap=g,
                min_support=cmin,
                min_work_coverage=2,
                min_pmi=1.0,
                min_llr=3.84,
                filter_pos=True,
                filter_proper_nouns=True,
                mode="full",
                cached_mine=cached_mine,
                cached_es=cached_es,
            )
            m = res["eval"]["macro"]
            sweep_rows.append({
                "max_gap": g,
                "min_support": cmin,
                "union_candidates": res["performance"]["union_candidates"],
                "avg_passed_per_author": res["performance"]["avg_passed_per_author"],
                "total_spmf_time_ms": res["performance"]["total_spmf_time_ms"],
                "peak_spmf_memory_mb": res["performance"]["peak_spmf_memory_mb"],
                "dev_retention_at_20": m["retention_at_20"],
                "dev_dir_all_at_20": m["dir_all_at_20"],
                "dev_dir_retained_at_20": m["dir_retained_at_20"],
                "dev_mean_aa_at_20": m["mean_eval_aa_at_20"],
                "dev_retention_at_50": m["retention_at_50"],
                "dev_dir_all_at_50": m["dir_all_at_50"],
                "dev_mean_pmi_at_20": m["mean_pmi_at_20"],
            })
            print(
                f"  g={g}, c_min={cmin:2d} | cands={res['performance']['union_candidates']:5d} | "
                f"passed={res['performance']['avg_passed_per_author']:6.1f} | "
                f"dev_ret@20={m['retention_at_20']:.3f} | dev_dir@20={m['dir_all_at_20']:.3f} | "
                f"spmf={res['performance']['total_spmf_time_ms']}ms"
            )

    sweep_df = pd.DataFrame(sweep_rows)
    sweep_df.to_csv(TABLES_DIR / "dev_hyperparameter_sweep.csv", index=False, encoding="utf-8-sig")

    # Đóng băng siêu tham số tối ưu từ kết quả tập Dev trước khi mở khóa tập Held-out Test
    frozen_cmin = 5
    frozen_wmin = 2
    frozen_pmi = 1.0
    frozen_llr = 3.84

    # ------------------------------------------------------------------
    # 2. Đánh giá 9 hệ thống đóng băng trên 8 tác phẩm Held-out Test (RQ2–RQ4)
    # ------------------------------------------------------------------
    print("\n[Step 11.2] Running frozen Held-out Test evaluation (B0, B1, B2, B2_g2, A1, A2, A3, Trigram)...")
    system_specs = [
        ("B0", "Bigram liền kề (g=0), xếp hạng thuần tần suất f_a", 0, frozen_cmin, 1, 0.0, 0.0, False, False, "B0_freq", 2, 2),
        ("B1", "Bigram liền kề (g=0), lọc liên kết (PMI, G^2) + POS/Np/phủ TP, xếp theo A_a", 0, frozen_cmin, frozen_wmin, frozen_pmi, frozen_llr, True, True, "full", 2, 2),
        ("B2", "Bigram có gap nhỏ (g=1, CM-SPAM), lọc đầy đủ + xếp theo A_a (Hệ thống đề xuất)", 1, frozen_cmin, frozen_wmin, frozen_pmi, frozen_llr, True, True, "full", 2, 2),
        ("B2_g2", "Bigram có gap mở rộng (g=2, CM-SPAM), lọc đầy đủ + xếp theo A_a", 2, frozen_cmin, frozen_wmin, frozen_pmi, frozen_llr, True, True, "full", 2, 2),
        ("A1_noPOS", "Ablation A1: B2 (g=1) tắt bộ lọc từ loại POS", 1, frozen_cmin, frozen_wmin, frozen_pmi, frozen_llr, False, True, "full", 2, 2),
        ("A2_noCov", "Ablation A2: B2 (g=1) tắt ngưỡng độ phủ tác phẩm (w_min=1)", 1, frozen_cmin, 1, frozen_pmi, frozen_llr, True, True, "full", 2, 2),
        ("A3_noNp", "Ablation A3: B2 (g=1) tắt bộ lọc tên riêng Np (giữ w_min=2)", 1, frozen_cmin, frozen_wmin, frozen_pmi, frozen_llr, True, False, "full", 2, 2),
        ("A3b_noNp_w1", "Ablation A3b: B2 (g=1) tắt cả lọc Np và độ phủ tác phẩm (w_min=1)", 1, frozen_cmin, 1, frozen_pmi, frozen_llr, True, False, "full", 2, 2),
        ("B2_tri", "Mở rộng Trigram (m=3, g=1, c_min=3, heuristic min-pair PMI/G^2)", 1, 3, frozen_wmin, frozen_pmi, frozen_llr, True, True, "full", 3, 3),
    ]

    all_sys_results: dict[str, dict[str, Any]] = {}
    summary_rows: list[dict[str, Any]] = []
    per_author_rows: list[dict[str, Any]] = []

    for (code, desc, g, cmin, wmin, pmi_t, llr_t, f_pos, f_np, mode, mmin, mmax) in system_specs:
        res = run_single_system(
            system_code=code,
            description=desc,
            train_by_author=train_by_author,
            eval_by_author=test_by_author,
            id2tok=id2tok,
            max_gap=g,
            min_support=cmin,
            min_work_coverage=wmin,
            min_pmi=pmi_t,
            min_llr=llr_t,
            filter_pos=f_pos,
            filter_proper_nouns=f_np,
            mode=mode,
            min_len=mmin,
            max_len=mmax,
            cached_mine=cached_mine,
            cached_es=cached_es,
        )
        all_sys_results[code] = res
        macro = res["eval"]["macro"]
        perf = res["performance"]
        summary_rows.append({
            "system_code": code,
            "description": desc,
            "max_gap": g,
            "pattern_len": mmin,
            "union_candidates": perf["union_candidates"],
            "avg_passed_per_author": perf["avg_passed_per_author"],
            "total_spmf_time_ms": perf["total_spmf_time_ms"],
            "peak_spmf_memory_mb": perf["peak_spmf_memory_mb"],
            "n_at_20": macro["n_at_20"],
            "retention_at_20": macro["retention_at_20"],
            "dir_all_at_20": macro["dir_all_at_20"],
            "dir_retained_at_20": macro["dir_retained_at_20"],
            "mean_eval_aa_at_20": macro["mean_eval_aa_at_20"],
            "spearman_rho_at_20": macro["spearman_rho_at_20"],
            "np_rate_at_20": macro["np_rate_at_20"],
            "single_work_rate_at_20": macro["single_work_rate_at_20"],
            "mean_pmi_at_20": macro["mean_pmi_at_20"],
            "mean_llr_at_20": macro["mean_llr_at_20"],
            "mean_work_cov_at_20": macro["mean_work_cov_at_20"],
            "retention_at_50": macro["retention_at_50"],
            "dir_all_at_50": macro["dir_all_at_50"],
            "dir_retained_at_50": macro["dir_retained_at_50"],
            "mean_eval_aa_at_50": macro["mean_eval_aa_at_50"],
        })
        for aid, am in res["eval"]["per_author"].items():
            row = {"system_code": code}
            row.update(am)
            per_author_rows.append(row)

        print(
            f"  [{code:8s}] cands={perf['union_candidates']:5d} | passed={perf['avg_passed_per_author']:6.1f} | "
            f"ret@20={macro['retention_at_20']:.3f} | dir@20={macro['dir_all_at_20']:.3f} | "
            f"dir_ret@20={macro['dir_retained_at_20']:.3f} | test_Aa@20={macro['mean_eval_aa_at_20']:+.3f} | "
            f"Np@20={macro['np_rate_at_20']:.2f} | 1w@20={macro['single_work_rate_at_20']:.2f}"
        )

    summary_df = pd.DataFrame(summary_rows)
    per_author_df = pd.DataFrame(per_author_rows)
    summary_df.to_csv(TABLES_DIR / "experiments_summary.csv", index=False, encoding="utf-8-sig")
    per_author_df.to_csv(TABLES_DIR / "experiments_per_author.csv", index=False, encoding="utf-8-sig")

    # ------------------------------------------------------------------
    # 3. Trích câu dẫn chứng gốc (Train & Test) và xuất gói JSON + CSV cho Báo cáo & Web App
    # ------------------------------------------------------------------
    print("\n[Step 11.3] Extracting verbatim concordance evidence for Web App & Report...")
    for code in ("B0", "B1", "B2", "B2_g2", "A1_noPOS", "A2_noCov", "A3_noNp", "A3b_noNp_w1", "B2_tri"):
        res = all_sys_results[code]
        g = res["config"]["max_gap"]
        bundle: dict[str, Any] = {
            "system_code": code,
            "description": res["description"],
            "config": res["config"],
            "authors": {},
        }
        flat_csv_rows = []
        for aid in sorted(train_by_author.keys()):
            rows = res["eval"]["details"][aid]
            # Lấy tối đa 5 câu dẫn chứng xoay vòng tác phẩm từ Train và 3 câu từ Held-out Test
            ev_train = extract_evidence_for_patterns(train_by_author[aid], rows, max_gap=g, max_examples=5)
            ev_test = extract_evidence_for_patterns(test_by_author[aid], rows, max_gap=g, max_examples=3)
            enriched = []
            for r in rows:
                item = dict(r)
                item["train_evidence"] = ev_train.get(r["pattern_raw"], [])
                item["test_evidence"] = ev_test.get(r["pattern_raw"], [])
                enriched.append(item)
                flat_csv_rows.append({
                    "system_code": code,
                    "author_id": aid,
                    "author_name": AUTHOR_NAMES[aid],
                    "rank": r["rank"],
                    "pattern": r["pattern_display"],
                    "pattern_raw": r["pattern_raw"],
                    "modal_pos": r["modal_pos"],
                    "has_proper_noun": r["has_proper_noun"],
                    "c_a": r["c_a"],
                    "f_a": r["f_a"],
                    "w_a": r["w_a"],
                    "c_ref": r["c_ref"],
                    "pmi": r["pmi"],
                    "llr_g2": r["llr_g2"],
                    "log_odds_aa": r["log_odds_aa"],
                    "fightin_words_z": r["fightin_words_z"],
                    "test_c_a": r["eval_c_a"],
                    "test_c_ref": r["eval_c_ref"],
                    "test_log_odds_aa": r["eval_log_odds_aa"],
                    "test_retained": r["eval_retained"],
                    "test_dir_consistent": r["eval_dir_consistent"],
                    "sample_evidence": ev_train.get(r["pattern_raw"], [{}])[0].get("raw_text", "") if ev_train.get(r["pattern_raw"]) else "",
                    "sample_work": ev_train.get(r["pattern_raw"], [{}])[0].get("work_title", "") if ev_train.get(r["pattern_raw"]) else "",
                })
            bundle["authors"][aid] = {
                "author_name": AUTHOR_NAMES[aid],
                "funnel": res["funnels"][aid],
                "eval_metrics": res["eval"]["per_author"][aid],
                "top_k": enriched,
            }

        (TABLES_DIR / f"topk_evidence_{code}.json").write_text(
            json.dumps(bundle, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        pd.DataFrame(flat_csv_rows).to_csv(
            TABLES_DIR / f"topk_{code}.csv", index=False, encoding="utf-8-sig"
        )

    # ------------------------------------------------------------------
    # 4. Lưu nhật ký cấu hình & phiên bản môi trường để đảm bảo tái lập thực nghiệm
    # ------------------------------------------------------------------
    run_manifest = {
        "run_timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "environment": {
            "os": platform.platform(),
            "python_version": platform.python_version(),
            "vncorenlp_version": "VnCoreNLP-1.2 (wseg, pos)",
            "spmf_version": "SPMF 2.64 (CM-SPAM v0.97)",
        },
        "frozen_b2_config": all_sys_results["B2"]["config"],
        "corpus_totals": {
            "authors": len(AUTHOR_NAMES),
            "works": int(len(works_df)),
            "sentences": int(works_df["sentences"].sum()),
            "tokens": int(works_df["tokens"].sum()),
            "word_tokens": int(works_df["word_tokens"].sum()),
        },
    }
    (CONFIGS_DIR / "experiment_config.json").write_text(
        json.dumps(run_manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # ------------------------------------------------------------------
    # 5. Sinh 6 biểu đồ phân tích chất lượng cao 300 DPI
    # ------------------------------------------------------------------
    generate_all_figures(
        authors_df=authors_df,
        summary_df=summary_df,
        sweep_df=sweep_df,
        b2_res=all_sys_results["B2"],
        a3_off_res=all_sys_results["A3_noNp"],
        a3_w1_res=all_sys_results["A3b_noNp_w1"],
    )

    print("\n[Step 11] All experiments, CSV/JSON tables, and 6 figures completed successfully!")
    return all_sys_results


if __name__ == "__main__":
    run_all_experiments()
