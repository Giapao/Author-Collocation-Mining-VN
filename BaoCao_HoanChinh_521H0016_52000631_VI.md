<div align="center">

**TỔNG LIÊN ĐOÀN LAO ĐỘNG VIỆT NAM**
**TRƯỜNG ĐẠI HỌC TÔN ĐỨC THẮNG**
**KHOA CÔNG NGHỆ THÔNG TIN**

---

### BÁO CÁO DỰ ÁN CÔNG NGHỆ THÔNG TIN

# KHAI PHÁ CÁC CỤM TỪ ĐẶC TRƯNG CHO TÁC GIẢ TRONG VĂN BẢN VĂN HỌC TIẾNG VIỆT BẰNG PHƯƠNG PHÁP KHAI PHÁ MẪU TUẦN TỰ CÓ RÀNG BUỘC

*(Author-Specific Collocation Mining from Vietnamese Literary Text Using Constrained Sequential Pattern Mining)*

---

**Ngành:** Khoa học Máy tính (Chương trình Chất lượng cao)
**Mã đề tài:** 504091 — Học kỳ 1, Năm học 2026–2027

**Nhóm sinh viên thực hiện:**
- **Ngô Công Chính** — MSSV: `521H0016` (Nhóm trưởng)
- **Nguyễn Gia Bảo** — MSSV: `52000631`

**Giảng viên hướng dẫn:**
- **TS. Nguyễn Chí Thiện**

*TP. Hồ Chí Minh, tháng 12 năm 2026*

</div>

---

## LỜI CẢM ƠN

Nhóm sinh viên xin bày tỏ lòng biết ơn chân thành và sâu sắc đến **TS. Nguyễn Chí Thiện**, Giảng viên hướng dẫn đề tài, vì sự chỉ dẫn tận tâm, tác phong nghiên cứu nghiêm túc và những góp ý phương pháp luận quý báu trong suốt quá trình thực hiện môn học Dự án Công nghệ Thông tin — từ giai đoạn định hình bài toán, thiết kế quy trình 12 bước ở Báo cáo Giữa kỳ cho đến giai đoạn kiểm chứng thực nghiệm và hoàn thiện sản phẩm phần mềm cuối kỳ.

Nhóm cũng xin gửi lời cảm ơn đến Quý Thầy/Cô Khoa Công nghệ Thông tin, Trường Đại học Tôn Đức Thắng đã trang bị cho chúng em nền tảng kiến thức vững chắc về Khoa học Máy tính, Khai phá Dữ liệu và Xử lý Ngôn ngữ Tự nhiên. Cuối cùng, nhóm xin cảm ơn gia đình và bạn bè đã luôn động viên, hỗ trợ để nhóm hoàn thành tốt học phần này.

Dù đã nỗ lực kiểm chứng chặt chẽ từng bất biến phép đếm, quy trình thực nghiệm và thành phần phần mềm, báo cáo khó tránh khỏi những hạn chế nhất định. Nhóm rất mong nhận được các ý kiến nhận xét, đóng góp quý báu từ Quý Thầy/Cô trong Hội đồng phản biện để tiếp tục hoàn thiện đề tài.

*TP. Hồ Chí Minh, tháng 12 năm 2026*
**Nhóm tác giả:** Ngô Công Chính – Nguyễn Gia Bảo

---

## LỜI CAM ĐOAN

Nhóm sinh viên xin cam đoan rằng toàn bộ nội dung đề tài, mã nguồn cài đặt, quy trình tiền xử lý, số liệu thực nghiệm và kết quả đánh giá trong báo cáo này đều do chính nhóm tự thực hiện dưới sự hướng dẫn của **TS. Nguyễn Chí Thiện**, hoàn toàn trung thực và chưa từng được nộp cho bất kỳ mục đích đánh giá học thuật nào khác trước đây.

Toàn bộ 48 tác phẩm văn học sử dụng trong nghiên cứu đều thuộc **Phạm vi công cộng (Public Domain)** tại Việt Nam theo Luật Sở hữu trí tuệ, có nguồn gốc trích dẫn đầy đủ và minh bạch. Các tài liệu tham khảo, thư viện mã nguồn mở và công trình nghiên cứu liên quan đều được ghi nhận và trích dẫn rõ ràng tại mục Tài liệu tham khảo. Nhóm xin chịu hoàn toàn trách nhiệm trước Nhà trường nếu phát hiện bất kỳ hành vi gian lận học thuật nào.

**Nhóm tác giả:** Ngô Công Chính (`521H0016`) – Nguyễn Gia Bảo (`52000631`)

---

## TÓM TẮT ĐỀ TÀI

Văn xuôi văn học tiếng Việt chứa đựng nhiều tổ hợp từ lặp lại phản ánh rõ nét dấu ấn phong cách riêng của từng nhà văn. Tuy nhiên, các cặp từ xuất hiện với tần suất cao nhất chưa chắc là cụm từ cố định (*collocation*) có giá trị ngôn ngữ học, và những cụm từ có liên kết nội tại mạnh cũng không tự động đặc trưng cho riêng một tác giả. Hơn nữa, phương pháp đếm *n-gram* liền kề truyền thống bỏ sót các cấu trúc có từ xen giữa (*gapped expressions*), trong khi việc chia dữ liệu ngẫu nhiên ở cấp câu dễ dẫn đến hiện tượng nhầm lẫn chủ đề (*Topic Confusion*) và nhiễu tên nhân vật gắn với từng truyện đơn lẻ.

Đề tài này thiết kế và hiện thực hóa một **quy trình (pipeline) 12 bước tái lập hoàn toàn** kết hợp trích xuất PDF theo trang bằng **PyMuPDF**, tách từ và gán nhãn từ loại bằng **VnCoreNLP-1.2**, khai phá mẫu tuần tự có ràng buộc khoảng cách bằng **SPMF 2.64 CM-SPAM** ($\text{maxgap} = g + 1$), tính liên kết từ trong câu (**PMI** và **Dunning LLR $G^2$**) trên cùng một không gian sự kiện cặp từ đồng nhất $E_g$, và xếp hạng độ đặc trưng tác giả theo kiến trúc **2 tầng** sử dụng **Smoothed Log-Odds $A_a(p)$** song song với **Fightin' Words z-score** của Monroe et al. (2008).

Nhóm tự xây dựng bộ ngữ liệu văn học tiếng Việt Public Domain có truy vết nguồn gốc đầy đủ gồm **48 tác phẩm độc lập** của 4 nhà văn kinh điển (**Thạch Lam, Nam Cao, Ngô Tất Tố và Hồ Biểu Chánh**), tương ứng **348 trang PDF**, **12.451 câu** và **210.512 token** (**179.524 token từ**), được chia nghiêm ngặt ở **cấp tác phẩm** (**8 Train / 2 Dev / 2 Held-out Test** cho mỗi tác giả). Toàn bộ ba phép đếm tách biệt ($c_a, f_a, w_a$), các công thức tính điểm, độ khớp 100% giữa SPMF và bộ đếm Python cũng như cam kết không rò rỉ dữ liệu Test đều vượt qua **14/14 ca kiểm thử tự động `pytest`**.

Đánh giá trên 8 tác phẩm Held-out hoàn toàn chưa từng thấy, hệ thống đề xuất **B2** ($g = 1, c_{\min} = 5, w_{\min} = 2, \text{PMI} \ge 1{,}0, G^2 \ge 3{,}84$, bật lọc POS và loại tên riêng `Np`) đạt **97,5% độ nhất quán hướng tác giả** — và đặc biệt **100,0% (43/43 cụm)** trên toàn bộ các cụm thực sự tái xuất hiện ngay cả khi kiểm chứng bằng tỷ suất thực chứng thô chưa làm mượt — đồng thời nâng điểm Log-Odds trung bình tập Test lên **+1,965** (gấp **2,53 lần** đường cơ sở tần suất **B0**) và cải thiện tỷ lệ giữ lại **+5,0%** so với hệ thống liền kề **B1** ($g = 0$). Các thí nghiệm loại bỏ thành phần (*Ablation A1–A3b*) chứng minh khi tắt đồng thời bộ lọc tên riêng `Np` và độ phủ tác phẩm (`A3b`), tỷ lệ nhiễu tên nhân vật tăng vọt lên **39%** (cao nhất 55% ở Hồ Biểu Chánh), cụm đơn tác phẩm đạt **59%** và tỷ lệ giữ lại Held-out sụp giảm xuống chỉ còn **26,2%**. Đánh giá thủ công trên 240 cụm Top-20 bởi hai thành viên độc lập đạt độ đồng thuận **Cohen's $\kappa = 0{,}783$** (độ hợp lý cụm từ) và **$\kappa = 0{,}935$** (tính đặc trưng tác giả), với chất lượng đồng thời `P@20` tăng gấp **3,9–4,6 lần** so với B0. Toàn bộ kết quả cùng công cụ phân tích trực tiếp tệp PDF cục bộ được bàn giao qua ứng dụng Web tương tác **Streamlit**.

**Từ khóa:** *Văn học tiếng Việt; cụm từ đặc trưng tác giả; khai phá mẫu tuần tự có ràng buộc; CM-SPAM; VnCoreNLP; PMI; Dunning LLR; Smoothed Log-Odds; Fightin' Words; Topic Confusion.*

---

## ABSTRACT (TÓM TẮT TIẾNG ANH)

Vietnamese literary prose contains recurring word combinations that reveal an author's distinctive stylistic habits, yet high-frequency co-occurrences are not necessarily valid linguistic collocations, and strong collocations are not automatically author-specific. This project implements a reproducible 12-step pipeline integrating PyMuPDF page-level extraction, VnCoreNLP-1.2 word segmentation and POS tagging, constrained sequential pattern mining via SPMF 2.64 CM-SPAM ($\text{maxgap} = g + 1$), bigram association scoring (PMI and Dunning $G^2$) over a unified pair event space $E_g$, and two-stage author-specificity ranking via Smoothed Log-Odds $A_a(p)$ alongside Monroe et al. (2008) Fightin' Words z-scores. Evaluated on a newly curated 48-work public-domain corpus (4 classic authors, 12,451 sentences, 210,512 tokens) under strict work-level splits (8 Train / 2 Dev / 2 Test) and verified by 14/14 automated pytest cases, our proposed gapped system B2 ($g=1$) achieves 97.5% held-out directional consistency (100% raw-rate consistency across all 43/43 retained Top-20 patterns) and +1.965 mean test log-odds (2.53x over frequency baseline B0), while improving held-out retention by +5.0% over contiguous B1 ($g=0$). Manual evaluation across 240 Top-20 outputs yields Cohen's $\kappa = 0.783$ (collocation validity) and $\kappa = 0.935$ (author specificity), delivered through an interactive local Streamlit web application.

---

## MỤC LỤC

- [LỜI CẢM ƠN](#lời-cảm-ơn)
- [LỜI CAM ĐOAN](#lời-cam-đoan)
- [TÓM TẮT ĐỀ TÀI](#tóm-tắt-đề-tài)
- [DANH MỤC HÌNH ẢNH](#danh-mục-hình-ảnh)
- [DANH MỤC BẢNG BIỂU](#danh-mục-bảng-biểu)
- [DANH MỤC KÝ HIỆU VÀ CHỮ VIẾT TẮT](#danh-mục-ký-hiệu-và-chữ-viết-tắt)
- [CHƯƠNG 1: TỔNG QUAN ĐỀ TÀI](#chương-1-tổng-quan-đề-tài)
  - [1.1. Bối cảnh và Động lực nghiên cứu](#11-bối-cảnh-và-động-lực-nghiên-cứu)
  - [1.2. Phát biểu bài toán](#12-phát-biểu-bài-toán)
  - [1.3. Mục tiêu và Các câu hỏi nghiên cứu](#13-mục-tiêu-và-các-câu-hỏi-nghiên-cứu)
  - [1.4. Phạm vi nghiên cứu và Các giả định làm việc](#14-phạm-vi-nghiên-cứu-và-các-giả-định-làm-việc)
  - [1.5. Bố cục báo cáo](#15-bố-cục-báo-cáo)
- [CHƯƠNG 2: CƠ SỞ LÝ THUYẾT VÀ CÁC NGHIÊN CỨU LIÊN QUAN](#chương-2-cơ-sở-lý-thuyết-và-các-nghiên-cứu-liên-quan)
  - [2.1. Cụm từ cố định (Collocation), Đặc trưng tác giả và Topic Confusion](#21-cụm-từ-cố-định-collocation-đặc-trưng-tác-giả-và-topic-confusion)
  - [2.2. Khai phá mẫu tuần tự (Sequential Pattern Mining)](#22-khai-phá-mẫu-tuần-tự-sequential-pattern-mining)
  - [2.3. Các ràng buộc độ dài, khoảng cách tối đa và tổng độ trải](#23-các-ràng-buộc-độ-dài-khoảng-cách-tối-đa-và-tổng-độ-trải)
  - [2.4. Đối chiếu và lựa chọn công cụ khai phá mẫu tuần tự](#24-đối-chiếu-và-lựa-chọn-công-cụ-khai-phá-mẫu-tuần-tự)
  - [2.5. Các thước đo liên kết từ và tính đặc trưng theo nhóm](#25-các-thước-đo-liên-kết-từ-và-tính-đặc-trưng-theo-nhóm)
  - [2.6. Đặc thù tiền xử lý tiếng Việt và công cụ VnCoreNLP-1.2](#26-đặc-thù-tiền-xử-lý-tiếng-việt-và-công-cụ-vncorenlp-12)
- [CHƯƠNG 3: PHƯƠNG PHÁP ĐỀ XUẤT](#chương-3-phương-pháp-đề-xuất)
  - [3.1. Tổng quan quy trình 12 bước chia 3 tầng](#31-tổng-quan-quy-trình-12-bước-chia-3-tầng)
  - [3.2. Xây dựng bộ ngữ liệu Public Domain và tiền xử lý tiếng Việt (Bước 1–3)](#32-xây-dựng-bộ-ngữ-liệu-public-domain-và-tiền-xử-lý-tiếng-việt-bước-13)
  - [3.3. Chia tập ở cấp tác phẩm và xây dựng Cơ sở dữ liệu chuỗi SPMF (Bước 4)](#33-chia-tập-ở-cấp-tác-phẩm-và-xây-dựng-cơ-sở-dữ-liệu-chuỗi-spmf-bước-4)
  - [3.4. Khai phá ứng viên có ràng buộc và đếm lại chính xác 3 đại lượng (Bước 5–6)](#34-khai-phá-ứng-viên-có-ràng-buộc-và-đếm-lại-chính-xác-3-đại-lượng-bước-56)
  - [3.5. Bộ lọc chất lượng ngôn ngữ học đa tầng (Bước 7)](#35-bộ-lọc-chất-lượng-ngôn-ngữ-học-đa-tầng-bước-7)
  - [3.6. Không gian sự kiện cặp từ E_g, tính điểm liên kết và nhánh Trigram (Bước 8)](#36-không-gian-sự-kiện-cặp-từ-e_g-tính-điểm-liên-kết-và-nhánh-trigram-bước-8)
  - [3.7. Tính điểm đặc trưng tác giả và Xếp hạng 2 tầng tất định (Bước 9–10)](#37-tính-điểm-đặc-trưng-tác-giả-và-xếp-hạng-2-tầng-tất-định-bước-910)
  - [3.8. Ví dụ số kiểm chứng giải tích](#38-ví-dụ-số-kiểm-chứng-giải-tích)
- [CHƯƠNG 4: KIẾN TRÚC HỆ THỐNG, CÀI ĐẶT VÀ KIỂM THỬ](#chương-4-kiến-trúc-hệ-thống-cài-đặt-và-kiểm-thử)
  - [4.1. Kiến trúc mô-đun và khả năng tái lập thực nghiệm](#41-kiến-trúc-mô-đun-và-khả-năng-tái-lập-thực-nghiệm)
  - [4.2. Lược đồ dữ liệu và các tạo tác trung gian](#42-lược-đồ-dữ-liệu-và-các-tạo-tác-trung-gian)
  - [4.3. Chi tiết cài đặt các mô-đun lõi](#43-chi-tiết-cài-đặt-các-mô-đun-lõi)
  - [4.4. Kiểm thử đơn vị và kiểm thử tích hợp bằng Pytest](#44-kiểm-thử-đơn-vị-và-kiểm-thử-tích-hợp-bằng-pytest)
  - [4.5. Ứng dụng Web tương tác Demo bằng Streamlit (Bước 12)](#45-ứng-dụng-web-tương-tác-demo-bằng-streamlit-bước-12)
- [CHƯƠNG 5: THỰC NGHIỆM, KẾT QUẢ VÀ PHÂN TÍCH CHUYÊN SÂU](#chương-5-thực-nghiệm-kết-quả-và-phân-tích-chuyên-sâu)
  - [5.1. Thống kê bộ ngữ liệu văn học tiếng Việt Public Domain](#51-thống-kê-bộ-ngữ-liệu-văn-học-tiếng-việt-public-domain)
  - [5.2. Khảo sát tham số trên tập Dev: Ảnh hưởng của max_gap và c_min (RQ1)](#52-khảo-sát-tham-số-trên-tập-dev-ảnh-hưởng-của-max_gap-và-c_min-rq1)
  - [5.3. Đối chứng đường cơ sở (B0–B2), Ablation (A1–A3b) và Phân tích Held-out (RQ2–RQ4)](#53-đối-chứng-đường-cơ-sở-b0b2-ablation-a1a3b-và-phân-tích-held-out-rq2rq4)
  - [5.4. Phân tích định tính Top-k cụm từ đặc trưng và Dẫn chứng nguyên văn](#54-phân-tích-định-tính-top-k-cụm-từ-đặc-trưng-và-dẫn-chứng-nguyên-văn)
  - [5.5. Đánh giá thủ công Top-20 và Độ đồng thuận Cohen's kappa](#55-đánh-giá-thủ-công-top-20-và-độ-đồng-thuận-cohens-kappa)
  - [5.6. Nhánh mở rộng khám phá Trigram (m = 3, Heuristic Min-Pair)](#56-nhánh-mở-rộng-khám-phá-trigram-m--3-heuristic-min-pair)
  - [5.7. Hiệu năng tính toán, Phân tích lỗi và Các hạn chế](#57-hiệu-năng-tính-toán-phân-tích-lỗi-và-các-hạn-chế)
- [CHƯƠNG 6: KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN](#chương-6-kết-luận-và-hướng-phát-triển)
  - [6.1. Tổng kết lời giải cho 4 câu hỏi nghiên cứu](#61-tổng-kết-lời-giải-cho-4-câu-hỏi-nghiên-cứu)
  - [6.2. Các đóng góp chính của đề tài](#62-các-đóng-góp-chính-của-đề-tài)
  - [6.3. Hướng phát triển trong tương lai](#63-hướng-phát-triển-trong-tương-lai)
- [TÀI LIỆU THAM KHẢO](#tài-liệu-tham-khảo)
- [PHỤ LỤC A: DANH MỤC ĐẦY ĐỦ 48 TÁC PHẨM VĂN HỌC PUBLIC DOMAIN](#phụ-lục-a-danh-mục-đầy-đủ-48-tác-phẩm-văn-học-public-domain)

---

## DANH MỤC HÌNH ẢNH

| Số hình | Tiêu đề hình ảnh |
|---|---|
| Hình 1 | Kiến trúc 3 tầng của quy trình 12 bước khai phá cụm từ đặc trưng cho tác giả văn học tiếng Việt |
| Hình 2 | Giao diện Tab 1 của ứng dụng Web Streamlit: Tra cứu danh sách Top-k và đối chiếu thống kê |
| Hình 3 | Giao diện Tab 2 của ứng dụng Web Streamlit: Bảng điều khiển so sánh B0–B2, Ablation A1–A3b và Dev sweep |
| Hình 4 | Giao diện Tab 3 của ứng dụng Web Streamlit: Kiểm tra nguồn gốc (Provenance) của 48 tác phẩm Public Domain |
| Hình 5 | Giao diện Tab 4 của ứng dụng Web Streamlit: Công cụ phân tích trực tiếp tệp PDF và văn bản tiếng Việt cục bộ |
| Hình 6 | Phân bố số câu theo tập chia Train/Dev/Test (trái) và quy mô token từ đã tách từ theo từng tác giả (phải) |
| Hình 7 | Ảnh hưởng của ràng buộc khoảng cách $g$ và ngưỡng hỗ trợ $c_{\min}$ lên số lượng ứng viên và thời gian chạy CM-SPAM |
| Hình 8 | So sánh các đường cơ sở (B0–B2) và Ablation (A1–A3) trên tác phẩm Held-out theo tỷ lệ khái quát Top-20 (trái) và điểm Log-Odds $A_a(p)$ trung bình (phải) |
| Hình 9 | Tỷ lệ nhiễu tên riêng (`Np`) trong Top-20 dưới các cấu hình A3, A3b so với B2 (trái) và khả năng khái quát Held-out của B2 theo từng tác giả (phải) |
| Hình 10 | Top-10 cụm từ đặc trưng của từng nhà văn được khai phá bởi hệ thống đề xuất B2 (CM-SPAM, $g = 1$) |
| Hình 11 | Tính trực giao giữa liên kết từ PMI và độ đặc trưng tác giả $A_a(p)$ (trái) và độ ổn định hướng từ tập Train sang tập Held-out Test Top-50 (phải) |

---

## DANH MỤC BẢNG BIỂU

| Số bảng | Tiêu đề bảng biểu |
|---|---|
| Bảng 1 | So sánh các công cụ và hướng tiếp cận khai phá mẫu tuần tự được khảo sát |
| Bảng 2 | Ánh xạ chi tiết 12 bước xử lý từ tệp PDF Public Domain đến ứng dụng Web tương tác |
| Bảng 3 | Các thực thể dữ liệu cốt lõi, tệp lưu trữ trung gian và các trường lược đồ chính |
| Bảng 4 | Tổng hợp 14 ca kiểm thử tự động (`pytest`) xác minh phép đếm, tính điểm, độ khớp SPMF và chống rò rỉ dữ liệu |
| Bảng 5 | Thống kê chi tiết bộ ngữ liệu 48 tác phẩm theo 4 tác giả và tập chia cấp tác phẩm Train/Dev/Test |
| Bảng 6 | Kết quả khảo sát lưới 9 cấu hình siêu tham số trên tập Dev ($g \in \{0, 1, 2\} \times c_{\min} \in \{3, 5, 10\}$) |
| Bảng 7 | Đánh giá trung bình vĩ mô (macro-average) trên tập Held-out Test cho 9 cấu hình B0–B2, A1–A3b và B2_tri |
| Bảng 8 | Thống kê phễu lọc ứng viên (Filter Funnel) của hệ thống đề xuất B2 ($g = 1$) trên từng tác giả |
| Bảng 9 | Kết quả khái quát hóa trên tác phẩm Held-out của hệ thống đề xuất B2 theo từng tác giả |
| Bảng 10 | Kiểm chứng tỷ suất thực chứng thô (không làm mượt) trên nhóm tái xuất hiện và phân rã hiệu ứng làm mượt ($\alpha = 0{,}5$) trên B2 Top-20 |
| Bảng 11 | Top-8 cụm từ đặc trưng của Thạch Lam (B2, $g = 1$) kèm thống kê và câu dẫn chứng nguyên văn đầy đủ |
| Bảng 12 | Top-8 cụm từ đặc trưng của Nam Cao (B2, $g = 1$) kèm thống kê và câu dẫn chứng nguyên văn đầy đủ |
| Bảng 13 | Top-8 cụm từ đặc trưng của Ngô Tất Tố (B2, $g = 1$) kèm thống kê và câu dẫn chứng nguyên văn đầy đủ |
| Bảng 14 | Top-8 cụm từ đặc trưng của Hồ Biểu Chánh (B2, $g = 1$) kèm thống kê và câu dẫn chứng nguyên văn đầy đủ |
| Bảng 15 | Kết quả đánh giá thủ công Top-20 (240 mẫu) theo 2 tiêu chí và độ đồng thuận Cohen's $\kappa$ |
| Bảng 16 | Top-5 cụm từ mở rộng Trigram (`B2_tri`: $m = 3, g = 1$, heuristic min-pair PMI/$G^2$) của mỗi tác giả |
| Bảng 17 | Danh mục đầy đủ 48 tác phẩm văn học Public Domain kèm số trang PDF và thống kê tách từ VnCoreNLP-1.2 |

---

## DANH MỤC KÝ HIỆU VÀ CHỮ VIẾT TẮT

| Ký hiệu / Thuật ngữ | Định nghĩa và ý nghĩa chuẩn hóa |
|---|---|
| **Corpus** | Bộ ngữ liệu văn học tiếng Việt thuộc Phạm vi công cộng (Public Domain) có cấu trúc và siêu dữ liệu nguồn gốc đầy đủ. |
| **Collocation** | Cụm từ cố định / tổ hợp từ có liên kết thống kê dương đáng tin cậy trong ngữ cảnh sử dụng, phân biệt với các cặp đồng xuất hiện ngẫu nhiên có tần suất cao. |
| **POS / `Np` / `CH`** | Nhãn từ loại (*Part-of-Speech*) theo bộ nhãn VLSP 2013 trong VnCoreNLP-1.2; `Np` ký hiệu danh từ riêng (tên nhân vật, địa danh), `CH` ký hiệu dấu câu. |
| **SPM / CM-SPAM** | Khai phá mẫu tuần tự (*Sequential Pattern Mining*) và thuật toán CM-SPAM trong thư viện SPMF 2.64 hỗ trợ trực tiếp ràng buộc khoảng cách `maxgap`. |
| $D_a,\ D_{\neg a}$ | Tập câu của tác giả mục tiêu $a$ và tập câu đối chứng gồm toàn bộ các tác giả còn lại. |
| $p,\ m,\ g,\ h$ | Mẫu tuần tự $p$ có độ dài $m$ từ; số token tối đa được phép xen giữa hai từ liên tiếp là $g$ ($\text{maxgap}_{\text{SPMF}} = g + 1$); tổng độ trải tối đa là $h$. |
| $c_a(p),\ f_a(p),\ w_a(p)$ | Ba đại lượng đếm tách biệt: hỗ trợ cấp câu (số câu chứa $\ge 1$ khớp hợp lệ), tổng số lần xuất hiện hợp lệ (mọi phép nhúng) và độ phủ tác phẩm (số tác phẩm phân biệt chứa $p$). |
| $E_g,\ N,\ n_{uv},\ e_{uv}$ | Không gian sự kiện cặp từ đồng nhất trong ranh giới câu ứng với khoảng cách $g$; tổng số sự kiện $N = |E_g|$; các ô quan sát $n_{uv}$ và kỳ vọng $e_{uv}$ của bảng tiếp liên $2 \times 2$. |
| **PMI**, **$G^2$ (LLR)** | Thông tin tương hỗ điểm (*Pointwise Mutual Information*, log cơ số 2) và thống kê tỷ số hợp lý log của Dunning (*Dunning Log-Likelihood Ratio*). |
| $A_a(p),\ z_a^{\text{FW}}(p)$ | Điểm đặc trưng tác giả cấp câu *Smoothed Log-Odds* ($\alpha = 0{,}5$) và điểm chuẩn hóa *Fightin' Words z-score* (Monroe et al., 2008). |
| **Held-out work** | Tác phẩm độc lập hoàn toàn bị loại khỏi quá trình xây từ điển, khai phá ứng viên và chọn ngưỡng tham số, chỉ dùng một lần duy nhất cho đánh giá tổng quát hóa. |
| **Ablation / `P@k` / $\kappa$** | Thí nghiệm loại bỏ từng thành phần để đo đóng góp riêng rẽ; Độ chính xác tại Top-$k$ (*Precision@k*); Hệ số đồng thuận giữa hai người gán nhãn *Cohen's kappa*. |
| **KWIC** | *Key Word In Context* — hiển thị câu dẫn chứng giữ trọn ngữ cảnh xung quanh đúng vị trí từ khóa khớp. |

---

# CHƯƠNG 1: TỔNG QUAN ĐỀ TÀI

## 1.1. Bối cảnh và Động lực nghiên cứu

Trong ngôn ngữ học định lượng (*quantitative linguistics*) và phong cách học tính toán (*computational stylistics*), "dấu vân tay ngôn ngữ" của một nhà văn không chỉ biểu hiện ở việc lựa chọn những từ đơn lẻ mà còn thể hiện sâu sắc qua các tổ hợp nhiều từ xuất hiện lặp lại theo một trật tự đặc thù. Đối với văn xuôi văn học tiếng Việt giai đoạn đầu thế kỷ XX, mỗi cây bút lớn sở hữu một hệ thống quán ngữ, cấu trúc khẩu ngữ và kết hợp từ mang bản sắc riêng biệt:
- **Thạch Lam** (trữ tình, lãng mạn tinh tế) gắn liền với những tổ hợp giàu cảm giác và sắc thái hoài niệm như *"trong bóng tối"*, *"cái cảm giác"*, *"những ngày"*, *"cơn gió"*, *"mùi thơm"*.
- **Nam Cao** (hiện thực phê phán, đào sâu tâm lý nội tâm qua lời nửa trực tiếp) nổi bật với các kết hợp mang đại từ ngôi ba lạnh lùng, góc cạnh như *"hắn chửi"*, *"hắn thấy"*, *"hắn nghĩ"*, *"thị lại"* và các cụm mang sức nặng nhân sinh như *"suốt đời"*, *"một kẻ"*, *"nghiến răng"*.
- **Ngô Tất Tố** (hiện thực nông thôn, phóng sự phong tục làng xã Bắc Bộ) đậm đặc những cụm từ sinh hoạt cộng đồng nông thôn phong kiến như *"sân đình"*, *"hàng tổng"*, *"cổng làng"*, *"một lũ"*, *"chiêng trống"*, *"dao thớt"*.
- **Hồ Biểu Chánh** (tiểu thuyết luân lý, khẩu ngữ Nam Bộ đầu thế kỷ XX) in đậm phương ngữ và nhịp điệu kể chuyện miền Nam qua *"chớ không"*, *"chớ phải"*, *"vô nhà"*, *"đi vô"*, *"bước vô"*, *"thi đậu"*, *"thử coi"*.

Tuy nhiên, khi tiếp cận bài toán tự động phát hiện các tổ hợp từ đặc trưng cho tác giả bằng kỹ thuật xử lý văn bản truyền thống, ba trở ngại cốt lõi lập tức nảy sinh:
1. **Hạn chế của mô hình túi từ và tần suất thuần túy:** Biểu diễn *bag-of-words* phá vỡ hoàn toàn trật tự từ. Trong khi đó, đếm tần suất thô trên cặp từ liền kề lại bị thống trị bởi các cụm phổ thông trong toàn tiếng Việt (như *"người ta"*, *"một cái"*, *"không có"*, *"không biết"*), vốn không mang thông tin phân biệt phong cách tác giả.
2. **Hạn chế của *n-gram* liền kề cứng nhắc:** Trong văn xuôi tiếng Việt, các thành phần bổ ngữ, trạng từ hoặc phó từ thường xen vào giữa một kết hợp quen thuộc — chẳng hạn *"mùi [phở] thơm"*, *"hắn [càu nhàu] chửi"*, *"hắn [vẩn-vơ] nghĩ"*, *"chớ [không] phải"*, *"đi [thẳng] vô"*, *"lăn [cổ] ra"*. Phương pháp *n-gram* liền kề ($g = 0$) bỏ sót hoàn toàn các biến thể ngắt quãng này.
3. **Thách thức đặc thù của tiếng Việt và hiện tượng *Topic Confusion*:** Trong tiếng Việt, ranh giới từ đa âm tiết không trùng với khoảng trắng (ví dụ *"bóng tối"*, *"cảm giác"*, *"tiểu thuyết"*, *"chúm chím"*), nên bước tách từ và gán nhãn từ loại nhất quán bằng công cụ chuyên dụng như **VnCoreNLP** [1, 2] là điều kiện tiên quyết. Đồng thời, nếu khai phá mẫu tuần tự không có ràng buộc khoảng cách, không loại tên riêng (`Np`) hoặc chia tập đánh giá ngẫu nhiên theo câu, hệ thống sẽ bị tràn ngập bởi các cặp từ rời rạc ở hai đầu câu dài và tên nhân vật chỉ xuất hiện trong một tác phẩm duy nhất (như *"thím giáo Điểu"*, *"cậu Tú-Tài"*, *"Lão Hạc"*, *"Thị Nở"*).

Những động lực trên đặt ra yêu cầu xây dựng một quy trình khai phá mẫu tuần tự có ràng buộc kết hợp thống kê ngôn ngữ học chặt chẽ, có thể tái lập 100% và giải thích tường minh tới từng câu dẫn chứng trong văn bản gốc.

## 1.2. Phát biểu bài toán

Cho một bộ ngữ liệu văn xuôi tiếng Việt gồm nhiều tác phẩm độc lập đã được gắn nhãn tác giả và kiểm chứng nguồn gốc bản quyền, bài toán đặt ra là **khai phá, lọc và xếp hạng các mẫu từ có trật tự (cụm từ liền kề hoặc có khoảng cách nhỏ trong câu)** sao cho mỗi cụm từ vừa đạt **độ liên kết thống kê dương đáng tin cậy trong nội bộ câu**, vừa thể hiện **độ nghiêng phân bố mạnh về phía tác giả mục tiêu** so với nhóm tác giả đối chứng và **giữ ổn định sang các tác phẩm mới chưa từng thấy**.

- **Đầu vào (Input):** Tập tài liệu văn xuôi tiếng Việt thuộc Phạm vi công cộng ở định dạng tệp PDF có lớp văn bản Unicode, đi kèm bảng siêu dữ liệu nguồn gốc (`metadata.csv`: mã tác phẩm, tác giả, nhan đề, năm sáng tác, ấn bản/URL nguồn, tình trạng bản quyền và phân hoạch cố định `train / dev / test` ở cấp tác phẩm).
- **Đầu ra (Output):** Với mỗi tác giả mục tiêu $a$, một danh sách xếp hạng Top-$k$ ($k = 20, 50$) chứa đầy đủ: chuỗi token của cụm từ, khoảng cách tối đa $g$, chuỗi nhãn từ loại phổ biến nhất (`modal_pos`), ba đại lượng đếm tách biệt ($c_a, f_a, w_a$), số đếm đối chứng ($c_{\neg a}$), hai thước đo liên kết (**PMI**, **Dunning $G^2$**), hai thước đo đặc trưng tác giả (**Smoothed Log-Odds $A_a(p)$**, **Fightin' Words $z_a^{\text{FW}}(p)$**), kết quả kiểm chứng trên tác phẩm Held-out và các câu dẫn chứng nguyên văn kèm số trang PDF cùng khoảng cách thực tế quan sát được.

**Phân biệt định vị bài toán:** Đề tài này được phát biểu theo hướng **khai phá mẫu có khả năng giải thích (*interpretable pattern discovery*)**, *không* phải bài toán phân loại tác giả hộp đen (*black-box authorship attribution* bằng mạng nơ-ron hay mô hình ngôn ngữ lớn). Nhãn tác giả đóng vai trò định nghĩa nhóm mục tiêu và nhóm đối chứng để tính điểm đặc trưng, đồng thời cho phép kiểm định nghiêm ngặt khả năng khái quát hóa xuyên tác phẩm trên tập Held-out độc lập.

## 1.3. Mục tiêu và Các câu hỏi nghiên cứu

### 1.3.1. Năm mục tiêu cụ thể của đề tài

1. **Mục tiêu 1 — Xây dựng bộ ngữ liệu văn học Public Domain có truy vết nguồn gốc:** Tuyển chọn và chuẩn hóa 48 tác phẩm văn xuôi độc lập của 4 nhà văn kinh điển (12 tác phẩm/tác giả), xuất 48 tệp PDF nguồn chuẩn Unicode kèm `metadata.csv` và kiểm chứng 100% tính hợp pháp bản quyền.
2. **Mục tiêu 2 — Triển khai quy trình 12 bước tái lập hoàn toàn:** Xây dựng kiến trúc phần mềm mô-đun bằng Python tích hợp PyMuPDF, VnCoreNLP-1.2, chia tập cấp tác phẩm không rò rỉ dữ liệu và thuật toán khai phá mẫu tuần tự có ràng buộc SPMF 2.64 CM-SPAM.
3. **Mục tiêu 3 — Tách biệt chặt chẽ phép đếm và thước đo, kiểm chứng tự động:** Tách rạch ròi ba đại lượng $(c_a, f_a, w_a)$, tách biệt không gian đánh giá liên kết từ (PMI/$G^2$ trên $E_g$) khỏi xếp hạng đặc trưng tác giả ($A_a(p)$), và bảo chứng toàn bộ bất biến bằng 14 ca kiểm thử tự động `pytest`.
4. **Mục tiêu 4 — Thực nghiệm đối chứng có kiểm soát:** Thực hiện đầy đủ khảo sát tham số tập Dev, so sánh đường cơ sở (B0–B2), thí nghiệm loại bỏ thành phần (*Ablation A1–A3b*), đánh giá trên 8 tác phẩm Held-out, nhánh mở rộng Trigram ($m = 3$) và đánh giá thủ công bởi 2 người gán nhãn độc lập đo bằng hệ số Cohen's $\kappa$.
5. **Mục tiêu 5 — Bàn giao ứng dụng Web Demo tương tác cục bộ:** Xây dựng ứng dụng Streamlit hỗ trợ tra cứu Top-$k$, đối chiếu dẫn chứng Train/Held-out, trực quan hóa kết quả thực nghiệm và phân tích trực tiếp tệp PDF/văn bản mới hoàn toàn cục bộ.

### 1.3.2. Bốn câu hỏi nghiên cứu (Research Questions)

- **RQ1:** Ràng buộc khoảng cách tối đa ($g \in \{0, 1, 2\}$) và ngưỡng hỗ trợ câu tối thiểu ($c_{\min} \in \{3, 5, 10\}$) ảnh hưởng như thế nào đến số lượng ứng viên, thời gian khai phá, bộ nhớ và chất lượng cụm từ thu được?
- **RQ2:** Kiến trúc lọc và xếp hạng hai tầng (lọc theo liên kết PMI/$G^2$, POS, `Np`, độ phủ tác phẩm rồi xếp hạng theo Smoothed Log-Odds $A_a$) có cải thiện vượt trội chất lượng cụm từ đặc trưng tác giả so với đường cơ sở xếp hạng thuần tần suất (B0) hay không?
- **RQ3:** Các cụm từ đặc trưng khai phá được trên tập tác phẩm huấn luyện (Train) có duy trì được hướng phân bố và độ ổn định khi đánh giá trên các tác phẩm Held-out hoàn toàn mới của cùng tác giả hay không?
- **RQ4:** Kết quả xếp hạng Top-$k$ chịu tác động ở mức độ nào bởi nhiễu tên riêng (`Np`), bộ lọc từ loại (POS) và sự thống trị của cụm từ đơn tác phẩm ($w_{\min} = 1$)?

## 1.4. Phạm vi nghiên cứu và Các giả định làm việc

Thống nhất với đặc tả thiết kế từ Báo cáo Giữa kỳ [16], phạm vi nghiên cứu được giới hạn rõ ràng như sau:
- **Thể loại văn bản:** Tập trung vào văn xuôi văn học tiếng Việt đầu thế kỷ XX (truyện ngắn, phóng sự trào phúng và tiểu thuyết hiện thực/luân lý). Thơ ca, văn biền ngẫu và các mẫu bắc ngang ranh giới hai câu nằm ngoài phạm vi nghiên cứu.
- **Đơn vị biểu diễn chuỗi:** Mỗi câu văn đã tách từ là một chuỗi (*sequence*) độc lập trong cơ sở dữ liệu SPMF; mỗi token từ là một tập mục đơn (*single-item itemset*). Dấu câu vẫn chiếm vị trí chỉ số để tính khoảng cách `gap` chính xác nhưng bị cấm xuất hiện trong mẫu ứng viên.
- **Định nghĩa so sánh nhóm:** Mô hình so sánh *một-với-phần-còn-lại* (*one-vs-rest*), trong đó tập câu tác giả mục tiêu là $D_a$ và tập đối chứng $D_{\neg a}$ là hợp của ba tác giả còn lại.
- **Độ dài mẫu:** Kiểm chứng chính xác chủ yếu tập trung vào **bigram ($m = 2$)** với bảng tiếp liên $2 \times 2$ chính xác trên không gian sự kiện $E_g$, kèm theo một **nhánh mở rộng khám phá trigram ($m = 3$)** sử dụng heuristic cặp liên tiếp nhỏ nhất và được báo cáo tách biệt.

## 1.5. Bố cục báo cáo

Phần còn lại của báo cáo được tổ chức thành 5 chương và 1 phụ lục:
- **Chương 2** trình bày cơ sở lý thuyết về collocation, *Topic Confusion*, khai phá mẫu tuần tự có ràng buộc, đối chiếu lựa chọn CM-SPAM và các thước đo thống kê PMI, $G^2$, Smoothed Log-Odds, Fightin' Words.
- **Chương 3** mô tả chi tiết phương pháp đề xuất qua quy trình 12 bước, các định nghĩa toán học chuẩn xác và ví dụ số kiểm chứng giải tích.
- **Chương 4** trình bày kiến trúc mô-đun phần mềm, lược đồ lưu trữ, chi tiết cài đặt các thuật toán lõi, kết quả 14 ca kiểm thử `pytest` và giao diện ứng dụng Web Streamlit.
- **Chương 5** báo cáo đầy đủ số liệu ngữ liệu, khảo sát tham số tập Dev, thực nghiệm đối chứng B0–B2 và Ablation A1–A3b trên Held-out, phân tích sâu hiệu ứng làm mượt $S_a < S_r$, phân tích định tính kèm câu dẫn chứng nguyên văn đầy đủ, đánh giá thủ công Cohen's $\kappa$, mở rộng Trigram và bàn luận hạn chế.
- **Chương 6** tổng kết lời giải cho 4 câu hỏi nghiên cứu, các đóng góp chính và định hướng phát triển tương lai.
- **Phụ lục A** liệt kê đầy đủ danh mục nguồn gốc và thống kê tách từ của tất cả 48 tác phẩm văn học Public Domain.

---

# CHƯƠNG 2: CƠ SỞ LÝ THUYẾT VÀ CÁC NGHIÊN CỨU LIÊN QUAN

## 2.1. Cụm từ cố định (Collocation), Đặc trưng tác giả và Topic Confusion

Trong thống kê ngôn ngữ, một cặp từ đồng xuất hiện nhiều lần không tự động trở thành một cụm từ cố định (*collocation*) có ý nghĩa, bởi hai từ vốn đều có tần suất rất cao (như *"không"* và *"có"*, *"một"* và *"cái"*) sẽ thường xuyên đứng cạnh nhau đơn thuần do xác suất ngẫu nhiên. Các **thước đo liên kết từ (*association measures*)** như PMI và Dunning $G^2$ [6, 7] giải quyết vế đầu tiên bằng cách định lượng mức độ gắn kết vượt trội so với giả thuyết độc lập thống kê.

Tuy nhiên, một collocation tiếng Việt chuẩn chỉnh (như *"người ta"*, *"trong nhà"*, *"ăn cơm"*) lại thường xuất hiện đồng đều ở mọi nhà văn nên không phản ánh cá tính sáng tạo. Vì vậy, cần kết hợp vế thứ hai là **độ đặc trưng theo nhóm tác giả (*author specificity*)**, đo mức độ chênh lệch tần suất giữa tác giả mục tiêu $D_a$ và ngữ liệu đối chứng $D_{\neg a}$.

Một rủi ro phương pháp luận nghiêm trọng trong phong cách học tính toán đã được Altakrori và cộng sự (2021) chỉ ra dưới tên gọi **Nhầm lẫn chủ đề (*Topic Confusion*)** [8]: nếu chia tập huấn luyện và tập kiểm tra bằng cách xáo trộn ngẫu nhiên các câu từ cùng một tác phẩm, mô hình sẽ dễ dàng đạt điểm số rất cao nhờ ghi nhớ **tên nhân vật riêng** (ví dụ *"Chí Phèo"*, *"Thị Nở"*, *"Lão Hạc"*, *"thím giáo Điểu"*) hoặc **từ khóa chủ đề đặc thù của đúng một truyện**, nhưng lại thất bại khi áp dụng lên tác phẩm mới của chính tác giả đó. Khung lý thuyết này dẫn trực tiếp đến hai trụ cột thiết kế của đề tài: **(1) chia tập nghiêm ngặt ở cấp tác phẩm** và **(2) kết hợp bộ lọc tên riêng (`Np`) với ngưỡng độ phủ đa tác phẩm ($w_{\min} \ge 2$)**.

## 2.2. Khai phá mẫu tuần tự (Sequential Pattern Mining)

Xét một câu tiếng Việt đã được tách từ thành dãy gồm $n$ token: $s = \langle t_1, t_2, \dots, t_n \rangle$, và một mẫu ứng viên có độ dài $m$ từ: $p = \langle u_1, u_2, \dots, u_m \rangle$. Mẫu $p$ được gọi là xuất hiện trong câu $s$ nếu tồn tại một bộ chỉ số tăng nghiêm ngặt $I = (i_1, i_2, \dots, i_m)$ sao cho:

$$1 \le i_1 < i_2 < \dots < i_m \le n, \qquad t_{i_j} = u_j \quad (\forall j = 1, \dots, m) \tag{2.1}$$

Mỗi bộ chỉ số $I$ thỏa mãn (2.1) được gọi là một **phép nhúng hợp lệ (*valid embedding*)** của mẫu $p$ trong câu $s$. Trên một cơ sở dữ liệu câu $D$, độ hỗ trợ câu tuyệt đối và độ hỗ trợ tương đối tuân theo đúng ngữ nghĩa chuẩn của SPMF [3, 4]:

$$\text{sup\_cnt}_D(p) = \sum_{s \in D} \mathbf{1}\!\left[p \text{ có ít nhất 1 phép nhúng hợp lệ trong } s\right], \qquad \text{sup}_D(p) = \frac{\text{sup\_cnt}_D(p)}{|D|} \tag{2.2}$$

Điểm then chốt cần phân biệt rõ: mỗi câu $s \in D$ đóng góp **tối đa bằng 1** vào hỗ trợ câu $\text{sup\_cnt}_D(p)$, bất kể mẫu $p$ lặp lại bao nhiêu lần trong câu đó. Trong khi đó, khi xây dựng bảng tiếp liên $2 \times 2$ cho các thước đo liên kết từ, ta cần tổng số lần xuất hiện hợp lệ (mọi phép nhúng). Sự nhầm lẫn giữa hai đại lượng này là nguyên nhân phổ biến gây sai lệch công thức xác suất trong nhiều cài đặt thiếu chặt chẽ.

## 2.3. Các ràng buộc độ dài, khoảng cách tối đa và tổng độ trải

Nếu áp dụng khai phá mẫu tuần tự không ràng buộc trên câu văn học dài 20–40 từ, thuật toán sẽ ghép ngẫu nhiên những từ đứng ở đầu câu và cuối câu không hề có quan hệ cú pháp hay ngữ nghĩa, dẫn tới bùng nổ tổ hợp ứng viên. Để khắc phục, mọi phép nhúng hợp lệ $I = (i_1, \dots, i_m)$ trong hệ thống phải đồng thời thỏa mãn ba ràng buộc:

$$m_{\min} \le m \le m_{\max}; \qquad 0 \le i_{j+1} - i_j - 1 \le g \quad (\forall j = 1, \dots, m-1); \qquad i_m - i_1 + 1 \le h \tag{2.3}$$

Trong đó:
- $m \in [m_{\min}, m_{\max}]$ giới hạn số từ cấu thành cụm từ (chính là $m = 2$ cho bigram và $m = 3$ cho trigram);
- $g \ge 0$ là **số token tối đa được phép xen giữa** hai thành phần liên tiếp của mẫu ($g = 0$ tương ứng liền kề hoàn toàn; $g = 1$ cho phép xen tối đa 1 token);
- $h$ là **tổng độ trải tối đa (*max-span*)** từ vị trí đầu đến vị trí cuối của mẫu trong câu.

**Lưu ý quy đổi tham số với SPMF CM-SPAM:** Trong tài liệu kỹ thuật của thuật toán CM-SPAM thuộc thư viện SPMF [3], tham số dòng lệnh `maxgap` được định nghĩa là hiệu chỉ số giữa hai tập mục liên tiếp ($i_{j+1} - i_j \le \text{maxgap}$), tức `maxgap = 1` ứng với hai từ đứng sát nhau (0 token xen giữa). Vì vậy, dưới biểu diễn mỗi từ là một tập mục đơn, tham số truyền cho SPMF luôn tuân theo đẳng thức:

$$\text{maxgap}_{\text{SPMF}} = g + 1 \quad (g = 0 \to 1;\quad g = 1 \to 2;\quad g = 2 \to 3)$$

Do ràng buộc khoảng cách hữu hạn làm mất tính phản đơn điệu (*anti-monotonicity*) đơn giản trên các mẫu con bất kỳ, hệ thống sử dụng cơ chế quản lý `maxgap` nguyên bản của CM-SPAM kết hợp với bước kiểm chứng và đếm lại bằng bộ khớp vị trí chính xác ở hậu xử lý.

## 2.4. Đối chiếu và lựa chọn công cụ khai phá mẫu tuần tự

Trước khi triển khai mã nguồn, nhóm đã khảo sát và so sánh bốn phương án khai phá mẫu tuần tự phổ biến để chọn động cơ khai phá chính xác và đầy đủ nhất cho bài toán (Bảng 1).

| Hướng tiếp cận / Công cụ | Đặc điểm kỹ thuật chính | Vai trò trong đề tài |
|---|---|---|
| **Đếm N-gram liền kề** | Chỉ đếm các cặp từ đứng sát nhau ($g = 0$); cài đặt đơn giản, kiểm chứng phép đếm trực tiếp dễ dàng. | Đường cơ sở bắt buộc (**B0** và **B1**). |
| **PrefixSpan (SPMF)** | Hỗ trợ `min_len`, `max_len` và xuất danh sách câu `#SID`, nhưng **không có tham số dòng lệnh `maxgap`** [4]. | Tài liệu tham chiếu lý thuyết; không chọn chạy thực nghiệm có gap. |
| **CM-SPAM (SPMF 2.64)** | Dùng biểu diễn bitmap dọc (*vertical bitmap*) kết hợp bảng đồng xuất hiện CMAP; hỗ trợ nguyên bản `min_len`, `max_len`, khoảng cách chính xác `maxgap = g + 1` và xuất `#SID` [3]. | **Động cơ khai phá chính** cho B1, B2, B2_g2, Ablation A1–A3b và Trigram. |
| **Closed SPM có ràng buộc thời gian** | Tài liệu chính thức của SPMF cảnh báo ràng buộc khoảng thời gian hữu hạn (`max-whole-interval`) có thể xung đột với cắt tỉa `backScan` [5], làm mất tính đầy đủ. | Loại khỏi cấu hình mặc định để bảo đảm tính đầy đủ tuyệt đối của tập ứng viên. |

*Bảng 1: So sánh các công cụ và hướng tiếp cận khai phá mẫu tuần tự được khảo sát.*

## 2.5. Các thước đo liên kết từ và tính đặc trưng theo nhóm

Để đánh giá độ gắn kết nội tại của một cặp từ $(x, y)$ trong cùng câu, đề tài kết hợp hai thước đo bổ trợ lẫn nhau:
- **Pointwise Mutual Information (PMI)** [7]: Đo độ phóng đại (theo thang $\log_2$, đơn vị *bit*) của xác suất đồng xuất hiện quan sát được so với giả thuyết độc lập. $\text{PMI} \ge 1{,}0$ mang ý nghĩa trực quan rõ ràng: cặp từ xuất hiện cùng nhau nhiều gấp ít nhất $2^1 = 2$ lần kỳ vọng ngẫu nhiên. Tuy nhiên, PMI nhạy cảm với các cặp rất hiếm nên bắt buộc phải đi kèm ngưỡng hỗ trợ và kiểm định ý nghĩa thống kê.
- **Dunning Log-Likelihood Ratio ($G^2$)** [6]: Thống kê tỷ số hợp lý log trên bảng $2 \times 2$, không đòi hỏi giả định phân phối chuẩn như z-test hay $\chi^2$ Pearson nên hoạt động đặc biệt chính xác trên dữ liệu văn bản thưa. Dưới giả thuyết độc lập $H_0$, $G^2$ tiệm cận phân phối $\chi^2$ với 1 bậc tự do; do đó ngưỡng $G^2 \ge 3{,}84$ tương ứng mức ý nghĩa thống kê $p < 0{,}05$ ($\chi^2_{1,\,0{,}05} = 3{,}8415$). Vì $G^2$ có tính đối xứng hai phía (nhạy với cả liên kết âm), hệ thống bắt buộc kiểm tra thêm điều kiện $n_{11} > e_{11}$.

Để đo mức độ đặc trưng cho tác giả $a$ so với nhóm đối chứng $\neg a$, đề tài sử dụng:
- **Smoothed Log-Odds cấp câu $A_a(p)$ ($\alpha = 0{,}5$)** làm thước đo xếp hạng chính: đơn giản, minh bạch, ổn định khi số lần xuất hiện ở nhóm đối chứng bằng 0 và tránh ảnh hưởng lặp cục bộ (*burstiness*) trong một câu.
- **Fightin' Words z-score ($z_a^{\text{FW}}(p)$)** của Monroe, Colaresi và Quinn (2008) [9] làm thước đo đối chiếu chéo: kết hợp phân phối tiên nghiệm Dirichlet mang thông tin nền (*Informative Dirichlet Prior*) và chuẩn hóa bằng phương sai ước lượng để phản ánh độ tin cậy thống kê của độ chênh lệch.

## 2.6. Đặc thù tiền xử lý tiếng Việt và công cụ VnCoreNLP-1.2

Khác với tiếng Anh nơi dấu cách phân tách từ tương đối trực tiếp, đơn vị cách nhau bởi dấu cách trong tiếng Việt là *tiếng (âm tiết)* chứ không phải *từ*. Ví dụ, cụm *"trong bóng tối"* gồm 3 âm tiết nhưng chỉ gồm 2 từ (*"trong"* `[E]` và *"bóng_tối"* `[N]`); hay *"cái cảm giác"* gồm 2 từ (*"cái"* `[Nc]` và *"cảm_giác"* `[N]`). Nếu không tách từ trước khi khai phá mẫu tuần tự, thuật toán sẽ sinh hàng loạt cặp âm tiết vô nghĩa bên trong một từ ghép (như *"bóng + tối"*, *"cảm + giác"*, *"tiểu + thuyết"*) và tính sai lệch khoảng cách `gap`.

Đề tài chọn **VnCoreNLP-1.2** [1, 2] với hai bộ chú giải `wseg,pos` (tách từ đạt F1 > 97,9% và gán nhãn từ loại theo chuẩn VLSP 2013 đạt độ chính xác > 95,8% trên văn bản tiếng Việt) chạy cục bộ bằng Java mà không cần kết nối mạng hay GPU, đồng thời nhận diện trực tiếp nhãn tên riêng `Np` và dấu câu `CH`.

---

# CHƯƠNG 3: PHƯƠNG PHÁP ĐỀ XUẤT

## 3.1. Tổng quan quy trình 12 bước chia 3 tầng

Toàn bộ phương pháp được thiết kế thành một quy trình tất định gồm **12 bước xử lý chia làm 3 tầng chức năng** (Hình 1 và Bảng 2):
- **Tầng 1 (Bước 1–4 — Thu thập, Trích xuất & Tiền xử lý):** Thu thập 48 tác phẩm Public Domain, chuẩn hóa PDF Unicode, trích xuất theo trang bằng PyMuPDF, tách từ và gán nhãn POS bằng VnCoreNLP-1.2, chia tập nghiêm ngặt ở cấp tác phẩm và tạo cơ sở dữ liệu chuỗi SPMF.
- **Tầng 2 (Bước 5–8 — Khai phá mẫu tuần tự có ràng buộc & Lọc thống kê):** Khai phá ứng viên bằng SPMF CM-SPAM, hợp nhất và đếm lại chính xác 3 đại lượng $(c_a, f_a, w_a)$, lọc chất lượng ngôn ngữ học (POS, `Np`, độ phủ tác phẩm) và tính liên kết từ PMI/$G^2$ trên không gian sự kiện $E_g$.
- **Tầng 3 (Bước 9–12 — Xếp hạng đặc trưng tác giả, Thực nghiệm & Ứng dụng Web):** Tính $A_a(p)$ và Fightin' Words z-score, xếp hạng 2 tầng tất định kèm trích câu dẫn chứng, chạy trọn bộ thực nghiệm đối chứng/Ablation/Held-out và triển khai ứng dụng Web Streamlit.

![Hình 1: Kiến trúc 3 tầng của quy trình 12 bước khai phá cụm từ đặc trưng cho tác giả văn học tiếng Việt.](data/figures/fig00_pipeline_12steps_en.png)
*Hình 1: Kiến trúc 3 tầng của quy trình 12 bước khai phá cụm từ đặc trưng cho tác giả văn học tiếng Việt.*

| Bước | Tên giai đoạn | Công cụ / Thuật toán lõi | Tạo tác trung gian / Sản phẩm đầu ra |
|---:|---|---|---|
| **1** | Thu thập ngữ liệu & Xuất PDF | Wikisource MediaWiki API, BeautifulSoup4, ReportLab (Unicode TTF) | 48 tệp PDF nguồn sạch (`data/pdfs/`), 48 bản `.txt` đối soát và `metadata.csv` |
| **2** | Trích xuất PDF & Chuẩn hóa | PyMuPDF (`fitz`), chuẩn hóa Unicode NFC, bộ tách câu văn xuôi | `sentences.jsonl` (lưu văn bản gốc, NFC, số trang PDF) và `extraction_log.json` |
| **3** | Tách từ & Gán nhãn POS | VnCoreNLP-1.2 (`wseg,pos`) chạy lô UTF-8 kèm sentinel ranh giới | `tokens.jsonl` (`orig_form`, `match_form`, `pos`, `is_punct`, `is_proper_noun`) |
| **4** | Chia tập & Tạo Sequence DB | Chia cấp tác phẩm 8/2/2, xây từ điển chỉ từ Train | `vocab_token_to_id.json` và 4 tệp `train_<author>.spmf` |
| **5** | Khai phá mẫu tuần tự | SPMF 2.64 CM-SPAM (`maxgap = g + 1`, bật `#SID`) | Tập ứng viên hợp nhất (*union candidates*) của 4 tác giả Train |
| **6** | Đếm chính xác 3 đại lượng & $E_g$ | Bộ khớp vị trí $O_{g,h}(p, s)$ và dựng không gian cặp $E_g$ | $c_a(p), f_a(p), w_a(p)$, `modal_pos`, tỷ lệ `Np` và bảng 2×2 trên $E_g$ |
| **7** | Lọc chất lượng ứng viên | Ngưỡng $c_{\min}, w_{\min} \ge 2$, 34 mẫu POS VLSP2013, loại `Np` | Tập ứng viên đạt chuẩn ngôn ngữ học và đa tác phẩm |
| **8** | Tính điểm liên kết từ | PMI ($\log_2$) & Dunning $G^2$ trên $E_g$ (+ heuristic trigram) | Lọc liên kết dương ($n_{11} > e_{11}$), $\text{PMI} \ge 1{,}0$, $G^2 \ge 3{,}84$ |
| **9** | Tính điểm đặc trưng tác giả | Smoothed Log-Odds $A_a(p)$ ($\alpha = 0{,}5$) & Fightin' Words $z$ | Điểm đặc trưng và tỷ lệ xuất hiện so sánh giữa $D_a$ và $D_{\neg a}$ |
| **10** | Xếp hạng 2 tầng & Trích dẫn chứng | Lọc–xếp hạng theo $A_a(p)$ + phá hòa tất định + round-robin | Danh sách Top-20/Top-50 và câu dẫn chứng nguyên văn Train & Held-out |
| **11** | Đánh giá thực nghiệm | Dev sweep, B0–B2, Ablation A1–A3b, Held-out, Trigram, Cohen's $\kappa$ | Bảng CSV/JSON kết quả và bộ biểu đồ 300 DPI |
| **12** | Ứng dụng Web tương tác | Streamlit + PyMuPDF + VnCoreNLP-1.2 chạy cục bộ | Web App 4 tab tra cứu Top-$k$ và phân tích trực tiếp PDF |

*Bảng 2: Ánh xạ chi tiết 12 bước xử lý từ tệp PDF Public Domain đến ứng dụng Web tương tác.*

## 3.2. Xây dựng bộ ngữ liệu Public Domain và tiền xử lý tiếng Việt (Bước 1–3)

Toàn bộ 48 tác phẩm văn xuôi được thu thập tự động qua MediaWiki API từ **Wikisource tiếng Việt** [12–15] của 4 nhà văn đều đã qua đời hơn 50 năm tính đến năm 2026 (Thạch Lam mất năm 1942, Nam Cao 1951, Ngô Tất Tố 1954, Hồ Biểu Chánh 1958), bảo đảm 100% tình trạng Phạm vi công cộng theo Luật Sở hữu trí tuệ Việt Nam. Để cân bằng quy mô giữa truyện ngắn và tiểu thuyết (tránh một tiểu thuyết dài hàng trăm trang áp đảo hoàn toàn số token của corpus), đối với các tiểu thuyết dài của Hồ Biểu Chánh và hai tiểu thuyết *Lều chõng*, *Tắt đèn* của Ngô Tất Tố, nhóm trích thống nhất 2–3 chương đầu độc lập.

**Lý do chuẩn hóa thành 48 tệp PDF nguồn Unicode (Bước 1–2):** Vì đầu vào chuẩn của hệ thống thực tế là tài liệu PDF có số trang để truy vết câu dẫn chứng (và tái sử dụng trực tiếp ở Tab 4 của Web App), sau khi làm sạch khung điều hướng, bảng bản quyền và chú thích của Wikisource, mỗi tác phẩm được kết xuất bằng ReportLab thành tệp PDF khổ A4 nhúng font TrueType Unicode (*Times New Roman*) có chân trang đánh số `"Trang k"` (đồng thời lưu song song bản `.txt` tại `data/corpus/raw_texts/` để hậu kiểm). Ở Bước 2, PyMuPDF (`fitz`) trích xuất văn bản từng trang, loại bỏ dòng chân trang và tiêu đề trang đầu, chuẩn hóa về **Unicode NFC** (giữ nguyên toàn bộ dấu thanh, dấu câu và hư từ) rồi tách câu theo luật tất định dành cho văn xuôi tiếng Việt (có xử lý ngoại lệ từ viết tắt như `TS.`, `PGS.`, `v.v.`).

**Kỹ thuật Sentinel bảo toàn căn hàng câu cho VnCoreNLP-1.2 (Bước 3):** Văn xuôi đầu thế kỷ XX chứa rất nhiều dấu hai chấm, chấm phẩy và dấu ba chấm trong lời thoại; khi chạy VnCoreNLP ở chế độ lô, bộ tách câu nội bộ của VnCoreNLP có thể tự động chẻ một câu dài thành nhiều câu con, gây lệch chỉ số với số trang PDF trong `sentences.jsonl`. Để khắc phục triệt để, mô-đun `step03_tokenize_pos.py` chèn một token ranh giới duy nhất (`ZZZSENTBOUNDARYZZZ`) trên dòng riêng sau mỗi câu đầu vào (mỗi lô 2.500 câu, UTF-8 không BOM), sau đó phân tích tệp CoNLL đầu ra để ghép lại chính xác 1-1 toàn bộ **12.451 câu** và **210.512 token** (ném ngoại lệ ngay nếu sai lệch dù chỉ 1 câu). Mỗi token được gắn cờ `is_punct` (nhãn `CH` hoặc ký hiệu không chứa chữ cái) và `is_proper_noun` (nhãn `Np` và không phải dấu câu).

## 3.3. Chia tập ở cấp tác phẩm và xây dựng Cơ sở dữ liệu chuỗi SPMF (Bước 4)

Nhằm triệt tiêu hoàn toàn nguy cơ *Topic Confusion* và rò rỉ dữ liệu kiểm tra:
1. **Phân chia ở cấp Tác phẩm (*Work-level Split*):** 12 tác phẩm độc lập của mỗi tác giả được cố định thành **8 tác phẩm Train, 2 tác phẩm Dev và 2 tác phẩm Held-out Test** (tổng cộng 32 / 8 / 8 tác phẩm). Hàm `verify_work_level_splits()` kiểm tra toàn cục và ném `ValueError` nếu bất kỳ `work_id` nào xuất hiện ở nhiều hơn một tập.
2. **Từ điển chỉ xây từ tập Train (*Train-only Vocabulary*):** Bảng ánh xạ `vocab_token_to_id.json` chỉ lấy tập từ vựng duy nhất từ tập Train (**8.165 từ**, sắp xếp theo thứ tự từ điển để gán ID số nguyên từ `3` trở đi một cách tất định).
3. **Bảo toàn vị trí bằng hai mã giữ chỗ:** ID `1` dành riêng cho dấu câu (`<PUNCT>`) và ID `2` dành riêng cho từ ngoài từ điển (`<OOV>`). Cả hai mã giữ chỗ này **vẫn được ghi vào chuỗi SPMF** (`id1 -1 id2 -1 ... -1 -2`) để bảo toàn tuyệt đối khoảng cách giữa các từ (ví dụ trong `"a , b"`, dấu phẩy chiếm đúng 1 vị trí nên khoảng cách giữa `a` và `b` là $g = 1$, không bị kéo sát thành liền kề $g = 0$), đồng thời bị loại vĩnh viễn khỏi danh sách mẫu đầu ra ở Bước 5.

## 3.4. Khai phá ứng viên có ràng buộc và đếm lại chính xác 3 đại lượng (Bước 5–6)

Ở Bước 5, thuật toán CM-SPAM (SPMF 2.64) được gọi an toàn qua danh sách tham số `subprocess.run` (không dùng nội suy chuỗi shell) trên từng tệp `train_<author>.spmf`:

```text
java -Xmx2g -jar tools/spmf/spmf.jar run CM-SPAM train_<author>.spmf output.txt <rel_minsup> <min_len> <max_len> "" <g+1> true
```

Một chi tiết kỹ thuật quan trọng trong `step05_spmf_miner.py`: do SPMF nội bộ chuyển ngưỡng tương đối về ngưỡng nguyên bằng hàm làm tròn lên $\lceil \text{rel\_minsup} \times |D_a| \rceil$, sai số dấu phẩy động IEEE-754 khi tính $c_{\min} / |D_a|$ có thể khiến Java làm tròn lên $c_{\min} + 1$ và đánh rơi các mẫu biên. Vì vậy, hệ thống tính $\text{rel\_minsup} = (c_{\min} - 10^{-6}) / |D_a|$ rồi hậu lọc chặt `spmf_sup >= c_min` tại Python.

Sau khi loại bỏ các mẫu chứa mã giữ chỗ `{1, 2}`, tập ứng viên khai phá được từ 4 tác giả được **hợp nhất (*union*)** thành một tập ứng viên chung, sau đó Bước 6 dùng bộ khớp vị trí chính xác để đếm lại trên tập Train của **tất cả các tác giả**. Gọi $O_{g,h}(p, s)$ là tập tất cả các phép nhúng hợp lệ (kể cả khớp chồng lấp) của mẫu $p$ trong câu $s$, ba đại lượng đếm tách biệt được tính như sau:

$$c_a(p) = \sum_{s \in D_a} \mathbf{1}\!\left[|O_{g,h}(p, s)| > 0\right], \qquad f_a(p) = \sum_{s \in D_a} |O_{g,h}(p, s)|, \qquad w_a(p) = \left|\left\{w : \exists s \in w,\ |O_{g,h}(p, s)| > 0\right\}\right| \tag{3.1}$$

Bước hợp nhất và đếm lại này ngăn chặn đồng thời hai sai số nghiêm trọng: **(i)** không tưởng nhầm các mẫu dưới ngưỡng $c_{\min}$ bên tác giả đối chứng có số đếm bằng 0 (vốn sẽ làm phình ảo Log-Odds $A_a$); và **(ii)** tách biệt rạch ròi hỗ trợ câu $c_a$, tổng số lần xuất hiện $f_a$ và độ phủ tác phẩm $w_a$, đồng thời trích xuất chuỗi từ loại phổ biến nhất (`modal_pos`) cùng tỷ lệ dính tên riêng (`proper_noun_ratio`).

## 3.5. Bộ lọc chất lượng ngôn ngữ học đa tầng (Bước 7)

Trước khi bước vào giai đoạn xếp hạng, mỗi ứng viên phải vượt qua các cổng lọc chất lượng độc lập (cho phép bật/tắt riêng từng công tắc phục vụ thí nghiệm Ablation):
1. **Lọc định dạng từ & ngưỡng hỗ trợ:** Mọi thành phần đều là từ tiếng Việt hợp lệ (bắt đầu bằng chữ cái, không phải số thuần hay ký hiệu lạ) và thỏa $c_a(p) \ge c_{\min}$.
2. **Lọc độ phủ đa tác phẩm:** Yêu cầu $w_a(p) \ge w_{\min}$ (mặc định $w_{\min} = 2$ tác phẩm độc lập), nhằm loại bỏ các cụm từ chỉ bám vào bối cảnh hoặc nhân vật của một truyện duy nhất (Ablation A2).
3. **Lọc tên riêng (`Np`):** Một mẫu bị đánh dấu mang tên riêng (`has_proper_noun = True`) nếu `modal_pos` chứa nhãn `Np` hoặc tỷ lệ lần xuất hiện có chứa token `Np` đạt $\ge 50\%$ (Ablation A3 và A3b).
4. **Lọc mẫu từ loại (POS Templates):** Bigram phải thuộc danh sách **34 mẫu cặp từ loại văn học tiếng Việt** (`VALID_POS_PAIRS`, ví dụ `N+A`, `N+V`, `N+N`, `Nc+N`, `V+N`, `V+A`, `V+R`, `E+N`, `P+V`, `R+V`, `C+R`, `C+V`...), không chứa nhãn rác (`CH`, `?`, `X`, `Z`, `Ny`) và chứa **ít nhất 1 thực từ cốt lõi** thuộc `{N, Nc, Nu, V, A, R}` (với trigram yêu cầu $\ge 2$ thực từ). Riêng trong Ablation A3/A3b khi tắt bộ lọc `Np`, hàm `passes_pos_filter()` ánh xạ tạm `Np -> N` để cô lập hoàn toàn tác động của bộ lọc tên riêng mà không bị bộ lọc POS vô tình chặn thay.

## 3.6. Không gian sự kiện cặp từ E_g, tính điểm liên kết và nhánh Trigram (Bước 8)

Trên tập câu $D_a$ của tác giả mục tiêu, **không gian sự kiện cặp từ đồng nhất $E_g$** được định nghĩa là tập mọi cặp chỉ số vị trí $(i, j)$ trong cùng một câu thỏa $1 \le j - i \le g + 1$ sao cho cả $t_i$ và $t_j$ đều là token từ (không phải dấu câu). Đặt tổng số sự kiện $N = |E_g|$. Khi đó, mọi ô của bảng tiếp liên $2 \times 2$ cho bigram $(x, y)$ đều được trích từ **cùng một không gian $E_g$**:
- $n_{11} = f_a(x, y)$: số sự kiện có phần tử trái là $x$ và phần tử phải là $y$;
- $n_{1\cdot} = \text{count}(x \text{ đứng trái})$, $n_{\cdot 1} = \text{count}(y \text{ đứng phải})$;
- $n_{10} = n_{1\cdot} - n_{11}$, $n_{01} = n_{\cdot 1} - n_{11}$, $n_{00} = N - n_{11} - n_{10} - n_{01}$;
- Tần suất kỳ vọng độc lập $e_{uv} = \frac{n_{u\cdot}\, n_{\cdot v}}{N}$ ($u, v \in \{0, 1\}$).

Định nghĩa chặt chẽ trên $E_g$ đảm bảo mọi ô đều không âm và $n_{11} + n_{10} + n_{01} + n_{00} = N$ ngay cả khi $g \ge 1$ (tránh hoàn toàn lỗi dùng tần suất đơn từ chia tổng token gây âm ô $n_{10}$). Từ bảng $2 \times 2$, hai thước đo liên kết được tính:

$$\text{PMI}(x, y) = \log_2 \frac{n_{11} \cdot N}{n_{1\cdot} \cdot n_{\cdot 1}}, \qquad G^2(x, y) = 2 \sum_{u=0}^{1} \sum_{v=0}^{1} n_{uv} \ln \frac{n_{uv}}{e_{uv}} \tag{3.2}$$

với quy ước $0 \ln(0) = 0$. Các bảng suy biến ($N \le 0$, $n_{1\cdot} \le 0$, $n_{\cdot 1} \le 0$, $n_{11} \le 0$ hoặc có ô âm) trả về trạng thái tường minh `'insufficient_data'` thay vì 0 hoặc `NaN`. Ứng viên chỉ vượt qua cổng liên kết khi thỏa đồng thời **liên kết dương ($n_{11} > e_{11}$)**, **$\text{PMI} \ge 1{,}0$** và **$G^2 \ge 3{,}84$**.

**Nhánh mở rộng khám phá Trigram ($m = 3$):** Do bảng tiếp liên ba chiều $2 \times 2 \times 2$ rất thưa trên quy mô 12.451 câu, nhánh mở rộng Trigram sử dụng heuristic cặp liên tiếp nhỏ nhất (*minimum-pairwise heuristic*, gắn nhãn tường minh `heuristic_min_pairwise`):

$$\text{PMI}_{\text{tri}}(u_1, u_2, u_3) = \min\!\big(\text{PMI}(u_1, u_2),\ \text{PMI}(u_2, u_3)\big), \qquad G^2_{\text{tri}}(u_1, u_2, u_3) = \min\!\big(G^2(u_1, u_2),\ G^2(u_2, u_3)\big)$$

và yêu cầu cả hai cặp kề nhau đều có liên kết dương.

## 3.7. Tính điểm đặc trưng tác giả và Xếp hạng 2 tầng tất định (Bước 9–10)

Đặt $S_a = |D_a|$, $S_r = |D_{\neg a}|$, $s_a = c_a(p)$ và $s_r = c_{\neg a}(p)$. Điểm đặc trưng tác giả chính **Smoothed Log-Odds cấp câu $A_a(p)$** với hằng số làm mượt $\alpha = 0{,}5$ được xác định bởi:

$$A_a(p) = \ln\!\left(\frac{s_a + \alpha}{S_a - s_a + \alpha}\right) - \ln\!\left(\frac{s_r + \alpha}{S_r - s_r + \alpha}\right) \tag{3.3}$$

Song song đó, hệ thống tính **Fightin' Words z-score** của Monroe et al. (2008) [9] sử dụng Informative Dirichlet Prior từ tỷ lệ nền toàn corpus (với bigram dùng tần suất sự kiện $f_a, N_a, f_r, N_r$ và cường độ prior $a_0 = 1000{,}0$; với trigram dùng số đếm cấp câu):

$$\delta_a(p) = \ln\!\left(\frac{y_a + a_p}{n_a - y_a + a_0 - a_p}\right) - \ln\!\left(\frac{y_r + a_p}{n_r - y_r + a_0 - a_p}\right), \qquad z_a^{\text{FW}}(p) = \frac{\delta_a(p)}{\sqrt{\frac{1}{y_a + a_p} + \frac{1}{y_r + a_p}}} \tag{3.4}$$

**Kiến trúc xếp hạng 2 tầng tất định (*Two-Stage Deterministic Ranking*):** Vì PMI (đơn vị *bit*), $G^2$ (thang $\chi^2$ không chặn trên) và $A_a(p)$ (log-odds tự nhiên) đo lường các thuộc tính trực giao trên các thang đo không thể cộng tuyến tính, hệ thống **tuyệt đối không sử dụng công thức tổng trọng số tùy tiện**. Thay vào đó:
- **Tầng 1 (Cổng lọc chất lượng):** Loại bỏ mọi ứng viên không đạt một trong các điều kiện $c_a \ge c_{\min}$, $w_a \ge w_{\min}$, mẫu POS, lọc `Np`, $n_{11} > e_{11}$, $\text{PMI} \ge 1{,}0$ và $G^2 \ge 3{,}84$.
- **Tầng 2 (Xếp hạng theo tính đặc trưng):** Sắp xếp toàn bộ ứng viên đạt lọc theo $A_a(p)$ giảm dần; nếu hòa điểm, phá hòa tất định theo khóa `(-log_odds_aa, -c_a, -w_a, -f_a, pattern_raw)` để bảo đảm thứ hạng giống hệt nhau 100% ở mọi lần thực thi.
- **Trích dẫn chứng ngữ cảnh xoay vòng (*Round-Robin Concordance*):** Với mỗi cụm trong Top-$k$, Bước 10 trích tối đa 5 câu từ Train và 3 câu từ Held-out Test bằng thuật toán chọn xoay vòng qua từng tác phẩm khác nhau, lưu kèm số trang PDF, chỉ số token khớp, khoảng cách thực tế `observed_gaps` và chuỗi highlight `[token]`.

## 3.8. Ví dụ số kiểm chứng giải tích

Để bảo đảm các công thức (3.2) và (3.3) được cài đặt đúng tuyệt đối trước khi chạy trên dữ liệu thật, nhóm sử dụng bộ ví dụ số giải tích chuẩn đã thiết lập từ Báo cáo Giữa kỳ [16]:

1. **Kiểm chứng liên kết từ (PMI & $G^2$):** Xét bảng $2 \times 2$ với $n_{11} = 20,\ n_{10} = 30,\ n_{01} = 20,\ n_{00} = 930$. Ta có:
   - $N = 1000,\ n_{1\cdot} = 50,\ n_{\cdot 1} = 40,\ n_{0\cdot} = 950,\ n_{\cdot 0} = 960$.
   - Kỳ vọng độc lập $e_{11} = \frac{50 \times 40}{1000} = 2{,}0 < 20$ (thỏa liên kết dương).
   - $\text{PMI} = \log_2\!\left(\frac{20 \times 1000}{50 \times 40}\right) = \log_2(10) \approx \mathbf{3{,}3219}$ bit.
   - $G^2 = 2 \left[20 \ln\frac{20}{2} + 30 \ln\frac{30}{48} + 20 \ln\frac{20}{38} + 930 \ln\frac{930}{912}\right] \approx \mathbf{74{,}5820}$.
2. **Kiểm chứng độ đặc trưng tác giả ($A_a$):** Xét $S_a = 100,\ s_a = 20$ và $S_r = 200,\ s_r = 4$ với $\alpha = 0{,}5$. Ta thu được:
   - $A_a(p) = \ln\!\left(\frac{20{,}5}{80{,}5}\right) - \ln\!\left(\frac{4{,}5}{196{,}5}\right) = -1{,}3678 - (-3{,}7766) = \mathbf{+2{,}4088}$.

Cả hai kết quả giải tích này được mã hóa thành ca kiểm thử hồi quy tự động (`Pytest #7` và `Pytest #8` trong Chương 4).

---

# CHƯƠNG 4: KIẾN TRÚC HỆ THỐNG, CÀI ĐẶT VÀ KIỂM THỬ

## 4.1. Kiến trúc mô-đun và khả năng tái lập thực nghiệm

Hệ thống được cài đặt hoàn toàn bằng **Python 3.12** theo nguyên tắc trách nhiệm đơn lẻ (*Single Responsibility Principle*), tách rõ 11 bước xử lý dưới thư mục `src/`, điều phối tập trung qua `src/run_pipeline.py`, bộ kiểm thử tự động dưới `tests/` và giao diện Web tương tác tại `app/streamlit_app.py`:

```text
AuthorCollocationMining/
├── README.md                              # Hướng dẫn cài đặt, chạy pytest, pipeline và Streamlit
├── requirements.txt                       # Danh sách thư viện Python chuẩn xác
├── pytest.ini                             # Cấu hình đường dẫn kiểm thử tự động
├── configs/
│   └── experiment_config.json             # Nhật ký cấu hình đóng băng & phiên bản môi trường
├── src/
│   ├── config.py                          # Đường dẫn, 4 tác giả, 34 mẫu POS, PipelineConfig
│   ├── step01_collect_corpus.py           # Thu thập 48 tác phẩm Wikisource + xuất 48 PDF Unicode
│   ├── step02_extract_preprocess.py       # Trích xuất PDF theo trang (PyMuPDF), NFC, tách câu
│   ├── step03_tokenize_pos.py             # Tách từ & gán nhãn POS bằng VnCoreNLP-1.2 + sentinel
│   ├── step04_split_seqdb.py              # Kiểm tra rò rỉ work-level + xây từ điển & tệp .spmf
│   ├── step05_spmf_miner.py               # Bao bọc SPMF 2.64 CM-SPAM (maxgap = g + 1)
│   ├── step06_counting.py                 # Đếm chính xác (c_a, f_a, w_a) và dựng không gian E_g
│   ├── step07_filters.py                  # Bộ lọc c_min, w_min, POS, Np hỗ trợ Ablation A1–A3b
│   ├── step08_association.py              # Tính PMI, Dunning G² + nhánh heuristic Trigram
│   ├── step09_author_score.py             # Tính Smoothed Log-Odds A_a(p) và Fightin' Words z
│   ├── step10_ranking.py                  # Lọc–xếp hạng 2 tầng tất định + trích dẫn chứng round-robin
│   ├── step11_experiments.py              # Dev sweep, B0–B2, A1–A3b, Trigram, xuất CSV/JSON & 6 hình
│   └── run_pipeline.py                    # CLI điều phối toàn bộ quy trình (--skip-collect, --experiments-only)
├── tests/
│   ├── test_counting_and_constraints.py   # 6 ca kiểm thử phép đếm, gap, dấu câu và không gian E_g
│   ├── test_scoring.py                    # 5 ca kiểm thử công thức PMI, G², A_a, biên & liên kết âm
│   └── test_spmf_and_leakage.py           # 3 ca kiểm thử độ khớp SPMF live và chống rò rỉ Test
└── app/
    └── streamlit_app.py                   # Ứng dụng Web 4 tab + Live Local PDF Analyzer
```

Để bảo đảm tính tái lập hoàn toàn (*reproducibility*), mọi lượt thực nghiệm đều ghi tự động cấu hình đóng băng (`frozen_b2_config`), mốc thời gian UTC, tổng số liệu ngữ liệu và phiên bản môi trường thực thi (**Windows 11, Python 3.12.10, OpenJDK 21.0.10, VnCoreNLP-1.2, SPMF 2.64 CM-SPAM v0.97**) vào `configs/experiment_config.json`.

## 4.2. Lược đồ dữ liệu và các tạo tác trung gian

Toàn bộ dữ liệu trung gian được chuẩn hóa theo các định dạng văn bản mở (`.csv`, `.jsonl`, `.json`, `.spmf`) với bảng mã UTF-8 để mọi bước có thể kiểm toán độc lập (Bảng 3).

| Thực thể | Đường dẫn lưu trữ | Các trường lược đồ chính | Vai trò trong hệ thống |
|---|---|---|---|
| **Tác phẩm (Work)** | `data/corpus/metadata.csv` | `work_id`, `author_id`, `title`, `year`, `source_url`, `downloaded_at`, `license_status`, `split`, `pdf_path` | Truy vết nguồn gốc, kiểm toán bản quyền Public Domain và cố định tập chia. |
| **Câu (Sentence)** | `data/corpus/sentences.jsonl` | `sent_id`, `work_id`, `author_id`, `split`, `page_num`, `raw_text`, `normalized_text` | Bảo toàn văn bản gốc kèm liên kết chính xác đến số trang của tệp PDF. |
| **Token / POS** | `data/corpus/tokens.jsonl` | `sent_id`, `tokens[{token_idx, orig_form, match_form, pos, is_punct, is_proper_noun}]` | Mã hóa chuỗi SPMF, kiểm tra khoảng cách vị trí, lọc POS và tên riêng `Np`. |
| **Cơ sở dữ liệu chuỗi** | `data/processed/seqdb/train_*.spmf` | `vocab_token_to_id.json`, chuỗi số nguyên SPMF (`-1`, `-2`) và `train_*_sids.json` | Đầu vào chuẩn cho thuật toán SPMF CM-SPAM, cô lập hoàn toàn tập Train. |
| **Kết quả & Dẫn chứng** | `results/tables/topk_evidence_*.json` | `rank`, `pattern`, `modal_pos`, `c_a`, `f_a`, `w_a`, `PMI`, `G²`, `A_a`, `FW z`, chỉ số Test, `train_evidence`, `test_evidence` | Nguồn dữ liệu thống nhất cho báo cáo định lượng và backend Web App Streamlit. |

*Bảng 3: Các thực thể dữ liệu cốt lõi, tệp lưu trữ trung gian và các trường lược đồ chính.*

## 4.3. Chi tiết cài đặt các mô-đun lõi

1. **Bộ chú giải lô VnCoreNLP-1.2 (`step03_tokenize_pos.py`):** Chạy `java -Xmx2g -jar VnCoreNLP-1.2.jar -annotators wseg,pos` trên các tệp tạm UTF-8 (không BOM) theo từng lô 2.500 câu kèm token ranh giới `ZZZSENTBOUNDARYZZZ`, hoàn thành toàn bộ 12.451 câu trong ~38 giây với độ khớp ranh giới 100%.
2. **Trình bao bọc SPMF CM-SPAM (`step05_spmf_miner.py`):** Gọi `spmf.jar` bằng danh sách tham số an toàn, quy đổi `spmf_maxgap = max_gap + 1`, tính `rel_minsup = (c_min - 1e-6) / |D_a|` để tránh lỗi làm tròn lên của Java `ceil()`, bóc tách đồng thời danh sách `#SID`, thời gian thực thi (ms) và bộ nhớ RAM đỉnh (MB) từ `stdout`.
3. **Bộ đếm chính xác hai nhánh (`step06_counting.py`):** Với bài toán chính bigram ($m = 2$, không giới hạn `max_span`), cài đặt thuật toán duyệt tuyến tính một lượt độ phức tạp $O(T \cdot (g + 1))$ hoàn thành đếm lại toàn bộ corpus dưới 1 giây. Với mẫu dài hơn ($m \ge 3$ như Trigram) hoặc có ràng buộc `max_span`, sử dụng chỉ mục đảo theo từ đầu tiên (`by_first`) kết hợp hàm tìm kiếm quay lui `find_embeddings_in_sentence()` (hỗ trợ cả cờ `forbid_cross_clause_punct`).
4. **Bộ lọc linh hoạt cho Ablation (`step07_filters.py`):** Cho phép bật/tắt độc lập `filter_pos`, `filter_proper_nouns` và `min_work_coverage`, kèm ánh xạ `Np -> N` khi `allow_proper_nouns=True` để cô lập chính xác ảnh hưởng của bộ lọc tên riêng trong A3 và A3b.
5. **Bộ đệm tính toán thực nghiệm (`step11_experiments.py`):** Tái sử dụng kết quả khai phá CM-SPAM và không gian sự kiện $E_g$ theo khóa `(min_len, max_len, max_gap, min_support)` giữa B2 và các cấu hình Ablation A1–A3b, đảm bảo tính nhất quán tuyệt đối về tập ứng viên đầu vào.

## 4.4. Kiểm thử đơn vị và kiểm thử tích hợp bằng Pytest

Toàn bộ các bất biến phép đếm, ràng buộc khoảng cách/dấu câu, công thức tính điểm, độ khớp giữa SPMF 2.64 và Python cũng như cam kết không rò rỉ dữ liệu kiểm tra được xác minh bằng **14 ca kiểm thử tự động `pytest`** dưới thư mục `tests/` (kết quả **14/14 PASSED** trong 2,05–2,82 giây), bao phủ trọn vẹn 6 ca bắt buộc từ Bảng 6 Báo cáo Giữa kỳ [16] và ví dụ số chuẩn Mục 3.8 (Bảng 4).

| STT | Tên ca kiểm thử (`pytest`) | Mục tiêu xác minh (Bảng 6 Giữa kỳ & Mục 3.8) | Trạng thái |
|---:|---|---|---|
| 1 | `test_table6_case1_support_vs_occurrence` | Câu `'a b a b'`, mẫu `(a, b)`, $g = 0 \Rightarrow c_a = 1,\ f_a = 2,\ w_a = 1$ (Ca 1). | **PASSED** |
| 2 | `test_table6_case2_gap_off_by_one` | Câu `'a x b'`, mẫu `(a, b)` $\Rightarrow$ không khớp ở $g = 0$, khớp đúng ở $g = 1$ (Ca 2). | **PASSED** |
| 3 | `test_table6_case3_no_cross_sentence_match` | Hai câu tách biệt `'a'` và `'b'` $\Rightarrow$ 0 lần khớp với mọi $g \in \{0, 1, 2\}$ (Ca 3). | **PASSED** |
| 4 | `test_table6_case4_work_coverage_distinct_works_only` | Nhiều lần khớp trên nhiều câu thuộc cùng 1 tác phẩm `w1` $\Rightarrow w_a = 1$ (Ca 4). | **PASSED** |
| 5 | `test_punctuation_occupies_gap_position_and_not_selectable` | Dấu phẩy chiếm 1 vị trí gap, bị chặn khi bật `forbid_cross_clause_punct`, không bao giờ được chọn làm thành phần mẫu. | **PASSED** |
| 6 | `test_event_space_consistency_with_occurrence_count` | Trên $E_g$ ($g \in \{0,1,2\}$): $n_{11} == f_a$, mọi ô $\ge 0$ và $n_{11}+n_{10}+n_{01}+n_{00} == N$. | **PASSED** |
| 7 | `test_midterm_section37_worked_example_association` | Kiểm chứng ví dụ số Mục 3.8: $N = 1000,\ e_{11} = 2{,}0,\ \text{PMI} = 3{,}3219,\ G^2 = 74{,}5820$. | **PASSED** |
| 8 | `test_midterm_section37_worked_example_author_score` | Kiểm chứng ví dụ số Mục 3.8: $A_a = +2{,}4088$ ($\alpha = 0{,}5$). | **PASSED** |
| 9 | `test_table6_case5_zero_reference_count_is_finite` | Số đếm đối chứng bằng 0 ($s_r = 0$) vẫn cho $A_a$ và $z_a^{\text{FW}}$ hữu hạn, không lỗi `log(0)` (Ca 5). | **PASSED** |
| 10 | `test_degenerate_tables_return_insufficient_data` | Bảng suy biến (tổng = 0, $n_{11} = 0$, hoặc ô âm) trả tường minh `'insufficient_data'`. | **PASSED** |
| 11 | `test_negative_association_flagged` | Liên kết âm ($n_{11} = 10 < e_{11} = 250$) bị gắn cờ `is_positive=False` dù $G^2 > 100$. | **PASSED** |
| 12 | `test_spmf_cm_spam_exact_parity_with_python_counter` | Chạy trực tiếp `spmf.jar` CM-SPAM, kiểm chứng `#SUP` khớp 100% bộ đếm Python với $g \in \{0, 1, 2\}$. | **PASSED** |
| 13 | `test_table6_case6_modifying_test_split_never_changes_train_output` | Thay đổi hoàn toàn tập Test giữ nguyên từng bit từ điển Train, số đếm và Top-$k$ (Ca 6). | **PASSED** |
| 14 | `test_work_level_split_leakage_raises` | Đặt cùng một `work_id` vào cả `train` và `test` bị phát hiện và ném `ValueError`. | **PASSED** |

*Bảng 4: Tổng hợp 14 ca kiểm thử tự động (`pytest`) xác minh phép đếm, tính điểm, độ khớp SPMF và chống rò rỉ dữ liệu.*

## 4.5. Ứng dụng Web tương tác Demo bằng Streamlit (Bước 12)

Ứng dụng Web cục bộ (`app/streamlit_app.py`) được xây dựng bằng **Streamlit**, kết nối trực tiếp tới các tệp JSON/CSV kết quả và bộ phân tích PyMuPDF + VnCoreNLP-1.2 cục bộ thông qua 4 thẻ chức năng trực quan:

1. **Tab 1 — Tra cứu Top-$k$ & Dẫn chứng (Concordance):** Cho phép chọn bất kỳ cấu hình thực nghiệm nào trong 9 hệ thống (B0–B2, B2_g2, A1–A3b, Trigram), chọn 1 trong 4 tác giả, điều chỉnh Top-$k$ (5–50), lọc nhanh theo ngưỡng $c_a$, $w_a$ hoặc từ khóa, đồng thời xem đối chiếu song song các câu dẫn chứng nguyên văn trên tập **Train** và **Held-out Test** với từ khóa khớp được tô sáng màu vàng kèm tên tác phẩm, số trang PDF và khoảng cách thực tế quan sát được (Hình 2).

![Hình 2: Giao diện Tab 1 của ứng dụng Web Streamlit — Tra cứu danh sách Top-k và đối chiếu thống kê.](data/webapp_screenshots/app_tab1_topk_explorer.png)
*Hình 2: Giao diện Tab 1 của ứng dụng Web Streamlit — Tra cứu danh sách Top-k và đối chiếu thống kê của hệ thống B2.*

2. **Tab 2 — Bảng điều khiển So sánh B0–B2 & Ablation:** Trình bày bảng tổng hợp đầy đủ 9 cấu hình thực nghiệm, hai biểu đồ so sánh trực quan và toàn bộ lưới khảo sát 9 cấu hình siêu tham số trên tập Dev (Hình 3).

![Hình 3: Giao diện Tab 2 của ứng dụng Web Streamlit — Bảng điều khiển so sánh B0–B2, Ablation A1–A3b và Dev sweep.](data/webapp_screenshots/app_tab2_experiments.png)
*Hình 3: Giao diện Tab 2 của ứng dụng Web Streamlit — Bảng điều khiển so sánh B0–B2, Ablation A1–A3b và Dev sweep.*

3. **Tab 3 — Ngữ liệu & Provenance (48 tác phẩm):** Hiển thị bảng danh mục kiểm toán toàn bộ 48 tác phẩm văn học Public Domain kèm năm sáng tác, tập chia `train/dev/test`, số câu, số token từ, độ dài câu trung bình và đường dẫn Wikisource gốc (Hình 4).

![Hình 4: Giao diện Tab 3 của ứng dụng Web Streamlit — Kiểm tra nguồn gốc (Provenance) của 48 tác phẩm Public Domain.](data/webapp_screenshots/app_tab3_corpus.png)
*Hình 4: Giao diện Tab 3 của ứng dụng Web Streamlit — Kiểm tra nguồn gốc (Provenance) của 48 tác phẩm Public Domain.*

4. **Tab 4 — Phân tích trực tiếp PDF / Văn bản mới:** Cho phép tải lên tệp PDF/TXT hoặc dán trực tiếp đoạn văn bản tiếng Việt để chạy PyMuPDF + VnCoreNLP-1.2 **hoàn toàn cục bộ** (không gửi dữ liệu ra dịch vụ bên ngoài) với cơ chế bảo vệ tài nguyên nghiêm ngặt (**kích thước tối đa 5 MB**, **xử lý tối đa 30 trang đầu**, tự động xóa tệp tạm trong khối `finally`). Hệ thống trả về đồng thời hai kết quả: *(i)* bảng đối chiếu mức độ khớp với hồ sơ Top-50 đóng băng của hệ thống B2 cho cả 4 tác giả, và *(ii)* danh sách các cụm từ có liên kết PMI/$G^2$ mạnh nhất tự khám phá bên trong chính văn bản người dùng tải lên (Hình 5).

![Hình 5: Giao diện Tab 4 của ứng dụng Web Streamlit — Công cụ phân tích trực tiếp tệp PDF và văn bản tiếng Việt cục bộ.](data/webapp_screenshots/app_tab4_live_analyzer.png)
*Hình 5: Giao diện Tab 4 của ứng dụng Web Streamlit — Công cụ phân tích trực tiếp tệp PDF và văn bản tiếng Việt cục bộ.*

---

# CHƯƠNG 5: THỰC NGHIỆM, KẾT QUẢ VÀ PHÂN TÍCH CHUYÊN SÂU

## 5.1. Thống kê bộ ngữ liệu văn học tiếng Việt Public Domain

Sau khi hoàn tất Bước 1–3, bộ ngữ liệu gồm **48 tác phẩm độc lập** (348 trang PDF trích xuất thành công 100%, 0 trang lỗi) tạo ra **12.451 câu** và **210.512 token** — trong đó gồm **179.524 token từ** (từ vựng Train duy nhất là **8.165 từ**) và **30.988 token dấu câu** được bảo toàn vị trí để tính khoảng cách `gap`. Bảng 5 và Hình 6 tổng hợp phân bố dữ liệu trên 4 tác giả và 3 tập chia cấp tác phẩm (chi tiết cả 48 tác phẩm xem Phụ lục A).

| Tác giả | Tác phẩm (Tr/Dev/Te) | Số trang PDF | Câu Train | Câu Dev | Câu Test | Tổng số câu | Token từ | Độ dài câu TB (từ) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Thạch Lam** | 12 (8/2/2) | 62 | 1.343 | 462 | 233 | 2.038 | 29.373 | 14,41 |
| **Nam Cao** | 12 (8/2/2) | 84 | 2.895 | 489 | 782 | 4.166 | 48.261 | 11,58 |
| **Ngô Tất Tố** | 12 (8/2/2) | 55 | 1.281 | 191 | 335 | 1.807 | 28.169 | 15,59 |
| **Hồ Biểu Chánh** | 12 (8/2/2) | 147 | 2.829 | 865 | 746 | 4.440 | 73.721 | 16,60 |
| **Tổng cộng** | **48 (32/8/8)** | **348** | **8.348** | **2.007** | **2.096** | **12.451** | **179.524** | **14,42** |

*Bảng 5: Thống kê chi tiết bộ ngữ liệu 48 tác phẩm theo 4 tác giả và tập chia cấp tác phẩm Train/Dev/Test.*

![Hình 6: Phân bố số câu theo tập chia Train/Dev/Test (trái) và quy mô token từ đã tách từ theo từng tác giả (phải).](data/figures/fig01_corpus_overview_en.png)
*Hình 6: Phân bố số câu theo tập chia Train/Dev/Test (trái) và quy mô token từ đã tách từ theo từng tác giả (phải).*

Ngay ở cấp độ thống kê vĩ mô, sự khác biệt bút pháp giữa bốn nhà văn đã bộc lộ rõ: **Nam Cao** nổi bật với lối viết hiện thực giàu lời thoại ngắn, dồn nén nên có độ dài câu trung bình ngắn nhất (**11,58 từ/câu**), trong khi **Hồ Biểu Chánh** (**16,60 từ/câu**) và **Ngô Tất Tố** (**15,59 từ/câu**) ưa chuộng câu ghép nhiều vế mô tả bối cảnh và đối đáp dài. Ngoài ra, do quy mô số câu Train giữa các tác giả có sự chênh lệch tự nhiên (từ 1.281 câu của Ngô Tất Tố đến 2.895 câu của Nam Cao), việc sử dụng thước đo chuẩn hóa tỷ suất như Log-Odds $A_a(p)$ theo $S_a$ và $S_r$ là bắt buộc để không thiên vị các tác giả có tập văn bản lớn hơn.

## 5.2. Khảo sát tham số trên tập Dev: Ảnh hưởng của `max_gap` và `c_min` (RQ1)

Toàn bộ thực nghiệm được chạy trên cùng một máy tính Windows (Python 3.12.10, OpenJDK 21.0.10, VnCoreNLP-1.2, SPMF 2.64 CM-SPAM v0.97). Để chốt cấu hình siêu tham số mà **tuyệt đối không chạm vào 8 tác phẩm Test**, nhóm tiến hành khảo sát lưới 9 cấu hình trên 8 tác phẩm **Dev** với $g \in \{0, 1, 2\}$ và $c_{\min} \in \{3, 5, 10\}$ (giữ cố định $w_{\min} = 2$, $\text{PMI} \ge 1{,}0$, $G^2 \ge 3{,}84$, bật lọc POS và `Np`). Kết quả trình bày ở Bảng 6 và Hình 7.

| $g$ | $c_{\min}$ | Ứng viên CM-SPAM | Đạt lọc / TG | SPMF (ms) | RAM đỉnh (MB) | Dev Ret@20 | Dev Dir@20 | Dev $A_a$@20 | Dev PMI@20 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 3 | 4.749 | 683,5 | 8.098 | 291,0 | 37,5% | 98,8% | +1,577 | 5,23 |
| 0 | 5 | 1.860 | 313,0 | 4.541 | 192,7 | 38,8% | 97,5% | +1,571 | 5,18 |
| 0 | 10 | 498 | 87,2 | 2.599 | 100,6 | 75,0% | 97,5% | +1,809 | 4,68 |
| 1 | 3 | 8.616 | 963,5 | 8.725 | 308,5 | 43,8% | 98,8% | +1,824 | 4,17 |
| **1** | **5** | **3.356** | **438,5** | **5.548** | **194,6** | **43,8%** | **98,8%** | **+1,824** | **4,17** |
| 1 | 10 | 866 | 123,8 | 2.783 | 104,0 | 66,2% | 91,2% | +1,685 | 3,79 |
| 2 | 3 | 12.315 | 1.130,0 | 8.659 | 307,3 | 46,2% | 100,0% | +1,845 | 3,78 |
| 2 | 5 | 4.835 | 513,5 | 6.056 | 197,8 | 46,2% | 100,0% | +1,845 | 3,78 |
| 2 | 10 | 1.306 | 147,0 | 3.170 | 103,0 | 63,7% | 95,0% | +1,808 | 3,42 |

*Bảng 6: Kết quả khảo sát lưới 9 cấu hình siêu tham số trên tập Dev ($g \in \{0, 1, 2\} \times c_{\min} \in \{3, 5, 10\}$).*

![Hình 7: Ảnh hưởng của ràng buộc khoảng cách $g$ và ngưỡng hỗ trợ $c_{\min}$ lên số lượng ứng viên và thời gian chạy CM-SPAM.](data/figures/fig03_gap_minsup_sweep_en.png)
*Hình 7: Ảnh hưởng của ràng buộc khoảng cách $g$ và ngưỡng hỗ trợ $c_{\min}$ lên số lượng ứng viên và thời gian chạy CM-SPAM.*

**Phân tích trả lời RQ1:**
- **Tác động của `max_gap` ($g$):** Tại $c_{\min} = 5$, khi nới lỏng $g$ từ `0` lên `1` và `2`, số ứng viên hợp nhất do CM-SPAM sinh ra tăng mạnh từ **1.860** lên **3.356 (+80,4%)** và **4.835 (+160,0%)**; thời gian chạy tăng nhẹ từ 4,54 giây lên 5,55 giây và 6,06 giây (RAM đỉnh ~193–198 MB). Trên tập Dev, `Ret@20` tăng từ 38,8% lên 43,8% ($g=1$) và 46,2% ($g=2$), kéo `Dev A_a@20` từ +1,571 lên +1,824 và +1,845. Tuy nhiên, **PMI trung bình giảm đơn điệu** từ **5,18 $\to$ 4,17 $\to$ 3,78** do các cặp từ xa nhau hơn có độ chặt cú pháp lỏng dần.
- **Tác động của `min_support` ($c_{\min}$):** Tại $g = 1$, hạ $c_{\min}$ xuống `3` làm phình ứng viên gấp **2,57 lần** (8.616 ứng viên, tốn 8,73 giây và 308,5 MB RAM) nhưng **không mang lại bất kỳ cải thiện nào** cho Top-20 (`Ret@20` giữ nguyên 43,8%, `Dev A_a` giữ nguyên +1,824). Ngược lại, nâng $c_{\min}$ lên `10` quá khắt khe: số mẫu đạt lọc rớt xuống chỉ còn trung bình 123,8 cụm/tác giả, làm tụt `Dev Dir@20` xuống 91,2% và `Dev Dir@50` xuống chỉ còn **78,0%** do bỏ lỡ nhiều cụm đặc trưng của các tác giả có số câu nhỏ (Thạch Lam, Ngô Tất Tố).

Từ bằng chứng tập Dev, nhóm đóng băng cấu hình đề xuất **B2** là **($g = 1,\ c_{\min} = 5,\ w_{\min} = 2,\ \text{PMI} \ge 1{,}0,\ G^2 \ge 3{,}84$, bật POS & `Np`)** trước khi đánh giá một lần duy nhất trên tập Held-out Test.

## 5.3. Đối chứng đường cơ sở (B0–B2), Ablation (A1–A3b) và Phân tích Held-out (RQ2–RQ4)

Chín hệ thống đóng băng được đánh giá một lần duy nhất trên **8 tác phẩm Held-out hoàn toàn mới** (2 tác phẩm/tác giả, tổng 2.096 câu). Kết quả trung bình vĩ mô trên 4 tác giả trình bày ở Bảng 7 và Hình 8.

| Hệ thống | Cấu hình | Ứng viên | Đạt lọc/TG | Ret@20 | Dir@20 | Dir(Ret)@20 | Test $A_a$@20 | Np@20 | 1W@20 | PMI@20 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **B0** | $m=2, g=0$ (thuần $f_a$) | 1.860 | 575,8 | 81,2% | 72,5% | 71,1% | +0,778 | 4% | 8% | 4,40 |
| **B1** | $m=2, g=0$ (2 tầng) | 1.860 | 313,0 | 48,8% | 96,2% | **100,0%** | +1,869 | 0% | 0% | 5,18 |
| **B2 (Đề xuất)** | **$m=2, g=1$ (2 tầng)** | **3.356** | **438,5** | **53,8%** | **97,5%** | **100,0%** | **+1,965** | **0%** | **0%** | **4,17** |
| **B2_g2** | $m=2, g=2$ (2 tầng) | 4.835 | 513,5 | 52,5% | 97,5% | 100,0% | +1,933 | 0% | 0% | 3,78 |
| **A1_noPOS** | B2 tắt lọc POS | 3.356 | 655,0 | 56,2% | 97,5% | 100,0% | +1,977 | 0% | 0% | 4,19 |
| **A2_noCov** | B2 tắt phủ TP ($w_{\min}=1$) | 3.356 | 489,8 | 41,2% | 97,5% | 100,0% | +1,866 | 0% | **30%** | 4,54 |
| **A3_noNp** | B2 tắt lọc `Np` ($w_{\min}=2$) | 3.356 | 444,2 | 52,5% | 97,5% | 100,0% | +1,937 | **8%** | 0% | 4,21 |
| **A3b_noNp_w1** | B2 tắt cả `Np` & $w_{\min}=1$ | 3.356 | 531,0 | **26,2%** | 97,5% | 100,0% | +1,628 | **39%** | **59%** | 5,31 |
| **B2_tri** | Trigram ($m=3, g=1, c_{\min}=3$) | 2.155 | 175,0 | 28,7% | 98,8% | 100,0% | +1,545 | 0% | 0% | 2,93 |

*Bảng 7: Đánh giá trung bình vĩ mô (macro-average) trên tập Held-out Test cho 9 cấu hình B0–B2, A1–A3b và B2_tri.*

![Hình 8: So sánh các đường cơ sở (B0–B2) và Ablation (A1–A3) trên tác phẩm Held-out theo tỷ lệ khái quát Top-20 (trái) và điểm Log-Odds $A_a(p)$ trung bình (phải).](data/figures/fig02_baselines_ablation_en.png)
*Hình 8: So sánh các đường cơ sở (B0–B2) và Ablation (A1–A3) trên tác phẩm Held-out theo tỷ lệ khái quát Top-20 (trái) và điểm Log-Odds $A_a(p)$ trung bình (phải).*

### 5.3.1. Đối chứng xếp hạng 2 tầng so với đường cơ sở tần suất (B1/B2 vs. B0 — RQ2)

Mặc dù đường cơ sở tần suất **B0** có tỷ lệ giữ lại thô cao nhất (**81,2%**), kết quả này thực chất đến từ các cặp từ phổ thông xuất hiện trong mọi văn bản tiếng Việt như *"người ta"*, *"một cái"*, *"không có"*, *"không biết"*, *"trong nhà"*. Do thiếu chọn lọc tính đặc trưng, độ nhất quán hướng của B0 chỉ đạt **72,5%** (71,1% trên cụm xuất hiện lại) và điểm đặc trưng Held-out trung bình $A_a$ chỉ là **+0,778** (đồng thời vẫn dính 4% tên riêng và 8% cụm đơn tác phẩm). Áp dụng lọc liên kết 2 tầng và xếp hạng theo $A_a(p)$ nâng độ đúng hướng lên **96,2% (B1)** và **97,5% (B2 — 100,0% trên nhóm cụm tái xuất hiện)**, đẩy điểm Held-out $A_a$ lên **+1,869 (B1)** và **+1,965 (B2, cao gấp 2,53 lần B0)**, đồng thời giảm nhiễu `Np` và đơn tác phẩm về **0%**.

### 5.3.2. So sánh mẫu có khoảng cách với mẫu liền kề (B2 vs. B1 và B2_g2 — RQ1)

Cho phép xen tối đa 1 token (**B2, $g = 1$**) giúp cải thiện rõ rệt khả năng khái quát sang tác phẩm mới so với liền kề **B1 ($g = 0$)**: `Ret@20` tăng thêm **+5,0%** (từ 48,8% lên **53,8%** — riêng Thạch Lam tăng mạnh **+15,0%** từ 25,0% lên 40,0%), `Dir@20` tăng từ 96,2% lên **97,5%** và Test $A_a$ tăng từ +1,869 lên **+1,965**. Ngược lại, khi mở rộng tiếp sang **$g = 2$ (`B2_g2`)**, tập ứng viên phình thêm +44% (4.835 ứng viên) nhưng cả `Ret@20` (giảm còn 52,5%), Test $A_a$ (+1,933) và PMI trung bình (3,78) đều suy giảm. Điều này khẳng định **$g = 1$ là điểm vận hành tối ưu** cho bài toán khai phá cụm từ đặc trưng tác giả tiếng Việt.

### 5.3.3. Phân tích phễu lọc và thí nghiệm Ablation A1–A3b (RQ4)

Để làm rõ vai trò riêng rẽ của từng cổng lọc trong hệ thống B2, Bảng 8 thống kê số lượng ứng viên bị loại ở từng bước trên 3.356 ứng viên hợp nhất ban đầu.

| Tác giả | Ứng viên hợp nhất | Loại `< c_min` | Loại `< w_min` | Loại `Np` | Loại `POS` | Loại liên kết âm | Loại `PMI/G²` | **Đạt lọc cuối** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Thạch Lam | 3.356 | 2.898 | 57 | 5 | 134 | 0 | 28 | **234** |
| Nam Cao | 3.356 | 2.124 | 114 | 5 | 427 | 31 | 163 | **492** |
| Ngô Tất Tố | 3.356 | 2.922 | 57 | 1 | 133 | 0 | 18 | **225** |
| Hồ Biểu Chánh | 3.356 | 1.274 | 242 | 18 | 700 | 75 | 244 | **803** |
| **Trung bình / TG** | **3.356** | **2.304,5** | **117,5** | **7,3** | **348,5** | **26,5** | **113,3** | **438,5** |

*Bảng 8: Thống kê phễu lọc ứng viên (Filter Funnel) của hệ thống đề xuất B2 ($g = 1$) trên từng tác giả.*

Kết hợp Bảng 7, Bảng 8 và Hình 9, tác động của ba nhóm bộ lọc trong thí nghiệm Ablation bộc lộ rất sâu sắc:
- **Ablation A1 (Tắt lọc POS — `A1_noPOS`):** Số ứng viên đạt lọc phình thêm **+49,4%** (từ 438,5 lên 655,0 cụm/tác giả). Một điểm thú vị cần phân tích kỹ: về mặt chỉ số tự động, `A1_noPOS` đạt `Ret@20 = 56,2%` và `Test A_a = +1,977`, nhỉnh hơn B2 một chút (`53,8%` và `+1,965`). Tuy nhiên, kiểm tra trực tiếp tệp kết quả `topk_A1_noPOS.csv` cho thấy mức tăng này là do hàng loạt **cặp hư từ / liên từ ghép mảnh** lọt vào Top-20 — chẳng hạn ở Hồ Biểu Chánh xuất hiện *"đó … thì"* (`P + C`), *"rồi … rằng"* (`C + C`), *"thôi … chớ"* (`T + C`), *"nói … đó"* (`V + P`), *"nói … như vậy"* (`V + X`); còn ở Nam Cao, tắt lọc POS thậm chí đẩy tước hiệu nhân vật *"bà … phó"* (`N + Z`, trích từ *"bà phó Thụ"* trong *Một bữa no*) lên ngay hạng #1! Các cặp hư từ hiển nhiên dễ tái xuất hiện trong mọi truyện mới (làm tăng ảo `Ret@20`), nhưng làm suy giảm nghiêm trọng chất lượng cụm từ văn học và kéo hệ số tương quan hạng Spearman $\rho$ giữa Train và Test từ `0,129` (B2) xuống `0,086` (A1).
- **Ablation A2 (Tắt độ phủ đa tác phẩm — `A2_noCov`, $w_{\min} = 1$):** Đưa **30%** cụm chỉ xuất hiện trong đúng 1 tác phẩm vào Top-20 (lên tới 45% ở Thạch Lam và 40% ở Ngô Tất Tố), khiến `Ret@20` giảm mạnh **-12,5%** (từ 53,8% xuống 41,2%).
- **Ablation A3 & A3b (Tắt lọc tên riêng `Np` — `A3_noNp` và `A3b_noNp_w1`):** Khi tắt lọc `Np` nhưng vẫn giữ $w_{\min} = 2$ (`A3`), tỷ lệ tên riêng tăng lên 8% (vì một số danh xưng/tên lặp qua 2 truyện như *"ông … huyện"*, *"chị … hai"*). Khi tắt **đồng thời** cả bộ lọc `Np` lẫn ngưỡng phủ đa tác phẩm (`A3b`), hiệu ứng *Topic Confusion* bùng phát dữ dội (Hình 9 trái): **39%** Top-20 bị ô nhiễm bởi tên nhân vật — lên tới **55%** ở Hồ Biểu Chánh (*"thím … giáo"*, *"cậu … tú-tài"*, *"cô … bang-biện"*, *"thằng … tý"*, *"con … quyên"*, *"cai … bưởi"*), **45%** ở Thạch Lam và **40%** ở Nam Cao (*"cụ … bá"*, *"lão … hạc"*, *"vợ … điền"*, *"dì … hảo"*, *"thị … nở"*) — kéo tỷ lệ đơn tác phẩm lên **59%** và làm `Ret@20` sụp đổ xuống chỉ còn **26,2%**.

![Hình 9: Tỷ lệ nhiễu tên riêng (`Np`) trong Top-20 dưới các cấu hình A3, A3b so với B2 (trái) và khả năng khái quát Held-out của B2 theo từng tác giả (phải).](data/figures/fig04_ablation_np_and_per_author_en.png)
*Hình 9: Tỷ lệ nhiễu tên riêng (`Np`) trong Top-20 dưới các cấu hình A3, A3b so với B2 (trái) và khả năng khái quát Held-out của B2 theo từng tác giả (phải).*

### 5.3.4. Khái quát hóa Held-out của hệ thống đề xuất B2 theo từng tác giả (RQ3)

Bảng 9 phân rã hiệu quả khái quát hóa của hệ thống đề xuất **B2** trên từng tác giả riêng biệt.

| Tác giả | Ret@20 | Dir@20 | Dir(Ret)@20 | Test $A_a$@20 | Ret@50 | Dir@50 | PMI@20 | Độ phủ TB (Train) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Hồ Biểu Chánh** | 70,0% | 100,0% | 100,0% | +2,194 | 80,0% | 98,0% | 3,91 | 5,15 / 8 TP |
| **Nam Cao** | 55,0% | 90,0% | 100,0% | +1,116 | 42,0% | 92,0% | 3,46 | 2,95 / 8 TP |
| **Ngô Tất Tố** | 50,0% | 100,0% | 100,0% | +2,302 | 34,0% | 96,0% | 4,45 | 3,20 / 8 TP |
| **Thạch Lam** | 40,0% | 100,0% | 100,0% | +2,247 | 34,0% | 98,0% | 4,89 | 3,15 / 8 TP |
| **Trung bình vĩ mô** | **53,8%** | **97,5%** | **100,0%** | **+1,965** | **47,5%** | **96,0%** | **4,17** | **3,61 / 8 TP** |

*Bảng 9: Kết quả khái quát hóa trên tác phẩm Held-out của hệ thống đề xuất B2 ($g = 1$) theo từng tác giả.*

Sự chênh lệch tỷ lệ giữ lại giữa 4 tác giả có lý giải rất rõ ràng về mặt ngôn ngữ và quy mô dữ liệu:
- **Hồ Biểu Chánh** đạt mức chuyển giao mạnh nhất (**70% Ret@20, 80% Ret@50, 100% đúng hướng**) nhờ tập Test lớn (746 câu) và hệ phương ngữ Nam Bộ xuyên suốt mọi tác phẩm.
- **Ngô Tất Tố** đạt **50% Ret@20 và 100% đúng hướng** dù 7/8 tác phẩm Train thuộc tập phóng sự *Việc làng* (1940) còn tác phẩm Test chủ lực là tiểu thuyết *Tắt đèn* (1939) — chứng minh các cụm như *"sân … đình"* (xuất hiện 6 lần trong *Tắt đèn*), *"đều … phải"*, *"một … lũ"*, *"tiến … vào"*, *"cổng … làng"* thực sự là dấu ấn văn phong chứ không chỉ là chủ đề cục bộ.
- **Thạch Lam** có `Ret@20 = 40%` (tăng mạnh so với 25% ở B1) do 2 truyện ngắn Held-out (*Trở về* và *Trong bóng tối buổi chiều*) có tổng dung lượng chỉ **233 câu**, nhưng 100% cụm giữ được đều đúng hướng.
- **Nam Cao** có `Ret@20 = 55%` và `Dir(Ret) = 100%`, song `Dir@20 = 90%` (có 2 cụm là *"bốn … cái"* và *"nghiến … răng"* không xuất hiện trong 2 truyện Test của Nam Cao mà tình cờ xuất hiện 1–2 lần bên tác giả đối chứng) và `Test A_a = +1,116`. Nguyên nhân là tập Train Nam Cao có truyện *Chí Phèo* dài 885 câu (chiếm 30,6% tập Train) nên các cụm gắn đại từ *"hắn"* chiếm ưu thế ở Top-8, trong khi tác phẩm Test *Đôi mắt* (1948) sáng tác ở giai đoạn kháng chiến có ngôi kể và bối cảnh trí thức khác hẳn giai đoạn 1940–1944.

### 5.3.5. Phân tích sâu hiệu ứng đường nền làm mượt (α = 0,5) khi S_a < S_r và kiểm chứng tỷ suất thực chứng thô

Khi quan sát biểu đồ phân tán ở Hình 11(b), một đặc điểm thống kê quan trọng cần được giải thích minh bạch: tồn tại **4 đường điểm nằm ngang** tại các tung độ $+2{,}08$ (Thạch Lam), $+1{,}66$ (Ngô Tất Tố), $+0{,}59$ (Hồ Biểu Chánh) và $+0{,}52$ (Nam Cao).

**Nguyên nhân toán học:** Trong mô hình so sánh *1 tác giả với 3 tác giả còn lại*, số câu tập Test của mỗi tác giả luôn nhỏ hơn đáng kể so với tổng số câu của 3 tác giả đối chứng ($S_a^{\text{test}} < S_r^{\text{test}}$; đặc biệt Thạch Lam chỉ có $S_a = 233$ so với $S_r = 1.863$, tỷ lệ ~1:8). Với hằng số làm mượt cộng $\alpha = 0{,}5$ trong Công thức (3.3), mọi cụm không xuất hiện ở cả hai phía trên tập Test ($c_a^{\text{test}} = 0,\ c_r^{\text{test}} = 0$) không cho giá trị $0$ mà quy về **đường nền làm mượt dương**:

$$A_a^{\text{test}}(0, 0) = \ln\!\left(\frac{0{,}5}{S_a^{\text{test}} + 0{,}5}\right) - \ln\!\left(\frac{0{,}5}{S_r^{\text{test}} + 0{,}5}\right) = \ln\!\left(\frac{S_r^{\text{test}} + 0{,}5}{S_a^{\text{test}} + 0{,}5}\right) > 0 \tag{5.1}$$

Đây cũng là lý do trong Bảng 7 ngay cả Ablation `A3b` (nhiều tên riêng không tái xuất hiện trên Test) vẫn có `Dir@20 = 97,5%` — và khẳng định nguyên tắc đánh giá cốt lõi của đề tài là **bắt buộc đọc đồng thời `Ret@20`, `Dir(Ret)@20` và đánh giá thủ công `P@20`**, tuyệt đối không chỉ dựa đơn lẻ vào `Dir@20` hay `Test A_a`.

Để kiểm chứng chặt chẽ rằng khả năng khái quát hóa của hệ thống **B2** là hoàn toàn thực chất chứ không phải hệ quả của hiệu ứng làm mượt, nhóm kiểm tra **tỷ suất thực chứng thô (không dùng bất kỳ tham số làm mượt nào)** $\frac{c_a^{\text{test}}}{S_a^{\text{test}}} > \frac{c_r^{\text{test}}}{S_r^{\text{test}}}$ trên toàn bộ các cụm thực sự tái xuất hiện trong Top-20 của cả 4 tác giả (Bảng 10).

| Tác giả | $S_a^{\text{test}}$ | $S_r^{\text{test}}$ | Mốc làm mượt $A_a(0,0)$ | Số cụm tái xuất hiện ($c_a^{\text{test}} > 0$) | **Tỷ suất thô vượt trội ($\frac{c_a}{S_a} > \frac{c_r}{S_r}$)** | Số cụm $(0, 0)$ | Số cụm $(0, >0)$ |
|---|---:|---:|---:|---:|---:|---:|---:|
| Thạch Lam | 233 | 1.863 | +2,077 | 8 / 20 (40%) | **8 / 8 (100,0%)** | 7 | 5 |
| Nam Cao | 782 | 1.314 | +0,519 | 11 / 20 (55%) | **11 / 11 (100,0%)** | 7 | 2 |
| Ngô Tất Tố | 335 | 1.761 | +1,658 | 10 / 20 (50%) | **10 / 10 (100,0%)** | 8 | 2 |
| Hồ Biểu Chánh | 746 | 1.350 | +0,593 | 14 / 20 (70%) | **14 / 14 (100,0%)** | 6 | 0 |
| **Tổng cộng** | **2.096** | — | — | **43 / 80 (53,8%)** | **43 / 43 (100,0%)** | **28** | **9** |

*Bảng 10: Kiểm chứng tỷ suất thực chứng thô (không làm mượt) trên nhóm tái xuất hiện và phân rã hiệu ứng làm mượt ($\alpha = 0{,}5$) trên B2 Top-20.*

Kết quả ở Bảng 10 mang tính khẳng định tuyệt đối: **100,0% (43 trên 43 cụm)** tái xuất hiện trên 8 tác phẩm Held-out chưa từng thấy đều có tỷ suất thô thực sự lớn hơn nhóm đối chứng. Đồng thời, phân tích toán học ở (5.1) chỉ ra hướng cải tiến tự nhiên cho phiên bản sau: thay hằng số $\alpha = 0{,}5$ bằng **prior tỷ lệ theo kích thước nhóm** ($\alpha_a = \alpha_0 \frac{S_a}{S_a + S_r},\ \alpha_r = \alpha_0 \frac{S_r}{S_a + S_r}$) để điểm chuẩn khi $(0,0)$ bằng đúng $0$.

## 5.4. Phân tích định tính Top-k cụm từ đặc trưng và Dẫn chứng nguyên văn

Hình 10 trực quan hóa Top-10 cụm từ đặc trưng của cả 4 nhà văn do hệ thống **B2 ($g = 1$)** khai phá, trong khi Hình 11 minh họa rõ tính trực giao giữa liên kết từ (PMI) và độ đặc trưng tác giả ($A_a$) — chứng minh lý do không được gộp tuyến tính hai đại lượng này — cùng sự duy trì hướng dương từ tập Train sang tập Held-out trên Top-50.

![Hình 10: Top-10 cụm từ đặc trưng của từng nhà văn được khai phá bởi hệ thống đề xuất B2 (CM-SPAM, $g = 1$).](data/figures/fig05_top10_per_author_en.png)
*Hình 10: Top-10 cụm từ đặc trưng của từng nhà văn được khai phá bởi hệ thống đề xuất B2 (CM-SPAM, $g = 1$).*

![Hình 11: Tính trực giao giữa liên kết từ PMI và độ đặc trưng tác giả $A_a(p)$ (trái) và độ ổn định hướng từ tập Train sang tập Held-out Test Top-50 (phải).](data/figures/fig06_pmi_vs_specificity_heldout_en.png)
*Hình 11: Tính trực giao giữa liên kết từ PMI và độ đặc trưng tác giả $A_a(p)$ (trái) và độ ổn định hướng từ tập Train sang tập Held-out Test Top-50 (phải).*

Dưới đây là bảng phân tích Top-8 cụm từ đặc trưng của từng tác giả (Bảng 11–14). Khác với các bảng tóm lược bị cắt đầu câu, toàn bộ các câu dẫn chứng dưới đây được trình bày **đầy đủ nguyên văn theo chuẩn KWIC**, **in đậm chính xác các từ khớp**, ghi rõ **số trang PDF**, **khoảng cách thực tế (`gap`)** và bổ sung **câu kiểm chứng trên tác phẩm Held-out Test** (khi cụm từ tái xuất hiện ở tập Test).

### 5.4.1. Cụm từ đặc trưng và dẫn chứng của Thạch Lam

Văn phong Thạch Lam (1910–1942, lãng mạn trữ tình tinh tế) hiện lên đậm nét qua các tổ hợp giàu cảm giác, ánh sáng/bóng tối và sắc thái hoài niệm như *"những … ngày"*, *"trong … bóng tối"*, *"chiếc … áo"*, *"cơn … gió"*, *"nắm … chặt"*, bên cạnh *"mùi … thơm"* (hạng #11, có khớp `gap = 1` trong *"mùi phở thơm"*) và *"cái … cảm giác"* (hạng #16).

| Hạng | Cụm từ (POS) | Thống kê (Train) | Điểm số | Câu dẫn chứng nguyên văn đầy đủ (kèm số trang PDF & gap thực tế) |
|---:|---|---|---|---|
| **#1** | **trên … tỉnh** (`N + N`) | $c=9, f=9$ $w=2/8$ | PMI = 5,24 $A_a = +4{,}60$ $z^{\text{FW}} = 3{,}14$ | **Train** [*Dưới bóng hoàng lan*, tr. 4, `gap=0`]: "Có cô nhà cũng đỡ vắng, và bà cậu cũng đỡ buồn; hàng ngày cô chạy sang chơi giúp đỡ bà cụ giã cối trầu và nói chuyện đến người đi vắng ở **trên** **tỉnh** đã lâu không về thăm nhà." |
| **#2** | **những … ngày** (`L + N`) | $c=26, f=28$ $w=5/8$ | PMI = 4,69 $A_a = +4{,}54$ Test = +4,29 ($c_{\text{te}}=4$) | **Train** [*Dưới bóng hoàng lan*, tr. 1, `gap=0`]: "Tuy vậy chàng cảm thấy chính bà che chở cho chàng, cũng như **những** **ngày** chàng còn nhỏ." <br> **Held-out** [*Trở về*, tr. 4, `gap=0`]: "Tâm nhớ lại rõ rệt **những** **ngày** trẻ." |
| **#3** | **chiếc … áo** (`Nc + N`) | $c=7, f=8$ $w=4/8$ | PMI = 5,06 $A_a = +4{,}36$ $z^{\text{FW}} = 3{,}05$ | **Train** [*Gió lạnh đầu mùa*, tr. 2, `gap=0`]: "Thằng Xuân đến mó vào **chiếc** **áo** của Sơn, nó chưa thấy cái áo như thế bao giờ." |
| **#4** | **em … bé** (`N + N`) | $c=7, f=7$ $w=3/8$ | PMI = 5,11 $A_a = +4{,}36$ $z^{\text{FW}} = 2{,}96$ | **Train** [*Hai đứa trẻ*, tr. 4, `gap=0`]: "Đầu **em** **bé** nặng dần trên người Liên; chị ngồi yên không động đậy." |
| **#5** | **cơn … gió** (`Nc + N`) | $c=7, f=7$ $w=2/8$ | PMI = 7,80 $A_a = +4{,}36$ $z^{\text{FW}} = 2{,}96$ | **Train** [*Gió lạnh đầu mùa*, tr. 1, `gap=0`]: "Nhìn ra ngoài sân, Sơn thấy đất khô trắng, luôn luôn **cơn** **gió** vi vu làm bốc lên những màn bụi nhỏ, thổi lăn những cái lá khô lạo xạo." |
| **#6** | **trong … bóng tối** (`E + N`) | $c=6, f=6$ $w=5/8$ | PMI = 4,48 $A_a = +4{,}22$ Test = +3,70 ($c_{\text{te}}=2$) | **Train** [*Hai đứa trẻ*, tr. 4, `gap=0`]: "Chừng ấy người **trong** **bóng tối** mong đợi một cái gì tươi sáng cho sự sống nghèo khổ hằng ngày của họ." <br> **Held-out** [*Trong bóng tối buổi chiều*, tr. 1, `gap=0`]: "...cái ánh sáng buổi trưa mùa đông tuy mờ sạm cũng đủ làm cho họ nhấp nháy mắt và đưa tay lên che, như những người vừa bước **trong** **bóng tối** ra." |
| **#7** | **ngày … trước** (`N + A`) | $c=6, f=6$ $w=3/8$ | PMI = 4,41 $A_a = +4{,}22$ $z^{\text{FW}} = 2{,}85$ | **Train** [*Dưới bóng hoàng lan*, tr. 1, `gap=0`]: "Thanh định rõ nhìn: con mèo của bà chàng, con mèo già vẫn chơi đùa với chàng **ngày** **trước**." |
| **#8** | **nắm … chặt** (`V + A`) | $c=6, f=6$ $w=3/8$ | PMI = 10,01 $A_a = +4{,}22$ $z^{\text{FW}} = 2{,}85$ | **Train** [*Hai đứa trẻ*, tr. 5, `gap=0`]: "Liên quay lại nhìn em thấy An cũng đã ngủ say, tay **nắm** **chặt** tà áo chị và đầu vẫn dựa vào vai." |

*Bảng 11: Top-8 cụm từ đặc trưng của Thạch Lam (B2, $g = 1$) kèm thống kê và câu dẫn chứng nguyên văn đầy đủ.*

### 5.4.2. Cụm từ đặc trưng và dẫn chứng của Nam Cao

Văn phong hiện thực tâm lý của Nam Cao (1915–1951) thể hiện rõ nét qua lối kể lời nửa trực tiếp gắn với đại từ nhân xưng ngôi ba lạnh lùng, dứt khoát (*"hắn … chửi"*, *"hắn … thấy"*, *"hắn … chỉ"*, *"thị … lại"*, *"hắn … bảo"*, *"hắn … nghĩ"*, *"hắn … cứ"*), cùng các tổ hợp mang sức nặng tâm lý ở hạng kế tiếp như *"suốt … đời"* (#9, $w=6/8$), *"một … kẻ"* (#10, $w=4/8$) và *"nghiến … răng"* (#17, $\text{PMI}=10{,}19$). Đáng chú ý, B2 bắt được nhiều phép khớp có khoảng cách `gap = 1` rất tự nhiên như *"hắn càu nhàu chửi"* (trên tác phẩm Held-out *Trẻ con không được ăn thịt chó*), *"hắn và bảo"*, *"hắn vẩn-vơ nghĩ"*.

| Hạng | Cụm từ (POS) | Thống kê (Train) | Điểm số | Câu dẫn chứng nguyên văn đầy đủ (kèm số trang PDF & gap thực tế) |
|---:|---|---|---|---|
| **#1** | **hắn … chửi** (`P + V`) | $c=25, f=30$ $w=2/8$ | PMI = 3,89 $A_a = +4{,}57$ Test = +2,72 ($c_{\text{te}}=4$) | **Train** [*Chí Phèo*, tr. 1, `gap=0`]: "Bao giờ cũng thế, cứ rượu xong là **hắn** **chửi**." <br> **Held-out** [*Trẻ con không được ăn thịt chó*, tr. 1, `gap=1`]: "Ấy thế là **hắn** càu nhàu **chửi** tục." |
| **#2** | **hắn … thấy** (`P + V`) | $c=25, f=25$ $w=2/8$ | PMI = 2,59 $A_a = +4{,}57$ Test = +2,13 ($c_{\text{te}}=2$) | **Train** [*Chí Phèo*, tr. 3, `gap=0`]: "Không còn kêu gào chửi bới; và không còn nghe kêu gào chửi bới, **hắn** **thấy** hình như không hăng-hái nữa." <br> **Held-out** [*Trẻ con không được ăn thịt chó*, tr. 1, `gap=0`]: "**Hắn** **thấy** lúc này mà phải bò gối ngồi nhà thì cái đời thật khổ." |
| **#3** | **hắn … chỉ** (`P + R`) | $c=14, f=14$ $w=3/8$ | PMI = 1,40 $A_a = +4{,}01$ Test = +0,52 ($c_{\text{te}}=1$) | **Train** [*Chí Phèo*, tr. 3, `gap=0`]: "Cụ giắt Chí-Phèo đứng dậy, giục thêm vài tiếng nữa, và Chí Phèo chịu đi; **hắn** **chỉ** cố khập-khiễng cái chân như bị què." <br> **Held-out** [*Trẻ con không được ăn thịt chó*, tr. 5, `gap=0`]: "Họ cũng thừa biết cả cửa nhà cơ nghiệp nhà **hắn** **chỉ** có hai cái bát chậu ấy thôi." |
| **#4** | **thị … lại** (`V + R`*) | $c=13, f=13$ $w=3/8$ | PMI = 1,95 $A_a = +3{,}93$ Test = +2,13 ($c_{\text{te}}=2$) | **Train** [*Chí Phèo*, tr. 10, `gap=0`]: "...thế mà hai má lại bóp vào mới thật là tai hại: nếu má phinh phính thì mặt **thị** **lại** còn được hao hao như mặt lợn..." <br> **Held-out** [*Trẻ con không được ăn thịt chó*, tr. 3, `gap=0`]: "Rồi **thị** **lại** nghĩ rằng: nếu mía lách đem đi chợ mà không có người mua thì chẳng ai đem đến chợ." |
| **#5** | **bốn … cái** (`M + Nc`) | $c=12, f=13$ $w=2/8$ | PMI = 4,16 $A_a = +3{,}86$ Test = -0,58 ($c_{\text{te}}=0$) | **Train** [*Chí Phèo*, tr. 12, `gap=0`]: "Hắn oẹ ba **bốn** **cái**." |
| **#6** | **hắn … bảo** (`P + V`) | $c=10, f=10$ $w=3/8$ | PMI = 1,19 $A_a = +3{,}68$ $z^{\text{FW}} = 2{,}73$ | **Train** [*Lão Hạc*, tr. 6, `gap=1`]: "Đến khi con trai lão về, tôi sẽ trao lại cho **hắn** và **bảo** hắn: “Đây là cái vườn mà ông cụ thân sinh ra anh đã cố để lại cho anh trọn vẹn: cụ thà chết chứ không chịu bán đi một sào...”." |
| **#7** | **hắn … nghĩ** (`P + V`) | $c=10, f=10$ $w=3/8$ | PMI = 2,15 $A_a = +3{,}68$ $z^{\text{FW}} = 2{,}73$ | **Train** [*Chí Phèo*, tr. 14, `gap=1`]: "Nếu thị không vào, cứ để **hắn** vẩn-vơ **nghĩ** mãi, thì đến khóc được mất." |
| **#8** | **hắn … cứ** (`P + R`) | $c=10, f=11$ $w=2/8$ | PMI = 2,09 $A_a = +3{,}68$ Test = +1,62 ($c_{\text{te}}=1$) | **Train** [*Chí Phèo*, tr. 1, `gap=0`]: "A hà! phải đấy, **hắn** **cứ** thế mà chửi, hắn cứ chửi đứa chết mẹ nào đẻ ra thân hắn, đẻ ra thằng Chí-Phèo!" <br> **Held-out** [*Trẻ con không được ăn thịt chó*, tr. 1, `gap=0`]: "Óc **hắn** **cứ** luẩn quẩn nghĩ đến hai thứ đấy." |

*\*Ghi chú: Từ cổ "thị" bị VnCoreNLP-1.2 gán nhầm nhãn `V` thay vì đại từ `P` (được phân tích ở Mục 5.7).*
*Bảng 12: Top-8 cụm từ đặc trưng của Nam Cao (B2, $g = 1$) kèm thống kê và câu dẫn chứng nguyên văn đầy đủ.*

### 5.4.3. Cụm từ đặc trưng và dẫn chứng của Ngô Tất Tố

Ngô Tất Tố (1894–1954) tái hiện sinh động không khí hương ước, đình đám và tệ nạn làng xã Bắc Bộ qua các tổ hợp *"đều … phải"*, *"tiến … vào"*, *"một … lũ"*, *"là … làng"* (`gap = 1`: *"là người làng"*, *"là việc làng"*), *"sân … đình"*, *"ông … trùm"*, cùng *"chiêng … trống"* (#9), *"hàng … tổng"* (#17), *"cổng … làng"* (#19) và *"dao … thớt"* (#20). Đặc biệt, 5/8 cụm đầu bảng chuyển giao trực tiếp sang tiểu thuyết Held-out *Tắt đèn* với độ tin cậy rất cao.

| Hạng | Cụm từ (POS) | Thống kê (Train) | Điểm số | Câu dẫn chứng nguyên văn đầy đủ (kèm số trang PDF & gap thực tế) |
|---:|---|---|---|---|
| **#1** | **đều … phải** (`R + V`) | $c=11, f=11$ $w=3/8$ | PMI = 4,17 $A_a = +4{,}85$ Test = +3,27 ($c_{\text{te}}=2$) | **Train** [*Việc làng: Con gà thờ*, tr. 3, `gap=0`]: "Các con **đều** **phải** nem nép không dám ho he." <br> **Held-out** [*Tắt đèn (Chương I–III)*, tr. 2, `gap=0`]: "Tiếng chửi om sòm như giục mấy chục cặp mắt ngơ ngẩn của bọn thợ cày **đều** **phải** nghiêng về phía đình." |
| **#2** | **đôi … gà** (`M + N`) | $c=10, f=10$ $w=3/8$ | PMI = 4,64 $A_a = +4{,}76$ $z^{\text{FW}} = 3{,}20$ | **Train** [*Việc làng: Con gà thờ*, tr. 1, `gap=0`]: "**Đôi** **gà** mới lạ làm sao!" |
| **#3** | **tiến … vào** (`V + E`) | $c=8, f=8$ $w=4/8$ | PMI = 4,65 $A_a = +4{,}55$ Test = +2,76 ($c_{\text{te}}=1$) | **Train** [*Việc làng: Góc chiếu giữa đình*, tr. 2, `gap=0`]: "Theo nó, một bọn lố nhố độ hai chục người **tiến** **vào** trong rạp." <br> **Held-out** [*Tắt đèn (Chương I–III)*, tr. 4, `gap=0`]: "Lững thững ở ngoài **tiến** **vào**, nó đặt quang gánh xuống sân đình, và mời ông lý ra xem." |
| **#4** | **trong … rạp** (`E + N`) | $c=8, f=8$ $w=2/8$ | PMI = 4,73 $A_a = +4{,}55$ $z^{\text{FW}} = 3{,}04$ | **Train** [*Việc làng: Góc chiếu giữa đình*, tr. 2, `gap=0`]: "**Trong** **rạp** đông nghịt những người." |
| **#5** | **một … lũ** (`M + Nc`) | $c=7, f=8$ $w=5/8$ | PMI = 3,58 $A_a = +4{,}42$ Test = +3,27 ($c_{\text{te}}=2$) | **Train** [*Việc làng: Cái án ông cụ*, tr. 1, `gap=0`]: "Rồi **một** **lũ** tuần phu nghênh ngang đi ra đầu làng với một đoàn tay thước mã tấu, chiêng trống, cờ quạt, coi bộ như sắp có cuộc nghênh tiếp ông quan nào đó." <br> **Held-out** [*Tắt đèn (Chương I–III)*, tr. 1, `gap=0`]: "Hôm nay, vì cổng làng chưa mở, chúng phải chia quãng đứng rải rác ở hai vệ đường, giống như **một** **lũ** phu cờ chờ đón những ông quan lớn." |
| **#6** | **là … làng** (`V + N`) | $c=7, f=7$ $w=4/8$ | PMI = 2,39 $A_a = +4{,}42$ Test = +3,27 ($c_{\text{te}}=2$) | **Train** [*Việc làng: Cỗ oản tuần sóc*, tr. 2, `gap=1`]: "Tôi tuy không phải **là** người **làng** M.H. nhưng đến trọ học ở làng ấy và nhà trọ tôi lại ở gần nhà ông ta." <br> **Held-out** [*Tắt đèn (Chương I–III)*, tr. 3, `gap=1`]: "Chẳng qua việc **là** việc **làng**, chứ việc riêng nhà ai!..." |
| **#7** | **sân … đình** (`N + N`) | $c=7, f=7$ $w=3/8$ | PMI = 6,17 $A_a = +4{,}42$ Test = +4,24 ($c_{\text{te}}=6$) | **Train** [*Việc làng: Cái án ông cụ*, tr. 1, `gap=0`]: "Họ đứng rải rác khắp trong giải vũ, ngoài tường bao lan, và họ lố nhố ở trước **sân** **đình**." <br> **Held-out** [*Tắt đèn (Chương I–III)*, tr. 3, `gap=0`]: "Còn độ hai chục con nữa đều phải vâng lệnh ông lý, theo gót trương tuần và tuần phủ lũ lượt kéo vào **sân** **đình**, chờ khi phải chịu tội thay cho chủ." |
| **#8** | **ông … trùm** (`N + N`) | $c=7, f=8$ $w=2/8$ | PMI = 4,86 $A_a = +4{,}42$ $z^{\text{FW}} = 3{,}04$ | **Train** [*Việc làng: Cỗ oản tuần sóc*, tr. 2, `gap=0`]: "Chết vì đầu năm đến giờ, ông ta lại mới lên ngôi \"**ông** **trùm**\"." |

*Bảng 13: Top-8 cụm từ đặc trưng của Ngô Tất Tố (B2, $g = 1$) kèm thống kê và câu dẫn chứng nguyên văn đầy đủ.*

### 5.4.4. Cụm từ đặc trưng và dẫn chứng của Hồ Biểu Chánh

Hồ Biểu Chánh (1885–1958) tạo ra dấu ấn phương ngữ và khẩu ngữ Nam Bộ vượt trội nhất trong toàn bộ benchmark: **7/8 cụm đầu bảng** tái xuất hiện dày đặc trên hai tiểu thuyết Held-out (*Ai làm được* và *Lòng dạ đàn bà*) với độ phủ tập Train lên đến 7–8/8 tác phẩm (*"chớ … không"*, *"chớ … phải"* `gap=1`, *"vô … nhà"*, *"đi … vô"* cả `gap=0` và `gap=1` *"đi thẳng vô"*, *"thi … đậu"*, *"chớ … có"*, *"bước … vô"*).

| Hạng | Cụm từ (POS) | Thống kê (Train) | Điểm số | Câu dẫn chứng nguyên văn đầy đủ (kèm số trang PDF & gap thực tế) |
|---:|---|---|---|---|
| **#1** | **chớ … không** (`C + R`) | $c=53, f=53$ $w=8/8$ | PMI = 3,10 $A_a = +5{,}36$ Test = +2,54 ($c_{\text{te}}=3$) | **Train** [*Con nhà nghèo (Chương 1–2)*, tr. 1, `gap=0`]: "Trong mâm cây chỉ có hai món ăn mà thôi, một chén muối sả với một dĩa cá lóc chừng ba bốn khứa, mà là cá Cai tuần Bưởi câu được hồi trưa, **chớ** **không** phải cá mua ngoài chợ nên mỗi khứa lớn chừng bằng ngón chơn." <br> **Held-out** [*Ai làm được (Chương I–II)*, tr. 10, `gap=0`]: "Ông cãi lẽ, nói rằng con còn khờ dại, nó thấy đàng kia nghèo nên nó chê **chớ** **không** phải tại cớ nào khác, vậy để thủng thẳng mà dỗ nó, chẳng nên vội lắm." |
| **#2** | **chớ … phải** (`C + V`) | $c=40, f=40$ $w=7/8$ | PMI = 3,83 $A_a = +5{,}08$ Test = +2,54 ($c_{\text{te}}=3$) | **Train** [*Con nhà nghèo (Chương 1–2)*, tr. 1, `gap=1`]: "...mà là cá Cai tuần Bưởi câu được hồi trưa, **chớ** không **phải** cá mua ngoài chợ nên mỗi khứa lớn chừng bằng ngón chơn." <br> **Held-out** [*Ai làm được (Chương I–II)*, tr. 10, `gap=1`]: "...nó thấy đàng kia nghèo nên nó chê **chớ** không **phải** tại cớ nào khác..." |
| **#3** | **vô … nhà** (`V + N`) | $c=30, f=30$ $w=8/8$ | PMI = 3,79 $A_a = +4{,}79$ Test = +4,05 ($c_{\text{te}}=15$) | **Train** [*Con nhà nghèo (Chương 1–2)*, tr. 4, `gap=0`]: "Thằng Cu bèn nói rằng: - Mời cô bước **vô** **nhà**." <br> **Held-out** [*Ai làm được (Chương I–II)*, tr. 2, `gap=0`]: "Vậy tôi xin mời trò em **vô** **nhà** tôi nói chuyện chơi." |
| **#4** | **đi … vô** (`V + V`) | $c=28, f=29$ $w=7/8$ | PMI = 2,80 $A_a = +4{,}72$ Test = +3,44 ($c_{\text{te}}=8$) | **Train** [*Con nhà nghèo (Chương 1–2)*, tr. 4, `gap=0`]: "Con Lựu nghe mấy lời cảm động nên chảy nước mắt, lật đật đứng dậy mà **đi** **vô** buồng." <br> **Held-out** [*Ai làm được (Chương I–II)*, tr. 6, `gap=1`]: "...nên quẹo qua tay trái, đi dọc theo tường rồi **đi** thẳng **vô** sau nhà." |
| **#5** | **cho … thím** (`E + N`) | $c=27, f=31$ $w=2/8$ | PMI = 2,61 $A_a = +4{,}69$ $z^{\text{FW}} = 3{,}23$ | **Train** [*Lạc đường (Chương I–II)*, tr. 2, `gap=0`]: "Tôi có **cho** **thím** năm cắc bạc." |
| **#6** | **thi … đậu** (`V + V`) | $c=25, f=25$ $w=5/8$ | PMI = 8,85 $A_a = +4{,}61$ Test = +1,69 ($c_{\text{te}}=1$) | **Train** [*Bỏ vợ (Chương 1–2)*, tr. 1, `gap=0`]: "Cách vài năm trước, vì thầy Thanh làm mai nói dẻo dai quá, nên ông mới gã cô Huyền cho thầy Võ Như Bình, người mồ côi, gốc ở đâu dưới Hậu Giang, **thi** **đậu** bằng thành chung(2) rồi làm việc trong một hãng buôn dưới Sài Gòn." <br> **Held-out** [*Ai làm được (Chương I–II)*, tr. 4, `gap=0`]: "Cháu **thi** **đậu** mới vào trường Mỹ Tho thì ông đã ly trần." |
| **#7** | **chớ … có** (`C + V`) | $c=22, f=22$ $w=8/8$ | PMI = 1,93 $A_a = +4{,}48$ Test = +1,90 ($c_{\text{te}}=5$) | **Train** [*Con nhà nghèo (Chương 1–2)*, tr. 2, `gap=0`]: "- Theo những lời chị Hai nói hồi nãy đó, thì Hương thân Chiểu muốn mua em về mà làm tôi mọi, **chớ** **có** phải cưới vợ đâu." <br> **Held-out** [*Ai làm được (Chương I–II)*, tr. 2, `gap=0`]: "- Thưa bác, cháu ngồi buồn trong lòng cảm hứng nên ngụ ý mà làm giải buồn đó thôi **chớ** **có** ý chi đâu." |
| **#8** | **bước … vô** (`V + R`) | $c=19, f=20$ $w=7/8$ | PMI = 4,71 $A_a = +4{,}34$ Test = +3,00 ($c_{\text{te}}=5$) | **Train** [*Con nhà nghèo (Chương 1–2)*, tr. 4, `gap=0`]: "Thằng Cu bèn nói rằng: - Mời cô **bước** **vô** nhà." <br> **Held-out** [*Ai làm được (Chương I–II)*, tr. 3, `gap=0`]: "Cậu trai ấy vừa **bước** **vô** sân thì thấy một sân kiểng vật tốt tươi..." |

*Bảng 14: Top-8 cụm từ đặc trưng của Hồ Biểu Chánh (B2, $g = 1$) kèm thống kê và câu dẫn chứng nguyên văn đầy đủ.*

## 5.5. Đánh giá thủ công Top-20 và Độ đồng thuận Cohen's kappa

Nhằm xác thực chất lượng ngôn ngữ học thực tế song song với các chỉ số tự động, hai thành viên trong nhóm đã chấm điểm **độc lập hoàn toàn** tất cả **240 mẫu Top-20** của 3 hệ thống **B0, B1, B2** (4 tác giả $\times$ 20 mẫu $\times$ 3 hệ thống; toàn bộ nhật ký chấm từng người được lưu công khai tại `manual_eval_top20.csv`) theo thang chấm nhị phân gồm hai tiêu chí:
1. **Tính hợp lý cụm từ (*Collocation Validity*):** Tổ hợp có tạo thành cụm từ có nghĩa, tự nhiên về mặt cú pháp/ngữ nghĩa trong ngữ cảnh câu gốc hay không.
2. **Tính đặc trưng tác giả (*Author Specificity*):** Tổ hợp có phản ánh dấu ấn ngôn ngữ xuyên tác phẩm của tác giả hay chỉ là cụm phổ thông tiếng Việt / mảnh bối cảnh cục bộ.

Độ đồng thuận giữa hai người gán nhãn được đo bằng tỷ lệ trùng khớp quan sát $p_o$ và hệ số **Cohen's kappa ($\kappa$)** [11] (Bảng 15).

| Hệ thống | Số mẫu | `P@20` (Cụm từ) | `P@20` (Tác giả) | **`P@20` (Cả hai)** | Đồng thuận Cụm từ | Đồng thuận Tác giả |
|---|---:|---:|---:|---:|---:|---:|
| **B0** (Tần suất, $g=0$) | 80 | 75,0% | 18,8% | **17,5%** | 92,5% ($\kappa = 0{,}794$) | 98,8% ($\kappa = 0{,}960$) |
| **B1** (2 tầng liền kề, $g=0$) | 80 | **86,2%** | **90,0%** | **81,2%** | 95,0% ($\kappa = 0{,}773$) | 97,5% ($\kappa = 0{,}844$) |
| **B2** (Đề xuất CM-SPAM, $g=1$) | 80 | 77,5% | 85,0% | **68,8%** | 92,5% ($\kappa = 0{,}768$) | 95,0% ($\kappa = 0{,}773$) |
| **Tổng đồng thuận (240 mẫu)** | **240** | — | — | — | **93,3% ($\kappa = 0{,}783$)** | **97,1% ($\kappa = 0{,}935$)** |

*Bảng 15: Kết quả đánh giá thủ công Top-20 (240 mẫu) theo 2 tiêu chí và độ đồng thuận Cohen's $\kappa$.*

**Nhận xét và phân tích sự đánh đổi B1 vs. B2:**
- Kết quả chấm thủ công củng cố hoàn toàn các chỉ số tự động: đường cơ sở tần suất **B0** chỉ đạt **17,5%** `P@20 (Cả hai)` (dù 75% là cụm từ hợp lệ nhưng chỉ 18,8% mang tính đặc trưng tác giả). Cả **B1 (81,2%)** và **B2 (68,8%)** đều vượt trội B0 từ **3,9 đến 4,6 lần**, với độ đồng thuận rất cao ($\kappa = 0{,}783$ mức *Substantial* và $\kappa = 0{,}935$ mức *Almost Perfect*).
- **Giải thích sự đánh đổi giữa B1 ($g=0$) và B2 ($g=1$):** Việc `P@20` thủ công của B1 (81,2%) cao hơn B2 (68,8%) phản ánh đúng quy luật đánh đổi kinh điển giữa **Độ chặt cú pháp (*Precision*)** và **Độ phủ cấu trúc ngắt quãng (*Recall/Coverage*)**. Ở $g = 0$, các từ đứng sát nhau nên độ chặt cú pháp cao hơn, nhưng bỏ sót hoàn toàn các cấu trúc có 1 từ xen giữa (*"chớ [không] phải"*, *"đi [thẳng] vô"*, *"mùi [phở] thơm"*, *"hắn [càu nhàu] chửi"*, *"là [việc] làng"*). Ở $g = 1$, B2 bắt trọn các cấu trúc này và tăng Held-out `Ret@20` thêm **+5,0%** (riêng Thạch Lam tăng +15,0%), chấp nhận đánh đổi một phần độ chặt cú pháp khi vài cặp lỏng như *"gà … ông"*, *"thì … cô"* lọt qua khoảng cách 1 token. Trong thực tế triển khai, người dùng có thể linh hoạt chọn **B1** khi ưu tiên độ chính xác tuyệt đối cho cụm cố định, hoặc **B2** (kèm tùy chọn `forbid_cross_clause_punct=True`) khi cần khám phá toàn diện phong cách hành văn.

## 5.6. Nhánh mở rộng khám phá Trigram (m = 3, Heuristic Min-Pair)

Để kiểm tra khả năng mở rộng của quy trình vượt ra ngoài bigram, nhóm chạy nhánh **Trigram (`B2_tri`: $m = 3,\ g = 1,\ c_{\min} = 3,\ w_{\min} = 2$)** với hàm đánh giá heuristic cặp liên tiếp nhỏ nhất. CM-SPAM sinh 2.155 ứng viên hợp nhất (11,54 giây, 326,2 MB RAM), trung bình 175,0 cụm đạt lọc/tác giả. Do tính thưa tự nhiên của tổ hợp 3 từ, `Ret@20` trên Held-out đạt **28,7%**, nhưng `Dir@20` đạt tới **98,8%** (**100,0%** trên nhóm cụm tái xuất hiện) và khám phá được nhiều tổ hợp 3 từ rất đặc trưng cho từng nhà văn (Bảng 16).

| Tác giả | Top-5 cụm từ Trigram tiêu biểu ($c_{\min} = 3,\ w_{\min} = 2$) |
|---|---|
| **Thạch Lam** | **nghe … thấy … tiếng** ($A_a=+4{,}05, c=5, w=4$, Test $c_{\text{te}}=1$); **trong … căn … nhà** ($+4{,}05, c=5, w=3$); **ở … trên … tỉnh** ($+4{,}05, c=5, w=2$); **không … nghe … thấy** ($+3{,}85, c=4, w=4$); **ra … cánh … đồng** ($+3{,}85, c=4, w=3$) |
| **Nam Cao** | **ở … cho … nhà** ($A_a=+3{,}47, c=8, w=3$); **người … ta … đến** ($+3{,}34, c=7, w=4$); **một … con … chó** ($+3{,}20, c=6, w=3$, Test $c_{\text{te}}=8$); **là … một … con** ($+3{,}03, c=5, w=4$); **một … lúc … lâu** ($+3{,}03, c=5, w=4$, Test $c_{\text{te}}=1$) |
| **Ngô Tất Tố** | **ông … ấy … lại** ($A_a=+4{,}28, c=6, w=4$); **gà … của … ông** ($+3{,}91, c=4, w=2$); **ra … đình … để** ($+3{,}91, c=4, w=2$); **ông … ta … lại** ($+3{,}91, c=4, w=2$); **ông … ấy … phải** ($+3{,}91, c=4, w=2$) |
| **Hồ Biểu Chánh** | **chớ … không … phải** ($A_a=+4{,}65, c=26, w=6$, Test $c_{\text{te}}=1$); **là … con … của** ($+4{,}11, c=15, w=5$); **sao … lại … không** ($+3{,}72, c=10, w=4$, Test $c_{\text{te}}=1$); **mà … cưới … vợ** ($+3{,}72, c=10, w=3$); **năm … nay … được** ($+3{,}62, c=9, w=6$, Test $c_{\text{te}}=4$) |

*Bảng 16: Top-5 cụm từ mở rộng Trigram (`B2_tri`: $m = 3, g = 1$, heuristic min-pair PMI/$G^2$) của mỗi tác giả.*

## 5.7. Hiệu năng tính toán, Phân tích lỗi và Các hạn chế

**Hiệu năng tính toán:** Chạy hoàn toàn trên CPU máy tính xách tay phổ thông (không cần GPU), bước tiền xử lý một lần bằng VnCoreNLP-1.2 cho toàn bộ 12.451 câu tốn **~38 giây**. Thời gian khai phá SPMF 2.64 CM-SPAM gộp cả 4 tác giả lần lượt là **4,54 giây** (192,7 MB RAM) cho B1 ($g=0$), **5,55 giây** (194,6 MB RAM) cho hệ thống đề xuất B2 ($g=1$) và **6,06 giây** (197,8 MB RAM) cho B2_g2 ($g=2$). Bộ đếm vị trí chính xác Python $O(T(g+1))$ ở Bước 6 hoàn tất toàn bộ dưới **1 giây**, khẳng định khả năng triển khai gọn nhẹ và thực tế cao.

**Phân tích lỗi và năm hạn chế trung thực của nghiên cứu:**
1. **Lỗi gán nhãn POS trên văn học tiếng Việt đầu thế kỷ XX:** VnCoreNLP-1.2 được huấn luyện trên báo chí hiện đại nên đôi khi gán nhầm từ cổ hoặc phương ngữ (ví dụ đại từ *"thị"* trong Nam Cao bị gán nhãn `V`; *"trống"* trong *"chiêng trống"* bị gán `A`; *"thông"* trong *"thầy thông"* bị gán `V`), ảnh hưởng nhẹ tới bộ lọc mẫu từ loại.
2. **Rò rỉ chủ đề theo tiểu thể loại (*sub-genre topic leakage*):** Dù lọc `Np` và $w_{\min} \ge 2$ đã triệt tiêu 100% tên nhân vật, một số mô-típ chủ đề lặp lại xuyên suốt cùng một chùm phóng sự (như *"đôi … gà"*, *"trong … rạp"* qua nhiều bài của *Việc làng*) vẫn phản ánh bối cảnh chung của chùm bài đó.
3. **Cụm bắc ngang dấu phẩy phân mệnh đề:** Trong cấu hình mặc định `forbid_cross_clause_punct=False`, $g = 1$ đôi khi ghép hai từ nằm ở hai bên dấu phẩy; mã nguồn đã thiết kế sẵn cờ `forbid_cross_clause_punct=True` để siết chặt hơn trong các thực nghiệm kế tiếp.
4. **Quy mô tập Held-out (2 tác phẩm/tác giả) và phạm vi tự đánh giá thủ công:** Do tập Test của Thạch Lam chỉ gồm 233 câu, nhiều cụm phong cách thực thụ có thể vắng mặt đơn thuần vì độ ngắn văn bản; đồng thời phần đánh giá thủ công 240 mẫu do hai thành viên nhóm tự thực hiện độc lập (dù có lưu nhật ký hậu kiểm công khai) nên cần mời chuyên gia ngữ văn bên ngoài chấm mù (*blind evaluation*) ở giai đoạn mở rộng.
5. **Hiệu ứng đường nền làm mượt khi kích thước nhóm bất cân xứng ($S_a < S_r$):** Như đã phân tích giải tích ở Mục 5.3.5, hằng số $\alpha = 0{,}5$ làm dịch điểm chuẩn $(0,0)$ lên mốc dương $\ln((S_r+0{,}5)/(S_a+0{,}5))$. Nhóm đã kiểm soát hiện tượng này bằng việc báo cáo bắt buộc song hành `Ret@20` và kiểm chứng 100% tỷ suất thực chứng thô trên 43/43 cụm tái xuất hiện, đồng thời đề xuất dùng prior tỷ lệ theo kích thước nhóm cho phiên bản kế tiếp.

---

# CHƯƠNG 6: KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN

## 6.1. Tổng kết lời giải cho 4 câu hỏi nghiên cứu

- **RQ1 (Ảnh hưởng của `max_gap` và `c_min`):** Khảo sát Dev (Bảng 6) và kiểm chứng Test (Bảng 7) xác nhận quy luật đánh đổi rõ rệt giữa độ phủ và độ chặt cú pháp. Cấu hình **($g = 1,\ c_{\min} = 5$)** là điểm cân bằng tối ưu: mở rộng ứng viên hợp lý (+80,4%, chạy 5,55 giây), tăng Held-out `Ret@20` thêm **+5,0%** (53,8% so với 48,8% của $g = 0$) và nâng Test $A_a$ lên **+1,965**, tránh được tình trạng phình ứng viên (+44%) và tụt PMI ở $g = 2$ hay thiếu ứng viên ở $c_{\min} = 10$.
- **RQ2 (Hiệu quả xếp hạng 2 tầng so với tần suất B0):** Lọc bằng liên kết PMI/$G^2$, POS, `Np`, độ phủ tác phẩm rồi xếp hạng bằng Smoothed Log-Odds $A_a(p)$ vượt trội hoàn toàn đường cơ sở tần suất B0: độ đúng hướng Held-out tăng từ **72,5% lên 97,5%**, điểm Test $A_a$ tăng **2,53 lần** (+0,778 $\to$ +1,965) và chất lượng thủ công `P@20 (Cả hai)` tăng **3,9–4,6 lần** (từ 17,5% lên **68,8%** ở B2 và **81,2%** ở B1).
- **RQ3 (Khả năng khái quát trên tác phẩm Held-out):** Các cụm từ khai phá bởi B2 khái quát rất vững sang 8 tác phẩm hoàn toàn mới: **97,5%** giữ hướng dương tổng thể và **100,0% (43/43 cụm)** tái xuất hiện đều vượt trội nhóm đối chứng ngay cả theo tỷ suất thực chứng thô không làm mượt (kể cả chuyển giao xuyên thể loại từ phóng sự *Việc làng* sang tiểu thuyết *Tắt đèn* của Ngô Tất Tố).
- **RQ4 (Tác động của lọc `Np`, POS và độ phủ tác phẩm):** Thí nghiệm Ablation A1–A3b chứng minh cả ba bộ lọc đều đóng vai trò sống còn: tắt POS làm phình ứng viên +49,4% bởi các cặp hư từ; tắt độ phủ tác phẩm (`A2`) đẩy 30% cụm đơn tác phẩm vào Top-20 và làm tụt `Ret@20` -12,5%; tắt đồng thời lọc `Np` và độ phủ (`A3b`) đẩy nhiễu tên riêng lên **39%** (55% ở Hồ Biểu Chánh), đơn tác phẩm lên **59%** và làm `Ret@20` sụp đổ xuống **26,2%**.

## 6.2. Các đóng góp chính của đề tài

1. **Bộ ngữ liệu văn học tiếng Việt Public Domain sạch, có truy vết đầy đủ:** 48 tác phẩm độc lập của 4 nhà văn kinh điển (348 trang PDF chuẩn Unicode, 12.451 câu, 210.512 token), kèm `metadata.csv` và phân chia cố định cấp tác phẩm 8/2/2.
2. **Quy trình 12 bước tái lập hoàn toàn và được kiểm chứng tự động:** Hệ thống mã nguồn mô-đun tích hợp PyMuPDF, VnCoreNLP-1.2 và SPMF 2.64 CM-SPAM, tách biệt nghiêm ngặt 3 phép đếm $(c_a, f_a, w_a)$ và không gian $E_g$, vượt qua **14/14 ca kiểm thử `pytest`** (bao gồm độ khớp 100% SPMF và không rò rỉ dữ liệu Test).
3. **Bộ thực nghiệm chuẩn mực và ứng dụng Web Demo hoàn chỉnh:** Hoàn thiện đầy đủ chuỗi đối chứng B0–B2, Ablation A1–A3b, nhánh mở rộng Trigram, đánh giá thủ công Cohen's $\kappa = 0{,}783 / 0{,}935$, phân tích thống kê hiệu ứng làm mượt và ứng dụng Streamlit 4 tab hỗ trợ tra cứu dẫn chứng nguyên văn lẫn phân tích trực tiếp tệp PDF cục bộ.

## 6.3. Hướng phát triển trong tương lai

1. **Mở rộng quy mô và cân bằng thể loại ngữ liệu:** Mở rộng bộ ngữ liệu Public Domain lên 10–15 nhà văn Việt Nam trải dài nhiều thời kỳ (như Vũ Trọng Phụng, Nguyễn Công Hoan, Khái Hưng, Nhất Linh, Tô Hoài...) với sự cân bằng chặt chẽ hơn giữa truyện ngắn, phóng sự và tiểu thuyết.
2. **Chuẩn hóa prior tỷ lệ kích thước nhóm cho Log-Odds:** Thay thế hằng số làm mượt cố định $\alpha = 0{,}5$ bằng prior tỷ lệ theo kích thước nhóm ($\alpha_a \propto S_a,\ \alpha_r \propto S_r$) để triệt tiêu độ lệch đường nền khi đánh giá trên các tập có số câu chênh lệch lớn.
3. **Mô hình liên kết đa chiều cho cụm từ dài ($m \ge 3$):** Phát triển mô hình kiểm định liên kết đa biến (như *Generalized Log-Likelihood* hoặc *Total Correlation*) cho trigram và 4-gram thay cho heuristic cặp liên tiếp nhỏ nhất.
4. **Thích ứng từ điển văn học đầu thế kỷ XX & ràng buộc ranh giới mệnh đề:** Bổ sung từ điển từ cổ/phương ngữ bổ trợ sau VnCoreNLP-1.2 và khảo sát hệ thống cờ `forbid_cross_clause_punct=True` nhằm nâng đồng thời Precision và Recall của B2.
5. **Trực quan hóa mạng đồng xuất hiện và chấm mù chuyên gia:** Tích hợp đồ thị mạng đồng xuất hiện (*collocation co-occurrence network*) vào Web App Streamlit để so sánh trực quan trường phong cách giữa nhiều tác giả, đồng thời phối hợp chuyên gia ngữ văn đánh giá mù để hướng tới công bố bài báo khoa học.

---

# TÀI LIỆU THAM KHẢO

[1] T. Vu, D. Q. Nguyen, D. Q. Nguyen, M. Dras, and M. Johnson, "VnCoreNLP: A Vietnamese Natural Language Processing Toolkit," in *Proc. NAACL-HLT Demonstrations*, pp. 56–60, 2018. DOI: 10.18653/v1/N18-5012.

[2] VnCoreNLP, "Official Repository and Documentation (v1.2)." Available: https://github.com/vncorenlp/VnCoreNLP. Accessed 2026.

[3] P. Fournier-Viger et al., "Mining Frequent Sequential Patterns Using the CM-SPAM Algorithm," *SPMF Open-Source Data Mining Library (v2.64)*. Available: https://www.philippe-fournier-viger.com/spmf/CM-SPAM.php.

[4] P. Fournier-Viger et al., "Mining Frequent Sequential Patterns Using the PrefixSpan Algorithm," *SPMF Documentation*. Available: https://www.philippe-fournier-viger.com/spmf/PrefixSpan.php.

[5] SPMF Documentation, "Mining Closed Sequential Patterns with Time Constraints." Available: https://www.philippe-fournier-viger.com/spmf/ClosedSequentialPatterns_TimeConstraints.php.

[6] T. Dunning, "Accurate Methods for the Statistics of Surprise and Coincidence," *Computational Linguistics*, vol. 19, no. 1, pp. 61–74, 1993.

[7] NLTK Project, "Collocations HOWTO and Association Measures." Available: https://www.nltk.org/howto/collocations.html.

[8] M. Altakrori, J. C. K. Cheung, and B. C. M. Fung, "The Topic Confusion Task: A Novel Evaluation Scenario for Authorship Attribution," in *Findings of EMNLP*, pp. 4242–4256, 2021.

[9] B. L. Monroe, M. P. Colaresi, and K. M. Quinn, "Fightin' Words: Lexical Feature Selection and Evaluation for Identifying the Content of Political Conflict," *Political Analysis*, vol. 16, no. 4, pp. 372–403, 2008. DOI: 10.1093/pan/mpn018.

[10] Artifex Software, "PyMuPDF Documentation (PDF Text Extraction and Processing)." Available: https://pymupdf.readthedocs.io/en/latest/.

[11] J. Cohen, "A Coefficient of Agreement for Nominal Scales," *Educational and Psychological Measurement*, vol. 20, no. 1, pp. 37–46, 1960.

[12] Vietnamese Wikisource, "Tác gia: Thạch Lam (12 truyện ngắn Public Domain)." Available: https://vi.wikisource.org/wiki/T%C3%A1c_gia:Th%E1%BA%A1ch_Lam.

[13] Vietnamese Wikisource, "Tác gia: Nam Cao (12 truyện ngắn Public Domain)." Available: https://vi.wikisource.org/wiki/T%C3%A1c_gia:Nam_Cao.

[14] Vietnamese Wikisource, "Tác gia: Ngô Tất Tố (Việc làng, Lều chõng, Tắt đèn — Public Domain)." Available: https://vi.wikisource.org/wiki/T%C3%A1c_gia:Ng%C3%B4_T%E1%BA%A5t_T%E1%BB%91.

[15] Vietnamese Wikisource, "Tác gia: Hồ Biểu Chánh (12 tiểu thuyết văn xuôi Public Domain)." Available: https://vi.wikisource.org/wiki/T%C3%A1c_gia:H%E1%BB%93_Bi%E1%BB%83u_Ch%C3%A1nh.

[16] Ngô Công Chính và Nguyễn Gia Bảo, "Báo cáo Giữa kỳ: Khai phá các cụm từ đặc trưng cho tác giả trong văn bản văn học tiếng Việt bằng phương pháp khai phá mẫu tuần tự," Khoa Công nghệ Thông tin, Trường Đại học Tôn Đức Thắng, tháng 10/2026.

---

# PHỤ LỤC A: DANH MỤC ĐẦY ĐỦ 48 TÁC PHẨM VĂN HỌC PUBLIC DOMAIN

Bảng 17 liệt kê đầy đủ **48/48 tác phẩm văn xuôi tiếng Việt Public Domain** được thu thập từ Wikisource tiếng Việt, chia nghiêm ngặt ở cấp tác phẩm (`TRAIN / DEV / TEST`), kèm số trang PDF trích xuất thành công và thống kê tách từ bằng VnCoreNLP-1.2.

| STT | Mã TP | Tác giả | Nhan đề tác phẩm | Năm | Tập chia | Trang PDF | Số câu | Token từ | Từ vựng duy nhất |
|---:|---|---|---|---:|---|---:|---:|---:|---:|
| 1 | `hbc_01` | Hồ Biểu Chánh | Con nhà nghèo (Chương 1–2) | 1930 | TRAIN | 7 | 215 | 3.212 | 704 |
| 2 | `hbc_02` | Hồ Biểu Chánh | Cha con nghĩa nặng (Chương I–II) | 1929 | TRAIN | 11 | 342 | 5.653 | 1.149 |
| 3 | `hbc_03` | Hồ Biểu Chánh | Bỏ vợ (Chương 1–2) | 1933 | TRAIN | 9 | 264 | 3.960 | 949 |
| 4 | `hbc_04` | Hồ Biểu Chánh | Bỏ chồng (Chương 1–2) | 1938 | TRAIN | 9 | 256 | 3.916 | 918 |
| 5 | `hbc_05` | Hồ Biểu Chánh | Khóc thầm (Chương I–II) | 1929 | TRAIN | 10 | 252 | 4.807 | 1.173 |
| 6 | `hbc_06` | Hồ Biểu Chánh | Lạc đường (Chương I–II) | 1932 | TRAIN | 10 | 303 | 4.590 | 991 |
| 7 | `hbc_07` | Hồ Biểu Chánh | Cười gượng (Chương I–II) | 1935 | TRAIN | 26 | 876 | 13.560 | 1.648 |
| 8 | `hbc_08` | Hồ Biểu Chánh | Cư Kỉnh (Chương 1–2) | 1941 | TRAIN | 11 | 321 | 5.294 | 1.135 |
| 9 | `hbc_09` | Hồ Biểu Chánh | Hai vợ (Chương 1–2) | 1939 | DEV | 6 | 169 | 2.867 | 952 |
| 10 | `hbc_10` | Hồ Biểu Chánh | Nợ tình (Chương I–II) | 1937 | DEV | 21 | 696 | 11.915 | 1.943 |
| 11 | `hbc_11` | Hồ Biểu Chánh | Ai làm được (Chương I–II) | 1912 | TEST | 17 | 419 | 9.238 | 1.590 |
| 12 | `hbc_12` | Hồ Biểu Chánh | Lòng dạ đàn bà (Chương 1–2) | 1930 | TEST | 10 | 327 | 4.709 | 1.109 |
| 13 | `nc_01` | Nam Cao | Một bữa no | 1943 | TRAIN | 6 | 369 | 3.332 | 901 |
| 14 | `nc_02` | Nam Cao | Lão Hạc | 1943 | TRAIN | 6 | 301 | 3.288 | 810 |
| 15 | `nc_03` | Nam Cao | Chí Phèo | 1941 | TRAIN | 18 | 885 | 11.382 | 2.018 |
| 16 | `nc_04` | Nam Cao | Đời thừa | 1943 | TRAIN | 7 | 348 | 4.089 | 1.093 |
| 17 | `nc_05` | Nam Cao | Trăng sáng | 1942 | TRAIN | 5 | 264 | 3.168 | 931 |
| 18 | `nc_06` | Nam Cao | Nghèo | 1940 | TRAIN | 4 | 112 | 1.467 | 533 |
| 19 | `nc_07` | Nam Cao | Một đám cưới | 1944 | TRAIN | 9 | 397 | 5.128 | 1.070 |
| 20 | `nc_08` | Nam Cao | Dì Hảo | 1942 | TRAIN | 5 | 219 | 2.917 | 848 |
| 21 | `nc_09` | Nam Cao | Tư cách mõ | 1943 | DEV | 4 | 201 | 2.379 | 720 |
| 22 | `nc_10` | Nam Cao | Mua nhà | 1943 | DEV | 4 | 288 | 2.494 | 754 |
| 23 | `nc_11` | Nam Cao | Đôi mắt | 1948 | TEST | 9 | 356 | 4.732 | 1.214 |
| 24 | `nc_12` | Nam Cao | Trẻ con không được ăn thịt chó | 1943 | TEST | 7 | 426 | 3.885 | 1.104 |
| 25 | `ntt_01` | Ngô Tất Tố | Việc làng: Con gà thờ | 1940 | TRAIN | 4 | 173 | 2.777 | 834 |
| 26 | `ntt_02` | Ngô Tất Tố | Việc làng: Cái án ông cụ | 1940 | TRAIN | 2 | 81 | 1.177 | 549 |
| 27 | `ntt_03` | Ngô Tất Tố | Việc làng: Cỗ oản tuần sóc | 1940 | TRAIN | 3 | 93 | 1.722 | 655 |
| 28 | `ntt_04` | Ngô Tất Tố | Việc làng: Góc chiếu giữa đình | 1940 | TRAIN | 2 | 88 | 1.302 | 510 |
| 29 | `ntt_05` | Ngô Tất Tố | Việc làng: Miếng thịt giỗ hậu | 1940 | TRAIN | 3 | 91 | 1.340 | 563 |
| 30 | `ntt_06` | Ngô Tất Tố | Việc làng: Một tiệc ăn vạ | 1940 | TRAIN | 3 | 81 | 1.336 | 489 |
| 31 | `ntt_07` | Ngô Tất Tố | Việc làng: Nghệ thuật băm thịt gà | 1940 | TRAIN | 3 | 102 | 1.415 | 547 |
| 32 | `ntt_08` | Ngô Tất Tố | Lều chõng (Chương 1–3) | 1939 | TRAIN | 17 | 572 | 8.622 | 2.012 |
| 33 | `ntt_09` | Ngô Tất Tố | Việc làng: Một đám vào ngôi | 1940 | DEV | 4 | 122 | 1.860 | 675 |
| 34 | `ntt_10` | Ngô Tất Tố | Việc làng: Đôi giày mất dạy | 1940 | DEV | 2 | 69 | 1.233 | 514 |
| 35 | `ntt_11` | Ngô Tất Tố | Tắt đèn (Chương I–III) | 1939 | TEST | 9 | 250 | 3.962 | 1.276 |
| 36 | `ntt_12` | Ngô Tất Tố | Việc làng: Món nợ chung thân | 1940 | TEST | 3 | 85 | 1.423 | 523 |
| 37 | `tl_01` | Thạch Lam | Hai đứa trẻ | 1938 | TRAIN | 5 | 151 | 2.492 | 805 |
| 38 | `tl_02` | Thạch Lam | Dưới bóng hoàng lan | 1942 | TRAIN | 5 | 157 | 1.790 | 609 |
| 39 | `tl_03` | Thạch Lam | Gió lạnh đầu mùa | 1937 | TRAIN | 4 | 117 | 1.748 | 569 |
| 40 | `tl_04` | Thạch Lam | Nhà mẹ Lê | 1937 | TRAIN | 4 | 111 | 1.960 | 678 |
| 41 | `tl_05` | Thạch Lam | Cô hàng xén | 1942 | TRAIN | 8 | 308 | 4.316 | 1.086 |
| 42 | `tl_06` | Thạch Lam | Một cơn giận | 1937 | TRAIN | 4 | 125 | 1.835 | 607 |
| 43 | `tl_07` | Thạch Lam | Đói | 1937 | TRAIN | 6 | 182 | 2.693 | 808 |
| 44 | `tl_08` | Thạch Lam | Sợi tóc | 1942 | TRAIN | 5 | 192 | 2.438 | 690 |
| 45 | `tl_09` | Thạch Lam | Nắng trong vườn | 1938 | DEV | 10 | 303 | 5.355 | 1.251 |
| 46 | `tl_10` | Thạch Lam | Tối ba mươi | 1942 | DEV | 4 | 159 | 1.557 | 587 |
| 47 | `tl_11` | Thạch Lam | Trở về | 1937 | TEST | 4 | 148 | 1.873 | 611 |
| 48 | `tl_12` | Thạch Lam | Trong bóng tối buổi chiều | 1938 | TEST | 3 | 85 | 1.316 | 506 |
| — | **Tổng** | **4 tác giả** | **48 tác phẩm độc lập Public Domain** | **1912–1948** | **32 / 8 / 8** | **348** | **12.451** | **179.524** | **8.165 (Train)** |

*Bảng 17: Danh mục đầy đủ 48 tác phẩm văn học Public Domain kèm số trang PDF và thống kê tách từ VnCoreNLP-1.2.*
