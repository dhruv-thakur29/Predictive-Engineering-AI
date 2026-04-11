"""
app.py — Predictive Engineering Intelligence v5
- Dark / Light mode toggle
- Centered landing page with inline repo input
- Improved sidebar (friendly, readable)
- Rate-limit aware error messages
- All previous features intact
"""

import os
import html
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="Predictive Engineering Intelligence",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────────
# THEME STATE
# ─────────────────────────────────────────────────────────────────

if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = True
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "analysis_data" not in st.session_state:
    st.session_state.analysis_data = None

# ─────────────────────────────────────────────────────────────────
# THEME TOKENS
# ─────────────────────────────────────────────────────────────────

def T():
    """Returns the active theme token dict."""
    if st.session_state.dark_mode:
        return {
            "bg":          "#050912",
            "bg2":         "#070d1a",
            "bg3":         "#0a1428",
            "border":      "#0f1f3d",
            "border2":     "#1d4ed8",
            "text":        "#f1f5f9",
            "text2":       "#94a3b8",
            "text3":       "#475569",
            "text4":       "#334155",
            "accent":      "#3b82f6",
            "accent2":     "#1d4ed8",
            "accent3":     "#60a5fa",
            "plot_paper":  "rgba(0,0,0,0)",
            "plot_bg":     "rgba(0,0,0,0)",
            "plot_grid":   "#0f1f3d",
            "plot_tick":   "#334155",
            "sidebar_bg":  "#070d1a",
            "sidebar_border": "#0f1f3d",
            "gauge_steps": [
                {"range": [0,  30],  "color": "#061a10"},
                {"range": [30, 60],  "color": "#1a1a06"},
                {"range": [60, 80],  "color": "#1a0d06"},
                {"range": [80, 100], "color": "#1a0606"},
            ],
            "lb_bg":       "#070d1a",
            "lb_border":   "#0f1f3d",
        }
    else:
        return {
            "bg":          "#f8fafc",
            "bg2":         "#ffffff",
            "bg3":         "#f1f5f9",
            "border":      "#e2e8f0",
            "border2":     "#3b82f6",
            "text":        "#0f172a",
            "text2":       "#334155",
            "text3":       "#64748b",
            "text4":       "#94a3b8",
            "accent":      "#2563eb",
            "accent2":     "#1d4ed8",
            "accent3":     "#3b82f6",
            "plot_paper":  "rgba(0,0,0,0)",
            "plot_bg":     "rgba(0,0,0,0)",
            "plot_grid":   "#e2e8f0",
            "plot_tick":   "#94a3b8",
            "sidebar_bg":  "#ffffff",
            "sidebar_border": "#e2e8f0",
            "gauge_steps": [
                {"range": [0,  30],  "color": "#dcfce7"},
                {"range": [30, 60],  "color": "#fef9c3"},
                {"range": [60, 80],  "color": "#ffedd5"},
                {"range": [80, 100], "color": "#fee2e2"},
            ],
            "lb_bg":       "#f8fafc",
            "lb_border":   "#e2e8f0",
        }


# ─────────────────────────────────────────────────────────────────
# DYNAMIC CSS
# ─────────────────────────────────────────────────────────────────

def inject_css():
    t = T()
    st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=Outfit:wght@300;400;600;700;800&display=swap');

html, body, [class*="css"] {{
    font-family: 'Outfit', sans-serif;
    letter-spacing: 0.01em;
}}
.main {{
    background: {t['bg']} !important;
}}
.stApp {{
    background: {t['bg']} !important;
}}

/* ── Sidebar ─────────────────────────────── */
section[data-testid="stSidebar"] {{
    background: {t['sidebar_bg']} !important;
    border-right: 1px solid {t['sidebar_border']} !important;
}}
section[data-testid="stSidebar"] > div {{ padding-top: 1.6rem; }}

/* ── Sidebar text ────────────────────────── */
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span {{
    color: {t['text2']} !important;
}}

/* ── Brand ───────────────────────────────── */
.brand-label {{
    font-family: 'Space Mono', monospace;
    font-size: .58rem; color: {t['accent']};
    letter-spacing: .22em; text-transform: uppercase;
    margin-bottom: 2px;
}}
.brand-title {{
    font-size: 1.3rem; font-weight: 800;
    color: {t['text']}; line-height: 1.2;
    margin: 0 0 1.2rem;
}}
.brand-title span {{ color: {t['accent']}; }}

/* ── Sidebar step items ───────────────────── */
.step-item {{
    display: flex; align-items: flex-start; gap: 10px;
    padding: 8px 0; border-bottom: 1px solid {t['border']};
}}
.step-num {{
    font-family: 'Space Mono', monospace;
    font-size: .58rem; color: {t['accent2']};
    background: {'#0f2044' if st.session_state.dark_mode else '#dbeafe'};
    border-radius: 4px; padding: 2px 5px;
    margin-top: 2px; flex-shrink: 0;
}}
.step-text {{ font-size: .76rem; color: {t['text3']}; line-height: 1.45; }}
.step-text b {{ color: {t['text2']} !important; }}

/* ── Sidebar info box ─────────────────────── */
.sidebar-info {{
    background: {'#071228' if st.session_state.dark_mode else '#eff6ff'};
    border: 1px solid {t['border']};
    border-left: 3px solid {t['accent']};
    border-radius: 8px; padding: 10px 12px;
    margin-top: 12px;
}}
.sidebar-info p {{
    font-size: .73rem; color: {t['text3']};
    margin: 0; line-height: 1.6;
}}

/* ── Landing hero ────────────────────────── */
.hero-wrap {{
    text-align: center;
    padding: 4rem 1rem 2rem;
    background: radial-gradient(ellipse 70% 40% at 50% 0%,
        {'#0d2051' if st.session_state.dark_mode else '#dbeafe'} 0%, transparent 70%);
    margin-bottom: 1.5rem;
}}
.hero-eyebrow {{
    font-family: 'Space Mono', monospace;
    font-size: .62rem; color: {t['accent']};
    letter-spacing: .22em; margin-bottom: 14px;
}}
.hero-title {{
    font-size: 2.8rem; font-weight: 800;
    color: {t['text']}; line-height: 1.1;
    margin: 0 0 14px;
}}
.hero-title em {{ font-style: normal; color: {t['accent']}; }}
.hero-sub {{
    font-size: .98rem; font-weight: 300; color: {t['text3']};
    max-width: 500px; margin: 0 auto 2.2rem; line-height: 1.65;
}}

/* ── Center input box on landing ──────────── */
.center-input-wrap {{
    max-width: 580px;
    margin: 0 auto 1rem;
}}
.center-input-wrap .stTextInput input {{
    background: {t['bg2']} !important;
    border: 1.5px solid {t['border2']} !important;
    border-radius: 10px !important;
    color: {t['text']} !important;
    font-family: 'Space Mono', monospace !important;
    font-size: .85rem !important;
    padding: 12px 16px !important;
    text-align: center !important;
}}
.center-input-wrap .stTextInput input:focus {{
    border-color: {t['accent3']} !important;
    box-shadow: 0 0 0 3px {'rgba(59,130,246,0.15)' if st.session_state.dark_mode else 'rgba(37,99,235,0.12)'} !important;
}}
.center-btn {{
    display: flex; justify-content: center; margin-top: 8px;
}}

/* ── Pipeline cards ──────────────────────── */
.pipeline-card {{
    background: {t['bg2']};
    border: 1px solid {t['border']};
    border-radius: 12px;
    padding: 20px 18px 18px;
    height: 100%;
    position: relative; overflow: hidden;
    transition: border-color .2s, transform .2s;
}}
.pipeline-card::before {{
    content: ''; position: absolute; top: 0; left: 0; right: 0; height: 2px;
    background: linear-gradient(90deg, {t['accent2']}, {t['accent']}, {t['accent3']});
}}
.pipeline-card:hover {{
    border-color: {t['accent2']};
    transform: translateY(-2px);
}}
.pipeline-card .num {{
    font-family: 'Space Mono', monospace;
    font-size: .58rem; color: {t['accent2']};
    letter-spacing: .2em; margin-bottom: 10px; display: block;
}}
.pipeline-card h4 {{
    margin: 0 0 7px; font-size: .9rem;
    color: {t['text']}; font-weight: 700;
}}
.pipeline-card p {{
    margin: 0; font-size: .78rem; color: {t['text3']}; line-height: 1.55;
}}

/* ── Section header ──────────────────────── */
.section-header {{
    font-family: 'Space Mono', monospace;
    font-size: .6rem; color: {t['accent2']};
    letter-spacing: .18em; text-transform: uppercase;
    margin: 0 0 10px;
    display: flex; align-items: center; gap: 8px;
}}
.section-header::after {{
    content: ''; flex: 1; height: 1px;
    background: linear-gradient(90deg, {t['border']} 0%, transparent 100%);
}}

/* ── Metric cards ────────────────────────── */
[data-testid="metric-container"] {{
    background: {t['bg2']} !important;
    border: 1px solid {t['border']} !important;
    border-radius: 10px !important;
    padding: 14px 18px !important;
}}
[data-testid="metric-container"] label {{
    font-size: .67rem !important;
    font-family: 'Space Mono', monospace !important;
    color: {t['text4']} !important;
    letter-spacing: .08em !important;
    text-transform: uppercase !important;
}}
[data-testid="metric-container"] [data-testid="stMetricValue"] {{
    font-family: 'Space Mono', monospace !important;
    color: {t['text']} !important;
    font-size: 1.65rem !important;
}}

/* ── Gauge wrapper ───────────────────────── */
.health-gauge-wrap {{
    background: {t['bg2']};
    border: 1px solid {t['border']};
    border-radius: 12px;
    padding: 4px 8px 0;
}}

/* ── Analysis header ─────────────────────── */
.analysis-header {{
    background: {t['bg2']};
    border: 1px solid {t['border']};
    border-left: 3px solid {t['accent']};
    border-radius: 10px; padding: 14px 20px; margin-bottom: 18px;
}}
.analysis-header h2 {{
    margin: 0 0 2px; font-size: 1.15rem; font-weight: 700; color: {t['text']};
}}
.analysis-header code {{
    background: {'#0f1f3d' if st.session_state.dark_mode else '#dbeafe'};
    border-radius: 4px; padding: 1px 7px;
    font-family: 'Space Mono', monospace; font-size: .82rem; color: {t['accent3']};
}}
.analysis-header .badge {{
    display: inline-block;
    font-family: 'Space Mono', monospace;
    font-size: .6rem; font-weight: 700;
    padding: 2px 9px; border-radius: 20px;
    letter-spacing: .08em; margin-left: 8px;
}}

/* ── Leaderboard ─────────────────────────── */
.leaderboard-row {{
    display: flex; align-items: center; gap: 12px;
    padding: 9px 14px; border-radius: 8px; margin-bottom: 5px;
    background: {t['lb_bg']}; border: 1px solid {t['lb_border']};
    transition: border-color .15s;
}}
.leaderboard-row:hover {{ border-color: {t['accent2']}; }}
.leaderboard-rank {{
    font-family: 'Space Mono', monospace;
    font-size: .66rem; color: {t['text4']}; min-width: 22px; text-align: center;
}}
.leaderboard-name {{ flex: 1; font-size: .81rem; color: {t['text2']}; font-weight: 600; }}
.leaderboard-stat {{ font-family: 'Space Mono', monospace; font-size: .73rem; }}
.leaderboard-files {{ color: {t['text4']}; font-size: .7rem; }}

/* ── Log box ─────────────────────────────── */
.log-box {{
    background: {'#030709' if st.session_state.dark_mode else '#f8fafc'};
    border: 1px solid {t['border']}; border-radius: 8px;
    padding: 12px 16px;
    font-family: 'Space Mono', monospace; font-size: .7rem;
    color: {t['text3']}; max-height: 180px; overflow-y: auto; line-height: 2;
}}

/* ── Health labels ───────────────────────── */
.health-critical {{ background:#3d0a0a; color:#ff4b4b; border:1px solid #7f1d1d; }}
.health-at-risk  {{ background:#3d1f0a; color:#f97316; border:1px solid #7c2d12; }}
.health-stable   {{ background:#0a2a1a; color:#22c55e; border:1px solid #14532d; }}

/* ── Expanders ───────────────────────────── */
[data-testid="stExpander"] {{
    background: {t['bg2']} !important;
    border: 1px solid {t['border']} !important;
    border-radius: 8px !important; margin-bottom: 4px !important;
}}
[data-testid="stExpander"]:hover {{ border-color: {t['accent2']} !important; }}

/* ── Progress bar ────────────────────────── */
.stProgress > div > div {{
    background: linear-gradient(90deg, {t['accent2']}, {t['accent']}, {t['accent3']}) !important;
}}

/* ── Primary button ──────────────────────── */
.stButton button[kind="primary"] {{
    background: linear-gradient(135deg, {t['accent2']}, {t['accent']}) !important;
    border: none !important; font-family: 'Outfit', sans-serif !important;
    font-weight: 700 !important; letter-spacing: .04em !important;
    border-radius: 8px !important; color: #fff !important;
    transition: transform .15s !important;
}}
.stButton button[kind="primary"]:hover {{
    transform: translateY(-1px);
    background: linear-gradient(135deg, {t['accent']}, {t['accent3']}) !important;
}}

/* ── Download buttons ────────────────────── */
.stDownloadButton button {{
    background: {t['bg2']} !important;
    border: 1px solid {t['accent2']} !important;
    color: {t['accent3']} !important;
    font-family: 'Space Mono', monospace !important;
    font-size: .73rem !important; border-radius: 8px !important;
}}
.stDownloadButton button:hover {{ background: {t['bg3']} !important; }}

/* ── Divider ─────────────────────────────── */
hr {{ border-color: {t['border']} !important; margin: 1.2rem 0 !important; }}

/* ── Theme toggle button ─────────────────── */
.theme-toggle {{
    font-family: 'Space Mono', monospace;
    font-size: .7rem; cursor: pointer;
    background: {'#0f1f3d' if st.session_state.dark_mode else '#dbeafe'};
    color: {t['accent3']}; border: 1px solid {t['border']};
    border-radius: 20px; padding: 4px 12px;
    display: inline-flex; align-items: center; gap: 6px;
    margin-bottom: 14px;
}}

/* ── Dataframe ───────────────────────────── */
[data-testid="stDataFrame"] {{
    border: 1px solid {t['border']} !important;
    border-radius: 8px !important; overflow: hidden !important;
}}

/* ── Chatbot panel ───────────────────────── */
.chat-wrap {{
    background: {t['bg2']};
    border: 1px solid {t['border']};
    border-radius: 12px;
    padding: 16px 18px 12px;
    margin-bottom: 8px;
}}
.chat-msg-user {{
    background: {'#0f2044' if st.session_state.dark_mode else '#dbeafe'};
    border: 1px solid {t['border2']};
    border-radius: 10px 10px 2px 10px;
    padding: 10px 14px; margin: 6px 0 6px 40px;
    font-size: .84rem; color: {t['text']};
    line-height: 1.6;
}}
.chat-msg-ai {{
    background: {t['bg3']};
    border: 1px solid {t['border']};
    border-radius: 10px 10px 10px 2px;
    padding: 10px 14px; margin: 6px 40px 6px 0;
    font-size: .84rem; color: {t['text2']};
    line-height: 1.6;
}}
.chat-label {{
    font-family: 'Space Mono', monospace;
    font-size: .58rem; letter-spacing: .14em;
    color: {t['text4']}; margin-bottom: 3px;
}}
.fix-plan {{
    background: {'#030d1a' if st.session_state.dark_mode else '#f0f9ff'};
    border: 1px solid {t['border2']};
    border-radius: 8px; padding: 14px 16px;
    font-size: .82rem; color: {t['text2']}; line-height: 1.7;
    margin-top: 10px;
}}
.suggested-q {{
    display: inline-block;
    background: {'#071228' if st.session_state.dark_mode else '#eff6ff'};
    border: 1px solid {t['border']};
    border-radius: 20px; padding: 4px 12px; margin: 3px 3px;
    font-size: .73rem; color: {t['accent3']}; cursor: pointer;
}}

/* ── Hide streamlit chrome ───────────────── */
#MainMenu {{ visibility: hidden; }}
footer {{ visibility: hidden; }}
</style>
""", unsafe_allow_html=True)


inject_css()

# ─────────────────────────────────────────────────────────────────
# CONSTANTS
# ─────────────────────────────────────────────────────────────────

RISK_COLORS = {
    "CRITICAL": "#ff4b4b",
    "HIGH":     "#f97316",
    "MEDIUM":   "#eab308",
    "LOW":      "#22c55e",
}

MOCK_DATA = {
    "repo_url": "https://github.com/pallets/flask",
    "summary": {
        "total_files": 38, "critical": 2, "high": 6, "medium": 18, "low": 12,
        "avg_risk_score": 33.5,
        "language_breakdown": {"Python": 38},
        "top_risk_files": [
            {"file": "src/flask/app.py",      "risk_score": 74.2, "risk_level": "CRITICAL", "language": "Python"},
            {"file": "src/flask/testing.py",  "risk_score": 61.0, "risk_level": "HIGH",     "language": "Python"},
            {"file": "src/flask/cli.py",      "risk_score": 55.3, "risk_level": "HIGH",     "language": "Python"},
            {"file": "src/flask/wrappers.py", "risk_score": 42.1, "risk_level": "MEDIUM",   "language": "Python"},
            {"file": "src/flask/helpers.py",  "risk_score": 38.7, "risk_level": "MEDIUM",   "language": "Python"},
        ],
    },
    "files": {
        "src/flask/app.py": {
            "risk_score": 74.2, "risk_level": "CRITICAL", "language": "Python",
            "factors": {"bug_fix_ratio":0.85,"churn":0.92,"velocity":0.90,"complexity":0.78,"maintainability":0.65,"author_spread":0.60},
            "raw_inputs": {"commit_count":120,"bug_fix_count":102,"bug_fix_ratio":0.85,"churn":4600,"complexity":19.5,"maintainability":35.0,"author_count":6,"last_modified":"2024-03-15"},
            "radon": {"complexity_rank":"D","mi_rank":"C"},
            "pydriller": {"authors":["Armin Ronacher","David Lord","Jeff Widman","Grey Li","Markus Unterwaditzer","Hsiaoming Yang"]},
        },
        "src/flask/testing.py": {
            "risk_score": 61.0, "risk_level": "HIGH", "language": "Python",
            "factors": {"bug_fix_ratio":0.70,"churn":0.60,"velocity":0.50,"complexity":0.55,"maintainability":0.50,"author_spread":0.40},
            "raw_inputs": {"commit_count":80,"bug_fix_count":56,"bug_fix_ratio":0.70,"churn":3000,"complexity":13.8,"maintainability":50.0,"author_count":4,"last_modified":"2024-02-20"},
            "radon": {"complexity_rank":"C","mi_rank":"B"},
            "pydriller": {"authors":["Armin Ronacher","David Lord","Grey Li","Jeff Widman"]},
        },
        "src/flask/cli.py": {
            "risk_score": 55.3, "risk_level": "HIGH", "language": "Python",
            "factors": {"bug_fix_ratio":0.60,"churn":0.55,"velocity":0.20,"complexity":0.50,"maintainability":0.45,"author_spread":0.50},
            "raw_inputs": {"commit_count":65,"bug_fix_count":39,"bug_fix_ratio":0.60,"churn":2750,"complexity":12.5,"maintainability":55.0,"author_count":5,"last_modified":"2023-11-10"},
            "radon": {"complexity_rank":"C","mi_rank":"B"},
            "pydriller": {"authors":["Armin Ronacher","David Lord","Grey Li","Jeff Widman","Hsiaoming Yang"]},
        },
        "src/flask/wrappers.py": {
            "risk_score": 42.1, "risk_level": "MEDIUM", "language": "Python",
            "factors": {"bug_fix_ratio":0.40,"churn":0.35,"velocity":0.05,"complexity":0.30,"maintainability":0.35,"author_spread":0.30},
            "raw_inputs": {"commit_count":40,"bug_fix_count":16,"bug_fix_ratio":0.40,"churn":1750,"complexity":7.5,"maintainability":65.0,"author_count":3,"last_modified":"2023-08-01"},
            "radon": {"complexity_rank":"B","mi_rank":"A"},
            "pydriller": {"authors":["Armin Ronacher","David Lord","Grey Li"]},
        },
        "src/flask/helpers.py": {
            "risk_score": 38.7, "risk_level": "MEDIUM", "language": "Python",
            "factors": {"bug_fix_ratio":0.35,"churn":0.30,"velocity":0.05,"complexity":0.28,"maintainability":0.30,"author_spread":0.25},
            "raw_inputs": {"commit_count":35,"bug_fix_count":12,"bug_fix_ratio":0.35,"churn":1500,"complexity":7.0,"maintainability":70.0,"author_count":3,"last_modified":"2023-07-15"},
            "radon": {"complexity_rank":"B","mi_rank":"A"},
            "pydriller": {"authors":["Armin Ronacher","David Lord","Grey Li"]},
        },
    },
}

# ─────────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────────

def health_label(summary: dict):
    total = max(summary.get("total_files", 1), 1)
    pct   = (summary.get("critical", 0) + summary.get("high", 0)) / total
    crit  = summary.get("critical", 0)
    if crit >= 3 or pct > 0.30: return "CRITICAL", "health-critical"
    if crit >= 1 or pct > 0.15: return "AT RISK",  "health-at-risk"
    return "STABLE", "health-stable"


def compute_health_score(summary: dict) -> int:
    total    = max(summary.get("total_files", 1), 1)
    critical = summary.get("critical", 0)
    high     = summary.get("high", 0)
    medium   = summary.get("medium", 0)
    avg_risk = summary.get("avg_risk_score", 50)
    danger   = (critical * 1.0 + high * 0.6 + medium * 0.2) / total
    score    = 100 - (danger * 60) - (avg_risk * 0.4)
    return max(0, min(100, round(score)))


def gauge_chart(health_score: int) -> go.Figure:
    t = T()
    if health_score >= 70:   color, label = "#22c55e", "HEALTHY"
    elif health_score >= 45: color, label = "#eab308", "AT RISK"
    else:                    color, label = "#ff4b4b", "CRITICAL"

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=health_score,
        number={"font": {"size": 42, "color": color, "family": "Space Mono"}, "suffix": ""},
        gauge={
            "axis": {
                "range": [0, 100], "tickwidth": 1,
                "tickcolor": t["border"],
                "tickfont": {"color": t["text4"], "size": 10},
            },
            "bar": {"color": color, "thickness": 0.25},
            "bgcolor": "rgba(0,0,0,0)", "borderwidth": 0,
            "steps": t["gauge_steps"],
            "threshold": {"line": {"color": color, "width": 3}, "thickness": 0.75, "value": health_score},
        },
        title={
            "text": f"Repo Health Score<br><span style='font-size:0.8rem;color:{color}'>{label}</span>",
            "font": {"color": t["text2"], "size": 13},
        },
    ))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", font_color=t["text2"],
        height=230, margin=dict(l=20, r=20, t=40, b=10),
    )
    return fig


def contributor_leaderboard(files: dict) -> pd.DataFrame:
    author_stats: dict = {}
    for filepath, fdata in files.items():
        risk_score = fdata.get("risk_score", 0)
        risk_level = fdata.get("risk_level", "LOW")
        pd_data    = fdata.get("pydriller", {})
        authors    = pd_data.get("authors", [])
        if not authors:
            authors = fdata.get("raw_inputs", {}).get("authors", [])
        for author in authors:
            if not author or author.strip() == "": continue
            if author not in author_stats:
                author_stats[author] = {"files_touched": 0, "total_risk": 0.0,
                                        "critical_files": 0, "high_files": 0}
            s = author_stats[author]
            s["files_touched"] += 1
            s["total_risk"]    += risk_score
            if risk_level == "CRITICAL": s["critical_files"] += 1
            elif risk_level == "HIGH":   s["high_files"]     += 1

    if not author_stats: return pd.DataFrame()
    rows = []
    for author, s in author_stats.items():
        avg_risk = round(s["total_risk"] / max(s["files_touched"], 1), 1)
        rows.append({"Contributor": author, "Files Touched": s["files_touched"],
                     "Avg Risk Score": avg_risk, "Critical Files": s["critical_files"],
                     "High Files": s["high_files"]})
    df = pd.DataFrame(rows)
    return df.sort_values("Avg Risk Score", ascending=False).reset_index(drop=True)


def commit_trend_chart(files: dict) -> go.Figure:
    t = T()
    points = []
    for filepath, fdata in files.items():
        raw      = fdata.get("raw_inputs", {})
        last_mod = raw.get("last_modified", "")
        risk     = fdata.get("risk_score", 0)
        if not last_mod or str(last_mod) in ("None", "unknown", ""): continue
        try:
            date_str = str(last_mod).split(" ")[0].split("T")[0]
            parts    = date_str.split("-")
            if len(parts) >= 2:
                points.append({"month": f"{parts[0]}-{parts[1].zfill(2)}", "risk": risk})
        except Exception:
            continue

    if len(points) < 2: return None
    df    = pd.DataFrame(points)
    trend = (df.groupby("month")["risk"].agg(["mean","count"]).reset_index()
             .rename(columns={"mean":"avg_risk","count":"file_count"}).sort_values("month"))
    if len(trend) < 2: return None
    trend["smoothed"] = trend["avg_risk"].rolling(window=3, min_periods=1).mean().round(1)

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=trend["month"], y=trend["smoothed"], fill="tozeroy",
        fillcolor="rgba(59,130,246,0.08)",
        line=dict(color=t["accent"], width=2.5), mode="lines", name="Avg Risk",
        hovertemplate="<b>%{x}</b><br>Avg Risk: %{y:.1f}<extra></extra>",
    ))
    fig.add_trace(go.Scatter(
        x=trend["month"], y=trend["avg_risk"], mode="markers",
        marker=dict(
            color=trend["avg_risk"],
            colorscale=[[0,"#22c55e"],[0.45,"#eab308"],[0.7,"#f97316"],[1,"#ff4b4b"]],
            cmin=0, cmax=100, size=8, line=dict(width=1, color=t["bg"]),
        ),
        name="Monthly",
        hovertemplate="<b>%{x}</b><br>Avg Risk: %{y:.1f}<br>Files: %{customdata}",
        customdata=trend["file_count"],
    ))
    fig.update_layout(
        xaxis=dict(tickfont=dict(color=t["plot_tick"], size=10), gridcolor=t["plot_grid"], zeroline=False),
        yaxis=dict(range=[0,100], tickfont=dict(color=t["plot_tick"], size=10),
                   gridcolor=t["plot_grid"], zeroline=False, title="Avg Risk Score"),
        paper_bgcolor=t["plot_paper"], plot_bgcolor=t["plot_bg"], font_color=t["text2"],
        height=220, margin=dict(l=10,r=10,t=10,b=10), showlegend=False, hovermode="x unified",
    )
    return fig


def factor_chart(factors: dict) -> go.Figure:
    t      = T()
    labels = [k.replace("_", " ").title() for k in factors]
    values = [round(v * 100, 1) for v in factors.values()]
    colors = ["#ff4b4b" if v >= 70 else "#f97316" if v >= 45 else "#eab308" if v >= 25 else "#22c55e" for v in values]
    fig = go.Figure(go.Bar(
        x=values, y=labels, orientation="h",
        marker_color=colors, text=[f"{v}%" for v in values], textposition="outside",
    ))
    fig.update_layout(
        xaxis=dict(range=[0,115], showgrid=False, zeroline=False, tickfont=dict(color=t["plot_tick"])),
        yaxis=dict(autorange="reversed", tickfont=dict(color=t["text2"])),
        paper_bgcolor=t["plot_paper"], plot_bgcolor=t["plot_bg"],
        height=250, margin=dict(l=0,r=50,t=10,b=5), showlegend=False,
    )
    return fig


def validate_report(report: str) -> list:
    required = ["## Executive Summary","## Repository Health Overview","## Top Risk Files",
                "## Detailed Findings","## Systemic Patterns","## Prioritised Action Plan","## Risk Trajectory"]
    issues = [s for s in required if s not in report]
    if len(report.strip()) < 600:
        issues.append(f"Report very short ({len(report)} chars)")
    return issues


def sh(label: str):
    """Render a styled section header."""
    st.markdown(f'<p class="section-header">{label}</p>', unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────────────────────────

with st.sidebar:
    # Theme toggle at the very top
    mode_icon = "☀️ Light Mode" if st.session_state.dark_mode else "🌙 Dark Mode"
    if st.button(mode_icon, key="theme_btn"):
        st.session_state.dark_mode = not st.session_state.dark_mode
        st.rerun()

    st.markdown(
        "<p class='brand-label'>Predictive</p>"
        "<h2 class='brand-title'>Engineering<br><span>Intelligence</span></h2>",
        unsafe_allow_html=True,
    )

    repo_url = st.text_input(
        "GitHub Repository URL",
        placeholder="https://github.com/owner/repo",
        help="Paste any public GitHub repository URL",
    )
    if repo_url:
        if repo_url.startswith("https://github.com/") and repo_url.count("/") >= 4:
            st.success("✓ Valid repository URL")
        else:
            st.error("Format: https://github.com/owner/repo")

    max_commits = st.slider(
        "Commits to analyse",
        min_value=50, max_value=500, value=150, step=50,
        help="More commits = more accurate history, but slower. 150 is a good balance.",
    )
    use_mock = st.checkbox(
        "Use demo data instead",
        value=False,
        help="Skip live analysis and use sample data — great for demos.",
    )
    analyze_btn = st.button("🔍 Analyse Repository", use_container_width=True, type="primary")

    st.markdown("<br>", unsafe_allow_html=True)

    # Pipeline steps
    steps = [
        ("01", "PyDriller",    "Mines commit history — bug-fix ratio, code churn, author velocity"),
        ("02", "Radon",        "Measures cyclomatic complexity + maintainability index per file"),
        ("03", "Risk Engine",  "Combines 6 factors into a 0–100 risk score per file"),
        ("04", "AI Agents",    "3 AI agents: Risk Analyst → Code Reviewer → Report Writer"),
    ]
    for num, title, desc in steps:
        st.markdown(
            f'<div class="step-item">'
            f'<span class="step-num">{num}</span>'
            f'<span class="step-text"><b>{title}</b><br>{desc}</span>'
            f'</div>',
            unsafe_allow_html=True,
        )

    st.markdown(
        "<div class='sidebar-info'><p>"
        "💡 <b>Tip:</b> Use demo mode first to preview the full dashboard, "
        "then paste a real repo URL for live analysis."
        "</p></div>",
        unsafe_allow_html=True,
    )


# ─────────────────────────────────────────────────────────────────
# DASHBOARD
# ─────────────────────────────────────────────────────────────────

def render_dashboard(data: dict, report: str):
    t = T()
    summary      = data["summary"]
    files        = data["files"]
    repo         = data["repo_url"]
    short        = repo.replace("https://github.com/", "")
    health, health_cls = health_label(summary)
    health_score = compute_health_score(summary)

    badge_style = {
        "health-critical": "#3d0a0a;color:#ff4b4b;border:1px solid #7f1d1d",
        "health-at-risk":  "#3d1f0a;color:#f97316;border:1px solid #7c2d12",
        "health-stable":   "#0a2a1a;color:#22c55e;border:1px solid #14532d",
    }.get(health_cls, "")

    st.markdown(
        f"<div class='analysis-header'>"
        f"<h2>Analysis &nbsp;<code>{short}</code>"
        f"&nbsp;<span class='badge' style='background:{badge_style}'>{health}</span></h2>"
        f"</div>",
        unsafe_allow_html=True,
    )

    # ── Row 1: Gauge + Metrics ─────────────────────────────────
    gauge_col, metrics_col = st.columns([1, 2])

    with gauge_col:
        st.markdown('<div class="health-gauge-wrap">', unsafe_allow_html=True)
        st.plotly_chart(gauge_chart(health_score), use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with metrics_col:
        st.markdown("<br>", unsafe_allow_html=True)
        _lb_count = len(summary.get("language_breakdown", {}))
        if not _lb_count:
            _lb_count = len(set(
                fd.get("language","") or ("." + fp.rsplit(".",1)[-1] if "." in fp else "?")
                for fp, fd in files.items()
            ))
        r1c1, r1c2, r1c3 = st.columns(3)
        r1c1.metric("Total Files",    summary["total_files"])
        r1c2.metric("Avg Risk Score", f"{summary['avg_risk_score']}/100")
        r1c3.metric("Languages",      _lb_count)

        r2c1, r2c2, r2c3, r2c4 = st.columns(4)
        r2c1.metric("🔴 Critical", summary["critical"])
        r2c2.metric("🟠 High",     summary["high"])
        r2c3.metric("🟡 Medium",   summary["medium"])
        r2c4.metric("🟢 Low",      summary["low"])

    st.markdown("---")

    # ── Row 2: Pie + Bar + Language ────────────────────────────
    lang_breakdown = summary.get("language_breakdown", {})
    if not lang_breakdown:
        ext_map = {".py":"Python",".js":"JavaScript",".ts":"TypeScript",".java":"Java",
                   ".cpp":"C++",".c":"C",".cs":"C#",".go":"Go",".rs":"Rust",".rb":"Ruby",
                   ".php":"PHP",".swift":"Swift",".kt":"Kotlin",".vue":"Vue",
                   ".jsx":"React",".tsx":"React/TS"}
        for _fp, _fd in files.items():
            _lang = _fd.get("language","")
            if not _lang:
                _ext = "." + _fp.rsplit(".",1)[-1] if "." in _fp else ""
                _lang = ext_map.get(_ext.lower(), _ext.lstrip(".").upper() or "Other")
            lang_breakdown[_lang] = lang_breakdown.get(_lang, 0) + 1

    col_l, col_m, col_r = st.columns([2, 2, 1.5])

    with col_l:
        sh("Risk Distribution")
        fig_pie = px.pie(
            pd.DataFrame({"Level":["CRITICAL","HIGH","MEDIUM","LOW"],
                          "Count":[summary["critical"],summary["high"],summary["medium"],summary["low"]]}),
            values="Count", names="Level", color="Level",
            color_discrete_map=RISK_COLORS, hole=0.45,
        )
        fig_pie.update_traces(textposition="inside", textinfo="percent+label", textfont_color="white")
        fig_pie.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                              font_color=T()["text2"], showlegend=False,
                              margin=dict(l=5,r=5,t=10,b=5), height=240)
        st.plotly_chart(fig_pie, use_container_width=True)

    with col_m:
        sh("Top Risk Files")
        bar_df = pd.DataFrame(summary["top_risk_files"])
        bar_df["label"] = bar_df["file"].apply(lambda x: x.split("/")[-1])
        fig_bar = px.bar(bar_df, x="risk_score", y="label", orientation="h",
                         color="risk_level", color_discrete_map=RISK_COLORS,
                         range_x=[0,108], text="risk_score", labels={"risk_score":"Score","label":""})
        fig_bar.update_traces(texttemplate="%{text}", textposition="outside", textfont_color="white")
        fig_bar.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                              font_color=T()["text2"], yaxis=dict(autorange="reversed"),
                              showlegend=False, margin=dict(l=0,r=50,t=10,b=5), height=240)
        st.plotly_chart(fig_bar, use_container_width=True)

    with col_r:
        sh("Languages")
        if lang_breakdown:
            lang_df = pd.DataFrame([{"Language":k,"Files":v}
                                    for k,v in sorted(lang_breakdown.items(),key=lambda x:-x[1])])
            fig_lang = px.bar(lang_df, x="Files", y="Language", orientation="h",
                              color_discrete_sequence=[T()["accent"]], text="Files")
            fig_lang.update_traces(textposition="outside", textfont_color="white")
            fig_lang.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                                   font_color=T()["text2"], yaxis=dict(autorange="reversed"),
                                   showlegend=False, margin=dict(l=0,r=40,t=10,b=5), height=240)
            st.plotly_chart(fig_lang, use_container_width=True)
        else:
            st.info("No language data.")

    st.markdown("---")

    # ── Row 3: Trend + Leaderboard ─────────────────────────────
    trend_col, lead_col = st.columns([3, 2])

    with trend_col:
        sh("Commit Risk Trend")
        st.caption("Average risk score of files modified each month — rising = codebase getting riskier.")
        fig_trend = commit_trend_chart(files)
        if fig_trend:
            st.plotly_chart(fig_trend, use_container_width=True)
        else:
            st.info("Not enough date data to build trend chart.")

    with lead_col:
        sh("Contributor Leaderboard")
        st.caption("Ranked by average risk score of files each person has touched.")
        lb_df = contributor_leaderboard(files)
        if not lb_df.empty:
            for i, row in lb_df.head(8).iterrows():
                rank     = i + 1
                avg_risk = row["Avg Risk Score"]
                crit     = int(row["Critical Files"])
                high_c   = int(row["High Files"])
                touched  = int(row["Files Touched"])
                score_color = "#ff4b4b" if avg_risk >= 60 else "#f97316" if avg_risk >= 40 else "#eab308" if avg_risk >= 20 else "#22c55e"
                badges = ""
                if crit   > 0: badges += f"<span style='color:#ff4b4b;font-size:.68rem'>●{crit} CRIT&nbsp;</span>"
                if high_c > 0: badges += f"<span style='color:#f97316;font-size:.68rem'>●{high_c} HIGH</span>"
                st.markdown(
                    f'<div class="leaderboard-row">'
                    f'<span class="leaderboard-rank">#{rank}</span>'
                    f'<span class="leaderboard-name">{html.escape(str(row["Contributor"]))}</span>'
                    f'<span class="leaderboard-stat" style="color:{score_color}">{avg_risk}/100</span>'
                    f'<span class="leaderboard-files">&nbsp;{touched} files {badges}</span>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
        else:
            st.info("Author data not available — run live analysis.")

    st.markdown("---")

    # ── Row 4: Per-file deep dive ───────────────────────────────
    sh("Per-File Deep Dive")
    st.caption("Expand any file to see its factor breakdown and raw metrics. Critical files open automatically.")
    sorted_files = sorted(files.items(), key=lambda x: x[1]["risk_score"], reverse=True)
    for filepath, fdata in sorted_files:
        raw    = fdata.get("raw_inputs", {})
        factors= fdata.get("factors", {})
        radon  = fdata.get("radon", {})
        level  = fdata["risk_level"]
        score  = fdata["risk_score"]
        lang   = fdata.get("language", "")
        fname  = filepath.split("/")[-1]
        with st.expander(f"{fname}  |  {score}/100  |  {level}  |  {lang}", expanded=(level=="CRITICAL")):
            fl, fr = st.columns(2)
            with fl:
                if factors: st.plotly_chart(factor_chart(factors), use_container_width=True)
            with fr:
                st.markdown("**Metrics**")
                st.markdown(f"""
| Metric | Value |
|--------|-------|
| Language | {lang} |
| Commits | {raw.get('commit_count','–')} |
| Bug-Fix Commits | {raw.get('bug_fix_count','–')} ({round(raw.get('bug_fix_ratio',0)*100)}%) |
| Code Churn | {raw.get('churn',0):,} lines |
| Cyclomatic Complexity | {raw.get('complexity','–')} ({radon.get('complexity_rank','?')}) |
| Maintainability Index | {raw.get('maintainability','–')}/100 ({radon.get('mi_rank','?')}) |
| Unique Authors | {raw.get('author_count','–')} |
| Last Modified | {raw.get('last_modified','–')} |
""")
            # Quick Fix button for HIGH and CRITICAL files
            if level in ("CRITICAL", "HIGH"):
                fix_key = f"fix_{filepath.replace('/','_').replace('.','_')}"
                fix_state_key = f"fix_result_{fix_key}"
                if st.button(f"🔧 Generate Fix Plan for {fname}", key=fix_key, type="secondary"):
                    with st.spinner("AI generating targeted fix plan..."):
                        from tools.chatbot import generate_fix_plan
                        fix_result = generate_fix_plan(filepath, fdata)
                        st.session_state[fix_state_key] = fix_result
                if st.session_state.get(fix_state_key):
                    st.markdown(
                        f"<div class='fix-plan'>{st.session_state[fix_state_key]}</div>",
                        unsafe_allow_html=True,
                    )

    st.markdown("---")

    # ── Row 5: All files table ──────────────────────────────────
    sh("All Files")
    rows = []
    for fp, fd in sorted_files:
        raw = fd.get("raw_inputs", {})
        rows.append({"File": fp, "Lang": fd.get("language",""), "Score": fd["risk_score"],
                     "Level": fd["risk_level"], "Commits": raw.get("commit_count","–"),
                     "Bug Fix %": f"{round(raw.get('bug_fix_ratio',0)*100)}%",
                     "Churn": raw.get("churn",0), "CC": raw.get("complexity","–"),
                     "MI": raw.get("maintainability","–"), "Authors": raw.get("author_count","–")})
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

    st.markdown("---")

    # ── Row 6: AI Report ────────────────────────────────────────
    sh("AI-Generated Engineering Report")
    issues = validate_report(report)
    if issues:
        st.warning("Report quality checks: " + " | ".join(issues))
    with st.expander("View Full Report", expanded=True):
        if report and len(report.strip()) > 100:
            st.markdown(report)
        else:
            st.error("Report appears empty — check terminal for agent errors.")

    st.markdown("---")
    dl1, dl2 = st.columns(2)
    with dl1:
        st.download_button("⬇ Download Report (.md)", data=report,
                           file_name="risk_report.md", mime="text/markdown",
                           use_container_width=True)
    with dl2:
        try:
            from tools.pdf_export import generate_pdf
            pdf_bytes = open(generate_pdf(data, report), "rb").read()
            st.download_button("📄 Download PDF", data=pdf_bytes,
                               file_name="risk_report.pdf", mime="application/pdf",
                               use_container_width=True)
        except Exception as e:
            st.warning(f"PDF unavailable: {e}")

    # ── Row 7: AI Codebase Chatbot ──────────────────────────────
    st.markdown("---")
    sh("AI Codebase Assistant")
    st.caption("Ask anything about this repository — risk causes, fix plans, sprint priorities, effort estimates.")

    from tools.chatbot import chat_with_codebase, SUGGESTED_QUESTIONS

    # Persist analysis data + report so reruns (from chatbot) don't lose the dashboard
    st.session_state.last_analysis = data
    st.session_state.last_report   = report
    st.session_state.analysis_data = data

    # Suggested questions row
    has_critical = summary.get("critical", 0) > 0
    q_set = SUGGESTED_QUESTIONS["CRITICAL"] if has_critical else SUGGESTED_QUESTIONS["HIGH"]
    general_q = SUGGESTED_QUESTIONS["GENERAL"]

    st.markdown("<p class='chat-label'>SUGGESTED QUESTIONS — click to ask</p>", unsafe_allow_html=True)
    sq_cols = st.columns(2)
    all_suggestions = q_set[:2] + general_q[:2]
    for i, q in enumerate(all_suggestions):
        with sq_cols[i % 2]:
            if st.button(q, key=f"sq_{i}_{q[:15]}", use_container_width=True):
                st.session_state.chat_history.append({"role": "user", "content": q})
                with st.spinner("AI thinking..."):
                    reply = chat_with_codebase(q, data, st.session_state.chat_history[:-1])
                st.session_state.chat_history.append({"role": "assistant", "content": reply})
                st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

    # Chat history display
    chat_container = st.container()
    with chat_container:
        if not st.session_state.chat_history:
            st.markdown(
                "<div class='chat-wrap'>"
                "<p class='chat-label'>ASSISTANT</p>"
                "<div class='chat-msg-ai'>Hi! I have the full analysis of <strong>" +
                html.escape(short) + "</strong> loaded. Ask me anything — "
                "which files to fix first, what the metrics mean, how long it'll take, "
                "or how to write a fix plan for your team.</div>"
                "</div>",
                unsafe_allow_html=True,
            )
        else:
            for turn in st.session_state.chat_history:
                role = turn["role"]
                content = html.escape(turn["content"]).replace("\n", "<br>")
                if role == "user":
                    st.markdown(
                        f"<div class='chat-wrap'>"
                        f"<p class='chat-label'>YOU</p>"
                        f"<div class='chat-msg-user'>{content}</div>"
                        f"</div>",
                        unsafe_allow_html=True,
                    )
                else:
                    # Render markdown properly for AI responses
                    st.markdown(
                        f"<div class='chat-wrap'>"
                        f"<p class='chat-label'>AI ASSISTANT</p></div>",
                        unsafe_allow_html=True,
                    )
                    st.markdown(turn["content"])

    # Chat input
    with st.form("chat_form", clear_on_submit=True):
        user_q = st.text_input(
            "Ask about this codebase...",
            placeholder="e.g. Why is app.py CRITICAL? Give me a 2-week fix plan.",
            label_visibility="collapsed",
        )
        c1, c2 = st.columns([5, 1])
        with c1:
            submit = st.form_submit_button("Send", use_container_width=True, type="primary")
        with c2:
            clear = st.form_submit_button("Clear", use_container_width=True)

    if clear:
        st.session_state.chat_history = []
        st.rerun()

    if submit and user_q and user_q.strip():
        st.session_state.chat_history.append({"role": "user", "content": user_q.strip()})
        with st.spinner("AI thinking..."):
            reply = chat_with_codebase(
                user_q.strip(), data,
                st.session_state.chat_history[:-1],
            )
        st.session_state.chat_history.append({"role": "assistant", "content": reply})
        st.rerun()


# ─────────────────────────────────────────────────────────────────
# PAGE HEADER (minimal — hero handles the landing state)
# ─────────────────────────────────────────────────────────────────

t = T()
st.markdown(
    f"<p style='font-family:Space Mono,monospace;font-size:.58rem;"
    f"color:{t['accent']};letter-spacing:.22em;margin:0 0 2px'>"
    f"// PREDICTIVE ENGINEERING INTELLIGENCE</p>",
    unsafe_allow_html=True,
)

# ─────────────────────────────────────────────────────────────────
# MAIN FLOW
# ─────────────────────────────────────────────────────────────────

if not analyze_btn and not st.session_state.get("last_analysis"):
    # ── Hero ──────────────────────────────────────────────────
    st.markdown(
        "<div class='hero-wrap'>"
        "<p class='hero-eyebrow'>// AI-POWERED CODE RISK ANALYSIS</p>"
        "<h1 class='hero-title'>Predictive <em>Engineering</em><br>Intelligence</h1>"
        "<p class='hero-sub'>Analyse any public GitHub repository — commit history, "
        "code complexity, and multi-agent AI reasoning — distilled into a single actionable risk report.</p>"
        "</div>",
        unsafe_allow_html=True,
    )

    # ── Centred repo input ─────────────────────────────────────
    _, mid, _ = st.columns([1, 2, 1])
    with mid:
        center_url = st.text_input(
            "Paste a GitHub repository URL to get started",
            placeholder="https://github.com/owner/repo",
            key="center_url",
            label_visibility="visible",
        )
        go_col1, go_col2, go_col3 = st.columns([1, 2, 1])
        with go_col2:
            go_btn = st.button("🔍 Analyse Now", use_container_width=True, type="primary", key="center_btn")
        if center_url and go_btn:
            # Mirror into sidebar state and trigger
            st.session_state["_center_url"]   = center_url
            st.session_state["_center_go"]    = True
            st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Pipeline cards ─────────────────────────────────────────
    cols = st.columns(4)
    cards = [
        ("01", "Commit Mining",       "PyDriller streams up to 500 commits. Tracks bug-fix ratio, churn, velocity, and author spread across 40+ languages."),
        ("02", "Complexity Analysis", "Radon measures cyclomatic complexity and maintainability index for Python. Heuristic scoring for 35+ other languages."),
        ("03", "Risk Scoring",        "Six-factor formula combines commit health + code quality into a 0–100 risk score per file. Weighted, normalized, cached."),
        ("04", "AI Report",           "Three CrewAI agents — Risk Analyst, Code Reviewer, Report Writer — produce a structured, judge-ready Markdown report."),
    ]
    for col, (num, title, desc) in zip(cols, cards):
        col.markdown(
            f'<div class="pipeline-card"><span class="num">Stage {num}</span>'
            f'<h4>{title}</h4><p>{desc}</p></div>',
            unsafe_allow_html=True,
        )

    # Handle centre-page "Analyse Now" trigger
    if st.session_state.get("_center_go"):
        st.session_state["_center_go"] = False
        _url = st.session_state.get("_center_url", "")
        if _url and _url.startswith("https://github.com/"):
            st.info(f"URL captured: {_url} — click **Analyse Repository** in the sidebar to run.")

elif st.session_state.get("last_analysis") and not analyze_btn:
    # ── Chatbot rerun: restore dashboard from session state ────
    render_dashboard(
        st.session_state.last_analysis,
        st.session_state.last_report,
    )

elif analyze_btn:

    # Resolve URL: sidebar input takes priority, then center input
    _active_url = repo_url or st.session_state.get("_center_url", "")

    if use_mock:
        # Clear any previous session state so we get a fresh render
        st.session_state.pop("last_analysis", None)
        st.session_state.pop("last_report", None)
        st.session_state.chat_history = []
        st.success("Running on demo data.")
        log_box = st.empty()
        logs = ["[demo] Loading mock data...", "[demo] Launching AI agents..."]

        def _log(msg):
            logs.append(html.escape(str(msg)))
            log_box.markdown('<div class="log-box">' + "<br>".join(logs[-10:]) + "</div>",
                             unsafe_allow_html=True)

        with st.spinner("AI agents writing report..."):
            from agents.crew import run_crew
            report = run_crew(MOCK_DATA)

        _log("[agents] Done.")
        os.makedirs("reports", exist_ok=True)
        open("reports/latest_report.md", "w", encoding="utf-8").write(report)
        render_dashboard(MOCK_DATA, report)

    elif not _active_url or not _active_url.startswith("https://github.com/"):
        st.error("Enter a valid GitHub URL — e.g. https://github.com/psf/requests")

    else:
        progress        = st.progress(0, text="Starting...")
        log_placeholder = st.empty()
        status          = st.empty()
        logs            = []

        def push_log(msg: str):
            logs.append(html.escape(str(msg)))
            log_placeholder.markdown(
                '<div class="log-box">' + "<br>".join(logs[-12:]) + "</div>",
                unsafe_allow_html=True,
            )

        try:
            # Clear stale session state for new analysis
            st.session_state.pop("last_analysis", None)
            st.session_state.pop("last_report", None)
            st.session_state.chat_history = []

            push_log(f"Starting analysis of {_active_url} ...")
            progress.progress(5, text="Cloning repository (shallow)...")

            from tools.risk_engine import full_analysis
            analysis_data = full_analysis(
                _active_url, max_commits=max_commits,
                progress_callback=push_log,
            )

            n = analysis_data["summary"]["total_files"]
            if n == 0:
                st.error("No supported source files found. The repo may be empty or private.")
                st.stop()

            progress.progress(60, text=f"Scored {n} files.")
            push_log(f"Analysis complete — {n} files scored.")
            push_log("Launching AI agents (2-4 min)...")
            status.info("AI agents writing the report — usually 2-4 minutes.")
            progress.progress(65, text="AI agents running...")

            from agents.crew import run_crew
            report = run_crew(analysis_data)

            os.makedirs("reports", exist_ok=True)
            open("reports/latest_report.md", "w", encoding="utf-8").write(report)
            push_log("Report saved.")
            progress.progress(100, text="Done!")
            status.success("Analysis complete!")
            render_dashboard(analysis_data, report)

        except Exception as e:
            err_str = str(e)
            status.error(f"Analysis failed: {err_str}")

            # Friendly rate-limit message
            if "rate_limit" in err_str.lower() or "tokens per day" in err_str.lower() or "tpd" in err_str.lower():
                st.warning(
                    "⏱ **Groq daily token limit reached.** This resets at midnight UTC.\n\n"
                    "**Options right now:**\n"
                    "1. Wait ~30 minutes and try again\n"
                    "2. Add `GEMINI_API_KEY` to your `.env` file as an automatic fallback\n"
                    "3. Check **Use demo data** in the sidebar to see the full dashboard without API calls"
                )
            else:
                st.exception(e)

            st.markdown("---")
            col_a, col_b = st.columns(2)
            with col_a:
                st.info("Common causes: empty/private repo, network timeout, or API quota. "
                        "Try https://github.com/psf/requests to verify the pipeline.")
            with col_b:
                if st.button("Switch to Demo Mode"):
                    st.rerun()