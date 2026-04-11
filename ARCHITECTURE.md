# 🏗️ Predictive Engineering Intelligence — Architecture & Integration Guide

## 📐 Project Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    STREAMLIT FRONTEND (app.py)                   │
│  - User Input Layer (GitHub URL, settings)                       │
│  - Dashboard Rendering (charts, metrics, tables)                 │
│  - Interactive Chat Interface                                    │
└─────────────────┬───────────────────────────────────────────────┘
                  │
                  │ (Direct function calls OR REST API)
                  ▼
┌─────────────────────────────────────────────────────────────────┐
│                     BACKEND SERVICES                              │
│                                                                   │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  ANALYSIS PIPELINE                                       │  │
│  │  ├─ tools/risk_engine.py (Orchestrator)                │  │
│  │  ├─ tools/pydriller_tool.py (Commit Mining)            │  │
│  │  └─ tools/radon_tool.py (Code Quality Analysis)        │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                   │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  AI AGENTS & REPORTING                                   │  │
│  │  ├─ agents/crew.py (CrewAI Agent Orchestration)         │  │
│  │  └─ tools/pdf_export.py (Report Generation)             │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                   │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  CONVERSATIONAL AI                                       │  │
│  │  └─ tools/chatbot.py (Context-Aware Q&A)               │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────────────┐
│                    EXTERNAL SERVICES                              │
│  - GitHub API (public repos)                                     │
│  - Groq LLM API (fast inference)                                │
│  - Google Gemini API (fallback)                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🔗 How Frontend & Backend Connect

### **Current Architecture: Monolithic Streamlit App**

```python
# app.py imports and calls backend directly:

from tools.risk_engine import full_analysis           # Backend call
from agents.crew import run_crew                      # AI agents
from tools.chatbot import chat_with_codebase          # Chatbot

# When user clicks "Analyse Repository":
1. Frontend collects URL & settings
2. Calls: analysis_data = full_analysis(url, max_commits)
3. Calls: report = run_crew(analysis_data)
4. Renders dashboard with data
```

**Flow Diagram:**

```
User Input (Sidebar)
    │
    ▼
[Analyse Repository] Button Clicked
    │
    ├─→ full_analysis() ─→ PyDriller + Radon (parallel)
    │                  │
    │                  └─→ Returns: {summary, files, repo_url}
    │
    ├─→ run_crew() ─→ 3 AI Agents Process Data
    │             │
    │             └─→ Returns: Markdown Report
    │
    └─→ render_dashboard() ─→ Display Charts & Tables
                           │
                           └─→ Chat Interface Ready
```

---

## 📋 Connection Points: Frontend → Backend

### **1. Analysis Trigger** (`app.py` lines 580-650)

```python
# Frontend
if analyze_btn:
    repo_url = repo_url or st.session_state.get("_center_url", "")
    
    # Backend call
    analysis_data = full_analysis(
        repo_url, 
        max_commits=max_commits,
        progress_callback=push_log,  # Frontend progress updates
    )
```

**Backend function signature** (`tools/risk_engine.py`):
```python
def full_analysis(repo_url: str, max_commits: int = 150, progress_callback=None) -> dict:
    """
    Returns: {
        "repo_url": str,
        "summary": {total_files, critical, high, medium, low, avg_risk_score, ...},
        "files": {filepath: {risk_score, risk_level, factors, raw_inputs, ...}, ...}
    }
    """
```

---

### **2. Report Generation** (`app.py` line 525)

```python
# Frontend
from agents.crew import run_crew
report = run_crew(analysis_data)
```

**Backend function signature** (`agents/crew.py`):
```python
def run_crew(analysis_data: dict) -> str:
    """Takes analysis data, runs 3 AI agents, returns Markdown report"""
```

---

### **3. Chatbot Interaction** (`app.py` lines 700+)

```python
# Frontend
from tools.chatbot import chat_with_codebase

reply = chat_with_codebase(
    user_question, 
    analysis_data,      # Full context passed
    chat_history        # Conversation history
)
```

**Backend function signature** (`tools/chatbot.py`):
```python
def chat_with_codebase(question: str, analysis_data: dict, history: list) -> str:
    """Returns AI response using analysis data as context"""
```

---

## 🔧 Step-by-Step Connection Guide

### **Step 1: Environment Setup**

```bash
# Windows PowerShell
cd C:\Users\dijit\OneDrive\Desktop\Project Engineer\PredictiveEngineering

# Create virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# Install all dependencies
pip install -r requirements.txt
```

### **Step 2: API Keys Configuration**

Create a `.env` file in the project root:

```env
# .env — Keep this file private! Add to .gitignore

# REQUIRED: LLM Provider
GROQ_API_KEY=your_groq_key_here       # Free at console.groq.com
# OR
GEMINI_API_KEY=your_gemini_key_here   # Free at makersuite.google.com

# OPTIONAL: GitHub Token (for private repos - not needed for public)
GITHUB_TOKEN=your_github_token_here   # github.com/settings/tokens

# OPTIONAL: Model Override
# MODEL_OVERRIDE=groq/llama-3.3-70b-versatile
```

### **Step 3: Verify Backend Components**

Each backend module can be tested independently:

```bash
# Test 1: PyDriller (Commit Mining)
python -c "from tools.pydriller_tool import analyze_repo; print('✓ PyDriller OK')"

# Test 2: Radon (Code Quality)
python -c "from tools.radon_tool import analyze_repo_quality; print('✓ Radon OK')"

# Test 3: Risk Engine (Orchestrator)
python -c "from tools.risk_engine import full_analysis; print('✓ Risk Engine OK')"

# Test 4: CrewAI (Agents)
python -c "from agents.crew import run_crew, get_llm; print(f'✓ CrewAI OK - Using: {get_llm()}')"

# Test 5: Chatbot
python -c "from tools.chatbot import chat_with_codebase; print('✓ Chatbot OK')"
```

### **Step 4: Start the Application**

```bash
# Ensure venv is active
streamlit run app.py
```

This opens the Streamlit UI in your browser at `http://localhost:8501`

---

## 🔀 Data Flow: Complete Example

### **User Action → Frontend → Backend → Display**

```
┌─────────────────────────────────────────────────────────┐
│ USER ACTION: Pastes "https://github.com/psf/requests"  │
└─────────────────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────┐
│ FRONTEND (app.py)                                       │
│ - Validates URL format                                  │
│ - Collects: max_commits = 150, use_mock = False        │
│ - Shows progress bar                                    │
└─────────────────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────┐
│ BACKEND STEP 1: full_analysis() [risk_engine.py]       │
│ ├─ Clone shallow repo (git clone --depth 1)             │
│ ├─ PARALLEL:                                            │
│ │  ├─ PyDriller: Mine last 150 commits                 │
│ │  │  └─ Calc: bug_fix_ratio, churn, velocity          │
│ │  │                                                     │
│ │  └─ Radon: Analyze code complexity per-file          │
│ │     └─ Calc: cyclomatic_complexity, maintainability  │
│ │                                                        │
│ └─ Risk Engine: Combine factors → 0-100 score per file │
│    └─ Returns analysis_data dictionary                  │
└─────────────────────────────────────────────────────────┘
                         │
                    analysis_data
                    {               
                     "repo_url": "...",
                     "summary": {...},
                     "files": {
                       "requests/api.py": {
                         "risk_score": 65,
                         "risk_level": "HIGH",
                         "factors": {...},
                         "raw_inputs": {...},
                         ...
                       },
                       ...
                     }
                    }
                         │
                         ▼
┌─────────────────────────────────────────────────────────┐
│ BACKEND STEP 2: run_crew() [agents/crew.py]            │
│ ├─ AI Agent 1 (Risk Analyst):                           │
│ │  └─ "Analyze this data, find patterns, flag risks"   │
│ │     → Calls LLM (Groq/Gemini API)                    │
│ │                                                        │
│ ├─ AI Agent 2 (Code Reviewer):                          │
│ │  └─ "Diagnose root causes of high risk files"        │
│ │     → Calls LLM with Agent 1 output                  │
│ │                                                        │
│ └─ AI Agent 3 (Report Writer):                          │
│    └─ "Synthesize into executive report"                │
│       → Calls LLM, returns Markdown report              │
│                                                        │
│  report = "## Executive Summary\n..."                   │
└─────────────────────────────────────────────────────────┘
                         │
                    report string
                         │
                         ▼
┌─────────────────────────────────────────────────────────┐
│ FRONTEND: render_dashboard()                            │
│ ├─ Health score gauge                                   │
│ ├─ Risk distribution pie chart                          │
│ ├─ Top risk files bar chart                             │
│ ├─ Contributor leaderboard                              │
│ ├─ Per-file deep dive (expandable)                      │
│ ├─ Full files table (sortable)                          │
│ ├─ AI-generated report (Markdown)                       │
│ ├─ Download buttons (PDF, .md)                          │
│ └─ Chatbot interface (ready for Q&A)                    │
└─────────────────────────────────────────────────────────┘
```

---

## 🎯 Key Functions & Interfaces

### **Analysis Pipeline**

| Function | File | Purpose | Input | Output |
|----------|------|---------|-------|--------|
| `full_analysis()` | `risk_engine.py` | Orchestrates entire analysis | `repo_url, max_commits, progress_callback` | `{summary, files, repo_url}` |
| `analyze_repo()` | `pydriller_tool.py` | Mines commit history | `repo_path, max_commits` | `{per_file_metrics}` |
| `analyze_repo_quality()` | `radon_tool.py` | Measures code complexity | `repo_path, file_list` | `{per_file_metrics}` |

### **AI & Reporting**

| Function | File | Purpose | Input | Output |
|----------|------|---------|-------|--------|
| `run_crew()` | `crew.py` | Runs 3-agent pipeline | `analysis_data` | `markdown_report` |
| `get_llm()` | `crew.py` | Selects LLM provider | `None` | `"groq/..." or "gemini/..."` |
| `generate_pdf()` | `pdf_export.py` | Creates PDF | `data, report` | `pdf_file_path` |

### **Conversational**

| Function | File | Purpose | Input | Output |
|----------|------|---------|-------|--------|
| `chat_with_codebase()` | `chatbot.py` | Q&A interface | `question, analysis_data, history` | `ai_response` |
| `generate_fix_plan()` | `chatbot.py` | Targeted fixes | `filepath, file_data` | `fix_markdown` |

---

## ⚠️ Common Integration Issues & Fixes

### **Issue 1: Module Import Errors**

```
ModuleNotFoundError: No module named 'pydriller'
```

**Fix:**
```bash
pip install -r requirements.txt
# Or individually:
pip install pydriller radon crewai streamlit
```

---

### **Issue 2: API Key Missing**

```
ValueError: No API key found. Add GROQ_API_KEY or GEMINI_API_KEY to your .env
```

**Fix:**
```bash
# 1. Create .env file in project root
# 2. Add: GROQ_API_KEY=gsk_... OR GEMINI_API_KEY=...
# 3. Restart Streamlit: streamlit run app.py
```

---

### **Issue 3: LLM Timeout (Slow Response)**

```
Timeout: AI agents taking 5+ minutes
```

**Cause:** Groq API rate limit or heavy repo  
**Fix:**
```bash
# Try smaller repo first (for testing):
# https://github.com/ansible/ansible-core (smaller than Flask)

# Or reduce commits:
# Slider: "Commits to analyse" → set to 50-100 instead of 150
```

---

### **Issue 4: "No supported source files found"**

```
Error: The repo may be empty or private
```

**Possible causes:**
- Repo is private (requires GitHub token)
- Repo has no source files (only docs/config)
- Unsupported languages

**Fix:**
```bash
# Test with known repos:
# - https://github.com/psf/requests (Python)
# - https://github.com/django/django (Python)
# - https://github.com/facebook/react (JavaScript)
```

---

## 🚀 Advanced: REST API Layer (Optional)

For **production deployments** or **cloud scaling**, consider wrapping the backend in FastAPI:

**New file: `api.py`**

```python
from fastapi import FastAPI
from tools.risk_engine import full_analysis
from agents.crew import run_crew

app = FastAPI()

@app.post("/analyze")
async def analyze(repo_url: str, max_commits: int = 150):
    """Start analysis job"""
    analysis_data = full_analysis(repo_url, max_commits)
    report = run_crew(analysis_data)
    return {"status": "done", "data": analysis_data, "report": report}

@app.post("/chat")
async def chat(question: str, analysis_data: dict):
    """Chat endpoint"""
    from tools.chatbot import chat_with_codebase
    reply = chat_with_codebase(question, analysis_data, [])
    return {"reply": reply}
```

**Then update Streamlit to use HTTP:**

```python
import requests

# Instead of:
# analysis_data = full_analysis(repo_url, max_commits)

# Use:
response = requests.post(
    "http://localhost:8000/analyze",
    json={"repo_url": repo_url, "max_commits": max_commits}
)
analysis_data = response.json()["data"]
```

**Run API server:**

```bash
pip install fastapi uvicorn
uvicorn api:app --reload --port 8000

# In another terminal:
streamlit run app.py
```

---

## 📊 Data Schema Reference

### **Analysis Data Structure**

```python
analysis_data = {
    "repo_url": "https://github.com/psf/requests",
    
    "summary": {
        "total_files": 45,
        "critical": 2,
        "high": 8,
        "medium": 20,
        "low": 15,
        "avg_risk_score": 38.5,
        "language_breakdown": {
            "Python": 45,
        },
        "top_risk_files": [
            # Sorted by risk_score DESC, top 5
            {"file": "requests/api.py", "risk_score": 72, "risk_level": "CRITICAL", ...},
            ...
        ]
    },
    
    "files": {
        "requests/api.py": {
            "risk_score": 72.4,
            "risk_level": "CRITICAL",
            "language": "Python",
            
            "factors": {
                "bug_fix_ratio": 0.78,      # 0-1
                "churn": 0.89,              # normalized 0-1
                "complexity": 0.92,         # normalized 0-1
                "maintainability": 0.45,    # 0-1
                "author_spread": 0.60,      # 0-1
                "velocity": 0.85,           # 0-1
            },
            
            "raw_inputs": {
                "commit_count": 142,
                "bug_fix_count": 111,
                "bug_fix_ratio": 0.78,
                "churn": 4500,               # lines changed
                "complexity": 21.3,          # cyclomatic complexity
                "maintainability": 35.2,     # radon MI score
                "author_count": 8,
                "recent_commits": 12,        # last 90 days
                "last_modified": "2024-03-15"
            },
            
            "radon": {
                "complexity_rank": "D",      # A=best, E=worst
                "mi_rank": "C",
            },
            
            "pydriller": {
                "authors": ["Alice", "Bob", "Charlie", ...],
            }
        },
        # ... more files
    }
}
```

---

## ✅ Verification Checklist

- [ ] Python 3.11+ installed
- [ ] Virtual environment created & activated
- [ ] `requirements.txt` installed
- [ ] `.env` file with `GROQ_API_KEY` or `GEMINI_API_KEY`
- [ ] `streamlit run app.py` launches without errors
- [ ] Can paste GitHub URL and click "Analyse Repository"
- [ ] Analysis completes and shows dashboard
- [ ] Chat interface responds to questions
- [ ] PDF download works

---

## 📝 Next Steps

1. **Deploy Frontend + Backend together:**
   - Streamlit Community Cloud (free, auto-deploys from GitHub)
   - Docker container + cloud platform (GCP, AWS, Azure)

2. **Scale backend separately:**
   - Move analysis to background task queue (Celery + Redis)
   - Scale with API gateway + load balancer

3. **Add monitoring:**
   - Log all analyses for later review
   - Track API usage, rate limits
   - Monitor AI agent performance

---

**Questions?** Each backend module has detailed docstrings. Refer to headers like `# ─────────────────────────────────────────────` in the source files.
