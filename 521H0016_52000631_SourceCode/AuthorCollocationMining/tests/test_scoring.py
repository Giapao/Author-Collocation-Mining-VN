"""Kiểm thử đơn vị cho các công thức tính điểm liên kết (PMI, G²) và điểm đặc trưng tác giả (A_a, Fightin' Words).

Đối chiếu chính xác ví dụ số kiểm chứng Mục 3.7, Ca 5 Bảng 6 và các trường hợp biên (suy biến, liên kết âm).
"""

import math

import pytest

from src.step08_association import compute_bigram_association_from_table
from src.step09_author_score import compute_author_scores, compute_smoothed_log_odds


def test_midterm_section37_worked_example_association():
    """Ví dụ số chuẩn Mục 3.7 (PMI & G²):
    n11=20, n10=30, n01=20, n00=930 -> N=1000, e11=2.0, PMI=3.3219, G²=74.5820.
    """
    res = compute_bigram_association_from_table(n11=20, n10=30, n01=20, n00=930)
    assert res.status == "ok"
    assert res.total_events == 1000
    assert res.expected_e11 == pytest.approx(2.0, rel=1e-9)
    assert res.is_positive is True
    assert res.pmi == pytest.approx(3.32192809, abs=1e-4)
    assert res.llr_g2 == pytest.approx(74.5820, abs=1e-3)


def test_midterm_section37_worked_example_author_score():
    """Ví dụ số chuẩn Mục 3.7 (Log-Odds A_a):
    S_a=100, s_a=20, S_r=200, s_r=4, alpha=0.5 -> A_a(p) = ln(20.5/80.5) - ln(4.5/196.5) = +2.4088.
    """
    aa = compute_smoothed_log_odds(s_a=20, S_a=100, s_r=4, S_r=200, alpha=0.5)
    assert aa is not None
    assert aa == pytest.approx(2.4088, abs=1e-3)


def test_table6_case5_zero_reference_count_is_finite():
    """Ca 5 (Bảng 6): Khi nhóm đối chứng có 0 lần xuất hiện (s_r=0), cả A_a và FW z-score đều phải hữu hạn (không log(0))."""
    res = compute_author_scores(s_a=12, S_a=500, s_r=0, S_r=1500, alpha=0.5)
    assert res.status == "ok"
    assert res.log_odds_aa is not None
    assert math.isfinite(res.log_odds_aa)
    assert res.log_odds_aa > 0.0
    assert res.fightin_words_z is not None
    assert math.isfinite(res.fightin_words_z)


def test_degenerate_tables_return_insufficient_data():
    """Các bảng 2x2 suy biến (tổng=0, n11=0, hoặc có ô âm) phải trả rõ 'insufficient_data', tuyệt đối không trả 0 hay NaN."""
    for table in [(0, 0, 0, 0), (0, 10, 5, 100), (-1, 5, 5, 100)]:
        res = compute_bigram_association_from_table(*table)
        assert res.status == "insufficient_data"
        assert res.pmi is None
        assert res.llr_g2 is None


def test_negative_association_flagged():
    """Khi liên kết âm (n11 < e11), cờ `is_positive` phải là False dù thống kê G² rất lớn (> 100)."""
    # n1.=500, n.1=500, N=1000 -> kỳ vọng e11=250 nhưng quan sát n11=10 (kỵ nhau rất mạnh)
    res = compute_bigram_association_from_table(n11=10, n10=490, n01=490, n00=10)
    assert res.status == "ok"
    assert res.is_positive is False
    assert res.pmi is not None and res.pmi < 0.0
    assert res.llr_g2 is not None and res.llr_g2 > 100.0
