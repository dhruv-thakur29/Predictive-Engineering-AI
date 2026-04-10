import os
import re
from fpdf import FPDF
from datetime import datetime


class RiskReportPDF(FPDF):
    def header(self):
        self.set_fill_color(14, 17, 23)
        self.rect(0, 0, 210, 20, "F")
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(79, 139, 249)
        self.set_y(6)
        self.cell(0, 8, "PREDICTIVE ENGINEERING INTELLIGENCE", align="C")

    def footer(self):
        self.set_y(-12)
        self.set_font("Helvetica", "", 8)
        self.set_text_color(120, 120, 140)
        self.cell(0, 8, f"Generated {datetime.now().strftime('%Y-%m-%d %H:%M')}  |  Page {self.page_no()}", align="C")


def _strip_md(text: str) -> str:
    """Remove Markdown syntax for plain PDF text."""
    text = re.sub(r"#{1,6}\s*", "", text)
    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
    text = re.sub(r"\*(.*?)\*", r"\1", text)
    text = re.sub(r"`(.*?)`", r"\1", text)
    text = re.sub(r"\[(.*?)\]\(.*?\)", r"\1", text)
    text = re.sub(r"^[-*+]\s+", "- ", text, flags=re.MULTILINE)
    return text.strip()


def generate_pdf(analysis_data: dict, report_md: str, output_path: str = "reports/risk_report.pdf"):
    os.makedirs("reports", exist_ok=True)

    summary  = analysis_data.get("summary", {})
    repo_url = analysis_data.get("repo_url", "Unknown")
    top_files = summary.get("top_risk_files", [])

    pdf = RiskReportPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.set_margins(10, 22, 10)

    # ── Cover Page ──
    pdf.add_page()
    pdf.set_fill_color(14, 17, 23)
    pdf.rect(0, 0, 210, 297, "F")

    pdf.set_y(60)
    pdf.set_font("Helvetica", "B", 28)
    pdf.set_text_color(79, 139, 249)
    pdf.cell(0, 12, "ENGINEERING RISK REPORT", align="C",
             new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", "", 12)
    pdf.set_text_color(180, 180, 200)
    pdf.ln(4)
    repo_name = repo_url.replace("https://github.com/", "")
    pdf.cell(0, 8, repo_name, align="C",
             new_x="LMARGIN", new_y="NEXT")

    pdf.ln(16)
    pdf.set_font("Helvetica", "B", 11)

    level_colors = {
        "CRITICAL": (255, 75,  75),
        "HIGH":     (255, 165,  0),
        "MEDIUM":   (255, 215,  0),
        "LOW":      (  0, 204, 136),
    }

    metrics = [
        ("TOTAL FILES", str(summary.get("total_files", 0)),       (79, 139, 249)),
        ("CRITICAL",    str(summary.get("critical", 0)),           (255, 75, 75)),
        ("HIGH",        str(summary.get("high", 0)),               (255, 165, 0)),
        ("AVG RISK",    f"{summary.get('avg_risk_score', 0)}/100", (180, 180, 200)),
    ]

    box_w, box_h, gap = 38, 24, 5
    start_x = (210 - (len(metrics) * box_w + (len(metrics) - 1) * gap)) / 2
    y = pdf.get_y() + 10

    for i, (label, value, color) in enumerate(metrics):
        x = start_x + i * (box_w + gap)
        pdf.set_fill_color(30, 33, 48)
        pdf.rect(x, y, box_w, box_h, "F")
        pdf.set_xy(x, y + 3)
        pdf.set_font("Helvetica", "B", 14)
        pdf.set_text_color(*color)
        pdf.cell(box_w, 8, value, align="C")
        pdf.set_xy(x, y + 13)
        pdf.set_font("Helvetica", "", 7)
        pdf.set_text_color(140, 140, 160)
        pdf.cell(box_w, 5, label, align="C")

    pdf.set_y(y + box_h + 20)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(100, 100, 120)
    pdf.cell(0, 6, f"Generated: {datetime.now().strftime('%B %d, %Y at %H:%M')}",
             align="C", new_x="LMARGIN", new_y="NEXT")

    # ── Page 2: Top Risk Files Table ──
    pdf.add_page()
    pdf.set_fill_color(20, 23, 35)
    pdf.rect(0, 0, 210, 297, "F")

    pdf.set_y(25)
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(79, 139, 249)
    pdf.cell(0, 8, "TOP RISK FILES",
             new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    col_w   = [90, 25, 25, 25, 20]
    headers = ["File", "Score", "Level", "Commits", "Authors"]
    pdf.set_fill_color(30, 33, 48)
    pdf.set_font("Helvetica", "B", 8)
    pdf.set_text_color(140, 160, 200)
    for w, h in zip(col_w, headers):
        pdf.cell(w, 7, h, border=0, fill=True)
    pdf.ln()

    files_data = analysis_data.get("files", {})
    for entry in top_files[:10]:
        fpath = entry["file"]
        fdata = files_data.get(fpath, {})
        raw   = fdata.get("raw_inputs", {})
        level = entry["risk_level"]
        color = level_colors.get(level, (180, 180, 200))

        pdf.set_fill_color(18, 21, 32)
        pdf.set_font("Helvetica", "", 7)
        pdf.set_text_color(200, 200, 215)
        pdf.cell(col_w[0], 6, fpath[-45:] if len(fpath) > 45 else fpath, fill=True)
        pdf.set_text_color(*color)
        pdf.cell(col_w[1], 6, str(entry["risk_score"]),          fill=True, align="C")
        pdf.cell(col_w[2], 6, level,                              fill=True, align="C")
        pdf.set_text_color(200, 200, 215)
        pdf.cell(col_w[3], 6, str(raw.get("commit_count", "-")), fill=True, align="C")
        pdf.cell(col_w[4], 6, str(raw.get("author_count", "-")), fill=True, align="C")
        pdf.ln()

    # ── Page 3+: AI Report ──
    pdf.add_page()
    pdf.set_fill_color(20, 23, 35)
    pdf.rect(0, 0, 210, 297, "F")
    pdf.set_y(25)

    lines = report_md.split("\n")
    for line in lines:
        line = line.strip()
        if not line:
            pdf.ln(3)
            continue

        if line.startswith("# "):
            pdf.set_font("Helvetica", "B", 14)
            pdf.set_text_color(79, 139, 249)
            pdf.multi_cell(0, 8, _strip_md(line))
            pdf.ln(2)
        elif line.startswith("## "):
            pdf.set_font("Helvetica", "B", 11)
            pdf.set_text_color(130, 180, 255)
            pdf.multi_cell(0, 7, _strip_md(line))
            pdf.ln(1)
        elif line.startswith("### "):
            pdf.set_font("Helvetica", "B", 9)
            pdf.set_text_color(160, 200, 255)
            pdf.multi_cell(0, 6, _strip_md(line))
        elif line.startswith(("- ", "* ")):
            pdf.set_font("Helvetica", "", 8)
            pdf.set_text_color(200, 200, 215)
            pdf.set_x(pdf.l_margin)
            pdf.multi_cell(0, 5, "  - " + _strip_md(line[2:]))
        elif line.startswith("|"):
            pdf.set_font("Courier", "", 7)
            pdf.set_text_color(160, 180, 200)
            pdf.multi_cell(0, 5, _strip_md(line))
        else:
            pdf.set_font("Helvetica", "", 8)
            pdf.set_text_color(200, 200, 215)
            pdf.multi_cell(0, 5, _strip_md(line))

    pdf.output(output_path)
    print(f"[PDF] Saved to {output_path}")
    return output_path


# ---- TEST ----
if __name__ == "__main__":
    mock_data = {
        "repo_url": "https://github.com/pallets/flask",
        "summary": {
            "total_files": 38, "critical": 2, "high": 6,
            "medium": 18, "low": 12, "avg_risk_score": 33.5,
            "top_risk_files": [
                {"file": "src/flask/app.py",     "risk_score": 74.2, "risk_level": "CRITICAL"},
                {"file": "src/flask/testing.py", "risk_score": 61.0, "risk_level": "HIGH"},
            ],
        },
        "files": {
            "src/flask/app.py": {
                "raw_inputs": {"commit_count": 120, "author_count": 6}
            }
        }
    }
    generate_pdf(
        mock_data,
        "# Test Report\n\n## Summary\nThis is a test.\n\n- Item 1\n- Item 2\n\n## Details\nMore content here."
    )
    print("PDF test done -- check reports/risk_report.pdf")