"""Bước 6: Bộ khớp vị trí chính xác (positional embedding matcher), đếm tách biệt 3 đại lượng
(c_a, f_a, w_a) và xây dựng không gian sự kiện cặp từ E_g.

Tại sao cần Bước 6 dù SPMF đã trả về #SUP?
1. Gộp ứng viên từ tất cả các tác giả rồi đếm lại trên mọi tác giả giúp lấy chính xác số đếm
   ở nhóm đối chứng (tránh nhầm mẫu dưới ngưỡng c_min bên tác giả khác là bằng 0).
2. Tách biệt rạch ròi 3 đại lượng:
   - c_a(p): Hỗ trợ cấp câu (sentence support) — dùng cho SPMF và Smoothed Log-Odds A_a(p).
   - f_a(p): Tổng số lần xuất hiện hợp lệ (occurrence count, tính cả khớp chồng lấp) — dùng làm n11 trên E_g.
   - w_a(p): Độ phủ tác phẩm (work coverage) — số tác phẩm phân biệt có chứa mẫu p.
3. Ghi nhận thêm chuỗi từ loại phổ biến nhất (`modal_pos`) và tỷ lệ dính tên riêng (`proper_noun_ratio`).
"""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import Any

# Tập dấu câu ngắt mệnh đề — dùng khi bật tùy chọn nâng cao `forbid_cross_clause_punct=True`
CLAUSE_PUNCT = {",", ";", ":", "—", "–", "(", ")", "[", "]"}


@dataclass
class PatternCounts:
    """Kết quả thống kê chính xác của một mẫu tuần tự p trên một tập câu."""

    pattern: tuple[str, ...]
    sentence_support: int     # c_a(p): số câu chứa ít nhất 1 lần khớp hợp lệ
    occurrence_count: int     # f_a(p): tổng số phép nhúng hợp lệ (tính cả các lần lặp trong cùng 1 câu)
    work_coverage: int        # w_a(p): số tác phẩm độc lập (work_id phân biệt) chứa mẫu
    work_ids: tuple[str, ...] # Danh sách work_id đã xuất hiện mẫu
    modal_pos: tuple[str, ...] # Chuỗi nhãn từ loại (POS) xuất hiện nhiều nhất của mẫu
    has_proper_noun: bool     # Cờ đánh dấu mẫu mang tên riêng (nếu modal_pos có Np hoặc np_ratio >= 0.5)
    proper_noun_ratio: float  # Tỷ lệ lần xuất hiện có chứa ít nhất 1 token gán nhãn Np


def find_embeddings_in_sentence(
    tokens: list[dict[str, Any]],
    pattern: tuple[str, ...],
    max_gap: int,
    max_span: int | None = None,
    forbid_cross_clause_punct: bool = False,
    lowercase: bool = True,
) -> list[tuple[int, ...]]:
    """Tìm TẤT CẢ các bộ chỉ số vị trí hợp lệ I = (i_1, ..., i_m) của mẫu `pattern` trong 1 câu.

    Các ràng buộc bắt buộc (Báo cáo Công thức 2.1 & 2.3):
      - Thứ tự tăng nghiêm ngặt trong cùng câu: 0 <= i_1 < ... < i_m < len(tokens)
      - Ràng buộc khoảng cách (max_gap g): 0 <= i_{j+1} - i_j - 1 <= max_gap với mọi j
      - Ràng buộc tổng độ trải (max_span h): i_m - i_1 + 1 <= max_span (nếu được truyền)
      - Mọi vị trí khớp phải là token từ (không được là dấu câu)
      - Nếu `forbid_cross_clause_punct=True`: không có dấu ngắt mệnh đề nằm giữa 2 vị trí liên tiếp
    Lưu ý: Đếm đầy đủ mọi phép nhúng hợp lệ (kể cả khớp chồng lấp nhau).
    """
    m = len(pattern)
    n = len(tokens)
    if m == 0 or n < m:
        return []

    forms = [t["match_form"] if lowercase else t["orig_form"] for t in tokens]
    is_punct = [bool(t["is_punct"]) for t in tokens]
    origs = [t["orig_form"] for t in tokens]

    # Với từng thành phần u_j của mẫu, thu danh sách vị trí xuất hiện (loại bỏ dấu câu)
    pos_lists: list[list[int]] = []
    for u in pattern:
        positions = [idx for idx in range(n) if not is_punct[idx] and forms[idx] == u]
        if not positions:
            return []  # Chỉ cần 1 từ trong mẫu không có mặt trong câu -> chắc chắn 0 khớp
        pos_lists.append(positions)

    embeddings: list[tuple[int, ...]] = []

    def _has_clause_punct_between(i_left: int, i_right: int) -> bool:
        """Kiểm tra xem giữa hai vị trí i_left và i_right có chứa dấu ngắt mệnh đề không."""
        for k in range(i_left + 1, i_right):
            if origs[k] in CLAUSE_PUNCT:
                return True
        return False

    def _dfs(depth: int, chosen: list[int]) -> None:
        """Duyệt quay lui (DFS) sinh mọi bộ vị trí tăng dần thỏa ràng buộc max_gap và max_span."""
        if depth == m:
            if max_span is not None and (chosen[-1] - chosen[0] + 1) > max_span:
                return
            embeddings.append(tuple(chosen))
            return

        prev_pos = chosen[-1]
        # Vị trí kế tiếp hợp lệ phải nằm trong đoạn [prev_pos + 1, prev_pos + max_gap + 1]
        min_next = prev_pos + 1
        max_next = prev_pos + max_gap + 1
        for nxt in pos_lists[depth]:
            if nxt < min_next:
                continue
            if nxt > max_next:
                break  # Danh sách pos_lists đã tăng dần nên có thể dừng sớm
            if forbid_cross_clause_punct and _has_clause_punct_between(prev_pos, nxt):
                continue
            chosen.append(nxt)
            _dfs(depth + 1, chosen)
            chosen.pop()

    for start_pos in pos_lists[0]:
        _dfs(1, [start_pos])

    return embeddings


def count_patterns_exact(
    sentences: list[dict[str, Any]],
    candidate_patterns: set[tuple[str, ...]] | list[tuple[str, ...]],
    max_gap: int,
    max_span: int | None = None,
    forbid_cross_clause_punct: bool = False,
    lowercase: bool = True,
) -> dict[tuple[str, ...], PatternCounts]:
    """Đếm chính xác 3 đại lượng (c_a, f_a, w_a), modal POS và tỷ lệ Np cho tập mẫu ứng viên.

    Gồm 2 nhánh thực thi:
    - Nhánh tối ưu cho bigram (m=2, max_span=None): duyệt 1 lượt O(T * (g + 1)), chạy < 1 giây.
    - Nhánh tổng quát (m >= 3 như Trigram, hoặc có max_span): dùng chỉ mục đảo + `find_embeddings_in_sentence`.
    """
    candidates = set(candidate_patterns)
    if not candidates:
        return {}

    lengths = {len(p) for p in candidates}
    c_sup: dict[tuple[str, ...], int] = {p: 0 for p in candidates}
    f_occ: dict[tuple[str, ...], int] = {p: 0 for p in candidates}
    w_sets: dict[tuple[str, ...], set[str]] = {p: set() for p in candidates}
    pos_counters: dict[tuple[str, ...], Counter[tuple[str, ...]]] = {p: Counter() for p in candidates}
    np_hits: dict[tuple[str, ...], int] = {p: 0 for p in candidates}

    if lengths == {2} and max_span is None:
        # --- NHÁNH NHANH O(T * (g + 1)) CHO BIGRAM (m = 2) ---
        for sent in sentences:
            toks = sent["tokens"]
            work_id = sent["work_id"]
            n = len(toks)
            # Tập hợp các mẫu đã xuất hiện trong câu này (đảm bảo mỗi câu chỉ cộng tối đa +1 vào c_a)
            seen_in_sent: set[tuple[str, ...]] = set()
            for i in range(n):
                ti = toks[i]
                if ti["is_punct"]:
                    continue
                fi = ti["match_form"] if lowercase else ti["orig_form"]
                # Duyệt tối đa g + 1 vị trí tiếp theo; lưu ý dấu câu vẫn chiếm 1 vị trí j
                upper = min(n, i + max_gap + 2)
                for j in range(i + 1, upper):
                    tj = toks[j]
                    if forbid_cross_clause_punct and tj["orig_form"] in CLAUSE_PUNCT:
                        break
                    if tj["is_punct"]:
                        continue
                    fj = tj["match_form"] if lowercase else tj["orig_form"]
                    pat = (fi, fj)
                    if pat in candidates:
                        f_occ[pat] += 1  # Cộng mọi lần khớp hợp lệ vào f_a
                        seen_in_sent.add(pat)
                        pos_counters[pat][(ti["pos"], tj["pos"])] += 1
                        if ti.get("is_proper_noun") or tj.get("is_proper_noun"):
                            np_hits[pat] += 1
            # Cập nhật hỗ trợ câu c_a và tập tác phẩm w_a (mỗi câu tối đa +1 cho c_a)
            for pat in seen_in_sent:
                c_sup[pat] += 1
                w_sets[pat].add(work_id)
    else:
        # --- NHÁNH TỔNG QUÁT CHO MẪU DÀI (m >= 3, VD: TRIGRAM) HOẶC CÓ MAX_SPAN ---
        # Dựng chỉ mục đảo theo từ đầu tiên của mẫu để chỉ gọi DFS cho các ứng viên có khả năng xuất hiện
        by_first: dict[str, list[tuple[str, ...]]] = defaultdict(list)
        for p in candidates:
            by_first[p[0]].append(p)

        for sent in sentences:
            toks = sent["tokens"]
            work_id = sent["work_id"]
            word_forms_in_sent = {
                (t["match_form"] if lowercase else t["orig_form"])
                for t in toks
                if not t["is_punct"]
            }
            # Tiền lọc nhanh: chỉ giữ mẫu mà mọi thành phần từ đều có mặt trong câu
            active_pats: list[tuple[str, ...]] = []
            for wf in word_forms_in_sent:
                if wf in by_first:
                    for p in by_first[wf]:
                        if all(u in word_forms_in_sent for u in p):
                            active_pats.append(p)
            for pat in active_pats:
                embs = find_embeddings_in_sentence(
                    toks,
                    pat,
                    max_gap=max_gap,
                    max_span=max_span,
                    forbid_cross_clause_punct=forbid_cross_clause_punct,
                    lowercase=lowercase,
                )
                if embs:
                    c_sup[pat] += 1           # Mỗi câu chỉ cộng 1 vào c_a
                    f_occ[pat] += len(embs)   # Cộng tổng số phép nhúng vào f_a
                    w_sets[pat].add(work_id)  # Tập hợp tự loại trùng work_id cho w_a
                    for emb in embs:
                        pos_tup = tuple(toks[idx]["pos"] for idx in emb)
                        pos_counters[pat][pos_tup] += 1
                        if any(toks[idx].get("is_proper_noun") for idx in emb):
                            np_hits[pat] += 1

    # Tổng hợp kết quả PatternCounts cho từng ứng viên
    out: dict[tuple[str, ...], PatternCounts] = {}
    for pat in candidates:
        occ = f_occ[pat]
        if pos_counters[pat]:
            # Chọn chuỗi từ loại xuất hiện nhiều nhất (modal POS) làm đại diện cho mẫu
            modal_pos = pos_counters[pat].most_common(1)[0][0]
        else:
            modal_pos = tuple("?" for _ in pat)
        np_ratio = (np_hits[pat] / occ) if occ > 0 else 0.0
        # Mẫu bị đánh dấu mang tên riêng nếu modal POS chứa Np HOẶC >= 50% lần xuất hiện dính nhãn Np
        has_np = ("Np" in modal_pos) or (np_ratio >= 0.5)
        out[pat] = PatternCounts(
            pattern=pat,
            sentence_support=c_sup[pat],
            occurrence_count=occ,
            work_coverage=len(w_sets[pat]),
            work_ids=tuple(sorted(w_sets[pat])),
            modal_pos=modal_pos,
            has_proper_noun=has_np,
            proper_noun_ratio=round(np_ratio, 4),
        )
    return out


@dataclass
class BigramEventSpace:
    """Không gian sự kiện cặp từ đồng nhất E_g trên một tập câu (Báo cáo Mục 3.5).

    Định nghĩa: E_g là tập mọi cặp vị trí từ hợp lệ (i, j) trong cùng một câu thỏa 1 <= j - i <= g + 1.
    Mọi ô trong bảng tiếp liên 2x2 (n11, n10, n01, n00) và tổng N = |E_g| đều được tính từ CÙNG E_g,
    đảm bảo toán học chặt chẽ: n11 = f_a(x, y), mọi ô >= 0, và n11 + n10 + n01 + n00 == N.
    """

    total_events: int                     # N = |E_g|: tổng số cặp sự kiện hợp lệ
    pair_counts: Counter[tuple[str, str]] # Đếm cặp (x, y) -> n11
    left_counts: Counter[str]             # Đếm biên trái (x làm phần tử đứng trước) -> n1.
    right_counts: Counter[str]            # Đếm biên phải (y làm phần tử đứng sau) -> n.1

    def contingency_table(self, x: str, y: str) -> tuple[int, int, int, int, int]:
        """Trả về bảng tiếp liên 2x2 (n11, n10, n01, n00, N) cho cặp (x, y) từ không gian E_g."""
        n11 = self.pair_counts.get((x, y), 0)
        n1_dot = self.left_counts.get(x, 0)
        n_dot1 = self.right_counts.get(y, 0)
        n10 = n1_dot - n11
        n01 = n_dot1 - n11
        n00 = self.total_events - n11 - n10 - n01
        return n11, n10, n01, n00, self.total_events


def build_bigram_event_space(
    sentences: list[dict[str, Any]],
    max_gap: int,
    forbid_cross_clause_punct: bool = False,
    lowercase: bool = True,
) -> BigramEventSpace:
    """Dựng không gian sự kiện cặp từ E_g cho tập câu đầu vào với ràng buộc `max_gap` g."""
    pair_counts: Counter[tuple[str, str]] = Counter()
    left_counts: Counter[str] = Counter()
    right_counts: Counter[str] = Counter()
    total = 0

    for sent in sentences:
        toks = sent["tokens"]
        n = len(toks)
        for i in range(n):
            ti = toks[i]
            if ti["is_punct"]:
                continue
            fi = ti["match_form"] if lowercase else ti["orig_form"]
            upper = min(n, i + max_gap + 2)
            for j in range(i + 1, upper):
                tj = toks[j]
                if forbid_cross_clause_punct and tj["orig_form"] in CLAUSE_PUNCT:
                    break
                if tj["is_punct"]:
                    continue
                fj = tj["match_form"] if lowercase else tj["orig_form"]
                # Ghi nhận đồng thời cặp (x, y), biên trái x, biên phải y và tổng N trên cùng 1 sự kiện
                pair_counts[(fi, fj)] += 1
                left_counts[fi] += 1
                right_counts[fj] += 1
                total += 1

    return BigramEventSpace(
        total_events=total,
        pair_counts=pair_counts,
        left_counts=left_counts,
        right_counts=right_counts,
    )
