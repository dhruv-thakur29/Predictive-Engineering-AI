# ⚡ Quick Start Guide — Setup & Connection

## 🎯 5-Minute Setup

### Step 1: Install Dependencies (2 min)

```powershell
# Open PowerShell in project folder
cd "C:\Users\dijit\OneDrive\Desktop\Project Engineer\PredictiveEngineering"

# Create virtual environment
python -m venv venv

# Activate it
.\venv\Scripts\Activate.ps1

# Install all requirements
pip install -r requirements.txt
```

If you get `the execution policy` error:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process
.\venv\Scripts\Activate.ps1
```

---

### Step 2: Configure API Keys (1 min)

Create `.env` file in the project root (same level as `app.py`):

```env
# Pick ONE of these:

# OPTION A: Groq (faster, free tier is generous)
GROQ_API_KEY=gsk_YOUR_KEY_HERE
# Get key: https://console.groq.com → API Keys → Create Key

# OPTION B: Google Gemini (slower but works)
GEMINI_API_KEY=YOUR_KEY_HERE
# Get key: https://makersuite.google.com → Create API Key

# OPTIONAL: GitHub token (for private repos)
GITHUB_TOKEN=ghp_YOUR_TOKEN_HERE
```

**Never commit `.env` to Git!** It contains secrets.

---

### Step 3: Start the App (1 min)

```powershell
# Make sure venv is active (you should see (venv) in your prompt)
streamlit run app.py
```

✅ App opens at `http://localhost:8501`

---

### Step 4: Try It Out (1 min)

In the Streamlit sidebar:

1. **Sidebar:** Enter a GitHub URL (e.g., `https://github.com/psf/requests`)
2. **Slider:** Leave "Commits to analyse" at 150
3. **Checkbox:** Uncheck "Use demo data"
4. **Button:** Click "🔍 Analyse Repository"

**Watch the progress bar** as it runs through:
- ✓ PyDriller
- ✓ Radon
- ✓ Risk Engine
- ✓ AI Agents writing report (2-4 minutes)

---

## 🔄 Connection Flow (Simple Version)

```
┌─────────────────┐
│   Streamlit UI  │  user.py (app.py)
└────────┬────────┘
         │ User clicks "Analyse"
         ▼
    ┌────────────────────────┐
    │  Backend Analysis      │
    │  (tools/risk_engine.py) │  ← PyDriller + Radon run in parallel
    └────────┬───────────────┘
             │ Returns: analysis_data dict
             ▼
    ┌────────────────────────┐
    │  AI Agents Pipeline    │
    │  (agents/crew.py)       │  ← 3 AI agents process data with LLM
    └────────┬───────────────┘
             │ Returns: markdown report
             ▼
    ┌────────────────────────┐
    │  Render Dashboard      │ ← Display charts, tables, chat
    └────────────────────────┘
```

---

## 🧩 How Each Component Connects

### **Component 1: Frontend (Streamlit)**

**File:** `app.py`

**What it does:**
- User input collection (GitHub URL, settings)
- Progress bars and logging
- Chart rendering
- Chat interface
- Download buttons

**How it connects to backend:**
```python
# Line 525: Calls risk engine
from tools.risk_engine import full_analysis
analysis_data = full_analysis(repo_url, max_commits)

# Line 526: Calls AI agents
from agents.crew import run_crew
report = run_crew(analysis_data)

# Line 700+: Calls chatbot
from tools.chatbot import chat_with_codebase
reply = chat_with_codebase(question, analysis_data)
```

---

### **Component 2: Analysis Engine (Backend)**

**File:** `tools/risk_engine.py`

**What it does:**
- Orchestrates PyDriller + Radon (in parallel threads)
- Clones the GitHub repo (shallow clone)
- Calculates risk scores

**Input from frontend:**
```python
repo_url = "https://github.com/psf/requests"
max_commits = 150
```

**Output to frontend:**
```python
{
  "repo_url": "...",
  "summary": {
    "total_files": 38,
    "critical": 2,
    "avg_risk_score": 33.5,
    ...
  },
  "files": {
    "src/app.py": {
      "risk_score": 74.2,
      "factors": {...},
      ...
    }
  }
}
```

---

### **Component 3: PyDriller (Commit Mining)**

**File:** `tools/pydriller_tool.py`

**What it does:**
- Reads git commit history
- Counts bug-fix commits (keyword matching)
- Measures code churn per file
- Tracks unique authors

**Called by:** `risk_engine.py`

**Returns:** Per-file metrics:
```python
{
  "src/app.py": {
    "bug_fix_ratio": 0.85,
    "churn": 4600,
    "commit_count": 120,
    "author_count": 6,
    ...
  }
}
```

---

### **Component 4: Radon (Code Quality)**

**File:** `tools/radon_tool.py`

**What it does:**
- Analyzes Python files for cyclomatic complexity
- Calculates maintainability index
- Falls back to regex heuristics for other languages

**Called by:** `risk_engine.py`

**Returns:** Per-file metrics:
```python
{
  "src/app.py": {
    "complexity": 19.5,
    "maintainability": 35.0,
    "complexity_rank": "D",
    "mi_rank": "C",
    ...
  }
}
```

---

### **Component 5: AI Agents (Report Generation)**

**File:** `agents/crew.py`

**What it does:**
- Runs 3 specialized AI agents sequentially
- Each agent calls a LLM (Groq or Gemini)
- Produces structured Markdown report

**Input from frontend:**
```python
analysis_data  # Full analysis results
```

**3-Agent Pipeline:**

1. **Risk Analyst Agent**
   - Input: Raw analysis data
   - Task: "Analyze metrics, find patterns, identify risks"
   - Output: Risk analysis text

2. **Code Reviewer Agent**
   - Input: Risk analysis + analysis data
   - Task: "Diagnose root causes, suggest fixes"
   - Output: Detailed code review

3. **Report Writer Agent**
   - Input: Previous agent outputs
   - Task: "Synthesize into executive report with specific sections"
   - Output: Markdown report with sections:
     - Executive Summary
     - Repository Health Overview
     - Top Risk Files
     - Detailed Findings
     - Systemic Patterns
     - Action Plan
     - Risk Trajectory

**Output to frontend:**
```markdown
# Risk Analysis Report

## Executive Summary
Repository at critical risk due to...

## Top Risk Files
1. src/app.py (CRITICAL)
...
```

---

### **Component 6: Chatbot (Q&A)**

**File:** `tools/chatbot.py`

**What it does:**
- Builds a system prompt with full analysis context
- Sends user questions + context to LLM
- Returns AI responses

**Input from frontend:**
```python
question = "Why is app.py at critical risk?"
analysis_data = {...}  # Full context
chat_history = [...]   # Conversation history
```

**Output to frontend:**
```python
response = "app.py is at critical risk because: 
  - 85% of commits are bug fixes
  - Complexity is 19.5 (extremely high)
  - ..."
```

---

## 🗂️ Project Structure Explained

```
PredictiveEngineering/
│
├── app.py                      ← Main Streamlit app (FRONTEND)
│
├── requirements.txt            ← All Python dependencies
├── .env                        ← API keys (YOU CREATE THIS)
│
├── tools/                      ← BACKEND MODULES
│   ├── __init__.py
│   ├── risk_engine.py          ← Orchestrator: PyDriller + Radon
│   ├── pydriller_tool.py       ← Git commit history mining
│   ├── radon_tool.py           ← Code complexity analysis
│   ├── chatbot.py              ← AI Q&A assistant
│   ├── github_tool.py          ← GitHub API helpers
│   └── pdf_export.py           ← PDF report generation
│
├── agents/                     ← AI AGENT PIPELINE
│   ├── __init__.py
│   └── crew.py                 ← 3-agent CrewAI orchestration
│
├── reports/                    ← Generated reports
│   ├── latest_report.md
│   └── test_report.md
│
├── data/                       ← Cached analysis data
├── assets/                     ← Static files
│
├── Readme.MD                   ← Overview (you read this first)
├── ARCHITECTURE.md             ← Detailed architecture (new)
└── QUICKSTART.md               ← This file
```

---

## 🔍 Testing Each Connection

### Test 1: Can Python find all modules?

```powershell
python -c "
import streamlit
import pydriller
import radon
import crewai
import pandas
print('✓ All imports successful')
"
```

Expected: `✓ All imports successful`

---

### Test 2: Can backend access Git?

```powershell
python -c "
from tools.risk_engine import full_analysis
print('✓ Risk engine imports OK')
"
```

Expected: `✓ Risk engine imports OK`

---

### Test 3: Can AI agents start?

```powershell
python -c "
from agents.crew import run_crew, get_llm
print(f'✓ Using LLM: {get_llm()}')
"
```

Expected: `✓ Using LLM: groq/llama-3.3-70b-versatile` (or gemini/...)

---

### Test 4: Full end-to-end (demo mode)

```powershell
# In sidebar, check "Use demo data instead"
# Click "🔍 Analyse Repository"
# Should show dashboard with mock data in <30 seconds
```

---

## 🚨 Troubleshooting

### Problem: `ModuleNotFoundError: No module named 'streamlit'`

**Solution:**
```powershell
# Verify venv is active (should see (venv) in prompt)
pip install -r requirements.txt

# If that fails:
pip install streamlit pydriller radon crewai --upgrade
```

---

### Problem: `ValueError: No API key found`

**Solution:**
```powershell
# 1. Create .env in project root:
#    GROQ_API_KEY=gsk_...

# 2. Verify it exists:
Get-Content .\.env

# 3. Restart Streamlit:
streamlit run app.py
```

---

### Problem: Analysis takes 10+ minutes

**Solution:**
```
Try a smaller repo first (for testing):
- https://github.com/fabric/fabric (~30 files)
- https://github.com/ansible/ansible-core (~200 files)

Large repos like Flask or Django can take 2-4 minutes.
This is NORMAL.
```

---

### Problem: `git not found on PATH`

**Solution:**
```powershell
# Install Git for Windows:
# https://git-scm.com/download/win

# Verify after install:
git --version

# Then restart Streamlit
```

---

## 📚 Quick Reference: Key Functions

| Function | File | What It Does |
|----------|------|-------------|
| `full_analysis()` | `risk_engine.py` | Main backend orchestrator |
| `run_crew()` | `crew.py` | Runs AI agents |
| `chat_with_codebase()` | `chatbot.py` | AI Q&A |
| `analyze_repo()` | `pydriller_tool.py` | Git mining |
| `analyze_repo_quality()` | `radon_tool.py` | Code analysis |

---

## 🏆 Success Checklist

- [ ] Virtual environment created
- [ ] `pip install -r requirements.txt` succeeded
- [ ] `.env` file with API key created
- [ ] `streamlit run app.py` runs without errors
- [ ] Can paste a GitHub URL
- [ ] Can click "Analyse Repository"
- [ ] Analysis completes (shows dashboard)
- [ ] Charts render correctly
- [ ] Can type in chatbot
- [ ] Can download PDF report

✅ **You're done!** Frontend and backend are connected.

---

## 🚀 Next Steps

1. **Try with different repos:**
   - Small: `https://github.com/pallets/jinja` (templates)
   - Medium: `https://github.com/psf/requests` (mature)
   - Large: `https://github.com/django/django` (huge)

2. **Explore the code:**
   - Read `ARCHITECTURE.md` for deep dive
   - Each file has detailed docstrings
   - Look for `# ─────────────────────` headers

3. **Customize:**
   - Modify risk weights in `tools/risk_engine.py`
   - Add new AI agents in `agents/crew.py`
   - Change theme in `app.py` (colors section)

4. **Deploy:**
   - Try Streamlit Community Cloud (free, GitHub-integrated)
   - Or Docker + cloud platform (GCP/AWS/Azure)

---

**Need help?** Check the docstrings in each module:

```powershell
# View Risk Engine docstring
python -c "from tools.risk_engine import full_analysis; print(full_analysis.__doc__)"

# View Crew docstring
python -c "from agents.crew import run_crew; print(run_crew.__doc__)"
```
