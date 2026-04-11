# 🏗️ Predictive Engineering Intelligence — Setup & Connection Guide

This guide explains how to connect the **Frontend (Streamlit)** with the **Backend (Risk Engine & AI Agents)**.

## 📁 Project Structure Overview

```
PredictiveEngineering/
│
├── app.py                      ← FRONTEND (Streamlit UI)
├── requirements.txt            ← DEPENDENCIES (Install these first)
├── .env                        ← CONFIG (API Keys)
│
├── tools/                      ← BACKEND MODULES
│   ├── risk_engine.py          - Analysis Orchestrator
│   ├── pydriller_tool.py       - Git Commit Mining
│   ├── radon_tool.py           - Code Quality Analysis
│   └── chatbot.py              - AI Chat & Fix Plans
│
└── agents/                     ← AI AGENT PIPELINE
    └── crew.py                 - CrewAI Orchestration
```

---

## 🛠️ Step 1: Install Dependencies

Open your terminal in the project root and run:

```bash
pip install -r requirements.txt
```

---

## 🔑 Step 2: Configure API Keys

Create a `.env` file in the project root and add your keys:

```env
# Pick one or both
GROQ_API_KEY=your_groq_key_here
GEMINI_API_KEY=your_gemini_key_here

# Optional: For private repos
GITHUB_TOKEN=your_github_token_here
```

---

## 📊 How They Connect

### 1. Analysis Pipeline (Backend)
When you click **"Analyse Repository"** in the sidebar, `app.py` calls `full_analysis()` from `tools/risk_engine.py`. This part clones the repo and runs Git mining and code analysis in parallel.

### 2. AI Agents (Backend)
Once the raw data is ready, `app.py` calls `run_crew()` from `agents/crew.py`. This triggers 3 AI agents (Risk Analyst, Code Reviewer, Report Writer) to generate the engineering report.

### 3. Dashboard (Frontend)
The results (a dictionary of scores and a markdown report) are then passed back to `app.py`, which uses **Streamlit**, **Plotly**, and **Pandas** to render the charts and metrics.

---

## 🚀 Step 3: Start the Application

Once your `.env` is set up and dependencies are installed, run:

```bash
streamlit run app.py
```

---

## ✅ Connectivity Checklist

- [ ] `pip install -r requirements.txt` succeeded.
- [ ] `.env` file exists with at least one valid API key.
- [ ] Git is installed on your system.
- [ ] You have an active internet connection (to clone public repos and call AI APIs).
