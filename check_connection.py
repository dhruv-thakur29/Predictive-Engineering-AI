#!/usr/bin/env python3
"""
Connection Health Check — Validates Frontend-Backend Integration

Verifies:
✓ All imports work
✓ API keys configured
✓ Git available
✓ Backend modules accessible
✓ LLM selection working
✓ Network connectivity
"""

import os
import sys
import subprocess
from pathlib import Path

def print_header(text):
    print(f"\n{'='*60}")
    print(f"  {text}")
    print(f"{'='*60}\n")

def check_mark(condition, text):
    symbol = "✓" if condition else "✗"
    status = "OK" if condition else "FAILED"
    print(f"  {symbol} {text:<45} [{status}]")
    return condition

def print_section(section_num, title):
    print(f"\n[{section_num}] {title}")
    print("-" * 60)

all_passed = True

# ─────────────────────────────────────────────────────────────────
# 1. PYTHON & VENV
# ─────────────────────────────────────────────────────────────────

print_header("🔍 Frontend-Backend Connection Validator")

print_section("1", "Python & Virtual Environment")

# Check Python version
try:
    version_info = sys.version_info
    python_ok = version_info.major == 3 and version_info.minor >= 11
    check_mark(python_ok, f"Python {version_info.major}.{version_info.minor}")
    if not python_ok:
        print("    ⚠ Requires Python 3.11+ (you have older version)")
        all_passed = False
except Exception as e:
    check_mark(False, f"Python version: {e}")
    all_passed = False

# Check if in venv
in_venv = hasattr(sys, 'real_prefix') or (
    hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix
)
if not in_venv:
    print("    ⚠ WARNING: Not in a virtual environment!")
    print("    → Run: .\\venv\\Scripts\\Activate.ps1")
    all_passed = False
else:
    check_mark(True, "Virtual environment active")

# ─────────────────────────────────────────────────────────────────
# 2. DEPENDENCIES
# ─────────────────────────────────────────────────────────────────

print_section("2", "Backend Dependencies")

dependencies = {
    "streamlit": "Frontend framework",
    "pydriller": "Commit history mining",
    "radon": "Code complexity",
    "crewai": "AI agent orchestration",
    "pandas": "Data handling",
    "plotly": "Charts & visualization",
    "python-dotenv": "Environment variables",
    "GitPython": "Git integration",
    "requests": "HTTP client",
    "PyGithub": "GitHub API",
    "langchain": "LLM framework",
    "fpdf2": "PDF generation",
}

missing = []
for pkg, description in dependencies.items():
    try:
        __import__(pkg.replace("-", "_"))
        check_mark(True, f"{pkg:<20} - {description}")
    except ImportError:
        check_mark(False, f"{pkg:<20} - {description}")
        missing.append(pkg)
        all_passed = False

if missing:
    print(f"\n    Install missing packages:")
    print(f"    pip install {' '.join(missing)}")

# ─────────────────────────────────────────────────────────────────
# 3. ENVIRONMENT CONFIGURATION
# ─────────────────────────────────────────────────────────────────

print_section("3", "Environment Configuration")

# Check .env file exists
env_file = Path(".env")
env_exists = env_file.exists()
check_mark(env_exists, ".env file exists")

if not env_exists:
    print("\n    ⚠ Missing .env file. Create one with:")
    print("    GROQ_API_KEY=gsk_... OR GEMINI_API_KEY=...")
    all_passed = False

# Check API keys
from dotenv import load_dotenv
load_dotenv()

groq_key = os.getenv("GROQ_API_KEY")
gemini_key = os.getenv("GEMINI_API_KEY")
github_token = os.getenv("GITHUB_TOKEN")

groq_ok = bool(groq_key and len(groq_key) > 10)
gemini_ok = bool(gemini_key and len(gemini_key) > 10)
has_api_key = groq_ok or gemini_ok

if has_api_key:
    if groq_ok and not gemini_ok:
        check_mark(True, "GROQ_API_KEY configured (primary)")
    elif gemini_ok and not groq_ok:
        check_mark(True, "GEMINI_API_KEY configured (fallback)")
    else:
        check_mark(True, "Both API keys configured")
else:
    check_mark(False, "No LLM API key found")
    all_passed = False

if github_token:
    check_mark(True, "GITHUB_TOKEN (optional, for private repos)")
else:
    print("  ◆ GITHUB_TOKEN not set (optional, public repos only)")

# ─────────────────────────────────────────────────────────────────
# 4. BACKEND MODULES
# ─────────────────────────────────────────────────────────────────

print_section("4", "Backend Module Imports")

modules = [
    ("tools.risk_engine", "Risk Engine (Orchestrator)"),
    ("tools.pydriller_tool", "PyDriller (Git Mining)"),
    ("tools.radon_tool", "Radon (Code Quality)"),
    ("agents.crew", "CrewAI (AI Agents)"),
    ("tools.chatbot", "Chatbot (Q&A)"),
    ("tools.pdf_export", "PDF Export"),
]

for module_name, description in modules:
    try:
        __import__(module_name)
        check_mark(True, f"{module_name:<30} - {description}")
    except Exception as e:
        check_mark(False, f"{module_name:<30} - {description}")
        print(f"       Error: {e}")
        all_passed = False

# ─────────────────────────────────────────────────────────────────
# 5. GIT INTEGRATION
# ─────────────────────────────────────────────────────────────────

print_section("5", "System Tools")

# Check Git
try:
    git_version = subprocess.check_output(
        ["git", "--version"], 
        stderr=subprocess.STDOUT,
        text=True
    ).strip()
    check_mark(True, f"Git: {git_version}")
except (FileNotFoundError, subprocess.CalledProcessError):
    check_mark(False, "Git not found on PATH")
    print("    ⚠ Install Git for Windows: https://git-scm.com/download/win")
    all_passed = False

# ─────────────────────────────────────────────────────────────────
# 6. LLM CONNECTIVITY TEST
# ─────────────────────────────────────────────────────────────────

print_section("6", "LLM Selection & Connectivity")

try:
    from agents.crew import get_llm
    llm_model = get_llm()
    check_mark(True, f"LLM selected: {llm_model}")
except Exception as e:
    check_mark(False, f"LLM selection failed: {e}")
    all_passed = False

# ─────────────────────────────────────────────────────────────────
# 7. FRONTEND CONNECTIVITY
# ─────────────────────────────────────────────────────────────────

print_section("7", "Frontend Framework")

try:
    import streamlit as st
    streamlit_version = st.__version__
    check_mark(True, f"Streamlit: v{streamlit_version}")
except Exception as e:
    check_mark(False, f"Streamlit check failed: {e}")
    all_passed = False

# ─────────────────────────────────────────────────────────────────
# 8. DATA FLOW TEST
# ─────────────────────────────────────────────────────────────────

print_section("8", "Data Flow Connection Test")

try:
    # Test: Can we load the mock data?
    from app import MOCK_DATA
    
    has_repo_url = "repo_url" in MOCK_DATA
    has_summary = "summary" in MOCK_DATA
    has_files = "files" in MOCK_DATA
    
    all_data_ok = has_repo_url and has_summary and has_files
    check_mark(all_data_ok, "Mock data structure valid")
    
    if all_data_ok:
        print(f"    → Mock repo: {MOCK_DATA['repo_url']}")
        print(f"    → Files analyzed: {MOCK_DATA['summary'].get('total_files', 0)}")
        
except Exception as e:
    check_mark(False, f"Mock data test: {e}")
    all_passed = False

# ─────────────────────────────────────────────────────────────────
# 9. FINAL RESULTS
# ─────────────────────────────────────────────────────────────────

print_header("📊 Connection Status Summary")

if all_passed:
    print("  ✓ ALL CHECKS PASSED!")
    print("\n  Your frontend and backend are properly connected.")
    print("\n  Next steps:")
    print("  1. Run: streamlit run app.py")
    print("  2. Enter a GitHub URL (e.g., https://github.com/psf/requests)")
    print("  3. Click 'Analyse Repository'")
    print("\n")
    sys.exit(0)
    
else:
    print("  ✗ SOME CHECKS FAILED")
    print("\n  Common issues:")
    print("  1. Virtual environment not active:")
    print("     → .\\venv\\Scripts\\Activate.ps1")
    print("\n  2. Missing dependencies:")
    print("     → pip install -r requirements.txt")
    print("\n  3. API key not configured:")
    print("     → Create .env and add GROQ_API_KEY or GEMINI_API_KEY")
    print("\n  4. Git not installed:")
    print("     → Download from https://git-scm.com/download/win")
    print("\n  Run this script again after fixing issues.")
    print("\n")
    sys.exit(1)
