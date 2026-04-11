"""
tools/chatbot.py — Context-Aware Codebase Chatbot
Uses the Groq API directly (fast, cheap) with the full analysis data as context.
Supports streaming responses for a live feel in Streamlit.
"""

import os
import json
from dotenv import load_dotenv

load_dotenv()

# ─────────────────────────────────────────────
# SYSTEM PROMPT BUILDER
# Builds a rich context from analysis data
# ─────────────────────────────────────────────

def _build_system_prompt(analysis_data: dict) -> str:
    summary = analysis_data.get("summary", {})
    files   = analysis_data.get("files", {})
    repo    = analysis_data.get("repo_url", "unknown")

    # Top 10 riskiest files with full details
    top_files = sorted(files.items(), key=lambda x: x[1]["risk_score"], reverse=True)[:10]

    top_file_lines = []
    for filepath, fdata in top_files:
        raw  = fdata.get("raw_inputs", {})
        factors = fdata.get("factors", {})
        radon   = fdata.get("radon", {})
        pd_data = fdata.get("pydriller", {})
        authors = pd_data.get("authors", [])

        top_file_lines.append(f"""
  File: {filepath}
    Risk Score: {fdata['risk_score']}/100 ({fdata['risk_level']})
    Language: {fdata.get('language', 'unknown')}
    Bug Fix Ratio: {raw.get('bug_fix_ratio', 0):.1%} ({raw.get('bug_fix_count',0)}/{raw.get('commit_count',0)} commits)
    Code Churn: {raw.get('churn', 0):,} lines changed
    Cyclomatic Complexity: {raw.get('complexity', '?')} (Rank {radon.get('complexity_rank','?')})
    Maintainability Index: {raw.get('maintainability', '?')} (Rank {radon.get('mi_rank','?')})
    Recent Commits (90d): {raw.get('recent_commits', 0)}
    Unique Authors: {raw.get('author_count', 0)} {('→ ' + ', '.join(authors[:4])) if authors else ''}
    Risk Factors: {json.dumps(factors)}""")

    # Language breakdown
    lang_str = ", ".join(
        f"{lang}: {count} files"
        for lang, count in sorted(
            summary.get("language_breakdown", {}).items(),
            key=lambda x: x[1], reverse=True
        )
    )

    system = f"""You are an expert software engineering assistant specialising in code risk analysis, technical debt, and refactoring strategy.

You have just analysed the following GitHub repository and have complete data about it.

REPOSITORY: {repo}

RISK SUMMARY:
  Total Files: {summary.get('total_files', 0)}
  Critical:    {summary.get('critical', 0)} files
  High:        {summary.get('high', 0)} files
  Medium:      {summary.get('medium', 0)} files
  Low:         {summary.get('low', 0)} files
  Avg Risk:    {summary.get('avg_risk_score', 0)}/100
  Languages:   {lang_str or 'Not detected'}

TOP {len(top_file_lines)} RISKIEST FILES (full details):
{''.join(top_file_lines)}

YOUR ROLE:
- Answer engineering questions about this specific repository using the data above
- Give precise, actionable advice — not generic tips
- When asked about a file, reference its actual metrics
- When asked for fix steps, provide concrete, file-specific refactoring actions
- When asked for effort estimates, give realistic engineering estimates (hours/days)
- When asked about patterns, reason from the data
- You can discuss: risk causes, refactoring plans, testing strategy, team ownership, sprint planning, and prioritisation

RULES:
- Always reference specific numbers from the data
- Never say "I don't have enough information" when the data is above
- If asked about a file not in the top 10, note that it likely has lower risk
- Keep responses concise but complete — use bullet points and code blocks where helpful
- If asked to write code, write it specifically for the files in this repo"""

    return system


# ─────────────────────────────────────────────
# CHAT FUNCTION — returns a response string
# ─────────────────────────────────────────────

def chat_with_codebase(
    user_message: str,
    analysis_data: dict,
    conversation_history: list,
    model: str = None,
) -> str:
    """
    Sends a message to the AI with full analysis context.

    Args:
        user_message:         The user's question
        analysis_data:        Output from full_analysis()
        conversation_history: List of {"role": "user"|"assistant", "content": str}
        model:                Override the default model

    Returns:
        Assistant reply as a string
    """
    # Try Groq first, then Gemini as fallback
    groq_key   = os.getenv("GROQ_API_KEY")
    gemini_key = os.getenv("GEMINI_API_KEY")

    system_prompt = _build_system_prompt(analysis_data)

    # Build messages list
    messages = [{"role": "system", "content": system_prompt}]
    # Add conversation history (last 10 turns to stay within context limits)
    for turn in conversation_history[-10:]:
        messages.append(turn)
    messages.append({"role": "user", "content": user_message})

    # ── Try Groq ──
    if groq_key and not model:
        try:
            from groq import Groq
            client = Groq(api_key=groq_key)
            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=messages,
                max_tokens=1500,
                temperature=0.4,
            )
            return response.choices[0].message.content

        except Exception as e:
            err = str(e).lower()
            if "rate" in err or "quota" in err or "limit" in err:
                # Fall through to Gemini
                pass
            else:
                return f"⚠️ Chat error (Groq): {e}"

    # ── Fallback: Gemini ──
    if gemini_key:
        try:
            import google.generativeai as genai
            genai.configure(api_key=gemini_key)
            gmodel = genai.GenerativeModel(
                model_name="gemini-1.5-flash",
                system_instruction=system_prompt,
            )
            # Build history for Gemini format
            hist = []
            for turn in conversation_history[-8:]:
                hist.append({
                    "role": "user" if turn["role"] == "user" else "model",
                    "parts": [turn["content"]],
                })
            chat = gmodel.start_chat(history=hist)
            resp = chat.send_message(user_message)
            return resp.text

        except Exception as e:
            return f"⚠️ Chat error (Gemini): {e}"

    return "⚠️ No API key found. Add GROQ_API_KEY or GEMINI_API_KEY to your .env file."


# ─────────────────────────────────────────────
# QUICK-FIX GENERATOR
# Generates targeted refactoring code for a specific file
# ─────────────────────────────────────────────

def generate_fix_plan(filepath: str, file_data: dict, api_key_groq: str = None, api_key_gemini: str = None) -> str:
    """
    Generates a specific, actionable fix plan for a high-risk file.
    Returns a Markdown string with diagnosis + refactoring steps + code examples.
    """
    groq_key   = api_key_groq   or os.getenv("GROQ_API_KEY")
    gemini_key = api_key_gemini or os.getenv("GEMINI_API_KEY")

    raw     = file_data.get("raw_inputs", {})
    factors = file_data.get("factors", {})
    radon   = file_data.get("radon", {})
    pd_data = file_data.get("pydriller", {})
    lang    = file_data.get("language", "unknown")

    prompt = f"""You are a senior software engineer. Generate a specific refactoring plan for this file:

FILE: {filepath}
LANGUAGE: {lang}
RISK SCORE: {file_data.get('risk_score', 0)}/100 ({file_data.get('risk_level', 'UNKNOWN')})

METRICS:
- Bug Fix Ratio: {raw.get('bug_fix_ratio', 0):.1%} of commits are bug fixes
- Code Churn: {raw.get('churn', 0):,} lines changed total
- Cyclomatic Complexity: {raw.get('complexity', '?')} (Rank {radon.get('complexity_rank','?')}) — A=simple, F=untestable
- Maintainability Index: {raw.get('maintainability', '?')} (Rank {radon.get('mi_rank','?')}) — A=easy, C=hard
- Recent Commits (90 days): {raw.get('recent_commits', 0)}
- Unique Authors: {raw.get('author_count', 0)}
- Risk Factors: {json.dumps(factors)}

Generate:
1. **Root Cause Diagnosis** — What does this combination of metrics tell us about the file's problems? (2-3 sentences, specific)

2. **Immediate Fixes** (do this sprint) — 3-4 concrete refactoring actions specific to this file's metrics. Include example code structure where helpful.

3. **Structural Refactoring** (next sprint) — 2-3 architectural improvements.

4. **Testing Strategy** — What tests to add given the bug-fix ratio?

5. **Effort Estimate** — Realistic engineering hours for each step.

Be specific to this file's actual metrics. Do not give generic advice."""

    messages = [{"role": "user", "content": prompt}]

    # Try Groq
    if groq_key:
        try:
            from groq import Groq
            client = Groq(api_key=groq_key)
            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=messages,
                max_tokens=1200,
                temperature=0.3,
            )
            return response.choices[0].message.content
        except Exception:
            pass

    # Fallback: Gemini
    if gemini_key:
        try:
            import google.generativeai as genai
            genai.configure(api_key=gemini_key)
            model = genai.GenerativeModel("gemini-1.5-flash")
            resp  = model.generate_content(prompt)
            return resp.text
        except Exception as e:
            return f"⚠️ Fix plan error: {e}"

    return "⚠️ No API key configured."


# ─────────────────────────────────────────────
# SUGGESTED QUESTIONS for each risk level
# ─────────────────────────────────────────────

SUGGESTED_QUESTIONS = {
    "CRITICAL": [
        "Why is this file CRITICAL and what's the fastest way to reduce its risk?",
        "Write me a refactoring plan I can take to my team today",
        "What tests should I write to prevent more bugs in this file?",
        "Estimate the engineering effort to reduce this file's risk score below 50",
    ],
    "HIGH": [
        "What patterns explain the HIGH risk across these files?",
        "Which HIGH risk file should I tackle first and why?",
        "How do I reduce code churn in this codebase?",
        "Give me a 2-week sprint plan to address the HIGH risk files",
    ],
    "GENERAL": [
        "What are the top 3 things I should fix this week?",
        "Which developer owns the most risk in this codebase?",
        "Is this codebase getting riskier over time?",
        "What's the estimated total engineering effort to reduce all CRITICAL files below 50?",
        "Which files have bus-factor risk (single author)?",
    ],
}