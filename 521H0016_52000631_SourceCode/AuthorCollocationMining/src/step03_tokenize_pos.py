"""Bước 3: Tách từ tiếng Việt (word segmentation) và gán nhãn từ loại (POS tagging)
bằng công cụ VnCoreNLP-1.2 (`-annotators wseg,pos`).

Điểm kỹ thuật quan trọng:
- Bảo toàn cả dạng gốc (`orig_form`), dạng viết thường để so khớp (`match_form`),
  nhãn từ loại VLSP2013 (`pos`), cờ dấu câu (`is_punct`) và cờ tên riêng (`is_proper_noun`).
- Dùng token ranh giới `_SENTINEL = "ZZZSENTBOUNDARYZZZ"` giữa các câu để tránh việc
  bộ tách câu nội bộ của VnCoreNLP chẻ câu thoại làm lệch chỉ số ánh xạ 1-1 với `sentences.jsonl`.
"""

from __future__ import annotations

import json
import re
import subprocess
import tempfile
import unicodedata
from pathlib import Path
from typing import Any

from src.config import (
    CORPUS_DIR,
    PROCESSED_DIR,
    PROPER_NOUN_POS,
    PUNCT_POS,
    VNCORENLP_DIR,
    VNCORENLP_JAR,
    ensure_dirs,
)

# Biểu thức chính quy phát hiện token thuần dấu câu/ký hiệu ngay cả khi bộ gán nhãn POS gán chưa chuẩn
_PUNCT_ONLY_RE = re.compile(r"^[\W_]+$", re.UNICODE)
_HAS_LETTER_RE = re.compile(r"[A-Za-zÀ-ỹ]", re.UNICODE)

# Token đánh dấu ranh giới câu đặt trên dòng riêng sau mỗi câu khi truyền vào VnCoreNLP.
# Nếu VnCoreNLP tự chẻ 1 câu dài thành 2 câu con, bộ phân tích CoNLL vẫn gom đủ chúng về lại đúng 1 câu gốc.
_SENTINEL = "ZZZSENTBOUNDARYZZZ"


def is_punctuation_token(form: str, pos: str) -> bool:
    """Trả về True nếu token là dấu câu hoặc ký hiệu phi từ vựng (không chứa chữ cái)."""
    if pos in PUNCT_POS:
        return True
    cleaned = form.replace("_", "")
    if not cleaned or _PUNCT_ONLY_RE.match(cleaned) or not _HAS_LETTER_RE.search(cleaned):
        return True
    return False


def _parse_vncorenlp_conll(conll_text: str, expected_count: int) -> list[list[dict[str, Any]]]:
    """Phân tích đầu ra định dạng CoNLL của VnCoreNLP, tách lại đúng từng câu dựa vào `_SENTINEL`.

    Kiểm tra nghiêm ngặt `len(grouped) == expected_count` để đảm bảo không lệch bất kỳ câu nào.
    """
    grouped: list[list[dict[str, Any]]] = []
    current: list[dict[str, Any]] = []

    for line in conll_text.splitlines():
        line = line.strip()
        if not line:
            continue
        # Định dạng CoNLL của VnCoreNLP: <chỉ số>\t<từ đã tách>\t<nhãn POS>\t...
        parts = line.split("\t")
        if len(parts) < 3:
            continue
        form = unicodedata.normalize("NFC", parts[1].lstrip("\ufeff"))
        pos = parts[2].strip()
        # Gặp token ranh giới -> chốt danh sách token của câu hiện tại và mở câu kế tiếp
        if form == _SENTINEL:
            grouped.append(current)
            current = []
            continue
        punct = is_punctuation_token(form, pos)
        # Chỉ đánh dấu tên riêng khi nhãn là Np và không phải dấu câu
        proper = (pos in PROPER_NOUN_POS) and not punct
        current.append({
            "token_idx": len(current),  # Vị trí chỉ số gốc trong câu (kể cả dấu câu, dùng tính gap)
            "orig_form": form,          # Dạng gốc từ VnCoreNLP (từ ghép nối bằng dấu '_', VD: bóng_tối)
            "match_form": form.lower(), # Dạng chữ thường chuẩn hóa để so khớp mẫu
            "pos": pos,
            "is_punct": punct,
            "is_proper_noun": proper,
        })

    if current:
        grouped.append(current)

    # Khẳng định khớp 1-1 số lượng câu; lệch dù chỉ 1 câu cũng dừng báo lỗi ngay
    if len(grouped) != expected_count:
        raise RuntimeError(
            f"VnCoreNLP sentence alignment mismatch: got {len(grouped)}, expected {expected_count}"
        )
    return grouped


def annotate_sentences_vncorenlp(
    sentence_texts: list[str],
    vncorenlp_dir: Path = VNCORENLP_DIR,
    vncorenlp_jar: Path = VNCORENLP_JAR,
    batch_size: int = 2500,
) -> list[list[dict[str, Any]]]:
    """Chạy `VnCoreNLP-1.2.jar` (`wseg,pos`) theo từng lô (mặc định 2.500 câu/lô) qua tiến trình Java.

    Dùng `subprocess.run` với danh sách tham số (không dùng shell string) và mã hóa UTF-8 không BOM.
    """
    if not sentence_texts:
        return []
    if not vncorenlp_jar.exists():
        raise FileNotFoundError(f"VnCoreNLP jar not found at {vncorenlp_jar}")

    all_results: list[list[dict[str, Any]]] = []
    # Sử dụng thư mục tạm tự động dọn dẹp sau khi xử lý xong các lô
    with tempfile.TemporaryDirectory(prefix="vncorenlp_batch_") as tmp_str:
        tmp_dir = Path(tmp_str)
        for start in range(0, len(sentence_texts), batch_size):
            batch = sentence_texts[start : start + batch_size]
            fin = tmp_dir / f"in_{start}.txt"
            fout = tmp_dir / f"out_{start}.txt"

            # Chèn dòng _SENTINEL ngay sau mỗi câu để bảo toàn tuyệt đối ranh giới câu gốc
            lines: list[str] = []
            for s in batch:
                clean_s = s.replace("\r", " ").replace("\n", " ").strip()
                lines.append(clean_s)
                lines.append(_SENTINEL)
            fin.write_text("\n".join(lines) + "\n", encoding="utf-8")

            # Gọi JVM cấp tối đa 2 GB RAM, đặt cwd tại thư mục VnCoreNLP để JVM tự tìm thấy thư mục models/
            cmd = [
                "java",
                "-Xmx2g",
                "-jar",
                str(vncorenlp_jar),
                "-fin",
                str(fin),
                "-fout",
                str(fout),
                "-annotators",
                "wseg,pos",
            ]
            proc = subprocess.run(
                cmd,
                cwd=str(vncorenlp_dir),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )
            if proc.returncode != 0 or not fout.exists():
                raise RuntimeError(
                    f"VnCoreNLP failed (rc={proc.returncode}): {proc.stderr[:600]}"
                )

            conll_text = fout.read_text(encoding="utf-8")
            parsed = _parse_vncorenlp_conll(conll_text, expected_count=len(batch))
            all_results.extend(parsed)

    return all_results


def run_step03() -> list[dict[str, Any]]:
    """Chạy Bước 3 cho toàn bộ 12.451 câu từ `sentences.jsonl` và lưu kết quả vào `tokens.jsonl`."""
    ensure_dirs()
    sents_path = CORPUS_DIR / "sentences.jsonl"
    sentences = [json.loads(ln) for ln in sents_path.read_text(encoding="utf-8").splitlines() if ln.strip()]

    print(f"[Step 3] Running VnCoreNLP-1.2 (wseg,pos) on {len(sentences)} sentences...")
    texts = [s["normalized_text"] for s in sentences]
    annotated = annotate_sentences_vncorenlp(texts)

    out_records: list[dict[str, Any]] = []
    total_tokens = 0
    total_word_tokens = 0
    for s_rec, tok_list in zip(sentences, annotated):
        total_tokens += len(tok_list)
        total_word_tokens += sum(1 for t in tok_list if not t["is_punct"])
        out_records.append({
            "sent_id": s_rec["sent_id"],
            "global_idx": s_rec["global_idx"],
            "work_id": s_rec["work_id"],
            "author_id": s_rec["author_id"],
            "author_name": s_rec["author_name"],
            "work_title": s_rec["work_title"],
            "split": s_rec["split"],
            "page_num": s_rec["page_num"],
            "raw_text": s_rec["raw_text"],
            "tokens": tok_list,
        })

    tokens_path = CORPUS_DIR / "tokens.jsonl"
    with tokens_path.open("w", encoding="utf-8") as f:
        for rec in out_records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    # Lưu bảng thống kê nhanh tổng số câu, tổng số token và số token từ
    summary = {
        "annotator": "VnCoreNLP-1.2 (wseg, pos)",
        "total_sentences": len(out_records),
        "total_tokens": total_tokens,
        "total_word_tokens": total_word_tokens,
    }
    (PROCESSED_DIR / "tokenization_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(
        f"[Step 3] Done: {len(out_records)} sentences, {total_tokens} tokens "
        f"({total_word_tokens} word tokens) -> {tokens_path}"
    )
    return out_records


if __name__ == "__main__":
    run_step03()
