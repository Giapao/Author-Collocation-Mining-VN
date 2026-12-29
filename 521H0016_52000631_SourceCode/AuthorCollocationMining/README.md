# Khai phá các cụm từ đặc trưng cho tác giả trong văn bản văn học tiếng Việt bằng phương pháp khai phá mẫu tuần tự có ràng buộc

**Author-Specific Collocation Mining from Vietnamese Literary Text Using Constrained Sequential Pattern Mining**

- **Trường:** Đại học Tôn Đức Thắng — Khoa Công nghệ Thông tin (Ngành Khoa học Máy tính)
- **Môn học:** Dự án Công nghệ Thông tin (HK1 / 2026–2027)
- **Sinh viên thực hiện:**
  - Ngô Công Chính (`521H0016`)
  - Nguyễn Gia Bảo (`52000631`)
- **Giảng viên hướng dẫn:** TS. Nguyễn Chí Thiện

---

## 1. Cấu trúc mã nguồn

```text
├── README.md
├── requirements.txt
├── pytest.ini
├── configs/
│   └── experiment_config.json         # Cấu hình thực nghiệm cố định để tái lập
├── src/
│   ├── config.py                      # Đường dẫn, bộ nhãn POS, tham số hệ thống
│   ├── step01_collect_corpus.py       # Thu thập 48 tác phẩm Public Domain từ Wikisource + xuất PDF
│   ├── step02_extract_preprocess.py   # Trích xuất PDF (PyMuPDF), chuẩn hóa Unicode NFC, tách câu
│   ├── step03_tokenize_pos.py         # Tách từ & gán nhãn POS bằng VnCoreNLP-1.2
│   ├── step04_split_seqdb.py          # Chia train/dev/test theo TÁC PHẨM + tạo Sequence DB SPMF
│   ├── step05_spmf_miner.py           # Khai phá mẫu tuần tự có ràng buộc CM-SPAM (SPMF 2.64)
│   ├── step06_counting.py             # Phép đếm chính xác 3 đại lượng (c_a, f_a, w_a) và không gian sự kiện E_g
│   ├── step07_filters.py              # Bộ lọc độ dài, khoảng cách, từ loại POS, tên riêng Np, độ phủ tác phẩm
│   ├── step08_association.py          # Tính PMI và Dunning Log-Likelihood Ratio (G²) + mở rộng trigram
│   ├── step09_author_score.py         # Smoothed Log-Odds A_a(p) và Monroe et al. (2008) Fightin' Words z-score
│   ├── step10_ranking.py              # Lọc & xếp hạng hai tầng Top-k kèm trích dẫn chứng ngữ cảnh
│   ├── step11_experiments.py          # Chạy B0–B2, Ablation A1–A3, khảo sát gap/c_min, đánh giá Held-out, vẽ biểu đồ
│   └── run_pipeline.py                # Điều phối chạy toàn bộ quy trình 12 bước
├── tests/
│   ├── test_counting_and_constraints.py
│   ├── test_scoring.py
│   └── test_spmf_and_leakage.py
└── app/
    └── streamlit_app.py               # Ứng dụng Web tra cứu Top-k, đối chứng, phân tích trực tiếp PDF/text
```

---

## 2. Yêu cầu môi trường & Cài đặt

- **Python:** 3.10 – 3.12
- **Java:** JDK 17 hoặc JDK 21 (`java -version`) để chạy `VnCoreNLP-1.2.jar` và `spmf.jar` (SPMF 2.64).
- Đặt `tools/spmf/spmf.jar` (SPMF 2.64) và `tools/VnCoreNLP/` (`VnCoreNLP-1.2.jar` + thư mục `models/`) tại thư mục gốc dự án.

```bash
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

---

## 3. Chạy kiểm thử đơn vị (Unit & Integration Tests)

Bộ kiểm thử bao gồm đầy đủ 6 ca kiểm tra phép đếm & chống rò rỉ dữ liệu, đối chiếu ví dụ số chuẩn (PMI, G², Log-Odds) và đối chiếu trực tiếp SPMF CM-SPAM:

```bash
pytest -v
```

---

## 4. Chạy toàn bộ pipeline và thực nghiệm

```bash
# Chạy toàn bộ từ bước 1 đến bước 11:
python -m src.run_pipeline

# Hoặc chạy lại phần thực nghiệm từ dữ liệu đã tiền xử lý:
python -m src.run_pipeline --experiments-only
```

Kết quả bảng số liệu được lưu tại `results/tables/` và biểu đồ tại `results/figures/`.

---

## 5. Khởi chạy Ứng dụng Web Demo (Bước 12)

```bash
streamlit run app/streamlit_app.py
```

Mở trình duyệt tại `http://localhost:8501` để:
1. Tra cứu danh sách Top-k cụm từ đặc trưng theo từng tác giả và cấu hình thực nghiệm (B0–B2, A1–A3), xem câu dẫn chứng gốc (Train & Held-out Test).
2. Quan sát bảng so sánh hiệu năng, kết quả khảo sát `max_gap` / `c_min` và đánh giá Held-out.
3. Kiểm tra danh mục provenance của 48 tác phẩm văn học Public Domain.
4. Tải lên tệp PDF/TXT hoặc dán đoạn văn bản tiếng Việt để phân tích trực tiếp bằng PyMuPDF + VnCoreNLP-1.2.
