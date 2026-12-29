"""Kiểm thử đơn vị (Unit tests) cho 3 phép đếm (c_a, f_a, w_a), ràng buộc khoảng cách/dấu câu
và tính nhất quán của không gian sự kiện E_g (tương ứng Ca 1–4 Bảng 6 Báo cáo Giữa kỳ & Bảng 4 Báo cáo Cuối kỳ).
"""

from src.step06_counting import (
    build_bigram_event_space,
    count_patterns_exact,
    find_embeddings_in_sentence,
)


def _make_sent(sent_id: str, work_id: str, words: list[tuple[str, str, bool]]):
    """Hàm phụ tạo nhanh một bản ghi câu đã tách từ phục vụ kiểm thử.
    Mỗi phần tử trong `words` có dạng: (dạng_từ, nhãn_POS, có_phải_dấu_câu).
    """
    tokens = []
    for idx, (w, pos, is_p) in enumerate(words):
        tokens.append({
            "token_idx": idx,
            "orig_form": w,
            "match_form": w.lower(),
            "pos": pos,
            "is_punct": is_p,
            "is_proper_noun": (pos == "Np") and not is_p,
        })
    return {
        "sent_id": sent_id,
        "work_id": work_id,
        "author_id": "author_a",
        "work_title": f"Work {work_id}",
        "page_num": 1,
        "raw_text": " ".join(w for w, _, _ in words),
        "tokens": tokens,
    }


def test_table6_case1_support_vs_occurrence():
    """Ca 1 (Bảng 6): Câu 'a b a b', mẫu ('a', 'b'), g=0 -> hỗ trợ câu c_a=1, số lần f_a=2, phủ TP w_a=1."""
    s = _make_sent("s1", "w1", [("a", "N", False), ("b", "V", False), ("a", "N", False), ("b", "V", False)])
    counts = count_patterns_exact([s], {("a", "b")}, max_gap=0)
    c = counts[("a", "b")]
    assert c.sentence_support == 1
    assert c.occurrence_count == 2
    assert c.work_coverage == 1


def test_table6_case2_gap_off_by_one():
    """Ca 2 (Bảng 6): Kiểm tra lỗi lệch 1 (off-by-one) — câu 'a x b' không khớp ở g=0 nhưng khớp đúng ở g=1."""
    s = _make_sent("s1", "w1", [("a", "N", False), ("x", "R", False), ("b", "V", False)])
    c_g0 = count_patterns_exact([s], {("a", "b")}, max_gap=0)[("a", "b")]
    c_g1 = count_patterns_exact([s], {("a", "b")}, max_gap=1)[("a", "b")]
    assert c_g0.sentence_support == 0
    assert c_g0.occurrence_count == 0
    assert c_g1.sentence_support == 1
    assert c_g1.occurrence_count == 1


def test_table6_case3_no_cross_sentence_match():
    """Ca 3 (Bảng 6): Hai câu riêng biệt 'a' và 'b' -> tuyệt đối 0 lần khớp ('a', 'b') với mọi g in {0,1,2}."""
    s1 = _make_sent("s1", "w1", [("a", "N", False)])
    s2 = _make_sent("s2", "w1", [("b", "V", False)])
    for g in (0, 1, 2):
        c = count_patterns_exact([s1, s2], {("a", "b")}, max_gap=g)[("a", "b")]
        assert c.sentence_support == 0
        assert c.occurrence_count == 0
        assert c.work_coverage == 0


def test_table6_case4_work_coverage_distinct_works_only():
    """Ca 4 (Bảng 6): Nhiều lần khớp trên nhiều câu nhưng cùng 1 tác phẩm 'w1' -> w_a vẫn phải bằng 1."""
    s1 = _make_sent("s1", "w1", [("a", "N", False), ("b", "V", False), ("a", "N", False), ("b", "V", False)])
    s2 = _make_sent("s2", "w1", [("a", "N", False), ("b", "V", False)])
    c = count_patterns_exact([s1, s2], {("a", "b")}, max_gap=0)[("a", "b")]
    assert c.sentence_support == 2
    assert c.occurrence_count == 3
    assert c.work_coverage == 1


def test_punctuation_occupies_gap_position_and_not_selectable():
    """Kiểm chứng quy tắc dấu câu: dấu phẩy chiếm đúng 1 vị trí gap và không bao giờ được chọn làm thành phần mẫu."""
    # Câu 'a , b': dấu phẩy nằm ở vị trí 1 nên khoảng cách giữa a(0) và b(2) là 1
    s = _make_sent("s1", "w1", [("a", "N", False), (",", "CH", True), ("b", "V", False)])
    assert find_embeddings_in_sentence(s["tokens"], ("a", "b"), max_gap=0) == []
    assert find_embeddings_in_sentence(s["tokens"], ("a", "b"), max_gap=1) == [(0, 2)]
    # Khi bật forbid_cross_clause_punct=True: ngay cả g=1 cũng bị chặn không cho bắc qua dấu phẩy
    assert find_embeddings_in_sentence(
        s["tokens"], ("a", "b"), max_gap=1, forbid_cross_clause_punct=True
    ) == []
    # Chính dấu câu không bao giờ có thể được khớp như một thành phần mẫu
    assert find_embeddings_in_sentence(s["tokens"], ("a", ","), max_gap=1) == []


def test_event_space_consistency_with_occurrence_count():
    """Kiểm chứng tính nhất quán không gian sự kiện E_g: n11 == f_a, mọi ô >= 0 và tổng 4 ô == N."""
    sents = [
        _make_sent("s1", "w1", [("a", "N", False), ("b", "V", False), ("c", "A", False), ("a", "N", False), ("b", "V", False)]),
        _make_sent("s2", "w2", [("a", "N", False), ("x", "R", False), ("b", "V", False)]),
    ]
    for g in (0, 1, 2):
        es = build_bigram_event_space(sents, max_gap=g)
        cnts = count_patterns_exact(sents, {("a", "b"), ("b", "c"), ("a", "c")}, max_gap=g)
        for pat, pc in cnts.items():
            n11, n10, n01, n00, N = es.contingency_table(pat[0], pat[1])
            assert n11 == pc.occurrence_count
            assert min(n11, n10, n01, n00) >= 0
            assert n11 + n10 + n01 + n00 == N
