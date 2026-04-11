# 🎬 Step-by-Step Visual Setup Guide

## Your Project Structure

```
PredictiveEngineering/ (📁 Main folder)
│
├── 📄 app.py                          ← FRONTEND (Streamlit UI)
├── 📄 requirements.txt                ← DEPENDENCIES (just updated ✨)
├── 📄 .env                            ← API KEYS (you create this)
├── 📄 check_connection.py             ← VALIDATOR (you'll run this)
│
├── 📁 tools/                          ← BACKEND (Analysis Engine)
│   ├── 📄 risk_engine.py              - Main orchestrator
│   ├── 📄 pydriller_tool.py           - Git mining
│   ├── 📄 radon_tool.py               - Code analysis
│   ├── 📄 chatbot.py                  - AI Q&A
│   └── 📄 pdf_export.py               - Report generation
│
├── 📁 agents/                         ← AI PIPELINE (CrewAI)
│   └── 📄 crew.py                     - 3-agent orchestration
│
└── 📁 reports/                        ← OUTPUT (Generated reports)
    ├── latest_report.md
    └── test_report.md
```

---

## Step 1: Open PowerShell Terminal

**Where:** Open any folder window, click address bar, type `powershell`

```
C:\Users\dijit\OneDrive\Desktop\Project Engineer\PredictiveEngineering>
```

---

## Step 2: Create Virtual Environment

**What:** Isolated Python sandbox for this project

```powershell
# Type this:
python -m venv venv
```

**What happens:**
```
Creates: venv/ folder with Python copy
Time: 15-30 seconds
Size: ~100MB
```

---

## Step 3: Activate Virtual Environment

**What:** Switch to the isolated Python environment

```powershell
# Type this:
.\venv\Scripts\Activate.ps1
```

**You'll see this in your prompt:**
```
(venv) C:\Users\dijit\OneDrive\Desktop\Project Engineer\PredictiveEngineering>
                 ^ This means venv is active
```

**If you get an error about execution policy:**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process
# Then run the activate command again
```

---

## Step 4: Install All Dependencies

**What:** Download & install all required Python packages

```powershell
# Type this:
pip install -r requirements.txt
```

**What you'll see:**
```
Collecting streamlit==1.40.1
Downloading streamlit-1.40.1-py2.py3-none-any.whl
Installing collected packages: streamlit, pydriller, radon, crewai, ...
Successfully installed streamlit-1.40.1 [and 20+ more packages]
```

**Time:** 3-5 minutes (depends on internet)

---

## Step 5: Create .env File with API Keys

**What:** File containing secrets (API keys)

### Option A: Using PowerShell (Recommended)

```powershell
# Type this to create the file:
@'
GROQ_API_KEY=your_key_here
'@ | Out-File -FilePath .env -Encoding UTF8
```

### Option B: Using Notepad

1. Open Notepad
2. Paste this:
```env
GROQ_API_KEY=gsk_YOUR_ACTUAL_KEY_HERE
```
3. File → Save As
4. Navigate to: `C:\Users\dijit\OneDrive\Desktop\Project Engineer\PredictiveEngineering`
5. Filename: `.env` (must start with dot)
6. Save type: All Files
7. Click Save

### Getting the API Key

**For Groq (Recommended):**
1. Go to: https://console.groq.com
2. Sign up (free)
3. Click "API Keys" in left sidebar
4. Click "Create API Key"
5. Copy the key starting with `gsk_`
6. Paste into `.env`: `GROQ_API_KEY=gsk_...`

**For Google Gemini (Fallback):**
1. Go to: https://makersuite.google.com/app/apikey
2. Sign in with Google account
3. Click "Create API Key"
4. Copy the key
5. Paste into `.env`: `GEMINI_API_KEY=...`

**Verify file created:**
```powershell
Get-Content .env
# Should show: GROQ_API_KEY=gsk_...
```

---

## Step 6: Verify Everything Works

**What:** Run a diagnostic check

```powershell
# Type this:
python check_connection.py
```

**Expected output:**
```
============================================================
  🔍 Frontend-Backend Connection Validator
============================================================

[1] Python & Virtual Environment
------------------------------------------------------------
  ✓ Python 3.11         [OK]
  ✓ Virtual environment [OK]

[2] Backend Dependencies
------------------------------------------------------------
  ✓ streamlit           [OK]
  ✓ pydriller           [OK]
  ✓ radon               [OK]
  ✓ crewai              [OK]
  [... more packages ...]

[3] Environment Configuration
------------------------------------------------------------
  ✓ .env file exists    [OK]
  ✓ GROQ_API_KEY        [OK]

[... more checks ...]

============================================================
  📊 Connection Status Summary
============================================================

  ✓ ALL CHECKS PASSED!
  
  Next steps:
  1. Run: streamlit run app.py
  2. Enter a GitHub URL
  3. Click 'Analyse Repository'
```

**If you see ✗ errors:**
- See "Troubleshooting" section below

---

## Step 7: Start the Application

**What:** Launch Streamlit with your app

```powershell
# Type this:
streamlit run app.py
```

**What happens:**

```
  You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
  Network URL: http://192.168.1.100:8501

  For better performance, install the Streamlit library.
```

✅ **Your browser opens automatically**  
✅ **Streamlit UI loads at** http://localhost:8501

---

## Step 8: Use the Application

### Via Sidebar:

```
📌 SIDEBAR (Left side)
│
├─ ☀️ Light Mode (toggle button)
│
├─ 📍 Predictive Engineering Intelligence (branding)
│
├─ 🔗 GitHub Repository URL
│  └─ Placeholder: "https://github.com/owner/repo"
│  ✓ Example: https://github.com/psf/requests
│
├─ 📊 Commits to analyse (slider)
│  └─ Default: 150 (range: 50-500)
│  Tip: More = slower but more accurate
│
├─ 🎯 Use demo data instead (checkbox)
│  └─ Uncheck (for real analysis) or Check (for instant demo)
│
└─ 🔍 Analyse Repository (button)
   └─ Click this to start!
```

### Via Center Input (Optional):

```
📍 Landing page also has center input
└─ Fast way to paste URL and click "Analyse Now"
```

---

## Step 9: Run Analysis

1. **Paste GitHub URL:**
   ```
   https://github.com/psf/requests
   ```

2. **Check settings:**
   ```
   Commits: 150 (default, ok)
   Demo data: ☐ (unchecked, for real analysis)
   ```

3. **Click "🔍 Analyse Repository"**

4. **Watch progress bar:**
   ```
   ⬜⬜⬜⬜⬜ 5%  "Cloning repository (shallow)..."
   ⬜⬜⬜⬜⬜ 30% "Analysing commits (PyDriller)..."
   ⬜⬜⬜⬜⬜ 45% "Analysing complexity (Radon)..."
   ⬜⬜⬜⬜⬜ 60% "Risk engine calculating..."
   ⬜⬜⬜⬜⬜ 65% "AI agents running (2-4 min)..."
   ⬜⬜⬜⬜⬜ 100% "Done!"
   ```

5. **Dashboard appears!**
   ```
   📊 Charts (pie, bar, line)
   📈 Metrics (total files, risk levels)
   📋 Tables (sortable file data)
   💬 Chat interface (ask questions)
   ⬇️ Download buttons (PDF, .md)
   ```

---

## Step 10: Explore Features

### Dashboard Sections:

```
1️⃣ HEALTH GAUGE
   └─ Circular gauge: 0-100 health score
      - Green (70+) = Healthy
      - Yellow (45-70) = At Risk
      - Red (<45) = Critical

2️⃣ METRICS
   ├─ Total Files: [count]
   ├─ Avg Risk Score: [0-100]/100
   ├─ Languages: [count]
   ├─ 🔴 Critical: [count]
   ├─ 🟠 High: [count]
   ├─ 🟡 Medium: [count]
   └─ 🟢 Low: [count]

3️⃣ CHARTS
   ├─ Risk Distribution (pie)
   ├─ Top Risk Files (bar)
   ├─ Language Breakdown (horizontal bar)
   └─ Commit Trend (line chart)

4️⃣ CONTRIBUTOR LEADERBOARD
   ├─ Ranked by average risk score
   ├─ Shows file counts per author
   └─ Highlights critical/high files touched

5️⃣ PER-FILE DEEP DIVE
   ├─ Expandable cards for each file
   ├─ Risk factors breakdown
   ├─ Raw metrics table
   └─ 🔧 Generate Fix Plan button

6️⃣ ALL FILES TABLE
   ├─ Sortable by any column
   ├─ Shows: File, Language, Score, Level, Commits...
   └─ Pagination (show first 100)

7️⃣ AI REPORT
   ├─ Expandable section
   └─ Full markdown report (executive summary + action plan)

8️⃣ DOWNLOAD OPTIONS
   ├─ ⬇️ Download Report (.md)
   └─ 📄 Download PDF

9️⃣ AI CHATBOT
   ├─ Suggested questions
   ├─ Chat history display
   └─ Q&A interface
```

### Try These Chatbot Questions:

```
"Why is [file] at critical risk?"
"Give me a 2-week fix plan for the worst files"
"Which author has touched the most risky files?"
"What patterns do you see in the metrics?"
"How long would it take to refactor the critical files?"
"Which files should we prioritize?"
```

---

## Troubleshooting

### ❌ Error: "the execution policy of the user"

```powershell
# Solution:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process
.\venv\Scripts\Activate.ps1
```

---

### ❌ Error: "No module named 'streamlit'"

```powershell
# Solution:
pip install -r requirements.txt

# Or individually:
pip install streamlit pydriller radon crewai
```

---

### ❌ Error: "No API key found"

```powershell
# Solution 1: Check .env exists
Get-Content .env

# Solution 2: If missing, create it:
@'
GROQ_API_KEY=gsk_YOUR_KEY_HERE
'@ | Out-File -FilePath .env -Encoding UTF8

# Solution 3: Restart Streamlit
# Kill: Ctrl+C in terminal
streamlit run app.py
```

---

### ❌ Error: "git not found"

```
Solution: Install Git for Windows
URL: https://git-scm.com/download/win

1. Download installer
2. Run it (default settings ok)
3. Restart PowerShell
4. Try again: streamlit run app.py
```

---

### ❌ Analysis taking 10+ minutes

```
Possible causes:
1. Large repo (Flask, Django, React = 2-4 min is normal)
2. Large number of commits (try 150 instead of 500)
3. AI agent is slow (Groq/Gemini can vary)

Solutions:
1. Try smaller repo first (e.g., httpx, requests)
2. Reduce commit slider to 50-100
3. Check internet speed (wait more)
4. If stuck >5 min: Ctrl+C and try again
```

---

### ❌ "Analysis is stuck" at 65%

```
LLM (AI agent) is thinking (2-4 minutes)
This is NORMAL.

Wait and be patient:
- Groq: Usually 2-3 min
- Gemini: Usually 3-4 min
- Large repos: Can be up to 5 min

If still stuck after 10 min:
1. Ctrl+C to kill it
2. Check API key is valid
3. Try demo mode first (checkbox)
```

---

## Quick Reference: Commands

| Task | Command |
|------|---------|
| Create venv | `python -m venv venv` |
| Activate venv | `.\venv\Scripts\Activate.ps1` |
| Install deps | `pip install -r requirements.txt` |
| Check setup | `python check_connection.py` |
| Start app | `streamlit run app.py` |
| Stop app | `Ctrl+C` in PowerShell |
| View requirements | `type requirements.txt` |
| View .env file | `Get-Content .env` |

---

## Testing with Demo Mode

**Don't have Groq key yet?** Use demo mode!

```
1. In sidebar: Check "Use demo data instead"
2. Click "🔍 Analyse Repository"
3. Dashboard appears in <30 seconds
4. All features work without API calls
5. Perfect for learning the interface!
```

---

## Summary

```
✅ venv created & activated
✅ pip install -r requirements.txt
✅ .env with GROQ_API_KEY created
✅ check_connection.py passes all tests
✅ streamlit run app.py starts
✅ Dashboard renders with data
✅ Chatbot responds to questions
✅ PDF downloads work

🎉 FRONTEND & BACKEND CONNECTED! 
```

**Next:** Explore different repos, customize colors, deploy to cloud!

---

## Getting Help

1. **Check docs:**
   - QUICKSTART.md (5 min guide)
   - ARCHITECTURE.md (deep dive)
   - INTEGRATION_DIAGRAMS.md (visual flows)

2. **Run validator:**
   - `python check_connection.py` (pinpoints issues)

3. **Check terminal output:**
   - Errors shown in PowerShell window
   - Red text = problems to fix

4. **Try demo mode first:**
   - Isolates frontend vs backend issues
   - No API calls needed

---

**You're ready! 🚀 Type this now:**

```powershell
streamlit run app.py
```
