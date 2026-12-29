import streamlit as st
import streamlit.components.v1 as components
import cv2
import numpy as np
import pandas as pd
import json, os, re, math, base64, shutil, hashlib, urllib.request, urllib.error, threading, time
from datetime import datetime
from itertools import combinations
from urllib.parse import quote, urlencode

try:
    import pymupdf as fitz
except ImportError:
    try:
        import fitz
    except ImportError:
        fitz = None

st.set_page_config(
    page_title="StudyDesk",
    page_icon="study_desk_logo.png",
    layout="wide",
    initial_sidebar_state="expanded"
)

GLOBAL_LAYOUT_FILE = "omr_part1_layout.json"
TESTS_ROOT = "saved_tests"
os.makedirs(TESTS_ROOT, exist_ok=True)
TESTS_INDEX_FILE = os.path.join(TESTS_ROOT, "tests_index.json")
APP_SETTINGS_FILE = os.path.join(TESTS_ROOT, "app_settings.json")

# 100% Separate Storage for Online CBT Mock Tests
CBT_ROOT = "saved_cbt_exams"
os.makedirs(CBT_ROOT, exist_ok=True)
CBT_INDEX_FILE = os.path.join(CBT_ROOT, "cbt_index.json")

# ==========================================================
# Clean StudyDesk Theme (Official Navy Blue — Minimal & Calm)
# ==========================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', 'Nirmala UI', sans-serif !important;
}
.stApp {
    background: #f4f7fb;
}

/* Compact Top Spacing & Clean Light Sidebar */
.block-container {
    padding-top: 3.2rem !important;
    padding-bottom: 1.5rem !important;
}
section[data-testid="stSidebar"] {
    background: #ffffff !important;
    border-right: 1px solid #d8e2ee !important;
}

/* Clean Official Navy Blue Top Navbar */
.sd-navbar {
    background: #0f294a;
    padding: 18px 24px;
    border-radius: 16px;
    margin-bottom: 22px;
    box-shadow: 0 10px 26px rgba(15, 41, 74, 0.16);
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 14px;
    border: 1px solid #1b3b6f;
}
.sd-brand-left { display: flex; align-items: center; gap: 14px; }
.sd-brand-icon {
    width: 46px; height: 46px; border-radius: 12px;
    background: rgba(255, 255, 255, 0.12);
    border: 1px solid rgba(255, 255, 255, 0.22);
    display: flex; align-items: center; justify-content: center;
    flex-shrink: 0;
}
.sd-brand-title { font-size: 25px; font-weight: 800; color: #ffffff; letter-spacing: -0.3px; line-height: 1.1; margin: 0; }
.sd-brand-sub { font-size: 12px; font-weight: 500; color: rgba(226, 232, 240, 0.85); margin-top: 3px; }

/* Home Page Clean Navy Module Cards */
.sd-home-card {
    background: #ffffff; border: 1px solid #d8e2ee; border-radius: 18px;
    padding: 24px 24px 20px 24px;
    box-shadow: 0 8px 24px rgba(15, 41, 74, 0.06);
    margin-bottom: 12px; transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
    position: relative; overflow: hidden;
}
.sd-home-card:hover { transform: translateY(-2px); box-shadow: 0 14px 30px rgba(15, 41, 74, 0.11); border-color: #1b3b6f; }
.sd-home-card::before {
    content: ""; position: absolute; top: 0; left: 0; right: 0; height: 4px;
    background: #0f294a;
}
.sd-hc-top { display: flex; justify-content: space-between; align-items: center; gap: 12px; margin-bottom: 14px; }
.sd-hc-icon {
    width: 50px; height: 50px; border-radius: 14px;
    display: flex; align-items: center; justify-content: center;
    background: #eaf0f7; color: #0f294a;
}
.sd-hc-badge { background: #f1f5f9; color: #1e3a5f; font-size: 11.5px; font-weight: 700; padding: 5px 11px; border-radius: 999px; border: 1px solid #d8e2ee; }
.sd-hc-title { font-size: 21px; font-weight: 800; color: #0f294a; margin: 0 0 6px 0; }
.sd-hc-desc { font-size: 13px; color: #475569; line-height: 1.55; margin: 0; }

/* Section Page Header Bar */
.sd-sec-hdr { display: flex; align-items: center; gap: 10px; padding: 4px 2px; }
.sd-sec-ico {
    width: 34px; height: 34px; border-radius: 10px;
    background: #eaf0f7; color: #0f294a;
    display: inline-flex; align-items: center; justify-content: center; flex-shrink: 0;
}
.sd-sec-title { font-size: 20px; font-weight: 800; color: #0f294a; margin: 0; }

/* Clean Navy KPI Cards */
.ad-card {
    background: #ffffff; border: 1px solid #d8e2ee; border-left: 4px solid #0f294a;
    border-radius: 14px; padding: 15px 18px;
    box-shadow: 0 4px 16px rgba(15, 41, 74, 0.05);
    display: flex; justify-content: space-between; align-items: center; gap: 12px; margin-bottom: 8px;
}
.ad-card-lbl { font-size: 11px; font-weight: 700; color: #64748b; text-transform: uppercase; letter-spacing: 0.7px; }
.ad-card-val { font-size: 24px; font-weight: 800; color: #0f294a; margin-top: 3px; line-height: 1.2; }
.ad-card-sub { font-size: 12px; color: #64748b; margin-top: 3px; }
.ad-icon-box {
    width: 42px; height: 42px; border-radius: 11px;
    background: #eaf0f7; color: #0f294a;
    display: flex; align-items: center; justify-content: center; flex-shrink: 0;
}

/* Candidate Score Summary Strip & Progress Bar */
.sd-score-wrap {
    background: #f8fafc;
    border: 1px solid #d8e2ee; border-radius: 12px;
    padding: 12px 14px; margin-bottom: 12px;
}
.sd-score-top { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; margin-bottom: 8px; }
.sd-score-bar-bg { width: 100%; height: 7px; background: #e2e8f0; border-radius: 999px; overflow: hidden; margin-bottom: 10px; }
.sd-score-bar-fill { height: 100%; border-radius: 999px; background: #1b3b6f; }
.sd-stat-row { display: flex; flex-wrap: wrap; gap: 7px; }
.sd-stat-chip { display: inline-flex; align-items: center; gap: 5px; padding: 4px 10px; border-radius: 999px; font-size: 12px; font-weight: 700; }
.sd-chip-green { background: #ecfdf5; color: #065f46; border: 1px solid #a7f3d0; }
.sd-chip-cyan { background: #f0f9ff; color: #075985; border: 1px solid #bae6fd; }
.sd-chip-red { background: #fef2f2; color: #991b1b; border: 1px solid #fecaca; }
.sd-chip-amber { background: #fffbeb; color: #92400e; border: 1px solid #fde68a; }
.sd-chip-slate { background: #f1f5f9; color: #334155; border: 1px solid #cbd5e1; }
.sd-chip-navy { background: #eaf0f7; color: #0f294a; border: 1px solid #c7d6ea; }

/* Segmented Pill Navigation */
div[role="radiogroup"] {
    background: #ffffff; padding: 5px; border-radius: 12px;
    border: 1px solid #d8e2ee; box-shadow: 0 3px 10px rgba(15, 41, 74, 0.04);
    gap: 6px !important;
}
div[role="radiogroup"] label {
    border-radius: 9px !important; padding: 7px 15px !important;
    font-weight: 600 !important; color: #1e3a5f !important;
    transition: all 0.15s ease !important;
}
div[role="radiogroup"] label:has(input:checked) {
    background: #0f294a !important;
    color: #ffffff !important; box-shadow: 0 3px 10px rgba(15, 41, 74, 0.22);
}
div[role="radiogroup"] label:has(input:checked) p { color: #ffffff !important; }

/* Primary Buttons, Uploaders, Metrics & Tabs */
.stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"] {
    background: #0f294a !important;
    border: 1px solid #0f294a !important; border-radius: 10px !important;
    font-weight: 700 !important; color: #ffffff !important;
    box-shadow: 0 4px 12px rgba(15, 41, 74, 0.18) !important;
    transition: background 0.15s ease, transform 0.15s ease !important;
}
.stButton > button[kind="primary"]:hover, .stDownloadButton > button[kind="primary"]:hover {
    background: #1b3b6f !important;
    transform: translateY(-1px) !important;
}
.stButton > button, .stDownloadButton > button {
    border-radius: 10px !important; font-weight: 600 !important;
    border-color: #cbd5e1 !important; color: #0f294a !important;
}
[data-testid="stFileUploaderDropzone"] { background: #ffffff !important; border: 1.5px dashed #94a3b8 !important; border-radius: 12px !important; }
[data-testid="stMetric"] { background: #ffffff; border: 1px solid #d8e2ee; border-radius: 12px; padding: 12px 14px; box-shadow: 0 3px 10px rgba(15, 41, 74, 0.04); }
.stTabs [data-baseweb="tab-list"] { gap: 6px; background: #ffffff; padding: 5px; border-radius: 12px; border: 1px solid #d8e2ee; }
.stTabs [data-baseweb="tab"] { border-radius: 8px !important; font-weight: 600 !important; padding: 7px 14px !important; color: #1e3a5f !important; }
.stTabs [aria-selected="true"] { background: #0f294a !important; color: #ffffff !important; }

/* Settings Page Clean Cards & Status Badges */
.sd-set-card {
    background: #ffffff; border: 1px solid #d8e2ee; border-top: 3px solid #0f294a;
    border-radius: 14px; padding: 16px 18px 12px 18px;
    box-shadow: 0 4px 14px rgba(15, 41, 74, 0.05);
    margin-bottom: 10px;
}
.sd-set-head { display: flex; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 6px; flex-wrap: wrap; }
.sd-set-title { font-size: 15.5px; font-weight: 800; color: #0f294a; margin: 0; }
.sd-set-desc { font-size: 12.5px; color: #475569; line-height: 1.45; margin: 0 0 8px 0; }
.sd-set-meta { font-size: 11.5px; color: #64748b; background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 6px 10px; margin-bottom: 6px; font-family: monospace; }
.sd-badge { display: inline-flex; align-items: center; gap: 5px; padding: 3px 10px; border-radius: 999px; font-size: 11px; font-weight: 700; }
.sd-badge-on { background: #ecfdf5; color: #065f46; border: 1px solid #a7f3d0; }
.sd-badge-off { background: #f1f5f9; color: #475569; border: 1px solid #cbd5e1; }
.sd-badge-warn { background: #fffbeb; color: #92400e; border: 1px solid #fde68a; }
.sd-secret-row { display: flex; justify-content: space-between; align-items: center; padding: 7px 10px; border-bottom: 1px solid #f1f5f9; font-size: 12.5px; gap: 8px; flex-wrap: wrap; }
.sd-secret-row:last-child { border-bottom: none; }
</style>
""", unsafe_allow_html=True)

# ==========================================================
# Crisp Inline SVG Icon Library & Brand Header Helper
# ==========================================================
SVG_ICONS = {
    "brand": '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#ffffff" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H20v20H6.5a2.5 2.5 0 0 1 0-5H20"/><path d="m9 9.5 2 2 4-4"/></svg>',
    "enroll": '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="m16 11 2 2 4-4"/></svg>',
    "test": '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><rect width="8" height="4" x="8" y="2" rx="1" ry="1"/><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/><path d="m9 14 2 2 4-4"/></svg>',
    "cbt": '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="3" width="20" height="14" rx="2"/><line x1="8" y1="21" x2="16" y2="21"/><line x1="12" y1="17" x2="12" y2="21"/></svg>',
    "exam": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg>',
    "scan": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><path d="M3 7V5a2 2 0 0 1 2-2h2"/><path d="M17 3h2a2 2 0 0 1 2 2v2"/><path d="M21 17v2a2 2 0 0 1-2 2h-2"/><path d="M7 21H5a2 2 0 0 1-2-2v-2"/><path d="m9 12 2 2 4-4"/></svg>',
    "pending": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><path d="M12 20h9"/><path d="M16.5 3.5a2.12 2.12 0 0 1 3 3L7 19l-4 1 1-4Z"/></svg>',
    "settings": '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9c.26.6.85 1 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg>',
}

def render_brand_header():
    st.markdown(
        f'<div class="sd-navbar">'
        f'<div class="sd-brand-left">'
        f'<div class="sd-brand-icon">{SVG_ICONS["brand"]}</div>'
        f'<div><div class="sd-brand-title">StudyDesk</div>'
        f'<div class="sd-brand-sub">Enrollment, OMR Evaluation &amp; Online CBT</div></div>'
        f'</div></div>',
        unsafe_allow_html=True,
    )

# ==========================================================
# Background Scan Shared Store + URL Refresh Persistence
# ==========================================================
@st.cache_resource
def get_bg_scan_store():
    return {
        "file_lock": threading.RLock(),
        "jobs_lock": threading.Lock(),
        "jobs": {},
    }

VALID_APP_PAGES = ("home", "enrollment", "test", "online_cbt", "settings")
VALID_TEST_TABS = ("hd_cam", "gallery", "saved", "gen")
VALID_ENR_TABS = ("list", "id", "a4", "register")

def _qp_get(key, default=""):
    try:
        val = st.query_params.get(key, default)
        if isinstance(val, list):
            val = val[0] if val else default
        return str(val).strip() if val is not None else default
    except Exception:
        return default

def sync_url_params(page=None, test_id=None, tab=None, enr_tab=None, cbt_id=None):
    try:
        cur_page = page if page is not None else st.session_state.get("app_page", "home")
        if cur_page == "home":
            st.query_params.clear()
            return
        st.query_params["page"] = cur_page
        if cur_page == "test":
            st.query_params.pop("enr_tab", None)
            st.query_params.pop("cbt", None)
            tid = test_id if test_id is not None else st.session_state.get("test_selector", "__none__")
            if tid and tid != "__none__":
                st.query_params["test"] = tid
            else:
                st.query_params.pop("test", None)
            t_tab = tab if tab is not None else st.session_state.get("current_tab", "hd_cam")
            if t_tab in VALID_TEST_TABS:
                st.query_params["tab"] = t_tab
        elif cur_page == "enrollment":
            st.query_params.pop("test", None)
            st.query_params.pop("tab", None)
            st.query_params.pop("cbt", None)
            e_tab = enr_tab if enr_tab is not None else st.session_state.get("enr_tab", "list")
            if e_tab in VALID_ENR_TABS:
                st.query_params["enr_tab"] = e_tab
        elif cur_page == "online_cbt":
            st.query_params.pop("test", None)
            st.query_params.pop("tab", None)
            st.query_params.pop("enr_tab", None)
            cid = cbt_id if cbt_id is not None else st.session_state.get("cbt_exam_selector", "")
            if cid and cid != "__none__":
                st.query_params["cbt"] = cid
        elif cur_page == "settings":
            st.query_params.pop("test", None)
            st.query_params.pop("tab", None)
            st.query_params.pop("enr_tab", None)
            st.query_params.pop("cbt", None)
    except Exception:
        pass

if "app_page" not in st.session_state:
    qp_page = _qp_get("page", "home")
    st.session_state.app_page = qp_page if qp_page in VALID_APP_PAGES else "home"

if "enr_tab" not in st.session_state:
    qp_etab = _qp_get("enr_tab", "list")
    st.session_state.enr_tab = qp_etab if qp_etab in VALID_ENR_TABS else "list"

if "current_tab" not in st.session_state:
    qp_tab = _qp_get("tab", "hd_cam")
    st.session_state.current_tab = qp_tab if qp_tab in VALID_TEST_TABS else "hd_cam"

if "test_selector" not in st.session_state and "pending_test_id" not in st.session_state:
    qp_test = _qp_get("test", "")
    if qp_test:
        st.session_state.pending_test_id = qp_test

if "cbt_exam_selector" not in st.session_state and "pending_cbt_id" not in st.session_state:
    qp_cbt = _qp_get("cbt", "")
    if qp_cbt:
        st.session_state.pending_cbt_id = qp_cbt

st.session_state.setdefault("nav_history", [])

def _current_nav_snapshot():
    return {
        "app_page": st.session_state.get("app_page", "home"),
        "test_selector": st.session_state.get("test_selector", "__none__"),
        "current_tab": st.session_state.get("current_tab", "hd_cam"),
        "enr_tab": st.session_state.get("enr_tab", "list"),
    }

def push_nav_snapshot():
    snap = _current_nav_snapshot()
    hist = st.session_state.nav_history
    if not hist or hist[-1] != snap:
        hist.append(snap)
        if len(hist) > 20:
            hist.pop(0)

def navigate_to_page(target_page):
    push_nav_snapshot()
    st.session_state.app_page = target_page
    sync_url_params(page=target_page)
    st.rerun()

def go_back_step():
    hist = st.session_state.nav_history
    if hist:
        prev = hist.pop()
        st.session_state.app_page = prev.get("app_page", "home")
        if prev.get("app_page") == "test":
            st.session_state.pending_test_id = prev.get("test_selector", "__none__")
            st.session_state.current_tab = prev.get("current_tab", "hd_cam")
            st.session_state.pop("nav_radio_widget", None)
            sync_url_params(page="test", test_id=prev.get("test_selector", "__none__"), tab=st.session_state.current_tab)
        elif prev.get("app_page") == "enrollment":
            st.session_state.enr_tab = prev.get("enr_tab", "list")
            st.session_state.pop("enr_tab_radio", None)
            sync_url_params(page="enrollment", enr_tab=st.session_state.enr_tab)
        elif prev.get("app_page") == "online_cbt":
            sync_url_params(page="online_cbt")
        elif prev.get("app_page") == "settings":
            sync_url_params(page="settings")
        else:
            sync_url_params(page="home")
    else:
        st.session_state.app_page = "home"
        sync_url_params(page="home")
    st.rerun()

def go_home_permanent():
    st.session_state.nav_history = []
    st.session_state.app_page = "home"
    sync_url_params(page="home")
    st.rerun()

# ==========================================================
# Pure-Python Code 128 Encoder & Decoder (for OMR)
# ==========================================================
CODE128_PATTERNS = [
    "212222","222122","222221","121223","121322","131222","122213","122312","132212","221213","221312","231212","112232","122132","122231","113222",
    "123122","123221","223211","221132","221231","213212","223112","312131","311222","321122","321221","312212","322112","322211","212123","212321",
    "232121","111323","131123","131321","112313","132113","132311","211313","231113","231311","112133","112331","132131","113123","113321","133121",
    "313121","211331","231131","213113","213311","213131","311123","311321","331121","312113","312311","332111","314111","221411","431111","111224",
    "111422","121124","121421","141122","141221","112214","112412","122114","122411","142112","142211","241211","221114","413111","241112","134111",
    "111242","121142","121241","114212","124112","124211","411212","421112","421211","212141","214121","412121","111143","111341","131141","114113",
    "114311","411113","411311","113141","114131","311141","411131","211412","211214","211232","2331112"
]
CODE128_INT_PATTERNS = [[int(d) for d in p] for p in CODE128_PATTERNS]

def encode_code128b_bars(payload):
    clean = "".join(ch if 32 <= ord(ch) <= 126 else " " for ch in str(payload))
    codes, cs = [104], 104
    for pos, ch in enumerate(clean, 1):
        val = ord(ch) - 32
        codes.append(val)
        cs += val * pos
    codes.extend([cs % 103, 106])
    widths = []
    for c in codes:
        widths.extend(CODE128_INT_PATTERNS[c])
    return widths

def _match_code128_symbol(six_runs):
    total = float(sum(six_runs))
    if total <= 0:
        return None, 999.0
    norm = [r / (total / 11.0) for r in six_runs]
    best_code, best_err = None, 999.0
    for idx in range(106):
        pat = CODE128_INT_PATTERNS[idx]
        if max(abs(norm[j] - pat[j]) for j in range(6)) > 0.52:
            continue
        err = sum((norm[j] - pat[j]) ** 2 for j in range(6))
        if err < best_err:
            best_err, best_code = err, idx
    return best_code, best_err

def _verify_code128_stop(seven_runs):
    total = float(sum(seven_runs))
    if total <= 0:
        return False
    norm = [r / (total / 13.0) for r in seven_runs]
    return max(abs(norm[j] - CODE128_INT_PATTERNS[106][j]) for j in range(7)) <= 0.55

def _codes_to_code128_text(codes):
    if not codes or len(codes) < 3 or codes[0] not in (103, 104, 105):
        return ""
    if ((codes[0] + sum(pos * val for pos, val in enumerate(codes[1:-1], 1))) % 103) != codes[-1]:
        return ""
    mode = "A" if codes[0] == 103 else ("B" if codes[0] == 104 else "C")
    chars, shift_next = [], False
    for val in codes[1:-1]:
        if mode == "C":
            if val == 100: mode = "B"
            elif val == 101: mode = "A"
            elif 0 <= val <= 99: chars.append(f"{val:02d}")
            continue
        active_mode = ("A" if mode == "B" else "B") if shift_next else mode
        shift_next = False
        if val == 98 and mode in ("A", "B"): shift_next = True
        elif val == 99: mode = "C"
        elif val == 100: mode = "B"
        elif val == 101: mode = "A"
        elif 0 <= val <= 95:
            chars.append(chr(val + 32) if (active_mode == "B" or val <= 63) else chr(val - 64))
    return "".join(chars).strip()

def _decode_1d_profile_code128(profile_1d):
    if profile_1d is None or len(profile_1d) < 30:
        return ""
    up = cv2.resize(profile_1d.reshape(-1, 1).astype(np.float32), (1, len(profile_1d) * 4), interpolation=cv2.INTER_CUBIC).flatten()
    p_min, p_max = float(np.min(up)), float(np.max(up))
    if p_max - p_min < 25.0:
        return ""
    otsu_t, _ = cv2.threshold(np.clip(up, 0, 255).astype(np.uint8).reshape(-1, 1), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    thresholds = [float(otsu_t), p_min + 0.45 * (p_max - p_min), p_min + 0.52 * (p_max - p_min), p_min + 0.38 * (p_max - p_min)]
    for direction in (up, up[::-1]):
        for th in thresholds:
            bits = (direction < th).astype(np.uint8)
            changes = np.where(np.diff(bits) != 0)[0] + 1
            starts, ends = np.concatenate(([0], changes)), np.concatenate((changes, [len(bits)]))
            runs, vals = (ends - starts).tolist(), bits[starts].tolist()
            if vals and vals[0] == 0:
                runs.pop(0); vals.pop(0)
            if vals and vals[-1] == 0:
                runs.pop(); vals.pop()
            if len(runs) < 25 or (len(runs) - 7) % 6 != 0 or not _verify_code128_stop(runs[-7:]):
                continue
            codes, valid = [], True
            for i in range((len(runs) - 7) // 6):
                cv_val, _ = _match_code128_symbol(runs[6 * i: 6 * i + 6])
                if cv_val is None:
                    valid = False
                    break
                codes.append(cv_val)
            if valid:
                decoded = _codes_to_code128_text(codes)
                if decoded:
                    return decoded
    return ""

# ==========================================================
# Enrollment Webhook, Base64 Photo Embed, ID Card, A4 Form & Register
# ==========================================================
def get_enrollment_webhook_config():
    try:
        return (
            str(st.secrets.get("ENROLLMENT_WEBHOOK_URL", "")).strip(),
            str(st.secrets.get("ENROLLMENT_WEBHOOK_TOKEN", "AD_SEC_2027")).strip()
        )
    except Exception:
        return "", "AD_SEC_2027"

def fetch_enrollment_records_from_webhook(timeout=25):
    url, token = get_enrollment_webhook_config()
    if not url:
        return None, "Secrets-ல் ENROLLMENT_WEBHOOK_URL அமைக்கப்படவில்லை."
    full_url = f"{url}{'&' if '?' in url else '?'}{urlencode({'token': token})}" if token else url
    try:
        with urllib.request.urlopen(urllib.request.Request(full_url, method="GET"), timeout=timeout) as resp:
            raw_text = resp.read().decode("utf-8", errors="replace").strip()
        data = json.loads(raw_text)
        if isinstance(data, dict):
            if data.get("ok") is False:
                return None, str(data.get("error") or "Unauthorized / Webhook error")
            if isinstance(data.get("records"), list):
                return pd.DataFrame(data["records"]), f"{len(data['records'])} மாணவர் பதிவுகள் Google Form-லிருந்து Sync செய்யப்பட்டன."
        elif isinstance(data, list):
            return pd.DataFrame(data), f"{len(data)} மாணவர் பதிவுகள் Sync செய்யப்பட்டன."
        return None, f"எதிர்பாராத Webhook பதில்: {raw_text[:180]}"
    except Exception as e:
        return None, f"Enrollment Sync பிழை: {type(e).__name__}: {e}"

def _detect_enrollment_date_series(df):
    for col in df.columns:
        cl = str(col).strip().lower()
        if any(ex in cl for ex in ("birth", "dob", "passing")):
            continue
        if any(k in cl for k in ("timestamp", "date", "submitted", "created", "enrolled")):
            parsed = pd.to_datetime(df[col], errors="coerce", dayfirst=True)
            if parsed.notna().any():
                return col, parsed.dt.date
    return None, None

def _extract_gdrive_file_id(url_str):
    s = str(url_str or "").strip()
    for pat in (r"[?&]id=([a-zA-Z0-9_-]{15,})", r"/file/d/([a-zA-Z0-9_-]{15,})", r"/d/([a-zA-Z0-9_-]{15,})"):
        m = re.search(pat, s)
        if m:
            return m.group(1)
    return ""

def _resolve_photo_src(raw_val):
    s = str(raw_val or "").strip()
    if not s:
        return ""
    if s.startswith("data:image/"):
        return s
    fid = _extract_gdrive_file_id(s)
    if fid:
        return f"https://drive.google.com/thumbnail?id={fid}&sz=w400"
    return s if s.startswith(("http://", "https://")) else ""

@st.cache_data(ttl=3600, show_spinner=False)
def _fetch_image_as_data_uri(url_str):
    s = str(url_str or "").strip()
    if not s:
        return ""
    if s.startswith("data:image/"):
        return s
    fid = _extract_gdrive_file_id(s)
    candidate_urls = (
        [
            f"https://drive.google.com/thumbnail?id={fid}&sz=w400",
            f"https://lh3.googleusercontent.com/d/{fid}=w400",
            f"https://drive.google.com/uc?export=view&id={fid}",
        ]
        if fid else [s]
    )
    for u in candidate_urls:
        try:
            req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=8) as resp:
                ctype = str(resp.headers.get("Content-Type", "")).split(";")[0].strip().lower()
                raw = resp.read()
                if raw and (ctype.startswith("image/") or raw[:3] == b"\xff\xd8\xff" or raw[:4] == b"\x89PNG"):
                    if not ctype.startswith("image/"):
                        ctype = "image/png" if raw[:4] == b"\x89PNG" else "image/jpeg"
                    return f"data:{ctype};base64,{base64.b64encode(raw).decode('ascii')}"
        except Exception:
            continue
    return _resolve_photo_src(s)

def _pick_field(row_dict, keywords, exclude=()):
    for k, v in row_dict.items():
        kl = str(k).strip().lower()
        if any(ex in kl for ex in exclude):
            continue
        if any(kw in kl for kw in keywords):
            val = str(v or "").strip()
            if val and val.lower() != "nan":
                return val
    return ""

def _clean_edu_val(val):
    s = str(val or "").strip()
    if s.lower() in ("", "nan", "nil", "n/a", "na", "none", "not applicable", "-"):
        return ""
    return s

def _pick_edu_details(row_dict, level_kws, exclude_kws=()):
    sel_val, yr_val, med_val = "", "", ""
    for k, v in row_dict.items():
        kl = str(k).strip().lower()
        if any(ex in kl for ex in exclude_kws):
            continue
        if any(lw in kl for lw in level_kws):
            val = _clean_edu_val(v)
            if not val:
                continue
            if any(yk in kl for yk in ("year", "passing", "yop", "passed")):
                if not yr_val:
                    yr_val = val
            elif any(mk in kl for mk in ("medium", "med", "lang")):
                if not med_val:
                    med_val = val
            else:
                if not sel_val:
                    sel_val = val
    return sel_val, yr_val, med_val

def _has_valid_passing_year(val):
    return bool(re.search(r"\b(19\d{2}|20\d{2})\b", str(val or "").strip()))

def _get_final_qualification(row_dict):
    levels = [
        ("SSLC", False, ["sslc", "iti", "10th", "10 th", "x std"], ()),
        ("HSC", False, ["hsc", "diploma", "12th", "12 th", "xii", "higher secondary"], ()),
        ("Graduate", True, ["graduate", "ug", "u.g", "b.a", "b.sc", "b.com"], ("post", "pg", "p.g")),
        ("Post Graduate", True, ["post graduate", "postgraduate", "pg", "p.g", "m.a", "m.sc", "m.com"], ()),
        ("Professional", True, ["professional", "b.e", "b.tech", "mbbs", "ph.d", "engineering"], ()),
    ]
    final_q = "-"
    for base_lbl, use_brackets, kws, ex_kws in levels:
        sel_val, yr_val, _ = _pick_edu_details(row_dict, kws, exclude_kws=ex_kws)
        if sel_val or _has_valid_passing_year(yr_val):
            if use_brackets:
                final_q = f"{base_lbl} ({sel_val})" if sel_val else base_lbl
            else:
                final_q = sel_val or base_lbl
    return final_q

def _calc_age_from_dob(dob_str):
    s = str(dob_str or "").strip()
    for fmt in ("%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d", "%m/%d/%Y", "%d.%m.%Y"):
        try:
            dt = datetime.strptime(s[:10], fmt)
            today = datetime.now()
            age = today.year - dt.year - ((today.month, today.day) < (dt.month, dt.day))
            if 10 <= age <= 90:
                return str(age)
        except Exception:
            continue
    return ""

def _esc(val):
    return str(val or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def _get_tn_logo_html():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    for path in (os.path.join(base_dir, "logo.png"), "logo.png"):
        if os.path.exists(path):
            try:
                with open(path, "rb") as lf:
                    b64_logo = base64.b64encode(lf.read()).decode("utf-8")
                return f'<img src="data:image/png;base64,{b64_logo}" alt="TN Govt Logo" style="width:62px;height:62px;object-fit:contain;flex-shrink:0;"/>'
            except Exception:
                pass
    return '<div class="emblem">தமிழ்நாடு<br>அரசு<br><span style="font-size:6.5px;">வாய்மையே வெல்லும்</span></div>'

def build_trendy_id_card_html(
    heading: str,
    reg_no: str,
    row_dict: dict,
    theme: str = "navy_classic",
    embed_images: bool = True,
    copies_per_page: int = 2,
) -> str:
    name = _pick_field(
        row_dict,
        ["full name", "candidate name", "student name", "name"],
        exclude=["father", "mother", "parent", "guardian", "course", "centre"]
    ) or "CANDIDATE"
    course = _pick_field(row_dict, ["course", "exam", "coaching", "batch"]) or "TNPSC / UPSC Coaching"
    mobile = _pick_field(
        row_dict,
        ["mobile", "phone", "whatsapp", "contact"],
        exclude=["parent", "guardian", "father", "mother"]
    ) or "-"
    address = _pick_field(
        row_dict,
        ["residential address", "permanent address", "communication address", "address"],
        exclude=["email", "e-mail", "mail"]
    ) or "-"
    raw_photo = row_dict.get("_photo_b64") or _pick_field(row_dict, ["photo", "passport", "picture", "image"], exclude=["sign"])
    photo_src = _fetch_image_as_data_uri(raw_photo) if embed_images else _resolve_photo_src(raw_photo)
    logo_html = _get_tn_logo_html()

    themes = {
        "navy_classic": ("#0b1f3a", "#0f294a", "#1b3b6f", "#eaf0f7"),
        "slate_navy": ("#0f172a", "#1e293b", "#334155", "#f1f5f9"),
        "ocean_navy": ("#0c3b5e", "#0f4c75", "#1b6ca8", "#e6f2fa"),
        "emerald_dark": ("#064e3b", "#065f46", "#047857", "#ecfdf5"),
    }
    dark, primary, accent, soft = themes.get(theme, themes["navy_classic"])
    photo_el = (
        f'<img src="{photo_src}" alt="Photo" style="width:100%;height:100%;object-fit:cover;display:block;"/>'
        if photo_src else
        '<div style="display:flex;align-items:center;justify-content:center;height:100%;font-size:14px;color:#475569;font-weight:700;">PHOTO</div>'
    )
    qr_payload = quote(f"STUDYDESK|{reg_no}|{name}|{mobile}|{course}")
    qr_raw_url = f"https://api.qrserver.com/v1/create-qr-code/?size=220x220&margin=4&data={qr_payload}"
    qr_src = _fetch_image_as_data_uri(qr_raw_url) if embed_images else qr_raw_url
    issued_date = datetime.now().strftime('%d-%m-%Y')

    def _build_single_card(copy_label: str = "") -> str:
        badge_html = f'<div class="copy-badge">{_esc(copy_label)}</div>' if copy_label else ""
        return f"""
      <div class="card">
        <div class="top">
          <div class="top-left">
            <div class="logo-wrap">{logo_html}</div>
          </div>
          <div class="top-text">
            <div class="org">{_esc(heading)}</div>
            <div class="sub-org">Study Circle Student ID Card</div>
          </div>
          <div class="top-right">{badge_html}</div>
        </div>
        <div class="body">
          <div class="avatar">{photo_el}</div>
          <div class="info">
            <div class="name">{_esc(name)}</div>
            <div class="meta">
              <b>Course:</b> {_esc(course)}<br>
              <b>Mobile:</b> {_esc(mobile)}<br>
              <b>Address:</b> {_esc(address)}
            </div>
          </div>
          <div class="qr-right">
            <div class="reg">ID: {_esc(reg_no)}</div>
            <img class="qr-img" src="{qr_src}" alt="QR Code"/>
            <div class="qr-valid">Valid for Study Circle<br><b>Issued:</b> {issued_date}</div>
          </div>
        </div>
        <div class="foot">
          <div class="sign-box">Signature of the Student</div>
          <div class="sign-box">Signature of D.E.O / A.D / D.D</div>
        </div>
      </div>"""

    if int(copies_per_page) >= 2:
        body_content = f"""
      <div class="a4-sheet">
        <div class="half-slot">{_build_single_card("STUDENT COPY")}</div>
        <div class="cut-line"></div>
        <div class="half-slot">{_build_single_card("OFFICE COPY")}</div>
      </div>"""
    else:
        body_content = f"""
      <div class="a4-sheet">
        <div class="half-slot">{_build_single_card("STUDENT COPY")}</div>
      </div>"""

    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
      @page {{ size: A4 portrait; margin: 8mm; }}
      * {{ -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; box-sizing: border-box; }}
      html, body {{ font-family: "Plus Jakarta Sans", "Nirmala UI", Arial, sans-serif; background: #eef2f6; margin: 0; padding: 0; }}
      .a4-sheet {{
        width: 194mm;
        height: 278mm;
        margin: 10px auto;
        background: #fff;
        box-shadow: 0 4px 16px rgba(15,41,74,.10);
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        page-break-after: always;
        break-after: page;
        overflow: hidden;
      }}
      .a4-sheet:last-child {{ page-break-after: auto; break-after: auto; }}
      .half-slot {{
        width: 100%;
        height: 136mm;
        display: flex;
        align-items: center;
        justify-content: center;
        padding: 3mm 4mm;
        overflow: hidden;
      }}
      .cut-line {{
        width: 100%;
        height: 0;
        border-top: 1.5px dashed #64748b;
        margin: 0;
      }}
      .card {{
        width: 100%;
        max-width: 178mm;
        margin: 0 auto;
        border-radius: 20px;
        overflow: hidden;
        background: #fff;
        box-shadow: 0 12px 28px rgba(15,41,74,.12);
        border: 1.6px solid #64748b;
        page-break-inside: avoid;
        break-inside: avoid;
      }}
      .top {{ background: linear-gradient(135deg, {dark} 0%, {primary} 55%, {accent} 100%); color: #fff; padding: 16px 20px; display: flex; align-items: center; gap: 12px; }}
      .top-left {{ width: 108px; flex-shrink: 0; display: flex; align-items: center; justify-content: flex-start; }}
      .logo-wrap {{ width: 72px; height: 72px; background: #fff; border-radius: 14px; padding: 5px; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }}
      .logo-wrap img {{ width: 62px !important; height: 62px !important; }}
      .top-text {{ flex: 1; text-align: center; min-width: 0; }}
      .top-right {{ width: 108px; flex-shrink: 0; display: flex; align-items: center; justify-content: flex-end; }}
      .copy-badge {{
        display: inline-block;
        background: rgba(255,255,255,0.22);
        border: 1.5px solid #fff;
        color: #fff;
        font-size: 9.5px;
        font-weight: 800;
        letter-spacing: 0.4px;
        padding: 5px 8px;
        border-radius: 999px;
        white-space: nowrap;
        text-align: center;
        text-transform: uppercase;
      }}
      .org {{ font-size: 17px; font-weight: 800; line-height: 1.3; color: #fff; }}
      .sub-org {{ font-size: 12.5px; font-weight: 700; letter-spacing: 0.6px; opacity: 1; color: #fff; margin-top: 4px; text-transform: uppercase; }}
      .body {{ padding: 18px 24px; display: flex; gap: 18px; align-items: center; }}
      .avatar {{ width: 128px; height: 158px; border-radius: 14px; overflow: hidden; border: 2.5px solid {primary}; background: {soft}; flex-shrink: 0; }}
      .info {{ flex: 1; min-width: 0; align-self: flex-start; padding-top: 4px; }}
      .name {{ font-size: 22px; font-weight: 900; color: #000000; margin: 0 0 8px 0; }}
      .meta {{ font-size: 15px; font-weight: 600; color: #000000; line-height: 1.55; word-wrap: break-word; }}
      .meta b {{ font-weight: 800; color: #000000; }}
      .qr-right {{ text-align: center; flex-shrink: 0; min-width: 170px; padding-left: 14px; border-left: 1.5px dashed #64748b; display: flex; flex-direction: column; align-items: center; justify-content: center; }}
      .reg {{ display: inline-block; background: {soft}; color: #000000; border: 1.5px solid {dark}; font-weight: 900; font-size: 16px; letter-spacing: 0.4px; padding: 4px 13px; border-radius: 999px; margin-bottom: 8px; white-space: nowrap; }}
      .qr-img {{ width: 112px; height: 112px; border-radius: 12px; border: 1.5px solid #64748b; padding: 4px; background: #fff; display: block; }}
      .qr-valid {{ font-size: 10.5px; font-weight: 600; color: #000000; line-height: 1.4; margin-top: 7px; text-align: center; white-space: nowrap; }}
      .qr-valid b {{ font-weight: 800; color: #000000; }}
      .foot {{ background: #f8fafc; border-top: 1.5px dashed #64748b; padding: 12px 24px; display: flex; justify-content: space-between; align-items: flex-end; gap: 16px; }}
      .sign-box {{ text-align: center; font-size: 13.5px; font-weight: 800; color: #000000; padding-top: 40px; min-width: 205px; }}
      @media print {{
        html, body {{ background: #fff !important; }}
        .a4-sheet {{ margin: 0 !important; box-shadow: none !important; }}
        .card {{ box-shadow: none !important; }}
      }}
    </style></head><body>
      {body_content}
    </body></html>"""

def build_printable_enrollment_form_html(heading, reg_no, row_dict, embed_images=True):
    course_name = _pick_field(row_dict, ["course", "exam", "coaching", "batch"])
    full_name = _pick_field(row_dict, ["full name", "candidate name", "student name", "name"], exclude=["father", "mother", "parent", "guardian", "course", "centre"])
    gender = _pick_field(row_dict, ["gender", "sex"])
    dob = _pick_field(row_dict, ["date of birth", "dob", "birth"])
    age = _pick_field(row_dict, ["age"]) or _calc_age_from_dob(dob)
    mobile = _pick_field(row_dict, ["mobile", "phone", "whatsapp", "contact"], exclude=["parent", "guardian", "father", "mother"])
    community = _pick_field(row_dict, ["community", "caste", "category"]).upper()
    email = _pick_field(row_dict, ["email", "e-mail", "mail"])
    address = _pick_field(row_dict, ["residential address", "permanent address", "communication address", "address"], exclude=["email", "e-mail", "mail"])
    district = _pick_field(row_dict, ["district"])
    pincode = _pick_field(row_dict, ["pin", "pincode", "postal"])
    aadhar = _pick_field(row_dict, ["aadhar", "aadhaar", "uid"])
    diff_abled = _pick_field(row_dict, ["differently abled", "disability", "pwd", "handicapped"])
    diff_type = _pick_field(row_dict, ["if yes", "disability type", "ortho"])
    parent_info = _pick_field(row_dict, ["parent", "guardian", "father", "mother"])
    prelims_reg = _pick_field(row_dict, ["prelims", "tier", "mains", "tnpsc reg", "exam reg"])
    medium = _pick_field(row_dict, ["medium of study", "exam medium", "medium"], exclude=["sslc", "hsc", "ug", "pg", "grad", "prof"])
    training_mode = _pick_field(row_dict, ["mode of training", "training mode", "mode"])

    # Google Sheet-ல் படிவம் சமர்ப்பிக்கப்பட்ட தேதி மட்டும் (DD/MM/YYYY)
    raw_ts = _pick_field(
        row_dict,
        ["timestamp", "submitted", "created", "enrolled", "date"],
        exclude=["birth", "dob", "passing"]
    )
    form_date = "-"
    if raw_ts:
        ts_val = pd.to_datetime(raw_ts, errors="coerce", dayfirst=True)
        if pd.notna(ts_val):
            try:
                if getattr(ts_val, "tzinfo", None) is not None:
                    ts_val = ts_val.tz_convert("Asia/Kolkata")
            except Exception:
                pass
            form_date = ts_val.strftime("%d/%m/%Y")
        else:
            form_date = str(raw_ts).strip().split()[0]

    enroll_no = str(reg_no or row_dict.get("Study_Circle_Reg_No") or "").strip() or "-"

    raw_photo = row_dict.get("_photo_b64") or _pick_field(row_dict, ["photo", "passport", "picture", "image"], exclude=["sign"])
    raw_sign = row_dict.get("_sign_b64") or _pick_field(row_dict, ["signature", "sign"])
    photo_src = _fetch_image_as_data_uri(raw_photo) if embed_images else _resolve_photo_src(raw_photo)
    sign_src = _fetch_image_as_data_uri(raw_sign) if embed_images else _resolve_photo_src(raw_sign)

    sslc_sel, sslc_yr, sslc_med = _pick_edu_details(row_dict, ["sslc", "iti", "10th", "10 th", "x std"])
    hsc_sel, hsc_yr, hsc_med = _pick_edu_details(row_dict, ["hsc", "diploma", "12th", "12 th", "xii", "higher secondary"])
    ug_sel, ug_yr, ug_med = _pick_edu_details(row_dict, ["graduate", "ug", "u.g", "b.a", "b.sc", "b.com"], exclude_kws=["post", "pg", "p.g"])
    pg_sel, pg_yr, pg_med = _pick_edu_details(row_dict, ["post graduate", "postgraduate", "pg", "p.g", "m.a", "m.sc", "m.com"])
    prof_sel, prof_yr, prof_med = _pick_edu_details(row_dict, ["professional", "b.e", "b.tech", "mbbs", "ph.d", "engineering"])

    sslc_lbl = sslc_sel or "SSLC / ITI"
    hsc_lbl = hsc_sel or "HSC / Diploma"
    ug_lbl = f"Graduate ({ug_sel})" if ug_sel else "Graduate"
    pg_lbl = f"Post Graduate ({pg_sel})" if pg_sel else "Post Graduate"
    prof_lbl = f"Professional ({prof_sel})" if prof_sel else "Professional"

    comm_html = "".join(
        f"<span style='margin-right:12px;'>{'&#9745;' if community == c else '&#9744;'} {c}</span>"
        for c in ["OC", "BC", "BCM", "MBC", "SC", "SCA", "ST"]
    )
    g_low = gender.lower()
    gender_html = " / ".join(
        f"<b style='border:1px solid #000;padding:1px 6px;border-radius:3px;'>{g}</b>"
        if (g_low and (g_low == g.lower() or g_low.startswith(g.lower()[0]))) else g
        for g in ["Male", "Female", "Transgender"]
    )
    photo_html = f'<img src="{photo_src}" alt="Photo" style="width:100%;height:100%;object-fit:cover;display:block;"/>' if photo_src else '<div style="font-size:11.5px;color:#334155;text-align:center;padding:8px;">Paste a recent<br>photograph</div>'
    sign_html = f'<img src="{sign_src}" alt="Signature" style="max-height:46px;max-width:170px;object-fit:contain;display:block;margin:0 auto 4px auto;"/>' if sign_src else '<div style="height:44px;"></div>'
    safe_heading = _esc(heading or "DISTRICT EMPLOYMENT AND CAREER GUIDANCE CENTRE, COIMBATORE")
    logo_html = _get_tn_logo_html()

    return f"""<!DOCTYPE html><html lang="ta"><head><meta charset="UTF-8"><title>Student Registration Form - {_esc(enroll_no)}</title>
<style>
  @page {{ size: A4 portrait; margin: 10mm; }}
  * {{ box-sizing: border-box; -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; }}
  body {{ font-family: "Nirmala UI", Arial, sans-serif; color: #000; margin: 0; padding: 8px; background: #fff; font-size: 13.5px; line-height: 1.55; }}
  .page {{ width: 100%; max-width: 190mm; min-height: 274mm; margin: auto; border: 1.8px solid #000; padding: 20px 24px 22px 24px; background: #fff; display: flex; flex-direction: column; justify-content: space-between; }}
  .content-body {{ flex: 1; display: flex; flex-direction: column; justify-content: space-between; }}
  .hdr {{ display: flex; align-items: center; justify-content: space-between; gap: 10px; border-bottom: 1.8px solid #000; padding-bottom: 10px; margin-bottom: 12px; }}
  .hdr-left {{ width: 72px; flex-shrink: 0; display: flex; align-items: center; justify-content: flex-start; }}
  .emblem {{ width: 62px; height: 62px; border: 1.5px solid #000; border-radius: 50%; display: flex; flex-direction: column; align-items: center; justify-content: center; font-size: 7.5px; font-weight: 700; text-align: center; flex-shrink: 0; }}
  .hdr-txt {{ flex: 1; text-align: center; min-width: 0; }}
  .hdr-txt .t1 {{ font-size: 13.5px; font-weight: 800; letter-spacing: .2px; line-height: 1.3; }}
  .hdr-txt .t2 {{ font-size: 12px; font-weight: 800; margin-top: 3px; line-height: 1.3; }}
  .hdr-right {{ width: 130px; flex-shrink: 0; display: flex; justify-content: flex-end; }}
  .meta-box {{ width: 128px; border: 1.5px solid #000; border-radius: 4px; overflow: hidden; text-align: center; background: #fff; }}
  .meta-row {{ padding: 3px 5px; line-height: 1.25; }}
  .meta-row + .meta-row {{ border-top: 1.2px solid #000; }}
  .meta-lbl {{ font-size: 8.5px; font-weight: 800; letter-spacing: .3px; color: #000; }}
  .meta-val {{ font-size: 11.5px; font-weight: 800; color: #000; white-space: nowrap; }}
  .top-grid {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 16px; }}
  .top-left {{ flex: 1; }}
  .photo-box {{ width: 122px; height: 150px; border: 1.5px solid #000; display: flex; align-items: center; justify-content: center; overflow: hidden; flex-shrink: 0; background: #fafafa; }}
  .row {{ margin-bottom: 9px; }}
  .lbl {{ font-weight: 700; }}
  .val {{ border-bottom: 1px dotted #333; padding: 0 6px; display: inline-block; min-width: 140px; }}
  table.edu {{ width: 100%; border-collapse: collapse; margin: 8px 0 12px 0; font-size: 13px; }}
  table.edu th, table.edu td {{ border: 1px solid #000; padding: 8px 9px; text-align: left; }}
  table.edu th {{ background: #f1f5f9; font-weight: 700; text-align: center; }}
  .office-box {{ border-top: 1.8px solid #000; margin-top: 16px; padding-top: 14px; }}
  .sign-row {{ display: flex; justify-content: space-between; align-items: flex-end; margin-top: 46px; }}
  .sign-col {{ text-align: center; min-width: 210px; }}
  @media print {{ body {{ padding: 0; margin: 0; }} .page {{ min-height: 275mm; max-width: 100%; }} }}
</style>
</head><body><div class="page">
<div>
  <div class="hdr">
    <div class="hdr-left">{logo_html}</div>
    <div class="hdr-txt">
      <div class="t1">DEPARTMENT OF EMPLOYMENT AND TRAINING</div>
      <div class="t2">{safe_heading}</div>
    </div>
    <div class="hdr-right">
      <div class="meta-box">
        <div class="meta-row">
          <div class="meta-lbl">ENROLLMENT NO.</div>
          <div class="meta-val">{_esc(enroll_no)}</div>
        </div>
        <div class="meta-row">
          <div class="meta-lbl">FORM DATE</div>
          <div class="meta-val">{_esc(form_date)}</div>
        </div>
      </div>
    </div>
  </div>
  <div class="row" style="text-align:center;margin-bottom:14px;"><span class="lbl">Course Name:</span> <span class="val" style="min-width:280px;">{_esc(course_name)}</span></div>
</div>
<div class="content-body">
  <div class="top-grid"><div class="top-left">
  <div class="row"><span class="lbl">1) Full Name:</span> <span class="val" style="min-width:300px;">{_esc(full_name)}</span></div>
  <div class="row"><span class="lbl">2) Gender:</span> {gender_html}</div>
  <div class="row"><span class="lbl">3) Date of Birth:</span> <span class="val" style="min-width:130px;">{_esc(dob)}</span> &nbsp;&nbsp;<span class="lbl">Age:</span> <span class="val" style="min-width:60px;">{_esc(age)}</span></div>
  <div class="row"><span class="lbl">4) Mobile Number:</span> <span class="val" style="min-width:220px;">{_esc(mobile)}</span></div>
  <div class="row"><span class="lbl">5) Community:</span> {comm_html}</div>
  <div class="row"><span class="lbl">6) Email Id:</span> <span class="val" style="min-width:280px;">{_esc(email)}</span></div>
  </div><div class="photo-box">{photo_html}</div></div>
  <div class="row"><span class="lbl">7) Address:</span> <span class="val" style="min-width:540px;">{_esc(address)}</span></div>
  <div class="row"><span class="lbl">8) District:</span> <span class="val" style="min-width:220px;">{_esc(district)}</span> &nbsp;&nbsp;<span class="lbl">Pin code:</span> <span class="val" style="min-width:120px;">{_esc(pincode)}</span></div>
  <div class="row"><span class="lbl">9) Aadhar Number:</span> <span class="val" style="min-width:240px;">{_esc(aadhar)}</span></div>
  <div class="row"><span class="lbl">10) Are you Differently Abled:</span> <span class="val" style="min-width:90px;">{_esc(diff_abled or 'Yes / No')}</span> &nbsp;&nbsp;<span class="lbl">If yes (Ortho / VH / HI):</span> <span class="val" style="min-width:150px;">{_esc(diff_type)}</span></div>
  <div class="row"><span class="lbl">11) Parent / Guardian Name &amp; Mobile Number:</span> <span class="val" style="min-width:340px;">{_esc(parent_info)}</span></div>
  <div class="row" style="margin-bottom:4px;"><span class="lbl">12) Educational Details:</span></div>
  <table class="edu"><thead><tr><th style="width:8%;">S.No</th><th style="width:46%;">Qualification</th><th style="width:23%;">Year of Passing</th><th style="width:23%;">Medium</th></tr></thead><tbody>
  <tr><td style="text-align:center;">1</td><td>{_esc(sslc_lbl)}</td><td>{_esc(sslc_yr)}</td><td>{_esc(sslc_med)}</td></tr>
  <tr><td style="text-align:center;">2</td><td>{_esc(hsc_lbl)}</td><td>{_esc(hsc_yr)}</td><td>{_esc(hsc_med)}</td></tr>
  <tr><td style="text-align:center;">3</td><td>{_esc(ug_lbl)}</td><td>{_esc(ug_yr)}</td><td>{_esc(ug_med)}</td></tr>
  <tr><td style="text-align:center;">4</td><td>{_esc(pg_lbl)}</td><td>{_esc(pg_yr)}</td><td>{_esc(pg_med)}</td></tr>
  <tr><td style="text-align:center;">5</td><td>{_esc(prof_lbl)}</td><td>{_esc(prof_yr)}</td><td>{_esc(prof_med)}</td></tr>
  </tbody></table>
  <div class="row"><span class="lbl">13) Prelims / Tier 1 / Tier 2 / Mains Registration Number:</span> <span class="val" style="min-width:240px;">{_esc(prelims_reg)}</span></div>
  <div class="row"><span class="lbl">14) Medium:</span> <span class="val" style="min-width:150px;">{_esc(medium or 'Tamil / English')}</span> &nbsp;&nbsp;<span class="lbl">15) Mode of Training:</span> <span class="val" style="min-width:150px;">{_esc(training_mode or 'Offline / Online')}</span></div>
</div>
<div class="office-box">
  <div class="row"><span class="lbl">OFFICE USE:</span></div>
  <div class="row"><span class="lbl">Study Circle Registration Number:</span> <strong style="font-size:16px;letter-spacing:.5px;">{_esc(enroll_no)}</strong></div>
  <div class="sign-row"><div class="sign-col"><div style="height:44px;"></div><strong>Signature of D.E.O / A.D / D.D</strong></div>
  <div class="sign-col">{sign_html}<strong>Signature of the Candidate</strong></div></div>
</div>
</div></body></html>"""

def build_enrollment_register_html(heading: str, df_rows: pd.DataFrame, embed_images: bool = True) -> str:
    rows_html = []
    for _, r in df_rows.iterrows():
        rd = r.to_dict()
        reg_no = str(rd.get("Study_Circle_Reg_No", "")).strip()
        full_name = _pick_field(rd, ["full name", "candidate name", "student name", "name"], exclude=["father", "mother", "parent", "guardian", "course", "centre"]) or "-"
        address = _pick_field(rd, ["residential address", "permanent address", "communication address", "address"], exclude=["email", "e-mail", "mail"])
        district = _pick_field(rd, ["district"])
        pincode = _pick_field(rd, ["pin", "pincode", "postal"])
        addr_parts = [p for p in (address, district, pincode) if p]
        addr_str = ", ".join(addr_parts) if addr_parts else "-"
        mobile = _pick_field(rd, ["mobile", "phone", "whatsapp", "contact"], exclude=["parent", "guardian", "father", "mother"]) or "-"
        community = _pick_field(rd, ["community", "caste", "category"]).upper() or "-"
        qual = _get_final_qualification(rd)
        course = _pick_field(rd, ["course", "exam", "coaching", "batch"]) or "-"
        raw_photo = rd.get("_photo_b64") or _pick_field(rd, ["photo", "passport", "picture", "image"], exclude=["sign"])
        photo_src = _fetch_image_as_data_uri(raw_photo) if embed_images else _resolve_photo_src(raw_photo)
        photo_cell = (
            f'<img src="{photo_src}" alt="Photo" class="reg-photo"/>'
            if photo_src else '<div class="reg-photo-empty">No Photo</div>'
        )
        rows_html.append(
            f"<tr>"
            f"<td class='col-reg'><b>{_esc(reg_no)}</b></td>"
            f"<td class='col-name'><div class='cname'>{_esc(full_name)}</div><div class='addr'>{_esc(addr_str)}</div></td>"
            f"<td class='col-mob'>{_esc(mobile)}</td>"
            f"<td class='col-comm'>{_esc(community)}</td>"
            f"<td class='col-qual'>{_esc(qual)}</td>"
            f"<td class='col-course'>{_esc(course)}</td>"
            f"<td class='col-photo'>{photo_cell}</td>"
            f"</tr>"
        )

    # ஒரு பக்கத்திற்குச் சரியாக 5 மாணவர்கள் (5 rows per page)
    pages_html = []
    for i in range(0, len(rows_html), 5):
        chunk = "".join(rows_html[i:i + 5])
        pages_html.append(f"""
  <div class="reg-page">
    <table>
      <thead>
        <tr>
          <th class="col-reg">Enrollment No</th>
          <th class="col-name">Full Name &amp; Address</th>
          <th class="col-mob">Mobile Number</th>
          <th class="col-comm">Community</th>
          <th class="col-qual">Qualification</th>
          <th class="col-course">Course Name</th>
          <th class="col-photo">Photo</th>
        </tr>
      </thead>
      <tbody>
        {chunk}
      </tbody>
    </table>
  </div>""")

    return f"""<!DOCTYPE html><html lang="ta"><head><meta charset="UTF-8"><title>Student Enrollment Register</title>
<style>
  @page {{ size: A4 landscape; margin: 10mm; }}
  * {{ box-sizing: border-box; -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; }}
  body {{ font-family: "Plus Jakarta Sans", "Nirmala UI", Arial, sans-serif; color: #0f172a; margin: 0; padding: 6px; background: #fff; font-size: 14px; }}
  .reg-page {{ page-break-after: always; break-after: page; margin-bottom: 16px; }}
  .reg-page:last-child {{ page-break-after: auto; break-after: auto; margin-bottom: 0; }}
  table {{ width: 100%; border-collapse: collapse; table-layout: fixed; }}
  th, td {{ border: 1.2px solid #334155; padding: 8px 10px; vertical-align: middle; word-wrap: break-word; }}
  th {{ background: #0f294a; color: #ffffff; font-weight: 700; text-align: center; font-size: 14px; height: 12mm; }}
  tbody tr {{ height: 34mm; page-break-inside: avoid; break-inside: avoid; }}
  .col-reg {{ width: 13%; text-align: center; font-size: 14px; }}
  .col-name {{ width: 29%; text-align: left; }}
  .col-name .cname {{ font-size: 15px; font-weight: 800; color: #0f172a; }}
  .col-name .addr {{ font-size: 13px; color: #334155; margin-top: 4px; line-height: 1.4; }}
  .col-mob {{ width: 13%; text-align: center; font-size: 14px; font-weight: 600; }}
  .col-comm {{ width: 9%; text-align: center; font-size: 14px; font-weight: 700; }}
  .col-qual {{ width: 11%; text-align: center; font-size: 14px; font-weight: 700; }}
  .col-course {{ width: 14%; text-align: center; font-size: 13.5px; }}
  .col-photo {{ width: 11%; text-align: center; padding: 4px; }}
  .reg-photo {{ width: 76px; height: 92px; object-fit: cover; border: 1px solid #64748b; border-radius: 4px; display: block; margin: auto; }}
  .reg-photo-empty {{ width: 76px; height: 92px; border: 1px dashed #94a3b8; border-radius: 4px; display: flex; align-items: center; justify-content: center; margin: auto; font-size: 11px; color: #64748b; }}
  @media print {{
    body {{ padding: 0; }}
    .reg-page {{ margin-bottom: 0; }}
  }}
</style></head><body>
  {"".join(pages_html)}
</body></html>"""
# ==========================================================
# Google Drive Full Auto-Backup & Auto-Restore + Gemini OCR
# (With Cloud-First Merge Overwrite Protection)
# ==========================================================
def get_gdrive_webhook_config():
    try:
        webhook_url = str(st.secrets.get("GDRIVE_WEBHOOK_URL", "")).strip()
        folder_id = str(st.secrets.get("DRIVE_FOLDER_ID", "")).strip()
        if not webhook_url: return "", "", "Secrets-ல் GDRIVE_WEBHOOK_URL காணப்படவில்லை."
        if not folder_id: return "", "", "Secrets-ல் DRIVE_FOLDER_ID காணப்படவில்லை."
        return webhook_url, folder_id, ""
    except Exception as e:
        return "", "", f"{type(e).__name__}: {e}"

def post_payload_to_gdrive_webhook(payload_dict, timeout=20, webhook_url=None, folder_id=None):
    if webhook_url is None or folder_id is None:
        webhook_url, folder_id, cfg_err = get_gdrive_webhook_config()
    else:
        cfg_err = ""
    if not webhook_url or not folder_id:
        return False, cfg_err or "Webhook not configured"
    body = dict(payload_dict)
    body["folder_id"] = folder_id
    try:
        req = urllib.request.Request(
            webhook_url,
            data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
            headers={"Content-Type": "application/json; charset=utf-8"},
            method="POST"
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            resp_text = resp.read().decode("utf-8", errors="replace").strip()
        if not resp_text: return True, "Synced"
        try:
            parsed = json.loads(resp_text)
            if isinstance(parsed, dict) and parsed.get("ok") is False:
                return False, str(parsed.get("error") or "Apps Script returned ok=false")
            return True, "Synced"
        except Exception:
            return (False, resp_text[:300]) if ("error" in resp_text.lower() or "exception" in resp_text.lower()) else (True, "Synced")
    except Exception as e:
        return False, f"{type(e).__name__}: {e}"

def sync_file_to_gdrive(filename, content_str, timeout=15, webhook_url=None, folder_id=None):
    if not filename or content_str is None:
        return False, "Empty file"
    return post_payload_to_gdrive_webhook(
        {"file_name": filename, "file_content": str(content_str)},
        timeout=timeout,
        webhook_url=webhook_url,
        folder_id=folder_id
    )

def restore_file_from_gdrive(filename, dest_path, timeout=20):
    webhook_url, folder_id, cfg_err = get_gdrive_webhook_config()
    if not webhook_url or not folder_id:
        return False, cfg_err or "Webhook not configured"
    get_url = f"{webhook_url}{'&' if '?' in webhook_url else '?'}{urlencode({'action': 'get_file', 'folder_id': folder_id, 'filename': filename})}"
    try:
        with urllib.request.urlopen(urllib.request.Request(get_url, method="GET"), timeout=timeout) as resp:
            parsed = json.loads(resp.read().decode("utf-8", errors="replace").strip())
        if isinstance(parsed, dict) and parsed.get("ok") and isinstance(parsed.get("content"), str) and parsed["content"].strip():
            os.makedirs(os.path.dirname(dest_path) or ".", exist_ok=True)
            with get_bg_scan_store()["file_lock"]:
                with open(dest_path, "w", encoding="utf-8") as f:
                    f.write(parsed["content"])
            return True, f"{filename} Restore செய்யப்பட்டது."
        return False, str(parsed.get("error") if isinstance(parsed, dict) else "File not found")
    except Exception as e:
        return False, f"{type(e).__name__}: {e}"

def fetch_remote_tests_index_list(timeout=15):
    webhook_url, folder_id, _ = get_gdrive_webhook_config()
    if not webhook_url or not folder_id:
        return None
    restore_url = f"{webhook_url}{'&' if '?' in webhook_url else '?'}{urlencode({'action': 'restore_index', 'folder_id': folder_id})}"
    try:
        with urllib.request.urlopen(urllib.request.Request(restore_url, method="GET"), timeout=timeout) as resp:
            parsed = json.loads(resp.read().decode("utf-8", errors="replace").strip())
        if isinstance(parsed, dict) and parsed.get("ok") and isinstance(parsed.get("tests"), list):
            return [t for t in parsed["tests"] if isinstance(t, dict) and t.get("id")]
    except Exception:
        pass
    return None

def restore_tests_index_from_gdrive(timeout=20):
    webhook_url, folder_id, cfg_err = get_gdrive_webhook_config()
    if not webhook_url or not folder_id:
        return False, cfg_err or "Webhook not configured"
    remote_tests = fetch_remote_tests_index_list(timeout=timeout)
    if not remote_tests:
        return False, "Google Drive-ல் சேமிக்கப்பட்ட Test பட்டியல் எதுவும் இல்லை."
    lock = get_bg_scan_store()["file_lock"]
    with lock:
        local_tests = []
        if os.path.exists(TESTS_INDEX_FILE):
            try:
                with open(TESTS_INDEX_FILE, "r", encoding="utf-8") as f:
                    lt = json.load(f)
                if isinstance(lt, list):
                    local_tests = lt
            except Exception:
                local_tests = []
        merged = {t["id"]: t for t in remote_tests}
        for t in local_tests:
            if isinstance(t, dict) and t.get("id"):
                merged[t["id"]] = t
        final_list = list(merged.values())
        for t in final_list:
            os.makedirs(os.path.join(TESTS_ROOT, t["id"]), exist_ok=True)
        with open(TESTS_INDEX_FILE, "w", encoding="utf-8") as f:
            json.dump(final_list, f, indent=2, ensure_ascii=False)
    return True, f"Google Drive-லிருந்து {len(final_list)} Test(s) Restore செய்யப்பட்டன."

def sync_test_to_gdrive(test_id, test_name, exam_date, records, webhook_url=None, folder_id=None, allow_empty_history=False, include_extra_files=False, test_dir=""):
    if webhook_url is None or folder_id is None:
        webhook_url, folder_id, cfg_err = get_gdrive_webhook_config()
    else:
        cfg_err = ""
    if not webhook_url or not folder_id:
        return False, cfg_err or "Webhook not configured"
    lock = get_bg_scan_store()["file_lock"]
    with lock:
        index_str = open(TESTS_INDEX_FILE, "r", encoding="utf-8").read() if os.path.exists(TESTS_INDEX_FILE) else ""
    hist_str = json.dumps(records, indent=2, ensure_ascii=False)
    csv_str = ""
    safe_name = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in test_name)
    if records:
        df_exp = pd.DataFrame(records)
        if exam_date: df_exp["Exam Date"] = exam_date
        df_exp = df_exp.sort_values(by=["Total Marks", "Correct"], ascending=[False, False]).reset_index(drop=True)
        df_exp.insert(0, "Rank", df_exp.index + 1)
        cols = ["Rank", "Reg No", "Candidate Name", *(["Exam Date"] if exam_date else []), "Mobile No", "Date of Birth", "Gender", "Community", "PSTM", "Total Questions", "Correct", "Invalid / Grace", "Wrong", "Double Shaded", "Total Incorrect", "Option E", "Unanswered", "Total Marks", "Scanned Time"]
        csv_str = df_exp[[c for c in cols if c in df_exp.columns]].to_csv(index=False)

    payload = {
        "index_json": index_str,
        "allow_empty_index": False,
        "history_filename": f"backup_{test_id}_history.json",
        "history_json": hist_str,
        "allow_empty_history": bool(allow_empty_history),
        "csv_filename": f"{safe_name}_Results.csv",
        "csv_text": csv_str,
    }
    if include_extra_files and test_dir:
        extra_files = []
        for local_name, remote_name in (
            ("answer_key.csv", f"backup_{test_id}_answer_key.csv"),
            ("candidates.csv", f"backup_{test_id}_candidates.csv"),
            ("layout.json", f"backup_{test_id}_layout.json"),
        ):
            fp = os.path.join(test_dir, local_name)
            if os.path.exists(fp):
                try:
                    with open(fp, "r", encoding="utf-8", errors="replace") as ef:
                        extra_files.append({"name": remote_name, "content": ef.read()})
                except Exception:
                    pass
        if extra_files:
            payload["files"] = extra_files

    return post_payload_to_gdrive_webhook(payload, webhook_url=webhook_url, folder_id=folder_id)

def restore_test_from_gdrive(test_id, history_file, timeout=20):
    webhook_url, folder_id, cfg_err = get_gdrive_webhook_config()
    if not webhook_url or not folder_id: return False, cfg_err or "Webhook not configured"
    restore_url = f"{webhook_url}{'&' if '?' in webhook_url else '?'}{urlencode({'action': 'restore', 'folder_id': folder_id, 'filename': f'backup_{test_id}_history.json'})}"
    try:
        with urllib.request.urlopen(urllib.request.Request(restore_url, method="GET"), timeout=timeout) as resp:
            parsed = json.loads(resp.read().decode("utf-8", errors="replace").strip())
        if isinstance(parsed, dict) and parsed.get("ok") and isinstance(parsed.get("records"), list):
            with get_bg_scan_store()["file_lock"]:
                with open(history_file, "w", encoding="utf-8") as f:
                    json.dump(parsed["records"], f, indent=2, ensure_ascii=False)
            return True, f"Google Drive-லிருந்து {len(parsed['records'])} பதிவுகள் Restore செய்யப்பட்டன."
        return False, str(parsed.get("error") if isinstance(parsed, dict) else "Backup கோப்பு காணப்படவில்லை.")
    except Exception as e:
        return False, f"Restore பிழை: {type(e).__name__}: {e}"

def restore_full_test_from_gdrive(test_id, history_file, key_file, cand_file, layout_file, force=False):
    restored_parts = []
    if force or not load_history(history_file):
        ok_h, msg_h = restore_test_from_gdrive(test_id, history_file)
        if ok_h:
            restored_parts.append(msg_h)
    for remote_name, dest_path, lbl in (
        (f"backup_{test_id}_answer_key.csv", key_file, "Answer Key"),
        (f"backup_{test_id}_candidates.csv", cand_file, "Candidates"),
        (f"backup_{test_id}_layout.json", layout_file, "OMR Layout"),
    ):
        if force or not os.path.exists(dest_path):
            ok_f, _ = restore_file_from_gdrive(remote_name, dest_path)
            if ok_f:
                restored_parts.append(lbl)
    if restored_parts:
        return True, "Google Drive-லிருந்து Restore ஆனவை: " + ", ".join(restored_parts)
    return False, "Google Drive-ல் Restore செய்ய புதிய Backup கோப்புகள் இல்லை."

def get_gemini_api_key():
    try: return str(st.secrets.get("GEMINI_API_KEY", "")).strip()
    except Exception: return ""

def _call_gemini_generate(api_key, model_name, payload, timeout=18, use_header=True):
    base_url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent"
    headers = {"Content-Type": "application/json"}
    if use_header:
        url = base_url
        headers["x-goog-api-key"] = api_key
    else:
        url = f"{base_url}?key={quote(api_key)}"
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return True, resp.read().decode("utf-8", errors="replace"), 200
    except urllib.error.HTTPError as he:
        err_body = he.read().decode("utf-8", errors="replace")
        return False, err_body[:400], he.code
    except Exception as e:
        return False, f"{type(e).__name__}: {e}", 0

def _list_available_gemini_flash_models(api_key, timeout=12):
    models = []
    for use_header in (True, False):
        url = "https://generativelanguage.googleapis.com/v1beta/models"
        headers = {}
        if use_header:
            headers["x-goog-api-key"] = api_key
        else:
            url = f"{url}?key={quote(api_key)}"
        try:
            req = urllib.request.Request(url, headers=headers, method="GET")
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.loads(resp.read().decode("utf-8", errors="replace"))
            for m in data.get("models") or []:
                methods = m.get("supportedGenerationMethods") or []
                name = str(m.get("name") or "").replace("models/", "").strip()
                if "generateContent" in methods and "flash" in name.lower():
                    models.append(name)
            if models:
                break
        except Exception:
            continue
    return models

def _get_candidate_gemini_models():
    return ["gemini-3.5-flash-lite", "gemini-3.5-flash", "gemini-2.5-flash"]

def test_gemini_api_key(api_key=None):
    key = (api_key if api_key is not None else get_gemini_api_key()).strip()
    if not key:
        return False, "Secrets-ல் GEMINI_API_KEY காலியாக உள்ளது."
    models_to_try = list(_get_candidate_gemini_models())
    payload = {
        "contents": [{"parts": [{"text": "Reply with OK"}]}],
        "generationConfig": {"temperature": 0, "maxOutputTokens": 64},
    }
    last_err = ""
    tried = set()
    for phase in range(2):
        for model_name in list(models_to_try):
            if model_name in tried:
                continue
            tried.add(model_name)
            ok, body, code = _call_gemini_generate(key, model_name, payload, timeout=15, use_header=True)
            if ok:
                return True, f"Gemini API Key சரியாக வேலை செய்கிறது! ({model_name}, header)"
            ok2, body2, code2 = _call_gemini_generate(key, model_name, payload, timeout=15, use_header=False)
            if ok2:
                return True, f"Gemini API Key சரியாக வேலை செய்கிறது! ({model_name}, query param)"
            last_err = f"{model_name} → HTTP {code}/{code2}: {body2 or body}"
        if phase == 0:
            for m in _list_available_gemini_flash_models(key):
                if m not in tried:
                    models_to_try.append(m)
    return False, last_err

def recognize_handwritten_name_with_gemini(name_strip_img, timeout=18, api_key=None):
    api_key = (api_key if api_key is not None else get_gemini_api_key()).strip()
    if not api_key or name_strip_img is None or name_strip_img.size == 0:
        return ""
    h, w = name_strip_img.shape[:2]
    crop = name_strip_img[int(h * 0.24):h, 0:w]
    ok_enc, enc_buf = cv2.imencode(".jpg", crop if crop.size > 0 else name_strip_img, [int(cv2.IMWRITE_JPEG_QUALITY), 92])
    if not ok_enc:
        return ""
    b64_img = base64.b64encode(enc_buf.tobytes()).decode("utf-8")
    prompt_txt = (
        "Read ONLY the handwritten candidate name written on the dotted lines in this OMR box image. "
        "Ignore printed text like 'CANDIDATE NAME', 'Spot ID', 'Reg No', or 'Name (in CAPITAL letters)'. "
        "Return ONLY the handwritten name in UPPERCASE (or exact Tamil script), with no extra words. "
        "If no handwritten name is present, return an empty string."
    )
    payload = {
        "contents": [{"parts": [
            {"text": prompt_txt},
            {"inline_data": {"mime_type": "image/jpeg", "data": b64_img}},
        ]}],
        "generationConfig": {"temperature": 0.1, "maxOutputTokens": 256},
    }
    models_to_try = list(_get_candidate_gemini_models())
    tried = set()
    for phase in range(2):
        for model_name in list(models_to_try):
            if model_name in tried:
                continue
            tried.add(model_name)
            ok, raw_text, code = _call_gemini_generate(api_key, model_name, payload, timeout=timeout, use_header=True)
            if not ok and code in (400, 401, 403):
                ok, raw_text, code = _call_gemini_generate(api_key, model_name, payload, timeout=timeout, use_header=False)
            if not ok:
                continue
            try:
                data = json.loads(raw_text)
                cands = data.get("candidates") or []
                if cands:
                    txt = "".join(str(p.get("text", "")) for p in ((cands[0].get("content") or {}).get("parts") or [])).strip().strip('"').strip("'").strip()
                    txt = re.sub(r"\s+", " ", txt)
                    if txt and txt.upper() not in ("NONE", "N/A", "BLANK", "EMPTY", "NULL", "CANDIDATE NAME"):
                        return (txt.upper() if txt.isascii() else txt)[:60]
            except Exception:
                continue
        if phase == 0:
            for m in _list_available_gemini_flash_models(key):
                if m not in tried:
                    models_to_try.append(m)
    return ""

# ==========================================================
# Persistent App Settings (ON/OFF Toggles & Global Defaults)
# ==========================================================
DEFAULT_APP_SETTINGS = {
    "enable_gemini_ocr": True,
    "enable_gdrive_backup": True,
    "enable_enrollment_autosync": True,
    "default_centre_title": "District Employment and Career Guidance Centre, Coimbatore - 29",
    "default_enr_heading": "DISTRICT EMPLOYMENT AND CAREER GUIDANCE CENTRE, COIMBATORE",
    "default_marks_per_q": 1.5,
    "default_sensitivity": 0.45,
    "default_onspot_count": 1,
}

def load_app_settings():
    cfg = dict(DEFAULT_APP_SETTINGS)
    lock = get_bg_scan_store()["file_lock"]
    with lock:
        if os.path.exists(APP_SETTINGS_FILE):
            try:
                with open(APP_SETTINGS_FILE, "r", encoding="utf-8") as f:
                    saved = json.load(f)
                if isinstance(saved, dict):
                    cfg.update(saved)
            except Exception:
                pass
    return cfg

def save_app_settings(new_cfg, sync_cloud=True):
    merged = dict(DEFAULT_APP_SETTINGS)
    if isinstance(new_cfg, dict):
        merged.update(new_cfg)
    raw_str = json.dumps(merged, indent=2, ensure_ascii=False)
    lock = get_bg_scan_store()["file_lock"]
    with lock:
        with open(APP_SETTINGS_FILE, "w", encoding="utf-8") as f:
            f.write(raw_str)
    if sync_cloud and merged.get("enable_gdrive_backup", True):
        try:
            wh_u, wh_f, _ = get_gdrive_webhook_config()
            if wh_u and wh_f:
                sync_file_to_gdrive("backup_app_settings.json", raw_str, timeout=12, webhook_url=wh_u, folder_id=wh_f)
        except Exception:
            pass
    return merged

def is_gemini_ocr_enabled():
    return bool(load_app_settings().get("enable_gemini_ocr", True))

def is_gdrive_backup_enabled():
    return bool(load_app_settings().get("enable_gdrive_backup", True))

def is_enrollment_autosync_enabled():
    return bool(load_app_settings().get("enable_enrollment_autosync", True))

def mask_secret_preview(val):
    s = str(val or "").strip()
    if not s:
        return "Not configured"
    if len(s) <= 8:
        return s[:2] + "•" * max(2, len(s) - 2)
    return f"{s[:5]}••••••{s[-3:]}"

def test_gdrive_connection(timeout=15):
    webhook_url, folder_id, cfg_err = get_gdrive_webhook_config()
    if not webhook_url or not folder_id:
        return False, cfg_err or "Secrets-ல் GDRIVE_WEBHOOK_URL / DRIVE_FOLDER_ID அமைக்கப்படவில்லை."
    test_url = f"{webhook_url}{'&' if '?' in webhook_url else '?'}{urlencode({'action': 'restore_index', 'folder_id': folder_id})}"
    try:
        with urllib.request.urlopen(urllib.request.Request(test_url, method="GET"), timeout=timeout) as resp:
            raw_text = resp.read().decode("utf-8", errors="replace").strip()
        parsed = json.loads(raw_text)
        if isinstance(parsed, dict) and parsed.get("ok"):
            cnt = len(parsed.get("tests") or [])
            return True, f"Google Drive Backup இணைப்பு சரியாக வேலை செய்கிறது! (Drive-ல் {cnt} Test(s) உள்ளன)"
        if isinstance(parsed, dict) and parsed.get("error"):
            err_s = str(parsed.get("error"))
            if "not found" in err_s.lower() or "no" in err_s.lower():
                return True, "Google Drive Webhook இணைப்பு சரியாக வேலை செய்கிறது! (இதுவரை Backup கோப்பு உருவாகவில்லை)"
            return False, f"Apps Script பதில்: {err_s}"
        return True, "Google Drive Webhook இணைப்பு சரியாக வேலை செய்கிறது!"
    except Exception as e:
        return False, f"Google Drive இணைப்புப் பிழை: {type(e).__name__}: {e}"

def test_enrollment_connection(timeout=20):
    df_t, msg_t = fetch_enrollment_records_from_webhook(timeout=timeout)
    if df_t is not None:
        return True, f"Enrollment Sync சரியாக வேலை செய்கிறது! ({len(df_t)} மாணவர் பதிவுகள் கிடைத்தன)"
    return False, msg_t

def clear_cached_default_widget_keys():
    for k in list(st.session_state.keys()):
        if k.startswith(("mpq_", "sens_", "gen_centre_", "gen_spot_count_")):
            st.session_state.pop(k, None)

# ==========================================================
# OMR Geometry Constants & SVG Sheet Generator
# ==========================================================
PAGE_W, PAGE_H, BLACK, MARKER_SIZE = 210.0, 297.0, "#000000", 6.0
MARKERS = {"TL": (12.5, 9.5), "TR": (197.5, 9.5), "BL": (12.5, 287.5), "BR": (197.5, 287.5)}
WARP_W_MM, WARP_H_MM, PX_PER_MM = MARKERS["TR"][0] - MARKERS["TL"][0], MARKERS["BL"][1] - MARKERS["TL"][1], 10
WARP_W, WARP_H, EXPECTED_ASPECT = int(round(WARP_W_MM * PX_PER_MM)), int(round(WARP_H_MM * PX_PER_MM)), WARP_W_MM / WARP_H_MM
CAPSULE_W, CAPSULE_H, DIGIT_BUBBLE_W, DIGIT_BUBBLE_H = 3.60, 2.15, 3.40, 2.30
PSTM_W, PSTM_H, COMM_W, COMM_H, GENDER_W, GENDER_H = 6.20, 2.75, 5.40, 2.45, 3.80, 2.35
COMM_OPTIONS = ["OC", "BC", "BCM", "MBC", "SC", "SCA", "ST"]
GENDER_OPTIONS = [("Male", "M"), ("Female", "F"), ("Others", "O")]
TOP_Y, TOP_H, NAME_PART_H = 18.0, 46.5, 32.5
NAME_BOX = {"x": 18.0, "y": TOP_Y, "w": 58.0, "h": TOP_H}
MOB_BOX = {"x": 78.0, "y": TOP_Y, "w": 58.0, "h": TOP_H}
DOB_BOX = {"x": 138.0, "y": TOP_Y, "w": 54.0, "h": TOP_H}
COMM_BOX_X, COMM_BOX_Y, COMM_BOX_W, COMM_BOX_H = 171.0, 68.5, 21.0, 72.0
GENDER_BOX_X, GENDER_BOX_Y, GENDER_BOX_W, GENDER_BOX_H = 171.0, 143.0, 21.0, 28.0
BARCODE_BOX_X, BARCODE_BOX_Y, BARCODE_BOX_W, BARCODE_BOX_H = 171.0, 174.0, 21.0, 50.0
BARS_X, BARS_Y, BARS_W, BARS_H = BARCODE_BOX_X + 2.2, BARCODE_BOX_Y + 9.0, 13.0, 36.5
OPTIONS = ["A", "B", "C", "D", "E"]
GENDER_LIST = ["", "Male", "Female", "Others"]
COMMUNITY_LIST = ["", "OC", "BC", "BCM", "MBC", "SC", "SCA", "ST"]
PSTM_LIST = ["", "Yes", "No"]

def _svg_rect(buf, x, y, w, h, stroke="#E00070", fill="none", sw=0.32):
    buf.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" stroke="{stroke}" fill="{fill}" stroke-width="{sw}"/>')

def _svg_line(buf, x1, y1, x2, y2, stroke="#E00070", sw=0.32, dash=""):
    d_attr = f' stroke-dasharray="{dash}"' if dash else ""
    buf.append(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{stroke}" stroke-width="{sw}"{d_attr}/>')

def _svg_text(buf, x, y, content, size=2.3, color="#E00070", anchor="start", bold=False, rotate=0):
    rot = f' transform="rotate({rotate} {x:.2f} {y:.2f})"' if rotate else ""
    buf.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size:.2f}" fill="{color}" text-anchor="{anchor}" font-weight="{"bold" if bold else "normal"}"{rot}>{_esc(content)}</text>')

def _svg_capsule(buf, cx, cy, label, w=CAPSULE_W, h=CAPSULE_H, stroke="#E00070", font_scale=1.36):
    r = h / 2.0
    buf.append(f'<rect x="{cx - w/2:.2f}" y="{cy - h/2:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{r:.2f}" ry="{r:.2f}" stroke="{stroke}" fill="#FFFFFF" stroke-width="0.26"/>')
    if label:
        buf.append(f'<text x="{cx:.2f}" y="{cy + r * 0.44:.2f}" font-size="{r * font_scale:.2f}" fill="{stroke}" text-anchor="middle" font-weight="bold">{label}</text>')

def _render_tn_govt_emblem(buf, cx, cy, r=5.6, color="#E00070"):
    buf.append(f'<g transform="translate({cx:.2f},{cy:.2f})">')
    buf.append(f'<circle cx="0" cy="0" r="{r:.2f}" stroke="{color}" fill="#FFFFFF" stroke-width="0.40"/><circle cx="0" cy="0" r="{r-0.92:.2f}" stroke="{color}" fill="none" stroke-width="0.22"/>')
    buf.append(f'<text x="0" y="{-r+1.50:.2f}" font-size="0.85" fill="{color}" text-anchor="middle" font-weight="bold">தமிழ்நாடு அரசு</text>')
    for tx, ty, tw, th in [(-1.30,-2.75,2.60,.46),(-1.55,-2.24,3.10,.50),(-1.80,-1.69,3.60,.53),(-2.05,-1.11,4.10,.56),(-2.30,-.50,4.60,.60),(-2.55,.14,5.10,.70)]:
        buf.append(f'<rect x="{tx:.2f}" y="{ty:.2f}" width="{tw:.2f}" height="{th:.2f}" stroke="{color}" fill="none" stroke-width="0.24"/>')
    buf.append(f'<text x="0" y="{r-0.82:.2f}" font-size="0.80" fill="{color}" text-anchor="middle" font-weight="bold">வாய்மையே வெல்லும்</text></g>')

def _render_vertical_barcode_svg(buf, payload, accent_color, human_label=""):
    _svg_rect(buf, BARCODE_BOX_X, BARCODE_BOX_Y, BARCODE_BOX_W, BARCODE_BOX_H, stroke=accent_color, fill="#FFFFFF", sw=0.4)
    _svg_line(buf, BARCODE_BOX_X, BARCODE_BOX_Y + 4.5, BARCODE_BOX_X + BARCODE_BOX_W, BARCODE_BOX_Y + 4.5, stroke=accent_color, sw=0.32)
    _svg_text(buf, BARCODE_BOX_X + BARCODE_BOX_W / 2, BARCODE_BOX_Y + 3.2, "ID BARCODE", size=1.80, color=accent_color, anchor="middle", bold=True)
    widths = encode_code128b_bars(payload)
    module_h, cur_y = BARS_H / float(sum(widths)), BARS_Y
    for idx, mod_w in enumerate(widths):
        seg_h = mod_w * module_h
        if idx % 2 == 0:
            buf.append(f'<rect x="{BARS_X:.2f}" y="{cur_y:.3f}" width="{BARS_W:.2f}" height="{seg_h + 0.015:.3f}" fill="#000000"/>')
        cur_y += seg_h
    if human_label:
        _svg_text(buf, BARCODE_BOX_X + 18.6, BARCODE_BOX_Y + BARCODE_BOX_H - 4.0, human_label[:16], size=1.95, color=BLACK, anchor="start", bold=True, rotate=-90)

def build_omr_base_layout_and_svg(
    total_questions=200,
    centre_title="District Employment and Career Guidance Centre, Coimbatore - 29",
    exam_subtitle="OMR ANSWER SHEET / விடைத்தாள்",
    accent_color="#E00070",
    alt_row_color="#FCE8F0",
    num_cols=3,
    q_per_col=None,
    option_font_scale=1.45,
):
    num_cols = max(1, min(6, int(num_cols or 3)))
    if q_per_col is not None and int(q_per_col) > 0:
        rows_per_col = max(1, min(70, int(q_per_col)))
        total_q = max(1, min(int(total_questions), num_cols * rows_per_col))
    else:
        total_q = max(1, min(300, int(total_questions)))
        rows_per_col = max(1, math.ceil(total_q / float(num_cols)))

    # 4 அல்லது அதற்கு மேற்பட்ட Columns என்றால் Community, Gender, Barcode அனைத்தும் மேல் பகுதியிலேயே (Row 2) அமையும்
    use_wide_top_meta = (num_cols >= 4)

    bottom_marker_y = MARKERS["BL"][1] if "BL" in MARKERS else 287.0
    grid_max_bottom = min(284.0, bottom_marker_y - (MARKER_SIZE / 2.0) - 2.0)
    if use_wide_top_meta:
        top_y = TOP_Y
        row1_h = 45.5
        row2_y = top_y + row1_h + 1.8
        row2_h = 14.5

        # Row 1 boxes (Total width: 16.0 to 194.0 = 178.0 mm)
        name_x, name_w, name_part_h = 16.0, 60.0, 31.5
        mob_x, mob_w = 78.0, 57.0
        dob_x, dob_w = 137.0, 57.0
        mob_col_w, mob_start_x = 5.10, mob_x + 3.0
        dob_col_w = 5.10
        dob_total_w = 8 * dob_col_w + 2 * 2.5
        dob_start_x = dob_x + (dob_w - dob_total_w) / 2.0
        write_box_y, write_box_h = top_y + 5.2, 4.6
        grid_start_y, digit_row_step = top_y + 10.8, 3.38

        # Row 2 boxes (Compact height 14.5 mm: Community 84 | Gender 36 | Barcode 54)
        comm_x, comm_w_box = 16.0, 84.0
        gen_x, gen_w_box = 102.0, 36.0
        bc_x, bc_w = 140.0, 54.0

        # Answer Grid expands all the way down to fill bottom empty space
        grid_y = row2_y + row2_h + 5.9
        row_step = min(4.20, (grid_max_bottom - grid_y) / float(rows_per_col))
        row_step = max(2.40, row_step)
        grid_h = rows_per_col * row_step

        grid_x = 16.0
        col_w = 178.0 / float(num_cols)  # 4 cols => 44.5 mm / column
        qno_pad = 6.2 if col_w >= 42.0 else (5.4 if col_w >= 34.0 else 4.6)
        opt_count = max(1, len(OPTIONS))
        opt_area_w = col_w - qno_pad - 1.2
        opt_step = min(8.4, opt_area_w / float(opt_count))
        bubble_w = min(6.0, max(3.4, opt_step - 1.25))
        bubble_h = min(3.15, max(2.1, row_step - 0.85))
        first_opt_offset = qno_pad + 0.6 + (opt_step / 2.0)

        # Barcode (Row 2 right side, aligned with rotate(90))
        sx = bc_w / float(BARCODE_BOX_H)
        sy = row2_h / float(BARCODE_BOX_W)
        new_bars_x = bc_x + (BARCODE_BOX_Y + BARCODE_BOX_H - (BARS_Y + BARS_H)) * sx
        new_bars_y = row2_y + (BARS_X - BARCODE_BOX_X) * sy
        new_bars_w = BARS_H * sx
        new_bars_h = BARS_W * sy
        bc_box_mm = {"x": round(bc_x - MARKERS["TL"][0], 3), "y": round(row2_y - MARKERS["TL"][1], 3), "w": round(bc_w, 3), "h": round(row2_h, 3)}
        bc_bars_mm = {"x": round(new_bars_x - MARKERS["TL"][0], 3), "y": round(new_bars_y - MARKERS["TL"][1], 3), "w": round(new_bars_w, 3), "h": round(new_bars_h, 3)}
        bc_target_box = {"x": bc_x, "y": row2_y, "w": bc_w, "h": row2_h}

        top_meta_boxes = {
            "top_y": top_y,
            "name_x": name_x,
            "name_w": name_w,
            "mob_start_x": mob_start_x,
            "mob_col_w": mob_col_w,
            "dob_start_x": dob_start_x,
            "dob_col_w": dob_col_w,
            "write_box_y": write_box_y,
            "photo_h": 22.0,
        }
        id_strip_mm = {"x": round(name_x - MARKERS["TL"][0], 3), "y": round(top_y - MARKERS["TL"][1], 3), "w": name_w, "h": name_part_h}
    else:
        top_y = TOP_Y
        row1_h = NAME_BOX["h"]
        name_x, name_w, name_part_h = NAME_BOX["x"], NAME_BOX["w"], NAME_PART_H
        mob_x, mob_w = MOB_BOX["x"], MOB_BOX["w"]
        dob_x, dob_w = DOB_BOX["x"], DOB_BOX["w"]
        mob_col_w, mob_start_x = 5.20, MOB_BOX["x"] + 3.0
        dob_col_w, dob_start_x = 5.20, DOB_BOX["x"] + 3.7
        write_box_y, write_box_h = TOP_Y + 5.4, 4.8
        grid_start_y, digit_row_step = TOP_Y + 11.4, 3.42

        grid_y = 68.5
        row_step = 3.28
        if grid_y + rows_per_col * row_step > grid_max_bottom:
            row_step = max(2.60, (grid_max_bottom - grid_y) / float(rows_per_col))
        grid_h = rows_per_col * row_step

        grid_x = 18.0
        col_w = 50.0
        qno_pad = 7.2
        opt_step = 8.4
        bubble_w = CAPSULE_W
        bubble_h = min(CAPSULE_H, max(2.0, row_step - 0.65))
        first_opt_offset = 12.5

        bc_box_mm = {"x": round(BARCODE_BOX_X - MARKERS["TL"][0], 3), "y": round(BARCODE_BOX_Y - MARKERS["TL"][1], 3), "w": BARCODE_BOX_W, "h": BARCODE_BOX_H}
        bc_bars_mm = {"x": round(BARS_X - MARKERS["TL"][0], 3), "y": round(BARS_Y - MARKERS["TL"][1], 3), "w": BARS_W, "h": BARS_H}
        bc_target_box = None

        top_meta_boxes = {
            "top_y": top_y,
            "name_x": name_x,
            "name_w": name_w,
            "mob_start_x": mob_start_x,
            "mob_col_w": mob_col_w,
            "dob_start_x": dob_start_x,
            "dob_col_w": dob_col_w,
            "write_box_y": write_box_y,
            "photo_h": 23.0,
        }
        id_strip_mm = {"x": round(NAME_BOX["x"] - MARKERS["TL"][0], 3), "y": round(NAME_BOX["y"] - MARKERS["TL"][1], 3), "w": NAME_BOX["w"], "h": NAME_PART_H}

    layout_data = {
        "shape": "capsule", "mode": "compact_barcode_omr", "total_questions": total_q,
        "num_cols": num_cols, "rows_per_col": rows_per_col, "has_barcode": True, "id_strip_rotate": False,
        "wide_top_meta": use_wide_top_meta, "barcode_rotated": use_wide_top_meta,
        "barcode_orig_box": {"x": BARCODE_BOX_X, "y": BARCODE_BOX_Y, "w": BARCODE_BOX_W, "h": BARCODE_BOX_H},
        "barcode_target_box": bc_target_box,
        "top_meta_boxes": top_meta_boxes,
        "page_mm": [PAGE_W, PAGE_H], "markers_mm": MARKERS, "warp_width_mm": WARP_W_MM, "warp_height_mm": WARP_H_MM,
        "bubble_w_mm": round(bubble_w, 3), "bubble_h_mm": round(bubble_h, 3),
        "digit_w_mm": DIGIT_BUBBLE_W, "digit_h_mm": DIGIT_BUBBLE_H,
        "pstm_w_mm": PSTM_W, "pstm_h_mm": PSTM_H, "gender_w_mm": GENDER_W, "gender_h_mm": GENDER_H, "community_w_mm": COMM_W, "community_h_mm": COMM_H,
        "barcode_box_mm": bc_box_mm,
        "barcode_bars_mm": bc_bars_mm,
        "id_strip_mm": id_strip_mm,
        "pstm": {}, "mobile_digits": [], "dob_digits": [], "gender": {}, "community": {}, "questions": {}, "candidates_map": {}
    }

    base_svg = []
    for _, (mx, my) in MARKERS.items():
        _svg_rect(base_svg, mx - MARKER_SIZE / 2, my - MARKER_SIZE / 2, MARKER_SIZE, MARKER_SIZE, stroke="none", fill=BLACK)
    if os.path.exists("logo.png"):
        with open("logo.png", "rb") as lf:
            b64_logo = base64.b64encode(lf.read()).decode("utf-8")
        base_svg.append(f'<image x="18.7" y="5.6" width="11.2" height="11.2" href="data:image/png;base64,{b64_logo}"/>')
    else:
        _render_tn_govt_emblem(base_svg, cx=24.3, cy=11.2, r=5.6, color=accent_color)

    _svg_text(base_svg, 105.0, 8.7, centre_title, size=2.55, color=accent_color, anchor="middle", bold=True)
    _svg_text(base_svg, 105.0, 12.3, f"{exam_subtitle}  ({total_q} Questions)", size=2.25, color=accent_color, anchor="middle", bold=True)
    _svg_text(base_svg, 105.0, 15.5, "Use Black Ballpoint Pen Only (கருப்பு நிற பந்துமுனைப் பேனாவை மட்டுமே பயன்படுத்தவும்)", size=1.85, color=accent_color, anchor="middle", bold=True)
    _svg_rect(base_svg, 176.5, 6.5, 15.5, 7.4, stroke=accent_color, sw=0.45)
    _svg_text(base_svg, 182.2, 9.8, "Page", size=2.05, color=accent_color, anchor="middle", bold=True)
    _svg_text(base_svg, 188.0, 10.2, "1", size=2.7, color=accent_color, anchor="middle", bold=True)
    _svg_text(base_svg, 184.25, 12.8, "பக்கம்", size=1.85, color=accent_color, anchor="middle")

    # 1. CANDIDATE NAME + PSTM
    _svg_rect(base_svg, name_x, top_y, name_w, row1_h, stroke=accent_color, sw=0.4)
    _svg_line(base_svg, name_x, top_y + 5.0, name_x + name_w, top_y + 5.0, stroke=accent_color, sw=0.35)
    _svg_text(base_svg, name_x + name_w / 2.0, top_y + 3.5, "CANDIDATE NAME", size=2.05, color=accent_color, anchor="middle", bold=True)
    pstm_top_y = top_y + name_part_h
    _svg_line(base_svg, name_x, pstm_top_y, name_x + name_w, pstm_top_y, stroke=accent_color, sw=0.38)
    _svg_text(base_svg, name_x + 2.2, pstm_top_y + 6.2, "PSTM :", size=2.10, color=accent_color, bold=True)
    _svg_text(base_svg, name_x + 2.2, pstm_top_y + 10.0, "(Tamil Medium)", size=1.60, color=accent_color)
    pstm_pts = [("Yes", name_x + 31.0), ("No", name_x + 47.0)] if use_wide_top_meta else [("Yes", 49.0), ("No", 64.0)]
    for p_lbl, p_cx in pstm_pts:
        _svg_capsule(base_svg, p_cx, pstm_top_y + 7.0, p_lbl, w=PSTM_W, h=PSTM_H, stroke=accent_color, font_scale=1.15)
        layout_data["pstm"][p_lbl] = [round(p_cx - MARKERS["TL"][0], 3), round(pstm_top_y + 7.0 - MARKERS["TL"][1], 3)]

    # 2. MOBILE NUMBER
    mob_hdr_line_y = top_y + (4.7 if use_wide_top_meta else 4.8)
    mob_grid_line_y = top_y + (10.3 if use_wide_top_meta else 10.8)
    _svg_rect(base_svg, mob_x, top_y, mob_w, row1_h, stroke=accent_color, sw=0.4)
    _svg_line(base_svg, mob_x, mob_hdr_line_y, mob_x + mob_w, mob_hdr_line_y, stroke=accent_color, sw=0.35)
    _svg_text(base_svg, mob_x + mob_w / 2.0, top_y + 3.4, "MOBILE NUMBER", size=2.05, color=accent_color, anchor="middle", bold=True)
    _svg_line(base_svg, mob_x, mob_grid_line_y, mob_x + mob_w, mob_grid_line_y, stroke=accent_color, sw=0.32)
    for col_idx in range(10):
        bx = mob_start_x + col_idx * mob_col_w
        cx = bx + mob_col_w / 2.0
        _svg_rect(base_svg, bx, write_box_y, mob_col_w, write_box_h, stroke=accent_color, fill="#FFFFFF", sw=0.28)
        col_coords = {}
        for digit in range(10):
            cy = grid_start_y + (digit + 0.5) * digit_row_step
            _svg_capsule(base_svg, cx, cy, str(digit), w=DIGIT_BUBBLE_W, h=DIGIT_BUBBLE_H, stroke=accent_color, font_scale=1.32)
            col_coords[str(digit)] = [round(cx - MARKERS["TL"][0], 3), round(cy - MARKERS["TL"][1], 3)]
        layout_data["mobile_digits"].append(col_coords)

    # 3. DATE OF BIRTH
    _svg_rect(base_svg, dob_x, top_y, dob_w, row1_h, stroke=accent_color, sw=0.4)
    _svg_line(base_svg, dob_x, mob_hdr_line_y, dob_x + dob_w, mob_hdr_line_y, stroke=accent_color, sw=0.35)
    _svg_text(base_svg, dob_x + dob_w / 2.0, top_y + 3.4, "DATE OF BIRTH (DD/MM/YYYY)", size=1.90, color=accent_color, anchor="middle", bold=True)
    _svg_line(base_svg, dob_x, mob_grid_line_y, dob_x + dob_w, mob_grid_line_y, stroke=accent_color, sw=0.32)
    dob_cur_x = dob_start_x
    for grp_idx, count in enumerate([2, 2, 4]):
        for _ in range(count):
            cx = dob_cur_x + dob_col_w / 2.0
            _svg_rect(base_svg, dob_cur_x, write_box_y, dob_col_w, write_box_h, stroke=accent_color, fill="#FFFFFF", sw=0.28)
            col_coords = {}
            for digit in range(10):
                cy = grid_start_y + (digit + 0.5) * digit_row_step
                _svg_capsule(base_svg, cx, cy, str(digit), w=DIGIT_BUBBLE_W, h=DIGIT_BUBBLE_H, stroke=accent_color, font_scale=1.32)
                col_coords[str(digit)] = [round(cx - MARKERS["TL"][0], 3), round(cy - MARKERS["TL"][1], 3)]
            layout_data["dob_digits"].append(col_coords)
            dob_cur_x += dob_col_w
        if grp_idx < 2:
            _svg_text(base_svg, dob_cur_x + 1.25, write_box_y + 3.4, "/", size=2.3, color=accent_color, anchor="middle", bold=True)
            _svg_line(base_svg, dob_cur_x + 1.25, mob_grid_line_y + 0.4, dob_cur_x + 1.25, top_y + row1_h - 1.0, stroke=accent_color, sw=0.25, dash="0.8,0.8")
            dob_cur_x += 2.5

    # 4. COMMUNITY & GENDER (Row 2-ல் மேல் பகுதி அல்லது 1–3 cols எனில் வலது பக்கம்)
    if use_wide_top_meta:
        # Community (all options aligned in a single parallel horizontal row)
        _svg_rect(base_svg, comm_x, row2_y, comm_w_box, row2_h, stroke=accent_color, sw=0.4)
        _svg_line(base_svg, comm_x, row2_y + 4.4, comm_x + comm_w_box, row2_y + 4.4, stroke=accent_color, sw=0.35)
        _svg_text(base_svg, comm_x + comm_w_box / 2.0, row2_y + 3.1, "COMMUNITY (Shade One)", size=1.80, color=accent_color, anchor="middle", bold=True)
        n_comm = max(1, len(COMM_OPTIONS))
        c_step = comm_w_box / float(n_comm)
        c_bw = min(COMM_W, max(5.5, c_step - 1.6))
        c_bh = min(COMM_H, 4.6)
        layout_data["community_w_mm"] = round(c_bw, 3)
        layout_data["community_h_mm"] = round(c_bh, 3)
        for idx, comm_lbl in enumerate(COMM_OPTIONS):
            c_cx = comm_x + (idx + 0.5) * c_step
            c_cy = row2_y + 9.4
            _svg_capsule(base_svg, c_cx, c_cy, comm_lbl, w=c_bw, h=c_bh, stroke=accent_color, font_scale=1.0)
            layout_data["community"][comm_lbl] = [round(c_cx - MARKERS["TL"][0], 3), round(c_cy - MARKERS["TL"][1], 3)]

        # Gender (compact 36 mm width, 14.5 mm height)
        _svg_rect(base_svg, gen_x, row2_y, gen_w_box, row2_h, stroke=accent_color, sw=0.4)
        _svg_line(base_svg, gen_x, row2_y + 4.4, gen_x + gen_w_box, row2_y + 4.4, stroke=accent_color, sw=0.35)
        _svg_text(base_svg, gen_x + gen_w_box / 2.0, row2_y + 3.1, "GENDER", size=1.80, color=accent_color, anchor="middle", bold=True)
        n_gen = max(1, len(GENDER_OPTIONS))
        g_step = gen_w_box / float(n_gen)
        for idx, (g_lbl, g_code) in enumerate(GENDER_OPTIONS):
            g_cx = gen_x + (idx + 0.5) * g_step
            g_cy = row2_y + 7.7
            _svg_capsule(base_svg, g_cx, g_cy, g_code, w=GENDER_W, h=GENDER_H, stroke=accent_color, font_scale=1.20)
            _svg_text(base_svg, g_cx, row2_y + 12.9, g_lbl, size=1.55, color=accent_color, anchor="middle", bold=True)
            layout_data["gender"][g_lbl] = [round(g_cx - MARKERS["TL"][0], 3), round(g_cy - MARKERS["TL"][1], 3)]

        # Gender (நடுவில்)
        _svg_rect(base_svg, gen_x, row2_y, gen_w_box, row2_h, stroke=accent_color, sw=0.4)
        _svg_line(base_svg, gen_x, row2_y + 4.4, gen_x + gen_w_box, row2_y + 4.4, stroke=accent_color, sw=0.35)
        _svg_text(base_svg, gen_x + gen_w_box / 2.0, row2_y + 3.1, "GENDER", size=1.80, color=accent_color, anchor="middle", bold=True)
        n_gen = max(1, len(GENDER_OPTIONS))
        g_step = gen_w_box / float(n_gen)
        for idx, (g_lbl, g_code) in enumerate(GENDER_OPTIONS):
            g_cx = gen_x + (idx + 0.5) * g_step
            g_cy = row2_y + 7.7
            _svg_capsule(base_svg, g_cx, g_cy, g_code, w=GENDER_W, h=GENDER_H, stroke=accent_color, font_scale=1.20)
            _svg_text(base_svg, g_cx, row2_y + 12.9, g_lbl, size=1.55, color=accent_color, anchor="middle", bold=True)
            layout_data["gender"][g_lbl] = [round(g_cx - MARKERS["TL"][0], 3), round(g_cy - MARKERS["TL"][1], 3)]
        # வலது பக்கம் (x=138..194, y=row2_y..row2_y+20) Barcode-க்காக _render_omr_html_document-ல் நிரப்பப்படும்
    else:
        _svg_rect(base_svg, COMM_BOX_X, COMM_BOX_Y, COMM_BOX_W, COMM_BOX_H, stroke=accent_color, sw=0.4)
        _svg_line(base_svg, COMM_BOX_X, COMM_BOX_Y + 5.8, COMM_BOX_X + COMM_BOX_W, COMM_BOX_Y + 5.8, stroke=accent_color, sw=0.35)
        _svg_text(base_svg, COMM_BOX_X + COMM_BOX_W / 2, COMM_BOX_Y + 4.0, "COMMUNITY", size=2.05, color=accent_color, anchor="middle", bold=True)
        _svg_text(base_svg, COMM_BOX_X + COMM_BOX_W / 2, COMM_BOX_Y + 9.2, "(Shade One)", size=1.65, color=accent_color, anchor="middle")
        for idx, comm_lbl in enumerate(COMM_OPTIONS):
            c_cx, c_cy = COMM_BOX_X + COMM_BOX_W / 2.0, COMM_BOX_Y + 14.8 + idx * 8.2
            _svg_capsule(base_svg, c_cx, c_cy, comm_lbl, w=COMM_W, h=COMM_H, stroke=accent_color, font_scale=1.05)
            layout_data["community"][comm_lbl] = [round(c_cx - MARKERS["TL"][0], 3), round(c_cy - MARKERS["TL"][1], 3)]

        _svg_rect(base_svg, GENDER_BOX_X, GENDER_BOX_Y, GENDER_BOX_W, GENDER_BOX_H, stroke=accent_color, sw=0.4)
        _svg_line(base_svg, GENDER_BOX_X, GENDER_BOX_Y + 5.2, GENDER_BOX_X + GENDER_BOX_W, GENDER_BOX_Y + 5.2, stroke=accent_color, sw=0.35)
        _svg_text(base_svg, GENDER_BOX_X + GENDER_BOX_W / 2, GENDER_BOX_Y + 3.6, "GENDER", size=2.05, color=accent_color, anchor="middle", bold=True)
        for idx, (g_lbl, g_code) in enumerate(GENDER_OPTIONS):
            g_bx, g_cy = GENDER_BOX_X + 4.0, GENDER_BOX_Y + 9.2 + idx * 7.2
            _svg_capsule(base_svg, g_bx, g_cy, g_code, w=GENDER_W, h=GENDER_H, stroke=accent_color, font_scale=1.25)
            _svg_text(base_svg, GENDER_BOX_X + 7.2, g_cy + 0.78, g_lbl, size=2.15, color=accent_color, anchor="start", bold=True)
            layout_data["gender"][g_lbl] = [round(g_bx - MARKERS["TL"][0], 3), round(g_cy - MARKERS["TL"][1], 3)]

    # 5. ANSWER BUBBLE GRID (Boxed Header + Vertical Divider + 5-Row Checkerboard Shading)
    hdr_h = 4.4 if use_wide_top_meta else 3.8
    qno_box_w = 7.6 if col_w >= 42.0 else (6.8 if col_w >= 34.0 else 5.8)
    opt_count = max(1, len(OPTIONS))
    opt_area_w = col_w - qno_box_w
    if use_wide_top_meta:
        opt_pad_x = 1.2 if col_w >= 34.0 else 0.8
        opt_step = min(8.4, (opt_area_w - 2.0 * opt_pad_x) / float(opt_count))
        bubble_w = min(4.0, max(2.8, opt_step * 0.58))
        bubble_h = min(2.15, max(1.75, row_step - 1.65))
    else:
        opt_pad_x = 1.2
        opt_step = min(8.4, (opt_area_w - 2.0 * opt_pad_x) / float(opt_count))
        bubble_w = min(CAPSULE_W, max(3.4, opt_step - 1.25))
        bubble_h = min(CAPSULE_H, max(2.0, row_step - 0.65))
    total_opts_span = (opt_count - 1) * opt_step
    first_opt_offset = qno_box_w + (opt_area_w - total_opts_span) / 2.0
    layout_data["bubble_w_mm"] = round(bubble_w, 3)
    layout_data["bubble_h_mm"] = round(bubble_h, 3)

    col_specs = [
        (grid_x + ci * col_w, ci * rows_per_col + 1, min((ci + 1) * rows_per_col, total_q))
        for ci in range(num_cols)
    ]

    # 5-Row Alternating Checkerboard Shading (Answer பகுதியில் மட்டும்)
    for ci, (c_x, q_start, q_end) in enumerate(col_specs):
        if q_start <= q_end:
            for idx, _ in enumerate(range(q_start, q_end + 1)):
                if ((idx // 5) + ci) % 2 == 0:
                    _svg_rect(base_svg, c_x + qno_box_w, grid_y + idx * row_step, col_w - qno_box_w, row_step, stroke="none", fill=alt_row_color)

    # Outer Header + Grid Border & Header Separator
    _svg_rect(base_svg, grid_x, grid_y - hdr_h, col_w * num_cols, hdr_h + grid_h, stroke=accent_color, sw=0.4)
    _svg_line(base_svg, grid_x, grid_y, grid_x + col_w * num_cols, grid_y, stroke=accent_color, sw=0.38)

    # Column Dividers & Q. No. | Answer Vertical Divider
    for ci in range(num_cols):
        c_x = grid_x + ci * col_w
        if ci > 0:
            _svg_line(base_svg, c_x, grid_y - hdr_h, c_x, grid_y + grid_h, stroke=accent_color, sw=0.38)
        _svg_line(base_svg, c_x + qno_box_w, grid_y - hdr_h, c_x + qno_box_w, grid_y + grid_h, stroke=accent_color, sw=0.30)

    # Left & Right Timing Marks
    _svg_rect(base_svg, 10.5, grid_y - 3.2, 4.0, 1.2, stroke="none", fill=BLACK)
    _svg_rect(base_svg, 195.5, grid_y - 3.2, 4.0, 1.2, stroke="none", fill=BLACK)
    for r_idx in range(rows_per_col):
        cy_bar = grid_y + (r_idx + 0.5) * row_step
        _svg_rect(base_svg, 10.5, cy_bar - 0.6, 4.0, 1.2, stroke="none", fill=BLACK)
        _svg_rect(base_svg, 195.5, cy_bar - 0.6, 4.0, 1.2, stroke="none", fill=BLACK)

    q_font_sz = 2.05 if col_w >= 42.0 else (1.85 if col_w >= 34.0 else 1.65)
    hdr_font_sz = 1.95 if col_w >= 40.0 else 1.65
    hdr_text_y = grid_y - (hdr_h / 2.0) + 0.65
    for c_x, q_start, q_end in col_specs:
        _svg_text(base_svg, c_x + qno_box_w / 2.0, hdr_text_y, "Q. No.", size=hdr_font_sz, color=accent_color, anchor="middle", bold=True)
        _svg_text(base_svg, c_x + qno_box_w + opt_area_w / 2.0, hdr_text_y, "Answer", size=hdr_font_sz, color=accent_color, anchor="middle", bold=True)
        if q_start <= q_end:
            for idx, q_num in enumerate(range(q_start, q_end + 1)):
                cy = grid_y + (idx + 0.5) * row_step
                _svg_text(base_svg, c_x + qno_box_w / 2.0, cy + 0.72, str(q_num), size=q_font_sz, color=accent_color, anchor="middle", bold=True)
                q_bubbles = {}
                for opt_idx, opt_lbl in enumerate(OPTIONS):
                    cx = c_x + first_opt_offset + opt_idx * opt_step
                    _svg_capsule(base_svg, cx, cy, "", w=bubble_w, h=bubble_h, stroke=accent_color)
                    opt_font_sz = round(bubble_h * 0.95, 2)
                    base_svg.append(
                        f'<text x="{cx:.3f}" y="{cy + opt_font_sz * 0.33:.3f}" '
                        f'font-family="Times New Roman, Times, serif" '
                        f'font-size="{opt_font_sz:.2f}" font-weight="bold" '
                        f'fill="{accent_color}" text-anchor="middle">{opt_lbl}</text>'
                    )
                    q_bubbles[opt_lbl] = [round(cx - MARKERS["TL"][0], 3), round(cy - MARKERS["TL"][1], 3)]
                layout_data["questions"][str(q_num)] = q_bubbles

    return layout_data, "".join(base_svg)

def _normalize_dob_to_ddmmyyyy(dob_raw):
    s = str(dob_raw).strip()
    if not s: return ""
    sep = "-" if "-" in s else ("/" if "/" in s else "")
    if sep:
        parts = [p.strip() for p in s.split(sep)]
        if len(parts) == 3 and all(p.isdigit() for p in parts):
            if len(parts[0]) == 4: return f"{parts[2].zfill(2)}{parts[1].zfill(2)}{parts[0]}"
            if len(parts[2]) == 4: return f"{parts[0].zfill(2)}{parts[1].zfill(2)}{parts[2]}"
    return "".join(ch for ch in s if ch.isdigit())[:8]

def _render_omr_html_document(cand_list, base_svg_str, doc_title, accent_color="#E00070", is_onspot=False, layout_data=None):
    tm = layout_data.get("top_meta_boxes") if layout_data else None
    if tm:
        nb_x, nb_w = tm["name_x"], tm["name_w"]
        top_ref_y = tm["top_y"]
        mob_col_w, mob_start_x = tm["mob_col_w"], tm["mob_start_x"]
        dob_col_w, dob_start_x = tm["dob_col_w"], tm["dob_start_x"]
        write_box_y = tm["write_box_y"]
        ph_h_val = tm.get("photo_h", 22.0)
    else:
        nb_x, nb_w = NAME_BOX["x"], NAME_BOX["w"]
        top_ref_y = TOP_Y
        mob_col_w, mob_start_x = 5.20, MOB_BOX["x"] + 3.0
        dob_col_w, dob_start_x = 5.20, DOB_BOX["x"] + 3.7
        write_box_y = TOP_Y + 5.4
        ph_h_val = 23.0

    pages_html = []
    for cand in cand_list:
        page_svg = [base_svg_str]
        if is_onspot:
            _svg_text(page_svg, nb_x + 2.2, top_ref_y + 8.6, f"Spot ID : {cand['reg_no']}", size=2.05, color=BLACK, bold=True)
            _svg_text(page_svg, nb_x + 2.2, top_ref_y + 13.2, "Name (in CAPITAL letters):", size=1.75, color=accent_color, bold=True)
            for ly in (top_ref_y + 21.0, top_ref_y + 28.5):
                _svg_line(page_svg, nb_x + 2.5, ly, nb_x + nb_w - 2.5, ly, stroke=accent_color, sw=0.28, dash="1.0,0.8")
        else:
            photo_uri = (cand.get("photo_uri") or "").strip()
            has_photo = bool(photo_uri)
            if has_photo:
                ph_w, ph_h = 18.0, ph_h_val
                ph_x = nb_x + nb_w - ph_w - 2.0
                ph_y = top_ref_y + 5.5
                safe_uri = photo_uri.replace("&", "&amp;").replace('"', "&quot;")
                page_svg.append(
                    f'<rect x="{ph_x:.2f}" y="{ph_y:.2f}" width="{ph_w:.2f}" height="{ph_h:.2f}" '
                    f'fill="#f8fafc" stroke="{accent_color}" stroke-width="0.35" rx="1.0"/>'
                    f'<image href="{safe_uri}" x="{ph_x + 0.4:.2f}" y="{ph_y + 0.4:.2f}" '
                    f'width="{ph_w - 0.8:.2f}" height="{ph_h - 0.8:.2f}" preserveAspectRatio="xMidYMid slice"/>'
                )

            _svg_text(page_svg, nb_x + 2.2, top_ref_y + 8.6, f"Reg No : {cand['reg_no']}", size=2.05, color=BLACK, bold=True)
            if cand.get("name"):
                max_ch = 18 if has_photo else 28
                nm_up = str(cand["name"]).strip().upper()
                _svg_text(page_svg, nb_x + 2.5, top_ref_y + 16.5, nm_up[:max_ch], size=2.25 if has_photo else 2.35, color=BLACK, bold=True)
                if len(nm_up) > max_ch:
                    _svg_text(page_svg, nb_x + 2.5, top_ref_y + 23.5, nm_up[max_ch:max_ch * 2], size=2.05 if has_photo else 2.20, color=BLACK, bold=True)
            else:
                line_end_x = (nb_x + nb_w - 22.0) if has_photo else (nb_x + nb_w - 2.5)
                for ly in (top_ref_y + 21.0, top_ref_y + 28.5):
                    _svg_line(page_svg, nb_x + 2.5, ly, line_end_x, ly, stroke=accent_color, sw=0.28, dash="1.0,0.8")
        for col_idx, ch in enumerate(cand.get("mobile", "")):
            _svg_text(page_svg, mob_start_x + col_idx * mob_col_w + mob_col_w / 2.0, write_box_y + 3.4, ch, size=2.45, color=BLACK, anchor="middle", bold=True)
        dob_x_cursor = dob_start_x
        for idx_d, ch in enumerate(cand.get("dob_digits", "")):
            if idx_d in (2, 4): dob_x_cursor += 2.5
            _svg_text(page_svg, dob_x_cursor + dob_col_w / 2.0, write_box_y + 3.4, ch, size=2.45, color=BLACK, anchor="middle", bold=True)
            dob_x_cursor += dob_col_w

        if layout_data and layout_data.get("barcode_rotated"):
            ob = layout_data["barcode_orig_box"]
            tb = layout_data["barcode_target_box"]
            sx = tb["w"] / float(ob["h"])
            sy = tb["h"] / float(ob["w"])
            bc_svg = []
            _render_vertical_barcode_svg(bc_svg, cand["reg_no"], accent_color=accent_color, human_label=cand["reg_no"])
            page_svg.append(
                f'<g transform="translate({tb["x"]:.3f},{tb["y"]:.3f}) '
                f'scale({sx:.5f},{sy:.5f}) rotate(90) '
                f'translate({-ob["x"]:.3f},{-(ob["y"] + ob["h"]):.3f})">'
                f'{"".join(bc_svg)}</g>'
            )
        else:
            _render_vertical_barcode_svg(page_svg, cand["reg_no"], accent_color=accent_color, human_label=cand["reg_no"])

        pages_html.append(f'<div class="sheet"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {PAGE_W} {PAGE_H}"><rect x="0" y="0" width="{PAGE_W}" height="{PAGE_H}" fill="#ffffff"/>{"".join(page_svg)}</svg></div>')
    return f"""<!DOCTYPE html><html lang="ta"><head><meta charset="UTF-8"><title>{doc_title}</title>
<style>@page{{size:A4 portrait;margin:0}}body{{margin:0;padding:0;background:#fff;font-family:"Nirmala UI","Latha",Arial,sans-serif}}.sheet{{width:210mm;height:297mm;page-break-after:always;break-after:page}}.sheet:last-child{{page-break-after:auto;break-after:auto}}svg{{width:210mm;height:297mm;display:block}}</style>
</head><body>{"".join(pages_html)}</body></html>"""
def get_active_layout(test_dir):
    for p in (os.path.join(test_dir, "layout.json"), GLOBAL_LAYOUT_FILE):
        if os.path.exists(p):
            try:
                with open(p, "r", encoding="utf-8") as f: return json.load(f)
            except Exception: pass
    default_layout, _ = build_omr_base_layout_and_svg(total_questions=200)
    try:
        with open(GLOBAL_LAYOUT_FILE, "w", encoding="utf-8") as f: json.dump(default_layout, f, indent=2)
    except Exception: pass
    return default_layout

# ==========================================================
# OMR Multi-Test Storage (Cloud-First Merge — Never Overwrites Old Tests)
# ==========================================================
def load_tests_index():
    lock = get_bg_scan_store()["file_lock"]
    with lock:
        if os.path.exists(TESTS_INDEX_FILE):
            try:
                with open(TESTS_INDEX_FILE, "r", encoding="utf-8") as f:
                    tests = json.load(f)
                if isinstance(tests, list):
                    return tests
            except Exception:
                pass
        return []

def save_tests_index(tests, sync_cloud=True, allow_empty=False):
    lock = get_bg_scan_store()["file_lock"]
    with lock:
        with open(TESTS_INDEX_FILE, "w", encoding="utf-8") as f:
            json.dump(tests, f, indent=2, ensure_ascii=False)
    if sync_cloud and is_gdrive_backup_enabled():
        try:
            post_payload_to_gdrive_webhook(
                {
                    "index_json": json.dumps(tests, indent=2, ensure_ascii=False),
                    "allow_empty_index": bool(allow_empty),
                },
                timeout=12
            )
        except Exception:
            pass

def create_new_test(test_name, exam_date=""):
    clean_name = test_name.strip()
    if not clean_name:
        return None
    # Cloud-First Merge: pull existing tests from Drive first so old tests are NEVER overwritten
    if is_gdrive_backup_enabled():
        remote_tests = fetch_remote_tests_index_list(timeout=12)
        if remote_tests:
            local_tests = load_tests_index()
            merged = {t["id"]: t for t in remote_tests}
            for t in local_tests:
                if isinstance(t, dict) and t.get("id"):
                    merged[t["id"]] = t
            tests = list(merged.values())
        else:
            tests = load_tests_index()
    else:
        tests = load_tests_index()

    test_id = f"test_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')[:18]}"
    os.makedirs(os.path.join(TESTS_ROOT, test_id), exist_ok=True)
    tests.append({"id": test_id, "name": clean_name, "exam_date": str(exam_date or "").strip()})
    save_tests_index(tests, sync_cloud=True, allow_empty=False)
    return test_id

def update_test_exam_date(test_id, new_exam_date):
    tests = load_tests_index()
    for t in tests:
        if t["id"] == test_id: t["exam_date"] = str(new_exam_date or "").strip(); break
    save_tests_index(tests, sync_cloud=True, allow_empty=False)

def delete_test(test_id):
    remaining = [t for t in load_tests_index() if t["id"] != test_id]
    shutil.rmtree(os.path.join(TESTS_ROOT, test_id), ignore_errors=True)
    save_tests_index(remaining, sync_cloud=True, allow_empty=True)
    return remaining[0]["id"] if remaining else "__none__"

def get_test_paths(test_id):
    d = os.path.join(TESTS_ROOT, test_id)
    os.makedirs(d, exist_ok=True)
    return d, os.path.join(d, "history.json"), os.path.join(d, "answer_key.csv"), os.path.join(d, "candidates.csv"), os.path.join(d, "layout.json")

# ==========================================================
# 100% SEPARATE Online CBT Storage (Cloud-First Merge)
# ==========================================================
def load_cbt_index():
    lock = get_bg_scan_store()["file_lock"]
    with lock:
        if os.path.exists(CBT_INDEX_FILE):
            try:
                with open(CBT_INDEX_FILE, "r", encoding="utf-8") as f:
                    items = json.load(f)
                if isinstance(items, list):
                    return items
            except Exception:
                pass
        return []

def save_cbt_index(items, sync_cloud=True):
    raw = json.dumps(items, indent=2, ensure_ascii=False)
    lock = get_bg_scan_store()["file_lock"]
    with lock:
        with open(CBT_INDEX_FILE, "w", encoding="utf-8") as f:
            f.write(raw)
    if sync_cloud and is_gdrive_backup_enabled():
        try:
            sync_file_to_gdrive("cbt_backup_index.json", raw, timeout=12)
        except Exception:
            pass

def restore_cbt_index_from_gdrive(timeout=15):
    ok, msg = restore_file_from_gdrive("cbt_backup_index.json", CBT_INDEX_FILE, timeout=timeout)
    if ok:
        for item in load_cbt_index():
            if isinstance(item, dict) and item.get("id"):
                os.makedirs(os.path.join(CBT_ROOT, item["id"]), exist_ok=True)
    return ok, msg

def create_new_cbt_exam(exam_name, exam_date=""):
    clean_name = exam_name.strip()
    if not clean_name:
        return None
    if is_gdrive_backup_enabled() and not load_cbt_index():
        restore_cbt_index_from_gdrive(timeout=12)
    items = load_cbt_index()
    cbt_id = f"cbt_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')[:18]}"
    os.makedirs(os.path.join(CBT_ROOT, cbt_id), exist_ok=True)
    items.append({"id": cbt_id, "name": clean_name, "exam_date": str(exam_date or "").strip()})
    save_cbt_index(items, sync_cloud=True)
    return cbt_id

def delete_cbt_exam(cbt_id):
    remaining = [t for t in load_cbt_index() if t["id"] != cbt_id]
    shutil.rmtree(os.path.join(CBT_ROOT, cbt_id), ignore_errors=True)
    save_cbt_index(remaining, sync_cloud=True)
    return remaining[0]["id"] if remaining else "__none__"

def get_cbt_paths(cbt_id):
    d = os.path.join(CBT_ROOT, cbt_id)
    img_d = os.path.join(d, "cbt_images")
    os.makedirs(img_d, exist_ok=True)
    return d, os.path.join(d, "cbt_questions.json"), os.path.join(d, "cbt_results.json"), img_d

def load_cbt_results(results_file):
    lock = get_bg_scan_store()["file_lock"]
    with lock:
        if os.path.exists(results_file):
            try:
                with open(results_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, list):
                    return data
            except Exception:
                pass
        return []

def save_cbt_results(results_file, records, cbt_id="", sync_cloud=True):
    raw = json.dumps(records, indent=2, ensure_ascii=False)
    lock = get_bg_scan_store()["file_lock"]
    with lock:
        with open(results_file, "w", encoding="utf-8") as f:
            f.write(raw)
    if cbt_id and sync_cloud and is_gdrive_backup_enabled():
        try:
            sync_file_to_gdrive(f"cbt_backup_{cbt_id}_results.json", raw, timeout=12)
        except Exception:
            pass

def restore_full_cbt_from_gdrive(cbt_id, q_file, res_file, force=False):
    restored = []
    if force or not os.path.exists(q_file):
        ok_q, _ = restore_file_from_gdrive(f"cbt_backup_{cbt_id}_questions.json", q_file)
        if ok_q: restored.append("Questions")
    if force or not load_cbt_results(res_file):
        ok_r, _ = restore_file_from_gdrive(f"cbt_backup_{cbt_id}_results.json", res_file)
        if ok_r: restored.append("Results")
    return (True, "CBT Restore ஆனவை: " + ", ".join(restored)) if restored else (False, "புதிய CBT Backup இல்லை.")
    # ==========================================================
# Candidates, OMR History & Auto Re-evaluate Engine
# ==========================================================
def parse_invalid_questions_text(raw_text):
    nums = set()
    for tok in re.split(r"[,;\s]+", str(raw_text or "").strip()):
        if tok.isdigit():
            val = int(tok)
            if 1 <= val <= 200:
                nums.add(val)
    return nums

def clean_10_digit_mobile(raw_val):
    s = str(raw_val or "").strip()
    if s.endswith(".0"): s = s[:-2]
    digits = "".join(ch for ch in s if ch.isdigit())
    return digits[-10:] if len(digits) >= 10 else ""

def parse_candidates_csv_file(cand_csv_path, start_reg_no=1001):
    parsed_list = []
    if not os.path.exists(cand_csv_path): return parsed_list
    try:
        df_c = pd.read_csv(cand_csv_path, dtype=str).fillna("")
        cols = [c.strip().lower() for c in df_c.columns]
        for idx, row in df_c.iterrows():
            norm = {cols[i]: str(row.iloc[i]).strip() for i in range(len(cols))}
            reg_no = next((v for k, v in norm.items() if any(w in k for w in ("reg", "roll", "application", "id")) and v), str(start_reg_no + idx))
            name = next((v for k, v in norm.items() if "name" in k and not any(x in k for x in ("father", "mother", "centre")) and v), "")
            mobile = clean_10_digit_mobile(next((v for k, v in norm.items() if any(w in k for w in ("mobile", "phone", "whatsapp", "contact")) and v), ""))
            dob_raw = next((v for k, v in norm.items() if any(w in k for w in ("dob", "birth")) and v), "")
            dob_digits = _normalize_dob_to_ddmmyyyy(dob_raw)
            dob_fmt = f"{dob_digits[0:2]}/{dob_digits[2:4]}/{dob_digits[4:8]}" if len(dob_digits) == 8 else dob_raw
            gender_raw = next((v for k, v in norm.items() if any(w in k for w in ("gender", "sex")) and v), "").capitalize()
            comm = next((v for k, v in norm.items() if any(w in k for w in ("community", "caste", "category")) and v), "").upper()
            pstm_raw = next((v for k, v in norm.items() if any(w in k for w in ("pstm", "tamil medium")) and v), "").capitalize()
            if name or mobile or reg_no:
                parsed_list.append({"reg_no": reg_no, "name": name.upper(), "mobile": mobile, "dob_digits": dob_digits, "dob": dob_fmt, "gender": gender_raw if gender_raw in ("Male", "Female", "Others") else "", "community": comm, "pstm": pstm_raw if pstm_raw in ("Yes", "No") else ""})
    except Exception: pass
    return parsed_list

def build_candidates_lookup(active_layout, cand_csv_path):
    lookup = dict(active_layout.get("candidates_map", {}))
    for item in parse_candidates_csv_file(cand_csv_path):
        lookup[item["reg_no"]] = {k: item[k] for k in ("name", "mobile", "dob", "gender", "community", "pstm")}
    return lookup

def lookup_name_by_mobile(mobile_str, candidates_lookup):
    m10 = clean_10_digit_mobile(mobile_str)
    if not m10 or not candidates_lookup: return ""
    for _, info in candidates_lookup.items():
        if clean_10_digit_mobile(info.get("mobile", "")) == m10 and str(info.get("name", "")).strip():
            return str(info["name"]).strip().upper()
    return ""

def load_history(history_file):
    lock = get_bg_scan_store()["file_lock"]
    with lock:
        if os.path.exists(history_file):
            try:
                with open(history_file, "r", encoding="utf-8") as f: return json.load(f)
            except Exception: return []
        return []

def save_history(history_file, records, test_id="", test_name="", exam_date="", sync_cloud=True, webhook_url=None, folder_id=None, allow_empty=False):
    lock = get_bg_scan_store()["file_lock"]
    with lock:
        with open(history_file, "w", encoding="utf-8") as f:
            json.dump(records, f, indent=2, ensure_ascii=False)
    if test_id and sync_cloud and is_gdrive_backup_enabled():
        try:
            sync_test_to_gdrive(
                test_id, test_name or test_id, exam_date, records,
                webhook_url=webhook_url, folder_id=folder_id,
                allow_empty_history=allow_empty
            )
        except Exception:
            pass

def upsert_scan_record(test_dir, history_file, scan_id, reg_no, cand_name, summary, annotated_img, name_strip_img, settings_sig, test_id="", test_name="", exam_date="", sync_cloud=True, webhook_url=None, folder_id=None):
    img_filename, strip_filename, audit_filename = f"scan_{scan_id}.jpg", f"name_{scan_id}.jpg", f"audit_{scan_id}.csv"
    h, w = annotated_img.shape[:2]
    save_img = cv2.resize(annotated_img, (1000, int(h * 1000.0 / w))) if w > 1000 else annotated_img
    cv2.imwrite(os.path.join(test_dir, img_filename), save_img, [int(cv2.IMWRITE_JPEG_QUALITY), 82])
    if name_strip_img is not None and name_strip_img.size > 0:
        cv2.imwrite(os.path.join(test_dir, strip_filename), name_strip_img, [int(cv2.IMWRITE_JPEG_QUALITY), 90])
    else:
        strip_filename = ""
    pd.DataFrame(summary["Details"]).to_csv(os.path.join(test_dir, audit_filename), index=False)

    new_mob_10 = clean_10_digit_mobile(summary.get("Mobile_No", ""))
    new_record = {
        "id": scan_id, "Reg No": reg_no, "Candidate Name": cand_name, "Mobile No": summary["Mobile_No"], "Date of Birth": summary["DOB"],
        "Gender": summary.get("Gender", ""), "Community": summary["Community"], "PSTM": summary["PSTM"],
        "Scanned Time": datetime.now().strftime("%d-%m-%Y %I:%M %p"), "Total Questions": summary["Total_Questions"],
        "Correct": summary["Correct"], "Invalid / Grace": summary.get("Invalid_Grace", 0), "Wrong": summary["Wrong"], "Double Shaded": summary["Double_Shaded"],
        "Total Incorrect": summary["Total_Incorrect"], "Option E": summary["Option_E"], "Unanswered": summary["Unanswered"],
        "Total Marks": summary["Marks"], "img_file": img_filename, "strip_file": strip_filename, "audit_file": audit_filename, "settings_sig": settings_sig
    }

    lock = get_bg_scan_store()["file_lock"]
    with lock:
        records = load_history(history_file)
        matched_idx, prev_rec_snapshot, same_mobile_existing = None, None, None
        for idx, rec in enumerate(records):
            if rec["id"] == scan_id:
                matched_idx, prev_rec_snapshot = idx, dict(rec)
                break
        if matched_idx is None and new_mob_10:
            for rec in records:
                if clean_10_digit_mobile(rec.get("Mobile No", "")) == new_mob_10:
                    same_mobile_existing = dict(rec)
                    break

        dup_info = None
        if matched_idx is not None and prev_rec_snapshot is not None:
            for fk in ("Reg No", "Candidate Name", "Mobile No", "Date of Birth", "Gender", "Community", "PSTM"):
                if not new_record[fk] and prev_rec_snapshot.get(fk):
                    new_record[fk] = prev_rec_snapshot[fk]
            records[matched_idx] = new_record
            dup_info = {"type": "same_image", "mobile": new_mob_10 or new_record["Mobile No"] or "-", "reg_no": new_record["Reg No"] or "-", "name": new_record["Candidate Name"] or "பெயர் உள்ளிடவில்லை", "prev_time": prev_rec_snapshot.get("Scanned Time", "-"), "prev_marks": prev_rec_snapshot.get("Total Marks", 0)}
        else:
            records.insert(0, new_record)
            if same_mobile_existing is not None:
                dup_info = {"type": "same_mobile", "mobile": new_mob_10, "reg_no": same_mobile_existing.get("Reg No") or "-", "name": same_mobile_existing.get("Candidate Name") or "பெயர் உள்ளிடவில்லை", "prev_time": same_mobile_existing.get("Scanned Time", "-"), "prev_marks": same_mobile_existing.get("Total Marks", 0)}
        save_history(history_file, records, sync_cloud=False)
        records_snapshot = list(records)

    if test_id and sync_cloud and is_gdrive_backup_enabled():
        try: sync_test_to_gdrive(test_id, test_name or test_id, exam_date, records_snapshot, webhook_url=webhook_url, folder_id=folder_id)
        except Exception: pass
    return new_record, dup_info

def update_candidate_info(history_file, scan_id, new_reg, new_name, new_mobile, new_dob, new_gender, new_comm, new_pstm, test_id="", test_name="", exam_date=""):
    lock = get_bg_scan_store()["file_lock"]
    updated_snapshot = None
    with lock:
        records = load_history(history_file)
        for rec in records:
            if str(rec.get("id")) == str(scan_id):
                rec.update({"Reg No": str(new_reg or "").strip(), "Candidate Name": str(new_name or "").strip(), "Mobile No": str(new_mobile or "").strip(), "Date of Birth": str(new_dob or "").strip(), "Gender": str(new_gender or "").strip(), "Community": str(new_comm or "").strip(), "PSTM": str(new_pstm or "").strip()})
                save_history(history_file, records, sync_cloud=False)
                updated_snapshot = list(records)
                break
    if updated_snapshot is not None:
        if test_id and is_gdrive_backup_enabled():
            try: sync_test_to_gdrive(test_id, test_name or test_id, exam_date, updated_snapshot)
            except Exception: pass
        return True
    return False

def delete_scan_record(test_dir, history_file, scan_id, test_id="", test_name="", exam_date=""):
    lock = get_bg_scan_store()["file_lock"]
    with lock:
        remaining = []
        for rec in load_history(history_file):
            if rec["id"] == scan_id:
                for k in ("img_file", "strip_file", "audit_file"):
                    fp = os.path.join(test_dir, rec.get(k, ""))
                    if rec.get(k) and os.path.isfile(fp): os.remove(fp)
            else:
                remaining.append(rec)
        save_history(history_file, remaining, sync_cloud=False)
        rem_snapshot = list(remaining)
    if test_id and is_gdrive_backup_enabled():
        try: sync_test_to_gdrive(test_id, test_name or test_id, exam_date, rem_snapshot, allow_empty_history=True)
        except Exception: pass

def clear_test_history(test_dir, history_file, test_id="", test_name="", exam_date=""):
    lock = get_bg_scan_store()["file_lock"]
    with lock:
        for rec in load_history(history_file):
            for k in ("img_file", "strip_file", "audit_file"):
                fp = os.path.join(test_dir, rec.get(k, ""))
                if rec.get(k) and os.path.isfile(fp): os.remove(fp)
        save_history(history_file, [], sync_cloud=False)
    if test_id and is_gdrive_backup_enabled():
        try: sync_test_to_gdrive(test_id, test_name or test_id, exam_date, [], allow_empty_history=True)
        except Exception: pass

def reevaluate_saved_scans_from_audit(test_dir, history_file, answer_key, marks_per_q=1.5, invalid_questions=None, test_id="", test_name="", exam_date=""):
    """Re-evaluate all saved OMR scans from their audit CSV files when Answer Key / Marks / Grace Qs change."""
    if not answer_key:
        return 0
    inv_set = set(invalid_questions or [])
    lock = get_bg_scan_store()["file_lock"]
    updated_cnt = 0
    records_snapshot = None

    with lock:
        records = load_history(history_file)
        if not records:
            return 0
        for rec in records:
            audit_fname = str(rec.get("audit_file", "")).strip()
            ap = os.path.join(test_dir, audit_fname) if audit_fname else ""
            if not audit_fname or not os.path.isfile(ap):
                continue
            try:
                df_a = pd.read_csv(ap).fillna("")
                if "Question" not in df_a.columns or "Marked" not in df_a.columns:
                    continue
                correct_cnt = invalid_cnt = wrong_cnt = double_cnt = opt_e_cnt = unanswered_cnt = 0
                new_keys, new_statuses = [], []
                for _, row in df_a.iterrows():
                    q_num = int(float(row["Question"]))
                    marked = str(row["Marked"]).strip()
                    correct_ans = answer_key.get(q_num, "")
                    is_invalid_q = (q_num in inv_set) or (correct_ans in ("INVALID", "*", "GRACE", "ALL", "CANCELLED"))

                    if is_invalid_q:
                        invalid_cnt += 1
                        status = "Invalid (Grace Mark)"
                    elif marked in ("", "None", "nan"):
                        unanswered_cnt += 1
                        status = "Unanswered"
                    elif "," in marked:
                        double_cnt += 1
                        status = "Double-Shaded (Wrong)"
                    elif marked == "E":
                        opt_e_cnt += 1
                        status = "Option E"
                    elif marked == correct_ans:
                        correct_cnt += 1
                        status = "Correct"
                    else:
                        wrong_cnt += 1
                        status = "Wrong"

                    new_keys.append("INVALID" if is_invalid_q else correct_ans)
                    new_statuses.append(status)

                df_a["Answer_Key"] = new_keys
                df_a["Status"] = new_statuses
                df_a.to_csv(ap, index=False)

                rec["Correct"] = correct_cnt
                rec["Invalid / Grace"] = invalid_cnt
                rec["Wrong"] = wrong_cnt
                rec["Double Shaded"] = double_cnt
                rec["Total Incorrect"] = wrong_cnt + double_cnt
                rec["Option E"] = opt_e_cnt
                rec["Unanswered"] = unanswered_cnt
                rec["Total Marks"] = round((correct_cnt + invalid_cnt) * float(marks_per_q), 2)
                updated_cnt += 1
            except Exception:
                continue

        if updated_cnt > 0:
            save_history(history_file, records, sync_cloud=False)
            records_snapshot = list(records)

    if updated_cnt > 0 and test_id and is_gdrive_backup_enabled() and records_snapshot is not None:
        try:
            sync_test_to_gdrive(test_id, test_name or test_id, exam_date, records_snapshot)
        except Exception:
            pass
    return updated_cnt

# ==========================================================
# Camera Capture & WhatsApp Desk
# ==========================================================
def sync_uploader_capture_attribute(enable_camera):
    components.html(f"""<!DOCTYPE html><html><body><script>const u={'true' if enable_camera else 'false'};function a(){{try{{for(const i of window.parent.document.querySelectorAll('input[type="file"]')){{if(i.closest('section[data-testid="stSidebar"]'))continue;if(u){{i.setAttribute("accept","image/*");i.setAttribute("capture","environment")}}else{{i.setAttribute("accept","image/jpeg,image/png,image/jpg,application/pdf,.pdf");i.removeAttribute("capture")}}}}}}catch(e){{}}}}a();try{{new MutationObserver(a).observe(window.parent.document.body,{{childList:true,subtree:true}})}}catch(e){{}}</script></body></html>""", height=0, scrolling=False)
def normalize_indian_phone(raw_mob):
    ten = clean_10_digit_mobile(raw_mob)
    return f"91{ten}" if ten else ""

def build_whatsapp_result_url(rec, test_name, exam_date="", rank=None, total_q=200, marks_per_q=1.5, extra_note=""):
    phone = normalize_indian_phone(rec.get("Mobile No", ""))
    if not phone: return None
    q_cnt = int(rec.get("Total Questions") or total_q)
    max_marks = round(q_cnt * marks_per_q, 2)
    date_line = f"*Exam Date:* {exam_date.strip()}\n" if str(exam_date or "").strip() else ""
    reg_line = f"*Reg No:* {rec['Reg No']}\n" if rec.get("Reg No", "").strip() else ""
    rank_line = f"*Rank:* {rank}\n" if rank is not None else ""
    grace_cnt = int(rec.get("Invalid / Grace", 0) or 0)
    grace_txt = f" | Grace: {grace_cnt}" if grace_cnt > 0 else ""
    note_line = f"\n_{extra_note.strip()}_" if extra_note.strip() else ""
    msg = f"*District Employment & Career Guidance Centre, Coimbatore - 29*\n*Exam:* {test_name}\n{date_line}{reg_line}*Name:* {rec.get('Candidate Name','').strip() or 'Candidate'}\n{rank_line}*Marks:* {rec['Total Marks']} / {max_marks}\nCorrect: {rec['Correct']}{grace_txt} | Wrong: {rec['Total Incorrect']} | Unanswered: {rec['Unanswered']}{note_line}"
    return f"https://web.whatsapp.com/send?phone={phone}&text={quote(msg)}"

def render_single_persistent_whatsapp_button(test_id, rec, wa_url):
    if not wa_url: return
    components.html(f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>body{{margin:0;padding:2px 0;font-family:system-ui,Arial,sans-serif}}.wa-btn{{display:block;width:100%;box-sizing:border-box;text-align:center;padding:10px 14px;border-radius:10px;font-size:14px;font-weight:700;text-decoration:none;color:#fff;background:#16a34a}}.wa-btn.resent{{background:#475569}}</style></head><body><a id="w" class="wa-btn" target="DECGC_WA_SENDER" onclick="m()">📲 Send Result on WhatsApp</a><script>const k={json.dumps(f"decgc_wa_sent_{test_id}_{rec['id']}")},u={json.dumps(wa_url)},mb={json.dumps(clean_10_digit_mobile(rec.get('Mobile No','')))},e=document.getElementById("w");e.href=u;function r(){{let s=false;try{{s=localStorage.getItem(k)==="1"}}catch(x){{}}e.className=s?"wa-btn resent":"wa-btn";e.innerText=(s?"✅ Sent — Resend on WhatsApp (":"📲 Send Result on WhatsApp (")+mb+")"}}function m(){{try{{localStorage.setItem(k,"1")}}catch(x){{}}setTimeout(r,100);return true}}r();</script></body></html>""", height=48, scrolling=False)

def render_bulk_whatsapp_launcher(test_id, records, test_name, exam_date, total_q, marks_per_q, extra_note=""):
    ranked_sorted = sorted(records, key=lambda x: (x["Total Marks"], x["Correct"]), reverse=True)
    rank_lookup = {r["id"]: idx + 1 for idx, r in enumerate(ranked_sorted)}
    queue_items, skipped_count = [], 0
    for rec in ranked_sorted:
        wa_url = build_whatsapp_result_url(rec, test_name, exam_date=exam_date, rank=rank_lookup.get(rec["id"]), total_q=total_q, marks_per_q=marks_per_q, extra_note=extra_note)
        if wa_url:
            queue_items.append({"id": rec["id"], "rank": rank_lookup.get(rec["id"], "-"), "reg": rec.get("Reg No", "-") or "-", "name": rec.get("Candidate Name", "").strip() or "Candidate", "mobile": clean_10_digit_mobile(rec.get("Mobile No", "")), "marks": rec.get("Total Marks", 0), "url": wa_url})
        else: skipped_count += 1
    if not queue_items:
        st.warning("சரியான 10 இலக்க Mobile Number கொண்ட மாணவர்கள் யாரும் இல்லை."); return
    if skipped_count > 0:
        st.caption(f"ℹ️ {skipped_count} பதிவுகளில் சரியான 10 இலக்க Mobile Number இல்லாததால் பட்டியலில் சேர்க்கப்படவில்லை.")
    items_json = json.dumps(queue_items, ensure_ascii=False).replace("</", "<\\/")
    html_code = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
body{{font-family:system-ui,Arial,sans-serif;margin:0;padding:12px;background:#f4f7fb;color:#0f172a}}.toolbar{{display:flex;flex-wrap:wrap;gap:8px;align-items:center;background:#fff;padding:12px;border-radius:12px;border:1px solid #d8e2ee;margin-bottom:10px}}.btn{{border:none;border-radius:8px;padding:9px 14px;font-size:13px;font-weight:600;cursor:pointer;text-decoration:none;display:inline-flex;align-items:center;gap:5px}}.btn:disabled{{opacity:.45;cursor:not-allowed}}.btn-next{{background:#15803d;color:#fff}}.btn-bulk{{background:#0f294a;color:#fff}}.btn-pause{{background:#d97706;color:#fff}}.btn-stop{{background:#dc2626;color:#fff}}.btn-reset{{background:#e2e8f0;color:#334155}}.btn-single{{background:#15803d;color:#fff;padding:5px 11px;font-size:12.5px;border-radius:6px;text-decoration:none;display:inline-block;font-weight:600}}.btn-single.sent{{background:#64748b}}select{{padding:7px 9px;border-radius:7px;border:1px solid #cbd5e1;font-size:12.5px;background:#fff}}.status-bar{{font-size:13px;font-weight:700;color:#0f294a;margin-left:auto}}.tip{{font-size:12px;color:#0f294a;margin-bottom:10px;background:#eaf0f7;border:1px solid #c7d6ea;padding:8px 11px;border-radius:8px}}.popup-alert{{display:none;font-size:12.5px;color:#991b1b;margin-bottom:10px;background:#fef2f2;border:1px solid #fecaca;padding:8px 11px;border-radius:8px;font-weight:600}}.table-wrap{{max-height:290px;overflow-y:auto;background:#fff;border:1px solid #d8e2ee;border-radius:12px}}table{{width:100%;border-collapse:collapse;font-size:13px}}th,td{{padding:8px 10px;text-align:left;border-bottom:1px solid #f1f5f9}}th{{background:#f4f7fb;position:sticky;top:0;font-weight:700;color:#0f294a}}tr.row-sent{{background:#f0fdf4}}tr.row-active{{background:#fef3c7}}.badge{{padding:3px 8px;border-radius:999px;font-size:11.5px;font-weight:600}}.badge-pending{{background:#e2e8f0;color:#475569}}.badge-sent{{background:#dcfce7;color:#15803d}}
</style></head><body>
<div class="toolbar"><a id="nextStepBtn" class="btn btn-next" href="{queue_items[0]['url']}" target="DECGC_WA_SENDER" onclick="handleNextClick()">⏭️ Send Next</a>
<button id="startBtn" class="btn btn-bulk" onclick="startBulkSend()">🚀 Auto-Open All</button>
<button id="pauseBtn" class="btn btn-pause" onclick="togglePause()" disabled>⏸ Pause</button>
<button id="stopBtn" class="btn btn-stop" onclick="stopBulkSend()" disabled>⏹ Stop</button>
<button class="btn btn-reset" onclick="resetStatuses()">Reset</button>
<label style="font-size:12px;color:#475569;">Delay: <select id="delaySel"><option value="4000">4 sec</option><option value="6000" selected>6 sec</option><option value="9000">9 sec</option></select></label>
<div class="status-bar" id="progressText">Sent: 0 / {len(queue_items)}</div></div>
<div id="popupWarn" class="popup-alert">⚠️ Pop-up Blocker தடுத்துள்ளது! பச்சை நிற <b>"⏭️ Send Next"</b> பட்டனை கிளிக் செய்தால் ஒரே Tab-க்குள் திறக்கும்.</div>
<div class="tip">💡 <b>ஒரே Tab-ல் திறக்க:</b> பழைய WhatsApp Web Tab-ஐ Close செய்துவிட்டு முதல் மாணவருக்கு <b>Send</b> அழுத்தவும்; அதன்பிறகு அனைவரும் ஒரே Tab-க்குள் திறப்பார்கள்.</div>
<div class="table-wrap"><table><thead><tr><th>Rank</th><th>Reg No</th><th>Candidate Name</th><th>Mobile No</th><th>Marks</th><th>Status</th><th>Individual Send</th></tr></thead><tbody id="candBody"></tbody></table></div>
<script>
const testId={json.dumps(test_id)},candidates={items_json};let timerId=null,currentIndex=0,isPaused=false,activeRow=-1;
const gKey=i=>"decgc_wa_sent_"+testId+"_"+candidates[i].id;
const isSent=i=>{{try{{return localStorage.getItem(gKey(i))==="1"}}catch(e){{return false}}}};
const setSent=(i,v)=>{{try{{v?localStorage.setItem(gKey(i),"1"):localStorage.removeItem(gKey(i))}}catch(e){{}}}};
function findNext(s){{for(let i=s;i<candidates.length;i++)if(!isSent(i))return i;for(let i=0;i<candidates.length;i++)if(!isSent(i))return i;return -1}}
function updNext(){{const b=document.getElementById("nextStepBtn"),n=findNext(0);if(n===-1){{b.innerText="✅ All Sent ("+candidates.length+"/"+candidates.length+")";b.style.background="#64748b";b.removeAttribute("href")}}else{{const c=candidates[n];b.href=c.url;b.style.background="#16a34a";b.innerText=`⏭️ Send Next (${{n+1}}/${{candidates.length}}: ${{c.name}})`}}}}
function renderTable(){{const tb=document.getElementById("candBody");tb.innerHTML="";let sc=0;candidates.forEach((c,i)=>{{const s=isSent(i);if(s)sc++;const tr=document.createElement("tr");tr.className=i===activeRow?"row-active":(s?"row-sent":"");tr.innerHTML=`<td><b>#${{c.rank}}</b></td><td>${{c.reg}}</td><td><b>${{c.name}}</b></td><td>${{c.mobile}}</td><td><b>${{c.marks}}</b></td><td><span class="badge ${{s?'badge-sent':'badge-pending'}}">${{s?'Sent ✅':'Pending'}}</span></td><td><a class="btn-single ${{s?'sent':''}}" href="${{c.url}}" target="DECGC_WA_SENDER" onclick="markSingle(${{i}})">${{s?'📲 Resend':'📲 Send'}}</a></td>`;tb.appendChild(tr)}});document.getElementById("progressText").innerText=`Sent: ${{sc}} / ${{candidates.length}}`;updNext()}}
function handleNextClick(){{const n=findNext(0);if(n===-1)return false;activeRow=n;setSent(n,true);setTimeout(renderTable,120);return true}}
function markSingle(i){{activeRow=i;setSent(i,true);setTimeout(renderTable,120);return true}}
function openAuto(i){{if(i<0||i>=candidates.length)return false;const w=window.open(candidates[i].url,"DECGC_WA_SENDER");if(!w||w.closed||typeof w.closed==="undefined"){{document.getElementById("popupWarn").style.display="block";stopBulkSend();return false}}activeRow=i;setSent(i,true);renderTable();return true}}
function startBulkSend(){{if(timerId)clearInterval(timerId);document.getElementById("popupWarn").style.display="none";isPaused=false;document.getElementById("startBtn").disabled=true;document.getElementById("pauseBtn").disabled=false;document.getElementById("pauseBtn").innerText="⏸ Pause";document.getElementById("stopBtn").disabled=false;const f=findNext(0);if(f===-1){{alert("அனைத்து மாணவர்களுக்கும் ஏற்கனவே அனுப்பப்பட்டுவிட்டது!");stopBulkSend();return}}currentIndex=f;if(!openAuto(currentIndex))return;timerId=setInterval(()=>{{if(isPaused)return;const n=findNext(currentIndex+1);if(n===-1){{stopBulkSend();document.getElementById("progressText").innerText=`Completed: ${{candidates.length}} / ${{candidates.length}} ✅`;return}}currentIndex=n;openAuto(currentIndex)}},parseInt(document.getElementById("delaySel").value,10))}}
function togglePause(){{isPaused=!isPaused;document.getElementById("pauseBtn").innerText=isPaused?"▶ Resume":"⏸ Pause"}}
function stopBulkSend(){{if(timerId){{clearInterval(timerId);timerId=null}}isPaused=false;activeRow=-1;document.getElementById("startBtn").disabled=false;document.getElementById("pauseBtn").disabled=true;document.getElementById("pauseBtn").innerText="⏸ Pause";document.getElementById("stopBtn").disabled=true;renderTable()}}
function resetStatuses(){{if(!confirm("அனைத்து Sent பதிவுகளையும் அழித்து மீண்டும் Pending-ஆக மாற்றவா?"))return;stopBulkSend();document.getElementById("popupWarn").style.display="none";for(let i=0;i<candidates.length;i++)setSent(i,false);renderTable()}}
renderTable();
</script></body></html>"""
    components.html(html_code, height=min(515, 225 + len(queue_items) * 44), scrolling=False)

def generate_pc_autosender_script(records, test_name, exam_date, total_q, marks_per_q, extra_note=""):
    ranked_sorted = sorted(records, key=lambda x: (x["Total Marks"], x["Correct"]), reverse=True)
    payload_list = []
    for rank_idx, rec in enumerate(ranked_sorted, 1):
        phone = normalize_indian_phone(rec.get("Mobile No", ""))
        if not phone: continue
        q_cnt = int(rec.get("Total Questions") or total_q)
        max_marks = round(q_cnt * marks_per_q, 2)
        date_line = f"*Exam Date:* {exam_date.strip()}\n" if str(exam_date or "").strip() else ""
        reg_line = f"Reg No: {rec['Reg No']}\n" if rec.get("Reg No", "").strip() else ""
        name_val = rec.get("Candidate Name", "").strip() or "Candidate"
        grace_cnt = int(rec.get("Invalid / Grace", 0) or 0)
        grace_txt = f" | Grace: {grace_cnt}" if grace_cnt > 0 else ""
        note_line = f"\n_{extra_note.strip()}_" if extra_note.strip() else ""
        msg = f"*District Employment & Career Guidance Centre, Coimbatore - 29*\n*Exam:* {test_name}\n{date_line}{reg_line}*Name:* {name_val}\n*Rank:* {rank_idx}\n*Marks:* {rec['Total Marks']} / {max_marks}\nCorrect: {rec['Correct']}{grace_txt} | Wrong: {rec['Total Incorrect']} | Unanswered: {rec['Unanswered']}{note_line}"
        payload_list.append({"phone": phone, "name": name_val, "msg": msg})
    return f'''import time
from urllib.parse import quote
try:
    import pyautogui, pyperclip
except ImportError:
    print("முதலில் 'python -m pip install pyautogui pyperclip' Run செய்யவும்.")
    raise SystemExit(1)
CANDIDATES = {json.dumps(payload_list, ensure_ascii=False, indent=2)}
WAIT_LOAD_SEC, GAP_SEC = 15, 2
pyautogui.FAILSAFE = True
sw, sh = pyautogui.size()
print("5 வினாடிகளில் தொடங்கும்... Chrome-ல் திறந்திருக்கும் ஒரே WhatsApp Web Tab-ஐ திரையில் காட்டவும்.")
time.sleep(5)
pyautogui.click(sw // 2, sh // 2)
time.sleep(0.5)
for idx, item in enumerate(CANDIDATES, 1):
    url = f"https://web.whatsapp.com/send?phone={{item['phone']}}&text={{quote(item['msg'])}}"
    print(f"[{{idx}}/{{len(CANDIDATES)}}] அனுப்பப்படுகிறது: {{item['name']}} ({{item['phone']}})")
    pyperclip.copy(url)
    pyautogui.hotkey("ctrl", "l")
    time.sleep(0.3)
    pyautogui.hotkey("ctrl", "v")
    time.sleep(0.3)
    pyautogui.press("enter")
    time.sleep(WAIT_LOAD_SEC)
    pyautogui.click(int(sw * 0.55), int(sh * 0.91))
    time.sleep(0.5)
    pyautogui.press("enter")
    time.sleep(GAP_SEC)
print("முடிந்தது!")
'''

# ==========================================================
# OpenCV OMR Detection & Evaluation Engine
# ==========================================================
def decode_candidate_barcode(warped, active_layout, candidates_lookup):
    gray_warped = cv2.cvtColor(warped, cv2.COLOR_BGR2GRAY)
    raw_text = ""
    bc_box = active_layout.get("barcode_box_mm")
    if bc_box:
        x1, x2 = max(0, int(round((bc_box["x"] + 3.4) * PX_PER_MM))), min(WARP_W, int(round((bc_box["x"] + 13.6) * PX_PER_MM)))
        y1, y2 = max(0, int(round((bc_box["y"] + 5.0) * PX_PER_MM))), min(WARP_H, int(round((bc_box["y"] + bc_box["h"] - 0.8) * PX_PER_MM)))
        roi = gray_warped[y1:y2, x1:x2]
        if roi.size > 0:
            raw_text = _decode_1d_profile_code128(np.median(roi, axis=1)) or _decode_1d_profile_code128(np.mean(roi, axis=1))
    if not raw_text and active_layout.get("barcode_bars_mm"):
        bb = active_layout["barcode_bars_mm"]
        roi = gray_warped[max(0, int(round((bb["y"] - 3.5) * PX_PER_MM))):min(WARP_H, int(round((bb["y"] + bb["h"] + 3.5) * PX_PER_MM))), max(0, int(round((bb["x"] + 1.2) * PX_PER_MM))):min(WARP_W, int(round((bb["x"] + bb["w"] - 1.2) * PX_PER_MM)))]
        if roi.size > 0: raw_text = _decode_1d_profile_code128(np.median(roi, axis=1))
    if not raw_text: return {}
    raw_text = raw_text.strip().upper()
    if raw_text.startswith("BC|"):
        p = raw_text.split("|")
        dob_r = p[4].strip() if len(p) > 4 else ""
        return {"reg_no": p[1].strip() if len(p) > 1 else "", "name": p[2].strip() if len(p) > 2 else "", "mobile": clean_10_digit_mobile(p[3]) if len(p) > 3 else "", "dob": f"{dob_r[0:2]}/{dob_r[2:4]}/{dob_r[4:8]}" if len(dob_r) == 8 and dob_r.isdigit() else dob_r, "gender": p[7].strip() if len(p) > 7 else "", "community": p[5].strip() if len(p) > 5 else "", "pstm": p[6].strip() if len(p) > 6 else ""}
    info = candidates_lookup.get(raw_text, {})
    return {"reg_no": raw_text, "name": info.get("name", ""), "mobile": clean_10_digit_mobile(info.get("mobile", "")), "dob": info.get("dob", ""), "gender": info.get("gender", ""), "community": info.get("community", ""), "pstm": info.get("pstm", "")}

def order_quad(pts):
    pts = np.array(pts, dtype=np.float32)
    s, diff = pts.sum(axis=1), np.diff(pts, axis=1).flatten()
    return np.array([pts[np.argmin(s)], pts[np.argmin(diff)], pts[np.argmax(diff)], pts[np.argmax(s)]], dtype=np.float32)

def find_corner_markers(image):
    orig_h, orig_w = image.shape[:2]
    scale = 1600.0 / max(orig_h, orig_w) if max(orig_h, orig_w) > 1600 else 1.0
    work = cv2.resize(image, (int(orig_w * scale), int(orig_h * scale))) if scale != 1.0 else image.copy()
    h, w = work.shape[:2]
    blur = cv2.GaussianBlur(cv2.cvtColor(work, cv2.COLOR_BGR2GRAY), (5, 5), 0)
    thresh = cv2.morphologyEx(cv2.adaptiveThreshold(blur, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, max(31, int(min(h, w) * 0.06) | 1), 18), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3)))
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    img_area = w * h
    q_cands = {"TL": [], "TR": [], "BL": [], "BR": []}

    for cnt in contours:
        area = cv2.contourArea(cnt)
        if not (0.00010 * img_area < area < 0.035 * img_area):
            continue
        x, y, bw, bh = cv2.boundingRect(cnt)
        if bw < 5 or bh < 5:
            continue
        ratio_wh = bw / float(bh)
        fill = area / float(bw * bh)
        cand = None

        # 1. சுத்தமான தனி சதுர மூலை (TL, TR மற்றும் ஒட்டாத BL, BR)
        if 0.76 <= ratio_wh <= 1.45 and fill > 0.70 and area < 0.025 * img_area:
            M = cv2.moments(cnt)
            if M["m00"] != 0:
                cand = (M["m10"] / M["m00"], M["m01"] / M["m00"], area)

        # 2. Timing Mark ஒட்டிய நீளமான மூலை சதுரத்திலிருந்து சதுரத்தை மட்டும் துல்லியமாகப் பிரித்தெடுத்தல்
        elif 0.20 <= ratio_wh < 0.85:
            is_bottom = (y + bh * 0.5) > (h * 0.5)
            sq_y1 = max(0, y + bh - bw) if is_bottom else y
            sq_y2 = y + bh if is_bottom else min(h, y + bw)
            sub = thresh[sq_y1:sq_y2, x:x + bw]
            sq_area = float(bw * bw)
            if sub.size > 0 and (0.00010 * img_area < sq_area < 0.025 * img_area):
                if (cv2.countNonZero(sub) / float(sub.size)) >= 0.68:
                    cx = x + bw / 2.0
                    cy = ((y + bh) - bw / 2.0) if is_bottom else (y + bw / 2.0)
                    cand = (cx, cy, sq_area)

        if cand is None:
            continue

        cx, cy, _ = cand
        if cx < w * 0.45 and cy < h * 0.45:
            q_cands["TL"].append(cand)
        elif cx > w * 0.55 and cy < h * 0.45:
            q_cands["TR"].append(cand)
        elif cx < w * 0.45 and cy > h * 0.55:
            q_cands["BL"].append(cand)
        elif cx > w * 0.55 and cy > h * 0.55:
            q_cands["BR"].append(cand)

    if any(len(v) == 0 for v in q_cands.values()):
        return None

    for k in q_cands:
        q_cands[k] = sorted(q_cands[k], key=lambda c: c[2], reverse=True)[:6]

    best_quad, best_score = None, -1
    for c_tl in q_cands["TL"]:
        for c_tr in q_cands["TR"]:
            for c_bl in q_cands["BL"]:
                for c_br in q_cands["BR"]:
                    comb = (c_tl, c_tr, c_bl, c_br)
                    quad = order_quad([(c[0], c[1]) for c in comb])
                    tl, tr, bl, br = quad
                    top_w, bot_w = np.linalg.norm(tr - tl), np.linalg.norm(br - bl)
                    left_h, right_h = np.linalg.norm(bl - tl), np.linalg.norm(br - tr)
                    if min(top_w, bot_w, left_h, right_h) < 0.25 * min(w, h):
                        continue
                    if abs(top_w - bot_w) / max(top_w, bot_w) > 0.18 or abs(left_h - right_h) / max(left_h, right_h) > 0.18:
                        continue
                    avg_w, avg_h = (top_w + bot_w) / 2.0, (left_h + right_h) / 2.0
                    ratio = avg_w / avg_h
                    if 0.48 <= ratio <= 0.88:
                        areas = [c[2] for c in comb]
                        consistency = min(areas) / max(areas)
                        if consistency < 0.42:
                            continue
                        score = (avg_w * avg_h) * (1.0 - abs(ratio - EXPECTED_ASPECT)) * consistency
                        if score > best_score:
                            best_score, best_quad = score, quad

    return None if best_quad is None else best_quad / scale
def check_capsule_fill(thresh, cx, cy, hw_px, hh_px):
    y1, y2, x1, x2 = max(0, cy - hh_px), min(thresh.shape[0], cy + hh_px + 1), max(0, cx - hw_px), min(thresh.shape[1], cx + hw_px + 1)
    roi = thresh[y1:y2, x1:x2]
    if roi.size == 0: return 0.0
    mask = np.zeros(roi.shape, dtype=np.uint8)
    lcx, lcy, r = cx - x1, cy - y1, max(2, hh_px)
    dx = max(0, hw_px - r)
    if dx > 0: cv2.rectangle(mask, (lcx - dx, lcy - r), (lcx + dx, lcy + r), 255, -1)
    cv2.circle(mask, (lcx - dx, lcy), r, 255, -1); cv2.circle(mask, (lcx + dx, lcy), r, 255, -1)
    total_px = cv2.countNonZero(mask)
    return cv2.countNonZero(cv2.bitwise_and(roi, roi, mask=mask)) / float(total_px) if total_px > 0 else 0.0

def draw_capsule(img, center, hw_px, hh_px, color, thickness=3):
    cx, cy = center; r = max(2, hh_px); dx = max(0, hw_px - r)
    if dx > 0:
        cv2.line(img, (cx - dx, cy - r), (cx + dx, cy - r), color, thickness)
        cv2.line(img, (cx - dx, cy + r), (cx + dx, cy + r), color, thickness)
    cv2.ellipse(img, (cx - dx, cy), (r, r), 0, 90, 270, color, thickness)
    cv2.ellipse(img, (cx + dx, cy), (r, r), 0, 270, 450, color, thickness)

def read_digit_columns(thresh, annotated, digit_cols_spec, eval_hw, eval_hh, draw_hw, draw_hh, fill_threshold):
    chars, any_shaded = [], False
    for col_map in digit_cols_spec:
        shaded = [(ds, (int(round(mx * PX_PER_MM)), int(round(my * PX_PER_MM)))) for ds, (mx, my) in col_map.items() if check_capsule_fill(thresh, int(round(mx * PX_PER_MM)), int(round(my * PX_PER_MM)), eval_hw, eval_hh) >= fill_threshold]
        if len(shaded) == 1: any_shaded = True; chars.append(shaded[0][0]); draw_capsule(annotated, shaded[0][1], draw_hw, draw_hh, (0, 200, 0), 3)
        elif len(shaded) > 1:
            any_shaded = True; chars.append("?")
            for _, pt in shaded: draw_capsule(annotated, pt, draw_hw, draw_hh, (0, 140, 255), 3)
        else: chars.append("_")
    return "".join(chars) if any_shaded else ""

def _read_single_group(thresh, annotated, group_dict, w_mm, h_mm, inner_factor, fill_threshold):
    hw = max(5, int(round((w_mm / 2.0) * PX_PER_MM * inner_factor)))
    hh = max(4, int(round((h_mm / 2.0) * PX_PER_MM * inner_factor)))
    dhw, dhh = int(round((w_mm / 2.0) * PX_PER_MM)) + 3, int(round((h_mm / 2.0) * PX_PER_MM)) + 3
    marks = [(lbl, (int(round(mx * PX_PER_MM)), int(round(my * PX_PER_MM)))) for lbl, (mx, my) in group_dict.items() if check_capsule_fill(thresh, int(round(mx * PX_PER_MM)), int(round(my * PX_PER_MM)), hw, hh) >= fill_threshold]
    if len(marks) == 1:
        draw_capsule(annotated, marks[0][1], dhw, dhh, (0, 200, 0), 3); return marks[0][0]
    if len(marks) > 1:
        for _, pt in marks: draw_capsule(annotated, pt, dhw, dhh, (0, 140, 255), 3)
        return ",".join(m[0] for m in marks)
    return ""

def evaluate_omr(image, answer_key, active_layout, candidates_lookup, eval_q, print_mode="color", fill_threshold=0.45, marks_per_q=1.5, invalid_questions=None, gemini_api_key=None):
    pts_src = find_corner_markers(image)
    if pts_src is None: return None, None, None, None
    warped = cv2.warpPerspective(image, cv2.getPerspectiveTransform(pts_src, np.array([[0,0],[WARP_W,0],[0,WARP_H],[WARP_W,WARP_H]], dtype=np.float32)), (WARP_W, WARP_H))
    annotated = warped.copy()
    bc_data = decode_candidate_barcode(warped, active_layout, candidates_lookup)

    name_strip_img = None
    id_box = active_layout.get("id_strip_mm")
    if id_box:
        crop = warped[max(0, int(round(id_box["y"] * PX_PER_MM))):min(WARP_H, int(round((id_box["y"] + id_box["h"]) * PX_PER_MM))), max(0, int(round(id_box["x"] * PX_PER_MM))):min(WARP_W, int(round((id_box["x"] + id_box["w"]) * PX_PER_MM)))]
        if crop.size > 0: name_strip_img = crop

    if print_mode == "color":
        channel, inner_factor, c_val = warped[:, :, 2], 0.85, 18
    else:
        channel, inner_factor, c_val = cv2.cvtColor(warped, cv2.COLOR_BGR2GRAY), 0.72, 22
    thresh = cv2.adaptiveThreshold(cv2.GaussianBlur(channel, (3, 3), 0), 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 101, c_val)

    pstm_shaded = _read_single_group(thresh, annotated, active_layout.get("pstm", {}), active_layout.get("pstm_w_mm", 6.20), active_layout.get("pstm_h_mm", 2.75), inner_factor, fill_threshold)
    d_hw, d_hh = (active_layout.get("digit_w_mm", 3.40) / 2.0) * PX_PER_MM, (active_layout.get("digit_h_mm", 2.30) / 2.0) * PX_PER_MM
    mobile_shaded = read_digit_columns(thresh, annotated, active_layout.get("mobile_digits", []), max(5, int(round(d_hw * inner_factor))), max(4, int(round(d_hh * inner_factor))), int(round(d_hw)) + 2, int(round(d_hh)) + 2, fill_threshold)
    raw_dob = read_digit_columns(thresh, annotated, active_layout.get("dob_digits", []), max(5, int(round(d_hw * inner_factor))), max(4, int(round(d_hh * inner_factor))), int(round(d_hw)) + 2, int(round(d_hh)) + 2, fill_threshold)
    dob_shaded = f"{raw_dob[0:2]}/{raw_dob[2:4]}/{raw_dob[4:8]}" if len(raw_dob) == 8 else raw_dob
    gender_shaded = _read_single_group(thresh, annotated, active_layout.get("gender", {}), active_layout.get("gender_w_mm", 3.80), active_layout.get("gender_h_mm", 2.35), inner_factor, fill_threshold)
    comm_shaded = _read_single_group(thresh, annotated, active_layout.get("community", {}), active_layout.get("community_w_mm", 5.40), active_layout.get("community_h_mm", 2.45), inner_factor, fill_threshold)

    final_mobile = bc_data.get("mobile") or mobile_shaded
    final_dob = bc_data.get("dob") or dob_shaded
    final_gender = gender_shaded or bc_data.get("gender", "")
    final_comm = bc_data.get("community") or comm_shaded
    final_pstm = bc_data.get("pstm") or pstm_shaded

    resolved_name = bc_data.get("name", "").strip()
    if not resolved_name and final_mobile: resolved_name = lookup_name_by_mobile(final_mobile, candidates_lookup)
    if not resolved_name and name_strip_img is not None and name_strip_img.size > 0: resolved_name = recognize_handwritten_name_with_gemini(name_strip_img, api_key=gemini_api_key)
    bc_data = dict(bc_data); bc_data["name"] = resolved_name

    q_hw, q_hh = (active_layout.get("bubble_w_mm", 3.60) / 2.0) * PX_PER_MM, (active_layout.get("bubble_h_mm", 2.15) / 2.0) * PX_PER_MM
    eval_hw, eval_hh, draw_hw, draw_hh = max(5, int(round(q_hw * inner_factor))), max(4, int(round(q_hh * inner_factor))), int(round(q_hw)) + 3, int(round(q_hh)) + 3
    correct_cnt = invalid_cnt = wrong_cnt = double_cnt = opt_e_cnt = unanswered_cnt = 0
    details, layout_questions = [], active_layout.get("questions", {})
    actual_q_limit = min(int(eval_q), len(layout_questions))
    inv_set = set(invalid_questions or [])

    for q_num in range(1, actual_q_limit + 1):
        q_coords = layout_questions[str(q_num)]
        shaded, centers = [], {}
        for opt in OPTIONS:
            mx, my = q_coords[opt]; cx, cy = int(round(mx * PX_PER_MM)), int(round(my * PX_PER_MM))
            centers[opt] = (cx, cy)
            if check_capsule_fill(thresh, cx, cy, eval_hw, eval_hh) >= fill_threshold: shaded.append(opt)
        correct_ans = answer_key.get(q_num, "")
        is_invalid_q = (q_num in inv_set) or (correct_ans in ("INVALID", "*", "GRACE", "ALL", "CANCELLED"))

        if is_invalid_q:
            invalid_cnt += 1
            marked = ",".join(shaded) if shaded else "None"
            status = "Invalid (Grace Mark)"
            for opt in shaded:
                draw_capsule(annotated, centers[opt], draw_hw, draw_hh, (200, 180, 0), 3)
        elif len(shaded) == 0:
            unanswered_cnt += 1; marked, status = "None", "Unanswered"
        elif len(shaded) > 1:
            double_cnt += 1; marked, status = ",".join(shaded), "Double-Shaded (Wrong)"
            for opt in shaded: draw_capsule(annotated, centers[opt], draw_hw, draw_hh, (0, 140, 255), 3)
            if correct_ans in OPTIONS: draw_capsule(annotated, centers[correct_ans], draw_hw, draw_hh, (255, 0, 0), 2)
        else:
            marked = shaded[0]
            if marked == "E":
                opt_e_cnt += 1; status = "Option E"; draw_capsule(annotated, centers["E"], draw_hw, draw_hh, (120, 120, 120), 3)
                if correct_ans in OPTIONS: draw_capsule(annotated, centers[correct_ans], draw_hw, draw_hh, (255, 0, 0), 2)
            elif marked == correct_ans:
                correct_cnt += 1; status = "Correct"; draw_capsule(annotated, centers[marked], draw_hw, draw_hh, (0, 190, 0), 3)
            else:
                wrong_cnt += 1; status = "Wrong"; draw_capsule(annotated, centers[marked], draw_hw, draw_hh, (0, 0, 255), 3)
                if correct_ans in OPTIONS: draw_capsule(annotated, centers[correct_ans], draw_hw, draw_hh, (255, 0, 0), 2)
        details.append({"Question": q_num, "Marked": marked, "Answer_Key": "INVALID" if is_invalid_q else correct_ans, "Status": status})

    total_marks = round((correct_cnt + invalid_cnt) * marks_per_q, 2)
    return {"Total_Questions": actual_q_limit, "Mobile_No": final_mobile, "DOB": final_dob, "Gender": final_gender, "Community": final_comm, "PSTM": final_pstm, "Correct": correct_cnt, "Invalid_Grace": invalid_cnt, "Wrong": wrong_cnt, "Double_Shaded": double_cnt, "Total_Incorrect": wrong_cnt + double_cnt, "Option_E": opt_e_cnt, "Unanswered": unanswered_cnt, "Marks": total_marks, "Details": details}, annotated, name_strip_img, bc_data

def format_record_title(rec):
    parts = []
    if rec.get("Reg No", "").strip(): parts.append(f"[{rec['Reg No'].strip()}]")
    if rec.get("Candidate Name", "").strip(): parts.append(rec["Candidate Name"].strip())
    if rec.get("Mobile No", "").strip(): parts.append(rec["Mobile No"].strip())
    if rec.get("Community", "").strip(): parts.append(f"({rec['Community'].strip()})")
    return " ".join(parts) if parts else f"Scan #{rec.get('id', '')[:6]} (பெயர் உள்ளிடவில்லை)"

def format_duplicate_alert_text(dup_info, new_marks):
    if dup_info.get("type") == "same_mobile":
        return f"⚠️ **ஒரே Mobile Number எச்சரிக்கை ({dup_info['mobile']})!** இதே எண்ணில் **{dup_info['name']}** ({dup_info['prev_time']}, மதிப்பெண்: **{dup_info['prev_marks']}**) ஏற்கனவே உள்ளார். இது **புதிய தனிப் பதிவாக** சேமிக்கப்பட்டுள்ளது."
    return f"⚠️ **Duplicate Photo எச்சரிக்கை!** இதே OMR படம் (**Mobile:** {dup_info.get('mobile','-')} | **பெயர்:** {dup_info['name']}) ஏற்கனவே **{dup_info['prev_time']}** அன்று ஸ்கேன் செய்யப்பட்டுள்ளது ({dup_info['prev_marks']} → **{new_marks}**)."

# ==========================================================
# Background OMR Scanning Worker & Live Progress Panel
# ==========================================================
def _bg_scan_worker(store, job_key):
    while True:
        with store["jobs_lock"]:
            job = store["jobs"].get(job_key)
            if not job: return
            cfg = job["cfg"]
            if job.get("cancel_requested"):
                job["pending_uploads"].clear(); job["pending_images"].clear()
                job["is_running"] = False; job["status"] = "cancelled"
                job["current_file"] = ""; job["ui_refreshed_after_done"] = False
                return
            upload_item = job["pending_uploads"].pop(0) if job["pending_uploads"] else None

        if upload_item is not None:
            fname, raw_b = upload_item
            new_imgs = []
            if fname.lower().endswith(".pdf"):
                if fitz is None:
                    with store["jobs_lock"]:
                        if job_key in store["jobs"]:
                            store["jobs"][job_key]["pdf_errors"].append(f"**{fname}**: `pymupdf` தேவை.")
                else:
                    try:
                        with store["jobs_lock"]:
                            if job_key in store["jobs"]:
                                store["jobs"][job_key]["current_file"] = f"PDF பக்கங்கள் திறக்கப்படுகின்றன: {fname}"
                        doc = fitz.open(stream=raw_b, filetype="pdf")
                        mat = fitz.Matrix(200.0 / 72.0, 200.0 / 72.0)
                        total_p = len(doc)
                        for p_idx in range(total_p):
                            with store["jobs_lock"]:
                                cancelled = bool(store["jobs"].get(job_key, {}).get("cancel_requested"))
                            if cancelled: break
                            png_b = doc.load_page(p_idx).get_pixmap(matrix=mat, alpha=False).tobytes("png")
                            new_imgs.append((f"{fname} (Page {p_idx + 1}/{total_p})", png_b))
                        doc.close()
                    except Exception as err:
                        with store["jobs_lock"]:
                            if job_key in store["jobs"]:
                                store["jobs"][job_key]["pdf_errors"].append(f"**{fname}**: PDF பிழை ({err}).")
            else:
                new_imgs.append((fname, raw_b))

            if new_imgs:
                with store["jobs_lock"]:
                    j = store["jobs"].get(job_key)
                    if j:
                        j["pending_images"].extend(new_imgs)
                        j["total"] += len(new_imgs)
            continue

        with store["jobs_lock"]:
            job = store["jobs"].get(job_key)
            if not job: return
            cfg = job["cfg"]
            img_item = job["pending_images"].pop(0) if job["pending_images"] else None
            if img_item is not None:
                job["current_file"] = img_item[0]

        if img_item is None:
            if cfg["wh_url"] and cfg["wh_fid"]:
                try:
                    latest_recs = load_history(cfg["history_file"])
                    if latest_recs:
                        sync_test_to_gdrive(
                            cfg["test_id"], cfg["test_name"], cfg["exam_date"], latest_recs,
                            webhook_url=cfg["wh_url"], folder_id=cfg["wh_fid"],
                            include_extra_files=True, test_dir=cfg["test_dir"]
                        )
                except Exception: pass
            with store["jobs_lock"]:
                job = store["jobs"].get(job_key)
                if not job: return
                if job["pending_uploads"] or job["pending_images"]: continue
                job["is_running"] = False
                job["status"] = "cancelled" if job.get("cancel_requested") else "completed"
                job["current_file"] = ""; job["ui_refreshed_after_done"] = False
                return

        label_name, raw_b = img_item
        try:
            img = cv2.imdecode(np.frombuffer(raw_b, dtype=np.uint8), cv2.IMREAD_COLOR)
            rec_new, dup_info = None, None
            if img is not None:
                summary, annotated_img, name_strip_img, bc_data = evaluate_omr(
                    img, cfg["answer_key"], cfg["active_layout"], cfg["candidates_lookup"],
                    cfg["eval_q_count"], cfg["print_mode"], cfg["sensitivity"], cfg["marks_per_q"],
                    invalid_questions=cfg["invalid_q_set"], gemini_api_key=cfg["gemini_api_key"]
                )
                if summary is not None:
                    reg_no, cand_name = bc_data.get("reg_no", "").strip(), bc_data.get("name", "").strip()
                    img_hash = hashlib.md5(raw_b).hexdigest()[:12]
                    scan_id = f"{reg_no}_{img_hash}" if reg_no else img_hash
                    rec_new, dup_info = upsert_scan_record(
                        cfg["test_dir"], cfg["history_file"], scan_id, reg_no, cand_name,
                        summary, annotated_img, name_strip_img, cfg["settings_sig"],
                        test_id=cfg["test_id"], test_name=cfg["test_name"], exam_date=cfg["exam_date"],
                        sync_cloud=False
                    )

            should_mid_sync = False
            with store["jobs_lock"]:
                job = store["jobs"].get(job_key)
                if job:
                    job["processed"] += 1
                    if rec_new:
                        sid = rec_new["id"]; job["done"] += 1
                        if sid in job["ordered_ids"]: job["ordered_ids"].remove(sid)
                        job["ordered_ids"].append(sid)
                        if dup_info is not None:
                            job["dup_lookup"][sid] = dup_info
                            job["dup_summaries"].append(f"**Mobile: {dup_info['mobile']}** — {dup_info['name']} ({dup_info['prev_marks']} Marks)")
                        if job["done"] % 5 == 0: should_mid_sync = True
                    else:
                        job["failed_names"].append(label_name)

            if should_mid_sync and cfg["wh_url"] and cfg["wh_fid"]:
                try:
                    latest_recs = load_history(cfg["history_file"])
                    sync_test_to_gdrive(cfg["test_id"], cfg["test_name"], cfg["exam_date"], latest_recs, webhook_url=cfg["wh_url"], folder_id=cfg["wh_fid"])
                except Exception: pass
        except Exception as exc:
            with store["jobs_lock"]:
                job = store["jobs"].get(job_key)
                if job:
                    job["processed"] += 1
                    job["failed_names"].append(f"{label_name} ({type(exc).__name__})")

def enqueue_background_scan(test_id, mode, uploaded_files, cfg):
    store = get_bg_scan_store()
    job_key = (test_id, mode)
    raw_uploads = [(f.name, f.getvalue()) for f in uploaded_files]
    added_any, start_thread = False, False

    with store["jobs_lock"]:
        job = store["jobs"].get(job_key)
        if job is None:
            job = {
                "is_running": False, "status": "idle", "cancel_requested": False, "ui_refreshed_after_done": True,
                "cfg": cfg, "total": 0, "processed": 0, "done": 0, "current_file": "",
                "seen_uploads": set(), "pending_uploads": [], "pending_images": [], "ordered_ids": [],
                "failed_names": [], "pdf_errors": [], "dup_lookup": {}, "dup_summaries": [],
            }
            store["jobs"][job_key] = job
        else:
            job["cfg"] = cfg

        for fname, raw_b in raw_uploads:
            u_sig = f"{cfg['settings_sig']}_{hashlib.md5(raw_b).hexdigest()}"
            if u_sig not in job["seen_uploads"]:
                job["seen_uploads"].add(u_sig)
                job["pending_uploads"].append((fname, raw_b))
                added_any = True

        if added_any:
            job["cancel_requested"] = False; job["status"] = "running"; job["ui_refreshed_after_done"] = False
            if not job["is_running"]:
                job["is_running"] = True; job["current_file"] = "தொடங்குகிறது..."; start_thread = True

    if start_thread:
        threading.Thread(target=_bg_scan_worker, args=(store, job_key), daemon=True).start()
    return added_any

def has_active_or_finishing_bg_job(test_id):
    store = get_bg_scan_store()
    with store["jobs_lock"]:
        for (tid, _), job in store["jobs"].items():
            if tid != test_id: continue
            if job.get("is_running") or (job.get("status") in ("completed", "cancelled") and not job.get("ui_refreshed_after_done")):
                return True
    return False

def _draw_bg_status_panel(test_id):
    store = get_bg_scan_store()
    running_snaps, just_finished = [], False
    with store["jobs_lock"]:
        for (tid, mode), job in store["jobs"].items():
            if tid != test_id: continue
            if job.get("is_running"): running_snaps.append((mode, dict(job)))
            elif job.get("status") in ("completed", "cancelled") and not job.get("ui_refreshed_after_done"):
                job["ui_refreshed_after_done"] = True; just_finished = True

    if just_finished:
        try: st.rerun(scope="app")
        except TypeError: st.rerun()

    for mode, snap in running_snaps:
        total = max(snap.get("total", 0), 1)
        proc, done = snap.get("processed", 0), snap.get("done", 0)
        cur_f = snap.get("current_file", "தயாராகிறது...")
        m_lbl = "📸 HD Camera" if mode == "hdcam" else "📁 Gallery / PDF"
        st.info(f"⏳ **{m_lbl} பின்னணியில் Scan ஆகிக்கொண்டிருக்கிறது:** {proc} / {snap.get('total', 0)} (சேமிக்கப்பட்டது: {done}) — `{cur_f}`")
        st.progress(min(1.0, proc / float(total)))
        c_ref, c_stop = st.columns(2)
        if c_ref.button("🔄 Refresh Progress & Count", key=f"bg_ref_{test_id}_{mode}", use_container_width=True):
            try: st.rerun(scope="app")
            except TypeError: st.rerun()
        if c_stop.button("⏹️ Stop Remaining Scan", key=f"bg_stop_{test_id}_{mode}", use_container_width=True):
            with store["jobs_lock"]:
                j_obj = store["jobs"].get((test_id, mode))
                if j_obj: j_obj["cancel_requested"] = True
            st.toast("பாக்கி ஸ்கேன் நிறுத்தப்படுகிறது...")

if hasattr(st, "fragment"):
    @st.fragment(run_every=2)
    def render_bg_status_live(test_id):
        _draw_bg_status_panel(test_id)
else:
    def render_bg_status_live(test_id):
        _draw_bg_status_panel(test_id)

# ==========================================================
# Top Brand Navbar + Auto-Restore Indexes on Wake-up
# ==========================================================
_enr_url, _ = get_enrollment_webhook_config()
_gd_url, _gd_fid, _ = get_gdrive_webhook_config()
_has_drive = bool(_gd_url and _gd_fid)
_has_gemini = bool(get_gemini_api_key())

if _has_drive and not os.path.exists(APP_SETTINGS_FILE) and not st.session_state.get("_app_settings_auto_restored"):
    try: restore_file_from_gdrive("backup_app_settings.json", APP_SETTINGS_FILE, timeout=12)
    except Exception: pass
    st.session_state["_app_settings_auto_restored"] = True

APP_CFG = load_app_settings()
_drive_backup_on = bool(_has_drive and APP_CFG.get("enable_gdrive_backup", True))
_gemini_ocr_on = bool(_has_gemini and APP_CFG.get("enable_gemini_ocr", True))
_enr_autosync_on = bool(_enr_url and APP_CFG.get("enable_enrollment_autosync", True))

if _drive_backup_on and not load_tests_index() and not st.session_state.get("_tests_index_auto_restored"):
    with st.spinner("Google Drive-லிருந்து OMR Test பட்டியல் Auto-Restore ஆகிறது..."):
        ok_idx, msg_idx = restore_tests_index_from_gdrive()
        if ok_idx:
            st.toast(f"☁️ {msg_idx}")
            st.session_state["_tests_index_auto_restored"] = True

if _drive_backup_on and not load_cbt_index() and not st.session_state.get("_cbt_index_auto_restored"):
    ok_ci, _ = restore_cbt_index_from_gdrive(timeout=12)
    if ok_ci:
        st.session_state["_cbt_index_auto_restored"] = True

if st.session_state.app_page == "home":
    st.markdown(
        "<style>section[data-testid='stSidebar'], [data-testid='collapsedControl'] { display: none !important; }</style>",
        unsafe_allow_html=True,
    )
    render_brand_header()
else:
    with st.sidebar:
        if os.path.exists("study_desk_logo.png"):
            _, c_mid, _ = st.columns([1, 3, 1])
            with c_mid:
                st.image("study_desk_logo.png", width=120)
            st.markdown("<hr style='margin:6px 0 12px 0; border-color:#d8e2ee;'>", unsafe_allow_html=True)
        sb_pages = ["home", "enrollment", "test", "online_cbt", "settings"]
        sb_labels = {
            "home": "⌂ Home Dashboard",
            "enrollment": "👤 Student Enrollment",
            "test": "📋 Test & OMR Evaluation",
            "online_cbt": "💻 Online CBT Mock Test",
            "settings": "⚙ App Settings",
        }
        picked_sb_page = st.radio(
            "Main Menu",
            options=sb_pages,
            index=sb_pages.index(st.session_state.app_page) if st.session_state.app_page in sb_pages else 0,
            format_func=lambda k: sb_labels[k],
            label_visibility="collapsed",
            key="sidebar_main_nav",
        )
        if picked_sb_page != st.session_state.app_page:
            navigate_to_page(picked_sb_page)
        st.divider()

# ==========================================================
# HOME PAGE: CLEAN NAVY MODULE CARDS (4 Cards, No Sidebar)
# ==========================================================
if st.session_state.app_page == "home":
    sync_url_params(page="home")
    saved_tests_cnt = len(load_tests_index())
    saved_cbt_cnt = len(load_cbt_index())
    enr_df_cached = st.session_state.get("enrolled_df", pd.DataFrame())
    enr_badge_html = f'<span class="sd-hc-badge">{len(enr_df_cached)} Students</span>' if len(enr_df_cached) > 0 else ""
    test_badge_html = f'<span class="sd-hc-badge">{saved_tests_cnt} OMR Test(s)</span>' if saved_tests_cnt > 0 else ""
    cbt_badge_html = f'<span class="sd-hc-badge">{saved_cbt_cnt} CBT Exam(s)</span>' if saved_cbt_cnt > 0 else ""

    c_r1_1, c_r1_2 = st.columns(2, gap="large")
    with c_r1_1:
        st.markdown(
            f'<div class="sd-home-card"><div class="sd-hc-top"><div class="sd-hc-icon">{SVG_ICONS["enroll"]}</div>{enr_badge_html}</div>'
            f'<div class="sd-hc-title">Student Enrollment</div>'
            f'<div class="sd-hc-desc">மாணவர் பதிவுப் பட்டியல், QR ID Card, Printable A4 Form மற்றும் Enrollment Register.</div></div>',
            unsafe_allow_html=True,
        )
        if st.button("Open Enrollment →", type="primary", use_container_width=True, key="home_btn_enrollment"):
            navigate_to_page("enrollment")

    with c_r1_2:
        st.markdown(
            f'<div class="sd-home-card"><div class="sd-hc-top"><div class="sd-hc-icon">{SVG_ICONS["test"]}</div>{test_badge_html}</div>'
            f'<div class="sd-hc-title">Test &amp; OMR Evaluation</div>'
            f'<div class="sd-hc-desc">OMR விடைத்தாள் மதிப்பீடு, Auto Re-evaluate, Rank List, WhatsApp மற்றும் Custom OMR உருவாக்கம்.</div></div>',
            unsafe_allow_html=True,
        )
        if st.button("Open Test & OMR →", type="primary", use_container_width=True, key="home_btn_test"):
            navigate_to_page("test")

    c_r2_1, c_r2_2 = st.columns(2, gap="large")
    with c_r2_1:
        st.markdown(
            f'<div class="sd-home-card"><div class="sd-hc-top"><div class="sd-hc-icon">{SVG_ICONS["cbt"]}</div>{cbt_badge_html}</div>'
            f'<div class="sd-hc-title">Online CBT Mock Test</div>'
            f'<div class="sd-hc-desc">TCS iON பாணி ஆன்லைன் தேர்வு (SSC / Railway / Bank), Live Timer, Strict Login மற்றும் தனி Rank List.</div></div>',
            unsafe_allow_html=True,
        )
        if st.button("Open Online CBT →", type="primary", use_container_width=True, key="home_btn_cbt"):
            navigate_to_page("online_cbt")

    with c_r2_2:
        st.markdown(
            f'<div class="sd-home-card"><div class="sd-hc-top"><div class="sd-hc-icon">{SVG_ICONS["settings"]}</div><span class="sd-hc-badge">Controls</span></div>'
            f'<div class="sd-hc-title">App Settings</div>'
            f'<div class="sd-hc-desc">Gemini OCR, Google Drive Backup, Enrollment Sync நிலை மற்றும் இயல்புநிலை அமைப்புகள்.</div></div>',
            unsafe_allow_html=True,
        )
        if st.button("Open Settings →", type="primary", use_container_width=True, key="home_btn_settings"):
            navigate_to_page("settings")

# ==========================================================
# MODULE A: ENROLLMENT (Sidebar Menu + Full-Width Workspace)
# ==========================================================
elif st.session_state.app_page == "enrollment":
    sync_url_params(page="enrollment", enr_tab=st.session_state.get("enr_tab", "list"))

    st.session_state.setdefault("enrolled_df", pd.DataFrame())
    st.session_state.setdefault("enr_reg_prefix", "CBD2027")
    st.session_state.setdefault("enr_start_num", 1)
    st.session_state.setdefault("enr_form_heading", APP_CFG.get("default_enr_heading", "DISTRICT EMPLOYMENT AND CAREER GUIDANCE CENTRE, COIMBATORE"))

    if _enr_autosync_on and st.session_state.enrolled_df.empty and not st.session_state.get("enr_auto_synced"):
        with st.spinner("Google Form-லிருந்து மாணவர் விவரங்கள் Auto-Sync ஆகின்றன..."):
            df_auto, auto_msg = fetch_enrollment_records_from_webhook()
            if df_auto is not None:
                st.session_state.enrolled_df = df_auto
                st.toast(f"✓ {auto_msg}")
        st.session_state["enr_auto_synced"] = True

    df_enr = st.session_state.enrolled_df.copy()
    total_enrolled = len(df_enr)

    with st.sidebar:
        st.markdown("**Enrollment Menu**")
        ENR_TAB_OPTIONS = ["list", "id", "a4", "register"]
        if st.session_state.get("enr_tab") not in ENR_TAB_OPTIONS:
            st.session_state.enr_tab = "list"
        picked_enr_tab = st.radio(
            "Enrollment Navigation",
            options=ENR_TAB_OPTIONS,
            index=ENR_TAB_OPTIONS.index(st.session_state.enr_tab),
            format_func=lambda k: {
                "list": f"Enrolled Students ({total_enrolled})",
                "id": "QR ID Cards",
                "a4": "Printable A4 Form",
                "register": "Enrollment Register"
            }[k],
            label_visibility="collapsed",
            key="enr_tab_radio"
        )
        if picked_enr_tab != st.session_state.enr_tab:
            push_nav_snapshot()
            st.session_state.enr_tab = picked_enr_tab
        sync_url_params(page="enrollment", enr_tab=st.session_state.enr_tab)

        st.divider()
        if st.button("↻ Sync Now from Google Form", type="primary", use_container_width=True, key="sb_enr_sync"):
            with st.spinner("Google Form-லிருந்து Sync ஆகிறது..."):
                df_sync, sync_msg = fetch_enrollment_records_from_webhook()
                if df_sync is not None:
                    st.session_state.enrolled_df = df_sync
                    st.toast(f"✓ {sync_msg}")
                    st.rerun()
                else:
                    st.error(sync_msg)

        with st.expander("⚙ Enrollment Settings & CSV", expanded=(total_enrolled == 0)):
            st.text_input("Registration Prefix", key="enr_reg_prefix")
            st.number_input("Start Number", min_value=1, step=1, key="enr_start_num")
            st.text_input("Printable Form Heading", key="enr_form_heading")
            enr_csv = st.file_uploader("Upload CSV (Backup)", type=["csv"], key="enr_csv_uploader")
            if enr_csv is not None:
                st.session_state.enrolled_df = pd.read_csv(enr_csv, dtype=str).fillna("")
                st.success(f"{len(st.session_state.enrolled_df)} பதிவுகள் ஏற்றப்பட்டன.")
                st.rerun()

    reg_prefix = st.session_state.enr_reg_prefix
    start_num = st.session_state.enr_start_num
    form_heading = st.session_state.enr_form_heading

    df_enr = st.session_state.enrolled_df.copy()
    total_enrolled = len(df_enr)
    if total_enrolled > 0 and "Study_Circle_Reg_No" not in df_enr.columns:
        df_enr.insert(0, "Study_Circle_Reg_No", [f"{reg_prefix}{int(start_num) + i:04d}" for i in range(total_enrolled)])

    def _inject_inapp_print_bar(html_str, btn_label="🖨️ Print / Save as PDF"):
        print_css = (
            "<style>@media print { .sd-noprint { display: none !important; } "
            "body { background: #ffffff !important; padding: 0 !important; margin: 0 !important; } }</style>"
        )
        print_btn = (
            '<div class="sd-noprint" style="text-align:center;margin:0 0 12px 0;">'
            '<button onclick="window.print()" '
            'style="background:#0f294a;color:#ffffff;border:none;padding:9px 22px;border-radius:10px;'
            'font-size:13.5px;font-weight:700;cursor:pointer;box-shadow:0 4px 12px rgba(15,41,74,0.22);">'
            f'{btn_label}</button></div>'
        )
        out = html_str.replace("</head>", print_css + "</head>", 1) if "</head>" in html_str else print_css + html_str
        out = out.replace("<body>", "<body>" + print_btn, 1) if "<body>" in out else print_btn + out
        return out

    def _render_enr_filters(base_df, tab_key):
        date_col_name, parsed_dates = _detect_enrollment_date_series(base_df)
        filtered = base_df.copy()
        fc1, fc2 = st.columns([1.3, 2.0])
        with fc1:
            if date_col_name is not None:
                valid_dates = sorted(d for d in parsed_dates.dropna().unique())
                df_mode = st.selectbox("Date Filter", ["All Dates", "Specific Date", "Date Range"], key=f"enr_df_{tab_key}")
                if df_mode == "Specific Date" and valid_dates:
                    picked_d = st.date_input("Select Date", value=valid_dates[-1], format="DD/MM/YYYY", key=f"enr_sd_{tab_key}")
                    filtered = filtered[parsed_dates == picked_d]
                elif df_mode == "Date Range" and valid_dates:
                    dr1, dr2 = st.columns(2)
                    d_from = dr1.date_input("From Date", value=valid_dates[0], format="DD/MM/YYYY", key=f"enr_fd_{tab_key}")
                    d_to = dr2.date_input("To Date", value=valid_dates[-1], format="DD/MM/YYYY", key=f"enr_td_{tab_key}")
                    filtered = filtered[(parsed_dates >= d_from) & (parsed_dates <= d_to)]
            else:
                st.caption("Date Filter: Timestamp / Date column காணப்படவில்லை.")
        with fc2:
            q = st.text_input("Search by Name / Reg No / Mobile", placeholder="Type student name, reg no, or mobile...", key=f"enr_q_{tab_key}")
            if q.strip():
                ql = q.strip().lower()
                mask = filtered.astype(str).apply(lambda col: col.str.lower().str.contains(ql, regex=False, na=False)).any(axis=1)
                filtered = filtered[mask]
        return filtered

    def _student_label_map(sub_df):
        labels = {}
        for _, r in sub_df.iterrows():
            rd = r.to_dict()
            reg = str(rd.get("Study_Circle_Reg_No", "")).strip()
            nm = _pick_field(rd, ["full name", "candidate name", "student name", "name"], exclude=["father", "mother", "parent", "guardian", "course", "centre"]) or "CANDIDATE"
            mb = _pick_field(rd, ["mobile", "phone", "whatsapp", "contact"], exclude=["parent", "guardian", "father", "mother"])
            labels[reg] = f"{reg} — {nm}" + (f" ({mb})" if mb else "")
        return labels

    st.markdown(
        f'<div class="sd-sec-hdr" style="margin-bottom:8px;"><span class="sd-sec-ico">{SVG_ICONS["enroll"]}</span>'
        f'<h3 class="sd-sec-title">Student Enrollment</h3></div>',
        unsafe_allow_html=True,
    )

    if total_enrolled == 0:
        st.info("இடது பக்க Sidebar-ல் உள்ள **Sync Now from Google Form** பட்டனை அழுத்தவும் அல்லது CSV கோப்பை Upload செய்யவும்.")
    else:
        if st.session_state.enr_tab == "list":
            view_list = _render_enr_filters(df_enr, "list")
            st.caption(f"Showing **{len(view_list)}** of **{total_enrolled}** enrolled students")
            st.dataframe(view_list, use_container_width=True, height=420)
            dl_e1, dl_e2 = st.columns(2)
            dl_e1.download_button(
                "↓ Download Filtered List (CSV)",
                view_list.to_csv(index=False).encode("utf-8"),
                f"enrolled_students_{datetime.now().strftime('%Y%m%d')}.csv",
                "text/csv",
                use_container_width=True
            )
            if dl_e2.button("→ Send List to Active Test OMR Candidates", use_container_width=True, key="btn_send_to_omr"):
                avail_tests = load_tests_index()
                target_tid = st.session_state.get("test_selector", "")
                if not target_tid or target_tid == "__none__":
                    target_tid = avail_tests[0]["id"] if avail_tests else ""
                if not target_tid:
                    st.warning("முதலில் **Test & OMR** பகுதியில் ஒரு புதிய Test-ஐ உருவாக்கவும்.")
                else:
                    _, _, _, target_cand_csv, _ = get_test_paths(target_tid)
                    csv_content = view_list.to_csv(index=False)
                    with open(target_cand_csv, "w", encoding="utf-8") as cf:
                        cf.write(csv_content)
                    if _drive_backup_on:
                        sync_file_to_gdrive(f"backup_{target_tid}_candidates.csv", csv_content)
                        st.success("மாணவர் பட்டியல் Active Test-ன் OMR Candidates-ஆக இணைக்கப்பட்டு Google Drive-லும் Backup செய்யப்பட்டது!")
                    else:
                        st.success("மாணவர் பட்டியல் Active Test-ன் OMR Candidates-ஆக இணைக்கப்பட்டது!")

        elif st.session_state.enr_tab == "id":
            view_id = _render_enr_filters(df_enr, "id")
            if view_id.empty:
                st.warning("தேடிய பெயர் / தேதிக்குப் பொருந்தும் மாணவர் இல்லை.")
            else:
                lbl_map_id = _student_label_map(view_id)
                reg_list_id = list(lbl_map_id.keys())
                total_id = len(reg_list_id)
                st.session_state["enr_id_idx"] = max(0, min(total_id - 1, st.session_state.get("enr_id_idx", 0)))
                cur_id_idx = st.session_state["enr_id_idx"]

                nav_p, nav_s, nav_n = st.columns([1.0, 2.8, 1.0])
                if nav_p.button("← Previous", key=f"enr_id_prev_{cur_id_idx}", disabled=(cur_id_idx <= 0), use_container_width=True):
                    st.session_state["enr_id_idx"] = cur_id_idx - 1; st.rerun()
                picked_id_idx = nav_s.selectbox("Select Student", options=list(range(total_id)), index=cur_id_idx, format_func=lambda i: f"{i + 1}/{total_id} — {lbl_map_id[reg_list_id[i]]}", label_visibility="collapsed", key=f"enr_id_jump_{cur_id_idx}_{total_id}")
                if picked_id_idx != cur_id_idx:
                    st.session_state["enr_id_idx"] = picked_id_idx; st.rerun()
                if nav_n.button("Next →", type="primary", key=f"enr_id_next_{cur_id_idx}", disabled=(cur_id_idx >= total_id - 1), use_container_width=True):
                    st.session_state["enr_id_idx"] = cur_id_idx + 1; st.rerun()

                sel_reg_id = reg_list_id[cur_id_idx]
                sel_row_id = view_id[view_id["Study_Circle_Reg_No"] == sel_reg_id].iloc[0].to_dict()
                id_card_html = build_trendy_id_card_html(form_heading, sel_reg_id, sel_row_id, theme="navy_classic", embed_images=True)
                components.html(_inject_inapp_print_bar(id_card_html, f"🖨️ Print / Save as PDF ({sel_reg_id})"), height=650, scrolling=True)
                with st.expander(f"🖨️ Batch Print / Save as PDF ({min(20, total_id)} ID Cards)", expanded=False):
                    batch_cards = []
                    for _, r in view_id.head(20).iterrows():
                        card_doc = build_trendy_id_card_html(form_heading, r["Study_Circle_Reg_No"], r.to_dict(), theme="navy_classic", embed_images=True)
                        m_body = re.search(r"<body>(.*?)</body>", card_doc, re.S)
                        if m_body: batch_cards.append(m_body.group(1))
                    first_head = id_card_html.split("<body>")[0]
                    components.html(_inject_inapp_print_bar(first_head + "<body>" + "".join(batch_cards) + "</body></html>", f"🖨️ Print / Save All {min(20, total_id)} ID Cards as PDF"), height=520, scrolling=True)

        elif st.session_state.enr_tab == "a4":
            view_a4 = _render_enr_filters(df_enr, "a4")
            if view_a4.empty:
                st.warning("தேடிய பெயர் / தேதிக்குப் பொருந்தும் மாணவர் இல்லை.")
            else:
                lbl_map_a4 = _student_label_map(view_a4)
                reg_list_a4 = list(lbl_map_a4.keys())
                total_a4 = len(reg_list_a4)
                st.session_state["enr_a4_idx"] = max(0, min(total_a4 - 1, st.session_state.get("enr_a4_idx", 0)))
                cur_a4_idx = st.session_state["enr_a4_idx"]

                nav_p, nav_s, nav_n = st.columns([1.0, 2.8, 1.0])
                if nav_p.button("← Previous", key=f"enr_a4_prev_{cur_a4_idx}", disabled=(cur_a4_idx <= 0), use_container_width=True):
                    st.session_state["enr_a4_idx"] = cur_a4_idx - 1; st.rerun()
                picked_a4_idx = nav_s.selectbox("Select Student", options=list(range(total_a4)), index=cur_a4_idx, format_func=lambda i: f"{i + 1}/{total_a4} — {lbl_map_a4[reg_list_a4[i]]}", label_visibility="collapsed", key=f"enr_a4_jump_{cur_a4_idx}_{total_a4}")
                if picked_a4_idx != cur_a4_idx:
                    st.session_state["enr_a4_idx"] = picked_a4_idx; st.rerun()
                if nav_n.button("Next →", type="primary", key=f"enr_a4_next_{cur_a4_idx}", disabled=(cur_a4_idx >= total_a4 - 1), use_container_width=True):
                    st.session_state["enr_a4_idx"] = cur_a4_idx + 1; st.rerun()

                sel_reg_a4 = reg_list_a4[cur_a4_idx]
                sel_row_a4 = view_a4[view_a4["Study_Circle_Reg_No"] == sel_reg_a4].iloc[0].to_dict()
                form_html = build_printable_enrollment_form_html(form_heading, sel_reg_a4, sel_row_a4, embed_images=True)
                components.html(_inject_inapp_print_bar(form_html, f"🖨️ Print / Save A4 Form as PDF ({sel_reg_a4})"), height=820, scrolling=True)

        elif st.session_state.enr_tab == "register":
            view_reg = _render_enr_filters(df_enr, "register")
            if view_reg.empty:
                st.warning("தேடிய பெயர் / தேதிக்குப் பொருந்தும் மாணவர் இல்லை.")
            else:
                st.caption(f"A4 Landscape Enrollment Register — **{len(view_reg)}** student(s)")
                with st.spinner("Enrollment Register & மாணவர் போட்டோக்கள் தயாராகின்றன..."):
                    reg_html = build_enrollment_register_html(form_heading, view_reg, embed_images=True)
                    reg_print_html = _inject_inapp_print_bar(reg_html, f"🖨️ Print / Save Landscape Register as PDF ({len(view_reg)} Students)")

                reg_rows_csv = []
                for _, r in view_reg.iterrows():
                    rd = r.to_dict()
                    addr = ", ".join(p for p in (
                        _pick_field(rd, ["residential address", "permanent address", "communication address", "address"], exclude=["email", "e-mail", "mail"]),
                        _pick_field(rd, ["district"]),
                        _pick_field(rd, ["pin", "pincode", "postal"])
                    ) if p)
                    reg_rows_csv.append({
                        "Enrollment No": str(rd.get("Study_Circle_Reg_No", "")).strip(),
                        "Full Name": _pick_field(rd, ["full name", "candidate name", "student name", "name"], exclude=["father", "mother", "parent", "guardian", "course", "centre"]),
                        "Address": addr,
                        "Mobile Number": _pick_field(rd, ["mobile", "phone", "whatsapp", "contact"], exclude=["parent", "guardian", "father", "mother"]),
                        "Community": _pick_field(rd, ["community", "caste", "category"]).upper(),
                        "Qualification": _get_final_qualification(rd),
                        "Course Name": _pick_field(rd, ["course", "exam", "coaching", "batch"]),
                    })
                st.download_button("↓ Download Register Summary (CSV)", pd.DataFrame(reg_rows_csv).to_csv(index=False).encode("utf-8"), f"enrollment_register_{datetime.now().strftime('%Y%m%d')}.csv", "text/csv", use_container_width=True)
                components.html(reg_print_html, height=720, scrolling=True)
                # ==========================================================
# MODULE B: TEST / OMR EVALUATION (100% Isolated + Auto Re-evaluate)
# ==========================================================
elif st.session_state.app_page == "test":
    tests_list = load_tests_index()
    test_ids = [t["id"] for t in tests_list]
    id_to_name = {t["id"]: t["name"] for t in tests_list}
    id_to_date = {t["id"]: t.get("exam_date", "").strip() for t in tests_list}
    wh_url, wh_fid, wh_err = get_gdrive_webhook_config()

    select_options = ["__none__"] + test_ids
    if "pending_test_id" in st.session_state:
        st.session_state.test_selector = st.session_state.pop("pending_test_id")
    if "test_selector" not in st.session_state or st.session_state.test_selector not in select_options:
        st.session_state.test_selector = "__none__"

    with st.sidebar:
        st.markdown("**Active OMR Test**")
        active_test_id = st.selectbox(
            "Active Test தேர்ந்தெடுக்கவும்",
            options=select_options,
            format_func=lambda tid: "-- Select a Test --" if tid == "__none__" else (f"{id_to_name[tid]} ({id_to_date[tid]})" if id_to_date[tid] else id_to_name[tid]),
            label_visibility="collapsed",
            key="test_selector"
        )

    if "_last_active_tid" not in st.session_state:
        st.session_state._last_active_tid = active_test_id
    elif active_test_id != st.session_state._last_active_tid:
        prev_tid = st.session_state._last_active_tid
        st.session_state.nav_history.append({"app_page": "test", "test_selector": prev_tid, "current_tab": st.session_state.get("current_tab", "hd_cam")})
        st.session_state._last_active_tid = active_test_id

    sync_url_params(page="test", test_id=active_test_id, tab=st.session_state.get("current_tab", "hd_cam"))

    if active_test_id == "__none__":
        st.markdown(
            f'<div class="sd-sec-hdr" style="margin-bottom:10px;"><span class="sd-sec-ico">{SVG_ICONS["test"]}</span>'
            f'<h3 class="sd-sec-title">Exams &amp; OMR Evaluation</h3></div>',
            unsafe_allow_html=True,
        )
        st.info("இடது பக்க Sidebar-ல் ஒரு OMR Test-ஐத் தேர்ந்தெடுக்கவும் அல்லது கீழே புதிய Test-ஐ உருவாக்கவும்.")
        if wh_url and wh_fid:
            if st.button("↻ Restore Test List from Google Drive", use_container_width=True, key="btn_restore_index_empty"):
                with st.spinner("Google Drive-லிருந்து Test பட்டியல் Restore ஆகிறது..."):
                    ok_ri, msg_ri = restore_tests_index_from_gdrive()
                if ok_ri:
                    st.success(msg_ri)
                    st.rerun()
                else:
                    st.warning(msg_ri)
        with st.container(border=True):
            st.markdown("#### + புதிய OMR Test உருவாக்க")
            nt_c1, nt_c2 = st.columns([2, 1])
            new_t_name = nt_c1.text_input("புதிய Test பெயர்", placeholder="எ.கா: State Level Mock Test 1", key="empty_new_t_name")
            new_t_date = nt_c2.date_input("Date of Examination", value=datetime.now().date(), format="DD/MM/YYYY", key="empty_new_t_date")
            if st.button("+ Create New Test", type="primary", use_container_width=True, key="empty_create_t_btn"):
                if new_t_name.strip():
                    push_nav_snapshot()
                    st.session_state.pending_test_id = create_new_test(new_t_name, exam_date=new_t_date.strftime("%d-%m-%Y"))
                    st.rerun()
                else:
                    st.warning("Test பெயரை டைப் செய்யவும்.")
    else:
        active_test_name, active_test_date = id_to_name[active_test_id], id_to_date[active_test_id]
        TEST_DIR, HISTORY_FILE, SAVED_KEY_FILE, SAVED_CAND_CSV, TEST_LAYOUT_FILE = get_test_paths(active_test_id)

        auto_restored_key = f"auto_restored_{active_test_id}"
        if _drive_backup_on and not st.session_state.get(auto_restored_key):
            needs_any = (
                not load_history(HISTORY_FILE)
                or not os.path.exists(SAVED_KEY_FILE)
                or not os.path.exists(SAVED_CAND_CSV)
                or not os.path.exists(TEST_LAYOUT_FILE)
            )
            if needs_any:
                with st.spinner("Google Drive-லிருந்து Test Backup கோப்புகள் Auto-Restore ஆகின்றன..."):
                    ok_ar, msg_ar = restore_full_test_from_gdrive(
                        active_test_id, HISTORY_FILE, SAVED_KEY_FILE, SAVED_CAND_CSV, TEST_LAYOUT_FILE, force=False
                    )
                    if ok_ar:
                        st.toast(f"☁️ {msg_ar}")
            st.session_state[auto_restored_key] = True

        ACTIVE_LAYOUT = get_active_layout(TEST_DIR)
        MAX_LAYOUT_Q = int(ACTIVE_LAYOUT.get("total_questions", len(ACTIVE_LAYOUT.get("questions", {})) or 200))

        answer_key, key_hash, key_parse_err = None, "nokey", ""
        if os.path.exists(SAVED_KEY_FILE):
            try:
                with open(SAVED_KEY_FILE, "rb") as kf:
                    key_hash = hashlib.md5(kf.read()).hexdigest()[:8]
                try:
                    df_key = pd.read_csv(SAVED_KEY_FILE, encoding="utf-8-sig", header=None).dropna(how="all")
                except UnicodeDecodeError:
                    df_key = pd.read_csv(SAVED_KEY_FILE, encoding="latin-1", header=None).dropna(how="all")
                if df_key.shape[1] < 2:
                    raise ValueError("CSV-ல் குறைந்தது 2 Columns (Question, Answer) இருக்க வேண்டும்.")
                parsed_key = {}
                for _, row in df_key.iterrows():
                    q_raw = str(row.iloc[0]).strip()
                    a_raw = str(row.iloc[1]).strip().upper()
                    m_q = re.match(r"^\s*(?:q\.?\s*)?(\d+)(?:\.0+)?\s*$", q_raw, re.I)
                    if m_q and a_raw and a_raw != "NAN":
                        parsed_key[int(m_q.group(1))] = a_raw
                if parsed_key:
                    answer_key = parsed_key
                else:
                    key_parse_err = "CSV-ல் சரியான Question Number / Answer வரிசைகள் இல்லை."
            except Exception as e:
                answer_key = None
                key_parse_err = f"Answer Key CSV படிப்பதில் பிழை: {e}"

        with st.expander("🔑 Answer Key & Candidates", expanded=(answer_key is None)):
                chg_flag_key = f"show_chg_key_{active_test_id}"
                up_ver_key = f"key_up_ver_{active_test_id}"
                st.session_state.setdefault(chg_flag_key, False)
                st.session_state.setdefault(up_ver_key, 0)

                if st.session_state.pop(f"key_saved_toast_{active_test_id}", False):
                    st.success("✓ புதிய Answer Key சேமிக்கப்பட்டு Replace செய்யப்பட்டது!")

                if key_parse_err:
                    st.error(key_parse_err)
                elif answer_key:
                    st.info(f"✓ Active Key: {len(answer_key)} Qs")
                    if not st.session_state[chg_flag_key]:
                        if st.button("🔄 Change Answer Key", use_container_width=True, key=f"btn_chg_key_{active_test_id}"):
                            st.session_state[chg_flag_key] = True
                            st.session_state[up_ver_key] += 1
                            st.rerun()
                else:
                    st.warning("Answer Key Upload செய்யவில்லை.")

                if (answer_key is None) or st.session_state[chg_flag_key]:
                    uploaded_key = st.file_uploader(
                        "Upload New Answer Key CSV",
                        type=["csv"],
                        key=f"key_uploader_{active_test_id}_{st.session_state[up_ver_key]}"
                    )
                    if st.session_state[chg_flag_key]:
                        if st.button("Cancel", use_container_width=True, key=f"btn_cancel_chg_{active_test_id}"):
                            st.session_state[chg_flag_key] = False
                            st.rerun()

                    if uploaded_key is not None:
                        new_key_bytes = uploaded_key.getvalue()
                        with open(SAVED_KEY_FILE, "wb") as kf:
                            kf.write(new_key_bytes)
                        if _drive_backup_on:
                            try:
                                sync_file_to_gdrive(
                                    f"backup_{active_test_id}_answer_key.csv",
                                    new_key_bytes.decode("utf-8", errors="replace"),
                                    webhook_url=wh_url, folder_id=wh_fid
                                )
                            except Exception:
                                pass
                        st.session_state[chg_flag_key] = False
                        st.session_state[up_ver_key] += 1
                        st.session_state[f"key_saved_toast_{active_test_id}"] = True
                        st.session_state[f"pending_auto_reeval_{active_test_id}"] = True
                        st.rerun()

                st.divider()
                uploaded_cands = st.file_uploader("Candidates CSV (Optional)", type=["csv"], key=f"cand_uploader_{active_test_id}")
                if uploaded_cands is not None:
                    cand_bytes = uploaded_cands.getvalue()
                    cand_hash = hashlib.md5(cand_bytes).hexdigest()[:8]
                    if st.session_state.get(f"cand_hash_{active_test_id}") != cand_hash:
                        with open(SAVED_CAND_CSV, "wb") as cf:
                            cf.write(cand_bytes)
                        if _drive_backup_on:
                            try:
                                sync_file_to_gdrive(
                                    f"backup_{active_test_id}_candidates.csv",
                                    cand_bytes.decode("utf-8", errors="replace"),
                                    webhook_url=wh_url, folder_id=wh_fid
                                )
                            except Exception:
                                pass
                        st.session_state[f"cand_hash_{active_test_id}"] = cand_hash
                        st.success("Candidates புதுப்பிக்கப்பட்டது!")

        with st.expander("⚙ Scanner & Marks Settings", expanded=False):
                default_q_count = min(MAX_LAYOUT_Q, max(answer_key.keys())) if answer_key else MAX_LAYOUT_Q
                eval_q_count = int(st.number_input(f"Questions (Max: {MAX_LAYOUT_Q})", min_value=1, max_value=MAX_LAYOUT_Q, value=int(default_q_count), step=1, key=f"eval_q_{active_test_id}_{MAX_LAYOUT_Q}_{key_hash}"))
                marks_per_q = st.number_input("Marks per Question", min_value=0.5, max_value=5.0, value=float(APP_CFG.get("default_marks_per_q", 1.5)), step=0.5, key=f"mpq_{active_test_id}")
                sensitivity = st.slider("Shading Sensitivity", 0.25, 0.75, float(APP_CFG.get("default_sensitivity", 0.45)), 0.05, key=f"sens_{active_test_id}")
                invalid_q_raw = st.text_input("Invalid / Grace Questions", placeholder="எ.கா: 12, 45, 88", key=f"invalid_qs_{active_test_id}")
                invalid_q_set = parse_invalid_questions_text(invalid_q_raw)
                if invalid_q_set:
                    st.caption(f"✓ Grace Qs ({len(invalid_q_set)}): {', '.join(str(x) for x in sorted(invalid_q_set))}")
                mode_choice = st.radio("OMR Print Mode", ["Color Print (Pink/Magenta OMR)", "Black & White / Photocopy"], key=f"pmode_{active_test_id}")
                print_mode = "color" if "Color" in mode_choice else "bw"

                # Auto Re-evaluate when a new Answer Key is uploaded
                if st.session_state.pop(f"pending_auto_reeval_{active_test_id}", False) and answer_key:
                    re_cnt = reevaluate_saved_scans_from_audit(
                        TEST_DIR, HISTORY_FILE, answer_key,
                        marks_per_q=marks_per_q, invalid_questions=invalid_q_set,
                        test_id=active_test_id, test_name=active_test_name, exam_date=active_test_date
                    )
                    if re_cnt > 0:
                        st.toast(f"✓ புதிய Answer Key-க்கு {re_cnt} OMR தாள்கள் தானாக Re-evaluate செய்யப்பட்டன!")

                if answer_key and st.button("🔄 Re-evaluate All Saved OMR Scans", use_container_width=True, key=f"btn_reeval_{active_test_id}"):
                    re_cnt = reevaluate_saved_scans_from_audit(
                        TEST_DIR, HISTORY_FILE, answer_key,
                        marks_per_q=marks_per_q, invalid_questions=invalid_q_set,
                        test_id=active_test_id, test_name=active_test_name, exam_date=active_test_date
                    )
                    if re_cnt > 0:
                        st.success(f"✓ {re_cnt} OMR தாள்களின் Marks & Rank List புதுப்பிக்கப்பட்டன!")
                        st.rerun()
                    else:
                        st.info("Re-evaluate செய்ய saved OMR audit files எதுவும் இல்லை.")

                if wh_url and wh_fid:
                    if st.button("↓ Restore Test Backup from Drive", use_container_width=True, key=f"btn_restore_full_{active_test_id}"):
                        with st.spinner("Restore ஆகிறது..."):
                            restore_tests_index_from_gdrive()
                            ok_r, msg_r = restore_full_test_from_gdrive(
                                active_test_id, HISTORY_FILE, SAVED_KEY_FILE, SAVED_CAND_CSV, TEST_LAYOUT_FILE, force=True
                            )
                        if ok_r:
                            st.success(msg_r); st.rerun()
                        else:
                            st.warning(msg_r)

        with st.expander("🗂 Test Manager (New / Date / Delete)", expanded=False):
                new_t_name = st.text_input("புதிய Test பெயர்", placeholder="எ.கா: Mock Test 2")
                new_t_date = st.date_input("Exam Date", value=datetime.now().date(), format="DD/MM/YYYY", key="new_test_exam_date_input")
                if st.button("+ Create New Test", type="primary", use_container_width=True):
                    if new_t_name.strip():
                        push_nav_snapshot()
                        st.session_state.pending_test_id = create_new_test(new_t_name, exam_date=new_t_date.strftime("%d-%m-%Y"))
                        st.rerun()
                    else:
                        st.warning("Test பெயரை டைப் செய்யவும்.")
                st.divider()
                try:
                    default_edit_dt = datetime.strptime(active_test_date, "%d-%m-%Y").date() if active_test_date else datetime.now().date()
                except Exception:
                    default_edit_dt = datetime.now().date()
                edit_t_date = st.date_input("Update Exam Date", value=default_edit_dt, format="DD/MM/YYYY", key=f"edit_exam_date_{active_test_id}")
                if st.button("Update Exam Date", use_container_width=True, key=f"btn_upd_date_{active_test_id}"):
                    update_test_exam_date(active_test_id, edit_t_date.strftime("%d-%m-%Y"))
                    st.toast("தேர்வுத் தேதி புதுப்பிக்கப்பட்டது!")
                    st.rerun()
                if st.button(f"🗑 Delete '{active_test_name}'", use_container_width=True):
                    st.session_state.pending_test_id = delete_test(active_test_id)
                    st.rerun()

        candidates_lookup = build_candidates_lookup(ACTIVE_LAYOUT, SAVED_CAND_CSV)
        inv_sig = "-".join(str(x) for x in sorted(invalid_q_set)) if invalid_q_set else "none"
        settings_sig = f"{active_test_id}_{key_hash}_{MAX_LAYOUT_Q}_{eval_q_count}_{print_mode}_{sensitivity}_{marks_per_q}_{inv_sig}"
        saved_records = load_history(HISTORY_FILE)
        pending_count = sum(1 for r in saved_records if not r.get("Candidate Name", "").strip())

        st.markdown(
            f'<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;'
            f'background:#ffffff;border:1px solid #d8e2ee;border-left:4px solid #0f294a;border-radius:12px;'
            f'padding:10px 16px;margin-bottom:10px;">'
            f'<div><span style="font-size:17px;font-weight:800;color:#0f294a;">{_esc(active_test_name)}</span>'
            f'<span style="font-size:12.5px;color:#64748b;margin-left:8px;">{_esc(active_test_date or "Date not set")} &bull; {eval_q_count}/{MAX_LAYOUT_Q} Qs</span></div>'
            f'<div style="display:flex;gap:8px;align-items:center;">'
            f'<span class="sd-stat-chip sd-chip-navy">Scanned: {len(saved_records)}</span>'
            f'<span class="sd-stat-chip {"sd-chip-green" if pending_count == 0 else "sd-chip-amber"}">Pending Names: {pending_count}</span>'
            f'</div></div>',
            unsafe_allow_html=True,
        )

        NAV_OPTIONS = ["hd_cam", "gallery", "saved", "gen"]
        if "current_tab" not in st.session_state or st.session_state.current_tab not in NAV_OPTIONS:
            st.session_state.current_tab = "hd_cam"
        picked_tab = st.radio(
            "Navigation",
            options=NAV_OPTIONS,
            index=NAV_OPTIONS.index(st.session_state.current_tab),
            format_func=lambda k: {
                "hd_cam": "HD Camera Scan",
                "gallery": "Gallery / PDF Upload",
                "saved": f"Saved Scans ({len(saved_records)})",
                "gen": "Custom OMR Generator"
            }[k],
            horizontal=True,
            label_visibility="collapsed",
            key="nav_radio_widget"
        )
        if picked_tab != st.session_state.current_tab:
            push_nav_snapshot()
            st.session_state.current_tab = picked_tab
        active_nav = st.session_state.current_tab
        sync_url_params(page="test", test_id=active_test_id, tab=active_nav)

        if has_active_or_finishing_bg_job(active_test_id):
            render_bg_status_live(active_test_id)

        def render_inline_details_editor(rec, key_prefix, current_tab_lock):
            st.markdown("##### Candidate Details Editor")
            sp = os.path.join(TEST_DIR, rec.get("strip_file", ""))
            if rec.get("strip_file") and os.path.isfile(sp):
                st.image(sp, width=250)
            reg_val = rec.get("Reg No", "").strip()
            if not reg_val:
                st.caption("⚠ Barcode தெளிவாகப் படிக்கப்படவில்லை — கீழே Reg / Spot ID-ஐ உள்ளிடவும்.")
            r1, r2 = st.columns(2)
            in_reg = r1.text_input("Reg / Spot ID", value=reg_val, key=f"{key_prefix}_reg_{active_test_id}_{rec['id']}")
            in_name = r2.text_input("Candidate Name", value=rec.get("Candidate Name", ""), key=f"{key_prefix}_name_{active_test_id}_{rec['id']}")

            m1, m2 = st.columns(2)
            in_mobile = m1.text_input("Mobile No", value=rec.get("Mobile No", ""), key=f"{key_prefix}_mob_{active_test_id}_{rec['id']}")
            in_dob = m2.text_input("DOB (DD/MM/YYYY)", value=rec.get("Date of Birth", ""), key=f"{key_prefix}_dob_{active_test_id}_{rec['id']}")

            g1, g2, g3 = st.columns(3)
            cur_gen = rec.get("Gender", "")
            gen_opts = GENDER_LIST if cur_gen in GENDER_LIST else [cur_gen] + GENDER_LIST
            in_gender = g1.selectbox("Gender", options=gen_opts, index=gen_opts.index(cur_gen), key=f"{key_prefix}_gen_{active_test_id}_{rec['id']}")
            cur_comm = rec.get("Community", "")
            comm_opts = COMMUNITY_LIST if cur_comm in COMMUNITY_LIST else [cur_comm] + COMMUNITY_LIST
            in_comm = g2.selectbox("Community", options=comm_opts, index=comm_opts.index(cur_comm), key=f"{key_prefix}_comm_{active_test_id}_{rec['id']}")
            cur_pstm = rec.get("PSTM", "")
            pstm_opts = PSTM_LIST if cur_pstm in PSTM_LIST else [cur_pstm] + PSTM_LIST
            in_pstm = g3.selectbox("PSTM", options=pstm_opts, index=pstm_opts.index(cur_pstm), key=f"{key_prefix}_pstm_{active_test_id}_{rec['id']}")

            if st.button("💾 Save Candidate Details", type="primary", key=f"{key_prefix}_save_{active_test_id}_{rec['id']}", use_container_width=True):
                st.session_state.current_tab = current_tab_lock
                update_candidate_info(
                    HISTORY_FILE, rec["id"], in_reg, in_name, in_mobile, in_dob, in_gender, in_comm, in_pstm,
                    test_id=active_test_id, test_name=active_test_name, exam_date=active_test_date
                )
                st.toast(f"'{in_name.strip() or in_reg.strip()}' விவரங்கள் சேமிக்கப்பட்டன!")
                st.rerun()

        def render_swipeable_result_carousel(records_list, state_key_prefix, current_tab_lock, ranked_sorted=None, extra_note="", allow_delete=False, dup_lookup=None):
            total = len(records_list)
            if total == 0:
                return
            idx_key = f"{state_key_prefix}_idx_{active_test_id}"
            st.session_state[idx_key] = max(0, min(total - 1, st.session_state.get(idx_key, 0)))
            cur_idx = st.session_state[idx_key]
            rec = records_list[cur_idx]
            rec_q = int(rec.get("Total Questions") or eval_q_count)
            grace_cnt = int(rec.get("Invalid / Grace", 0) or 0)
            grace_marks = round(grace_cnt * marks_per_q, 2)
            grace_display = f"{grace_cnt} (+{grace_marks})" if grace_cnt > 0 else "0"

            with st.container(border=True):
                nav_sel, nav_gap, nav_prev, nav_next = st.columns([2.8, 0.8, 0.9, 0.9])
                sel_idx = nav_sel.selectbox(
                    "Candidate Result Selector",
                    options=list(range(total)),
                    index=cur_idx,
                    format_func=lambda i: f"{i + 1} / {total} — {format_record_title(records_list[i])} ({records_list[i]['Total Marks']} Marks)",
                    label_visibility="collapsed",
                    key=f"{state_key_prefix}_jump_{active_test_id}_{cur_idx}"
                )
                if sel_idx != cur_idx:
                    st.session_state.current_tab = current_tab_lock
                    st.session_state[idx_key] = sel_idx
                    st.rerun()
                if nav_prev.button("← Previous", key=f"{state_key_prefix}_prev_{active_test_id}_{cur_idx}", disabled=(cur_idx <= 0), use_container_width=True):
                    st.session_state.current_tab = current_tab_lock
                    st.session_state[idx_key] = cur_idx - 1
                    st.rerun()
                if nav_next.button("Next →", type="primary", key=f"{state_key_prefix}_next_{active_test_id}_{cur_idx}", disabled=(cur_idx >= total - 1), use_container_width=True):
                    st.session_state.current_tab = current_tab_lock
                    st.session_state[idx_key] = cur_idx + 1
                    st.rerun()

                if dup_lookup and dup_lookup.get(rec["id"]):
                    st.warning(format_duplicate_alert_text(dup_lookup[rec["id"]], rec["Total Marks"]))

                cand_rank = next((i + 1 for i, r in enumerate(ranked_sorted) if r["id"] == rec["id"]), None) if ranked_sorted is not None else None
                rank_tag = f" &bull; Rank #{cand_rank}" if cand_rank is not None else ""
                st.markdown(
                    f'<div style="display:grid;grid-template-columns:repeat(7,1fr);gap:8px;margin:6px 0 12px 0;">'
                    f'<div style="background:#f8fafc;border:1px solid #e2e8f0;border-radius:10px;padding:8px 6px;text-align:center;">'
                    f'<div style="font-size:11px;font-weight:600;color:#64748b;">Correct</div>'
                    f'<div style="font-size:17px;font-weight:800;color:#15803d;margin-top:2px;">{rec["Correct"]}/{rec_q}</div></div>'
                    f'<div style="background:#f8fafc;border:1px solid #e2e8f0;border-radius:10px;padding:8px 6px;text-align:center;">'
                    f'<div style="font-size:11px;font-weight:600;color:#64748b;">Wrong</div>'
                    f'<div style="font-size:17px;font-weight:800;color:#dc2626;margin-top:2px;">{rec["Wrong"]}</div></div>'
                    f'<div style="background:#f8fafc;border:1px solid #e2e8f0;border-radius:10px;padding:8px 6px;text-align:center;">'
                    f'<div style="font-size:11px;font-weight:600;color:#64748b;">Double Shaded</div>'
                    f'<div style="font-size:17px;font-weight:800;color:#0f172a;margin-top:2px;">{rec["Double Shaded"]}</div></div>'
                    f'<div style="background:#f8fafc;border:1px solid #e2e8f0;border-radius:10px;padding:8px 6px;text-align:center;">'
                    f'<div style="font-size:11px;font-weight:600;color:#64748b;">Option E</div>'
                    f'<div style="font-size:17px;font-weight:800;color:#0f172a;margin-top:2px;">{rec["Option E"]}</div></div>'
                    f'<div style="background:#f8fafc;border:1px solid #e2e8f0;border-radius:10px;padding:8px 6px;text-align:center;">'
                    f'<div style="font-size:11px;font-weight:600;color:#64748b;">Unanswered</div>'
                    f'<div style="font-size:17px;font-weight:800;color:#0f172a;margin-top:2px;">{rec["Unanswered"]}</div></div>'
                    f'<div style="background:#f8fafc;border:1px solid #e2e8f0;border-radius:10px;padding:8px 6px;text-align:center;">'
                    f'<div style="font-size:11px;font-weight:600;color:#64748b;">Invalid (Grace)</div>'
                    f'<div style="font-size:17px;font-weight:800;color:#7c3aed;margin-top:2px;">{grace_display}</div></div>'
                    f'<div style="background:#eff6ff;border:1px solid #bfdbfe;border-radius:10px;padding:8px 6px;text-align:center;">'
                    f'<div style="font-size:11px;font-weight:700;color:#1e40af;">Total Marks{rank_tag}</div>'
                    f'<div style="font-size:17px;font-weight:800;color:#1d4ed8;margin-top:2px;">{rec["Total Marks"]}</div></div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

                col_left, col_right = st.columns([1.05, 1.0], gap="large")
                with col_left:
                    render_inline_details_editor(rec, f"{state_key_prefix}_card", current_tab_lock)
                    if ranked_sorted is not None:
                        render_single_persistent_whatsapp_button(
                            active_test_id, rec,
                            build_whatsapp_result_url(
                                rec, active_test_name, exam_date=active_test_date,
                                rank=cand_rank, total_q=rec_q, marks_per_q=marks_per_q, extra_note=extra_note
                            )
                        )
                    if allow_delete:
                        safe_tf = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in active_test_name)
                        c_dl, c_del = st.columns(2)
                        ap = os.path.join(TEST_DIR, rec.get("audit_file", ""))
                        if rec.get("audit_file") and os.path.isfile(ap):
                            with open(ap, "rb") as af:
                                c_dl.download_button(
                                    f"↓ {rec_q}-Q Audit CSV",
                                    af.read(),
                                    f"{safe_tf}_audit_{rec.get('Reg No', rec['id'])}.csv",
                                    "text/csv",
                                    key=f"{state_key_prefix}_dl_{active_test_id}_{rec['id']}",
                                    use_container_width=True
                                )
                        if c_del.button("🗑 Delete Scan", key=f"{state_key_prefix}_del_{active_test_id}_{rec['id']}", use_container_width=True):
                            st.session_state.current_tab = current_tab_lock
                            delete_scan_record(TEST_DIR, HISTORY_FILE, rec["id"], test_id=active_test_id, test_name=active_test_name, exam_date=active_test_date)
                            st.toast("பதிவு நீக்கப்பட்டது!")
                            st.rerun()

                with col_right:
                    if st.checkbox("Show Annotated OMR Sheet", value=True, key=f"{state_key_prefix}_show_img_{active_test_id}_{rec['id']}"):
                        img_path = os.path.join(TEST_DIR, rec.get("img_file", ""))
                        if rec.get("img_file") and os.path.isfile(img_path):
                            st.image(
                                img_path,
                                caption="Green: Correct | Cyan: Invalid/Grace | Red: Wrong | Orange: Double-Shaded | Blue: Actual key | Grey: Option E",
                                use_container_width=True,
                            )
                        else:
                            st.info("OMR Sheet படம் Local-ல் இல்லை (Google Drive-லிருந்து Restore செய்யப்பட்ட பதிவு).")

        def run_batch_scanner_pipeline(uploaded_files, cache_key_prefix, order_state_key, carousel_prefix, current_tab_lock):
            store = get_bg_scan_store()
            job_key = (active_test_id, cache_key_prefix)

            if uploaded_files:
                cfg = {
                    "test_dir": TEST_DIR, "history_file": HISTORY_FILE,
                    "test_id": active_test_id, "test_name": active_test_name, "exam_date": active_test_date,
                    "answer_key": dict(answer_key), "active_layout": dict(ACTIVE_LAYOUT),
                    "candidates_lookup": dict(candidates_lookup), "eval_q_count": eval_q_count,
                    "print_mode": print_mode, "sensitivity": sensitivity, "marks_per_q": marks_per_q,
                    "invalid_q_set": set(invalid_q_set), "settings_sig": settings_sig,
                    "gemini_api_key": get_gemini_api_key() if _gemini_ocr_on else "",
                    "wh_url": wh_url if _drive_backup_on else "",
                    "wh_fid": wh_fid if _drive_backup_on else "",
                }
                if enqueue_background_scan(active_test_id, cache_key_prefix, uploaded_files, cfg):
                    st.rerun()

            with store["jobs_lock"]:
                job = store["jobs"].get(job_key)
                if not job:
                    return False, False
                ordered_ids = list(job["ordered_ids"])
                failed_names = list(job["failed_names"])
                pdf_errors = list(job["pdf_errors"])
                batch_dup_lookup = dict(job["dup_lookup"])
                batch_dup_summaries = list(job["dup_summaries"])
                is_running = bool(job["is_running"])
                job_status = job.get("status", "")
                done_cnt = int(job.get("done", 0))
                total_cnt = int(job.get("total", 0))

            if job_status == "completed" and total_cnt > 0:
                st.success(f"✓ Background Scan முடிந்தது: **{done_cnt} / {total_cnt}** OMR தாள்கள் சேமிக்கப்பட்டுள்ளன.")
            elif job_status == "cancelled":
                st.warning(f"■ Scan பாதியில் நிறுத்தப்பட்டது: **{done_cnt}** OMR தாள்கள் சேமிக்கப்பட்டுள்ளன.")

            for err_msg in pdf_errors:
                st.error(err_msg)
            if failed_names:
                st.error(f"4 மூலை கருப்பு சதுரங்கள் தெளிவாகத் தெரியாத கோப்புகள்: {', '.join(failed_names)}")
            if batch_dup_summaries:
                st.warning(f"⚠ **Mobile Number Doubling எச்சரிக்கை ({len(batch_dup_summaries)} தாள்):**\n\n" + "\n".join(f"- {l}" for l in batch_dup_summaries))

            st.session_state[order_state_key] = ordered_ids
            has_content = bool(ordered_ids or failed_names or pdf_errors or is_running)
            if ordered_ids:
                latest_all = load_history(HISTORY_FILE)
                id_to_rec = {r["id"]: r for r in latest_all}
                batch_records = [id_to_rec[sid] for sid in ordered_ids if sid in id_to_rec]
                if batch_records:
                    render_swipeable_result_carousel(
                        batch_records, carousel_prefix, current_tab_lock,
                        sorted(latest_all, key=lambda x: (x["Total Marks"], x["Correct"]), reverse=True),
                        allow_delete=False, dup_lookup=batch_dup_lookup
                    )
            return has_content, is_running

        if active_nav == "hd_cam":
            if not answer_key:
                st.warning(f"இடது பக்க Sidebar-ல் உள்ள **Answer Key & Candidates** பகுதியில் '{active_test_name}'-க்கான Answer Key CSV-ஐ Upload செய்யவும்.")
            else:
                sync_uploader_capture_attribute(True)
                st.session_state.setdefault("hd_cam_reset_counter", 0)
                hd_files = st.file_uploader(f"Capture OMR Sheet using HD Camera for '{active_test_name}'", type=["jpg", "jpeg", "png"], accept_multiple_files=True, key=f"hd_cam_uploader_{active_test_id}_{st.session_state.hd_cam_reset_counter}")
                has_batch, is_bg_running = run_batch_scanner_pipeline(hd_files, "hdcam", f"hdcam_batch_order_{active_test_id}", "hdcam_carousel", "hd_cam")
                if has_batch and not is_bg_running:
                    if st.button("Clear HD Camera Session (Keep All Saved Scans)", use_container_width=True):
                        store = get_bg_scan_store()
                        with store["jobs_lock"]:
                            store["jobs"].pop((active_test_id, "hdcam"), None)
                        st.session_state.current_tab = "hd_cam"
                        st.session_state.hd_cam_reset_counter += 1
                        st.session_state[f"hdcam_batch_order_{active_test_id}"] = []
                        st.session_state[f"hdcam_carousel_idx_{active_test_id}"] = 0
                        st.rerun()

        elif active_nav == "gallery":
            if not answer_key:
                st.warning(f"இடது பக்க Sidebar-ல் உள்ள **Answer Key & Candidates** பகுதியில் '{active_test_name}'-க்கான Answer Key CSV-ஐ Upload செய்யவும்.")
            else:
                sync_uploader_capture_attribute(False)
                st.session_state.setdefault("gallery_reset_counter", 0)
                gal_files = st.file_uploader(f"Select OMR Photos or Multi-Page PDFs for '{active_test_name}' (JPG / PNG / PDF)", type=["jpg", "jpeg", "png", "pdf"], accept_multiple_files=True, key=f"gallery_uploader_{active_test_id}_{st.session_state.gallery_reset_counter}")
                has_batch, is_bg_running = run_batch_scanner_pipeline(gal_files, "gallery", f"gallery_batch_order_{active_test_id}", "gallery_carousel", "gallery")
                if has_batch and not is_bg_running:
                    if st.button("Clear Gallery / PDF Batch View (Keep All Saved Scans)", use_container_width=True):
                        store = get_bg_scan_store()
                        with store["jobs_lock"]:
                            store["jobs"].pop((active_test_id, "gallery"), None)
                        st.session_state.current_tab = "gallery"
                        st.session_state.gallery_reset_counter += 1
                        st.session_state[f"gallery_batch_order_{active_test_id}"] = []
                        st.session_state[f"gallery_carousel_idx_{active_test_id}"] = 0
                        st.rerun()

        elif active_nav == "saved":
            records = load_history(HISTORY_FILE)
            if not records:
                st.info(f"'{active_test_name}'-ல் இதுவரை எந்த OMR தாளும் சேமிக்கப்படவில்லை.")
            else:
                for r in records:
                    for k in ("Reg No", "Candidate Name", "Mobile No", "Date of Birth", "Gender", "Community", "PSTM"): r.setdefault(k, "")
                    r.setdefault("Total Questions", eval_q_count)
                    r.setdefault("Invalid / Grace", 0)
                safe_tf = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in active_test_name)

                tb1, tb2, tb3, tb4 = st.columns([1.2, 1.3, 1.1, 1.2])
                view_filter = tb1.selectbox("Filter", ["All Scans", f"Pending Name ({pending_count})"], label_visibility="collapsed", key=f"sv_filt_{active_test_id}")
                sort_mode = tb2.selectbox("Order", ["Scan Order (Latest First)", "Rank List (Highest Marks First)"], label_visibility="collapsed", key=f"sv_sort_{active_test_id}")

                wa_extra_note = st.session_state.get(f"wa_note_{active_test_id}", "")
                with tb3.popover("↗ Bulk WhatsApp", use_container_width=True):
                    wa_extra_note = st.text_input("கூடுதல் செய்தி (Optional)", placeholder="எ.கா: Next Mock Test on Sunday 10:00 AM", key=f"wa_note_{active_test_id}")
                    render_bulk_whatsapp_launcher(active_test_id, records, active_test_name, active_test_date, eval_q_count, marks_per_q, extra_note=wa_extra_note)
                    st.download_button("↓ Download PC Auto-Sender (.py)", generate_pc_autosender_script(records, active_test_name, active_test_date, eval_q_count, marks_per_q, extra_note=wa_extra_note).encode("utf-8"), f"{safe_tf}_whatsapp_autosend.py", "text/x-python", use_container_width=True)

                export_df = pd.DataFrame(records)
                if active_test_date: export_df["Exam Date"] = active_test_date
                date_part = ["Exam Date"] if active_test_date else []
                if "Rank List" in sort_mode:
                    export_df = export_df.sort_values(by=["Total Marks", "Correct"], ascending=[False, False]).reset_index(drop=True)
                    export_df.insert(0, "Rank", export_df.index + 1)
                    summary_cols = ["Rank", "Reg No", "Candidate Name"] + date_part + ["Mobile No", "Date of Birth", "Gender", "Community", "PSTM", "Total Questions", "Correct", "Invalid / Grace", "Wrong", "Double Shaded", "Total Incorrect", "Option E", "Unanswered", "Total Marks", "Scanned Time"]
                else:
                    summary_cols = ["Reg No", "Candidate Name"] + date_part + ["Mobile No", "Date of Birth", "Gender", "Community", "PSTM", "Total Questions", "Correct", "Invalid / Grace", "Wrong", "Double Shaded", "Total Incorrect", "Option E", "Unanswered", "Total Marks", "Scanned Time"]
                summary_df = export_df[summary_cols]

                with tb4.popover("📊 Rank List & Sync", use_container_width=True):
                    st.dataframe(summary_df, use_container_width=True, height=280)
                    b1, b2, b3 = st.columns(3)
                    b1.download_button("↓ CSV", summary_df.to_csv(index=False).encode("utf-8"), f"{safe_tf}_results_{datetime.now().strftime('%Y%m%d')}.csv", "text/csv", type="primary", use_container_width=True)
                    if b2.button("↻ Drive Sync", use_container_width=True):
                        st.session_state.current_tab = "saved"
                        ok_s, msg_s = sync_test_to_gdrive(
                            active_test_id, active_test_name, active_test_date, records,
                            include_extra_files=True, test_dir=TEST_DIR
                        )
                        if ok_s: st.success("Drive-ல் சேமிக்கப்பட்டது!")
                        else: st.error(f"Sync தோல்வி: {msg_s}")
                    if b3.button("🗑 Clear All", use_container_width=True):
                        st.session_state.current_tab = "saved"
                        clear_test_history(TEST_DIR, HISTORY_FILE, test_id=active_test_id, test_name=active_test_name, exam_date=active_test_date); st.rerun()

                if pending_count > 0:
                    if st.button(f"✦ Auto-Read Pending Names ({pending_count}) using Candidates / Gemini OCR", use_container_width=True, key=f"btn_ocr_pending_{active_test_id}"):
                        g_key = get_gemini_api_key() if _gemini_ocr_on else ""
                        pending_list = [r for r in records if not r.get("Candidate Name", "").strip()]
                        ocr_prog = st.progress(0, text="பெயர்கள் படிக்கப்படுகின்றன...")
                        filled_cnt = 0
                        for idx_p, rec_p in enumerate(pending_list, 1):
                            found_nm = lookup_name_by_mobile(rec_p.get("Mobile No", ""), candidates_lookup)
                            if not found_nm and g_key and rec_p.get("strip_file"):
                                sp_path = os.path.join(TEST_DIR, rec_p["strip_file"])
                                if os.path.isfile(sp_path):
                                    s_img = cv2.imread(sp_path)
                                    if s_img is not None:
                                        found_nm = recognize_handwritten_name_with_gemini(s_img, api_key=g_key)
                            if found_nm:
                                rec_p["Candidate Name"] = found_nm
                                filled_cnt += 1
                            ocr_prog.progress(idx_p / max(len(pending_list), 1), text=f"Checked {idx_p}/{len(pending_list)} (Found: {filled_cnt})")
                        ocr_prog.empty()
                        if filled_cnt > 0:
                            save_history(HISTORY_FILE, records, test_id=active_test_id, test_name=active_test_name, exam_date=active_test_date)
                            st.success(f"✓ {filled_cnt} மாணவர்களின் பெயர்கள் தானாக நிரப்பப்பட்டு சேமிக்கப்பட்டன!")
                            st.rerun()
                        else:
                            st.warning("புதிய பெயர்கள் எதுவும் படிக்கப்படவில்லை. App Settings-ல் Gemini OCR Enabled-ஆக உள்ளதா எனச் சரிபார்க்கவும்.")

                ranked_sorted = sorted(records, key=lambda x: (x["Total Marks"], x["Correct"]), reverse=True)
                shown_records = [r for r in (ranked_sorted if "Rank List" in sort_mode else records) if view_filter == "All Scans" or not r.get("Candidate Name", "").strip()]
                render_swipeable_result_carousel(shown_records, "saved_carousel", "saved", ranked_sorted, extra_note=wa_extra_note, allow_delete=True)

        elif active_nav == "gen":
            st.subheader(f"Custom OMR Sheet Generator — {active_test_name}")
            default_omr_subtitle = f"{active_test_name} ({active_test_date}) — OMR ANSWER SHEET" if active_test_date else f"{active_test_name} — OMR ANSWER SHEET"
            g_col1, g_col2 = st.columns(2)
            with g_col1:
                gen_total_q = int(st.number_input("Number of Questions (1 – 200)", min_value=1, max_value=200, value=int(MAX_LAYOUT_Q), step=10, key=f"gen_q_count_{active_test_id}"))
                col_opt1, col_opt2 = st.columns(2)
                gen_num_cols = int(col_opt1.number_input("OMR Columns", min_value=1, max_value=6, value=3, step=1, key=f"gen_num_cols_{active_test_id}"))
                gen_q_per_col = int(col_opt2.number_input("Questions per Column (0 = Auto)", min_value=0, max_value=70, value=0, step=5, key=f"gen_q_per_col_{active_test_id}"))
                gen_centre_title = st.text_input("Centre / Institution Heading", value=str(APP_CFG.get("default_centre_title", "District Employment and Career Guidance Centre, Coimbatore - 29")), key=f"gen_centre_{active_test_id}")
                gen_exam_subtitle = st.text_input("Exam Title & Date on OMR Sheet", value=default_omr_subtitle, key=f"gen_subtitle_{active_test_id}_{active_test_date}")
                gen_color_choice = st.radio("OMR Sheet Print Color", ["Pink OMR (Standard Scanner Friendly)", "Black & White Print"], horizontal=True, key=f"gen_color_{active_test_id}")
            with g_col2:
                gen_onspot_prefix = st.text_input("On-Spot ID Prefix", value="SPOT", key=f"gen_spot_prefix_{active_test_id}")
                s_c1, s_c2 = st.columns(2)
                gen_onspot_start = int(s_c1.number_input("On-Spot Start No", min_value=1, max_value=9999, value=1, step=1, key=f"gen_spot_start_{active_test_id}"))
                gen_onspot_count = int(s_c2.number_input("On-Spot Sheet Count", min_value=1, max_value=1000, value=int(APP_CFG.get("default_onspot_count", 1)), step=1, key=f"gen_spot_count_{active_test_id}"))
                r_c1, r_c2 = st.columns(2)
                gen_skip_n = int(r_c1.number_input("Skip First N Registered", min_value=0, max_value=5000, value=0, step=1, key=f"gen_skip_{active_test_id}"))
                gen_start_reg = int(r_c2.number_input("Auto Reg No Start (if missing)", min_value=1, max_value=999999, value=1001, step=1, key=f"gen_start_reg_{active_test_id}"))
            gen_cand_upload = st.file_uploader("Registered Candidates CSV (Optional)", type=["csv"], key=f"gen_cand_csv_{active_test_id}")

            if st.button(f"Generate {gen_total_q}-Question Custom OMR & Sync Scanner", type="primary", use_container_width=True, key=f"btn_generate_omr_{active_test_id}"):
                st.session_state.current_tab = "gen"
                if gen_cand_upload is not None:
                    gc_bytes = gen_cand_upload.getvalue()
                    with open(SAVED_CAND_CSV, "wb") as cf:
                        cf.write(gc_bytes)
                    if _drive_backup_on:
                        try:
                            sync_file_to_gdrive(f"backup_{active_test_id}_candidates.csv", gc_bytes.decode("utf-8", errors="replace"), webhook_url=wh_url, folder_id=wh_fid)
                        except Exception: pass
                accent_hex, alt_hex = ("#E00070", "#FCE8F0") if "Pink" in gen_color_choice else ("#000000", "#F1F5F9")
                new_layout, base_svg_str = build_omr_base_layout_and_svg(
                    gen_total_q,
                    gen_centre_title.strip() or "District Employment and Career Guidance Centre, Coimbatore - 29",
                    gen_exam_subtitle.strip() or default_omr_subtitle,
                    accent_hex,
                    alt_hex,
                    num_cols=gen_num_cols,
                    q_per_col=(gen_q_per_col if gen_q_per_col > 0 else None),
                )
                def _enr_photo_to_uri(raw_val):
                    v = str(raw_val or "").strip()
                    if not v:
                        return ""
                    if v.startswith("data:image/"):
                        return v
                    if os.path.exists(v):
                        try:
                            with open(v, "rb") as pf:
                                return "data:image/jpeg;base64," + base64.b64encode(pf.read()).decode("ascii")
                        except Exception:
                            return ""
                    url = v
                    m_gd = re.search(r"(?:/d/|id=)([a-zA-Z0-9_-]{15,})", v)
                    if m_gd:
                        url = f"https://drive.google.com/thumbnail?id={m_gd.group(1)}&sz=w300"
                    if url.startswith(("http://", "https://")):
                        try:
                            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                            with urllib.request.urlopen(req, timeout=6) as resp:
                                raw_b = resp.read()
                                ctype = resp.headers.get("Content-Type", "image/jpeg").split(";")[0]
                                if ctype.startswith("image/"):
                                    return f"data:{ctype};base64," + base64.b64encode(raw_b).decode("ascii")
                        except Exception:
                            return url
                    return ""

                enr_df_src = st.session_state.get("enrolled_df")
                if gen_cand_upload is None and enr_df_src is not None and len(enr_df_src) > 0:
                    all_reg_cands = []
                    _epref = st.session_state.get("enr_reg_prefix", "CBD2026")
                    _estart = int(st.session_state.get("enr_start_num", 1))
                    for _idx, _row in enr_df_src.reset_index(drop=True).iterrows():
                        _rd = _row.to_dict()
                        _reg = str(_rd.get("Study_Circle_Reg_No", "")).strip() or f"{_epref}{_estart + _idx:04d}"
                        _nm = _pick_field(_rd, ["full name", "candidate name", "student name", "name"], exclude=["father", "mother", "parent", "guardian", "course", "centre"]) or ""
                        _mb_raw = _pick_field(_rd, ["mobile", "phone", "whatsapp", "contact"], exclude=["parent", "guardian", "father", "mother"]) or ""
                        _mb = re.sub(r"\D", "", str(_mb_raw))[-10:]
                        _dob_raw = _pick_field(_rd, ["dob", "date of birth", "birth"]) or ""
                        _dob_parts = re.findall(r"\d+", str(_dob_raw))
                        if len(_dob_parts) >= 3:
                            if len(_dob_parts[0]) == 4:
                                _dob_digits = f"{int(_dob_parts[2]):02d}{int(_dob_parts[1]):02d}{_dob_parts[0]}"
                            else:
                                _dob_digits = f"{int(_dob_parts[0]):02d}{int(_dob_parts[1]):02d}{_dob_parts[2][-4:]}"
                        else:
                            _dob_digits = re.sub(r"\D", "", str(_dob_raw))[:8]
                        _gender = _pick_field(_rd, ["gender", "sex"]) or ""
                        _comm = _pick_field(_rd, ["community", "category", "caste"]) or ""
                        _pstm = _pick_field(_rd, ["pstm"]) or ""
                        _ph_raw = _pick_field(_rd, ["photo", "passport", "image", "picture", "upload"]) or ""
                        all_reg_cands.append({
                            "reg_no": _reg,
                            "name": str(_nm).strip(),
                            "mobile": _mb,
                            "dob": str(_dob_raw).strip(),
                            "dob_digits": _dob_digits,
                            "gender": str(_gender).strip(),
                            "community": str(_comm).strip(),
                            "pstm": str(_pstm).strip(),
                            "photo_uri": _enr_photo_to_uri(_ph_raw),
                        })
                else:
                    all_reg_cands = parse_candidates_csv_file(SAVED_CAND_CSV, start_reg_no=gen_start_reg)
                for c_item in all_reg_cands:
                    new_layout["candidates_map"][c_item["reg_no"]] = {k: c_item[k] for k in ("name", "mobile", "dob", "gender", "community", "pstm")}
                reg_to_print = all_reg_cands[gen_skip_n:]
                clean_prefix = (gen_onspot_prefix.strip() or "SPOT").upper()
                onspot_cands = []
                for num in range(gen_onspot_start, gen_onspot_start + gen_onspot_count):
                    spot_id = f"{clean_prefix}{num:03d}"
                    onspot_cands.append({"reg_no": spot_id, "name": "", "mobile": "", "dob_digits": "", "gender": "", "community": "", "pstm": ""})
                    new_layout["candidates_map"].setdefault(spot_id, {"name": "", "mobile": "", "dob": "", "gender": "", "community": "", "pstm": ""})
                layout_json_str = json.dumps(new_layout, indent=2)
                with open(TEST_LAYOUT_FILE, "w", encoding="utf-8") as lf:
                    lf.write(layout_json_str)
                try:
                    with open(GLOBAL_LAYOUT_FILE, "w", encoding="utf-8") as gf:
                        gf.write(layout_json_str)
                except Exception: pass
                if _drive_backup_on:
                    try:
                        sync_file_to_gdrive(f"backup_{active_test_id}_layout.json", layout_json_str, webhook_url=wh_url, folder_id=wh_fid)
                    except Exception: pass
                reg_html_str = _render_omr_html_document(reg_to_print, base_svg_str, f"{active_test_name} ({gen_total_q}Q Registered OMR)", accent_hex, False, layout_data=new_layout) if reg_to_print else ""
                onspot_html_str = _render_omr_html_document(onspot_cands, base_svg_str, f"{active_test_name} ({gen_total_q}Q On-Spot OMR)", accent_hex, True, layout_data=new_layout)
                st.session_state[f"gen_bundle_{active_test_id}"] = {"total_q": gen_total_q, "reg_count": len(reg_to_print), "onspot_count": len(onspot_cands), "spot_range": (onspot_cands[0]['reg_no'] if len(onspot_cands) == 1 else f"{onspot_cands[0]['reg_no']} – {onspot_cands[-1]['reg_no']}"), "reg_html": reg_html_str, "onspot_html": onspot_html_str, "preview_html": reg_html_str or onspot_html_str}
                st.rerun()

            gen_bundle = st.session_state.get(f"gen_bundle_{active_test_id}")
            if gen_bundle:
                st.success(f"✓ **{gen_bundle['total_q']} Questions** Custom OMR தயார்! (Registered: **{gen_bundle['reg_count']}** | On-Spot: **{gen_bundle['onspot_count']}** [{gen_bundle['spot_range']}])")
                safe_gf = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in active_test_name)
                dl1, dl2 = st.columns(2)
                if gen_bundle["reg_html"]:
                    dl1.download_button(f"↓ Download Registered OMR ({gen_bundle['reg_count']} Pages - HTML)", gen_bundle["reg_html"].encode("utf-8"), f"{safe_gf}_{gen_bundle['total_q']}Q_registered.html", "text/html", type="primary", use_container_width=True)
                else:
                    dl1.info("Registered OMR வேண்டுமென்றால் மேலே Candidates CSV-ஐ Upload செய்யவும்.")
                dl2.download_button(f"↓ Download On-Spot OMR ({gen_bundle['onspot_count']} {'Page' if gen_bundle['onspot_count'] == 1 else 'Pages'} - HTML)", gen_bundle["onspot_html"].encode("utf-8"), f"{safe_gf}_{gen_bundle['total_q']}Q_onspot.html", "text/html", type="primary", use_container_width=True)
                st.caption("பதிவிறக்கிய HTML கோப்பை Chrome Browser-ல் திறந்து **Ctrl + P** அழுத்தினால் A4 Print அல்லது Save as PDF செய்யலாம்.")
                with st.expander("OMR Sheet Live Preview (Page 1)", expanded=False):
                    components.html(gen_bundle["preview_html"], height=680, scrolling=True)

# ==========================================================
# MODULE C: 100% SEPARATE ONLINE CBT MOCK TEST (TCS iON STYLE)
# ==========================================================
elif st.session_state.app_page == "online_cbt":
    cbt_list = load_cbt_index()
    cbt_ids = [t["id"] for t in cbt_list]
    cbt_id_to_name = {t["id"]: t["name"] for t in cbt_list}
    cbt_id_to_date = {t["id"]: t.get("exam_date", "").strip() for t in cbt_list}

    cbt_opts = ["__none__"] + cbt_ids
    if "pending_cbt_id" in st.session_state:
        st.session_state.cbt_exam_selector = st.session_state.pop("pending_cbt_id")
    if "cbt_exam_selector" not in st.session_state or st.session_state.cbt_exam_selector not in cbt_opts:
        st.session_state.cbt_exam_selector = cbt_ids[0] if cbt_ids else "__none__"

    with st.sidebar:
        st.markdown("**Online CBT Exam**")
        cbt_tid = st.selectbox(
            "Select CBT Exam",
            options=cbt_opts,
            format_func=lambda cid: "-- Select CBT Exam --" if cid == "__none__" else (f"{cbt_id_to_name[cid]} ({cbt_id_to_date[cid]})" if cbt_id_to_date[cid] else cbt_id_to_name[cid]),
            label_visibility="collapsed",
            key="cbt_exam_selector",
        )
        cbt_mode = st.radio(
            "CBT Mode",
            [
                "Student Exam View",
                "Admin: Upload Questions",
                "Admin: CBT Results & Attendance",
            ],
            key="cbt_mode_radio",
        )
        with st.expander("🗂 CBT Exam Manager", expanded=(cbt_tid == "__none__")):
            new_cbt_name = st.text_input("புதிய CBT Exam பெயர்", placeholder="எ.கா: SSC CGL Mock Test 1", key="new_cbt_name_in")
            new_cbt_date = st.date_input("Exam Date", value=datetime.now().date(), format="DD/MM/YYYY", key="new_cbt_date_in")
            if st.button("+ Create CBT Exam", type="primary", use_container_width=True, key="btn_create_cbt"):
                if new_cbt_name.strip():
                    st.session_state.pending_cbt_id = create_new_cbt_exam(new_cbt_name, exam_date=new_cbt_date.strftime("%d-%m-%Y"))
                    st.rerun()
                else:
                    st.warning("CBT Exam பெயரை டைப் செய்யவும்.")
            if cbt_tid != "__none__":
                st.divider()
                if st.button(f"🗑 Delete '{cbt_id_to_name[cbt_tid]}'", use_container_width=True, key="btn_del_cbt"):
                    st.session_state.pending_cbt_id = delete_cbt_exam(cbt_tid)
                    st.rerun()

    sync_url_params(page="online_cbt", cbt_id=cbt_tid)

    if cbt_tid == "__none__":
        st.markdown(
            f'<div class="sd-sec-hdr" style="margin-bottom:10px;"><span class="sd-sec-ico">{SVG_ICONS["cbt"]}</span>'
            f'<h3 class="sd-sec-title">Online CBT Mock Test</h3></div>',
            unsafe_allow_html=True,
        )
        st.info("இடது பக்க Sidebar-ல் **CBT Exam Manager** மூலம் புதிய Online CBT Exam-ஐ உருவாக்கவும்.")
        st.stop()

    cbt_test_name = cbt_id_to_name[cbt_tid]
    CBT_DIR, CBT_Q_FILE, CBT_RES_FILE, CBT_IMG_DIR = get_cbt_paths(cbt_tid)

    cbt_ar_key = f"cbt_ar_{cbt_tid}"
    if _drive_backup_on and not st.session_state.get(cbt_ar_key):
        if not os.path.exists(CBT_Q_FILE) or not load_cbt_results(CBT_RES_FILE):
            ok_cr, msg_cr = restore_full_cbt_from_gdrive(cbt_tid, CBT_Q_FILE, CBT_RES_FILE, force=False)
            if ok_cr:
                st.toast(f"☁️ {msg_cr}")
        st.session_state[cbt_ar_key] = True

    def _load_cbt_questions():
        if os.path.exists(CBT_Q_FILE):
            try:
                with open(CBT_Q_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return {"duration_min": 60, "questions": []}
        return {"duration_min": 60, "questions": []}

    cbt_data = _load_cbt_questions()
    questions = cbt_data.get("questions", [])

    # ======================================================
    # 1. ADMIN: Upload Questions CSV + Optional Diagrams
    # ======================================================
    if cbt_mode == "Admin: Upload Questions":
        st.markdown(f"### 💻 CBT Question Bank — {cbt_test_name}")
        st.caption(
            "CSV Columns: `q_no, section, question, image_file, opt_a, opt_b, opt_c, opt_d, answer, marks, neg_marks` "
            "(`question` மற்றும் options-ல் `$x^2$` போன்ற LaTeX formulas பயன்படுத்தலாம்.)"
        )

        dur_min = int(
            st.number_input(
                "Exam Duration (Minutes)",
                min_value=5,
                max_value=240,
                value=int(cbt_data.get("duration_min", 60)),
                step=5,
            )
        )
        q_csv = st.file_uploader("Upload Questions CSV", type=["csv"], key=f"cbt_csv_{cbt_tid}")
        q_imgs = st.file_uploader(
            "Upload Question Images/Diagrams (Optional, Multiple PNG/JPG)",
            type=["png", "jpg", "jpeg"],
            accept_multiple_files=True,
            key=f"cbt_imgs_{cbt_tid}",
        )

        if st.button("💾 Save Question Bank", type="primary", use_container_width=True):
            if q_imgs:
                for img_f in q_imgs:
                    with open(os.path.join(CBT_IMG_DIR, img_f.name), "wb") as out_f:
                        out_f.write(img_f.getvalue())
            if q_csv is not None:
                df_q = pd.read_csv(q_csv).fillna("")
                parsed_qs = []
                for idx, row in df_q.iterrows():
                    parsed_qs.append({
                        "q_no": int(row.get("q_no", idx + 1)),
                        "section": str(row.get("section", "General")).strip() or "General",
                        "question": str(row.get("question", "")).strip(),
                        "image_file": str(row.get("image_file", "")).strip(),
                        "options": {
                            "A": str(row.get("opt_a", "")).strip(),
                            "B": str(row.get("opt_b", "")).strip(),
                            "C": str(row.get("opt_c", "")).strip(),
                            "D": str(row.get("opt_d", "")).strip(),
                        },
                        "answer": str(row.get("answer", "")).strip().upper(),
                        "marks": float(row.get("marks", 1.0) or 1.0),
                        "neg_marks": float(row.get("neg_marks", 0.25) or 0.25),
                    })
                cbt_data = {"duration_min": dur_min, "questions": parsed_qs}
            else:
                cbt_data["duration_min"] = dur_min

            raw_q_json = json.dumps(cbt_data, indent=2, ensure_ascii=False)
            with open(CBT_Q_FILE, "w", encoding="utf-8") as f:
                f.write(raw_q_json)
            if _drive_backup_on:
                try:
                    sync_file_to_gdrive(f"cbt_backup_{cbt_tid}_questions.json", raw_q_json)
                except Exception:
                    pass
            st.success(f"✓ {len(cbt_data.get('questions', []))} கேள்விகள் சேமிக்கப்பட்டன! Duration: {dur_min} mins.")
            st.rerun()

        if questions:
            st.info(f"தற்போது **{len(questions)}** கேள்விகள் உள்ளன | நேரம்: **{cbt_data.get('duration_min', 60)} min**")
            st.dataframe(
                pd.DataFrame([
                    {
                        "Q": q["q_no"], "Section": q["section"], "Question": q["question"][:60],
                        "Image": q["image_file"], "Ans": q["answer"], "Marks": q["marks"], "Neg": q["neg_marks"],
                    }
                    for q in questions
                ]),
                use_container_width=True,
                height=260,
            )

    # ======================================================
    # 2. ADMIN: CBT RESULTS & ATTENDANCE (Dedicated View)
    # ======================================================
    elif cbt_mode == "Admin: CBT Results & Attendance":
        st.markdown(f"### 📊 CBT Results & Attendance — {cbt_test_name}")
        cbt_results = load_cbt_results(CBT_RES_FILE)

        if not cbt_results:
            st.info("இந்த CBT தேர்வை இன்னும் எந்த மாணவரும் சமர்ப்பிக்கவில்லை.")
        else:
            df_res = pd.DataFrame(cbt_results)
            df_res = df_res.sort_values(by=["Total Marks", "Correct"], ascending=[False, False]).reset_index(drop=True)
            df_res.insert(0, "Rank", df_res.index + 1)

            k1, k2, k3 = st.columns(3)
            k1.metric("Total Attended", len(df_res))
            k2.metric("Highest Score", df_res["Total Marks"].max())
            k3.metric("Average Score", round(float(df_res["Total Marks"].mean()), 2))

            show_cols = [c for c in ["Rank", "Reg No", "Candidate Name", "Mobile No", "Total Questions", "Correct", "Wrong", "Unanswered", "Total Marks", "Submitted Time"] if c in df_res.columns]
            st.dataframe(df_res[show_cols], use_container_width=True, height=380)

            safe_cbt = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in cbt_test_name)
            rc1, rc2 = st.columns(2)
            rc1.download_button(
                "↓ Download CBT Rank List (CSV)",
                df_res[show_cols].to_csv(index=False).encode("utf-8"),
                f"{safe_cbt}_CBT_Results_{datetime.now().strftime('%Y%m%d')}.csv",
                "text/csv",
                type="primary",
                use_container_width=True,
            )
            if rc2.button("🗑 Clear All CBT Results", use_container_width=True, key=f"btn_clr_cbt_{cbt_tid}"):
                save_cbt_results(CBT_RES_FILE, [], cbt_id=cbt_tid)
                st.toast("அனைத்து CBT முடிவுகளும் நீக்கப்பட்டன.")
                st.rerun()

    # ======================================================
    # 3. STUDENT: TCS iON CBT EXAM INTERFACE
    # ======================================================
    else:
        if not questions:
            st.warning("இந்த CBT Exam-க்கு இன்னும் Questions CSV Upload செய்யப்படவில்லை.")
            st.stop()

        # Auto-sync enrolled student list if not loaded yet (needed for Strict Login)
        if st.session_state.get("enrolled_df", pd.DataFrame()).empty and _enr_url:
            df_auto_cbt, _ = fetch_enrollment_records_from_webhook()
            if df_auto_cbt is not None and not df_auto_cbt.empty:
                st.session_state.enrolled_df = df_auto_cbt

        sess_prefix = f"cbt_{cbt_tid}"
        st.session_state.setdefault(f"{sess_prefix}_started", False)
        st.session_state.setdefault(f"{sess_prefix}_submitted", False)
        st.session_state.setdefault(f"{sess_prefix}_idx", 0)
        st.session_state.setdefault(f"{sess_prefix}_answers", {})
        st.session_state.setdefault(f"{sess_prefix}_review", set())
        st.session_state.setdefault(f"{sess_prefix}_visited", set())
        st.session_state.setdefault(f"{sess_prefix}_end_ts", 0.0)
        st.session_state.setdefault(f"{sess_prefix}_student", {"reg": "", "name": "", "mobile": ""})

        # ---- Step A: Strict Student Login (Enrollment ID + Registered Mobile Match) ----
        if not st.session_state[f"{sess_prefix}_started"]:
            st.markdown(f"## {cbt_test_name} — Online CBT Mock Test")
            with st.container(border=True):
                c1, c2 = st.columns(2)
                st_reg = c1.text_input("Enrollment ID / Reg No *", placeholder="e.g. CBD20270001")
                st_mob = c2.text_input("Registered Mobile Number *", placeholder="10 digit mobile number")
                st.caption(
                    f"Total Questions: **{len(questions)}** | Duration: **{cbt_data.get('duration_min', 60)} Minutes** | "
                    "Registered Enrollment ID & Mobile Number இரண்டும் சரியாகப் பொருந்தினால் மட்டுமே தேர்வு தொடங்கும்."
                )

                if st.button("Start Exam ▶", type="primary", use_container_width=True):
                    reg_clean = st_reg.strip().upper()
                    mob_clean = re.sub(r"\D", "", st_mob.strip())[-10:]

                    if not reg_clean or len(mob_clean) != 10:
                        st.error("Enrollment ID மற்றும் 10-இலக்க Registered Mobile Number இரண்டையும் கட்டாயம் உள்ளிடவும்.")
                    else:
                        enr_df_chk = st.session_state.get("enrolled_df", pd.DataFrame()).copy()
                        if not enr_df_chk.empty and "Study_Circle_Reg_No" not in enr_df_chk.columns:
                            p_pref = st.session_state.get("enr_reg_prefix", "CBD2027")
                            p_start = int(st.session_state.get("enr_start_num", 1))
                            enr_df_chk.insert(0, "Study_Circle_Reg_No", [f"{p_pref}{p_start + i:04d}" for i in range(len(enr_df_chk))])

                        if enr_df_chk.empty or "Study_Circle_Reg_No" not in enr_df_chk.columns:
                            st.error("Enrolled மாணவர் பட்டியல் Load ஆகவில்லை. Admin-ஐ தொடர்பு கொள்ளவும்.")
                        else:
                            mob_col = next((c for c in enr_df_chk.columns if "mobile" in c.lower() or "phone" in c.lower()), None)
                            name_col = next((c for c in enr_df_chk.columns if "name" in c.lower() and not any(x in c.lower() for x in ("father", "mother", "parent", "course"))), None)
                            if not mob_col:
                                st.error("Enrolled Sheet-ல் Mobile Number column காணப்படவில்லை.")
                            else:
                                enr_df_chk["_reg_norm"] = enr_df_chk["Study_Circle_Reg_No"].astype(str).str.strip().str.upper()
                                enr_df_chk["_mob_norm"] = (
                                    enr_df_chk[mob_col]
                                    .astype(str)
                                    .str.replace(r"\.0$", "", regex=True)
                                    .str.replace(r"\D", "", regex=True)
                                    .str[-10:]
                                )
                                matched = enr_df_chk[
                                    (enr_df_chk["_reg_norm"] == reg_clean) & (enr_df_chk["_mob_norm"] == mob_clean)
                                ]
                                if matched.empty:
                                    st.error("❌ Enrollment ID அல்லது Registered Mobile Number தவறாக உள்ளது. பதிவு செய்த விவரங்களைச் சரியாக உள்ளிடவும்.")
                                else:
                                    stu_row = matched.iloc[0]
                                    reg_name = str(stu_row[name_col]).strip() if name_col else reg_clean
                                    st.session_state[f"{sess_prefix}_student"] = {
                                        "reg": reg_clean,
                                        "name": reg_name,
                                        "mobile": mob_clean,
                                    }
                                    st.session_state[f"{sess_prefix}_started"] = True
                                    st.session_state[f"{sess_prefix}_submitted"] = False
                                    st.session_state[f"{sess_prefix}_answers"] = {}
                                    st.session_state[f"{sess_prefix}_review"] = set()
                                    st.session_state[f"{sess_prefix}_visited"] = {questions[0]["q_no"]}
                                    st.session_state[f"{sess_prefix}_idx"] = 0
                                    st.session_state[f"{sess_prefix}_end_ts"] = time.time() + int(cbt_data.get("duration_min", 60)) * 60
                                    st.session_state.pop(f"{sess_prefix}_saved_to_cbt", None)
                                    st.rerun()

        # ---- Step B: Result Summary After Submit ----
        elif st.session_state[f"{sess_prefix}_submitted"]:
            answers = st.session_state[f"{sess_prefix}_answers"]
            correct = wrong = unans = 0
            total_marks = 0.0
            for q in questions:
                sel = answers.get(q["q_no"], "")
                if not sel:
                    unans += 1
                elif sel == q["answer"]:
                    correct += 1
                    total_marks += float(q.get("marks", 1.0))
                else:
                    wrong += 1
                    total_marks -= float(q.get("neg_marks", 0.25))
            total_marks = round(total_marks, 2)

            stu = st.session_state[f"{sess_prefix}_student"]
            st.success(f"✓ தேர்வு சமர்ப்பிக்கப்பட்டது! ({stu['name']} — {stu['reg']})")
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Correct", f"{correct}/{len(questions)}")
            m2.metric("Wrong", wrong)
            m3.metric("Unanswered", unans)
            m4.metric("Final Score", total_marks)

            # Save ONLY into dedicated CBT results file (NEVER touches OMR history.json)
            saved_flag = f"{sess_prefix}_saved_to_cbt"
            if not st.session_state.get(saved_flag):
                cbt_res = load_cbt_results(CBT_RES_FILE)
                cbt_res.insert(0, {
                    "id": f"cbt_{int(time.time())}",
                    "Reg No": stu["reg"],
                    "Candidate Name": stu["name"],
                    "Mobile No": stu["mobile"],
                    "Total Questions": len(questions),
                    "Correct": correct,
                    "Wrong": wrong,
                    "Unanswered": unans,
                    "Total Marks": total_marks,
                    "Submitted Time": datetime.now().strftime("%d-%m-%Y %I:%M %p"),
                })
                save_cbt_results(CBT_RES_FILE, cbt_res, cbt_id=cbt_tid)
                st.session_state[saved_flag] = True

            if st.button("Exit / Next Candidate", use_container_width=True):
                for k in list(st.session_state.keys()):
                    if k.startswith(sess_prefix):
                        del st.session_state[k]
                st.rerun()

        # ---- Step C: Live TCS iON Exam Screen with 1-Second JS Countdown Timer ----
        else:
            rem_sec = max(0, int(st.session_state[f"{sess_prefix}_end_ts"] - time.time()))
            if rem_sec <= 0:
                st.session_state[f"{sess_prefix}_submitted"] = True
                st.rerun()

            stu = st.session_state[f"{sess_prefix}_student"]
            components.html(
                f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
                body{{margin:0;padding:0;font-family:"Plus Jakarta Sans",Arial,sans-serif;}}
                .bar{{display:flex;justify-content:space-between;align-items:center;background:#0f294a;color:#fff;padding:11px 18px;border-radius:10px;}}
                .t{{font-size:16px;font-weight:800;color:#fde047;letter-spacing:0.5px;}}
                </style></head><body>
                <div class="bar">
                  <div><b>{_esc(cbt_test_name)}</b> &nbsp;|&nbsp; {_esc(stu["name"])} ({_esc(stu["reg"])})</div>
                  <div class="t" id="cbtTimer">⏱ Time Left: --:--:--</div>
                </div>
                <script>
                  let s = {rem_sec};
                  const el = document.getElementById("cbtTimer");
                  function tick(){{
                    if(s < 0) s = 0;
                    const h = String(Math.floor(s/3600)).padStart(2,'0');
                    const m = String(Math.floor((s%3600)/60)).padStart(2,'0');
                    const sc = String(s%60).padStart(2,'0');
                    el.innerText = "⏱ Time Left: " + h + ":" + m + ":" + sc;
                    if(s <= 60) el.style.color = "#f87171";
                    if(s > 0) s--;
                  }}
                  tick();
                  setInterval(tick, 1000);
                </script></body></html>""",
                height=52,
                scrolling=False,
            )

            sections = list(dict.fromkeys(q["section"] for q in questions))
            cur_idx = st.session_state[f"{sess_prefix}_idx"]
            cur_q = questions[cur_idx]
            st.session_state[f"{sess_prefix}_visited"].add(cur_q["q_no"])

            sec_cols = st.columns(len(sections))
            for s_i, sec_name in enumerate(sections):
                is_active_sec = (cur_q["section"] == sec_name)
                if sec_cols[s_i].button(
                    sec_name,
                    type="primary" if is_active_sec else "secondary",
                    use_container_width=True,
                    key=f"{sess_prefix}_sec_{sec_name}",
                ):
                    first_i = next(i for i, q in enumerate(questions) if q["section"] == sec_name)
                    st.session_state[f"{sess_prefix}_idx"] = first_i
                    st.rerun()

            col_q, col_pal = st.columns([2.6, 1.1], gap="large")
            with col_q:
                with st.container(border=True):
                    st.markdown(
                        f"**Question No. {cur_q['q_no']}** &nbsp;·&nbsp; "
                        f"<span style='color:#15803d;'>+{cur_q['marks']}</span> / "
                        f"<span style='color:#dc2626;'>-{cur_q['neg_marks']}</span>",
                        unsafe_allow_html=True,
                    )
                    st.divider()
                    st.markdown(cur_q["question"])

                    if cur_q.get("image_file"):
                        img_p = os.path.join(CBT_IMG_DIR, cur_q["image_file"])
                        if os.path.isfile(img_p):
                            st.image(img_p, use_container_width=True)

                    opt_keys = ["A", "B", "C", "D"]
                    prev_ans = st.session_state[f"{sess_prefix}_answers"].get(cur_q["q_no"])
                    picked = st.radio(
                        "Select your answer:",
                        options=opt_keys,
                        index=opt_keys.index(prev_ans) if prev_ans in opt_keys else None,
                        format_func=lambda k: f"{k})  {cur_q['options'].get(k, '')}",
                        key=f"{sess_prefix}_opt_{cur_q['q_no']}",
                    )

                b1, b2, b3, b4 = st.columns([1.4, 1.1, 1.4, 1.0])
                if b1.button("Mark for Review & Next", use_container_width=True):
                    if picked:
                        st.session_state[f"{sess_prefix}_answers"][cur_q["q_no"]] = picked
                    st.session_state[f"{sess_prefix}_review"].add(cur_q["q_no"])
                    st.session_state[f"{sess_prefix}_idx"] = min(len(questions) - 1, cur_idx + 1)
                    st.rerun()

                if b2.button("Clear Response", use_container_width=True):
                    st.session_state[f"{sess_prefix}_answers"].pop(cur_q["q_no"], None)
                    st.session_state[f"{sess_prefix}_review"].discard(cur_q["q_no"])
                    st.rerun()

                if b3.button("Save & Next →", type="primary", use_container_width=True):
                    if picked:
                        st.session_state[f"{sess_prefix}_answers"][cur_q["q_no"]] = picked
                    st.session_state[f"{sess_prefix}_review"].discard(cur_q["q_no"])
                    st.session_state[f"{sess_prefix}_idx"] = min(len(questions) - 1, cur_idx + 1)
                    st.rerun()

                if b4.button("Submit Test", use_container_width=True):
                    if picked:
                        st.session_state[f"{sess_prefix}_answers"][cur_q["q_no"]] = picked
                    st.session_state[f"{sess_prefix}_submitted"] = True
                    st.rerun()

            with col_pal:
                with st.container(border=True):
                    st.markdown("**Question Palette**")
                    st.markdown(
                        '<div style="font-size:11px;display:flex;flex-wrap:wrap;gap:6px;margin-bottom:10px;">'
                        '<span style="background:#16a34a;color:#fff;padding:2px 6px;border-radius:4px;">Answered</span>'
                        '<span style="background:#dc2626;color:#fff;padding:2px 6px;border-radius:4px;">Not Answered</span>'
                        '<span style="background:#7c3aed;color:#fff;padding:2px 6px;border-radius:4px;">Review</span>'
                        '<span style="background:#e2e8f0;color:#0f172a;padding:2px 6px;border-radius:4px;">Not Visited</span>'
                        '</div>',
                        unsafe_allow_html=True,
                    )
                    ans_map = st.session_state[f"{sess_prefix}_answers"]
                    rev_set = st.session_state[f"{sess_prefix}_review"]
                    vis_set = st.session_state[f"{sess_prefix}_visited"]

                    pal_css = []
                    for q in questions:
                        qn = q["q_no"]
                        cls = f"st-key-{sess_prefix}_pal_{qn}"
                        if qn in rev_set:
                            bg, fg = "#7c3aed", "#ffffff"
                        elif qn in ans_map:
                            bg, fg = "#16a34a", "#ffffff"
                        elif qn in vis_set:
                            bg, fg = "#dc2626", "#ffffff"
                        else:
                            bg, fg = "#e2e8f0", "#0f172a"
                        ring = "box-shadow:0 0 0 2.5px #0f294a;" if qn == cur_q["q_no"] else ""
                        pal_css.append(
                            f".{cls} button {{background:{bg} !important;color:{fg} !important;"
                            f"border:none !important;padding:4px 0 !important;font-weight:700 !important;{ring}}}"
                        )
                    st.markdown("<style>" + "".join(pal_css) + "</style>", unsafe_allow_html=True)

                    p_cols = st.columns(4)
                    for i, q in enumerate(questions):
                        qn = q["q_no"]
                        if p_cols[i % 4].button(str(qn), key=f"{sess_prefix}_pal_{qn}", use_container_width=True):
                            st.session_state[f"{sess_prefix}_idx"] = i
                            st.rerun()

# ==========================================================
# MODULE D: APP SETTINGS (Live Status, ON/OFF Toggles & Defaults)
# ==========================================================
elif st.session_state.app_page == "settings":
    sync_url_params(page="settings")
    st.markdown(
        f'<div class="sd-sec-hdr" style="margin-bottom:10px;"><span class="sd-sec-ico">{SVG_ICONS["settings"]}</span>'
        f'<h3 class="sd-sec-title">App Settings</h3></div>',
        unsafe_allow_html=True,
    )

    cur_cfg = load_app_settings()
    g_key_val = get_gemini_api_key()
    gd_u, gd_f, gd_e = get_gdrive_webhook_config()
    enr_u, enr_t = get_enrollment_webhook_config()

    st.markdown("#### Integrations Status & Controls")
    st.caption("இங்கிருந்து Gemini OCR, Google Drive Auto-Backup மற்றும் Enrollment Form Sync ஆகியவற்றின் நிலையைச் சரிபார்த்து, தேவைக்கேற்ப ON / OFF செய்துகொள்ளலாம்.")

    col_s1, col_s2, col_s3 = st.columns(3, gap="medium")

    with col_s1:
        g_enabled = bool(cur_cfg.get("enable_gemini_ocr", True))
        if not g_key_val:
            g_badge = '<span class="sd-badge sd-badge-warn">Key Missing</span>'
        elif g_enabled:
            g_badge = '<span class="sd-badge sd-badge-on">● Enabled &amp; Ready</span>'
        else:
            g_badge = '<span class="sd-badge sd-badge-off">○ Disabled (OFF)</span>'
        st.markdown(
            f'<div class="sd-set-card"><div class="sd-set-head"><div class="sd-set-title">Gemini Name OCR</div>{g_badge}</div>'
            f'<div class="sd-set-desc">OMR தாளில் கையெழுத்தில் எழுதிய மாணவர் பெயரைத் தானாகப் படித்து நிரப்பும்.</div>'
            f'<div class="sd-set-meta">API Key: {_esc(mask_secret_preview(g_key_val))}</div></div>',
            unsafe_allow_html=True,
        )
        new_g_toggle = st.toggle("Enable Gemini Handwriting OCR", value=g_enabled, key="set_toggle_gemini_ocr")
        if new_g_toggle != g_enabled:
            cur_cfg["enable_gemini_ocr"] = new_g_toggle
            save_app_settings(cur_cfg)
            st.toast("Gemini OCR " + ("Enabled" if new_g_toggle else "Disabled"))
            st.rerun()
        if st.button("Test Gemini API Key", use_container_width=True, key="set_btn_test_gemini"):
            with st.spinner("Gemini API Key சோதிக்கப்படுகிறது..."):
                ok_g, msg_g = test_gemini_api_key()
            if ok_g: st.success(msg_g)
            else: st.error(msg_g)

    with col_s2:
        d_enabled = bool(cur_cfg.get("enable_gdrive_backup", True))
        d_configured = bool(gd_u and gd_f)
        if not d_configured:
            d_badge = '<span class="sd-badge sd-badge-warn">Not Configured</span>'
        elif d_enabled:
            d_badge = '<span class="sd-badge sd-badge-on">● Auto-Backup ON</span>'
        else:
            d_badge = '<span class="sd-badge sd-badge-off">○ Auto-Backup OFF</span>'
        st.markdown(
            f'<div class="sd-set-card"><div class="sd-set-head"><div class="sd-set-title">Google Drive Sync</div>{d_badge}</div>'
            f'<div class="sd-set-desc">OMR Tests, Answer Keys, Scans மற்றும் Online CBT Exams அனைத்தையும் தானாக Backup/Restore செய்யும்.</div>'
            f'<div class="sd-set-meta">Folder ID: {_esc(mask_secret_preview(gd_f))}</div></div>',
            unsafe_allow_html=True,
        )
        new_d_toggle = st.toggle("Enable Google Drive Auto-Backup", value=d_enabled, key="set_toggle_gdrive_backup")
        if new_d_toggle != d_enabled:
            cur_cfg["enable_gdrive_backup"] = new_d_toggle
            save_app_settings(cur_cfg, sync_cloud=new_d_toggle)
            st.toast("Google Drive Auto-Backup " + ("Enabled" if new_d_toggle else "Disabled"))
            st.rerun()
        dc_a, dc_b = st.columns(2)
        if dc_a.button("Test Drive Sync", use_container_width=True, key="set_btn_test_drive"):
            with st.spinner("Google Drive இணைப்பு சோதிக்கப்படுகிறது..."):
                ok_d, msg_d = test_gdrive_connection()
            if ok_d: st.success(msg_d)
            else: st.error(msg_d)
        if dc_b.button("Restore Tests", use_container_width=True, key="set_btn_restore_tests", disabled=(not d_configured)):
            with st.spinner("Google Drive-லிருந்து Test பட்டியல் Restore ஆகிறது..."):
                ok_r, msg_r = restore_tests_index_from_gdrive()
                restore_cbt_index_from_gdrive()
            if ok_r: st.success(msg_r)
            else: st.warning(msg_r)

    with col_s3:
        e_enabled = bool(cur_cfg.get("enable_enrollment_autosync", True))
        e_configured = bool(enr_u)
        if not e_configured:
            e_badge = '<span class="sd-badge sd-badge-warn">Not Configured</span>'
        elif e_enabled:
            e_badge = '<span class="sd-badge sd-badge-on">● Auto-Sync ON</span>'
        else:
            e_badge = '<span class="sd-badge sd-badge-off">○ Auto-Sync OFF</span>'
        st.markdown(
            f'<div class="sd-set-card"><div class="sd-set-head"><div class="sd-set-title">Enrollment Form Sync</div>{e_badge}</div>'
            f'<div class="sd-set-desc">Enrollment பக்கம் திறந்தவுடன் Google Form மாணவர் பதிவுகளைத் தானாக Sync செய்யும்.</div>'
            f'<div class="sd-set-meta">Webhook: {_esc("Configured" if e_configured else "Not configured")} | Token: {_esc(mask_secret_preview(enr_t))}</div></div>',
            unsafe_allow_html=True,
        )
        new_e_toggle = st.toggle("Auto-Sync Enrollment on Open", value=e_enabled, key="set_toggle_enr_autosync")
        if new_e_toggle != e_enabled:
            cur_cfg["enable_enrollment_autosync"] = new_e_toggle
            save_app_settings(cur_cfg)
            st.toast("Enrollment Auto-Sync " + ("Enabled" if new_e_toggle else "Disabled"))
            st.rerun()
        if st.button("Test Enrollment Sync", use_container_width=True, key="set_btn_test_enr"):
            with st.spinner("Google Form Sync சோதிக்கப்படுகிறது..."):
                ok_e, msg_e = test_enrollment_connection()
            if ok_e: st.success(msg_e)
            else: st.error(msg_e)

    st.divider()
    st.markdown("#### Default Preferences")
    with st.container(border=True):
        with st.form("app_defaults_form"):
            p_centre = st.text_input("Default OMR Institution / Centre Heading", value=str(cur_cfg.get("default_centre_title", DEFAULT_APP_SETTINGS["default_centre_title"])))
            p_enr_hdr = st.text_input("Default Printable Enrollment Form & ID Card Heading", value=str(cur_cfg.get("default_enr_heading", DEFAULT_APP_SETTINGS["default_enr_heading"])))
            pc1, pc2, pc3 = st.columns(3)
            p_mpq = pc1.number_input("Default Marks per Question", min_value=0.5, max_value=5.0, value=float(cur_cfg.get("default_marks_per_q", 1.5)), step=0.5)
            p_sens = pc2.slider("Default Shading Sensitivity", 0.25, 0.75, float(cur_cfg.get("default_sensitivity", 0.45)), 0.05)
            p_spot = int(pc3.number_input("Default On-Spot OMR Sheet Count", min_value=1, max_value=1000, value=int(cur_cfg.get("default_onspot_count", 1)), step=1))
            fb1, fb2 = st.columns([2, 1])
            submitted_prefs = fb1.form_submit_button("Save Default Preferences", type="primary", use_container_width=True)
            reset_prefs = fb2.form_submit_button("Reset to Defaults", use_container_width=True)

            if submitted_prefs:
                cur_cfg.update({
                    "default_centre_title": p_centre.strip() or DEFAULT_APP_SETTINGS["default_centre_title"],
                    "default_enr_heading": p_enr_hdr.strip() or DEFAULT_APP_SETTINGS["default_enr_heading"],
                    "default_marks_per_q": float(p_mpq),
                    "default_sensitivity": float(p_sens),
                    "default_onspot_count": int(p_spot),
                })
                save_app_settings(cur_cfg)
                st.session_state["enr_form_heading"] = cur_cfg["default_enr_heading"]
                clear_cached_default_widget_keys()
                st.success("✓ Default Preferences சேமிக்கப்பட்டன!")
                st.rerun()
            elif reset_prefs:
                save_app_settings(dict(DEFAULT_APP_SETTINGS))
                st.session_state["enr_form_heading"] = DEFAULT_APP_SETTINGS["default_enr_heading"]
                clear_cached_default_widget_keys()
                st.success("✓ இயல்புநிலை அமைப்புகள் (Defaults) மீட்டெடுக்கப்பட்டன!")
                st.rerun()

    with st.expander("Secrets Checklist (Read-Only)", expanded=False):
        sec_items = [
            ("GEMINI_API_KEY", bool(g_key_val), "Handwritten student name OCR"),
            ("GDRIVE_WEBHOOK_URL", bool(gd_u), "Google Apps Script Backup Webhook"),
            ("DRIVE_FOLDER_ID", bool(gd_f), "Google Drive Backup Folder ID"),
            ("ENROLLMENT_WEBHOOK_URL", bool(enr_u), "Google Form Enrollment Sync URL"),
            ("ENROLLMENT_WEBHOOK_TOKEN", bool(enr_t), "Enrollment Sync Security Token"),
        ]
        rows_html = []
        for s_name, s_ok, s_desc in sec_items:
            b_cls = "sd-badge-on" if s_ok else "sd-badge-warn"
            b_txt = "✓ Configured" if s_ok else "✕ Missing"
            rows_html.append(
                f'<div class="sd-secret-row"><div><b>{s_name}</b> <span style="color:#64748b;">— {s_desc}</span></div>'
                f'<span class="sd-badge {b_cls}">{b_txt}</span></div>'
            )
        st.markdown("".join(rows_html), unsafe_allow_html=True)
        st.caption("Secrets-ஐ மாற்ற: Local PC-ல் `.streamlit/secrets.toml` கோப்பையும், Streamlit Cloud-ல் **Manage app → Settings → Secrets** பகுதியையும் பயன்படுத்தவும்.")
