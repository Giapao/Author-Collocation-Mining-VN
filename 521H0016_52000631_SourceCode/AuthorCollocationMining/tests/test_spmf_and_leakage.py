"""Kiểm thử tích hợp (Integration tests) cho độ khớp 100% giữa SPMF CM-SPAM và bộ đếm Python,
cùng cam kết chống rò rỉ dữ liệu tập Test (Ca 6 Bảng 6 Báo cáo Giữa kỳ & Bảng 4 Báo cáo Cuối kỳ).
"""

from pathlib import Path

import pytest

from src.config import SPMF_JAR
from src.step04_split_seqdb import (
    build_train_vocabulary,
    verify_work_level_splits,
    write_spmf_sequence_file,
)
from src.step05_spmf_miner import run_cm_spam
from src.step06_counting import build_bigram_event_space, count_patterns_exact
from src.step10_ranking import rank_author_collocations


def _tok(w: str, pos: str = "N", punct: bool = False):
    """Hàm phụ tạo nhanh một token mẫu phục vụ kiểm thử tích hợp."""
    return {
        "token_idx": 0,
        "orig_form": w,
        "match_form": w.lower(),
        "pos": pos,
        "is_punct": punct,
        "is_proper_noun": (pos == "Np") and not punct,
    }


def _sent(sid: str, wid: str, aid: str, split: str, pairs: list[tuple[str, str, bool]]):
    """Hàm phụ tạo nhanh một bản ghi câu đầy đủ nhãn tác giả, tác phẩm và split."""
    toks = []
    for i, (w, p, is_p) in enumerate(pairs):
        t = _tok(w, p, is_p)
        t["token_idx"] = i
        toks.append(t)
    return {
        "sent_id": sid,
        "work_id": wid,
        "author_id": aid,
        "work_title": wid,
        "split": split,
        "page_num": 1,
        "raw_text": " ".join(w for w, _, _ in pairs),
        "tokens": toks,
    }


@pytest.mark.skipif(not SPMF_JAR.exists(), reason="spmf.jar not available")
def test_spmf_cm_spam_exact_parity_with_python_counter(tmp_path: Path):
    """Chạy thật `spmf.jar` CM-SPAM và kiểm chứng số câu hỗ trợ (#SUP) khớp 100% bộ đếm Python với g=0, 1, 2."""
    sents = [
        _sent("s1", "w1", "a", "train", [("trăng", "N", False), ("sáng", "A", False), ("trăng", "N", False), ("sáng", "A", False)]),
        _sent("s2", "w1", "a", "train", [("trăng", "N", False), ("rất", "R", False), ("sáng", "A", False)]),
        _sent("s3", "w2", "a", "train", [("trăng", "N", False), ("đêm", "N", False), ("rất", "R", False), ("sáng", "A", False)]),
        _sent("s4", "w2", "a", "train", [("trăng", "N", False), ("sáng", "A", False)]),
    ]
    tok2id, id2tok = build_train_vocabulary(sents)
    spmf_in = tmp_path / "in.spmf"
    write_spmf_sequence_file(sents, tok2id, spmf_in)

    # Kỳ vọng cho ('trăng', 'sáng'): g=0 khớp s1,s4 (2 câu); g=1 thêm s2 (3 câu); g=2 thêm s3 (4 câu)
    expected_sup = {0: 2, 1: 3, 2: 4}
    for g, exp in expected_sup.items():
        spmf_out = tmp_path / f"out_g{g}.txt"
        pats, _ = run_cm_spam(
            spmf_in, spmf_out, len(sents), id2tok,
            min_support_count=2, min_len=2, max_len=2, max_gap=g,
        )
        assert ("trăng", "sáng") in pats
        assert pats[("trăng", "sáng")]["spmf_sup"] == exp
        py_cnt = count_patterns_exact(sents, set(pats.keys()), max_gap=g)
        for pat, info in pats.items():
            assert py_cnt[pat].sentence_support == info["spmf_sup"]


def test_table6_case6_modifying_test_split_never_changes_train_output():
    """Ca 6 (Bảng 6 — Zero Test Leakage): Thay đổi hoàn toàn nội dung tập Test vẫn phải giữ
    từ điển Train, số đếm, điểm số và bảng xếp hạng Top-k giống hệt nhau đến từng bit (`out1 == out2`).
    """
    train_sents = [
        _sent("t1", "w_a1", "a", "train", [("bóng", "N", False), ("tối", "A", False), ("dần", "R", False)]),
        _sent("t2", "w_a1", "a", "train", [("bóng", "N", False), ("tối", "A", False), ("xuống", "V", False)]),
        _sent("t3", "w_a2", "a", "train", [("bóng", "N", False), ("tối", "A", False), ("phủ", "V", False)]),
        _sent("t4", "w_a2", "a", "train", [("gió", "N", False), ("lạnh", "A", False), ("về", "V", False)]),
        _sent("t5", "w_b1", "b", "train", [("ăn", "V", False), ("cơm", "N", False), ("no", "A", False)]),
        _sent("t6", "w_b1", "b", "train", [("ăn", "V", False), ("cơm", "N", False), ("ngon", "A", False)]),
        _sent("t7", "w_b2", "b", "train", [("ăn", "V", False), ("cơm", "N", False), ("sớm", "A", False)]),
    ]
    test_v1 = [
        _sent("te1", "w_a3", "a", "test", [("bóng", "N", False), ("tối", "A", False)]),
    ]
    test_v2 = [
        _sent("te1", "w_a3", "a", "test", [("từ_mới", "N", False), ("hoàn_toàn", "R", False), ("khác", "A", False)] * 10),
    ]

    def _run_train_only(all_records):
        verify_work_level_splits(all_records)
        tr = [r for r in all_records if r["split"] == "train"]
        tr_a = [r for r in tr if r["author_id"] == "a"]
        tr_b = [r for r in tr if r["author_id"] == "b"]
        vocab, _ = build_train_vocabulary(tr)
        es_a = build_bigram_event_space(tr_a, max_gap=0)
        es_b = build_bigram_event_space(tr_b, max_gap=0)
        cands = set(es_a.pair_counts.keys()) | set(es_b.pair_counts.keys())
        cnt_a = count_patterns_exact(tr_a, cands, max_gap=0)
        cnt_b = count_patterns_exact(tr_b, cands, max_gap=0)
        ranked, funnel = rank_author_collocations(
            cnt_a, cnt_b, es_a, es_b, len(tr_a), len(tr_b),
            max_gap=0, min_support=2, min_work_coverage=2,
            min_pmi=0.0, min_llr=0.0,
        )
        return vocab, ranked, funnel

    out1 = _run_train_only(train_sents + test_v1)
    out2 = _run_train_only(train_sents + test_v2)
    assert out1 == out2


def test_work_level_split_leakage_raises():
    """Đặt cùng một `work_id` vào cả tập train và tập test phải bị phát hiện và ném ValueError."""
    bad = [
        _sent("s1", "same_work", "a", "train", [("a", "N", False), ("b", "V", False)]),
        _sent("s2", "same_work", "a", "test", [("a", "N", False), ("b", "V", False)]),
    ]
    with pytest.raises(ValueError, match="Work-level split leakage"):
        verify_work_level_splits(bad)
