"""Bước 5: Khai phá mẫu tuần tự có ràng buộc khoảng cách (Constrained SPM) bằng SPMF CM-SPAM.

Các điểm kỹ thuật cốt lõi (Báo cáo Mục 2.3 và 3.4):
1. Quy đổi tham số khoảng cách: trong bài toán, `g` là số token tối đa xen giữa 2 từ liên tiếp;
   trong SPMF CM-SPAM, `maxgap = 1` tương ứng liền kề (`g = 0`), nên luôn truyền `spmf_maxgap = g + 1`.
2. Gọi `spmf.jar` bằng `subprocess.run(cmd_list)` (không dùng shell string) để đảm bảo an toàn.
3. Chống lỗi làm tròn lên (ceiling rounding) của Java: SPMF tính `ceil(rel_minsup * N)`, nên trừ
   epsilon `1e-6` trước khi chia `N` để không làm rơi mất các mẫu biên có đúng `c_min` câu hỗ trợ.
"""

from __future__ import annotations

import math
import re
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path

from src.config import SPMF_JAR

# Biểu thức chính quy bóc tách thời gian chạy (ms), bộ nhớ đỉnh (MB) và số mẫu thô từ stdout của SPMF
_TIME_RE = re.compile(r"Total time\s*~\s*(\d+)\s*ms")
_MEM_RE = re.compile(r"Max memory \(mb\)\s*:\s*([0-9.]+)")
_PAT_CNT_RE = re.compile(r"Frequent sequences count\s*:\s*(\d+)")


@dataclass
class SPMFRunStats:
    """Lưu thống kê chi tiết một lần chạy thuật toán CM-SPAM (dùng cho bảng hiệu năng và Dev sweep)."""

    algorithm: str
    num_sequences: int            # Tổng số câu |D_a| trong tệp .spmf đầu vào
    min_support_count: int        # Ngưỡng hỗ trợ câu tuyệt đối c_min
    rel_minsup: float             # Ngưỡng hỗ trợ tương đối truyền vào CLI SPMF
    min_len: int                  # Độ dài mẫu tối thiểu (m_min)
    max_len: int                  # Độ dài mẫu tối đa (m_max)
    gap_g: int                    # Số token xen giữa tối đa (g)
    spmf_maxgap: int              # Tham số maxgap thực tế truyền cho SPMF (= g + 1)
    raw_pattern_count: int        # Tổng số mẫu thô SPMF sinh ra (gồm cả mẫu chứa <PUNCT>/<OOV>)
    valid_word_pattern_count: int # Số mẫu từ hợp lệ sau khi loại <PUNCT>/<OOV> và kiểm tra >= c_min
    wall_time_sec: float          # Thời gian thực đo bằng đồng hồ Python (gồm khởi chạy JVM)
    spmf_time_ms: int | None      # Thời gian thuật toán do chính SPMF báo cáo (ms)
    peak_memory_mb: float | None  # Bộ nhớ RAM đỉnh do SPMF báo cáo (MB)


def parse_spmf_output(
    out_path: Path,
    id_to_token: dict[int, str],
    excluded_ids: set[int] = frozenset({1, 2}),
) -> dict[tuple[str, ...], dict[str, object]]:
    """Đọc tệp kết quả của SPMF CM-SPAM (mỗi dòng dạng: `id1 -1 id2 -1 #SUP: k #SID: ...`).

    Tự động loại bỏ mọi mẫu có chứa mã giữ chỗ bị cấm (`<PUNCT> = 1`, `<OOV> = 2`)
    và giải mã các ID số nguyên còn lại về tuple các từ tiếng Việt.
    """
    patterns: dict[tuple[str, ...], dict[str, object]] = {}
    if not out_path.exists():
        return patterns

    for line in out_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or "#SUP:" not in line:
            continue
        # Tách phần dãy ID mẫu (trước #SUP:) và phần hỗ trợ + danh sách câu (#SUP: ... #SID: ...)
        pat_part, rest = line.split("#SUP:", 1)
        item_ids: list[int] = []
        for tok in pat_part.strip().split():
            if tok in ("-1", "-2"):
                continue
            item_ids.append(int(tok))

        # Bỏ qua nếu mẫu rỗng hoặc chứa bất kỳ ID dấu câu / OOV nào
        if not item_ids or any(iid in excluded_ids for iid in item_ids):
            continue

        sup_str = rest.strip()
        sids: list[int] = []
        if "#SID:" in sup_str:
            sup_num_str, sid_part = sup_str.split("#SID:", 1)
            sup_val = int(sup_num_str.strip())
            sids = [int(x) for x in sid_part.strip().split() if x.isdigit()]
        else:
            sup_val = int(sup_str.split()[0])

        pattern_tokens = tuple(id_to_token[iid] for iid in item_ids)
        patterns[pattern_tokens] = {
            "spmf_sup": sup_val,   # Số câu chứa mẫu (c_a) do CM-SPAM báo cáo
            "spmf_sids": sids,     # Danh sách chỉ số câu (SID) xuất hiện mẫu
        }
    return patterns


def run_cm_spam(
    spmf_input_path: Path,
    spmf_output_path: Path,
    num_sequences: int,
    id_to_token: dict[int, str],
    min_support_count: int = 5,
    min_len: int = 2,
    max_len: int = 2,
    max_gap: int = 1,
    spmf_jar: Path = SPMF_JAR,
    excluded_ids: set[int] = frozenset({1, 2}),
) -> tuple[dict[tuple[str, ...], dict[str, object]], SPMFRunStats]:
    """Thực thi SPMF CM-SPAM qua Java subprocess, giải mã ứng viên và ghi nhận chỉ số hiệu năng."""
    if not spmf_jar.exists():
        raise FileNotFoundError(f"SPMF jar not found at {spmf_jar}")
    if num_sequences <= 0:
        raise ValueError("num_sequences must be positive")

    # SPMF tính ngưỡng nguyên nội bộ bằng ceil(rel_minsup * num_sequences).
    # Nếu chia thẳng c_min / N, sai số dấu phẩy động có thể làm ceil() nhảy lên c_min + 1.
    # Trừ đi 1e-6 giúp đảm bảo ceil() luôn rơi đúng vào c_min (sau đó lọc chặt lại ở Python).
    rel_minsup = max(1e-9, (min_support_count - 1e-6) / float(num_sequences))
    # Quy đổi ràng buộc khoảng cách sang tham số CM-SPAM: g=0 (liền kề) -> maxgap=1; g=1 -> maxgap=2
    spmf_maxgap = max_gap + 1

    spmf_output_path.parent.mkdir(parents=True, exist_ok=True)
    # Cấu trúc tham số CLI chuẩn của CM-SPAM:
    # run CM-SPAM <input> <output> <rel_minsup> <min_len> <max_len> <required_items=""> <maxgap> <output_sids=true>
    cmd = [
        "java",
        "-Xmx2g",
        "-jar",
        str(spmf_jar),
        "run",
        "CM-SPAM",
        str(spmf_input_path),
        str(spmf_output_path),
        f"{rel_minsup:.10f}",
        str(min_len),
        str(max_len),
        "",
        str(spmf_maxgap),
        "true",
    ]
    t0 = time.perf_counter()
    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    elapsed = time.perf_counter() - t0
    if proc.returncode != 0:
        raise RuntimeError(
            f"SPMF CM-SPAM failed (rc={proc.returncode}):\nSTDOUT: {proc.stdout}\nSTDERR: {proc.stderr}"
        )

    # Bóc tách thông số thời gian và bộ nhớ từ nhật ký stdout của SPMF
    stdout = proc.stdout
    m_time = _TIME_RE.search(stdout)
    m_mem = _MEM_RE.search(stdout)
    m_cnt = _PAT_CNT_RE.search(stdout)

    patterns = parse_spmf_output(spmf_output_path, id_to_token, excluded_ids=excluded_ids)
    # Lọc chắc chắn ngưỡng tuyệt đối `spmf_sup >= min_support_count` sau bước điều chỉnh epsilon
    filtered_patterns = {
        p: info for p, info in patterns.items() if int(info["spmf_sup"]) >= min_support_count
    }

    stats = SPMFRunStats(
        algorithm="CM-SPAM (SPMF 2.64)",
        num_sequences=num_sequences,
        min_support_count=min_support_count,
        rel_minsup=rel_minsup,
        min_len=min_len,
        max_len=max_len,
        gap_g=max_gap,
        spmf_maxgap=spmf_maxgap,
        raw_pattern_count=int(m_cnt.group(1)) if m_cnt else len(patterns),
        valid_word_pattern_count=len(filtered_patterns),
        wall_time_sec=round(elapsed, 4),
        spmf_time_ms=int(m_time.group(1)) if m_time else None,
        peak_memory_mb=round(float(m_mem.group(1)), 2) if m_mem else None,
    )
    return filtered_patterns, stats
