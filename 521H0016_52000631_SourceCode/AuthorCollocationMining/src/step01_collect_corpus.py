"""Bước 1: Thu thập 48 tác phẩm văn học Public Domain từ Wikisource tiếng Việt,
xuất ra 48 tệp PDF chuẩn Unicode (có đánh số trang) và lập bảng nguồn gốc metadata.csv.

Lý do thiết kế:
- Toàn bộ 4 tác giả đều đã mất quá 50 năm (hợp pháp Public Domain theo Luật SHTT).
- Tiểu thuyết dài (Hồ Biểu Chánh, Lều chõng, Tắt đèn) chỉ trích 2–3 chương đầu để quy mô
  tương đương truyện ngắn của Thạch Lam và Nam Cao, tránh 1 tác phẩm dài áp đảo toàn bộ corpus.
- Chuẩn hóa đầu ra thành PDF nhúng font Unicode TTF giúp Bước 2 kiểm thử trọn vẹn luồng
  trích xuất PDF (PyMuPDF) và gắn số trang cố định phục vụ tra cứu câu dẫn chứng.
"""

from __future__ import annotations

import csv
import json
import re
import time
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import quote

import requests
from bs4 import BeautifulSoup
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

from src.config import (
    AUTHOR_META,
    CORPUS_DIR,
    PDF_DIR,
    RAW_HTML_DIR,
    ensure_dirs,
)

# API chính thức của MediaWiki (Wikisource tiếng Việt) để lấy HTML đã phân tích sạch
WIKISOURCE_API = "https://vi.wikisource.org/w/api.php"
HEADERS = {
    "User-Agent": "TDTU-AuthorCollocationMining/1.0 (https://tdtu.edu.vn; academic-nlp-project)"
}

# Danh mục cố định 48 tác phẩm văn xuôi độc lập (4 tác giả x 12 tác phẩm = 8 train / 2 dev / 2 test)
# Quan trọng: Phân chia tập được cố định ngay ở CẤP TÁC PHẨM (work-level) để chống Topic Confusion và rò rỉ dữ liệu.
CORPUS_MANIFEST: list[dict[str, Any]] = [
    # --- THẠCH LAM (1910–1942, Public Domain) ---
    {"work_id": "tl_01", "author_id": "thach_lam", "title": "Hai đứa trẻ", "year": "1938", "split": "train", "pages": ["Hai đứa trẻ"]},
    {"work_id": "tl_02", "author_id": "thach_lam", "title": "Dưới bóng hoàng lan", "year": "1942", "split": "train", "pages": ["Dưới bóng hoàng lan"]},
    {"work_id": "tl_03", "author_id": "thach_lam", "title": "Gió lạnh đầu mùa", "year": "1937", "split": "train", "pages": ["Gió lạnh đầu mùa"]},
    {"work_id": "tl_04", "author_id": "thach_lam", "title": "Nhà mẹ Lê", "year": "1937", "split": "train", "pages": ["Nhà mẹ Lê"]},
    {"work_id": "tl_05", "author_id": "thach_lam", "title": "Cô hàng xén", "year": "1942", "split": "train", "pages": ["Cô hàng xén"]},
    {"work_id": "tl_06", "author_id": "thach_lam", "title": "Một cơn giận", "year": "1937", "split": "train", "pages": ["Một cơn giận"]},
    {"work_id": "tl_07", "author_id": "thach_lam", "title": "Đói", "year": "1937", "split": "train", "pages": ["Đói"]},
    {"work_id": "tl_08", "author_id": "thach_lam", "title": "Sợi tóc", "year": "1942", "split": "train", "pages": ["Sợi tóc (truyện ngắn)"]},
    {"work_id": "tl_09", "author_id": "thach_lam", "title": "Nắng trong vườn", "year": "1938", "split": "dev", "pages": ["Nắng trong vườn"]},
    {"work_id": "tl_10", "author_id": "thach_lam", "title": "Tối ba mươi", "year": "1942", "split": "dev", "pages": ["Tối ba mươi"]},
    {"work_id": "tl_11", "author_id": "thach_lam", "title": "Trở về", "year": "1937", "split": "test", "pages": ["Trở về"]},
    {"work_id": "tl_12", "author_id": "thach_lam", "title": "Trong bóng tối buổi chiều", "year": "1938", "split": "test", "pages": ["Trong bóng tối buổi chiều"]},

    # --- NAM CAO (1915–1951, Public Domain) ---
    {"work_id": "nc_01", "author_id": "nam_cao", "title": "Một bữa no", "year": "1943", "split": "train", "pages": ["Một bữa no"]},
    {"work_id": "nc_02", "author_id": "nam_cao", "title": "Lão Hạc", "year": "1943", "split": "train", "pages": ["Lão Hạc"]},
    {"work_id": "nc_03", "author_id": "nam_cao", "title": "Chí Phèo", "year": "1941", "split": "train", "pages": ["Chí Phèo"]},
    {"work_id": "nc_04", "author_id": "nam_cao", "title": "Đời thừa", "year": "1943", "split": "train", "pages": ["Đời thừa"]},
    {"work_id": "nc_05", "author_id": "nam_cao", "title": "Trăng sáng", "year": "1942", "split": "train", "pages": ["Trăng sáng"]},
    {"work_id": "nc_06", "author_id": "nam_cao", "title": "Nghèo", "year": "1940", "split": "train", "pages": ["Nghèo"]},
    {"work_id": "nc_07", "author_id": "nam_cao", "title": "Một đám cưới", "year": "1944", "split": "train", "pages": ["Một đám cưới"]},
    {"work_id": "nc_08", "author_id": "nam_cao", "title": "Dì Hảo", "year": "1942", "split": "train", "pages": ["Dì Hảo"]},
    {"work_id": "nc_09", "author_id": "nam_cao", "title": "Tư cách mõ", "year": "1943", "split": "dev", "pages": ["Tư cách mõ"]},
    {"work_id": "nc_10", "author_id": "nam_cao", "title": "Mua nhà", "year": "1943", "split": "dev", "pages": ["Mua nhà"]},
    {"work_id": "nc_11", "author_id": "nam_cao", "title": "Đôi mắt", "year": "1948", "split": "test", "pages": ["Đôi mắt (Nam Cao)"]},
    {"work_id": "nc_12", "author_id": "nam_cao", "title": "Trẻ con không được ăn thịt chó", "year": "1943", "split": "test", "pages": ["Trẻ con không được ăn thịt chó"]},

    # --- NGÔ TẤT TỐ (1894–1954, Public Domain) ---
    {"work_id": "ntt_01", "author_id": "ngo_tat_to", "title": "Việc làng: Con gà thờ", "year": "1940", "split": "train", "pages": ["Việc làng/Con gà thờ"]},
    {"work_id": "ntt_02", "author_id": "ngo_tat_to", "title": "Việc làng: Cái án ông cụ", "year": "1940", "split": "train", "pages": ["Việc làng/Cái án ông cụ"]},
    {"work_id": "ntt_03", "author_id": "ngo_tat_to", "title": "Việc làng: Cỗ oản tuần sóc", "year": "1940", "split": "train", "pages": ["Việc làng/Cỗ oản tuần sóc"]},
    {"work_id": "ntt_04", "author_id": "ngo_tat_to", "title": "Việc làng: Góc chiếu giữa đình", "year": "1940", "split": "train", "pages": ["Việc làng/Góc chiếu giữa đình"]},
    {"work_id": "ntt_05", "author_id": "ngo_tat_to", "title": "Việc làng: Miếng thịt giỗ hậu", "year": "1940", "split": "train", "pages": ["Việc làng/Miếng thịt giỗ hậu"]},
    {"work_id": "ntt_06", "author_id": "ngo_tat_to", "title": "Việc làng: Một tiệc ăn vạ", "year": "1940", "split": "train", "pages": ["Việc làng/Một tiệc ăn vạ"]},
    {"work_id": "ntt_07", "author_id": "ngo_tat_to", "title": "Việc làng: Nghệ thuật băm thịt gà", "year": "1940", "split": "train", "pages": ["Việc làng/Nghệ thuật băm thịt gà"]},
    {"work_id": "ntt_08", "author_id": "ngo_tat_to", "title": "Lều chõng (Chương 1–3)", "year": "1939", "split": "train", "pages": ["Lều chõng/Chương 1", "Lều chõng/Chương 2", "Lều chõng/Chương 3"]},
    {"work_id": "ntt_09", "author_id": "ngo_tat_to", "title": "Việc làng: Một đám vào ngôi", "year": "1940", "split": "dev", "pages": ["Việc làng/Một đám vào ngôi"]},
    {"work_id": "ntt_10", "author_id": "ngo_tat_to", "title": "Việc làng: Đôi giày mất dạy", "year": "1940", "split": "dev", "pages": ["Việc làng/Đôi giày mất dạy"]},
    {"work_id": "ntt_11", "author_id": "ngo_tat_to", "title": "Tắt đèn (Chương I–III)", "year": "1939", "split": "test", "pages": ["Tắt đèn/I", "Tắt đèn/II", "Tắt đèn/III"]},
    {"work_id": "ntt_12", "author_id": "ngo_tat_to", "title": "Việc làng: Món nợ chung thân", "year": "1940", "split": "test", "pages": ["Việc làng/Món nợ chung thân"]},

    # --- HỒ BIỂU CHÁNH (1885–1958, Public Domain) ---
    {"work_id": "hbc_01", "author_id": "ho_bieu_chanh", "title": "Con nhà nghèo (Chương 1–2)", "year": "1930", "split": "train", "pages": ["Con nhà nghèo/Chương một", "Con nhà nghèo/Chương hai"]},
    {"work_id": "hbc_02", "author_id": "ho_bieu_chanh", "title": "Cha con nghĩa nặng (Chương I–II)", "year": "1929", "split": "train", "pages": ["Cha con nghĩa nặng/Chương I", "Cha con nghĩa nặng/Chương II"]},
    {"work_id": "hbc_03", "author_id": "ho_bieu_chanh", "title": "Bỏ vợ (Chương 1–2)", "year": "1933", "split": "train", "pages": ["Bỏ vợ/Chương 1", "Bỏ vợ/Chương 2"]},
    {"work_id": "hbc_04", "author_id": "ho_bieu_chanh", "title": "Bỏ chồng (Chương 1–2)", "year": "1938", "split": "train", "pages": ["Bỏ chồng/Chương 1", "Bỏ chồng/Chương 2"]},
    {"work_id": "hbc_05", "author_id": "ho_bieu_chanh", "title": "Khóc thầm (Chương I–II)", "year": "1929", "split": "train", "pages": ["Khóc thầm/Chương I", "Khóc thầm/Chương II"]},
    {"work_id": "hbc_06", "author_id": "ho_bieu_chanh", "title": "Lạc đường (Chương I–II)", "year": "1932", "split": "train", "pages": ["Lạc đường/Chương I", "Lạc đường/Chương II"]},
    {"work_id": "hbc_07", "author_id": "ho_bieu_chanh", "title": "Cười gượng (Chương I–II)", "year": "1935", "split": "train", "pages": ["Cười gượng/Chương I", "Cười gượng/Chương II"]},
    {"work_id": "hbc_08", "author_id": "ho_bieu_chanh", "title": "Cư Kỉnh (Chương 1–2)", "year": "1941", "split": "train", "pages": ["Cư Kỉnh/Chương 1", "Cư Kỉnh/Chương 2"]},
    {"work_id": "hbc_09", "author_id": "ho_bieu_chanh", "title": "Hai vợ (Chương 1–2)", "year": "1939", "split": "dev", "pages": ["Hai vợ/Chương 1", "Hai vợ/Chương 2"]},
    {"work_id": "hbc_10", "author_id": "ho_bieu_chanh", "title": "Nợ tình (Chương I–II)", "year": "1937", "split": "dev", "pages": ["Nợ tình/Chương I", "Nợ tình/Chương II"]},
    {"work_id": "hbc_11", "author_id": "ho_bieu_chanh", "title": "Ai làm được (Chương I–II)", "year": "1912", "split": "test", "pages": ["Ai làm được/Chương I", "Ai làm được/Chương II"]},
    {"work_id": "hbc_12", "author_id": "ho_bieu_chanh", "title": "Lòng dạ đàn bà (Chương 1–2)", "year": "1930", "split": "test", "pages": ["Lòng dạ đàn bà/Chương 1", "Lòng dạ đàn bà/Chương 2"]},
]


def _register_unicode_fonts() -> tuple[str, str]:
    """Đăng ký font chữ TrueType Unicode (Times New Roman / Arial) cho ReportLab
    để văn bản tiếng Việt trong tệp PDF không bị lỗi dấu khi xuất và trích xuất lại.
    """
    font_regular = Path(r"C:\Windows\Fonts\times.ttf")
    font_bold = Path(r"C:\Windows\Fonts\timesbd.ttf")
    if not font_regular.exists():
        # Dự phòng dùng Arial nếu hệ thống không có Times New Roman
        font_regular = Path(r"C:\Windows\Fonts\arial.ttf")
        font_bold = Path(r"C:\Windows\Fonts\arialbd.ttf")
    pdfmetrics.registerFont(TTFont("VietSerif", str(font_regular)))
    pdfmetrics.registerFont(TTFont("VietSerifBold", str(font_bold)))
    return "VietSerif", "VietSerifBold"


def fetch_wikisource_page_html(page_title: str, cache_dir: Path) -> str:
    """Tải nội dung HTML của một trang Wikisource thông qua MediaWiki API và lưu đệm (cache) cục bộ."""
    # Tạo tên tệp cache an toàn bằng cách chuyển sang ASCII không dấu
    safe_name = re.sub(r"[^a-zA-Z0-9_\-]+", "_", unicodedata.normalize("NFKD", page_title).encode("ascii", "ignore").decode())
    cache_path = cache_dir / f"{safe_name}.html"
    if cache_path.exists():
        return cache_path.read_text(encoding="utf-8")

    # Thử lại tối đa 3 lần nếu mạng chập chờn hoặc API tạm giới hạn tốc độ
    for attempt in range(3):
        resp = requests.get(
            WIKISOURCE_API,
            params={
                "action": "parse",
                "page": page_title,
                "prop": "text",
                "format": "json",
                "redirects": 1,
            },
            headers=HEADERS,
            timeout=25,
        )
        if resp.status_code == 200:
            data = resp.json()
            if "parse" in data and "text" in data["parse"]:
                html = data["parse"]["text"]["*"]
                cache_path.write_text(html, encoding="utf-8")
                time.sleep(0.35)  # Giãn nhịp gửi request lịch sự với máy chủ Wikisource
                return html
            raise ValueError(f"Wikisource page not found or empty: {page_title} -> {data.get('error')}")
        time.sleep(1.0 * (attempt + 1))
    raise RuntimeError(f"Failed to fetch Wikisource page after 3 attempts: {page_title}")


def extract_clean_paragraphs(html: str) -> list[str]:
    """Lọc bỏ khung điều hướng, bảng bản quyền, chú thích cuối trang của Wikisource
    và chỉ giữ lại các đoạn văn xuôi thuần túy của tác phẩm.
    """
    soup = BeautifulSoup(html, "html.parser")
    root = soup.find("div", class_="mw-parser-output") or soup

    # Danh sách bộ chọn CSS chứa phần khung thừa (boilerplate) của Wikisource cần loại bỏ
    remove_selectors = [
        "div#headerContainer",
        "div.ws-header",
        "table.headertemplate",
        "div.noprint",
        "div.licenseContainer",
        "div.prp-pages-output > div.noprint",
        "div#toc",
        "div.toc",
        "span.mw-editsection",
        "sup.reference",
        "ol.references",
        "div.reflist",
        "table.metadata",
        "div.catlinks",
        "div.navbox",
        "table.navbox",
        "div.ws-noexport",
        "style",
        "script",
    ]
    for sel in remove_selectors:
        for tag in root.select(sel):
            tag.decompose()

    # Loại bỏ thêm các bảng điều hướng đầu/cuối chương ("Chương trước", "Chương sau", bản quyền...)
    for tbl in root.find_all("table"):
        txt = tbl.get_text(" ", strip=True)
        if any(k in txt for k in ["Phạm vi công cộng", "Chương trước", "Chương sau", "Wikisource", "←", "→", "Tác gia:"]):
            tbl.decompose()

    paragraphs: list[str] = []
    for p in root.find_all(["p", "dd"]):
        # Bỏ qua đoạn nằm trong các thẻ cha thuộc nhóm header/footer/license/nav
        if p.find_parent(class_=re.compile(r"(license|header|footer|nav|noprint|ws-noexport)", re.I)):
            continue
        text = p.get_text(" ", strip=True)
        text = unicodedata.normalize("NFC", text)  # Đưa về chuẩn dựng sẵn Unicode NFC
        text = re.sub(r"\s+", " ", text).strip()
        if not text:
            continue
        # Loại bỏ các dòng thông báo bản quyền / biên tập của Wikisource
        if any(
            marker in text
            for marker in [
                "Phạm vi công cộng",
                "Luật Sở hữu trí tuệ",
                "Wikisource",
                "tác phẩm này thuộc phạm vi",
                "Tác phẩm này thuộc phạm vi",
                "Bản quyền",
            ]
        ):
            continue
        # Loại bỏ các dòng chỉ chứa ký tự ngăn cách chương (***, ---, số La Mã...)
        if re.fullmatch(r"[\*\-\—\–\.\s\dIVXLC]+", text):
            continue
        paragraphs.append(text)

    return paragraphs


def write_work_pdf(
    pdf_path: Path,
    title: str,
    author_name: str,
    year: str,
    source_url: str,
    paragraphs: list[str],
    font_regular: str,
    font_bold: str,
) -> None:
    """Xuất danh sách đoạn văn thành tệp PDF khổ A4 nhúng font Unicode có chân trang đánh số trang."""
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=A4,
        leftMargin=2.2 * cm,
        rightMargin=2.2 * cm,
        topMargin=2.2 * cm,
        bottomMargin=2.2 * cm,
        title=title,
        author=author_name,
    )
    # Định dạng tiêu đề, dòng nguồn gốc và nội dung đoạn văn
    title_style = ParagraphStyle(
        "WorkTitle",
        fontName=font_bold,
        fontSize=15,
        leading=20,
        alignment=TA_CENTER,
        spaceAfter=6,
    )
    meta_style = ParagraphStyle(
        "WorkMeta",
        fontName=font_regular,
        fontSize=10,
        leading=14,
        alignment=TA_CENTER,
        spaceAfter=14,
    )
    body_style = ParagraphStyle(
        "WorkBody",
        fontName=font_regular,
        fontSize=11.5,
        leading=16.5,
        alignment=TA_JUSTIFY,
        firstLineIndent=18,
        spaceAfter=6,
    )

    def _escape(s: str) -> str:
        """Thoát các ký tự XML đặc biệt (&, <, >) trước khi đưa vào Paragraph của ReportLab."""
        return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    story = [
        Paragraph(_escape(title), title_style),
        Paragraph(_escape(f"Tác giả: {author_name} ({year}) | Nguồn: {source_url}"), meta_style),
        Spacer(1, 4),
    ]
    for para in paragraphs:
        story.append(Paragraph(_escape(para), body_style))

    def _draw_footer(canvas, doc_obj):
        """Vẽ chân trang 'Trang <số>' ở cuối mỗi trang (sẽ được Bước 2 lọc bỏ khi trích xuất)."""
        canvas.saveState()
        canvas.setFont(font_regular, 8.5)
        canvas.drawCentredString(A4[0] / 2.0, 1.2 * cm, f"Trang {doc_obj.page}")
        canvas.restoreState()

    doc.build(story, onFirstPage=_draw_footer, onLaterPages=_draw_footer)


def collect_all_works() -> list[dict[str, Any]]:
    """Chạy toàn bộ Bước 1: tải 48 tác phẩm, tạo 48 PDF, lưu bản raw_texts và xuất metadata.csv/json."""
    ensure_dirs()
    font_regular, font_bold = _register_unicode_fonts()
    downloaded_at = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    records: list[dict[str, Any]] = []
    for item in CORPUS_MANIFEST:
        work_id = item["work_id"]
        author_id = item["author_id"]
        author_name = AUTHOR_META[author_id]["name"]
        title = item["title"]
        year = item["year"]
        split = item["split"]
        pages = item["pages"]

        # Gom tất cả các trang/chương thuộc cùng một tác phẩm
        all_paras: list[str] = []
        urls: list[str] = []
        for page_title in pages:
            html = fetch_wikisource_page_html(page_title, RAW_HTML_DIR)
            paras = extract_clean_paragraphs(html)
            all_paras.extend(paras)
            urls.append(f"https://vi.wikisource.org/wiki/{quote(page_title.replace(' ', '_'))}")

        # Kiểm tra an toàn: nếu tác phẩm có quá ít đoạn (< 5) thì báo lỗi sớm
        if len(all_paras) < 5:
            raise RuntimeError(f"Too few paragraphs extracted for {work_id} ({title}): {len(all_paras)}")

        # Xuất tệp PDF nguồn chuẩn Unicode
        primary_url = urls[0]
        pdf_rel = Path("pdfs") / author_id / f"{work_id}.pdf"
        pdf_abs = PDF_DIR / author_id / f"{work_id}.pdf"
        write_work_pdf(
            pdf_path=pdf_abs,
            title=title,
            author_name=author_name,
            year=year,
            source_url=primary_url,
            paragraphs=all_paras,
            font_regular=font_regular,
            font_bold=font_bold,
        )

        # Lưu thêm bản văn bản thô (.txt) để tiện đối soát (audit) song song với PDF
        raw_txt_dir = CORPUS_DIR / "raw_texts" / author_id
        raw_txt_dir.mkdir(parents=True, exist_ok=True)
        raw_txt_path = raw_txt_dir / f"{work_id}.txt"
        raw_txt_path.write_text("\n".join(all_paras), encoding="utf-8")

        # Ghi nhận đầy đủ siêu dữ liệu nguồn gốc (provenance) của tác phẩm
        char_count = sum(len(p) for p in all_paras)
        word_approx = sum(len(p.split()) for p in all_paras)
        records.append({
            "work_id": work_id,
            "author_id": author_id,
            "author_name": author_name,
            "title": title,
            "year": year,
            "edition": "Wikisource tiếng Việt (bản số hóa công cộng)",
            "source_url": " ; ".join(urls),
            "downloaded_at": downloaded_at,
            "license_status": AUTHOR_META[author_id]["pd_note"],
            "split": split,
            "pdf_path": str(pdf_rel).replace("\\", "/"),
            "paragraph_count": len(all_paras),
            "char_count": char_count,
            "approx_syllables": word_approx,
        })
        print(f"[OK] {work_id:6s} | {author_name:14s} | {split:5s} | {len(all_paras):3d} paras | ~{word_approx:5d} syls | {title}")

    # Xuất bảng provenance ra cả định dạng CSV (UTF-8 BOM để mở đẹp trong Excel) và JSON
    meta_csv = CORPUS_DIR / "metadata.csv"
    with meta_csv.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(records[0].keys()))
        writer.writeheader()
        writer.writerows(records)

    (CORPUS_DIR / "metadata.json").write_text(
        json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"\nSaved {len(records)} works metadata to {meta_csv}")
    return records


if __name__ == "__main__":
    collect_all_works()
