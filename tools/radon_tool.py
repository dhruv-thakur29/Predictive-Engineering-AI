import os
import tempfile
import subprocess
from radon.complexity import cc_visit, cc_rank
from radon.metrics import mi_visit
from radon.raw import analyze
from dotenv import load_dotenv

load_dotenv()


def analyze_code_quality(file_path: str, source_code: str) -> dict:
    """
    Runs Radon analysis on a single Python file's source code.

    Parameters:
        file_path   : the file's path (used as a label only)
        source_code : the raw Python source as a string

    Returns a dict with:
        - complexity_score   : average cyclomatic complexity (float)
        - complexity_rank    : letter grade A–F
        - maintainability    : MI score 0–100 (float)
        - mi_rank            : 'A' (high), 'B' (medium), 'C' (low)
        - loc                : lines of code
        - lloc               : logical lines of code
        - sloc               : source lines of code (no blanks/comments)
        - comments           : number of comment lines
        - comment_ratio      : comments / loc (0.0 to 1.0)
        - blank_lines        : number of blank lines
        - functions          : list of individual function complexity scores
    """
    result = {
        "file": file_path,
        "complexity_score": 0.0,
        "complexity_rank": "A",
        "maintainability": 0.0,
        "mi_rank": "A",
        "loc": 0,
        "lloc": 0,
        "sloc": 0,
        "comments": 0,
        "comment_ratio": 0.0,
        "blank_lines": 0,
        "functions": [],
        "error": None,
    }

    if not source_code or not source_code.strip():
        result["error"] = "empty file"
        return result

    try:
        # --- Cyclomatic Complexity ---
        cc_results = cc_visit(source_code)
        if cc_results:
            scores = [block.complexity for block in cc_results]
            avg_cc = sum(scores) / len(scores)
            result["complexity_score"] = round(avg_cc, 2)
            result["complexity_rank"] = cc_rank(avg_cc)
            result["functions"] = [
                {
                    "name": block.name,
                    "type": type(block).__name__,  # Function, Method, Class
                    "complexity": block.complexity,
                    "rank": cc_rank(block.complexity),
                    "lineno": block.lineno,
                }
                for block in cc_results
            ]
        else:
            # No functions found — simple script, complexity = 1
            result["complexity_score"] = 1.0
            result["complexity_rank"] = "A"

    except SyntaxError as e:
        result["error"] = f"SyntaxError: {e}"
        return result

    try:
        # --- Maintainability Index ---
        mi_score = mi_visit(source_code, multi=True)
        result["maintainability"] = round(mi_score, 2)

        if mi_score >= 20:
            result["mi_rank"] = "A"   # Highly maintainable
        elif mi_score >= 10:
            result["mi_rank"] = "B"   # Moderately maintainable
        else:
            result["mi_rank"] = "C"   # Hard to maintain

    except Exception as e:
        result["maintainability"] = 0.0
        result["mi_rank"] = "C"

    try:
        # --- Raw Metrics ---
        raw = analyze(source_code)
        result["loc"] = raw.loc
        result["lloc"] = raw.lloc
        result["sloc"] = raw.sloc
        result["comments"] = raw.comments
        result["blank_lines"] = raw.blank
        result["comment_ratio"] = round(raw.comments / raw.loc, 3) if raw.loc > 0 else 0.0

    except Exception as e:
        result["error"] = f"Raw metrics error: {e}"

    return result


def analyze_repo_quality(repo_local_path: str) -> dict:
    """
    Walks a locally cloned repo and runs Radon on every .py file.

    Parameters:
        repo_local_path : absolute path to the cloned repo folder

    Returns a dict keyed by relative file path, each value being
    the output of analyze_code_quality().
    """
    print(f"[Radon Tool] Scanning: {repo_local_path}")
    results = {}
    py_files_found = 0

    for root, dirs, files in os.walk(repo_local_path):
        # Skip hidden dirs, test dirs, and virtual envs
        dirs[:] = [
            d for d in dirs
            if not d.startswith(".")
            and d not in ("__pycache__", "venv", ".venv", "node_modules", "dist", "build")
        ]

        for filename in files:
            if not filename.endswith(".py"):
                continue

            abs_path = os.path.join(root, filename)
            rel_path = os.path.relpath(abs_path, repo_local_path)

            try:
                with open(abs_path, "r", encoding="utf-8", errors="ignore") as f:
                    source = f.read()
            except Exception as e:
                results[rel_path] = {"error": f"Could not read file: {e}"}
                continue

            results[rel_path] = analyze_code_quality(rel_path, source)
            py_files_found += 1

    print(f"[Radon Tool] Done. Analyzed {py_files_found} Python files.")
    return results


def get_quality_summary(quality_data: dict) -> dict:
    """
    Takes the full dict from analyze_repo_quality() and returns
    a high-level summary for the AI agents to reason about.
    """
    if not quality_data:
        return {}

    valid = {k: v for k, v in quality_data.items() if not v.get("error")}
    if not valid:
        return {"error": "No valid files to summarize"}

    cc_scores = [v["complexity_score"] for v in valid.values()]
    mi_scores = [v["maintainability"] for v in valid.values()]

    # Find the most complex files (highest CC = most risky)
    most_complex = sorted(valid.items(), key=lambda x: x[1]["complexity_score"], reverse=True)[:5]
    least_maintainable = sorted(valid.items(), key=lambda x: x[1]["maintainability"])[:5]

    return {
        "total_files": len(valid),
        "avg_complexity": round(sum(cc_scores) / len(cc_scores), 2),
        "avg_maintainability": round(sum(mi_scores) / len(mi_scores), 2),
        "complexity_distribution": {
            "A": sum(1 for v in valid.values() if v["complexity_rank"] == "A"),
            "B": sum(1 for v in valid.values() if v["complexity_rank"] == "B"),
            "C": sum(1 for v in valid.values() if v["complexity_rank"] == "C"),
            "D": sum(1 for v in valid.values() if v["complexity_rank"] == "D"),
            "E": sum(1 for v in valid.values() if v["complexity_rank"] == "E"),
            "F": sum(1 for v in valid.values() if v["complexity_rank"] == "F"),
        },
        "most_complex_files": [
            {"file": k, "complexity": v["complexity_score"], "rank": v["complexity_rank"]}
            for k, v in most_complex
        ],
        "least_maintainable_files": [
            {"file": k, "maintainability": v["maintainability"], "rank": v["mi_rank"]}
            for k, v in least_maintainable
        ],
    }


# ---- TEST: run this file directly to verify ----
if __name__ == "__main__":
    import json

    # Test on a small Python snippet first
    TEST_CODE = '''
def calculate_risk(commits, bugs, complexity):
    if commits == 0:
        return 0
    bug_rate = bugs / commits
    if bug_rate > 0.5:
        if complexity > 10:
            return "HIGH"
        else:
            return "MEDIUM"
    elif bug_rate > 0.2:
        return "MEDIUM"
    else:
        return "LOW"

class FileAnalyzer:
    def __init__(self, path):
        self.path = path
    
    def analyze(self):
        return calculate_risk(10, 3, 8)
'''

    print("=== Testing on sample code ===")
    result = analyze_code_quality("sample.py", TEST_CODE)
    print(json.dumps(result, indent=2))

    print("\n=== Testing quality summary ===")
    mock_data = {
        "sample.py": result,
        "other.py": analyze_code_quality("other.py", "def hello():\n    print('hi')\n"),
    }
    summary = get_quality_summary(mock_data)
    print(json.dumps(summary, indent=2))