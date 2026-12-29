"""Bước 2: Trích xuất văn bản theo từng trang từ 48 tệp PDF bằng PyMuPDF,
chuẩn hóa Unicode NFC, giữ nguyên văn bản gốc kèm số trang (page provenance),
và tách câu văn xuôi tiếng Việt một cách tất định (deterministic).

Đầu vào: data/corpus/metadata.csv và 48 tệp data/pdfs/<author>/<work_id>.pdf
Đầu ra:  data/corpus/sentences.jsonl và data/corpus/extraction_log.json
"""

from __future__ import annotations

import csv
import json
import re
import unicodedata
from pathlib import Path
from typing import Any

import pymupdf

from src.config import CORPUS_DIR, DATA_DIR, ensure_dirs

# Danh sách từ viết tắt có dấu chấm cuối nhưng KHÔNG phải kết thúc câu (tránh tách câu nhầm)
_ABBREV_RE = re.compile(r"\b(?:ThS|TS|PGS|GS|Mr|Mrs|Ms|Dr|St|Tp|TP|Tr|tr|Q|P|H|v\.v|etc)\.$", re.I)


def normalize_unicode_nfc(text: str) -> str:
    """Chuẩn hóa chuỗi về dạng Unicode NFC (dựng sẵn) nhưng vẫn giữ nguyên dấu thanh,
    dấu câu và hư từ tiếng Việt (không xóa stopword hay dấu tiếng Việt).
    """
    text = unicodedata.normalize("NFC", text)
    # Thay khoảng trắng không ngắt dòng (\u00a0) bằng dấu cách chuẩn và gom khoảng trắng thừa
    text = text.replace("\u00a0", " ")
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


def extract_pdf_pages(pdf_path: Path, work_title: str = "") -> list[dict[str, Any]]:
    """Trích xuất văn bản từng trang của tệp PDF qua PyMuPDF, đồng thời loại bỏ
    chân trang ('Trang 1', 'Trang 2'...) và tiêu đề/nguồn ở đầu trang 1.

    Trả về danh sách dict: {page_num, raw_text, normalized_text, extraction_status}.
    """
    pages_out: list[dict[str, Any]] = []
    doc = pymupdf.open(str(pdf_path))
    try:
        for page_idx in range(len(doc)):
            page = doc[page_idx]
            raw_text = page.get_text("text")
            # Ghi nhận rõ nếu gặp trang rỗng hoặc PDF scan không có lớp text
            if not raw_text or not raw_text.strip():
                pages_out.append({
                    "page_num": page_idx + 1,
                    "raw_text": "",
                    "normalized_text": "",
                    "extraction_status": "empty_text_layer",
                })
                continue

            lines = [ln.strip() for ln in raw_text.splitlines()]
            cleaned_lines: list[str] = []
            for li, ln in enumerate(lines):
                if not ln:
                    continue
                # Loại bỏ dòng số trang ở chân trang ("Trang 1", "Trang 2", ...)
                if re.fullmatch(r"Trang\s+\d+", ln):
                    continue
                # Loại bỏ tiêu đề tác phẩm và dòng siêu dữ liệu Wikisource ở 4 dòng đầu của trang 1
                if page_idx == 0 and li < 4:
                    if work_title and normalize_unicode_nfc(ln) == normalize_unicode_nfc(work_title):
                        continue
                    if ln.startswith("Tác giả:") and "Nguồn:" in ln:
                        continue
                    if ln.startswith("https://vi.wikisource.org/"):
                        continue
                cleaned_lines.append(ln)

            # Ghép lại các dòng bị ngắt xuống hàng trong trang và chuẩn hóa NFC
            joined = " ".join(cleaned_lines)
            normalized = normalize_unicode_nfc(joined)
            pages_out.append({
                "page_num": page_idx + 1,
                "raw_text": raw_text,
                "normalized_text": normalized,
                "extraction_status": "ok",
            })
    finally:
        # Luôn đóng tài liệu PDF để giải phóng tài nguyên hệ điều hành
        doc.close()
    return pages_out


def split_vietnamese_sentences(text: str) -> list[str]:
    """Bộ tách câu dựa trên luật (tất định) thiết kế riêng cho văn xuôi văn học tiếng Việt."""
    if not text or not text.strip():
        return []
    text = normalize_unicode_nfc(text)

    # Tách sau dấu kết thúc câu (. ! ? …), có thể kèm ngoặc đóng, theo sau là khoảng trắng
    # và ký tự bắt đầu câu mới (chữ hoa có dấu, ngoặc mở, gạch đầu dòng lời thoại, chữ số)
    parts = re.split(
        r'(?<=[.!?…])(?:["”»)\]]+)?\s+(?=[A-ZÀÁÂÃÈÉÊÌÍÒÓÔÕÙÚĂĐĨŨƠƯẠ-Ỹ"“«(\[\-–—\d])',
        text,
    )
    sentences: list[str] = []
    buf = ""
    for part in parts:
        p = part.strip()
        if not p:
            continue
        if buf:
            # Nếu đoạn trước kết thúc bằng từ viết tắt (VD: "TS.", "v.v.") thì nối liền thay vì ngắt câu
            if _ABBREV_RE.search(buf):
                buf = f"{buf} {p}"
                continue
            sentences.append(buf)
            buf = p
        else:
            buf = p
    if buf:
        sentences.append(buf)

    # Lọc bỏ các mảnh vụn suy biến không có chữ cái (chỉ giữ câu chứa tối thiểu 2 chữ cái)
    final: list[str] = []
    for s in sentences:
        if len(re.findall(r"[A-Za-zÀ-ỹ]", s)) >= 2:
            final.append(s)
    return final


def run_step02() -> list[dict[str, Any]]:
    """Chạy Bước 2 cho toàn bộ 48 tệp PDF: trích xuất theo trang, tách câu và xuất sentences.jsonl."""
    ensure_dirs()
    meta_csv = CORPUS_DIR / "metadata.csv"
    with meta_csv.open("r", encoding="utf-8-sig") as f:
        works = list(csv.DictReader(f))

    all_sentences: list[dict[str, Any]] = []
    extraction_log: list[dict[str, Any]] = []
    sent_counter = 0

    for w in works:
        work_id = w["work_id"]
        author_id = w["author_id"]
        author_name = w["author_name"]
        title = w["title"]
        split = w["split"]
        pdf_path = DATA_DIR / w["pdf_path"]

        pages = extract_pdf_pages(pdf_path, work_title=title)
        work_sent_count = 0
        ok_pages = 0
        for pg in pages:
            if pg["extraction_status"] != "ok":
                continue
            ok_pages += 1
            sents = split_vietnamese_sentences(pg["normalized_text"])
            for s_idx_in_page, s_text in enumerate(sents):
                sent_counter += 1
                work_sent_count += 1
                # Mỗi bản ghi câu lưu đủ thông tin tác phẩm, tập chia (train/dev/test) và số trang PDF
                all_sentences.append({
                    "sent_id": f"{work_id}_s{work_sent_count:04d}",
                    "global_idx": sent_counter - 1,
                    "work_id": work_id,
                    "author_id": author_id,
                    "author_name": author_name,
                    "work_title": title,
                    "split": split,
                    "page_num": pg["page_num"],
                    "sent_idx_in_page": s_idx_in_page,
                    "raw_text": s_text,
                    "normalized_text": normalize_unicode_nfc(s_text),
                })

        # Ghi nhật ký trích xuất cho từng tác phẩm để kiểm tra chất lượng đầu vào
        extraction_log.append({
            "work_id": work_id,
            "author_id": author_id,
            "split": split,
            "pdf_pages": len(pages),
            "ok_pages": ok_pages,
            "sentence_count": work_sent_count,
        })

    # Lưu toàn bộ 12.451 câu theo định dạng JSON Lines (mỗi dòng 1 câu)
    sents_path = CORPUS_DIR / "sentences.jsonl"
    with sents_path.open("w", encoding="utf-8") as f:
        for rec in all_sentences:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    (CORPUS_DIR / "extraction_log.json").write_text(
        json.dumps(extraction_log, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"[Step 2] Extracted {len(all_sentences)} sentences across {len(works)} PDF works -> {sents_path}")
    return all_sentences


if __name__ == "__main__":
    run_step02()
