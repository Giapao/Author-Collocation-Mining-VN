"""Bước 8: Tính điểm liên kết từ trong câu bằng PMI và Dunning Log-Likelihood Ratio (G²).

Tuân thủ chặt chẽ các nguyên tắc thống kê (Báo cáo Mục 3.5 & 3.7):
- Tính trực tiếp trên bảng tiếp liên 2x2 trích từ không gian sự kiện đồng nhất E_g.
- Kiểm tra bắt buộc liên kết DƯƠNG (`n11 > e11`), vì G² có tính đối xứng (cặp kỵ nhau mạnh cũng có G² rất lớn).
- Khi gặp bảng suy biến (N <= 0, biên = 0, n11 <= 0 hoặc ô âm), trả rõ `status='insufficient_data'`
  thay vì tự gán 0 hay sinh NaN.
- Với nhánh mở rộng Trigram (m >= 3), cung cấp rõ hàm heuristic `heuristic_min_pairwise` (lấy min PMI/G²
  của các cặp kề nhau) và gắn nhãn tách biệt với bigram chính xác.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from src.step06_counting import BigramEventSpace


@dataclass
class AssociationResult:
    """Kết quả tính liên kết từ cho một mẫu ứng viên."""

    status: str                  # "ok" hoặc "insufficient_data" (khi bảng 2x2 suy biến)
    pmi: float | None            # Pointwise Mutual Information (log cơ số 2, đơn vị bit)
    llr_g2: float | None         # Thống kê Dunning Log-Likelihood Ratio G²
    is_positive: bool            # True nếu n11 > e11 (đồng xuất hiện thực tế cao hơn kỳ vọng độc lập)
    n11: int                     # Số cặp (x, y)
    n10: int                     # Số cặp (x, không phải y)
    n01: int                     # Số cặp (không phải x, y)
    n00: int                     # Số cặp (không phải x, không phải y)
    total_events: int            # Tổng N = |E_g| = n11 + n10 + n01 + n00
    expected_e11: float | None   # Tần suất kỳ vọng dưới giả thuyết độc lập: e11 = (n1. * n.1) / N
    method: str = "exact_bigram_2x2"  # Phân biệt rõ bigram chính xác vs heuristic trigram


def _xlogx_ratio(obs: int, exp: float) -> float:
    """Tính số hạng `obs * ln(obs / exp)` với quy ước chuẩn giới hạn `0 * ln(0) = 0`."""
    if obs <= 0:
        return 0.0
    if exp <= 0.0:
        return 0.0
    return obs * math.log(obs / exp)


def compute_bigram_association_from_table(
    n11: int,
    n10: int,
    n01: int,
    n00: int,
) -> AssociationResult:
    """Tính chính xác PMI (log2) và Dunning LLR (G²) từ 4 ô bảng 2x2.

    Công thức (Báo cáo Công thức 3.2):
      PMI(x, y) = log_2((n11 * N) / (n1. * n.1))
      G²(x, y)  = 2 * sum_{u,v in {0,1}} n_uv * ln(n_uv / e_uv)

    Ví dụ kiểm chứng chuẩn (Báo cáo Mục 3.7 & Pytest #7):
      n11=20, n10=30, n01=20, n00=930 -> N=1000, e11=2.0, PMI=3.3219, G²=74.5820.
    """
    # Từ chối bảng lỗi có ô âm
    if min(n11, n10, n01, n00) < 0:
        return AssociationResult(
            status="insufficient_data",
            pmi=None,
            llr_g2=None,
            is_positive=False,
            n11=n11, n10=n10, n01=n01, n00=n00,
            total_events=max(0, n11 + n10 + n01 + n00),
            expected_e11=None,
        )

    N = n11 + n10 + n01 + n00
    n1_dot = n11 + n10
    n0_dot = n01 + n00
    n_dot1 = n11 + n01
    n_dot0 = n10 + n00

    # Kiểm tra bảng suy biến (tổng = 0, biên = 0 hoặc không có đồng xuất hiện n11 = 0)
    if N <= 0 or n1_dot <= 0 or n_dot1 <= 0 or n11 <= 0:
        return AssociationResult(
            status="insufficient_data",
            pmi=None,
            llr_g2=None,
            is_positive=False,
            n11=n11, n10=n10, n01=n01, n00=n00,
            total_events=N,
            expected_e11=None,
        )

    # Tính 4 tần suất kỳ vọng e_uv dưới giả thuyết x và y độc lập thống kê
    e11 = (n1_dot * n_dot1) / float(N)
    e10 = (n1_dot * n_dot0) / float(N)
    e01 = (n0_dot * n_dot1) / float(N)
    e00 = (n0_dot * n_dot0) / float(N)

    pmi = math.log2((n11 * N) / float(n1_dot * n_dot1))
    g2 = 2.0 * (
        _xlogx_ratio(n11, e11)
        + _xlogx_ratio(n10, e10)
        + _xlogx_ratio(n01, e01)
        + _xlogx_ratio(n00, e00)
    )
    # Chặn sai số dấu phẩy động rất nhỏ quanh 0 (ví dụ -1e-15 -> 0.0)
    if g2 < 0.0 and g2 > -1e-12:
        g2 = 0.0

    return AssociationResult(
        status="ok",
        pmi=pmi,
        llr_g2=g2,
        is_positive=(n11 > e11),
        n11=n11,
        n10=n10,
        n01=n01,
        n00=n00,
        total_events=N,
        expected_e11=e11,
    )


def compute_bigram_association(
    event_space: BigramEventSpace,
    x: str,
    y: str,
) -> AssociationResult:
    """Rút bảng 2x2 từ không gian sự kiện `event_space` rồi tính PMI và Dunning G² cho cặp (x, y)."""
    n11, n10, n01, n00, _ = event_space.contingency_table(x, y)
    return compute_bigram_association_from_table(n11, n10, n01, n00)


def compute_trigram_heuristic_association(
    event_space: BigramEventSpace,
    pattern: tuple[str, ...],
) -> AssociationResult:
    """Nhánh mở rộng heuristic cho mẫu dài (m >= 3, VD: Trigram): lấy min PMI và min G² của các cặp kề nhau.

    Cụ thể với trigram (u1, u2, u3):
      PMI_tri = min(PMI(u1, u2), PMI(u2, u3))
      G²_tri  = min(G²(u1, u2), G²(u2, u3))
    Yêu cầu tất cả các cặp con đều liên kết dương (`all_pos`). Được gắn nhãn rõ `'heuristic_min_pairwise'`.
    """
    pair_results = [
        compute_bigram_association(event_space, pattern[k], pattern[k + 1])
        for k in range(len(pattern) - 1)
    ]
    if any(r.status != "ok" or r.pmi is None or r.llr_g2 is None for r in pair_results):
        return AssociationResult(
            status="insufficient_data",
            pmi=None,
            llr_g2=None,
            is_positive=False,
            n11=0, n10=0, n01=0, n00=0,
            total_events=event_space.total_events,
            expected_e11=None,
            method="heuristic_min_pairwise",
        )
    min_pmi = min(r.pmi for r in pair_results if r.pmi is not None)
    min_g2 = min(r.llr_g2 for r in pair_results if r.llr_g2 is not None)
    all_pos = all(r.is_positive for r in pair_results)
    first = pair_results[0]
    return AssociationResult(
        status="ok",
        pmi=min_pmi,
        llr_g2=min_g2,
        is_positive=all_pos,
        n11=first.n11,
        n10=first.n10,
        n01=first.n01,
        n00=first.n00,
        total_events=event_space.total_events,
        expected_e11=first.expected_e11,
        method="heuristic_min_pairwise",
    )
