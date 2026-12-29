# Author-Specific Collocation Mining from Vietnamese Literary Text Using Constrained Sequential Pattern Mining

**Khai phá các cụm từ đặc trưng cho tác giả trong văn bản văn học tiếng Việt bằng phương pháp khai phá mẫu tuần tự có ràng buộc**

- **Trường:** Đại học Tôn Đức Thắng — Khoa Công nghệ Thông tin (Ngành Khoa học Máy tính — Chương trình Chất lượng cao)
- **Môn học:** Dự án Công nghệ Thông tin — Mã đề tài `504091` (HK1 / 2026–2027)
- **Nhóm sinh viên:** Ngô Công Chính (`521H0016`) & Nguyễn Gia Bảo (`52000631`)
- **Giảng viên hướng dẫn:** TS. Nguyễn Chí Thiện

---

## Tổng quan kết quả nổi bật

- **Ngữ liệu Public Domain:** 48 tác phẩm độc lập của 4 nhà văn kinh điển (**Thạch Lam, Nam Cao, Ngô Tất Tố, Hồ Biểu Chánh**) — 348 trang PDF, 12.451 câu, 210.512 token (179.524 token từ), chia chặt ở **cấp tác phẩm** (`8 Train / 2 Dev / 2 Held-out Test`).
- **Quy trình 12 bước tái lập:** PyMuPDF $\rightarrow$ VnCoreNLP-1.2 (`wseg,pos`) $\rightarrow$ SPMF 2.64 **CM-SPAM** (`maxgap = g + 1`) $\rightarrow$ Đếm chính xác 3 đại lượng `(c_a, f_a, w_a)` $\rightarrow$ PMI & Dunning $G^2$ trên không gian sự kiện $E_g$ $\rightarrow$ Xếp hạng 2 tầng bằng **Smoothed Log-Odds $A_a(p)$** & Fightin' Words z-score.
- **Hiệu quả trên tập Held-out Test (Hệ thống đề xuất B2, `g = 1`):**
  - Độ nhất quán hướng tác giả **97,5%** (**100,0% / 43 trên 43 cụm** thực sự tái xuất hiện vượt trội theo tỷ suất thực chứng thô).
  - Log-Odds trung bình tập Test **+1,965** (gấp **2,53×** đường cơ sở tần suất B0), tăng **+5,0% Ret@20** so với liền kề B1 (`g = 0`).
  - Đánh giá thủ công Top-20 (240 mẫu): **Cohen's $\kappa = 0{,}783$** (Cụm từ) & **$\kappa = 0{,}935$** (Đặc trưng tác giả).
  - Kiểm thử tự động: **14/14 ca `pytest` PASSED** (bao gồm đối chiếu SPMF live và chống rò rỉ tập Test).

---

## Cấu trúc kho lưu trữ

| Thư mục / Tệp | Mô tả |
|---|---|
| [`BaoCao_HoanChinh_521H0016_52000631_VI.md`](BaoCao_HoanChinh_521H0016_52000631_VI.md) | Báo cáo đầy đủ 6 chương + Phụ lục 48 tác phẩm bằng tiếng Việt (Markdown) |
| [`NguyenChiThien_521H0016_52000631.docx`](NguyenChiThien_521H0016_52000631.docx) | Báo cáo cuối kỳ tiếng Anh (Word `.docx`) |
| [`521H0016_52000631_Poster_EN.pptx`](521H0016_52000631_Poster_EN.pptx) | Poster A1 trình bày hội đồng (PowerPoint `.pptx`) |
| [`KeHoachThucHien_521H0016_52000631.xlsx`](KeHoachThucHien_521H0016_52000631.xlsx) | Kế hoạch thực hiện đồ án theo tuần |
| [`521H0016_52000631_SourceCode/AuthorCollocationMining/`](521H0016_52000631_SourceCode/AuthorCollocationMining/) | Toàn bộ mã nguồn Python (đã chú thích tiếng Việt chi tiết), bộ test `pytest` và Web App Streamlit |
| [`data/corpus/`](data/corpus/) & [`data/pdfs/`](data/pdfs/) | 48 tác phẩm văn học Public Domain (`.pdf`, `.txt`, `metadata.csv`, `extraction_log.json`) |
| [`data/experiment_results/`](data/experiment_results/) | Toàn bộ bảng số liệu CSV và gói JSON dẫn chứng Top-k của 9 cấu hình (B0–B2, A1–A3b, Trigram) |
| [`data/figures/`](data/figures/) & [`data/webapp_screenshots/`](data/webapp_screenshots/) | 7 biểu đồ thực nghiệm 300 DPI và ảnh chụp giao diện 4 tab Web App Streamlit |

Xem hướng dẫn cài đặt và khởi chạy chi tiết tại [`521H0016_52000631_SourceCode/AuthorCollocationMining/README.md`](521H0016_52000631_SourceCode/AuthorCollocationMining/README.md).
