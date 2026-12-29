"""Bước 7: Bộ lọc chất lượng cụm từ ứng viên (độ dài, hỗ trợ câu, độ phủ tác phẩm, từ loại POS và tên riêng Np).

Hỗ trợ bật/tắt độc lập từng bộ lọc phục vụ thí nghiệm Ablation (Báo cáo Mục 5.3):
- Ablation A1 (`filter_pos=False`): tắt bộ lọc 34 mẫu từ loại POS.
- Ablation A2 (`min_work_coverage=1`): tắt ràng buộc phủ đa tác phẩm.
- Ablation A3 (`filter_proper_nouns=False`, giữ `w_min=2`): tắt bộ lọc tên riêng Np.
- Ablation A3b (`filter_proper_nouns=False`, `w_min=1`): tắt đồng thời cả lọc Np và phủ tác phẩm.
"""

from __future__ import annotations

import re

from src.config import LEXICAL_CONTENT_POS, VALID_POS_PAIRS
from src.step06_counting import PatternCounts

# Chỉ chấp nhận token là từ tiếng Việt hợp lệ (bắt đầu bằng chữ cái, không phải số hay ký hiệu thuần)
_VALID_WORD_RE = re.compile(r"^[A-Za-zÀ-ỹ][A-Za-zÀ-ỹ_\-]*$", re.UNICODE)


def is_valid_word_token(token: str) -> bool:
    """Kiểm tra token ứng viên có phải từ vựng tiếng Việt hợp lệ hay không (loại chữ số, ký hiệu lạ)."""
    if not token or len(token) < 1:
        return False
    return bool(_VALID_WORD_RE.match(token))


def passes_pos_filter(modal_pos: tuple[str, ...], allow_proper_nouns: bool = False) -> bool:
    """Kiểm tra chuỗi nhãn từ loại phổ biến (`modal_pos`) có thỏa tiêu chuẩn cụm từ văn học không.

    Chi tiết thiết kế thực nghiệm quan trọng:
    Khi `allow_proper_nouns=True` (dùng trong Ablation A3/A3b để tắt lọc tên riêng), ta ánh xạ tạm
    nhãn `Np -> N` trước khi đối chiếu bảng `VALID_POS_PAIRS`. Làm vậy để bộ lọc POS không vô tình
    chặn mất `Np`, giúp cô lập chính xác 100% ảnh hưởng của riêng bộ lọc tên riêng!
    """
    # Loại bỏ các nhãn rác/không xác định: dấu câu (CH), thiếu nhãn (?), không phân loại (X), yếu tố phụ (Z), viết tắt (Ny)
    if not modal_pos or any(p in ("CH", "?", "X", "Z", "Ny") for p in modal_pos):
        return False
    norm_pos = tuple("N" if (allow_proper_nouns and p == "Np") else p for p in modal_pos)
    if len(norm_pos) == 2:
        # Bigram phải khớp 1 trong 34 mẫu cặp POS văn học và có ít nhất 1 thực từ cốt lõi (N/Nc/Nu/V/A/R)
        if norm_pos not in VALID_POS_PAIRS:
            return False
        return any(p in LEXICAL_CONTENT_POS for p in norm_pos)
    # Với mẫu dài hơn (m >= 3, VD: Trigram), yêu cầu có ít nhất 2 thực từ cốt lõi
    lexical_cnt = sum(1 for p in norm_pos if p in LEXICAL_CONTENT_POS)
    return lexical_cnt >= 2


def filter_candidate(
    counts: PatternCounts,
    min_support: int = 5,
    min_work_coverage: int = 2,
    filter_pos: bool = True,
    filter_proper_nouns: bool = True,
    min_len: int = 2,
    max_len: int = 2,
) -> tuple[bool, str]:
    """Chạy toàn bộ các cổng lọc chất lượng trước khi tính điểm liên kết và xếp hạng.

    Trả về `(passed, reason)` — chuỗi `reason` dùng để thống kê phễu lọc (filter funnel) từng nguyên nhân loại.
    """
    pat = counts.pattern
    if not (min_len <= len(pat) <= max_len):
        return False, "length"
    if not all(is_valid_word_token(w) for w in pat):
        return False, "non_word_token"
    if counts.sentence_support < min_support:
        return False, "min_support"
    if counts.work_coverage < min_work_coverage:
        return False, "min_work_coverage"
    if filter_proper_nouns and counts.has_proper_noun:
        return False, "proper_noun"
    if filter_pos and not passes_pos_filter(counts.modal_pos, allow_proper_nouns=not filter_proper_nouns):
        return False, "pos_filter"
    return True, "ok"
