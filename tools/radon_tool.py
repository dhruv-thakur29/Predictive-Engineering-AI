import os
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from dotenv import load_dotenv

load_dotenv()

# ─────────────────────────────────────────────
# CONTROL FLOW KEYWORDS — used for non-Python
# complexity estimation
# ─────────────────────────────────────────────
COMPLEXITY_KEYWORDS = re.compile(
    r'\b(if|else|elif|for|while|switch|case|catch|except|finally|'
    r'try|do|goto|break|continue|return|throw|raise|yield)\b'
    r'|&&|\|\||\?\s*\w'
)

SKIP_DIRS = {
    "__pycache__", "venv", ".venv", "node_modules",
    "dist", "build", ".git", ".tox", "migrations",
    "test", "tests", "spec", "specs",
}


# ─────────────────────────────────────────────
# PYTHON ANALYSIS — uses Radon
# ─────────────────────────────────────────────

def _analyze_python(file_path: str, source: str) -> dict:
    try:
        from radon.complexity import cc_visit, cc_rank
        from radon.metrics import mi_visit
        from radon.raw import analyze
    except ImportError:
        return _analyze_generic(file_path, source)

    result = {
        "file": file_path,
        "language": "python",
        "complexity_score": 1.0,
        "complexity_rank": "A",
        "maintainability": 100.0,
        "mi_rank": "A",
        "loc": 0,
        "sloc": 0,
        "comments": 0,
        "comment_ratio": 0.0,
        "functions": [],
        "error": None,
    }

    if not source.strip():
        result["error"] = "empty"
        return result

    # Cyclomatic Complexity
    try:
        cc_results = cc_visit(source)
        if cc_results:
            scores = [b.complexity for b in cc_results]
            avg = sum(scores) / len(scores)
            result["complexity_score"] = round(avg, 2)
            result["complexity_rank"] = cc_rank(avg)
            result["functions"] = [
                {"name": b.name, "complexity": b.complexity, "rank": cc_rank(b.complexity)}
                for b in cc_results
            ]
        else:
            result["complexity_score"] = 1.0
    except SyntaxError as e:
        result["error"] = f"SyntaxError: {e}"
        return result

    # Maintainability Index
    try:
        mi = mi_visit(source, multi=True)
        result["maintainability"] = round(mi, 2)
        result["mi_rank"] = "A" if mi >= 20 else ("B" if mi >= 10 else "C")
    except Exception:
        result["maintainability"] = 50.0
        result["mi_rank"] = "B"

    # Raw Metrics
    try:
        raw = analyze(source)
        result["loc"] = raw.loc
        result["sloc"] = raw.sloc
        result["comments"] = raw.comments
        result["comment_ratio"] = round(raw.comments / raw.loc, 3) if raw.loc > 0 else 0.0
    except Exception:
        pass

    return result


# ─────────────────────────────────────────────
# GENERIC ANALYSIS — all other languages
# Heuristic: count control-flow keywords
# ─────────────────────────────────────────────

def _analyze_generic(file_path: str, source: str) -> dict:
    lines = source.splitlines()
    loc = len(lines)
    sloc = sum(1 for l in lines if l.strip() and not l.strip().startswith(("#", "//", "/*", "*")))
    comments = loc - sloc

    # Count control-flow hits as a proxy for cyclomatic complexity
    hits = len(COMPLEXITY_KEYWORDS.findall(source))
    # Normalize: treat 1 hit = ~1 CC unit, with a floor of 1
    estimated_cc = max(1.0, round(hits / max(sloc, 1) * 10, 2))

    # Rough maintainability estimate: fewer hits + more comments = better
    comment_ratio = comments / loc if loc > 0 else 0
    estimated_mi = max(0, min(100, 100 - estimated_cc * 2 + comment_ratio * 20))

    rank_map = [(5, "A"), (10, "B"), (15, "C"), (20, "D"), (25, "E")]
    cc_rank = "F"
    for threshold, grade in rank_map:
        if estimated_cc <= threshold:
            cc_rank = grade
            break

    return {
        "file": file_path,
        "language": "generic",
        "complexity_score": estimated_cc,
        "complexity_rank": cc_rank,
        "maintainability": round(estimated_mi, 2),
        "mi_rank": "A" if estimated_mi >= 20 else ("B" if estimated_mi >= 10 else "C"),
        "loc": loc,
        "sloc": sloc,
        "comments": comments,
        "comment_ratio": round(comment_ratio, 3),
        "functions": [],
        "error": None,
    }


# ─────────────────────────────────────────────
# FILE DISPATCHER
# ─────────────────────────────────────────────

def analyze_code_quality(file_path: str, source: str) -> dict:
    if file_path.endswith(".py"):
        return _analyze_python(file_path, source)
    return _analyze_generic(file_path, source)


# ─────────────────────────────────────────────
# REPO WALKER — parallel with ThreadPoolExecutor
# ─────────────────────────────────────────────

def _process_file(abs_path: str, rel_path: str) -> tuple:
    try:
        with open(abs_path, "r", encoding="utf-8", errors="ignore") as f:
            source = f.read()
        return rel_path, analyze_code_quality(rel_path, source)
    except Exception as e:
        return rel_path, {"error": str(e)}


def analyze_repo_quality(repo_local_path: str, max_workers: int = 8) -> dict:
    """
    Walks a locally cloned repo and runs analysis on every tracked file.
    Uses ThreadPoolExecutor for parallel processing.
    """
    print(f"[Radon] Scanning {repo_local_path}...")

    # Gather all files first
    file_pairs = []
    for root, dirs, files in os.walk(repo_local_path):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
        for filename in files:
            ext = os.path.splitext(filename)[1].lower()
            if ext not in {
                ".py", ".js", ".jsx", ".ts", ".tsx", ".java", ".kt",
                ".go", ".rs", ".rb", ".php", ".cs", ".cpp", ".c",
                ".swift", ".vue", ".svelte", ".scala", ".dart",
            }:
                continue
            abs_path = os.path.join(root, filename)
            rel_path = os.path.relpath(abs_path, repo_local_path).replace("\\", "/")
            file_pairs.append((abs_path, rel_path))

    print(f"[Radon] Found {len(file_pairs)} files to analyse...")

    results = {}
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {
            executor.submit(_process_file, abs_p, rel_p): rel_p
            for abs_p, rel_p in file_pairs
        }
        done = 0
        for future in as_completed(futures):
            rel_path, data = future.result()
            results[rel_path] = data
            done += 1

    errors = sum(1 for v in results.values() if v.get("error"))
    print(f"[Radon] Done — {len(results)} files ({errors} errors).")
    return results


# ---- QUICK TEST ----
if __name__ == "__main__":
    import json, tempfile, os

    TEST_CODE = '''
def compute(a, b, mode):
    if mode == "add":
        return a + b
    elif mode == "sub":
        return a - b
    elif mode == "mul":
        if a == 0 or b == 0:
            return 0
        return a * b
    else:
        raise ValueError("unknown mode")
'''
    result = analyze_code_quality("test.py", TEST_CODE)
    print(json.dumps({k: v for k, v in result.items() if k != "functions"}, indent=2))