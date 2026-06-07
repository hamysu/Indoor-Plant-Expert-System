import streamlit as st
import os

from data_loader import load_data_v2
from inference import InferenceEngine

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="Flora Expert — Hệ Chuyên Gia Cây Cảnh",
    page_icon="🌿",
    layout="wide"
)

# --- CUSTOM CSS ---
st.markdown("""
<style>
    /* ══════════════════════════════════════
       FONTS — Be Vietnam Pro (Vietnamese support)
    ══════════════════════════════════════ */
    @import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:ital,wght@0,300;0,400;0,500;0,600;0,700;0,800;1,400&display=swap');

    /* ══════════════════════════════════════
       CSS VARIABLES — Xanh đen sang trọng
    ══════════════════════════════════════ */
    :root {
        --dark:       #0d1b2a;
        --deep:       #112240;
        --pine:       #1a3558;
        --leaf:       #2a5f8f;
        --jade:       #3d82b3;
        --mint:       #8dbcd9;
        --fog:        #d6eaf8;
        --paper:      #f4f7fb;
        --linen:      #e8eef6;
        --white:      #ffffff;
        --amber:      #c49a3c;
        --amber-lt:   #e8c060;
        --rust:       #b84c2e;
        --stone:      #4a5568;
        --ash:        #718096;
        --font-h:     'Be Vietnam Pro', 'Segoe UI', sans-serif;
        --font-b:     'Be Vietnam Pro', 'Segoe UI', sans-serif;
        --sh-soft:    0 2px 20px rgba(13,27,42,0.08);
        --sh-card:    0 6px 36px rgba(13,27,42,0.14);
        --sh-heavy:   0 12px 56px rgba(13,27,42,0.20);
        --r:          10px;
        --r-lg:       18px;
        --r-xl:       28px;
    }

    /* ══════════════════════════════════════
       GLOBAL
    ══════════════════════════════════════ */
    html, body, [class*="css"] {
        font-family: var(--font-b) !important;
        font-size: 16px !important;
        color: var(--dark);
    }
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 3.5rem;
        max-width: 1200px;
    }

    /* ══════════════════════════════════════
       SIDEBAR
    ══════════════════════════════════════ */
    section[data-testid="stSidebar"] {
        background: var(--dark);
        border-right: 1px solid rgba(255,255,255,0.06);
    }
    section[data-testid="stSidebar"] * { color: #daedf8 !important; }
    section[data-testid="stSidebar"] hr {
        border-color: rgba(255,255,255,0.12) !important;
        margin: 14px 0 !important;
    }
    /* Nav radio buttons — unselected */
    section[data-testid="stSidebar"] .stRadio > div > label {
        background: rgba(255,255,255,0.05);
        border: 1px solid rgba(255,255,255,0.11);
        border-radius: 10px;
        padding: 15px 20px !important;
        margin-bottom: 10px;
        transition: all 0.2s;
    }
    /* All text inside nav labels — explicit white-blue */
    section[data-testid="stSidebar"] .stRadio > div > label,
    section[data-testid="stSidebar"] .stRadio > div > label *,
    section[data-testid="stSidebar"] .stRadio > div > label p {
        color: #e8f4fd !important;
        font-size: 16px !important;
        font-weight: 600 !important;
    }
    section[data-testid="stSidebar"] .stRadio > div > label:hover {
        background: rgba(61,130,179,0.25);
        border-color: rgba(61,130,179,0.6);
    }
    /* Sidebar caption/description text */
    section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        font-size: 13.5px !important;
        line-height: 1.75 !important;
        color: rgba(216,234,248,0.72) !important;
    }
    section[data-testid="stSidebar"] strong { color: #8dbcd9 !important; }

    /* ══════════════════════════════════════
       TYPOGRAPHY
    ══════════════════════════════════════ */
    h1, h2, h3, h4 {
        font-family: var(--font-h) !important;
        font-weight: 800 !important;
        color: var(--deep) !important;
        line-height: 1.25 !important;
    }
    h1 { font-size: 2.6rem !important; margin-bottom: 0.4em !important; }
    h2 { font-size: 2.2rem !important; margin-bottom: 0.35em !important; }
    h3 { font-size: 1.7rem !important; margin-bottom: 0.3em !important; }
    p, li { font-size: 16.5px; line-height: 1.85; }

    /* ══════════════════════════════════════
       INTRO HERO
    ══════════════════════════════════════ */
    .intro-box {
        background: linear-gradient(138deg, var(--paper) 0%, var(--fog) 55%, #e2f3e6 100%);
        border-radius: var(--r-xl);
        padding: 52px 56px;
        margin-bottom: 30px;
        border: 1px solid rgba(92,158,110,0.2);
        box-shadow: var(--sh-card);
        position: relative;
        overflow: hidden;
    }
    .intro-box::before {
        content: '';
        position: absolute; top: -60px; right: -60px;
        width: 240px; height: 240px;
        background: radial-gradient(circle, rgba(92,158,110,0.13) 0%, transparent 70%);
        border-radius: 50%;
        pointer-events: none;
    }
    .intro-box h2 {
        font-size: 2.4rem !important;
        font-weight: 800 !important;
        color: var(--deep) !important;
        line-height: 1.2;
        margin-bottom: 10px;
    }
    .intro-box p {
        font-family: var(--font-b) !important;
        color: var(--stone) !important;
        font-size: 16.5px !important;
        line-height: 1.9;
        max-width: 640px;
    }
    .intro-box em {
        font-style: italic;
        font-family: var(--font-h) !important;
        color: var(--jade);
        font-size: 15.5px;
    }
    .intro-gold-bar {
        width: 44px; height: 3px;
        background: linear-gradient(90deg, var(--amber), transparent);
        border-radius: 99px;
        margin: 16px 0 20px;
    }

    /* ══════════════════════════════════════
       SECTION HEADER
    ══════════════════════════════════════ */
    .sec-header {
        display: flex; align-items: center; gap: 16px;
        margin-bottom: 24px; margin-top: 8px;
    }
    .sec-header-text {
        font-family: var(--font-h) !important;
        font-size: 2rem;
        font-weight: 800;
        color: var(--deep);
        white-space: nowrap;
    }
    .sec-header-line {
        flex: 1; height: 1px;
        background: linear-gradient(90deg, rgba(92,158,110,0.4), transparent);
    }

    /* ══════════════════════════════════════
       INPUT LABELS
    ══════════════════════════════════════ */
    .input-label {
        font-family: var(--font-b) !important;
        font-size: 11px;
        font-weight: 700;
        color: var(--amber);
        text-transform: uppercase;
        letter-spacing: 2px;
        margin-bottom: 10px;
        display: block;
    }
    .stSelectbox > div > div,
    .stMultiSelect > div > div {
        border-color: rgba(92,158,110,0.35) !important;
        border-radius: var(--r) !important;
        background: var(--paper) !important;
        font-family: var(--font-b) !important;
        font-size: 14px !important;
    }
    .stSelectbox > div > div:focus-within,
    .stMultiSelect > div > div:focus-within {
        border-color: var(--jade) !important;
        box-shadow: 0 0 0 3px rgba(92,158,110,0.12) !important;
    }
    .stSelectbox label, .stMultiSelect label, .stRadio label {
        font-family: var(--font-b) !important;
        font-size: 15px !important;
    }
    /* Radio option text */
    .stRadio > div > label > div > p {
        font-size: 16px !important;
        font-family: var(--font-b) !important;
    }

    /* ══════════════════════════════════════
       BUTTONS
    ══════════════════════════════════════ */
    .stButton > button {
        font-family: var(--font-b) !important;
        font-size: 15px !important;
        font-weight: 600 !important;
        letter-spacing: 0.04em;
        border-radius: var(--r) !important;
        border: 1.5px solid rgba(61,130,179,0.4) !important;
        color: var(--pine) !important;
        background: var(--paper) !important;
        padding: 11px 24px !important;
        transition: all 0.2s !important;
    }
    .stButton > button:hover {
        background: var(--deep) !important;
        color: var(--fog) !important;
        border-color: var(--deep) !important;
        transform: translateY(-1px);
        box-shadow: var(--sh-soft) !important;
    }
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, var(--dark), var(--pine)) !important;
        color: var(--fog) !important;
        border-color: transparent !important;
        box-shadow: 0 4px 18px rgba(13,27,42,0.28) !important;
    }
    .stButton > button[kind="primary"]:hover {
        background: linear-gradient(135deg, var(--pine), var(--leaf)) !important;
        transform: translateY(-2px);
        box-shadow: var(--sh-card) !important;
    }

    /* ══════════════════════════════════════
       WIZARD UI & PROGRESS BAR FIXES
    ══════════════════════════════════════ */
    /* 1. Custom Progress Bar */
    .custom-progress-container {
        margin-bottom: 20px;
        /* Will be wrapped in centered columns from Python side */
    }
    .custom-progress-text {
        font-family: var(--font-b) !important;
        font-size: 14px;
        font-weight: 800;
        color: var(--amber);
        text-transform: uppercase;
        letter-spacing: 2px;
        margin-bottom: 12px;
        display: block;
    }
    .custom-progress-track {
        width: 100%;
        background-color: var(--linen);
        border-radius: 99px;
        height: 10px;
        overflow: hidden;
    }
    .custom-progress-fill {
        height: 100%;
        background: linear-gradient(90deg, var(--jade), var(--amber));
        border-radius: 99px;
        transition: width 0.4s ease;
    }

    /* 2. Wizard Question Header */
    .wizard-step-lbl {
        font-family: var(--font-b) !important;
        font-size: 14px;
        font-weight: 800;
        color: var(--amber);
        text-transform: uppercase;
        letter-spacing: 3px;
        margin-bottom: 12px;
        display: block;
    }
    .wizard-q {
        font-family: var(--font-h) !important;
        font-size: 26px !important;
        font-weight: 800;
        color: var(--deep);
        line-height: 1.4;
        margin-bottom: 32px;
    }

    /* 3. Radio Buttons (Answers) styled as Clickable Cards */
    .main div[role="radiogroup"] {
        display: flex;
        flex-direction: column;
        gap: 0; 
    }
    .main div[role="radiogroup"] > label {
        background: #ffffff !important;
        border: 1.5px solid #d1d9e6 !important;
        border-radius: 12px !important;
        padding: 16px 24px !important;
        margin-bottom: 14px !important;
        cursor: pointer !important;
        transition: all 0.2s ease-in-out !important;
        display: flex !important;
        align-items: center !important;
        box-shadow: 0 2px 8px rgba(13,27,42,0.03) !important;
        width: 100% !important;
    }
    .main div[role="radiogroup"] > label:hover {
        background: var(--paper) !important;
        border-color: var(--jade) !important;
        box-shadow: 0 6px 16px rgba(61,130,179,0.12) !important;
        transform: translateY(-2px) !important;
    }
    .main div[role="radiogroup"] > label p {
        font-size: 18px !important;
        font-weight: 600 !important;
        color: var(--deep) !important;
        margin: 0 !important;
    }
    /* Adds space between the actual radio dot and the text */
    .main div[role="radiogroup"] > label > div:first-child {
        margin-right: 16px !important;
        transform: scale(1.1);
    }

    /* ── Wizard card container (st.container border=True override) ── */
    [data-testid="stVerticalBlockBorderWrapper"] {
        border: 2.5px solid var(--jade) !important;
        border-radius: 24px !important;
        background: var(--white) !important;
        box-shadow: 0 14px 56px rgba(13,27,42,0.13) !important;
        padding: 48px 56px 40px !important;
    }
    [data-testid="stVerticalBlockBorderWrapper"] .wizard-step-lbl {
        font-size: 14px !important;
        letter-spacing: 3.5px !important;
        margin-bottom: 18px !important;
    }
    [data-testid="stVerticalBlockBorderWrapper"] .wizard-q {
        font-size: 2rem !important;
        margin-bottom: 36px !important;
    }
    [data-testid="stVerticalBlockBorderWrapper"] div[role="radiogroup"] > label {
        padding: 20px 28px !important;
        margin-bottom: 18px !important;
        font-size: 20px !important;
        border-radius: 14px !important;
        border: 1.5px solid #cdd8e8 !important;
    }
    [data-testid="stVerticalBlockBorderWrapper"] div[role="radiogroup"] > label p {
        font-size: 20px !important;
        font-weight: 600 !important;
    }

    /* ══════════════════════════════════════
       DIAGNOSIS RESULT PANEL
    ══════════════════════════════════════ */
    .diag-result-wrap {
        background: linear-gradient(160deg, var(--paper) 0%, var(--fog) 100%);
        border-radius: var(--r-xl);
        border: 1px solid rgba(92,158,110,0.22);
        box-shadow: var(--sh-heavy);
        overflow: hidden;
        margin-top: 44px;
    }
    .diag-result-banner {
        background: linear-gradient(135deg, var(--dark) 0%, var(--pine) 60%, var(--leaf) 100%);
        padding: 34px 44px 28px;
        position: relative;
        overflow: hidden;
    }
    .diag-result-banner::after {
        content: '✦';
        position: absolute; right: 44px; top: 50%;
        transform: translateY(-50%);
        font-size: 72px;
        color: rgba(255,255,255,0.05);
        font-family: var(--font-h);
    }
    .diag-banner-label {
        font-family: var(--font-b) !important;
        font-size: 10px; font-weight: 700;
        text-transform: uppercase; letter-spacing: 3px;
        color: var(--mint); margin-bottom: 10px;
    }
    .diag-banner-title {
        font-family: var(--font-h) !important;
        font-size: 2.4rem; font-weight: 900;
        color: #ffffff; line-height: 1.15; margin-bottom: 14px;
    }
    .diag-severity-pill {
        display: inline-block;
        font-family: var(--font-b) !important;
        font-size: 11px; font-weight: 700;
        text-transform: uppercase; letter-spacing: 1.8px;
        padding: 5px 18px; border-radius: 99px; color: #fff;
    }
    .sev-thap      { background: linear-gradient(135deg, #2e7d42, #4a9e5c); }
    .sev-trungbinh { background: linear-gradient(135deg, #b86830, #d4884a); }
    .sev-cao       { background: linear-gradient(135deg, #8b2020, #b83030); }

    .diag-result-body { padding: 40px 44px 44px; }

    /* Description block */
    .diag-desc-block {
        background: var(--white);
        border-radius: var(--r-lg);
        padding: 30px 36px;
        border: 1px solid rgba(92,158,110,0.15);
        box-shadow: var(--sh-soft);
        margin-bottom: 32px;
    }
    .diag-desc-label {
        font-family: var(--font-b) !important;
        font-size: 10px; font-weight: 700;
        text-transform: uppercase; letter-spacing: 2.5px;
        color: var(--amber); margin-bottom: 14px;
    }
    .diag-desc-text {
        font-family: var(--font-b) !important;
        font-size: 16.5px !important;
        line-height: 1.9; color: var(--stone);
    }

    /* Image */
    .diag-img-wrap {
        border-radius: var(--r-lg);
        overflow: hidden;
        box-shadow: var(--sh-card);
        margin-bottom: 8px;
    }
    .diag-img-caption {
        font-family: var(--font-b) !important;
        font-size: 12px; color: var(--ash);
        text-align: center; padding: 8px 0 0;
        font-style: italic;
    }
    .diag-no-img {
        background: var(--linen); border-radius: var(--r-lg);
        min-height: 320px; display: flex; align-items: center;
        justify-content: center; flex-direction: column;
        gap: 12px; color: var(--mint); font-size: 48px;
    }

    /* Treatment expander */
    .stExpander {
        border: 1.5px solid rgba(201,148,58,0.3) !important;
        border-radius: var(--r-lg) !important;
        background: var(--white) !important;
        box-shadow: var(--sh-soft) !important;
        margin-top: 32px;
        overflow: hidden;
    }
    .stExpander > details > summary {
        font-family: var(--font-b) !important;
        font-size: 15.5px !important;
        font-weight: 700 !important;
        color: var(--pine) !important;
        padding: 20px 26px !important;
        background: linear-gradient(135deg, #fdf8f0, #f5f2e8) !important;
        letter-spacing: 0.01em;
    }
    .stExpander > details > summary:hover {
        background: linear-gradient(135deg, #f4ede0, #ece5d2) !important;
    }
    .stExpander > details[open] > summary {
        border-bottom: 1px solid rgba(201,148,58,0.2) !important;
    }
    .treatment-content {
        padding: 28px 32px;
        font-family: var(--font-b) !important;
        font-size: 15.5px !important;
        line-height: 1.9; color: var(--stone);
        background: var(--white);
    }

    .rule-caption {
        font-family: var(--font-b) !important;
        font-size: 12px; color: var(--ash);
        margin-top: 24px; padding-top: 18px;
        border-top: 1px solid rgba(92,158,110,0.15);
    }

    /* ══════════════════════════════════════
       STATUS BOXES
    ══════════════════════════════════════ */
    .box-success {
        background: linear-gradient(135deg, #edfaf0, #f5fdf7);
        border: 1px solid rgba(46,125,66,0.25);
        border-radius: var(--r); padding: 14px 20px;
        color: var(--pine); font-size: 14px; font-weight: 600;
        font-family: var(--font-b) !important;
    }
    .box-warning {
        background: #fffbf4;
        border: 1px solid rgba(201,148,58,0.35);
        border-radius: var(--r); padding: 14px 20px;
        color: #8a6020; font-size: 14.5px; line-height: 1.7;
        font-family: var(--font-b) !important;
    }

    /* ══════════════════════════════════════
       PLANT DETAIL EXPANDER
    ══════════════════════════════════════ */
    .detail-section {
        background: var(--paper);
        border-radius: var(--r);
        padding: 16px 20px;
        margin-bottom: 4px;
        border-left: 3px solid var(--jade);
    }
    .detail-lbl {
        font-family: var(--font-b) !important;
        font-size: 12px;
        font-weight: 800;
        color: var(--jade);
        text-transform: uppercase;
        letter-spacing: 2px;
        margin-bottom: 8px;
    }
    .detail-body {
        font-family: var(--font-b) !important;
        font-size: 15px;
        line-height: 1.85;
        color: var(--stone);
        white-space: pre-line;
    }
    .detail-fallback {
        font-family: var(--font-b) !important;
        font-size: 14px;
        color: var(--ash);
        font-style: italic;
        padding: 8px 4px;
    }

    /* ══════════════════════════════════════
       PLANT RECOMMENDATION CARDS
    ══════════════════════════════════════ */
    .plant-card {
        background: var(--paper);
        border: 1px solid rgba(92,158,110,0.18);
        border-radius: var(--r-lg); padding: 22px 26px;
        margin-bottom: 16px; box-shadow: var(--sh-soft);
        transition: box-shadow 0.2s, transform 0.2s;
        position: relative;
    }
    .plant-card:hover { box-shadow: var(--sh-card); transform: translateY(-2px); }
    .plant-card-num {
        position: absolute; top: 14px; right: 18px;
        font-family: var(--font-h) !important;
        font-size: 2.6rem; font-weight: 900;
        color: rgba(92,158,110,0.1); line-height: 1;
    }
    .plant-card-name {
        font-family: var(--font-h) !important;
        font-size: 1.4rem; font-weight: 700;
        color: var(--deep); margin-bottom: 5px;
    }
    .plant-card-id {
        font-size: 10.5px; color: var(--amber);
        letter-spacing: 1.8px; text-transform: uppercase;
        font-weight: 700; margin-bottom: 12px;
        font-family: var(--font-b) !important;
    }
    .badge {
        display: inline-block; background: var(--linen);
        border: 1px solid rgba(92,158,110,0.18); border-radius: 99px;
        padding: 4px 12px; font-size: 12.5px; color: var(--stone);
        margin-right: 7px; margin-bottom: 5px;
        font-family: var(--font-b) !important;
    }
    .badge-safe { background:#edfaf0; border-color:rgba(46,125,66,.2); color:var(--pine); font-weight:600; }
    .badge-warn { background:#fffbf4; border-color:rgba(201,148,58,.25); color:#8a6020; font-weight:600; }
    .no-img-box {
        background: var(--linen); border-radius: var(--r);
        min-height: 110px; display:flex; align-items:center;
        justify-content:center; flex-direction:column;
        gap:6px; color: var(--mint); font-size:24px;
    }
    .filter-row {
        display: inline-flex; background: var(--linen);
        border-radius: 99px; padding: 8px 20px;
        font-size: 13px; color: var(--stone);
        border: 1px solid rgba(92,158,110,0.18); margin-top:12px;
    }
    .filter-row span { padding: 0 10px; border-right: 1px solid rgba(92,158,110,0.22); }
    .filter-row span:last-child { border-right: none; }

    hr {
        border: none !important;
        border-top: 1px solid rgba(92,158,110,0.18) !important;
        margin: 18px 0 !important;
    }
    .stAlert  { border-radius: var(--r) !important; font-family: var(--font-b) !important; }
    .stSpinner > div { border-top-color: var(--jade) !important; }
    .stCaption, small { color: var(--ash) !important; font-size: 12px !important; }
</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# DIAGNOSIS — Backward Chaining
# ══════════════════════════════════════════════════════════════════════════════
def show_diagnosis(df_plants, df_symptoms, df_diseases, df_rules):

    if not st.session_state.diag_started:
        st.markdown("""
        <div class='intro-box'>
            <h2>🔬 Chẩn Đoán Bệnh Cây Cảnh</h2>
            <div class='intro-gold-bar'></div>
            <p>Công cụ chẩn đoán tự động dựa trên tri thức, ứng dụng thuật toán
            <strong>Suy Diễn Lùi (Backward Chaining)</strong>. Chọn loài cây và
            mô tả triệu chứng bất thường — hệ thống sẽ đối chiếu cơ sở tri thức
            để xác định bệnh và đề xuất biện pháp xử lý.</p>
            <p><em>Nhanh chóng · Chính xác · Dựa trên dữ liệu thực tế</em></p>
        </div>
        """, unsafe_allow_html=True)
        col_c, _ = st.columns([3, 4])
        with col_c:
            if st.button("🚀 Bắt đầu chẩn đoán", type="primary", use_container_width=True):
                st.session_state.diag_started = True
                st.session_state.diag_result  = None
                st.rerun()
        return

    # ── Form ──────────────────────────────────────────────────────────────────
    st.markdown("""
    <div class='sec-header'>
        <span class='sec-header-text'>🔬 Chẩn Đoán Bệnh Cây Cảnh</span>
        <div class='sec-header-line'></div>
    </div>""", unsafe_allow_html=True)
    st.markdown(
        "<p style='font-family:var(--font-b);color:var(--ash);font-size:13.5px;"
        "margin-bottom:18px;'>Thuật toán <em>Suy Diễn Lùi (Backward Chaining)</em> — "
        "đối chiếu tri thức để xác định bệnh chính xác.</p>",
        unsafe_allow_html=True
    )
    if st.button("← Quay lại giới thiệu", key="diag_back"):
        st.session_state.diag_started = False
        st.session_state.diag_result  = None
        st.rerun()
    st.markdown("<hr/>", unsafe_allow_html=True)

    plant_dict   = dict(zip(df_plants['Ma_Cay'],           df_plants['Ten_Cay']))
    symptom_dict = dict(zip(df_symptoms['Ma_Trieu_Chung'], df_symptoms['Ten_Trieu_Chung']))

    col1, pad, col2 = st.columns([11, 1, 14])

    with col1:
        st.markdown("<span class='input-label'>① Chọn loài cây</span>", unsafe_allow_html=True)
        plant_options          = [f"{pid} - {name}" for pid, name in plant_dict.items()]
        selected_plant_display = st.selectbox("Loài cây:", plant_options, label_visibility="collapsed")
        selected_plant_id      = selected_plant_display.split(" - ")[0]

        st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)
        st.markdown("<span class='input-label'>② Triệu chứng quan sát được</span>", unsafe_allow_html=True)
        symptom_options = [f"{sid} - {name}" for sid, name in symptom_dict.items()]
        selected_symptoms_display = st.multiselect(
            "Triệu chứng:", symptom_options, label_visibility="collapsed"
        )
        selected_symptom_ids = [s.split(" - ")[0] for s in selected_symptoms_display]

    with col2:
        st.markdown("<span class='input-label'>③ Khởi chạy hệ thống</span>", unsafe_allow_html=True)
        run_diag = st.button("🔍 Chẩn Đoán Ngay", use_container_width=True, type="primary")

        if run_diag:
            if len(selected_symptom_ids) == 0:
                st.markdown(
                    "<div class='box-warning'>⚠️ <strong>Vui lòng chọn ít nhất 1 triệu chứng</strong> "
                    "để hệ thống phân tích.</div>", unsafe_allow_html=True
                )
                st.session_state.diag_result = None
            else:
                engine = InferenceEngine(df_rules=df_rules)
                with st.spinner("Đang đối chiếu cơ sở tri thức..."):
                    diag_list = engine.backward_chaining_diagnose(
                        selected_plant_id, selected_symptom_ids
                    )

                if diag_list:
                    # Enrich each result with full disease info
                    enriched = []
                    for item in diag_list:
                        try:
                            # Use .iloc[0] to get the first matched row safely
                            disease_row = df_diseases[df_diseases['Ma_Benh'] == item['Ma_Benh']].iloc[0]
                            
                            # Extract explicit scalar values to prevent raw Pandas Series data leaks
                            disease_data = {
                                "Ma_Benh": str(disease_row.get('Ma_Benh', item['Ma_Benh'])),
                                "Ten_Benh": str(disease_row.get('Ten_Benh', 'Chưa rõ')),
                                "Mo_Ta_Ngan": str(disease_row.get('Mo_Ta_Ngan', '')),
                                "Muc_Do": str(disease_row.get('Muc_Do', 'Trung bình')),
                                "Cach_Xu_Ly": str(disease_row.get('Cach_Xu_Ly', '')),
                                "Ten_File_Anh": str(disease_row.get('Ten_File_Anh', ''))
                            }
                            
                            enriched.append({
                                "Ma_Benh": str(item['Ma_Benh']),
                                "Kieu_Luat": str(item.get('Kieu_Luat', '')),
                                "Xac_Suat": float(item.get('Xac_Suat', 0.0)),
                                "disease": disease_data
                            })
                        except IndexError:
                            pass  # Mã bệnh không có trong bảng Bệnh — bỏ qua

                    if enriched:
                        st.session_state.diag_result = {
                            "results":    enriched,
                            "plant_id":   selected_plant_id,
                            "plant_name": plant_dict.get(selected_plant_id, ""),
                        }
                        st.markdown(
                            f"<div class='box-success'>✅ Tìm thấy <strong>{len(enriched)} bệnh tiềm năng</strong> "
                            "— xem kết quả bên dưới.</div>",
                            unsafe_allow_html=True
                        )
                    else:
                        # User-friendly warning instead of leaking raw Pandas series or returning None
                        st.warning("⚠️ Mã bệnh được tìm thấy nhưng thiếu dữ liệu chi tiết trong hệ thống.")
                        st.session_state.diag_result = None
                else:
                    st.markdown(
                        "<div class='box-warning'>⚠️ <strong>Không đủ dữ kiện.</strong> "
                        "Triệu chứng chưa khớp đủ với luật nào (ngưỡng tối thiểu 30%). "
                        "Hãy thêm triệu chứng hoặc cập nhật bảng luật.</div>",
                        unsafe_allow_html=True
                    )
                    st.session_state.diag_result = None

    # ══════════════════════════════════════════════════════════════════════════
    # RESULT PANEL — full width below the form (multi-result with CF bars)
    # ══════════════════════════════════════════════════════════════════════════
    result = st.session_state.get("diag_result", None)
    if result:
        plant_id   = result["plant_id"]
        plant_name = result["plant_name"]

        st.markdown("<div style='height:32px'></div>", unsafe_allow_html=True)
        st.markdown("""
        <div class='sec-header'>
            <span class='sec-header-text'>📊 Kết Quả Chẩn Đoán</span>
            <div class='sec-header-line'></div>
        </div>""", unsafe_allow_html=True)

        for rank, item in enumerate(result["results"], start=1):
            d         = item["disease"]
            ma_benh   = item["Ma_Benh"]
            kieu_luat = item["Kieu_Luat"]
            xac_suat  = item["Xac_Suat"]       # float 0.0–1.0
            pct       = round(xac_suat * 100)  # percent integer

            # Severity CSS class
            severity_level = str(d['Muc_Do']).strip().lower()
            sev_cls = "sev-trungbinh"
            if any(k in severity_level for k in ["nhẹ", "thấp"]):
                sev_cls = "sev-thap"
            elif any(k in severity_level for k in ["cao", "nặng", "nghiêm"]):
                sev_cls = "sev-cao"

            # CF bar color: green ≥70%, orange 50–69%, red <50%
            if pct >= 70:
                bar_color = "linear-gradient(90deg, #2e7d42, #4a9e5c)"
                pct_color = "#2e7d42"
            elif pct >= 50:
                bar_color = "linear-gradient(90deg, #b86830, #d4884a)"
                pct_color = "#b86830"
            else:
                bar_color = "linear-gradient(90deg, #8b2020, #b83030)"
                pct_color = "#8b2020"

            rank_label = {1: "🥇 Khả năng cao nhất", 2: "🥈 Khả năng thứ hai", 3: "🥉 Khả năng thứ ba"}.get(rank, f"#{rank}")

            # ── Result card ───────────────────────────────────────────────────
            st.markdown(f"""
            <div class='diag-result-wrap' style='margin-top:28px;'>
                <div class='diag-result-banner'>
                    <div class='diag-banner-label'>{rank_label}</div>
                    <div class='diag-banner-title'>{d['Ten_Benh']}</div>
                    <span class='diag-severity-pill {sev_cls}'>Mức độ: {d['Muc_Do']}</span>
                </div>
                <div class='diag-result-body'>
            """, unsafe_allow_html=True)

            # ── CF Progress bar ───────────────────────────────────────────────
            st.markdown(f"""
                <div style='margin-bottom:28px;'>
                    <div style='font-family:var(--font-b);font-size:11px;font-weight:700;
                                text-transform:uppercase;letter-spacing:2px;
                                color:var(--amber);margin-bottom:10px;'>
                        🎯 Khả năng mắc bệnh
                    </div>
                    <div style='display:flex;align-items:center;gap:16px;'>
                        <div style='flex:1;background:var(--linen);border-radius:99px;
                                    height:12px;overflow:hidden;'>
                            <div style='height:100%;width:{pct}%;
                                        background:{bar_color};
                                        border-radius:99px;
                                        transition:width 0.4s ease;'></div>
                        </div>
                        <div style='font-family:var(--font-h);font-size:1.5rem;
                                    font-weight:900;color:{pct_color};
                                    min-width:56px;text-align:right;'>
                            {pct}%
                        </div>
                    </div>
                </div>
            """, unsafe_allow_html=True)

            # ── Description block ─────────────────────────────────────────────
            st.markdown(f"""
                <div class='diag-desc-block'>
                    <div class='diag-desc-label'>📋 Mô tả bệnh</div>
                    <div class='diag-desc-text'>{d['Mo_Ta_Ngan']}</div>
                </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            # ── Image block ───────────────────────────────────────────────────
            specific_img = os.path.join("images", f"{plant_id.lower()}_{ma_benh.lower()}.jpg")
            general_img  = os.path.join("images", str(d.get('Ten_File_Anh', '')).strip())
            gen_name     = str(d.get('Ten_File_Anh', '')).strip()

            img_to_show = None
            img_caption = ""
            if os.path.exists(specific_img):
                img_to_show = specific_img
                img_caption = f"Ảnh minh họa đặc thù — {plant_name}"
            elif gen_name and gen_name.lower() != 'nan' and os.path.exists(general_img):
                img_to_show = general_img
                img_caption = f"Ảnh minh họa — {d['Ten_Benh']}"

            img_col, gap_col = st.columns([3, 1])
            with img_col:
                if img_to_show:
                    st.markdown("<div class='diag-img-wrap'>", unsafe_allow_html=True)
                    st.image(img_to_show, use_container_width=True)
                    st.markdown("</div>", unsafe_allow_html=True)
                    st.markdown(f"<div class='diag-img-caption'>{img_caption}</div>", unsafe_allow_html=True)
                else:
                    st.markdown(
                        "<div class='diag-no-img'>🌿<br/>"
                        "<span style='font-size:15px;color:var(--ash);letter-spacing:.04em;"
                        "font-family:var(--font-b)'>Chưa có ảnh minh họa</span></div>",
                        unsafe_allow_html=True
                    )

            # ── Treatment expander ────────────────────────────────────────────
            with st.expander(f"💊 Xem Cách Xử Lý & Điều Trị — {d['Ten_Benh']}", expanded=False):
                st.markdown(
                    f"<div class='treatment-content'>{d['Cach_Xu_Ly']}</div>",
                    unsafe_allow_html=True
                )

            st.markdown(
                f"<div class='rule-caption'>🔍 Tập luật áp dụng: <strong>{kieu_luat}</strong></div>",
                unsafe_allow_html=True
            )
            st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)



# ══════════════════════════════════════════════════════════════════════════════
# RECOMMENDATION — Forward Chaining
# ══════════════════════════════════════════════════════════════════════════════
def _render_recommendation_results(
    df_plants, df_dac_tinh,
    anh_sang, nhu_cau_nuoc, thu_cung,
    nhiet_do, khong_gian, kinh_nghiem,
    muc_dich, kich_thuoc, toc_do_lon
):
    engine      = InferenceEngine(df_dac_tinh=df_dac_tinh)
    results_list = engine.forward_chaining_recommend(
        anh_sang, nhu_cau_nuoc, thu_cung,
        nhiet_do, khong_gian, kinh_nghiem,
        muc_dich, kich_thuoc, toc_do_lon
    )

    if not results_list:
        st.markdown(
            "<div class='box-warning'>😔 <strong>Rất tiếc, không có cây nào phù hợp hoàn toàn.</strong><br/>"
            "Gợi ý: Hãy chọn <em>Không quan trọng</em> ở một vài tiêu chí để có thêm kết quả nhé!</div>",
            unsafe_allow_html=True
        )
        return

    plant_name_map = dict(zip(df_plants['Ma_Cay'], df_plants['Ten_Cay']))
    # Safe lookup for new detail columns
    def _safe_col(col):
        return dict(zip(df_plants['Ma_Cay'], df_plants[col])) if col in df_plants.columns else {}
    thong_tin_map = _safe_col('Thong_Tin')
    cham_soc_map  = _safe_col('Cach_Cham_Soc')

    criteria_map = {
        "💧 Nước": nhu_cau_nuoc,
        "☀️ Ánh sáng": anh_sang,
        "🐾 Thú cưng": thu_cung,
        "🌡️ Nhiệt độ": nhiet_do,
        "🏠 Không gian": khong_gian,
        "🪴 Kinh nghiệm": kinh_nghiem,
        "🎯 Mục đích": muc_dich,
        "📏 Kích thước": kich_thuoc,
        "📈 Tốc độ lớn": toc_do_lon
    }
    
    selected_badges = []
    for k, v in criteria_map.items():
        if v and v != "Không quan trọng":
            selected_badges.append(f"<span class='badge'>{k}: {v}</span>")
    
    badges_html = ""
    if selected_badges:
        badges_html = "<div style='display:flex;flex-wrap:wrap;gap:5px;margin-bottom:12px;'>" + "".join(selected_badges) + "</div>"

    plant_count_text = f"Từ các tiêu chí trên, hệ thống đã tìm thấy <strong>{len(results_list)} loài cây</strong> phù hợp với bạn."
    
    st.markdown(
        f"<div class='box-success'>"
        f"<div style='margin-bottom: 8px; font-size: 15px;'><strong>📋 Các tiêu chí bạn đã chọn:</strong></div>"
        f"{badges_html if badges_html else '<div style=\"margin-bottom:12px; font-style:italic;\">Không có tiêu chí cụ thể nào (Mọi điều kiện đều phù hợp).</div>'}"
        f"<hr style='border-top: 1px dashed #a8d5ba; margin: 12px 0;'/>"
        f"✨ {plant_count_text}"
        f"</div>",
        unsafe_allow_html=True
    )
    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

    import pandas as _pd
    _FALLBACK = "📌 *Hệ thống đang cập nhật thông tin cho loài cây này.*"

    for i, item in enumerate(results_list, start=1):
        mid = item['Ma_Cay']
        do_phu_hop = item['Do_Phu_Hop']
        pct = int(round(do_phu_hop))
        
        mname  = plant_name_map.get(mid, f"[{mid}]")
        row    = df_dac_tinh[df_dac_tinh['Ma_Cay'] == mid].iloc[0]
        nuoc       = row.get('Nhu_Cau_Nuoc', '')
        as_val     = row.get('Anh_Sang', '')
        tc_val     = row.get('An_Toan_Thu_Cung', '')
        p_nhiet_do = row.get('Nhiet_Do_Phong', '')
        p_kg       = row.get('Kich_Thuoc_Khong_Gian', '')
        p_cham     = row.get('Muc_Do_Cham', '')
        p_mdich    = row.get('Muc_Dich', '')
        p_kt       = row.get('Kich_Thuoc_Cay', '')
        p_toc_do   = row.get('Toc_Do_Phat_Trien', '')

        # Function to format badges and highlight matches
        def _fmt_badge(plant_val, user_val, icon):
            is_match = (user_val != "Không quan trọng") and (plant_val == user_val or plant_val == "ALL")
            hl_style = "font-weight: 800; border: 2px solid var(--jade); background-color: var(--fog);" if is_match else ""
            return f"<span class='badge' style='{hl_style}'>{icon} {plant_val}</span>"

        b_nuoc  = _fmt_badge(nuoc, nhu_cau_nuoc, "💧")
        b_as    = _fmt_badge(as_val, anh_sang, "☀️")
        b_nd    = _fmt_badge(p_nhiet_do, nhiet_do, "🌡️")
        b_kg    = _fmt_badge(p_kg, khong_gian, "🏠")
        b_cham  = _fmt_badge(p_cham, kinh_nghiem, "🪴")
        b_mdich = _fmt_badge(p_mdich, muc_dich, "🎯")
        b_kt    = _fmt_badge(p_kt, kich_thuoc, "📏")
        b_td    = _fmt_badge(p_toc_do, toc_do_lon, "📈")

        # Custom badge for pet safety
        tc_match = (thu_cung != "Không quan trọng") and (tc_val == thu_cung or tc_val == "ALL")
        tc_style = "font-weight: 800; border: 2px solid var(--jade); background-color: var(--fog);" if tc_match else ""
        s_cls    = "badge-safe" if tc_val == "Có" else "badge-warn"
        s_icon   = "✅ An toàn" if tc_val == "Có" else "⚠️ Cẩn thận"
        b_tc     = f"<span class='badge {s_cls}' style='{tc_style}'>🐾 {s_icon}</span>"

        img_path = os.path.join("images", f"{str(mid).lower()}.jpg")

        # ── Fetch detail text with NaN guard ─────────────────────────────────
        def _text(val):
            return str(val).strip() if val is not None and not _pd.isna(val) and str(val).strip() else None
        thong_tin = _text(thong_tin_map.get(mid))
        cach_cs   = _text(cham_soc_map.get(mid))

        # Hiển thị Điểm số và Progress bar trước cấu trúc cột (Tránh dính vào CSS layout thẻ card)
        match_c = item.get('Match_Count', 0)
        max_c   = item.get('Max_Count', 0)
        matched_criteria = item.get('Matched_Criteria', [])
        
        st.markdown(f"**🎯 Mức độ phù hợp: {do_phu_hop:.1f}%** *(Khớp {match_c}/{max_c} tiêu chí)*")
        if matched_criteria:
            st.markdown(f"✅ **Các điểm khớp:** {', '.join(matched_criteria)}")
        st.progress(do_phu_hop / 100.0)

        col_img, col_info = st.columns([1, 4])
        with col_img:
            if os.path.exists(img_path):
                st.image(img_path, use_container_width=True)
            else:
                st.markdown(
                    "<div class='no-img-box'>🌿<br/>"
                    "<span style='font-size:11px;'>No image</span></div>",
                    unsafe_allow_html=True
                )
        with col_info:
            st.markdown(f"""
<div class='plant-card' style='margin-bottom: 8px;'>
<div class='plant-card-num'>{i:02d}</div>
<div class='plant-card-name'>🌿 {mname}</div>
<div class='plant-card-id'>{mid}</div>
<div style='display:flex;flex-wrap:wrap;gap:5px;'>
{b_nuoc}
{b_as}
{b_tc}
{b_nd}
{b_kg}
{b_cham}
{b_mdich}
{b_kt}
{b_td}
</div>
</div>
""", unsafe_allow_html=True)

            # ── Detail expander ───────────────────────────────────────────────
            with st.expander("📖 Xem chi tiết & Cách chăm sóc", expanded=False):
                if thong_tin or cach_cs:
                    if thong_tin:
                        st.markdown(
                            "<div class='detail-section'>"
                            "<div class='detail-lbl'>🌿 Thông tin chung</div>"
                            f"<div class='detail-body'>{thong_tin}</div>"
                            "</div>",
                            unsafe_allow_html=True
                        )
                    if cach_cs:
                        st.markdown(
                            "<div class='detail-section'>"
                            "<div class='detail-lbl'>💚 Cách chăm sóc</div>"
                            f"<div class='detail-body'>{cach_cs}</div>"
                            "</div>",
                            unsafe_allow_html=True
                        )
                else:
                    st.markdown(f"*{_FALLBACK}*")



def show_recommendation(df_plants, df_dac_tinh):
    if df_dac_tinh is None:
        st.error("❌ Chưa có dữ liệu đặc tính cây (Dac_tinh_cay.csv). Vui lòng khởi động lại.")
        return

    if not st.session_state.recom_started:
        st.markdown("""
        <div class='intro-box'>
            <h2>🪴 Tư Vấn Chọn Cây Cảnh</h2>
            <div class='intro-gold-bar'></div>
            <p>Không biết nên trồng cây gì? Hệ thống gợi ý các loài phù hợp nhất
            dựa trên <strong>9 tiêu chí quan trọng</strong> về môi trường và sở thích của bạn. Ứng dụng
            <strong>Suy Luận Tiến (Forward Chaining)</strong> — chỉ mất chưa đến 1 phút.</p>
            <p><em>Đơn giản · Nhanh chóng · Cá nhân hóa</em></p>
        </div>
        """, unsafe_allow_html=True)
        col_c, _ = st.columns([3, 4])
        with col_c:
            if st.button("🌱 Bắt đầu tư vấn", type="primary", width="stretch"):
                st.session_state.recom_started = True
                st.session_state.recom_step    = 1
                for key in ["ans_light", "ans_water", "ans_pet", "ans_temp", "ans_space", 
                            "ans_exp", "ans_purpose", "ans_size", "ans_speed"]:
                    st.session_state[key] = "Không quan trọng"
                st.rerun()
        return

    step = st.session_state.recom_step

    st.markdown("""
    <div class='sec-header'>
        <span class='sec-header-text'>🪴 Tư Vấn Chọn Cây Cảnh</span>
        <div class='sec-header-line'></div>
    </div>""", unsafe_allow_html=True)

    TOTAL_STEPS = 9
    if step <= TOTAL_STEPS:
        progress_pct = (step / TOTAL_STEPS) * 100
        # Center the progress bar to align with the wizard card below
        _, prog_col, _ = st.columns([1, 4, 1])
        with prog_col:
            st.markdown(f"""
            <div class="custom-progress-container">
                <span class="custom-progress-text">Bước {step} / {TOTAL_STEPS}</span>
                <div class="custom-progress-track">
                    <div class="custom-progress-fill" style="width: {progress_pct}%;"></div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    # ── Shared wizard renderer ───────────────────────────────────────────────
    def _wizard_step(step_lbl, question, radio_key, options, saved_val,
                     show_back, on_next_label, help_txt):
        """Render one wizard step: clean headings + styled radio components."""
        _, col, _ = st.columns([1, 4, 1]) # Widened slightly for better card proportions
        with col:
            # ── Card: wraps label + question + radio only ──────────────────
            with st.container(border=True):
                st.markdown(
                    f"<span class='wizard-step-lbl'>{step_lbl}</span>"
                    f"<div class='wizard-q'>{question}</div>",
                    unsafe_allow_html=True
                )
                # Handle edge case where saved_val isn't in options yet (safeguard)
                safe_val = saved_val if saved_val in options else options[-1]
                ans = st.radio(
                    label=radio_key,
                    options=options,
                    index=options.index(safe_val),
                    help=help_txt,
                    label_visibility="collapsed",
                    key=radio_key
                )

            st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

            # ── Navigation buttons ─────────────────────────────────────────
            if show_back:
                c1, c2 = st.columns(2)
                with c1:
                    back = st.button("← Quay lại", width="stretch", key=f"{radio_key}_back")
                with c2:
                    nxt = st.button(on_next_label, type="primary", width="stretch", key=f"{radio_key}_next")
            else:
                # Step 1: center the single "Tiếp theo" button
                c_l, c_mid, c_r = st.columns([1, 2, 1])
                with c_mid:
                    nxt = st.button(on_next_label, type="primary", width="stretch", key=f"{radio_key}_next")
                back = False

        return ans, back, nxt

    if step == 1:
        ans, _, go = _wizard_step(
            step_lbl   = f"Bước 1 / {TOTAL_STEPS} — Ánh sáng",
            question   = "☀️ Ánh sáng trong phòng bạn thế nào?",
            radio_key  = "r1",
            options    = ["Yếu", "Trung bình", "Mạnh", "Không quan trọng"],
            saved_val  = st.session_state.ans_light,
            show_back  = False,
            on_next_label = "Tiếp theo →",
            help_txt   = "",
        )
        if go:
            st.session_state.ans_light = ans
            st.session_state.recom_step = 2
            st.rerun()

    elif step == 2:
        ans, back, go = _wizard_step(
            step_lbl   = f"Bước 2 / {TOTAL_STEPS} — Tưới nước",
            question   = "💧 Tần suất tưới nước mong muốn?",
            radio_key  = "r2",
            options    = ["Ít", "Trung bình", "Nhiều", "Không quan trọng"],
            saved_val  = st.session_state.ans_water,
            show_back  = True,
            on_next_label = "Tiếp theo →",
            help_txt   = "",
        )
        if back: st.session_state.ans_water = ans; st.session_state.recom_step = 1; st.rerun()
        if go:   st.session_state.ans_water = ans; st.session_state.recom_step = 3; st.rerun()

    elif step == 3:
        ans, back, go = _wizard_step(
            step_lbl   = f"Bước 3 / {TOTAL_STEPS} — Thú cưng",
            question   = "🐾 Nhà bạn có thú cưng không?",
            radio_key  = "r3",
            options    = ["Có", "Không", "Không quan trọng"],
            saved_val  = st.session_state.ans_pet,
            show_back  = True,
            on_next_label = "Tiếp theo →",
            help_txt   = "",
        )
        if back: st.session_state.ans_pet = ans; st.session_state.recom_step = 2; st.rerun()
        if go:   st.session_state.ans_pet = ans; st.session_state.recom_step = 4; st.rerun()

    elif step == 4:
        ans, back, go = _wizard_step(
            step_lbl   = f"Bước 4 / {TOTAL_STEPS} — Nhiệt độ",
            question   = "🌡 Nhiệt độ phòng chủ yếu là bao nhiêu?",
            radio_key  = "r4",
            options    = ["Cao", "Trung bình", "Thấp", "Không quan trọng"],
            saved_val  = st.session_state.ans_temp,
            show_back  = True,
            on_next_label = "Tiếp theo →",
            help_txt   = "",
        )
        if back: st.session_state.ans_temp = ans; st.session_state.recom_step = 3; st.rerun()
        if go:   st.session_state.ans_temp = ans; st.session_state.recom_step = 5; st.rerun()

    elif step == 5:
        ans, back, go = _wizard_step(
            step_lbl   = f"Bước 5 / {TOTAL_STEPS} — Không gian",
            question   = "🏠 Diện tích không gian đặt cây?",
            radio_key  = "r5",
            options    = ["Nhỏ", "Trung bình", "Lớn", "Không quan trọng"],
            saved_val  = st.session_state.ans_space,
            show_back  = True,
            on_next_label = "Tiếp theo →",
            help_txt   = "",
        )
        if back: st.session_state.ans_space = ans; st.session_state.recom_step = 4; st.rerun()
        if go:   st.session_state.ans_space = ans; st.session_state.recom_step = 6; st.rerun()

    elif step == 6:
        ans, back, go = _wizard_step(
            step_lbl   = f"Bước 6 / {TOTAL_STEPS} — Kinh nghiệm",
            question   = "🎓 Kinh nghiệm chăm sóc cây của bạn?",
            radio_key  = "r6",
            options    = ["Mới bắt đầu", "Có kinh nghiệm", "Không quan trọng"],
            saved_val  = st.session_state.ans_exp,
            show_back  = True,
            on_next_label = "Tiếp theo →",
            help_txt   = "",
        )
        if back: st.session_state.ans_exp = ans; st.session_state.recom_step = 5; st.rerun()
        if go:   st.session_state.ans_exp = ans; st.session_state.recom_step = 7; st.rerun()

    elif step == 7:
        ans, back, go = _wizard_step(
            step_lbl   = f"Bước 7 / {TOTAL_STEPS} — Mục đích",
            question   = "🎯 Mục đích chính khi trồng cây là gì?",
            radio_key  = "r7",
            options    = ["Lọc không khí", "Trang trí", "Phong thủy", "Không quan trọng"],
            saved_val  = st.session_state.ans_purpose,
            show_back  = True,
            on_next_label = "Tiếp theo →",
            help_txt   = "",
        )
        if back: st.session_state.ans_purpose = ans; st.session_state.recom_step = 6; st.rerun()
        if go:   st.session_state.ans_purpose = ans; st.session_state.recom_step = 8; st.rerun()

    elif step == 8:
        ans, back, go = _wizard_step(
            step_lbl   = f"Bước 8 / {TOTAL_STEPS} — Kích thước cây",
            question   = "📏 Bạn muốn cây có kích thước như thế nào?",
            radio_key  = "r8",
            options    = ["Để bàn", "Để sàn thấp", "Để sàn cao", "Không quan trọng"],
            saved_val  = st.session_state.ans_size,
            show_back  = True,
            on_next_label = "Tiếp theo →",
            help_txt   = "",
        )
        if back: st.session_state.ans_size = ans; st.session_state.recom_step = 7; st.rerun()
        if go:   st.session_state.ans_size = ans; st.session_state.recom_step = 9; st.rerun()

    elif step == 9:
        ans, back, go = _wizard_step(
            step_lbl   = f"Bước 9 / {TOTAL_STEPS} — Tốc độ lớn",
            question   = "⏱ Tốc độ phát triển mong muốn?",
            radio_key  = "r9",
            options    = ["Chậm", "Trung bình", "Nhanh", "Không quan trọng"],
            saved_val  = st.session_state.ans_speed,
            show_back  = True,
            on_next_label = "🔍 Tiến hành tư vấn",
            help_txt   = "",
        )
        if back: st.session_state.ans_speed = ans; st.session_state.recom_step = 8; st.rerun()
        if go:   st.session_state.ans_speed = ans; st.session_state.recom_step = 10; st.rerun()

    elif step == 10:
        st.markdown("""
        <div class='sec-header'>
            <span class='sec-header-text'>🌱 Kết Quả Gợi Ý</span>
            <div class='sec-header-line'></div>
        </div>""", unsafe_allow_html=True)

        _render_recommendation_results(
            df_plants, df_dac_tinh,
            st.session_state.ans_light,
            st.session_state.ans_water,
            st.session_state.ans_pet,
            st.session_state.ans_temp,
            st.session_state.ans_space,
            st.session_state.ans_exp,
            st.session_state.ans_purpose,
            st.session_state.ans_size,
            st.session_state.ans_speed
        )
        st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)
        col_r, _ = st.columns([3, 4])
        with col_r:
            if st.button("↺ Làm lại khảo sát", use_container_width=True):
                st.session_state.recom_started = False
                st.session_state.recom_step    = 1
                for key in ["ans_light", "ans_water", "ans_pet", "ans_temp", "ans_space", 
                            "ans_exp", "ans_purpose", "ans_size", "ans_speed"]:
                    st.session_state[key] = "Không quan trọng"
                st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# MAIN
# ══════════════════════════════════════════════════════════════════════════════
def main():
    defaults = {
        "diag_started":  False,
        "diag_result":   None,
        "recom_started": False,
        "recom_step":    1,
    }
    for key in ["ans_light", "ans_water", "ans_pet", "ans_temp", "ans_space", 
                "ans_exp", "ans_purpose", "ans_size", "ans_speed"]:
        defaults[key] = "Không quan trọng"

    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

    st.sidebar.markdown("""
    <div style='padding:26px 8px 12px;'>
        <div style='font-family:"Be Vietnam Pro",sans-serif;font-size:30px;
                    font-weight:900;color:#e8b55a;letter-spacing:-.01em;line-height:1.1;'>
            Flora Expert
        </div>
        <div style='font-family:"Be Vietnam Pro",sans-serif;font-size:11px;letter-spacing:2.5px;
                    text-transform:uppercase;color:rgba(200,223,240,0.6);margin-top:6px;'>
            Hệ Chuyên Gia Cây Cảnh
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.sidebar.markdown("---")

    menu = st.sidebar.radio(
        "Menu:",
        options=["🌱 Tư vấn chọn cây", "🔬 Chẩn đoán bệnh"],
        index=0,
        label_visibility="collapsed"
    )
    st.sidebar.markdown("---")
    st.sidebar.markdown("""
    <div style='padding:0 4px;'>
      <p style='font-size:12.5px;line-height:1.75;color:rgba(159,207,170,0.75);'>
        <strong style='color:#9fcfaa;'>🌱 Tư vấn chọn cây</strong><br/>
        Gợi ý loài cây phù hợp theo điều kiện sống.
      </p>
      <p style='font-size:12.5px;line-height:1.75;color:rgba(159,207,170,0.75);margin-top:12px;'>
        <strong style='color:#9fcfaa;'>🔬 Chẩn đoán bệnh</strong><br/>
        Xác định bệnh từ các triệu chứng quan sát.
      </p>
    </div>
    """, unsafe_allow_html=True)

    df_plants, df_symptoms, df_diseases, df_rules, df_dac_tinh = load_data_v2()
    if df_plants is None:
        st.stop()

    if "Tư vấn" in menu:
        show_recommendation(df_plants, df_dac_tinh)
    else:
        show_diagnosis(df_plants, df_symptoms, df_diseases, df_rules)


if __name__ == '__main__':
    main()