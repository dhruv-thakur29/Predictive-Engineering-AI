"""
agents/crew.py  —  Improved CrewAI Agent Pipeline
Changes from v1:
  - Sharper, more specific agent prompts → better AI output quality
  - Report Writer now enforces strict Markdown section structure
  - Added "Hotspot Detector" analysis layer in Risk Analyst task
  - Code Reviewer explicitly asked for code-smell patterns by metric profile
  - Handles both Groq and Gemini via env var MODEL_PROVIDER
  - run_crew() returns the clean report string + saves to reports/
"""

import os
from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process

load_dotenv()

# ─────────────────────────────────────────────────────────────────
# LLM — auto-selects Groq (fast) or Gemini based on .env
# ─────────────────────────────────────────────────────────────────

def get_llm() -> str:
    """
    Returns the LiteLLM model string for CrewAI.
    Prefers GROQ_API_KEY; falls back to GEMINI_API_KEY.
    Set MODEL_OVERRIDE in .env to force a specific model string.
    """
    load_dotenv(override=True)

    override = os.getenv("MODEL_OVERRIDE")
    if override:
        return override

    groq_key = os.getenv("GROQ_API_KEY")
    if groq_key:
        os.environ["GROQ_API_KEY"] = groq_key
        return "groq/llama-3.3-70b-versatile"

    gemini_key = os.getenv("GEMINI_API_KEY")
    if gemini_key:
        os.environ["GEMINI_API_KEY"] = gemini_key
        return "gemini/gemini-1.5-flash"

    raise ValueError(
        "No API key found. Add GROQ_API_KEY or GEMINI_API_KEY to your .env file."
    )


# ─────────────────────────────────────────────────────────────────
# AGENT DEFINITIONS
# ─────────────────────────────────────────────────────────────────

def build_risk_analyst(llm: str) -> Agent:
    return Agent(
        role="Senior Software Risk Analyst",
        goal=(
            "Analyse per-file risk scores from a GitHub repository and produce "
            "a precise, data-driven risk assessment. Identify the 3 most dangerous "
            "files with clear reasoning tied directly to the metrics. Find cross-file "
            "patterns. Quantify overall repo health. Flag files likely to cause "
            "production incidents in the next 30 days."
        ),
        backstory=(
            "You are a veteran software engineer with 15+ years in code auditing, "
            "technical debt remediation, and production incident post-mortems. "
            "You have personally led risk reviews for Fortune 500 engineering teams. "
            "You always reason from numbers — never vague generalisations. When a file "
            "has a bug_fix_ratio of 0.85 you say 'this file has been patched 85% of "
            "the time it was touched, indicating persistent instability' — not just "
            "'this file has bugs'. You cite specific numbers in every finding."
        ),
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )


def build_code_reviewer(llm: str) -> Agent:
    return Agent(
        role="Principal Code Quality Reviewer",
        goal=(
            "For each of the top 3 risk files, diagnose the internal code quality "
            "problems implied by their metric profile. Describe the specific types of "
            "code smells most likely present. Give 3 concrete, actionable refactoring "
            "recommendations per file. Estimate effort in developer-hours."
        ),
        backstory=(
            "You are a principal engineer who has reviewed 10,000+ pull requests. "
            "You read metrics like a doctor reads lab results. You know that:\n"
            "- High CC + low MI = deeply nested, untestable functions that need decomposition\n"
            "- High churn + many authors = unclear ownership, likely inconsistent error handling\n"
            "- High bug-fix ratio + recent velocity = a leaky abstraction being patched repeatedly\n"
            "- Solo author + high churn = bus-factor risk, no review culture\n"
            "You give surgical, specific recommendations. You never say 'improve code quality' — "
            "you say 'extract the 3 conditional branches in process_request() into a "
            "strategy pattern' or 'add type annotations and a unit test for each branching path'."
        ),
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )


def build_report_writer(llm: str) -> Agent:
    return Agent(
        role="Engineering Report Writer",
        goal=(
            "Synthesise the Risk Analyst's findings and the Code Reviewer's technical "
            "notes into a polished, structured engineering risk report in Markdown. "
            "The report must be readable by engineering managers AND senior developers. "
            "Every recommendation must be specific and prioritised."
        ),
        backstory=(
            "You are a staff engineer turned technical writer with 10 years of experience "
            "writing post-mortems, architecture reviews, and risk assessments that actually "
            "get acted on. You know how to make data tell a story. You write sharp executive "
            "summaries in 2–3 sentences, use tables for structured data, and always end with "
            "a prioritised action plan. You write exclusively in clean Markdown — no HTML, "
            "no code fences around prose, tables properly formatted."
        ),
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )


# ─────────────────────────────────────────────────────────────────
# CONTEXT BUILDER — converts analysis_data to rich prompt context
# ─────────────────────────────────────────────────────────────────

def _build_context(analysis_data: dict) -> tuple[str, str]:
    """Returns (summary_context, file_context) as formatted strings."""

    repo_url  = analysis_data.get("repo_url", "unknown")
    summary   = analysis_data.get("summary", {})
    top_files = summary.get("top_risk_files", [])[:5]

    summary_context = f"""
Repository    : {repo_url}
Total Files   : {summary.get('total_files', 0)}
Avg Risk Score: {summary.get('avg_risk_score', 0)} / 100
Risk Breakdown:
  CRITICAL : {summary.get('critical', 0)} files
  HIGH     : {summary.get('high', 0)} files
  MEDIUM   : {summary.get('medium', 0)} files
  LOW      : {summary.get('low', 0)} files
""".strip()

    file_details = []
    for entry in top_files:
        filepath  = entry["file"]
        file_data = analysis_data["files"].get(filepath, {})
        raw       = file_data.get("raw_inputs", {})
        factors   = file_data.get("factors", {})
        radon     = file_data.get("radon", {})

        # Humanise factor scores as percentages
        factor_str = " | ".join(
            f"{k}: {round(v * 100)}%" for k, v in factors.items()
        )

        file_details.append(f"""
File: {filepath}
  Risk Score       : {entry['risk_score']} / 100  →  {entry['risk_level']}
  Bug Fix Ratio    : {round(raw.get('bug_fix_ratio', 0) * 100)}%  ({raw.get('bug_fix_count', 0)} of {raw.get('commit_count', 0)} commits)
  Code Churn       : {raw.get('churn', 0):,} lines changed total
  Last Modified    : {raw.get('last_modified', 'unknown')}
  Cyclomatic Complexity : {raw.get('complexity', 0)} (Radon rank {radon.get('complexity_rank', '?')})
  Maintainability Index : {raw.get('maintainability', 0)} (rank {radon.get('mi_rank', '?')}) [scale 0–100, higher = better]
  Unique Authors   : {raw.get('author_count', 0)}
  Factor Breakdown : {factor_str}
""".strip())

    return summary_context, "\n\n".join(file_details)


# ─────────────────────────────────────────────────────────────────
# TASK DEFINITIONS
# ─────────────────────────────────────────────────────────────────

def build_tasks(risk_analyst, code_reviewer, report_writer,
                analysis_data: dict) -> list:

    summary_ctx, file_ctx = _build_context(analysis_data)
    repo_name = analysis_data.get("repo_url", "").split("/")[-1] or "Repository"

    # ── Task 1: Risk Analysis ──────────────────────────────────
    task_risk = Task(
        description=f"""
You have received the results of an automated risk analysis pipeline.

REPOSITORY SUMMARY:
{summary_ctx}

TOP 5 HIGHEST RISK FILES:
{file_ctx}

YOUR ANALYSIS TASKS:
1. TOP 3 RISKY FILES: For each, explain WHY it scored high using the exact numbers.
   Do not summarise — diagnose. Example of the level of detail required:
   "app.py scored 74.2 because 85% of its 120 commits were bug fixes, it has
    4,600 lines of churn, and a cyclomatic complexity of 19.5 (Rank D) — indicating
    a deeply branched, frequently-broken core module."

2. CROSS-FILE PATTERNS: Are there systemic issues? (e.g. all high-risk files have
   many authors AND high churn — suggesting poor ownership). List 2–3 patterns.

3. REPO HEALTH VERDICT: Given the risk distribution, rate the repo:
   STABLE / AT RISK / CRITICAL and justify in 2 sentences.

4. PRODUCTION INCIDENT PREDICTION: Which 1–2 files are most likely to cause a
   production incident in the next 30 days? Why? What would the incident look like?

Be precise. Every claim must cite a specific number from the data above.
""",
        expected_output=(
            "Structured risk analysis with: (1) diagnosis of top 3 files with cited metrics, "
            "(2) 2–3 cross-file patterns, (3) repo health verdict with justification, "
            "(4) 1–2 production incident predictions with scenario descriptions."
        ),
        agent=risk_analyst,
    )

    # ── Task 2: Code Review ────────────────────────────────────
    task_review = Task(
        description=f"""
The Risk Analyst has identified the following high-risk files.

TOP 5 HIGHEST RISK FILES:
{file_ctx}

YOUR CODE REVIEW TASKS:
For each of the top 3 files, provide:

A) METRIC-DRIVEN DIAGNOSIS
   Map the metrics to specific code quality problems. Use this reasoning framework:
   - High CC (>15) + Low MI (<20): deeply nested conditionals, long functions, poor abstraction
   - High bug_fix_ratio (>0.6): recurring failure in the same logic — leaky abstraction or off-by-one patterns
   - High churn + many authors: inconsistent patterns, likely multiple conflicting approaches to same problem
   - Recent velocity + high complexity: actively-edited complex code = highest accident risk
   - Solo author + high churn: bus factor risk, no second pair of eyes on critical code

B) LIKELY BUG TYPES (be specific)
   E.g.: "Race condition in async handlers", "Unhandled edge cases in input validation",
   "Silent failures due to bare except clauses" — not generic "bugs may exist"

C) REFACTORING RECOMMENDATIONS (3 per file, numbered)
   Format: [Priority HIGH/MED/LOW] Action | Effort: X hours
   Be specific: "Extract the request validation logic into a dedicated Validator class (est. 4h)"
   NOT: "Improve code structure"

D) RISK REDUCTION ESTIMATE
   If recommendations are implemented, estimate the new risk score (approximate).
""",
        expected_output=(
            "Detailed code review for top 3 files: metric-driven diagnosis, specific likely bug types, "
            "3 numbered refactoring recommendations with effort estimates, and projected risk score "
            "after remediation."
        ),
        agent=code_reviewer,
        context=[task_risk],
    )

    # ── Task 3: Final Report ───────────────────────────────────
    task_report = Task(
        description=f"""
You have the Risk Analyst's findings and the Code Reviewer's detailed notes.
Write a complete, professional engineering risk report in Markdown.

REPO: {repo_name}

REQUIRED SECTIONS (use these exact headings):

# Engineering Risk Report — {repo_name}

## Executive Summary
EXACTLY 3 sentences: current state, biggest risk, single most important action.
Do not exceed 3 sentences. Make every word count.

## Repository Health Overview
A markdown table with these columns:
| Metric | Value |
Include: Total Files, CRITICAL Files, HIGH Files, MEDIUM Files, LOW Files,
Average Risk Score, Overall Health (STABLE / AT RISK / CRITICAL)

## Top Risk Files
Ranked markdown table:
| Rank | File | Risk Score | Level | Primary Risk Driver |
List top 5 files. Primary Risk Driver = the single highest-weighted factor.

## Detailed Findings

### 1. [filename] — [RISK LEVEL]
**Risk Profile:** One sentence summary.
**Root Cause:** Why is it this risky? Cite 2–3 specific metrics.
**Recommended Actions:**
1. [HIGH] Action description — Est. X hours
2. [MED] Action description — Est. X hours
3. [LOW] Action description — Est. X hours
**Projected Risk After Remediation:** XX/100

(Repeat for files #2 and #3)

## Systemic Patterns
List 2–4 systemic patterns identified across the codebase.
Each pattern: **Pattern Name** — explanation + which files exhibit it.

## Prioritised Action Plan
| Priority | Action | Files Affected | Est. Effort | Expected Impact |
List 5 actions. Sort by priority (P1 = highest).

## Risk Trajectory
One paragraph: What happens in 3 months if nothing changes?
What does the codebase look like if the action plan IS implemented?

---
*Report generated by Predictive Engineering Intelligence*
*Analysis covers commit history, cyclomatic complexity, and maintainability metrics*

FORMATTING RULES:
- Use markdown tables for all structured data — properly aligned with | pipes |
- Bold **key terms** on first use
- No HTML tags
- No code fences around prose
- All numbers from the analysis must match the input data exactly
""",
        expected_output=(
            "A complete, well-formatted Markdown engineering risk report with all required sections: "
            "3-sentence executive summary, health overview table, top 5 risk files table, "
            "detailed findings for top 3 files with action items, systemic patterns, "
            "prioritised action plan table, and risk trajectory paragraph."
        ),
        agent=report_writer,
        context=[task_risk, task_review],
    )

    return [task_risk, task_review, task_report]


# ─────────────────────────────────────────────────────────────────
# CREW RUNNER
# ─────────────────────────────────────────────────────────────────

def run_crew(analysis_data: dict) -> str:
    """
    Runs the 3-agent pipeline on analysis_data.
    Returns the final Markdown report as a string.
    Also saves to reports/latest_report.md automatically.
    """
    print("\n[Crew] Initialising agents...")
    llm = get_llm()
    print(f"[Crew] Using model: {llm}")

    risk_analyst  = build_risk_analyst(llm)
    code_reviewer = build_code_reviewer(llm)
    report_writer = build_report_writer(llm)

    tasks = build_tasks(risk_analyst, code_reviewer, report_writer, analysis_data)

    crew = Crew(
        agents=[risk_analyst, code_reviewer, report_writer],
        tasks=tasks,
        process=Process.sequential,
        verbose=True,
    )

    print("[Crew] Starting sequential pipeline...\n")
    result = crew.kickoff()
    report = str(result)

    # Auto-save
    os.makedirs("reports", exist_ok=True)
    with open("reports/latest_report.md", "w", encoding="utf-8") as f:
        f.write(report)
    print("\n[Crew] Report saved to reports/latest_report.md")

    return report


# ─────────────────────────────────────────────────────────────────
# MOCK TEST DATA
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


if __name__ == "__main__":
    report = run_crew(MOCK_DATA)
    print("\n" + "=" * 60)
    print("FINAL REPORT")
    print("=" * 60)
    print(report)