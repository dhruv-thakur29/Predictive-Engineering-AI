# 🔬 Predictive Engineering Intelligence

> **AI-powered code risk analysis** — paste any public GitHub repo and get a full engineering risk report in minutes.

![Python](https://img.shields.io/badge/Python-3.11-blue?style=flat-square)
![Streamlit](https://img.shields.io/badge/Streamlit-1.x-red?style=flat-square)
![CrewAI](https://img.shields.io/badge/CrewAI-Multi--Agent-purple?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

---

## 🚀 What It Does

PredictEng analyzes a GitHub repository's **entire commit history** and **source code structure**, then uses a team of AI agents to produce a prioritized risk report — telling engineering teams exactly which files are most likely to cause production incidents, and why.

### The Problem It Solves
Engineering teams waste hours in code reviews without knowing *where* to focus. High-risk files — ones with massive churn, recurring bug fixes, and complex logic — cause 80% of production incidents but are invisible without tooling.

### The Solution
A 4-stage pipeline that combines **commit analytics + static analysis + AI reasoning**:

```
GitHub Repo URL
      │
      ▼
┌─────────────┐    ┌──────────────┐    ┌─────────────────┐    ┌──────────────────┐
│  PyDriller  │ → │    Radon     │ → │  Risk Engine    │ → │  CrewAI Agents   │
│  (commits)  │    │ (complexity) │    │ (0–100 scores)  │    │  (AI report)     │
└─────────────┘    └──────────────┘    └─────────────────┘    └──────────────────┘
```

---

## 🧠 How the Risk Score Works

Each file is scored 0–100 using a weighted formula across 5 factors:

| Factor | Weight | What It Measures |
|---|---|---|
| Bug Fix Ratio | 30% | % of commits that were bug fixes |
| Code Churn | 25% | Total lines added + deleted |
| Cyclomatic Complexity | 25% | Decision paths in the code (Radon CC) |
| Maintainability Index | 10% | How easy the code is to maintain (Radon MI) |
| Author Spread | 10% | Number of unique developers who touched the file |

**Risk Levels:**
- 🔴 **CRITICAL** (70–100) — Immediate attention required
- 🟠 **HIGH** (45–69) — Review this sprint
- 🟡 **MEDIUM** (25–44) — Monitor closely
- 🟢 **LOW** (0–24) — Stable

---

## 🤖 The AI Agent Team

Three specialized CrewAI agents work in sequence:

1. **Risk Analyst** — Reads raw scores, finds patterns, flags production risks
2. **Code Reviewer** — Diagnoses the worst files, explains root causes, suggests refactors
3. **Report Writer** — Synthesizes findings into a clean executive report (Markdown + PDF)

---

## 📊 Output

- Per-file risk scores with factor breakdowns
- Risk distribution pie chart
- Top risk files bar chart
- Full data table (sortable)
- Per-file deep dive (commits, churn, complexity, maintainability)
- AI-generated Markdown report
- Downloadable PDF report

---

## ⚙️ Setup

### Prerequisites
- Python 3.11
- Git installed on PATH
- Groq API key (free at [console.groq.com](https://console.groq.com))
- GitHub token (free at [github.com/settings/tokens](https://github.com/settings/tokens))

### Installation

```bash
# Clone the repo
git clone https://github.com/yourusername/PredictiveEngineering
cd PredictiveEngineering

# Create virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1     # Windows
# source venv/bin/activate       # Mac/Linux

# Install dependencies
pip install pydriller radon PyGithub langchain langchain-google-genai crewai \
            streamlit pandas plotly python-dotenv gitpython fpdf2 requests \
            google-generativeai litellm
```

### Configuration

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_key_here
GITHUB_TOKEN=your_github_token_here
GROQ_API_KEY=your_groq_key_here
```

### Run

```bash
streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501)

---

## 🗂️ Project Structure

```
PredictiveEngineering/
├── app.py                  ← Streamlit dashboard
├── agents/
│   ├── __init__.py
│   └── crew.py             ← CrewAI agents + tasks
├── tools/
│   ├── __init__.py
│   ├── pydriller_tool.py   ← Commit history mining
│   ├── radon_tool.py       ← Code quality analysis
│   ├── risk_engine.py      ← Risk scoring pipeline
│   ├── github_tool.py      ← GitHub API wrapper
│   └── pdf_export.py       ← PDF report generator
├── reports/                ← Generated reports saved here
├── .env                    ← API keys (never commit)
└── README.md
```

---

## 🎯 Demo

For an instant demo without API calls, check **"Use Demo Data"** in the sidebar — this loads pre-analyzed data for the Flask repository and runs the AI agents on it.

**Recommended test repos:**
- `https://github.com/pallets/flask`
- `https://github.com/psf/requests`
- `https://github.com/fastapi/fastapi`

---

## 🏆 Built For

This project was built for **[Hackathon Name]** — solving the problem of invisible technical debt in engineering teams.

**Stack:** Python · Streamlit · PyDriller · Radon · CrewAI · Groq LLaMA 3.3 · FPDF2 · Plotly

---

## 📄 License

MIT — free to use, modify, and distribute.