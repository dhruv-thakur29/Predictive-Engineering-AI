# 📚 Documentation Index — Frontend-Backend Connection

## 🎯 Start Here Based on Your Need

### "I just want to get it working ASAP" 
→ **Read:** [SETUP_VISUAL_GUIDE.md](SETUP_VISUAL_GUIDE.md) (10 minutes)
- Step-by-step visual walkthrough
- PowerShell commands
- Screenshots and emojis
- Troubleshooting quick fixes

---

### "I want to understand the connection architecture"
→ **Read:** [CONNECTION_SUMMARY.md](CONNECTION_SUMMARY.md) (15 minutes)
- How frontend calls backend
- Data flow explanation
- Connection points defined
- Success criteria

---

### "I want the complete technical details"
→ **Read:** [ARCHITECTURE.md](ARCHITECTURE.md) (30+ minutes)
- Full system design
- Module documentation
- Data schemas
- API reference
- Advanced patterns (REST, async, etc.)

---

### "I learn better with visual diagrams"
→ **Read:** [INTEGRATION_DIAGRAMS.md](INTEGRATION_DIAGRAMS.md) (20 minutes)
- ASCII flow diagrams
- Data flow sequences
- Component dependency graph
- Error handling flows

---

### "I want a quick 5-minute guide"
→ **Read:** [QUICKSTART.md](QUICKSTART.md) (5 minutes)
- Python basics
- Install steps
- Test each module
- Common fixes

---

## 📖 All Documentation Files

| File | Purpose | Time | Audience |
|------|---------|------|----------|
| [SETUP_VISUAL_GUIDE.md](SETUP_VISUAL_GUIDE.md) | Step-by-step visual walkthrough | 10 min | Everyone (start here) |
| [QUICKSTART.md](QUICKSTART.md) | Quick reference guide | 5 min | Impatient users |
| [CONNECTION_SUMMARY.md](CONNECTION_SUMMARY.md) | Executive overview | 15 min | Managers, architects |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Complete technical reference | 30+ min | Developers, engineers |
| [INTEGRATION_DIAGRAMS.md](INTEGRATION_DIAGRAMS.md) | Visual flowcharts | 20 min | Visual learners |
| **check_connection.py** | Validation script | 1 min | Everyone (run it!) |
| **requirements.txt** | Dependencies list | - | pip install |
| **.env** | Configuration (you create) | - | Setup |

---

## 🔗 Frontend-Backend Connection: One-Liner Summary

```python
# Frontend (Streamlit UI)
app.py
  ├─→ analysis_data = full_analysis(url)         [Backend: tools/risk_engine.py]
  ├─→ report = run_crew(analysis_data)           [Backend: agents/crew.py]
  ├─→ reply = chat_with_codebase(q, data)        [Backend: tools/chatbot.py]
  └─→ render_dashboard(analysis_data, report)    [Frontend: Rendering]
```

**Connection Type:** Direct Python imports (monolithic)  
**Data Format:** Python dictionaries (in-memory)  
**Deployment:** Single process (Streamlit runs everything)

---

## 🚀 Quick Setup (Copy-Paste This)

```powershell
# 1. Navigate to project
cd "C:\Users\dijit\OneDrive\Desktop\Project Engineer\PredictiveEngineering"

# 2. Create environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create .env file
@'
GROQ_API_KEY=gsk_YOUR_KEY_HERE
'@ | Out-File -FilePath .env -Encoding UTF8

# 5. Validate setup
python check_connection.py

# 6. Start app
streamlit run app.py
```

---

## 🧩 Component Structure

```
YOUR PROJECT
│
├─ FRONTEND ("Customer-facing")
│  └─ app.py
│     ├─ Landing page
│     ├─ Sidebar controls
│     ├─ Dashboard rendering
│     ├─ Charts (Plotly)
│     ├─ Tables
│     └─ Chat interface
│
├─ BACKEND ("Analysis engine")
│  └─ tools/
│     ├─ risk_engine.py         Main orchestrator
│     ├─ pydriller_tool.py      Git commit mining
│     ├─ radon_tool.py          Code complexity
│     ├─ chatbot.py             Q&A assistant
│     ├─ pdf_export.py          Report generation
│     └─ github_tool.py         GitHub API helper
│
├─ AI AGENTS ("Report generation")
│  └─ agents/crew.py
│     ├─ Agent 1: Risk Analyst
│     ├─ Agent 2: Code Reviewer
│     └─ Agent 3: Report Writer
│
└─ CONFIGURATION
   ├─ requirements.txt          Python packages
   ├─ .env                      API keys (you create this)
   └─ check_connection.py       Setup validator
```

---

## ✅ The 3-Step Connection Flow

### Step 1: Analysis (Backend)

```python
# Frontend calls backend:
analysis_data = full_analysis(repo_url, max_commits=150)

# Backend returns:
{
  "repo_url": "...",
  "summary": {total_files, critical, high, ...},
  "files": {filepath: {risk_score, factors, ...}, ...}
}
# Time: 2-3 minutes
```

### Step 2: AI Report (AI Agents)

```python
# Frontend calls backend:
report = run_crew(analysis_data)

# Backend returns:
"""# Risk Analysis Report

## Executive Summary
...detailed markdown report...
"""
# Time: 2-4 minutes
```

### Step 3: Display & Chat (Frontend)

```python
# Frontend renders:
render_dashboard(analysis_data, report)

# User can:
- View charts & tables
- Ask chatbot questions (instant responses)
- Download PDF
```

---

## 🎯 Success Checklist

```
SETUP
[ ] Virtual environment created
[ ] Dependencies installed
[ ] .env file with API key
[ ] check_connection.py passes

EXECUTION
[ ] streamlit run app.py starts
[ ] Browser loads UI
[ ] Can paste GitHub URL
[ ] Analysis completes (progress bar)
[ ] Dashboard renders

VERIFICATION
[ ] See charts and tables
[ ] Chatbot responds to questions
[ ] Can download PDF
[ ] Demo mode works (if using it)

✅ ALL CHECKED = Connection working!
```

---

## 🔍 How to Read the Code

Each Python file has these sections:

```python
# 1. DOCSTRING (top of file)
"""
Module purpose and what it does
"""

# 2. IMPORTS
from tools.xyz import function

# 3. CONSTANTS
WEIGHTS = {...}
RISK_COLORS = {...}

# 4. HELPER FUNCTIONS
def helper():
    """What this does."""
    pass

# 5. MAIN FUNCTIONS
def main_function():
    """Public API - used by frontend."""
    pass
```

---

## 📊 Data Dictionary

### Input to Backend

```python
{
  "repo_url": "https://github.com/psf/requests",
  "max_commits": 150
}
```

### Output from Backend (Analysis)

```python
analysis_data = {
  "repo_url": "...",
  "summary": {
    "total_files": int,
    "critical": int,
    "high": int,
    "avg_risk_score": float,
    ...
  },
  "files": {
    "path/to/file.py": {
      "risk_score": float,        # 0-100
      "risk_level": str,          # CRITICAL/HIGH/MEDIUM/LOW
      "factors": {                # Weighted breakdown
        "bug_fix_ratio": float,
        "churn": float,
        ...
      },
      "raw_inputs": {             # Raw metrics
        "commit_count": int,
        ...
      }
    }
  }
}
```

### Output from Backend (Report)

```python
report = """# Risk Analysis Report

## Executive Summary
Description of repository risk status.

## Top Risk Files
- file1.py (CRITICAL)
- file2.py (HIGH)

## Recommended Actions
1. Refactor critical files
2. Increase testing
3. Review architecture

... more sections ...
"""
```

---

## 🛠️ Common Tasks

### Check if setup is correct
```bash
python check_connection.py
```

### Start the application
```bash
streamlit run app.py
```

### Stop the application
```bash
Ctrl+C (in PowerShell)
```

### Update API key
```bash
# Edit .env file
# Restart: streamlit run app.py
```

### Test a specific repo
```
Enter in sidebar: https://github.com/YOUR_USER/YOUR_REPO
Click: Analyse Repository
```

### Use demo mode (no API calls)
```
Check: "Use demo data instead"
Click: Analyse Repository
# Works instantly without API key
```

---

## 📱 How Frontend Calls Backend

### Call 1: Analysis

```python
# File: app.py, Line 510
from tools.risk_engine import full_analysis

analysis_data = full_analysis(
    repo_url="https://github.com/psf/requests",
    max_commits=150,
    progress_callback=push_log  # For progress bar
)
```

### Call 2: Report Generation

```python
# File: app.py, Line 526
from agents.crew import run_crew

report = run_crew(analysis_data)
```

### Call 3: Chatbot

```python
# File: app.py, Line 700+
from tools.chatbot import chat_with_codebase

reply = chat_with_codebase(
    question="Why is app.py critical?",
    analysis_data=analysis_data,
    history=chat_history
)
```

---

## 🎓 Learning Resources

### Understand PyDriller (Git Mining)
- Reads commit history
- Identifies bug fixes (keyword matching)
- Calculates metrics per file
- **Output:** Commits, bug fix ratio, churn, authors

### Understand Radon (Code Quality)
- Analyzes Python AST (Abstract Syntax Tree)
- Measures cyclomatic complexity
- Calculates maintainability index
- **Output:** Complexity rank (A-E), MI score

### Understand CrewAI (AI Agents)
- Multi-agent framework
- Each agent = LLM call with custom prompt
- Agents can use tool outputs in next call
- **Output:** Structured markdown report

### Understand Streamlit
- Reactive framework (reruns on state change)
- Session state = persistent variables
- Widgets trigger reruns
- Plotly charts render client-side

---

## 🚨 Emergency Troubleshooting

| Symptom | Likely Cause | Fix |
|---------|------------|-----|
| "No module named 'X'" | Missing dependency | `pip install -r requirements.txt` |
| "No API key found" | .env missing/empty | Create .env with GROQ_API_KEY |
| Analysis stuck 10+ min | LLM is slow/stuck | Wait more or Ctrl+C and retry |
| Charts not showing | Data loading issue | Check browser console (F12) |
| Chatbot not responding | API rate limit | Wait 30 min or use demo mode |
| Git not found | Git not installed | Download from git-scm.com |

---

## 🎯 Next Steps After Setup

1. **Try demo mode first**
   - Checkbox: "Use demo data instead"
   - Instant dashboard load
   - Learn the interface

2. **Analyze a small repo**
   - Example: https://github.com/ansible/ansible-core
   - ~100 files, fast analysis

3. **Read ARCHITECTURE.md**
   - Understand design decisions
   - Learn about risk scoring formula
   - Explore advanced features

4. **Customize**
   - Change colors (in `T()` function)
   - Adjust risk weights (in `risk_engine.py`)
   - Add new AI agents (in `crew.py`)

5. **Deploy**
   - Streamlit Cloud (free, GitHub-connected)
   - Docker container (enterprise)
   - REST API (microservices)

---

## 📞 Support

- **Setup issues?** → See [SETUP_VISUAL_GUIDE.md](SETUP_VISUAL_GUIDE.md)
- **Need more details?** → See [ARCHITECTURE.md](ARCHITECTURE.md)
- **Want diagrams?** → See [INTEGRATION_DIAGRAMS.md](INTEGRATION_DIAGRAMS.md)
- **Quick reference?** → See [QUICKSTART.md](QUICKSTART.md)
- **All broken?** → Run `python check_connection.py`

---

## 🎉 Bottom Line

Your frontend and backend are **already connected**.

They talk via:
- ✅ Direct Python function calls
- ✅ Dictionary data passing
- ✅ Same process (fast, no network)

To get it running:

```bash
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
echo 'GROQ_API_KEY=gsk_...' > .env
streamlit run app.py
```

Done! 🚀

---

**Last updated:** April 2026  
**Project:** Predictive Engineering Intelligence v5  
**Status:** Ready to run ✅
