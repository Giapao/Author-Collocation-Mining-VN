"""Bước 9: Tính điểm đặc trưng cho tác giả (Author-Specificity Scoring).

Gồm 2 thước đo song song (Báo cáo Mục 3.6):
1. Thước đo xếp hạng chính — Smoothed Log-Odds cấp câu A_a(p) (alpha = 0.5):
     A_a(p) = ln((s_a + alpha) / (S_a - s_a + alpha))
            - ln((s_r + alpha) / (S_r - s_r + alpha))
   Lý do dùng cấp câu (s_a = c_a): chống việc một câu lặp lại cụm từ nhiều lần làm thổi phồng điểm.
   Lý do làm mượt alpha = 0.5: tránh log(0) khi nhóm đối chứng có s_r = 0 (kiểm chứng ở Pytest #9).

2. Thước đo đối chiếu — Fightin' Words z-score (Monroe et al., 2008):
   Dùng Informative Dirichlet Prior dựa trên tỷ lệ nền toàn corpus và chia độ lệch chuẩn phương sai:
     delta_a(p) = ln((y_a + a_p) / (n_a + a_0 - y_a - a_p))
                - ln((y_r + a_p) / (n_r + a_0 - y_r - a_p))
     z_a^FW(p)  = delta_a(p) / sqrt(1 / (y_a + a_p) + 1 / (y_r + a_p))
"""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass
class AuthorScoreResult:
    """Kết quả tính điểm đặc trưng tác giả cho một mẫu ứng viên."""

    status: str                  # "ok" hoặc "insufficient_data"
    log_odds_aa: float | None    # Điểm xếp hạng chính A_a(p) (cấp câu)
    fightin_words_z: float | None # Điểm đối chiếu Fightin' Words z-score (Monroe et al., 2008)
    target_rate: float | None    # Tỷ lệ câu chứa mẫu ở tác giả mục tiêu: s_a / S_a
    ref_rate: float | None       # Tỷ lệ câu chứa mẫu ở nhóm tác giả đối chứng: s_r / S_r
    s_a: int                     # Hỗ trợ câu c_a(p) của tác giả mục tiêu
    S_a: int                     # Tổng số câu |D_a| của tác giả mục tiêu
    s_r: int                     # Hỗ trợ câu c_¬a(p) của nhóm đối chứng
    S_r: int                     # Tổng số câu |D_¬a| của nhóm đối chứng


def compute_smoothed_log_odds(
    s_a: int,
    S_a: int,
    s_r: int,
    S_r: int,
    alpha: float = 0.5,
) -> float | None:
    """Tính Smoothed Log-Odds A_a(p) cấp câu với hằng số làm mượt `alpha` (mặc định 0.5).

    Điều kiện hợp lệ: S_a > 0, S_r > 0, 0 <= s_a <= S_a, 0 <= s_r <= S_r, alpha > 0.
    Ví dụ kiểm chứng chuẩn (Báo cáo Mục 3.7 & Pytest #8):
      S_a=100, s_a=20, S_r=200, s_r=4, alpha=0.5 -> A_a(p) = ln(20.5/80.5) - ln(4.5/196.5) = +2.4088.
    """
    if S_a <= 0 or S_r <= 0 or alpha <= 0.0:
        return None
    if not (0 <= s_a <= S_a) or not (0 <= s_r <= S_r):
        return None

    odds_a = (s_a + alpha) / (S_a - s_a + alpha)
    odds_r = (s_r + alpha) / (S_r - s_r + alpha)
    return math.log(odds_a) - math.log(odds_r)


def compute_fightin_words_zscore(
    y_a: int,
    n_a: int,
    y_r: int,
    n_r: int,
    prior_p: float,
    prior_total: float,
) -> float | None:
    """Tính Fightin' Words z-score (Monroe et al., 2008) với Dirichlet prior mang thông tin nền."""
    if n_a <= 0 or n_r <= 0 or prior_p <= 0.0 or prior_total <= prior_p:
        return None
    if y_a < 0 or y_r < 0 or y_a > n_a or y_r > n_r:
        return None

    num_a = y_a + prior_p
    den_a = (n_a - y_a) + (prior_total - prior_p)
    num_r = y_r + prior_p
    den_r = (n_r - y_r) + (prior_total - prior_p)
    if min(num_a, den_a, num_r, den_r) <= 0.0:
        return None

    # Hiệu log-odds đã làm mượt bằng prior nền
    delta = math.log(num_a / den_a) - math.log(num_r / den_r)
    # Phương sai xấp xỉ của hiệu log-odds theo Monroe et al. (2008)
    variance = (1.0 / num_a) + (1.0 / num_r)
    return delta / math.sqrt(variance)


def compute_author_scores(
    s_a: int,
    S_a: int,
    s_r: int,
    S_r: int,
    f_a: int | None = None,
    N_a: int | None = None,
    f_r: int | None = None,
    N_r: int | None = None,
    prior_strength: float = 1000.0,
    alpha: float = 0.5,
) -> AuthorScoreResult:
    """Tính đồng thời điểm chính `A_a(p)` và điểm đối chiếu `Fightin' Words z-score`.

    Lưu ý:
    - `A_a(p)` luôn tính ở cấp câu `(s_a, S_a, s_r, S_r)`.
    - Với bigram (khi có `f_a, N_a, f_r, N_r` từ không gian sự kiện E_g), Fightin' Words dùng
      trực tiếp tần suất sự kiện và cường độ prior `prior_strength = 1000.0` (đúng tinh thần Monroe 2008).
    - Với trigram (không có N_a cấp cặp 3), Fightin' Words tự chuyển sang tính trên số đếm cấp câu.
    """
    aa = compute_smoothed_log_odds(s_a, S_a, s_r, S_r, alpha=alpha)
    if aa is None:
        return AuthorScoreResult(
            status="insufficient_data",
            log_odds_aa=None,
            fightin_words_z=None,
            target_rate=None,
            ref_rate=None,
            s_a=s_a, S_a=S_a, s_r=s_r, S_r=S_r,
        )

    # Xây dựng Informative Dirichlet Prior dựa trên tỷ suất nền (background rate) của toàn tập
    fw_z: float | None = None
    if f_a is not None and N_a is not None and f_r is not None and N_r is not None and (N_a + N_r) > 0:
        bg_rate = (f_a + f_r + alpha) / float(N_a + N_r + 2.0 * alpha)
        prior_p = max(alpha, prior_strength * bg_rate)
        prior_total = max(prior_strength, prior_p + 1.0)
        fw_z = compute_fightin_words_zscore(f_a, N_a, f_r, N_r, prior_p, prior_total)
    else:
        bg_rate = (s_a + s_r + alpha) / float(S_a + S_r + 2.0 * alpha)
        prior_p = max(alpha, min(float(S_a + S_r), prior_strength) * bg_rate)
        prior_total = max(min(float(S_a + S_r), prior_strength), prior_p + 1.0)
        fw_z = compute_fightin_words_zscore(s_a, S_a, s_r, S_r, prior_p, prior_total)

    return AuthorScoreResult(
        status="ok",
        log_odds_aa=aa,
        fightin_words_z=fw_z,
        target_rate=s_a / float(S_a),
        ref_rate=s_r / float(S_r),
        s_a=s_a,
        S_a=S_a,
        s_r=s_r,
        S_r=S_r,
    )
