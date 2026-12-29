"""Bước 10: Lọc & Xếp hạng 2 tầng tất định (Two-Stage Ranking) và Trích câu dẫn chứng gốc (Concordance).

Thiết kế xếp hạng 2 tầng (Báo cáo Mục 3.6 — tuyệt đối KHÔNG cộng gộp trọng số tùy tiện giữa PMI, G² và A_a):
- Tầng 1 (Cổng lọc chất lượng): lọc theo c_min, w_min, từ loại POS, tên riêng Np, liên kết dương (n11 > e11),
  PMI >= min_pmi và G² >= min_llr. (Riêng baseline B0_freq bỏ qua cổng liên kết để xếp thuần tần suất f_a).
- Tầng 2 (Xếp hạng xác định): sắp xếp giảm dần theo A_a(p); nếu hòa điểm sẽ phá hòa tất định theo thứ tự
  `(c_a giảm, w_a giảm, f_a giảm, chuỗi mẫu tăng theo bảng chữ cái)`.
- Trích dẫn chứng xoay vòng theo từng tác phẩm (round-robin) để người đọc dễ kiểm chứng tính đa tác phẩm.
"""

from __future__ import annotations

from typing import Any

from src.step06_counting import (
    BigramEventSpace,
    PatternCounts,
    find_embeddings_in_sentence,
)
from src.step07_filters import filter_candidate
from src.step08_association import (
    compute_bigram_association,
    compute_trigram_heuristic_association,
)
from src.step09_author_score import compute_author_scores


def format_pattern_display(pattern: tuple[str, ...], max_gap: int) -> str:
    """Định dạng chuỗi hiển thị cụm từ đẹp mắt cho báo cáo và giao diện Web.

    - Chuyển dấu gạch dưới của từ ghép VnCoreNLP (`bóng_tối`) thành khoảng trắng (`bóng tối`).
    - Nếu liền kề (`max_gap == 0`): nối bằng dấu cách (`trong bóng tối`).
    - Nếu cho phép khoảng cách (`max_gap > 0`): nối bằng dấu `' … '` (`trong … bóng tối`)
      để nhắc rõ người đọc đây là mẫu có thể có từ xen giữa, không phải trích dẫn liền mạch.
    """
    words = [w.replace("_", " ") for w in pattern]
    if max_gap == 0:
        return " ".join(words)
    return " … ".join(words)


def rank_author_collocations(
    target_counts: dict[tuple[str, ...], PatternCounts],
    ref_counts: dict[tuple[str, ...], PatternCounts],
    target_event_space: BigramEventSpace,
    ref_event_space: BigramEventSpace | None,
    S_a: int,
    S_r: int,
    min_len: int = 2,
    max_len: int = 2,
    max_gap: int = 1,
    min_support: int = 5,
    min_work_coverage: int = 2,
    min_pmi: float = 1.0,
    min_llr: float = 3.84,
    smoothing_alpha: float = 0.5,
    filter_pos: bool = True,
    filter_proper_nouns: bool = True,
    mode: str = "full",  # "B0_freq" (đường cơ sở tần suất) hoặc "full" (hệ thống 2 tầng)
    top_k: int = 50,
) -> tuple[list[dict[str, Any]], dict[str, int]]:
    """Thực hiện lọc Tầng 1 và xếp hạng Tầng 2 cho một tác giả mục tiêu.

    Trả về `(top_rows[:top_k], funnel)` với `funnel` là thống kê số ứng viên bị loại ở từng bước lọc.
    """
    # Bảng đếm phễu lọc (filter funnel) để minh bạch hóa số ứng viên đi qua từng cổng
    funnel = {
        "total_candidates": len(target_counts),
        "dropped_length": 0,
        "dropped_non_word_token": 0,
        "dropped_min_support": 0,
        "dropped_min_work_coverage": 0,
        "dropped_proper_noun": 0,
        "dropped_pos_filter": 0,
        "dropped_insufficient_assoc": 0,
        "dropped_non_positive_assoc": 0,
        "dropped_assoc_threshold": 0,
        "passed_all_filters": 0,
    }

    scored_rows: list[dict[str, Any]] = []

    for pat, t_cnt in target_counts.items():
        # --- TẦNG 1A: Lọc chất lượng cơ bản (độ dài, từ hợp lệ, c_min, w_min, Np, POS) ---
        passed, reason = filter_candidate(
            t_cnt,
            min_support=min_support,
            min_work_coverage=min_work_coverage,
            filter_pos=filter_pos,
            filter_proper_nouns=filter_proper_nouns,
            min_len=min_len,
            max_len=max_len,
        )
        if not passed:
            key = f"dropped_{reason}"
            if key in funnel:
                funnel[key] += 1
            continue

        # --- TẦNG 1B: Tính điểm liên kết từ (exact 2x2 cho bigram hoặc heuristic min-pair cho m >= 3) ---
        if len(pat) == 2:
            assoc = compute_bigram_association(target_event_space, pat[0], pat[1])
        else:
            assoc = compute_trigram_heuristic_association(target_event_space, pat)

        # Với chế độ "full" (B1, B2, A1-A3b, B2_tri): bắt buộc qua ngưỡng liên kết dương PMI & G²
        # (Chế độ "B0_freq" vẫn tính PMI/G² để báo cáo tham khảo nhưng KHÔNG dùng làm cổng lọc)
        if mode != "B0_freq":
            if assoc.status != "ok" or assoc.pmi is None or assoc.llr_g2 is None:
                funnel["dropped_insufficient_assoc"] += 1
                continue
            if not assoc.is_positive:
                funnel["dropped_non_positive_assoc"] += 1
                continue
            if assoc.pmi < min_pmi or assoc.llr_g2 < min_llr:
                funnel["dropped_assoc_threshold"] += 1
                continue

        # Lấy số đếm chính xác của mẫu ở nhóm tác giả đối chứng (đã đếm lại ở Bước 6)
        r_cnt = ref_counts.get(pat)
        s_r = r_cnt.sentence_support if r_cnt else 0
        f_r = r_cnt.occurrence_count if r_cnt else 0
        w_r = r_cnt.work_coverage if r_cnt else 0

        # --- TẦNG 2: Tính điểm đặc trưng tác giả A_a(p) và Fightin' Words z-score ---
        a_score = compute_author_scores(
            s_a=t_cnt.sentence_support,
            S_a=S_a,
            s_r=s_r,
            S_r=S_r,
            f_a=t_cnt.occurrence_count if len(pat) == 2 else None,
            N_a=target_event_space.total_events if len(pat) == 2 else None,
            f_r=f_r if (len(pat) == 2 and ref_event_space is not None) else None,
            N_r=ref_event_space.total_events if (len(pat) == 2 and ref_event_space is not None) else None,
            alpha=smoothing_alpha,
        )
        if a_score.status != "ok" or a_score.log_odds_aa is None:
            continue

        funnel["passed_all_filters"] += 1
        scored_rows.append({
            "pattern_tokens": list(pat),
            "pattern_raw": " + ".join(pat),
            "pattern_display": format_pattern_display(pat, max_gap=max_gap),
            "length": len(pat),
            "max_gap": max_gap,
            "modal_pos": " + ".join(t_cnt.modal_pos),
            "has_proper_noun": t_cnt.has_proper_noun,
            "proper_noun_ratio": t_cnt.proper_noun_ratio,
            "c_a": t_cnt.sentence_support,
            "f_a": t_cnt.occurrence_count,
            "w_a": t_cnt.work_coverage,
            "work_ids": list(t_cnt.work_ids),
            "c_ref": s_r,
            "f_ref": f_r,
            "w_ref": w_r,
            "S_a": S_a,
            "S_ref": S_r,
            "rate_a": round(a_score.target_rate or 0.0, 6),
            "rate_ref": round(a_score.ref_rate or 0.0, 6),
            "pmi": round(assoc.pmi, 4) if assoc.pmi is not None else None,
            "llr_g2": round(assoc.llr_g2, 4) if assoc.llr_g2 is not None else None,
            "is_positive_assoc": assoc.is_positive,
            "assoc_method": assoc.method,
            "log_odds_aa": round(a_score.log_odds_aa, 4),
            "fightin_words_z": round(a_score.fightin_words_z, 4) if a_score.fightin_words_z is not None else None,
        })

    # Sắp xếp tất định (deterministic sorting) để kết quả luôn giống nhau 100% giữa mọi lần chạy
    if mode == "B0_freq":
        # Đường cơ sở B0: xếp hạng thuần theo tần suất xuất hiện f_a giảm dần
        scored_rows.sort(
            key=lambda r: (-r["f_a"], -r["c_a"], -r["w_a"], r["pattern_raw"])
        )
    else:
        # Hệ thống 2 tầng: xếp theo A_a(p) giảm dần, phá hòa theo (c_a, w_a, f_a) giảm dần rồi bảng chữ cái
        scored_rows.sort(
            key=lambda r: (
                -r["log_odds_aa"],
                -r["c_a"],
                -r["w_a"],
                -r["f_a"],
                r["pattern_raw"],
            )
        )

    top_rows = scored_rows[:top_k]
    for rank_idx, row in enumerate(top_rows, start=1):
        row["rank"] = rank_idx

    return top_rows, funnel


def extract_evidence_for_patterns(
    sentences: list[dict[str, Any]],
    ranked_rows: list[dict[str, Any]],
    max_gap: int,
    max_examples: int = 5,
    forbid_cross_clause_punct: bool = False,
    lowercase: bool = True,
) -> dict[str, list[dict[str, Any]]]:
    """Trích các câu dẫn chứng nguyên văn (concordance) kèm số trang PDF, chỉ số khớp và gap thực tế.

    Ưu tiên chọn xoay vòng (round-robin) qua nhiều tác phẩm khác nhau để minh họa rõ
    cụm từ xuất hiện xuyên suốt nhiều tác phẩm chứ không bó hẹp trong 1 truyện.
    """
    evidence: dict[str, list[dict[str, Any]]] = {}
    for row in ranked_rows:
        pat = tuple(row["pattern_tokens"])
        key = row["pattern_raw"]
        matches_by_work: dict[str, list[dict[str, Any]]] = {}

        for sent in sentences:
            toks = sent["tokens"]
            embs = find_embeddings_in_sentence(
                toks,
                pat,
                max_gap=max_gap,
                forbid_cross_clause_punct=forbid_cross_clause_punct,
                lowercase=lowercase,
            )
            if not embs:
                continue
            # Lấy phép nhúng đầu tiên trong câu để highlight và tính khoảng cách thực tế quan sát được
            first_emb = embs[0]
            gaps = [first_emb[k + 1] - first_emb[k] - 1 for k in range(len(first_emb) - 1)]
            matched_surface = [toks[idx]["orig_form"].replace("_", " ") for idx in first_emb]
            # Bọc các token khớp trong dấu [token] để giao diện Streamlit tô sáng màu vàng
            highlighted_tokens = []
            emb_set = set(first_emb)
            for idx, tk in enumerate(toks):
                disp = tk["orig_form"].replace("_", " ")
                if idx in emb_set:
                    highlighted_tokens.append(f"[{disp}]")
                else:
                    highlighted_tokens.append(disp)

            wid = sent["work_id"]
            matches_by_work.setdefault(wid, []).append({
                "sent_id": sent["sent_id"],
                "work_id": wid,
                "work_title": sent["work_title"],
                "page_num": sent["page_num"],
                "raw_text": sent["raw_text"],
                "matched_indices": list(first_emb),
                "observed_gaps": gaps,
                "matched_surface": matched_surface,
                "num_embeddings_in_sent": len(embs),
                "highlighted": " ".join(highlighted_tokens),
            })

        # Chọn xoay vòng (round-robin): mỗi vòng lấy tối đa 1 câu từ mỗi tác phẩm cho đến đủ `max_examples`
        selected: list[dict[str, Any]] = []
        work_keys = sorted(matches_by_work.keys())
        round_idx = 0
        while len(selected) < max_examples:
            added_any = False
            for wk in work_keys:
                if round_idx < len(matches_by_work[wk]):
                    selected.append(matches_by_work[wk][round_idx])
                    added_any = True
                    if len(selected) >= max_examples:
                        break
            if not added_any:
                break
            round_idx += 1

        evidence[key] = selected
    return evidence
