# 📊 Visual Integration Guide — Data Flow Diagrams

## 1️⃣ High-Level Architecture

```
┌──────────────────────────────────────────────────────────────────────┐
│                             USER BROWSER                             │
│                                                                      │
│  ┌────────────────────────────────────────────────────────────────┐ │
│  │            STREAMLIT FRONTEND (app.py)                         │ │
│  │                                                                │ │
│  │  Sidebar:                    Main Area:                       │ │
│  │  ┌─────────────────┐        ┌─────────────────────────────┐  │ │
│  │  │ Theme Toggle    │        │  Landing Page / Dashboard  │  │ │
│  │  │ Repo URL Input  │        │  - Charts                  │  │ │
│  │  │ Commit Slider   │        │  - Tables                  │ │  │ │
│  │  │ Demo Mode       │        │  - Risk Scores             │  │ │
│  │  │ [Analyse Btn]   │        │  - Chat Interface          │  │ │
│  │  └─────────────────┘        └─────────────────────────────┘  │ │
│  └────────────────────────────────────────────────────────────────┘ │
└──────────────────────────────────┬───────────────────────────────────┘
                                   │
                    (Direct Python Function Calls)
                                   │
                    ┌──────────────▼──────────────┐
                    │  HTTP Requests (Optional    │
                    │  REST API Mode)             │
                    └──────────────┬──────────────┘
                                   │
┌──────────────────────────────────▼──────────────────────────────────┐
│                      BACKEND SERVICES                              │
│                                                                    │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ ANALYSIS PIPELINE (tools/risk_engine.py)                  │  │
│  │                                                            │  │
│  │  [Repo Clone] ──┬──→ [PyDriller]    [Parallel]           │  │
│  │  (Git Shallow)  │    - Commits                            │  │
│  │                 │    - Bug fixes                          │  │
│  │                 │    - Authors                           │  │
│  │                 ├──→ [Radon]                              │  │
│  │                 │    - Complexity                         │  │
│  │                 │    - Maintainability                   │  │
│  │                 │                                         │  │
│  │                 ◀─────────────────────────────────────────│  │
│  │                                                            │  │
│  │  ↓ Combine Results (6-factor weighting)                   │  │
│  │                                                            │  │
│  │  [Risk Scores per File] (0-100)                          │  │
│  │  - CRITICAL (70-100)                                      │  │
│  │  - HIGH (45-69)                                           │  │
│  │  - MEDIUM (25-44)                                         │  │
│  │  - LOW (0-24)                                             │  │
│  │                                                            │  │
│  │  Output: analysis_data dictionary                         │  │
│  └────────────────────────────────────────────────────────────┘  │
│                           │                                       │
│                           ▼                                       │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ AI AGENTS PIPELINE (agents/crew.py)                        │  │
│  │                                                            │  │
│  │  [Risk Analyst] ──→ LLM(Groq/Gemini)                      │  │
│  │  ↓                 "Find patterns"                         │  │
│  │                                                            │  │
│  │  [Code Reviewer] ──→ LLM                                  │  │
│  │  ↓                 "Diagnose root causes"                 │  │
│  │                                                            │  │
│  │  [Report Writer] ──→ LLM                                  │  │
│  │  ↓                 "Create structured report"             │  │
│  │                                                            │  │
│  │  Output: Markdown report                                  │  │
│  │  - Executive Summary                                      │  │
│  │  - Top Risk Files                                         │  │
│  │  - Detailed Findings                                      │  │
│  │  - Action Plan                                            │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                    │
└────────────────────┬─────────────────────────────────────────────┘
                     │
                     │ (Data + Report)
                     │
        ┌────────────▼─────────────┐
        │ CACHE (in-memory)        │
        │ (1 hour TTL)             │
        └────────────┬─────────────┘
                     │
        ┌────────────▼─────────────────────────┐
        │ EXTERNAL APIs (Background)           │
        │ - Groq / Google Gemini               │
        │ - GitHub API (optional)              │
        └──────────────────────────────────────┘
```

---

## 2️⃣ User Journey: Complete Data Flow

```
START: User navigates to Streamlit app
│
├─→ [Frontend] Sidebar rendered
│   - Theme toggle
│   - Repo input field
│   - Commit slider (default: 150)
│   - Demo checkbox (default: unchecked)
│
├─→ User Action: Paste GitHub URL
│   Example: https://github.com/psf/requests
│
├─→ User Action: Click "🔍 Analyse Repository"
│   │
│   ├─→ [Frontend] Validate URL format
│   │   └─→ If invalid: Show error "Format: https://github.com/owner/repo"
│   │       └─→ STOP
│   │
│   ├─→ [Frontend] Clear previous session state
│   │   - Delete st.session_state.last_analysis
│   │   - Delete st.session_state.last_report
│   │   - Clear chat_history
│   │
│   ├─→ [Frontend] Show progress bar: 0% "Starting..."
│   │
│   └─→ [Backend] CALL: full_analysis(repo_url, max_commits)
│       │
│       ├─→ [Git] Clone repo (shallow, ~100MB)
│       │   └─→ [Frontend] Update: 5% "Cloning repository"
│       │
│       ├─→ [Parallel Thread 1] PyDriller
│       │   ├─→ Read git log (last N commits)
│       │   ├─→ For each file:
│       │   │   - Count commits: commit_count
│       │   │   - Filter bug-fix commits: bug_fix_count
│       │   │   - Calculate ratio: bug_fix_ratio = fixes/total
│       │   │   - Sum changes: churn (lines added + deleted)
│       │   │   - Extract authors: author_count, author_list
│       │   │   - Track velocity: recent_commits (90 days)
│       │   └─→ Return: per_file_metrics
│       │
│       ├─→ [Parallel Thread 2] Radon
│       │   ├─→ For each .py file:
│       │   │   - Analyze AST (Abstract Syntax Tree)
│       │   │   - Count decision paths: cyclomatic_complexity
│       │   │   - Calculate: maintainability_index
│       │   │   - Assign ranks: A/B/C/D/E (A=best)
│       │   ├─→ For non-Python files:
│       │   │   - Use regex heuristics
│       │   │   - Estimate based on LOC & patterns
│       │   └─→ Return: per_file_metrics
│       │
│       ├─→ [Risk Engine] Combine metrics
│       │   ├─→ For each file, normalize 6 factors:
│       │   │   - bug_fix_ratio (weight: 28%)
│       │   │   - churn (weight: 22%)
│       │   │   - complexity (weight: 22%)
│       │   │   - maintainability (weight: 12%)
│       │   │   - author_spread (weight: 8%)
│       │   │   - velocity (weight: 8%)
│       │   │
│       │   ├─→ Calculate: risk_score = sum(factor * weight) * 100
│       │   │   └─→ Range: 0-100
│       │   │
│       │   ├─→ Assign level:
│       │   │   └─→ 70-100: CRITICAL
│       │   │   └─→ 45-69: HIGH
│       │   │   └─→ 25-44: MEDIUM
│       │   │   └─→ 0-24: LOW
│       │   │
│       │   └─→ Build summary statistics
│       │       - total_files
│       │       - count by level (critical, high, medium, low)
│       │       - avg_risk_score
│       │       - top_risk_files (sorted)
│       │       - language_breakdown
│       │
│       └─→ [Frontend] Update: 60% "Analysis complete"
│           Return: analysis_data = {
│               "repo_url": "...",
│               "summary": {...},
│               "files": {
│                   "src/api.py": {
│                       "risk_score": 65.2,
│                       "risk_level": "HIGH",
│                       "factors": {...},
│                       "raw_inputs": {...},
│                       "radon": {...},
│                       "pydriller": {...}
│                   },
│                   ...
│               }
│           }
│
│
├─→ [Backend] CALL: run_crew(analysis_data)
│   │
│   ├─→ [LLM Selection] get_llm()
│   │   └─→ Check env vars:
│   │       - If GROQ_API_KEY exists → "groq/llama-3.3-70b-versatile"
│   │       - Else if GEMINI_API_KEY exists → "gemini/gemini-1.5-flash"
│   │       - Else → Raise error
│   │
│   ├─→ [Agent 1: Risk Analyst]
│   │   ├─→ LLM Call with prompt:
│   │   │   "Here's analysis data for a repo. Find patterns in the risks."
│   │   │   (Sends: analysis_data as JSON in prompt)
│   │   ├─→ LLM Returns: Analysis text
│   │   └─→ Task Output: risk_analysis_text
│   │
│   ├─→ [Agent 2: Code Reviewer]
│   │   ├─→ LLM Call with prompt:
│   │   │   "Here's the risk analysis. Diagnose root causes for HIGH/CRITICAL files."
│   │   │   (Sends: risk_analysis_text + analysis_data)
│   │   ├─→ LLM Returns: Code review text
│   │   └─→ Task Output: code_review_text
│   │
│   ├─→ [Agent 3: Report Writer]
│   │   ├─→ LLM Call with prompt:
│   │   │   "Create a structured markdown report with these specific sections:
│   │   │    ## Executive Summary
│   │   │    ## Repository Health Overview
│   │   │    ## Top Risk Files
│   │   │    ## Detailed Findings
│   │   │    ## Systemic Patterns
│   │   │    ## Prioritised Action Plan
│   │   │    ## Risk Trajectory"
│   │   │   (Sends: all previous agent outputs)
│   │   ├─→ LLM Returns: Structured markdown
│   │   └─→ Task Output: final_markdown_report
│   │
│   ├─→ [File I/O] Save report to disk
│   │   └─→ File: reports/latest_report.md
│   │
│   └─→ [Frontend] Update: 100% "Done!"
│       Return: report (markdown string)
│
│
├─→ [Frontend] CALL: render_dashboard(analysis_data, report)
│   │
│   ├─→ Render Health Score Gauge
│   │   └─→ Calculate: health_score = 100 - (risks * 60) - (avg_risk * 0.4)
│   │       └─→ Display gauge chart (Plotly)
│   │       └─→ Color: Green (70+), Yellow (45-70), Red (<45)
│   │
│   ├─→ Render Metrics
│   │   - Total Files: {summary.total_files}
│   │   - Critical: {summary.critical} 🔴
│   │   - High: {summary.high} 🟠
│   │   - Avg Risk: {summary.avg_risk_score}/100
│   │
│   ├─→ Render Charts
│   │   - Risk Distribution (pie chart)
│   │   - Top Risk Files (bar chart)
│   │   - Language Breakdown (horizontal bar)
│   │   - Commit Trend (line chart with smoothing)
│   │
│   ├─→ Render Leaderboard
│   │   └─→ Contributors ranked by avg risk score
│   │       └─→ Show critical/high file counts per author
│   │
│   ├─→ Render Per-File Deep Dive
│   │   ├─→ Sorted by risk_score DESC
│   │   ├─→ Expanders (auto-open for CRITICAL)
│   │   └─→ Inside: Factor chart + Raw metrics + Fix button
│   │
│   ├─→ Render Full Files Table
│   │   └─→ Sortable, all files with key metrics
│   │
│   ├─→ Render AI Report Section
│   │   └─→ Display: report (markdown formatted)
│   │
│   ├─→ Render Download Buttons
│   │   ├─→ Download .md (raw report)
│   │   └─→ Download PDF (styled report)
│   │
│   └─→ Render Chatbot Interface
│       ├─→ Show suggested questions (based on risk level)
│       ├─→ Display chat history (user/AI messages)
│       └─→ Chat input field (ready for Q&A)
│
│
├─→ [Frontend] Session State
│   ├─→ st.session_state.last_analysis = analysis_data
│   ├─→ st.session_state.last_report = report
│   ├─→ st.session_state.analysis_data = analysis_data
│   └─→ st.session_state.dark_mode = True (user preference)
│
│
└─→ READY: Dashboard fully rendered
    - User can interact with charts (hover, zoom)
    - User can expand file details
    - User can ask chatbot questions
    - User can download PDF report
```

---

## 3️⃣ Chatbot Interaction Flow

```
User Types: "Why is api.py at critical risk?"
│
├─→ [Frontend] Capture input
│   └─→ Add to chat_history: {"role": "user", "content": "..."}
│
└─→ [Backend] CALL: chat_with_codebase(question, analysis_data, history)
    │
    ├─→ [Chatbot] Build system prompt
    │   ├─→ Add repository context:
    │   │   - Repo URL
    │   │   - Summary stats
    │   │   - Top 10 riskiest files (full details)
    │   │   - Language breakdown
    │   │
    │   ├─→ Add system instructions:
    │   │   - "You are an expert in code risk analysis"
    │   │   - "Answer specifically about THIS repo"
    │   │   - "Give actionable engineering advice"
    │   │   - "Reference actual metrics"
    │   │
    │   └─→ System PROMPT to LLM:
    │       (Context + Question)
    │
    ├─→ [LLM] Generate response
    │   └─→ Using Groq/Gemini with full context
    │
    ├─→ [Frontend] Stream response (if supported)
    │   └─→ Or display complete response
    │
    └─→ Return: AI response markdown
        │
        └─→ [Frontend] Add to chat_history: {"role": "assistant", "content": "..."}
            └─→ Display in chat interface
```

---

## 4️⃣ Component Dependencies Graph

```
app.py (Frontend)
  ├─→ tools.risk_engine                   [Backend Analysis]
  │   ├─→ tools.pydriller_tool           [Git Commits]
  │   │   ├─→ pydriller (external)
  │   │   └─→ GitPython
  │   ├─→ tools.radon_tool               [Code Quality]
  │   │   ├─→ radon (external)
  │   │   └─→ ast (stdlib)
  │   └─→ ThreadPoolExecutor (stdlib)    [Parallelization]
  │
  ├─→ agents.crew                         [AI Agents]
  │   ├─→ crewai (external)              [Agent framework]
  │   │   ├─→ langchain (external)       [LLM integration]
  │   │   └─→ groq OR google (external)  [LLM providers]
  │   └─→ os, dotenv
  │
  ├─→ tools.chatbot                       [Q&A Assistant]
  │   ├─→ langchain OR litellm           [LLM client]
  │   └─→ json (stdlib)
  │
  ├─→ tools.pdf_export                    [Report Generation]
  │   ├─→ fpdf2 (external)
  │   └─→ markdown or html parsing
  │
  ├─→ streamlit (external)                [UI Framework]
  │   ├─→ pandas (external)              [Data handling]
  │   ├─→ plotly (external)              [Charting]
  │   └─→ requests (external)            [HTTP]
  │
  └─→ python-dotenv                       [Configuration]
      └─→ os (stdlib)
```

---

## 5️⃣ Error Handling & Recovery

```
User Action
    │
    ├─→ Validation Layer
    │   ├─→ URL format check
    │   │   └─→ INVALID → Show error, stop
    │   │
    │   ├─→ API key check
    │   │   └─→ MISSING → Show setup guide, stop
    │   │
    │   └─→ Git availability
    │       └─→ NOT FOUND → Show install link, stop
    │
    └─→ Execution
        ├─→ Git clone fails
        │   └─→ Catch & Display: "Could not clone repo. Check URL & permissions."
        │
        ├─→ PyDriller timeout
        │   └─→ Catch & Display: "Commit analysis timed out. Try fewer commits."
        │
        ├─→ Radon analysis fails
        │   └─→ Continue with partial data (or skip that file)
        │
        ├─→ LLM API timeout
        │   └─→ Catch & Display: "LLM took too long. Try again or use demo mode."
        │
        ├─→ Rate limit hit
        │   └─→ Catch & Display: "Groq daily limit reached. Use Gemini or wait 30 min."
        │
        └─→ Unknown error
            └─→ Catch & Display: Full exception + suggestion to check logs
```

---

## 6️⃣ Session State Persistence

```
Browser Tab Session
│
├─→ st.session_state.dark_mode
│   └─→ Persists across reruns (user preference)
│
├─→ st.session_state.chat_history
│   └─→ List of {"role": "user|assistant", "content": "..."} dicts
│   └─→ Cleared when starting new analysis
│   └─→ Preserved when chatting
│
├─→ st.session_state.last_analysis
│   └─→ Full analysis_data from previous full_analysis() call
│   └─→ Reused when user only chats (no re-analysis)
│
├─→ st.session_state.last_report
│   └─→ Full report markdown from previous run_crew() call
│   └─→ Displayed in "AI-Generated Report" section
│
└─→ st.session_state.analysis_data
    └─→ Reference copy (same as last_analysis)
    └─→ Used by chatbot for context
```

---

## 7️⃣ Performance Optimization Points

```
PyDriller + Radon (Parallel)
├─→ Threads reduce total time from ~2x to ~1x
├─→ Cache results (1 hour TTL)
│   └─→ Same repo URL within 1 hour → instant result
└─→ Shallow clone (--depth 1)
    └─→ Reduces download time by 80%

LLM Calls (Sequential Agents)
├─→ Parallel agent execution (coming in future)
│   └─→ Could reduce 4 min → 2 min
└─→ Rate limiting awareness
    └─→ Detect & handle quota exceeded

Streamlit Rendering
├─→ Dynamic CSS injection (only once)
├─→ Lazy loading of charts
│   └─→ Only render visible sections initially
└─→ Session state caching
    └─→ Reruns don't re-fetch data if not changed
```

---

## 8️⃣ Deployment Options

```
┌─────────────────────────────────────────────────────┐
│ Option 1: Local Machine Only                        │
│ streamlit run app.py                                │
│ - Simplest                                          │
│ - No cloud cost                                     │
│ - Single-user only                                  │
└─────────────────────────────────────────────────────┘
                         │
        ┌────────────────┼────────────────┐
        │                │                │
        ▼                ▼                ▼
   ┌──────────┐    ┌───────────┐    ┌──────────────┐
   │ Option 2 │    │ Option 3  │    │ Option 4     │
   │Streamlit │    │  Docker + │    │ Full REST    │
   │Cloud     │    │ Cloud VM  │    │ API (FastAPI)│
   │(Free)    │    │(~$5-10/mo)│    │ (Scalable)   │
   └──────────┘    └───────────┘    └──────────────┘
```

---

## ✅ Integration Checklist

```
[ ] Python 3.11+
[ ] Virtual environment created & activated
[ ] requirements.txt installed
[ ] .env file with API key
[ ] Git installed
[ ] check_connection.py passes all tests
[ ] streamlit run app.py starts
[ ] Can paste GitHub URL
[ ] Can click "Analyse Repository"
[ ] Dashboard renders
[ ] Chatbot responds
[ ] Can download PDF
```

---

**For detailed setup, see `QUICKSTART.md`**  
**For architecture deep dive, see `ARCHITECTURE.md`**
