"""Cấu hình đường dẫn, siêu dữ liệu tác giả, bộ nhãn từ loại và tham số mặc định cho toàn bộ pipeline."""

from dataclasses import dataclass, field
from pathlib import Path

# Thư mục gốc của dự án (thư mục cha của thư mục src/)
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# --- Các thư mục lưu trữ dữ liệu đầu vào và trung gian ---
DATA_DIR = PROJECT_ROOT / "data"
RAW_HTML_DIR = DATA_DIR / "raw_html"         # Lưu cache HTML tải từ Wikisource
PDF_DIR = DATA_DIR / "pdfs"                  # Lưu 48 tệp PDF nguồn chuẩn Unicode
CORPUS_DIR = DATA_DIR / "corpus"             # Lưu metadata.csv, sentences.jsonl, tokens.jsonl
PROCESSED_DIR = DATA_DIR / "processed"       # Lưu Sequence DB (.spmf) và kết quả SPMF thô

# --- Các thư mục lưu kết quả thực nghiệm ---
RESULTS_DIR = PROJECT_ROOT / "results"
TABLES_DIR = RESULTS_DIR / "tables"          # Các bảng CSV và tệp JSON dẫn chứng Top-k
FIGURES_DIR = RESULTS_DIR / "figures"        # Các biểu đồ chất lượng cao 300 DPI
SCREENSHOTS_DIR = RESULTS_DIR / "screenshots"

# --- Đường dẫn các công cụ Java bên ngoài (SPMF 2.64 và VnCoreNLP-1.2) ---
TOOLS_DIR = PROJECT_ROOT / "tools"
SPMF_JAR = TOOLS_DIR / "spmf" / "spmf.jar"
VNCORENLP_DIR = TOOLS_DIR / "VnCoreNLP"
VNCORENLP_JAR = VNCORENLP_DIR / "VnCoreNLP-1.2.jar"

# Thư mục lưu cấu hình đóng băng để đảm bảo tính tái lập thực nghiệm
CONFIGS_DIR = PROJECT_ROOT / "configs"

# Ánh xạ mã tác giả (author_id) sang tên hiển thị tiếng Việt có dấu
AUTHOR_NAMES = {
    "thach_lam": "Thạch Lam",
    "nam_cao": "Nam Cao",
    "ngo_tat_to": "Ngô Tất Tố",
    "ho_bieu_chanh": "Hồ Biểu Chánh",
}

# Siêu dữ liệu chi tiết của 4 tác giả (năm sinh-mất, phong cách, trạng thái bản quyền Public Domain)
AUTHOR_META = {
    "thach_lam": {
        "name": "Thạch Lam",
        "years": "1910–1942",
        "style": "Lãng mạn, trữ tình tinh tế (Tự Lực Văn Đoàn)",
        "pd_note": "Public Domain tại Việt Nam (mất năm 1942, quá 50 năm theo Luật SHTT)",
    },
    "nam_cao": {
        "name": "Nam Cao",
        "years": "1915–1951",
        "style": "Hiện thực phê phán, phân tích tâm lý xã hội Bắc Bộ",
        "pd_note": "Public Domain tại Việt Nam (mất năm 1951, quá 50 năm theo Luật SHTT)",
    },
    "ngo_tat_to": {
        "name": "Ngô Tất Tố",
        "years": "1894–1954",
        "style": "Hiện thực nông thôn, phóng sự phong tục làng xã Bắc Bộ",
        "pd_note": "Public Domain tại Việt Nam (mất năm 1954, quá 50 năm theo Luật SHTT)",
    },
    "ho_bieu_chanh": {
        "name": "Hồ Biểu Chánh",
        "years": "1885–1958",
        "style": "Tiểu thuyết luân lý, văn phong khẩu ngữ Nam Bộ đầu thế kỷ XX",
        "pd_note": "Public Domain tại Việt Nam (mất năm 1958, quá 50 năm theo Luật SHTT)",
    },
}

# Nhãn dấu câu trong bộ nhãn VLSP2013 mà VnCoreNLP-1.2 sử dụng
PUNCT_POS = {"CH"}

# Tập các nhãn từ loại phổ biến trong tiếng Việt (VLSP2013)
CONTENT_POS = {"N", "Nc", "Nu", "Ny", "Nb", "V", "Vb", "A", "Ab", "R", "P", "L", "M", "E", "C"}
# Nhóm thực từ cốt lõi: Danh từ (N, Nc, Nu), Động từ (V), Tính từ (A), Phó từ (R)
# Mọi cụm collocation hợp lệ phải chứa ít nhất 1 thực từ trong tập này (tránh cặp thuần hư từ)
LEXICAL_CONTENT_POS = {"N", "Nc", "Nu", "V", "A", "R"}
# Nhãn tên riêng (nhân vật, địa danh) — dùng để loại bỏ nhiễu nhân vật gắn với từng truyện
PROPER_NOUN_POS = {"Np"}

# 34 mẫu cặp từ loại (POS templates) hợp lệ cho cụm từ văn học tiếng Việt
# Lưu ý: Cố ý không đưa "Np" vào đây; trong Ablation A3 sẽ ánh xạ tạm Np -> N để cô lập tác động của bộ lọc Np
VALID_POS_PAIRS = {
    ("N", "A"), ("N", "V"), ("N", "N"), ("Nc", "N"), ("N", "Nc"),
    ("V", "N"), ("V", "A"), ("V", "V"), ("V", "R"), ("V", "E"),
    ("A", "N"), ("A", "A"), ("A", "V"), ("A", "R"),
    ("R", "V"), ("R", "A"), ("R", "N"), ("R", "R"),
    ("P", "V"), ("P", "N"), ("P", "A"), ("P", "R"),
    ("E", "N"), ("E", "V"), ("E", "P"), ("E", "A"),
    ("L", "N"), ("L", "Nc"), ("M", "N"), ("M", "Nc"),
    ("C", "V"), ("C", "A"), ("C", "N"), ("C", "R"),
}


@dataclass
class PipelineConfig:
    """Cấu hình thực nghiệm mặc định (ứng với hệ thống đề xuất B2 đã chốt trên tập Dev)."""

    min_len: int = 2                     # Độ dài mẫu tối thiểu (bigram = 2)
    max_len: int = 2                     # Độ dài mẫu tối đa (bigram = 2; trigram = 3)
    max_gap: int = 1                     # Số token tối đa được xen giữa 2 từ liên tiếp (g=1 -> SPMF maxgap=2)
    max_span: int | None = None          # Tổng khoảng cách tối đa từ từ đầu đến từ cuối (h); None = không giới hạn
    min_support: int = 5                 # Ngưỡng hỗ trợ câu tối thiểu c_min
    min_work_coverage: int = 2           # Ngưỡng độ phủ tác phẩm tối thiểu w_min (chống cụm đơn tác phẩm)
    min_pmi: float = 1.0                 # Ngưỡng PMI tối thiểu (log2 >= 1.0 tức đồng xuất hiện >= 2 lần kỳ vọng độc lập)
    min_llr: float = 3.84                # Ngưỡng Dunning G^2 tối thiểu (giá trị tới hạn chi-bình phương bậc 1, p=0.05)
    smoothing_alpha: float = 0.5         # Hằng số làm mượt cho Smoothed Log-Odds A_a(p)
    filter_pos: bool = True              # Bật/tắt bộ lọc 34 mẫu từ loại POS (Ablation A1)
    filter_proper_nouns: bool = True     # Bật/tắt bộ lọc loại tên riêng Np (Ablation A3/A3b)
    forbid_cross_clause_punct: bool = False  # Nếu True: cấm gap bắc ngang qua dấu câu phân mệnh đề (, ; : ...)
    lowercase: bool = True               # Chuẩn hóa chữ thường khi so khớp mẫu
    top_k: int = 50                      # Số lượng cụm từ đứng đầu được xuất cho mỗi tác giả
    authors: list[str] = field(default_factory=lambda: list(AUTHOR_NAMES.keys()))


def ensure_dirs() -> None:
    """Khởi tạo toàn bộ các thư mục dữ liệu và kết quả nếu chưa tồn tại."""
    for d in [
        RAW_HTML_DIR, PDF_DIR, CORPUS_DIR, PROCESSED_DIR,
        TABLES_DIR, FIGURES_DIR, SCREENSHOTS_DIR, CONFIGS_DIR,
    ]:
        d.mkdir(parents=True, exist_ok=True)
