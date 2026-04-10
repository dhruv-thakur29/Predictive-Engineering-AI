"""
app.py  —  Predictive Engineering Intelligence  (Improved v2)
New in this version:
  - Live log streaming during real repo analysis (no frozen spinner)
  - Per-file deep dive expanders in the dashboard
  - Velocity factor shown in charts
  - Better metric cards with delta indicators
  - Repo health badge on dashboard header
  - Cleaner sidebar with repo validation feedback
"""

import os
import time
import threading
import queue
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dotenv import load_dotenv

load_dotenv()

# ─────────────────────────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="Predictive Engineering Intelligence",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────────
# CUSTOM CSS
# ─────────────────────────────────────────────────────────────────

st.markdown("""
<style>
    .main { background-color: #0e1117; }

    .risk-badge {
        display: inline-block;
        padding: 3px 10px;
        border-radius: 20px;
        font-weight: 700;
        font-size: 0.75rem;
        letter-spacing: 0.05em;
    }
    .badge-critical { background:#ff4b4b22; color:#ff4b4b; border:1px solid #ff4b4b55; }
    .badge-high     { background:#ffa50022; color:#ffa500; border:1px solid #ffa50055; }
    .badge-medium   { background:#ffd70022; color:#ffd700; border:1px solid #ffd70055; }
    .badge-low      { background:#00cc8822; color:#00cc88; border:1px solid #00cc8855; }

    .health-critical { color:#ff4b4b; font-weight:700; }
    .health-at-risk  { color:#ffa500; font-weight:700; }
    .health-stable   { color:#00cc88; font-weight:700; }

    .log-box {
        background:#0d1117;
        border:1px solid #30363d;
        border-radius:8px;
        padding:12px 16px;
        font-family: 'Courier New', monospace;
        font-size:0.82rem;
        color:#8b949e;
        max-height:200px;
        overflow-y:auto;
    }

    .stProgress > div > div { background-color: #4f8bf9; }
    div[data-testid="metric-container"] > div:first-child { font-size:0.78rem; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────
# MOCK DATA (updated with velocity factor)
# ─────────────────────────────────────────────────────────────────

MOCK_DATA = {
    "repo_url": "https://github.com/pallets/flask",
    "summary": {
        "total_files": 38,
        "critical": 2, "high": 6, "medium": 18, "low": 12,
        "avg_risk_score": 33.5,
        "top_risk_files": [
            {"file": "src/flask/app.py",      "risk_score": 74.2, "risk_level": "CRITICAL"},
            {"file": "src/flask/testing.py",  "risk_score": 61.0, "risk_level": "HIGH"},
            {"file": "src/flask/cli.py",      "risk_score": 55.3, "risk_level": "HIGH"},
            {"file": "src/flask/wrappers.py", "risk_score": 42.1, "risk_level": "MEDIUM"},
            {"file": "src/flask/helpers.py",  "risk_score": 38.7, "risk_level": "MEDIUM"},
        ],
    },
    "files": {
        "src/flask/app.py": {
            "risk_score": 74.2, "risk_level": "CRITICAL",
            "factors": {"bug_fix_ratio": 0.85, "churn": 0.92, "velocity": 0.90,
                        "complexity": 0.78, "maintainability": 0.65, "author_spread": 0.60},
            "raw_inputs": {
                "commit_count": 120, "bug_fix_count": 102, "bug_fix_ratio": 0.85,
                "churn": 4600, "complexity": 19.5, "maintainability": 35.0,
                "author_count": 6, "last_modified": "2024-03-15",
            },
            "radon": {"complexity_rank": "D", "mi_rank": "C"},
        },
        "src/flask/testing.py": {
            "risk_score": 61.0, "risk_level": "HIGH",
            "factors": {"bug_fix_ratio": 0.70, "churn": 0.60, "velocity": 0.50,
                        "complexity": 0.55, "maintainability": 0.50, "author_spread": 0.40},
            "raw_inputs": {
                "commit_count": 80, "bug_fix_count": 56, "bug_fix_ratio": 0.70,
                "churn": 3000, "complexity": 13.8, "maintainability": 50.0,
                "author_count": 4, "last_modified": "2024-02-20",
            },
            "radon": {"complexity_rank": "C", "mi_rank": "B"},
        },
        "src/flask/cli.py": {
            "risk_score": 55.3, "risk_level": "HIGH",
            "factors": {"bug_fix_ratio": 0.60, "churn": 0.55, "velocity": 0.20,
                        "complexity": 0.50, "maintainability": 0.45, "author_spread": 0.50},
            "raw_inputs": {
                "commit_count": 65, "bug_fix_count": 39, "bug_fix_ratio": 0.60,
                "churn": 2750, "complexity": 12.5, "maintainability": 55.0,
                "author_count": 5, "last_modified": "2023-11-10",
            },
            "radon": {"complexity_rank": "C", "mi_rank": "B"},
        },
        "src/flask/wrappers.py": {
            "risk_score": 42.1, "risk_level": "MEDIUM",
            "factors": {"bug_fix_ratio": 0.40, "churn": 0.35, "velocity": 0.05,
                        "complexity": 0.30, "maintainability": 0.35, "author_spread": 0.30},
            "raw_inputs": {
                "commit_count": 40, "bug_fix_count": 16, "bug_fix_ratio": 0.40,
                "churn": 1750, "complexity": 7.5, "maintainability": 65.0,
                "author_count": 3, "last_modified": "2023-08-01",
            },
            "radon": {"complexity_rank": "B", "mi_rank": "A"},
        },
        "src/flask/helpers.py": {
            "risk_score": 38.7, "risk_level": "MEDIUM",
            "factors": {"bug_fix_ratio": 0.35, "churn": 0.30, "velocity": 0.05,
                        "complexity": 0.28, "maintainability": 0.30, "author_spread": 0.25},
            "raw_inputs": {
                "commit_count": 35, "bug_fix_count": 12, "bug_fix_ratio": 0.35,
                "churn": 1500, "complexity": 7.0, "maintainability": 70.0,
                "author_count": 3, "last_modified": "2023-07-15",
            },
            "radon": {"complexity_rank": "B", "mi_rank": "A"},
        },
    },
}

# ─────────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────────

RISK_COLORS = {
    "CRITICAL": "#ff4b4b",
    "HIGH":     "#ffa500",
    "MEDIUM":   "#ffd700",
    "LOW":      "#00cc88",
}

def risk_emoji(level: str) -> str:
    return {"CRITICAL": "🔴", "HIGH": "🟠", "MEDIUM": "🟡", "LOW": "🟢"}.get(level, "⚪")

def health_label(summary: dict) -> str:
    """Overall repo health based on critical/high ratio."""
    total = summary.get("total_files", 1)
    critical = summary.get("critical", 0)
    high = summary.get("high", 0)
    danger_pct = (critical + high) / total if total else 0
    if critical >= 3 or danger_pct > 0.3:
        return "CRITICAL", "health-critical"
    elif critical >= 1 or danger_pct > 0.15:
        return "AT RISK", "health-at-risk"
    else:
        return "STABLE", "health-stable"


def _factor_bar_chart(factors: dict, title: str) -> go.Figure:
    """Horizontal bar chart for factor breakdown."""
    labels = [k.replace("_", " ").title() for k in factors]
    values = [round(v * 100, 1) for v in factors.values()]
    colors = ["#ff4b4b" if v >= 70 else "#ffa500" if v >= 45 else "#ffd700" if v >= 25 else "#00cc88"
              for v in values]

    fig = go.Figure(go.Bar(
        x=values, y=labels, orientation="h",
        marker_color=colors,
        text=[f"{v}%" for v in values],
        textposition="outside",
    ))
    fig.update_layout(
        title=title,
        xaxis=dict(range=[0, 115], showgrid=False, zeroline=False),
        yaxis=dict(autorange="reversed"),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="white",
        height=280,
        margin=dict(l=10, r=50, t=40, b=10),
        showlegend=False,
    )
    return fig


# ─────────────────────────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────────────────────────

with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/source-code.png", width=56)
    st.title("PredictEng")
    st.caption("AI-powered code risk analysis")
    st.markdown("---")

    repo_url = st.text_input(
        "GitHub Repository URL",
        placeholder="https://github.com/owner/repo",
    )

    # Live URL validation feedback
    if repo_url:
        if repo_url.startswith("https://github.com/") and "/" in repo_url.replace("https://github.com/", ""):
            st.success("✅ Valid GitHub URL")
        else:
            st.error("❌ Must be https://github.com/owner/repo")

    max_commits = st.slider("Max Commits to Analyse", 50, 500, 150, 50)

    use_mock = st.checkbox("Use Demo Data", value=False,
                           help="Run agents on sample data without cloning")

    analyze_btn = st.button("🚀 Analyse Repository",
                            use_container_width=True, type="primary")

    st.markdown("---")
    st.markdown("**Pipeline stages**")
    st.markdown("① PyDriller — commit mining  \n"
                "② Radon — complexity analysis  \n"
                "③ Risk Engine — scoring  \n"
                "④ AI Agents — report generation")


# ─────────────────────────────────────────────────────────────────
# DASHBOARD RENDERER
# ─────────────────────────────────────────────────────────────────

def render_dashboard(data: dict, report: str):
    summary = data["summary"]
    files   = data["files"]
    repo    = data["repo_url"]

    health, health_cls = health_label(summary)

    st.markdown(
        f"## 📊 `{repo.replace('https://github.com/', '')}` &nbsp;"
        f"<span class='{health_cls}'>{health}</span>",
        unsafe_allow_html=True,
    )
    st.markdown("---")

    # ── Row 1: Summary metrics ──────────────────────────────────
    c1, c2, c3, c4, c5, c6 = st.columns(6)
    c1.metric("📁 Total Files",   summary["total_files"])
    c2.metric("🔴 Critical",      summary["critical"])
    c3.metric("🟠 High",          summary["high"])
    c4.metric("🟡 Medium",        summary["medium"])
    c5.metric("🟢 Low",           summary["low"])
    c6.metric("⚡ Avg Risk",       f"{summary['avg_risk_score']}/100")

    st.markdown("---")

    # ── Row 2: Charts ───────────────────────────────────────────
    col_left, col_right = st.columns(2)

    with col_left:
        st.markdown("### Risk Distribution")
        dist_df = pd.DataFrame({
            "Level": ["CRITICAL", "HIGH", "MEDIUM", "LOW"],
            "Count": [summary["critical"], summary["high"],
                      summary["medium"], summary["low"]],
        })
        fig_pie = px.pie(
            dist_df, values="Count", names="Level",
            color="Level",
            color_discrete_map=RISK_COLORS,
            hole=0.45,
        )
        fig_pie.update_traces(textposition="inside", textinfo="percent+label")
        fig_pie.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="white",
            showlegend=False,
            margin=dict(l=10, r=10, t=10, b=10),
        )
        st.plotly_chart(fig_pie, use_container_width=True)

    with col_right:
        st.markdown("### Top Risk Files")
        top_files = summary["top_risk_files"]
        bar_df = pd.DataFrame(top_files)
        bar_df["short_name"] = bar_df["file"].apply(lambda x: x.split("/")[-1])

        fig_bar = px.bar(
            bar_df, x="risk_score", y="short_name",
            orientation="h",
            color="risk_level",
            color_discrete_map=RISK_COLORS,
            range_x=[0, 105],
            text="risk_score",
            labels={"risk_score": "Risk Score (0–100)", "short_name": ""},
        )
        fig_bar.update_traces(texttemplate="%{text}", textposition="outside")
        fig_bar.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="white",
            yaxis=dict(autorange="reversed"),
            showlegend=False,
            margin=dict(l=10, r=60, t=10, b=10),
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    st.markdown("---")

    # ── Row 3: Per-file deep dive ───────────────────────────────
    st.markdown("### 🔍 Per-File Deep Dive")
    st.caption("Expand any file to see its factor breakdown and raw metrics.")

    sorted_files = sorted(files.items(), key=lambda x: x[1]["risk_score"], reverse=True)

    for filepath, fdata in sorted_files:
        raw     = fdata.get("raw_inputs", {})
        factors = fdata.get("factors", {})
        radon   = fdata.get("radon", {})
        level   = fdata["risk_level"]
        score   = fdata["risk_score"]
        emoji   = risk_emoji(level)
        badge_cls = f"badge-{level.lower()}"

        label = (
            f"{emoji} **{filepath.split('/')[-1]}** "
            f"— Score: `{score}/100` "
            f"— `{level}`"
        )

        with st.expander(label, expanded=(level == "CRITICAL")):
            left, right = st.columns([1, 1])

            with left:
                st.plotly_chart(
                    _factor_bar_chart(factors, "Risk Factor Breakdown (%)"),
                    use_container_width=True,
                )

            with right:
                st.markdown("**Raw Metrics**")
                st.markdown(f"""
| Metric | Value |
|--------|-------|
| Commits | {raw.get('commit_count', '–')} |
| Bug Fix Commits | {raw.get('bug_fix_count', '–')} ({round(raw.get('bug_fix_ratio', 0)*100)}%) |
| Code Churn | {raw.get('churn', '–'):,} lines |
| Cyclomatic Complexity | {raw.get('complexity', '–')} (Rank {radon.get('complexity_rank', '?')}) |
| Maintainability Index | {raw.get('maintainability', '–')} / 100 (Rank {radon.get('mi_rank', '?')}) |
| Unique Authors | {raw.get('author_count', '–')} |
| Last Modified | {raw.get('last_modified', '–')} |
""")

    st.markdown("---")

    # ── Row 4: Full file table ──────────────────────────────────
    st.markdown("### 📋 All Files — Risk Table")

    table_rows = []
    for filepath, fdata in sorted_files:
        raw = fdata.get("raw_inputs", {})
        table_rows.append({
            "File": filepath,
            "Score": fdata["risk_score"],
            "Level": f"{risk_emoji(fdata['risk_level'])} {fdata['risk_level']}",
            "Commits": raw.get("commit_count", "–"),
            "Bug Fix %": f"{round(raw.get('bug_fix_ratio', 0) * 100)}%",
            "Churn": f"{raw.get('churn', 0):,}",
            "Complexity": raw.get("complexity", "–"),
            "MI Score": raw.get("maintainability", "–"),
            "Authors": raw.get("author_count", "–"),
        })

    st.dataframe(
        pd.DataFrame(table_rows),
        use_container_width=True,
        hide_index=True,
    )

    st.markdown("---")

    # ── Row 5: AI Report ────────────────────────────────────────
    st.markdown("### 📝 AI-Generated Engineering Report")

    with st.expander("View Full Report", expanded=True):
        if report and len(report.strip()) > 50:
            st.markdown(report)
        else:
            st.warning("Report is empty or too short — check the agent output above.")

    # ── Download buttons ─────────────────────────────────────────
    st.markdown("---")
    col_dl1, col_dl2 = st.columns(2)

    with col_dl1:
        st.download_button(
            label="⬇️ Download Report (.md)",
            data=report,
            file_name="risk_report.md",
            mime="text/markdown",
            use_container_width=True,
        )

    with col_dl2:
        try:
            from tools.pdf_export import generate_pdf
            pdf_path = generate_pdf(data, report)
            with open(pdf_path, "rb") as f:
                pdf_bytes = f.read()
            st.download_button(
                label="📄 Download PDF Report",
                data=pdf_bytes,
                file_name="risk_report.pdf",
                mime="application/pdf",
                use_container_width=True,
            )
        except Exception as e:
            st.warning(f"PDF export unavailable: {e}")


# ─────────────────────────────────────────────────────────────────
# LANDING PAGE
# ─────────────────────────────────────────────────────────────────

st.markdown("# 🔬 Predictive Engineering Intelligence")
st.markdown("*AI-powered code risk analysis — commit history · complexity · multi-agent reasoning*")
st.markdown("---")

if not analyze_btn:
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown("#### 📈 Stage 1 — Commit Mining")
        st.markdown("PyDriller streams up to 500 commits. Tracks bug-fix ratio, "
                    "code churn, authors, and commit velocity per file.")

    with col2:
        st.markdown("#### 🔬 Stage 2 — Complexity Analysis")
        st.markdown("Radon measures cyclomatic complexity (CC) and maintainability "
                    "index (MI) for every Python file in the repo.")

    with col3:
        st.markdown("#### ⚙️ Stage 3 — Risk Scoring")
        st.markdown("6-factor weighted formula combines all signals into a "
                    "0–100 risk score per file, with CRITICAL/HIGH/MEDIUM/LOW labels.")

    with col4:
        st.markdown("#### 🤖 Stage 4 — AI Agents")
        st.markdown("Three specialised agents (Risk Analyst, Code Reviewer, "
                    "Report Writer) produce an actionable engineering risk report.")

    st.info("👈 Paste a GitHub repo URL in the sidebar, then click **Analyse Repository**.")

# ─────────────────────────────────────────────────────────────────
# ANALYSIS FLOW
# ─────────────────────────────────────────────────────────────────

elif analyze_btn:
    if use_mock:
        # ── Demo mode ────────────────────────────────────────────
        st.success("✅ Running on demo data — no clone required.")
        log_box = st.empty()
        log_lines = ["[Demo] Loading mock analysis data...",
                     "[Demo] Launching AI agents..."]
        log_box.markdown(
            '<div class="log-box">' +
            "<br>".join(log_lines) +
            "</div>",
            unsafe_allow_html=True,
        )

        with st.spinner("AI agents thinking..."):
            from agents.crew import run_crew
            report = run_crew(MOCK_DATA)

        os.makedirs("reports", exist_ok=True)
        with open("reports/latest_report.md", "w", encoding="utf-8") as f:
            f.write(report)

        log_lines.append("[Demo] Report complete.")
        log_box.markdown(
            '<div class="log-box">' + "<br>".join(log_lines) + "</div>",
            unsafe_allow_html=True,
        )
        render_dashboard(MOCK_DATA, report)

    elif not repo_url or not repo_url.startswith("https://github.com/"):
        st.error("❌ Enter a valid GitHub URL — e.g. https://github.com/owner/repo")

    else:
        # ── Live analysis ─────────────────────────────────────────
        progress  = st.progress(0, text="Starting...")
        log_box   = st.empty()
        status    = st.empty()

        log_lines: list[str] = []

        def push_log(msg: str):
            log_lines.append(msg)
            log_box.markdown(
                '<div class="log-box">' +
                "<br>".join(log_lines[-12:]) +   # show last 12 lines
                "</div>",
                unsafe_allow_html=True,
            )

        try:
            push_log(f"[1/4] Cloning {repo_url} ...")
            progress.progress(5, text="Cloning repo...")

            from tools.risk_engine import full_analysis
            analysis_data = full_analysis(
                repo_url,
                max_commits=max_commits,
                progress_callback=push_log,
            )
            progress.progress(60, text="Commit + quality analysis complete.")
            push_log(f"[2/4] Analysis complete — {analysis_data['summary']['total_files']} files scored.")

            push_log("[3/4] Launching AI agents (this takes 2–4 min)...")
            status.info("🤖 AI agents are writing the report — this may take 2–4 minutes.")
            progress.progress(65, text="AI agents running...")

            from agents.crew import run_crew
            report = run_crew(analysis_data)
            progress.progress(95, text="Report generated.")

            os.makedirs("reports", exist_ok=True)
            with open("reports/latest_report.md", "w", encoding="utf-8") as f:
                f.write(report)

            push_log("[4/4] Report saved to reports/latest_report.md")
            progress.progress(100, text="Done!")
            status.success("✅ Analysis complete!")

            render_dashboard(analysis_data, report)

        except Exception as e:
            status.error(f"❌ Analysis failed: {e}")
            st.exception(e)