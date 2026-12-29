"""Bước 12: Ứng dụng Web tương tác bằng Streamlit cho hệ thống Khai phá Cụm từ Đặc trưng Tác giả.

Gồm 4 thẻ chức năng chính (Báo cáo Mục 4.5):
  1. Tra cứu Top-k & Dẫn chứng (Concordance): đổi tác giả, đổi cấu hình (B0–B2, A1–A3b, Trigram),
     lọc nhanh theo c_a / w_a / từ khóa, xem câu dẫn chứng nguyên văn (Train & Held-out Test) có highlight.
  2. Bảng điều khiển So sánh B0–B2, Ablation A1–A3b và kết quả khảo sát tham số tập Dev.
  3. Tra cứu Nguồn gốc Ngữ liệu (Provenance) của 48 tác phẩm Public Domain & tỷ lệ chia tập.
  4. Phân tích trực tiếp tệp PDF hoặc văn bản mới: chạy PyMuPDF + VnCoreNLP-1.2 hoàn toàn cục bộ
     với giới hạn an toàn (<= 5 MB, <= 30 trang), đối chiếu hồ sơ B2 Top-50 và rút trích collocation nội tại.
"""

from __future__ import annotations

import json
import re
import sys
import tempfile
from collections import Counter
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st

# Thêm thư mục gốc dự án vào sys.path để import được gói `src.*` khi chạy `streamlit run app/streamlit_app.py`
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import AUTHOR_META, AUTHOR_NAMES, CORPUS_DIR, FIGURES_DIR, TABLES_DIR
from src.step02_extract_preprocess import (
    extract_pdf_pages,
    normalize_unicode_nfc,
    split_vietnamese_sentences,
)
from src.step03_tokenize_pos import annotate_sentences_vncorenlp
from src.step06_counting import (
    build_bigram_event_space,
    count_patterns_exact,
    find_embeddings_in_sentence,
)
from src.step07_filters import passes_pos_filter
from src.step08_association import compute_bigram_association

# Giới hạn an toàn cho tính năng tải lên trực tiếp ở Tab 4 (tránh quá tải RAM/JVM khi demo)
MAX_UPLOAD_MB = 5
MAX_UPLOAD_PAGES = 30

# Nhãn mô tả thân thiện bằng tiếng Việt cho 9 cấu hình thực nghiệm trong hộp chọn sidebar
SYSTEM_LABELS = {
    "B2": "B2 — Hệ thống đề xuất (CM-SPAM, g=1, lọc đầy đủ)",
    "B1": "B1 — Bigram liền kề (g=0, lọc liên kết + điểm tác giả)",
    "B2_g2": "B2 (g=2) — Bigram có gap mở rộng (g=2)",
    "B0": "B0 — Đường cơ sở tần suất (g=0, xếp theo f_a)",
    "A1_noPOS": "A1 — Ablation: Tắt bộ lọc từ loại POS",
    "A2_noCov": "A2 — Ablation: Tắt ngưỡng độ phủ tác phẩm (w_min=1)",
    "A3_noNp": "A3 — Ablation: Tắt bộ lọc tên riêng Np (giữ w_min=2)",
    "A3b_noNp_w1": "A3b — Ablation: Tắt cả lọc tên riêng Np và độ phủ tác phẩm (w_min=1)",
    "B2_tri": "Mở rộng Trigram (m=3, g=1, heuristic min-pair PMI/G²)",
}

st.set_page_config(
    page_title="Khai phá cụm từ đặc trưng tác giả — Văn học tiếng Việt",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded",
)

# CSS tùy chỉnh giao diện thẻ tiêu đề, thẻ chỉ số KPI, thẻ câu dẫn chứng và phần tô sáng từ khóa
st.markdown(
    """
    <style>
    .main-header {
        background: linear-gradient(135deg, #1B4F72 0%, #2874A6 100%);
        color: white;
        padding: 1.25rem 1.6rem;
        border-radius: 10px;
        margin-bottom: 1.2rem;
    }
    .main-header h2 { margin: 0 0 0.3rem 0; color: white; font-size: 1.45rem; }
    .main-header p { margin: 0; color: #EBF5FB; font-size: 0.92rem; }
    .metric-box {
        background: #F8FAFC;
        border: 1px solid #D6EAF8;
        border-left: 4px solid #1B4F72;
        border-radius: 8px;
        padding: 0.8rem 1rem;
    }
    .metric-label { font-size: 0.8rem; color: #566573; margin-bottom: 0.2rem; }
    .metric-value { font-size: 1.4rem; font-weight: 700; color: #1B4F72; }
    .evidence-card {
        background: #FDFEFE;
        border: 1px solid #E5E8E8;
        border-left: 4px solid #117A65;
        border-radius: 6px;
        padding: 0.75rem 1rem;
        margin-bottom: 0.65rem;
    }
    .evidence-card-test {
        border-left: 4px solid #D35400;
    }
    .evidence-meta { font-size: 0.8rem; color: #566573; margin-bottom: 0.3rem; }
    .hl-tok {
        background-color: #FCF3CF;
        color: #7D6608;
        font-weight: 700;
        padding: 0.08rem 0.3rem;
        border-radius: 4px;
        border: 1px solid #F7DC6F;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner=False)
def load_system_bundle(system_code: str) -> dict[str, Any]:
    """Nạp gói JSON Top-k + dẫn chứng của một cấu hình thực nghiệm (được cache để chuyển tab mượt)."""
    path = TABLES_DIR / f"topk_evidence_{system_code}.json"
    return json.loads(path.read_text(encoding="utf-8"))


@st.cache_data(show_spinner=False)
def load_tables() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Nạp các bảng tổng hợp CSV đã tính sẵn ở Bước 11 (tóm tắt, theo tác giả, Dev sweep, corpus, metadata)."""
    summary_df = pd.read_csv(TABLES_DIR / "experiments_summary.csv")
    per_author_df = pd.read_csv(TABLES_DIR / "experiments_per_author.csv")
    sweep_df = pd.read_csv(TABLES_DIR / "dev_hyperparameter_sweep.csv")
    works_df = pd.read_csv(TABLES_DIR / "corpus_works_stats.csv")
    meta_df = pd.read_csv(CORPUS_DIR / "metadata.csv")
    return summary_df, per_author_df, sweep_df, works_df, meta_df


def _render_highlighted_html(highlighted_text: str) -> str:
    """Chuyển chuỗi dẫn chứng dạng `... [từ_1] ... [từ_2] ...` thành HTML tô sáng an toàn (đã escape XSS)."""
    escaped = (
        highlighted_text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )
    return re.sub(r"\[([^\]]+)\]", r'<span class="hl-tok">\1</span>', escaped)


def _metric_card(label: str, value: str) -> str:
    """Tạo mã HTML cho một thẻ hiển thị chỉ số KPI trên giao diện."""
    return (
        f'<div class="metric-box">'
        f'<div class="metric-label">{label}</div>'
        f'<div class="metric-value">{value}</div>'
        f'</div>'
    )


def main() -> None:
    """Hàm dựng toàn bộ giao diện Web App Streamlit (thanh điều khiển bên trái + 4 tab chức năng)."""
    st.markdown(
        """
        <div class="main-header">
            <h2>📚 Khai phá Cụm từ Đặc trưng Tác giả trong Văn bản Văn học Tiếng Việt</h2>
            <p>Phương pháp Khai phá Mẫu Tuần tự có Ràng buộc (SPMF CM-SPAM) kết hợp VnCoreNLP, PMI / Dunning G² và Smoothed Log-Odds — Khoa CNTT, Đại học Tôn Đức Thắng</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    summary_df, per_author_df, sweep_df, works_df, meta_df = load_tables()

    # Thanh bên trái (Sidebar): bộ điều khiển cấu hình, tác giả và các bộ lọc tương tác cho Tab 1
    with st.sidebar:
        st.header("⚙️ Cấu hình tra cứu")
        sys_code = st.selectbox(
            "Hệ thống / Cấu hình thực nghiệm",
            options=list(SYSTEM_LABELS.keys()),
            format_func=lambda c: SYSTEM_LABELS[c],
            index=0,
        )
        author_id = st.selectbox(
            "Tác giả mục tiêu",
            options=list(AUTHOR_NAMES.keys()),
            format_func=lambda a: f"{AUTHOR_NAMES[a]} ({AUTHOR_META[a]['years']})",
            index=0,
        )
        top_k_view = st.slider("Số cụm từ hiển thị (Top-k)", min_value=5, max_value=50, value=20, step=5)
        min_c = st.slider("Lọc nhanh: Số câu tối thiểu (c_a)", min_value=1, max_value=30, value=5)
        min_w = st.slider("Lọc nhanh: Độ phủ tác phẩm (w_a)", min_value=1, max_value=8, value=1)
        search_kw = st.text_input("Tìm cụm từ chứa từ khóa", placeholder="VD: bóng, mắt, làng, thiệt...")

        st.divider()
        st.caption(
            f"**Phong cách tác giả:** {AUTHOR_META[author_id]['style']}\n\n"
            f"**Bản quyền:** {AUTHOR_META[author_id]['pd_note']}"
        )

    tab1, tab2, tab3, tab4 = st.tabs([
        "🔎 Tra cứu Top-k & Dẫn chứng",
        "📊 So sánh B0–B2 & Ablation",
        "🗂️ Ngữ liệu & Provenance (48 tác phẩm)",
        "📄 Phân tích trực tiếp PDF / Văn bản",
    ])

    # =========================================================================
    # TAB 1: TRA CỨU TOP-K CỤM TỪ ĐẶC TRƯNG & XEM CÂU DẪN CHỨNG (CONCORDANCE)
    # =========================================================================
    with tab1:
        bundle = load_system_bundle(sys_code)
        a_data = bundle["authors"][author_id]
        ev_m = a_data["eval_metrics"]
        funnel = a_data["funnel"]

        # 5 thẻ KPI tóm tắt hiệu quả của tác giả đang chọn
        c1, c2, c3, c4, c5 = st.columns(5)
        c1.markdown(_metric_card("Ứng viên đạt lọc", str(funnel["passed_all_filters"])), unsafe_allow_html=True)
        c2.markdown(_metric_card("Giữ lại Held-out (Top-20)", f"{ev_m['retention_at_20']*100:.1f}%"), unsafe_allow_html=True)
        c3.markdown(_metric_card("Đúng hướng Held-out (Top-20)", f"{ev_m['dir_all_at_20']*100:.1f}%"), unsafe_allow_html=True)
        c4.markdown(_metric_card("PMI trung bình (Top-20)", f"{ev_m['mean_pmi_at_20']:.2f}"), unsafe_allow_html=True)
        c5.markdown(_metric_card("A_a trung bình Test (Top-20)", f"{ev_m['mean_eval_aa_at_20']:+.2f}"), unsafe_allow_html=True)

        st.markdown("")
        rows = a_data["top_k"][:top_k_view]
        # Áp dụng bộ lọc nhanh từ thanh bên (số câu c_a, độ phủ w_a, từ khóa)
        filtered = [
            r for r in rows
            if r["c_a"] >= min_c
            and r["w_a"] >= min_w
            and (not search_kw.strip() or search_kw.strip().lower() in r["pattern_display"].lower())
        ]

        st.subheader(f"Danh sách Top-{len(filtered)} cụm từ đặc trưng — {AUTHOR_NAMES[author_id]} ({sys_code}, max_gap={bundle['config']['max_gap']})")
        st.caption(
            "Ký hiệu '…' biểu thị cụm từ có thể có tối đa g token xen giữa (không phải trích dẫn liền mạch). "
            "Điểm liên kết (PMI, G²) và điểm đặc trưng tác giả (A_a, Fightin' Words z) được báo cáo tách biệt theo đúng thiết kế hai tầng."
        )

        if not filtered:
            st.warning("Không có cụm từ nào thỏa mãn bộ lọc hiện tại. Hãy nới lỏng ngưỡng lọc ở thanh bên.")
        else:
            # Hiển thị bảng đầy đủ các cột thống kê (tách rõ c_a, f_a, w_a, PMI, G², A_a, FW z và Test)
            disp_df = pd.DataFrame([
                {
                    "Hạng": r["rank"],
                    "Cụm từ": r["pattern_display"],
                    "Từ loại (POS)": r["modal_pos"],
                    "c_a (câu)": r["c_a"],
                    "f_a (lần)": r["f_a"],
                    "w_a (TP)": r["w_a"],
                    "c_ref": r["c_ref"],
                    "PMI": r["pmi"],
                    "G² (LLR)": r["llr_g2"],
                    "A_a (Log-Odds)": r["log_odds_aa"],
                    "FW z-score": r["fightin_words_z"],
                    "Test c_a": r["eval_c_a"],
                    "Test A_a": r["eval_log_odds_aa"],
                    "Held-out": "✅ Đúng hướng" if r["eval_dir_consistent"] else "⚠️ Đảo / 0",
                }
                for r in filtered
            ])
            st.dataframe(disp_df, use_container_width=True, hide_index=True)

            # Khu vực đối chiếu câu dẫn chứng gốc (2 cột song song: Train bên trái, Held-out Test bên phải)
            st.markdown("### 📖 Dẫn chứng ngữ cảnh (Concordance)")
            pat_options = {
                f"#{r['rank']} — {r['pattern_display']}  |  POS: {r['modal_pos']}  |  A_a={r['log_odds_aa']:+.2f}, PMI={r['pmi']}": r
                for r in filtered
            }
            selected_label = st.selectbox("Chọn cụm từ để xem các câu dẫn chứng gốc", list(pat_options.keys()))
            sel = pat_options[selected_label]

            col_tr, col_te = st.columns(2)
            with col_tr:
                st.markdown(f"**Dẫn chứng trên tập Train** (c_a={sel['c_a']} câu, f_a={sel['f_a']} lần, w_a={sel['w_a']}/8 tác phẩm)")
                for ev in sel.get("train_evidence", []):
                    gap_str = ", ".join(str(x) for x in ev["observed_gaps"])
                    st.markdown(
                        f'<div class="evidence-card">'
                        f'<div class="evidence-meta">📘 <b>{ev["work_title"]}</b> — Trang {ev["page_num"]} | Câu <code>{ev["sent_id"]}</code> | Gap thực tế: <code>{gap_str}</code></div>'
                        f'<div>{_render_highlighted_html(ev["highlighted"])}</div>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )

            with col_te:
                st.markdown(f"**Kiểm chứng trên tác phẩm Held-out (Test)** (c_a={sel['eval_c_a']} câu, c_ref={sel['eval_c_ref']}, A_a^test={sel['eval_log_odds_aa']:+.2f})")
                test_evs = sel.get("test_evidence", [])
                if not test_evs:
                    st.info("Cụm từ không xuất hiện trong 2 tác phẩm Held-out của tác giả này (nhưng vẫn được đánh giá đầy đủ trong chỉ số retention và log-odds tổng hợp).")
                else:
                    for ev in test_evs:
                        gap_str = ", ".join(str(x) for x in ev["observed_gaps"])
                        st.markdown(
                            f'<div class="evidence-card evidence-card-test">'
                            f'<div class="evidence-meta">📙 <b>{ev["work_title"]}</b> (Held-out) — Trang {ev["page_num"]} | Câu <code>{ev["sent_id"]}</code> | Gap thực tế: <code>{gap_str}</code></div>'
                            f'<div>{_render_highlighted_html(ev["highlighted"])}</div>'
                            f'</div>',
                            unsafe_allow_html=True,
                        )

    # =========================================================================
    # TAB 2: BẢNG ĐIỀU KHIỂN SO SÁNH ĐƯỜNG CƠ SỞ (B0–B2) & ABLATION (A1–A3b)
    # =========================================================================
    with tab2:
        st.subheader("Bảng tổng hợp kết quả thực nghiệm (Baselines B0–B2, Ablation A1–A3, Mở rộng Trigram)")
        cols_show = [
            "system_code", "max_gap", "pattern_len", "union_candidates",
            "avg_passed_per_author", "total_spmf_time_ms",
            "retention_at_20", "dir_all_at_20", "dir_retained_at_20",
            "mean_eval_aa_at_20", "np_rate_at_20", "single_work_rate_at_20",
            "mean_pmi_at_20",
        ]
        pretty = summary_df[cols_show].copy()
        pretty.columns = [
            "Hệ thống", "g", "m", "Ứng viên CM-SPAM",
            "Đạt lọc / TG", "SPMF (ms)",
            "Ret@20", "Đúng hướng@20", "Đúng hướng (Ret)@20",
            "Test A_a@20", "Tỷ lệ Np@20", "Đơn TP@20",
            "PMI TB@20",
        ]
        st.dataframe(pretty, use_container_width=True, hide_index=True)

        c_fig1, c_fig2 = st.columns(2)
        with c_fig1:
            p1 = FIGURES_DIR / "fig02_baselines_ablation.png"
            if p1.exists():
                st.image(str(p1), caption="So sánh B0–B2 và Ablation A1–A3 trên tập Held-out", use_container_width=True)
        with c_fig2:
            p2 = FIGURES_DIR / "fig03_gap_minsup_sweep.png"
            if p2.exists():
                st.image(str(p2), caption="Khảo sát ảnh hưởng của max_gap (g) và ngưỡng hỗ trợ (c_min)", use_container_width=True)

        st.markdown("### Kết quả khảo sát lưới tham số trên tập Dev (g ∈ {0, 1, 2} × c_min ∈ {3, 5, 10})")
        st.dataframe(sweep_df, use_container_width=True, hide_index=True)

    # =========================================================================
    # TAB 3: KIỂM TRA NGUỒN GỐC NGỮ LIỆU (PROVENANCE) CỦA 48 TÁC PHẨM
    # =========================================================================
    with tab3:
        st.subheader("Danh mục 48 tác phẩm văn học Public Domain và thống kê trích xuất")
        merged = works_df.merge(
            meta_df[["work_id", "source_url", "downloaded_at", "license_status"]],
            on="work_id",
            how="left",
        )
        c_m1, c_m2, c_m3, c_m4 = st.columns(4)
        c_m1.markdown(_metric_card("Tổng số tác giả", "4 tác giả"), unsafe_allow_html=True)
        c_m2.markdown(_metric_card("Tổng số tác phẩm (PDF)", f"{len(merged)} tác phẩm"), unsafe_allow_html=True)
        c_m3.markdown(_metric_card("Tổng số câu", f"{int(merged['sentences'].sum()):,}"), unsafe_allow_html=True)
        c_m4.markdown(_metric_card("Tổng token từ (VnCoreNLP)", f"{int(merged['word_tokens'].sum()):,}"), unsafe_allow_html=True)
        st.markdown("")
        st.dataframe(
            merged[[
                "work_id", "author_name", "title", "year", "split",
                "sentences", "word_tokens", "unique_words", "avg_sent_len_words", "source_url"
            ]],
            use_container_width=True,
            hide_index=True,
        )

    # =========================================================================
    # TAB 4: PHÂN TÍCH TRỰC TIẾP TỆP PDF / VĂN BẢN MỚI (XỬ LÝ 100% CỤC BỘ)
    # =========================================================================
    with tab4:
        st.subheader("Phân tích trực tiếp văn bản hoặc tệp PDF mới")
        st.caption(
            f"Giới hạn an toàn theo thiết kế (Mục 4.5): tệp PDF ≤ {MAX_UPLOAD_MB} MB, tối đa {MAX_UPLOAD_PAGES} trang; "
            "xử lý hoàn toàn cục bộ bằng PyMuPDF + VnCoreNLP-1.2, không gửi văn bản ra dịch vụ bên ngoài."
        )

        col_in1, col_in2 = st.columns([1.2, 1])
        with col_in1:
            uploaded = st.file_uploader("Tải lên tệp PDF hoặc TXT văn học tiếng Việt", type=["pdf", "txt"])
            # Đoạn văn mẫu trích từ "Hai đứa trẻ" (Thạch Lam) để người dùng có thể bấm chạy thử ngay lập tức
            default_sample = (
                "Chiều chiều rồi, một chiều êm ả như ru, văng vẳng tiếng ếch nhái kêu ran ngoài đồng ruộng theo gió nhẹ đưa vào. "
                "Trong cửa hàng hơi tối, muỗi đã bắt đầu vo ve. Liên ngồi lặng yên bên mấy quả thuốc sơn đen; "
                "đôi mắt chị bóng tối ngập đầy dần và cái buồn của buổi chiều quê thấm thía vào tâm hồn ngây thơ của chị."
            )
            pasted_text = st.text_area("Hoặc dán trực tiếp đoạn văn bản tiếng Việt:", value=default_sample, height=160)
        with col_in2:
            live_gap = st.radio("Khoảng cách tối đa (max_gap g)", [0, 1, 2], index=1, horizontal=True)
            live_min_occ = st.slider("Số lần xuất hiện tối thiểu (cho cụm mới trong văn bản)", 1, 5, 2)
            run_btn = st.button("🚀 Chạy phân tích VnCoreNLP + Đối chiếu cụm từ tác giả", type="primary", use_container_width=True)

        if run_btn:
            raw_text = ""
            if uploaded is not None:
                raw_bytes = uploaded.getvalue()
                # Kiểm tra nghiêm ngặt giới hạn kích thước tệp (<= 5 MB)
                if len(raw_bytes) > MAX_UPLOAD_MB * 1024 * 1024:
                    st.error(f"Tệp vượt quá giới hạn {MAX_UPLOAD_MB} MB.")
                    st.stop()
                if uploaded.name.lower().endswith(".pdf"):
                    # Ghi tệp PDF tải lên ra tệp tạm rồi luôn xóa trong khối finally
                    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tf:
                        tf.write(raw_bytes)
                        tmp_pdf = Path(tf.name)
                    try:
                        pages = extract_pdf_pages(tmp_pdf)
                        if len(pages) > MAX_UPLOAD_PAGES:
                            st.warning(f"PDF có {len(pages)} trang; hệ thống chỉ xử lý {MAX_UPLOAD_PAGES} trang đầu.")
                            pages = pages[:MAX_UPLOAD_PAGES]
                        raw_text = "\n".join(pg["normalized_text"] for pg in pages if pg["normalized_text"])
                    finally:
                        tmp_pdf.unlink(missing_ok=True)
                else:
                    raw_text = normalize_unicode_nfc(raw_bytes.decode("utf-8", errors="replace"))
            else:
                raw_text = normalize_unicode_nfc(pasted_text)

            sents = split_vietnamese_sentences(raw_text)
            if not sents:
                st.error("Không trích xuất được câu tiếng Việt hợp lệ từ đầu vào.")
                st.stop()

            # Chạy VnCoreNLP-1.2 cục bộ để tách từ và gán nhãn POS cho văn bản người dùng
            with st.spinner(f"Đang tách từ & gán nhãn POS bằng VnCoreNLP-1.2 cho {len(sents)} câu..."):
                annotated = annotate_sentences_vncorenlp(sents)

            live_records = [
                {
                    "sent_id": f"live_s{i+1:04d}",
                    "work_id": "uploaded_doc",
                    "work_title": "Văn bản tải lên",
                    "page_num": 1,
                    "raw_text": s,
                    "tokens": toks,
                }
                for i, (s, toks) in enumerate(zip(sents, annotated))
            ]

            st.success(f"Hoàn tất tiền xử lý: {len(live_records)} câu, {sum(len(r['tokens']) for r in live_records)} token.")

            # Phần 1: Đối chiếu văn bản mới với hồ sơ Top-50 đóng băng (hệ thống B2) của cả 4 tác giả
            b2_bundle = load_system_bundle("B2")
            profile_hits = []
            matched_details = []
            for aid, aname in AUTHOR_NAMES.items():
                top_rows = b2_bundle["authors"][aid]["top_k"][:50]
                pats = {tuple(r["pattern_tokens"]): r for r in top_rows}
                cnts = count_patterns_exact(live_records, set(pats.keys()), max_gap=live_gap)
                hits = [(p, c, pats[p]) for p, c in cnts.items() if c.occurrence_count > 0]
                profile_hits.append({
                    "Tác giả": aname,
                    "Số cụm Top-50 (B2) xuất hiện": len(hits),
                    "Tổng số lần khớp": sum(c.occurrence_count for _, c, _ in hits),
                    "Tổng điểm đặc trưng A_a tích lũy": round(sum(meta["log_odds_aa"] * c.sentence_support for _, c, meta in hits), 2),
                })
                for p, c, meta in hits:
                    matched_details.append({
                        "Tác giả": aname,
                        "Cụm từ đặc trưng": meta["pattern_display"],
                        "POS": meta["modal_pos"],
                        "Số lần khớp": c.occurrence_count,
                        "A_a (Train B2)": meta["log_odds_aa"],
                        "PMI (Train B2)": meta["pmi"],
                    })

            st.markdown("#### 1. Đối chiếu với hồ sơ cụm từ đặc trưng (Top-50 hệ thống B2)")
            st.dataframe(pd.DataFrame(profile_hits), use_container_width=True, hide_index=True)
            if matched_details:
                st.dataframe(
                    pd.DataFrame(matched_details).sort_values("A_a (Train B2)", ascending=False),
                    use_container_width=True,
                    hide_index=True,
                )

            # Phần 2: Tự khám phá các cụm từ có liên kết PMI / G² mạnh ngay bên trong văn bản tải lên
            st.markdown(f"#### 2. Các cụm từ có liên kết mạnh trong văn bản tải lên (max_gap={live_gap})")
            es = build_bigram_event_space(live_records, max_gap=live_gap)
            cand_pairs = {p for p, cnt in es.pair_counts.items() if cnt >= live_min_occ}
            live_cnts = count_patterns_exact(live_records, cand_pairs, max_gap=live_gap)
            doc_rows = []
            for pat, pc in live_cnts.items():
                if pc.has_proper_noun or not passes_pos_filter(pc.modal_pos):
                    continue
                assoc = compute_bigram_association(es, pat[0], pat[1])
                if assoc.status == "ok" and assoc.is_positive and assoc.pmi is not None and assoc.llr_g2 is not None:
                    doc_rows.append({
                        "Cụm từ": (" " if live_gap == 0 else " … ").join(w.replace("_", " ") for w in pat),
                        "POS": " + ".join(pc.modal_pos),
                        "Số câu (c)": pc.sentence_support,
                        "Số lần (f)": pc.occurrence_count,
                        "PMI": round(assoc.pmi, 3),
                        "G² (LLR)": round(assoc.llr_g2, 3),
                    })
            if doc_rows:
                doc_df = pd.DataFrame(doc_rows).sort_values(["G² (LLR)", "PMI"], ascending=False).head(25)
                st.dataframe(doc_df, use_container_width=True, hide_index=True)
            else:
                st.info("Văn bản quá ngắn để có cụm từ xuất hiện lặp lại theo ngưỡng hiện tại — hãy thử tải tệp dài hơn hoặc giảm ngưỡng xuất hiện xuống 1.")


if __name__ == "__main__":
    main()
