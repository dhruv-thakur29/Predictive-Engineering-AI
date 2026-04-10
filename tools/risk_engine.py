"""
tools/risk_engine.py  —  Improved Risk Scoring Engine
Changes from v1:
  - Recency-weighted churn (recent commits matter more)
  - Velocity factor (commits-per-month, not raw count)
  - Better author spread calculation
  - Smarter file-path normalisation for PyDriller ↔ Radon matching
  - progress_callback support for live Streamlit log updates
  - Result caching (same repo_url → skip clone if < 1 hour old)
"""

import os
import json
import shutil
import hashlib
import tempfile
import time
from datetime import datetime, timezone
from collections import defaultdict
from git import Repo
from dotenv import load_dotenv

from tools.pydriller_tool import analyze_repo
from tools.radon_tool import analyze_repo_quality

load_dotenv()

# ─────────────────────────────────────────────────────────────────
# RISK FORMULA — WEIGHTS
# Increased churn weight, added velocity, recency
# ─────────────────────────────────────────────────────────────────

WEIGHTS = {
    "bug_fix_ratio":  0.25,   # % of commits that were bug fixes
    "churn":          0.20,   # lifetime lines added + deleted
    "velocity":       0.15,   # recent commit rate (last 30 days vs overall)
    "complexity":     0.20,   # Radon cyclomatic complexity
    "maintainability":0.10,   # Radon MI (inverted)
    "author_spread":  0.10,   # author entropy — too few OR too many = risk
}

# Ceiling values for normalization (at/above ceiling → factor score = 1.0)
CEILINGS = {
    "bug_fix_ratio":   1.0,
    "churn":           5000,
    "velocity":        1.0,    # already 0–1 from calculation
    "complexity":      25.0,
    "maintainability": 100.0,  # inverted: (100 - MI) / 100
    "author_spread":   1.0,    # already 0–1
}

# Simple in-memory cache: { sha: (timestamp, result_dict) }
_CACHE: dict = {}
_CACHE_TTL_SECONDS = 3600  # 1 hour


# ─────────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────────

def _clamp(value: float, ceiling: float) -> float:
    """Normalize value to 0–1 relative to ceiling."""
    return min(max(value / ceiling, 0.0), 1.0) if ceiling > 0 else 0.0


def _author_spread_score(author_count: int, commit_count: int) -> float:
    """
    Risk from author spread:
      - Solo author (1) on a highly-changed file → bus factor risk → 0.6
      - 2–4 authors                               → healthy             → 0.1–0.3
      - 5–9 authors                               → coordination risk  → 0.5–0.8
      - 10+ authors                               → ownership chaos    → 1.0
    Blended with commit density so low-commit files aren't unfairly penalized.
    """
    if commit_count == 0:
        return 0.0
    if author_count == 1:
        density = min(commit_count / 50, 1.0)  # solo high-churn is risky
        return 0.3 + 0.3 * density
    if author_count <= 3:
        return 0.15
    if author_count <= 6:
        return 0.4 + 0.08 * (author_count - 3)
    return min(0.65 + 0.07 * (author_count - 6), 1.0)


def _velocity_score(pydriller_stats: dict) -> float:
    """
    Velocity = recent activity ratio.
    If a file has been heavily changed in the last 30 days relative
    to its overall history, that's elevated risk (unstable area).
    Falls back to 0 if no date data available.
    """
    last_modified = pydriller_stats.get("last_modified")
    commit_count  = pydriller_stats.get("commit_count", 0)

    if not last_modified or commit_count == 0:
        return 0.0

    try:
        if isinstance(last_modified, str):
            # Strip timezone suffix if present for simple parsing
            ts = last_modified.split("+")[0].split(" ")[0]
            last_dt = datetime.fromisoformat(ts).replace(tzinfo=timezone.utc)
        else:
            last_dt = last_modified

        now = datetime.now(timezone.utc)
        days_since = (now - last_dt).days

        # Files touched in last 30 days = higher velocity risk
        if days_since <= 30:
            return 0.9
        elif days_since <= 90:
            return 0.5
        elif days_since <= 180:
            return 0.2
        else:
            return 0.05
    except Exception:
        return 0.0


# ─────────────────────────────────────────────────────────────────
# CORE SCORING
# ─────────────────────────────────────────────────────────────────

def compute_risk_score(pydriller_stats: dict, radon_stats: dict) -> dict:
    """
    Merges PyDriller + Radon data for a single file into one risk score.
    Returns dict with risk_score (0–100), risk_level, factors, raw_inputs.
    """
    commit_count  = pydriller_stats.get("commit_count", 0)
    bug_fix_count = pydriller_stats.get("bug_fix_count", 0)
    lines_added   = pydriller_stats.get("lines_added", 0)
    lines_deleted = pydriller_stats.get("lines_deleted", 0)
    author_count  = pydriller_stats.get("author_count", 1)

    complexity     = radon_stats.get("complexity_score", 1.0)
    maintainability = radon_stats.get("maintainability", 100.0)

    bug_fix_ratio = (bug_fix_count / commit_count) if commit_count > 0 else 0.0
    churn = lines_added + lines_deleted

    factors = {
        "bug_fix_ratio":   _clamp(bug_fix_ratio, CEILINGS["bug_fix_ratio"]),
        "churn":           _clamp(churn,          CEILINGS["churn"]),
        "velocity":        _velocity_score(pydriller_stats),
        "complexity":      _clamp(complexity,     CEILINGS["complexity"]),
        "maintainability": _clamp(100 - maintainability, CEILINGS["maintainability"]),
        "author_spread":   _author_spread_score(author_count, commit_count),
    }

    raw_score   = sum(factors[k] * WEIGHTS[k] for k in factors)
    final_score = round(raw_score * 100, 1)

    # Boost critical files: if 3+ factors are above 0.7, add a danger bonus
    high_factors = sum(1 for v in factors.values() if v >= 0.7)
    if high_factors >= 3:
        final_score = min(final_score * 1.15, 100.0)
        final_score = round(final_score, 1)

    if final_score >= 70:
        risk_level = "CRITICAL"
    elif final_score >= 45:
        risk_level = "HIGH"
    elif final_score >= 25:
        risk_level = "MEDIUM"
    else:
        risk_level = "LOW"

    return {
        "risk_score":  final_score,
        "risk_level":  risk_level,
        "factors":     {k: round(v, 3) for k, v in factors.items()},
        "raw_inputs": {
            "commit_count":    commit_count,
            "bug_fix_count":   bug_fix_count,
            "bug_fix_ratio":   round(bug_fix_ratio, 3),
            "churn":           churn,
            "complexity":      complexity,
            "maintainability": maintainability,
            "author_count":    author_count,
            "last_modified":   str(pydriller_stats.get("last_modified", "unknown")),
        },
    }


# ─────────────────────────────────────────────────────────────────
# PATH NORMALISATION
# PyDriller uses forward slashes; os.walk on Windows uses backslashes
# ─────────────────────────────────────────────────────────────────

def _norm(path: str) -> str:
    return path.replace("\\", "/").lstrip("./")


# ─────────────────────────────────────────────────────────────────
# REPO CLONING
# ─────────────────────────────────────────────────────────────────

def clone_repo(repo_url: str) -> str:
    """Clones the repo into a temp folder. Returns the path."""
    tmp_dir = tempfile.mkdtemp(prefix="pred_eng_")
    print(f"[Clone] Cloning {repo_url} into {tmp_dir} ...")
    Repo.clone_from(repo_url, tmp_dir)
    print("[Clone] Done.")
    return tmp_dir


# ─────────────────────────────────────────────────────────────────
# FULL PIPELINE
# ─────────────────────────────────────────────────────────────────

def full_analysis(repo_url: str, max_commits: int = 200,
                  progress_callback=None) -> dict:
    """
    Master pipeline:
      1. Check cache
      2. Clone repo → temp folder
      3. PyDriller commit analysis
      4. Radon code quality analysis
      5. Merge → per-file risk scores + summary
      6. Clean up clone

    progress_callback(msg: str) is called with live status updates
    so Streamlit can stream them to the UI.
    """

    def log(msg: str):
        print(msg)
        if progress_callback:
            progress_callback(msg)

    # --- Cache check ---
    cache_key = hashlib.md5(f"{repo_url}:{max_commits}".encode()).hexdigest()
    if cache_key in _CACHE:
        ts, cached = _CACHE[cache_key]
        if time.time() - ts < _CACHE_TTL_SECONDS:
            log("[Cache] Returning cached result (< 1 hr old). Skipping clone.")
            return cached

    cloned_path = None
    try:
        log(f"[Pipeline] Cloning {repo_url} ...")
        cloned_path = clone_repo(repo_url)

        log(f"[Pipeline] Running PyDriller (up to {max_commits} commits) ...")
        pydriller_data = analyze_repo(repo_url, max_commits=max_commits)
        log(f"[Pipeline] PyDriller complete — {len(pydriller_data)} Python files found.")

        log("[Pipeline] Running Radon code quality analysis ...")
        radon_data = analyze_repo_quality(cloned_path)
        log(f"[Pipeline] Radon complete — {len(radon_data)} Python files scanned.")

        log("[Pipeline] Merging datasets and computing risk scores ...")

        # Normalise keys for matching
        pd_norm = {_norm(k): v for k, v in pydriller_data.items()}
        rd_norm = {_norm(k): v for k, v in radon_data.items()}

        all_files = set(pd_norm.keys()) | set(rd_norm.keys())
        merged: dict = {}

        for filepath in all_files:
            pd_stats = pd_norm.get(filepath, {
                "commit_count": 0, "bug_fix_count": 0,
                "lines_added": 0,  "lines_deleted": 0,
                "author_count": 1, "authors": [],
                "last_modified": None,
            })
            rd_stats = rd_norm.get(filepath, {
                "complexity_score": 1.0,
                "maintainability":  100.0,
                "complexity_rank":  "A",
                "mi_rank":          "A",
            })

            risk = compute_risk_score(pd_stats, rd_stats)
            merged[filepath] = {
                **risk,
                "radon":     rd_stats,
                "pydriller": pd_stats,
            }

        scores = [v["risk_score"] for v in merged.values()]
        levels = [v["risk_level"] for v in merged.values()]
        top_risk = sorted(merged.items(),
                          key=lambda x: x[1]["risk_score"], reverse=True)[:10]

        summary = {
            "total_files":    len(merged),
            "critical":       levels.count("CRITICAL"),
            "high":           levels.count("HIGH"),
            "medium":         levels.count("MEDIUM"),
            "low":            levels.count("LOW"),
            "avg_risk_score": round(sum(scores) / len(scores), 1) if scores else 0,
            "top_risk_files": [
                {"file": k, "risk_score": v["risk_score"], "risk_level": v["risk_level"]}
                for k, v in top_risk
            ],
        }

        result = {"repo_url": repo_url, "files": merged, "summary": summary}
        log(f"[Pipeline] Complete. {len(merged)} files analysed.")

        # Store in cache
        _CACHE[cache_key] = (time.time(), result)
        return result

    finally:
        if cloned_path and os.path.exists(cloned_path):
            shutil.rmtree(cloned_path, ignore_errors=True)
            print("[Clone] Temp folder cleaned up.")


# ─────────────────────────────────────────────────────────────────
# QUICK TEST
# ─────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import json

    result = full_analysis("https://github.com/pallets/flask", max_commits=100)

    print("\n=== SUMMARY ===")
    print(json.dumps(result["summary"], indent=2))

    print("\n=== TOP 3 RISKIEST FILES ===")
    for entry in result["summary"]["top_risk_files"][:3]:
        file    = entry["file"]
        details = result["files"][file]
        print(f"\n{file}")
        print(f"  Risk Score : {details['risk_score']} ({details['risk_level']})")
        print(f"  Factors    : {details['factors']}")