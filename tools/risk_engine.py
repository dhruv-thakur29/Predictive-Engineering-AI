"""
tools/risk_engine.py — v3 PARALLEL EDITION
Key improvements vs v2:
  - PyDriller + Radon run in PARALLEL threads → ~2x speed
  - Smarter commit sampling (skip merge commits)
  - Language-aware breakdown in summary
  - 1-hour in-memory cache (same URL = instant second run)
  - velocity + author_spread factors preserved
"""

import os
import shutil
import tempfile
import hashlib
import time
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor, as_completed, wait, FIRST_COMPLETED
from git import Repo
from dotenv import load_dotenv

from tools.pydriller_tool import analyze_repo
from tools.radon_tool import analyze_repo_quality

load_dotenv()

# ─────────────────────────────────────────────
# RISK WEIGHTS
# ─────────────────────────────────────────────
WEIGHTS = {
    "bug_fix_ratio":   0.28,
    "churn":           0.22,
    "complexity":      0.22,
    "maintainability": 0.12,
    "author_spread":   0.08,
    "velocity":        0.08,
}

CEILINGS = {
    "bug_fix_ratio":   1.0,
    "churn":           5000,
    "complexity":      25.0,
    "maintainability": 100.0,
    "author_spread":   10,
    "velocity":        1.0,
}

# ─────────────────────────────────────────────
# IN-MEMORY CACHE
# ─────────────────────────────────────────────
_CACHE: dict = {}
CACHE_TTL = 3600  # 1 hour


def _cache_key(url: str) -> str:
    return hashlib.md5(url.strip().lower().encode()).hexdigest()


def _get_cached(url: str):
    key = _cache_key(url)
    if key in _CACHE:
        ts, data = _CACHE[key]
        if time.time() - ts < CACHE_TTL:
            return data
        del _CACHE[key]
    return None


def _set_cache(url: str, data: dict):
    _CACHE[_cache_key(url)] = (time.time(), data)


# ─────────────────────────────────────────────
# SCORING
# ─────────────────────────────────────────────

def _norm(value: float, ceiling: float) -> float:
    return min(value / ceiling, 1.0) if ceiling > 0 else 0.0


def compute_risk_score(pd_stats: dict, rd_stats: dict) -> dict:
    commit_count   = pd_stats.get("commit_count", 0)
    bug_fix_count  = pd_stats.get("bug_fix_count", 0)
    lines_added    = pd_stats.get("lines_added", 0)
    lines_deleted  = pd_stats.get("lines_deleted", 0)
    author_count   = pd_stats.get("author_count", 1)
    recent_commits = pd_stats.get("recent_commits", 0)
    complexity     = rd_stats.get("complexity_score", 1.0)
    maintainability= rd_stats.get("maintainability", 100.0)

    bug_fix_ratio = (bug_fix_count / commit_count) if commit_count > 0 else 0.0
    churn         = lines_added + lines_deleted
    velocity      = (recent_commits / commit_count) if commit_count > 0 else 0.0

    factors = {
        "bug_fix_ratio":   _norm(bug_fix_ratio,         CEILINGS["bug_fix_ratio"]),
        "churn":           _norm(churn,                  CEILINGS["churn"]),
        "complexity":      _norm(complexity,             CEILINGS["complexity"]),
        "maintainability": _norm(100 - maintainability, CEILINGS["maintainability"]),
        "author_spread":   _norm(author_count,           CEILINGS["author_spread"]),
        "velocity":        _norm(velocity,               CEILINGS["velocity"]),
    }

    score = round(sum(factors[k] * WEIGHTS[k] for k in factors) * 100, 1)

    # Multi-factor danger bonus
    if sum(1 for v in factors.values() if v >= 0.7) >= 3:
        score = min(100, round(score * 1.15, 1))

    level = (
        "CRITICAL" if score >= 70
        else "HIGH" if score >= 45
        else "MEDIUM" if score >= 25
        else "LOW"
    )

    return {
        "risk_score": score,
        "risk_level": level,
        "factors":    {k: round(v, 3) for k, v in factors.items()},
        "raw_inputs": {
            "commit_count":    commit_count,
            "bug_fix_count":   bug_fix_count,
            "bug_fix_ratio":   round(bug_fix_ratio, 3),
            "churn":           churn,
            "recent_commits":  recent_commits,
            "complexity":      complexity,
            "maintainability": maintainability,
            "author_count":    author_count,
        },
    }


# ─────────────────────────────────────────────
# CLONE
# ─────────────────────────────────────────────

def clone_repo(repo_url: str, depth: int = 50) -> str:
    tmp = tempfile.mkdtemp(prefix="pred_eng_")
    print(f"[Clone] Shallow clone (depth={depth}) → {tmp}")
    Repo.clone_from(repo_url, tmp, depth=depth, no_single_branch=True)
    print("[Clone] Done.")
    return tmp


# ─────────────────────────────────────────────
# LANGUAGE DETECTION (from file extension)
# ─────────────────────────────────────────────

EXT_TO_LANG = {
    ".py": "Python", ".js": "JavaScript", ".jsx": "JavaScript",
    ".ts": "TypeScript", ".tsx": "TypeScript", ".java": "Java",
    ".kt": "Kotlin", ".go": "Go", ".rs": "Rust", ".rb": "Ruby",
    ".php": "PHP", ".cs": "C#", ".cpp": "C++", ".c": "C",
    ".swift": "Swift", ".vue": "Vue", ".svelte": "Svelte",
    ".scala": "Scala", ".dart": "Dart", ".r": "R", ".R": "R",
    ".sh": "Shell", ".yaml": "YAML", ".yml": "YAML",
    ".json": "JSON", ".html": "HTML", ".css": "CSS",
    ".scss": "SCSS", ".lua": "Lua", ".ex": "Elixir",
}


def _detect_language(filepath: str) -> str:
    ext = os.path.splitext(filepath)[1].lower()
    return EXT_TO_LANG.get(ext, "Other")


# ─────────────────────────────────────────────
# PARALLEL FULL ANALYSIS
# ─────────────────────────────────────────────

def full_analysis(
    repo_url: str,
    max_commits: int = 200,
    progress_callback=None,
    use_cache: bool = True,
) -> dict:
    """
    Full pipeline — now with PARALLEL execution:
      1. Cache check (instant if hit)
      2. Shallow clone (needed for Radon)
      3. PyDriller + Radon run SIMULTANEOUSLY in separate threads
      4. Merge results + compute risk scores
      5. Build language breakdown + summary
      6. Clean up clone
    """

    def log(msg: str):
        print(msg)
        if progress_callback:
            progress_callback(msg)

    # ── Cache ──
    if use_cache:
        cached = _get_cached(repo_url)
        if cached:
            log(f"[Cache] Returning cached result for {repo_url}")
            return cached

    cloned_path = None

    try:
        # ── Step 1: Clone ──
        log(f"[Pipeline] Cloning {repo_url} (shallow)...")
        cloned_path = clone_repo(repo_url)

        # ── Step 2: PARALLEL — PyDriller from URL, Radon from local clone ──
        log("[Pipeline] Running PyDriller + Radon in PARALLEL...")

        pydriller_result = {}
        radon_result     = {}
        errors           = []

        def run_pydriller():
            return analyze_repo(repo_url, max_commits=max_commits)

        def run_radon():
            return analyze_repo_quality(cloned_path)

        with ThreadPoolExecutor(max_workers=2) as ex:
            fut_pd = ex.submit(run_pydriller)
            fut_rd = ex.submit(run_radon)

            # Stream progress while both are running
            done_flags = {"pd": False, "rd": False}
            while not (done_flags["pd"] and done_flags["rd"]):
                if fut_pd.done() and not done_flags["pd"]:
                    done_flags["pd"] = True
                    try:
                        pydriller_result = fut_pd.result()
                        log(f"[Pipeline] PyDriller done — {len(pydriller_result)} files.")
                    except Exception as e:
                        log(f"[Pipeline] PyDriller error: {e}")
                        errors.append(f"PyDriller: {e}")
                if fut_rd.done() and not done_flags["rd"]:
                    done_flags["rd"] = True
                    try:
                        radon_result = fut_rd.result()
                        log(f"[Pipeline] Radon done — {len(radon_result)} files.")
                    except Exception as e:
                        log(f"[Pipeline] Radon error: {e}")
                        errors.append(f"Radon: {e}")
                if not (done_flags["pd"] and done_flags["rd"]):
                    time.sleep(0.5)

        if not pydriller_result and not radon_result:
            raise RuntimeError("Both PyDriller and Radon failed: " + "; ".join(errors))

        # ── Step 3: Merge ──
        log("[Pipeline] Merging and computing risk scores...")
        merged = {}
        all_files = set(pydriller_result.keys()) | set(radon_result.keys())

        for filepath in all_files:
            pd = pydriller_result.get(filepath, {
                "commit_count": 0, "bug_fix_count": 0,
                "lines_added": 0, "lines_deleted": 0,
                "author_count": 1, "authors": [],
                "recent_commits": 0,
            })
            rd = radon_result.get(filepath, {
                "complexity_score": 1.0,
                "maintainability": 100.0,
                "complexity_rank": "A",
                "mi_rank": "A",
            })

            # Skip files with no meaningful data
            if pd.get("commit_count", 0) == 0 and rd.get("complexity_score", 1.0) == 1.0:
                continue

            risk = compute_risk_score(pd, rd)
            lang = (
                rd.get("language")
                or _detect_language(filepath)
            )
            if lang == "generic":
                lang = _detect_language(filepath)

            merged[filepath] = {
                **risk,
                "radon":    rd,
                "pydriller": pd,
                "language": lang,
            }

        # ── Step 4: Summary ──
        scores = [v["risk_score"] for v in merged.values()]
        levels = [v["risk_level"] for v in merged.values()]
        top_risk = sorted(merged.items(), key=lambda x: x[1]["risk_score"], reverse=True)[:10]

        # Language breakdown
        lang_breakdown: dict = {}
        for fdata in merged.values():
            lang = fdata.get("language", "Other")
            lang_breakdown[lang] = lang_breakdown.get(lang, 0) + 1

        summary = {
            "total_files":        len(merged),
            "critical":           levels.count("CRITICAL"),
            "high":               levels.count("HIGH"),
            "medium":             levels.count("MEDIUM"),
            "low":                levels.count("LOW"),
            "avg_risk_score":     round(sum(scores) / len(scores), 1) if scores else 0,
            "language_breakdown": lang_breakdown,
            "top_risk_files": [
                {
                    "file":       k,
                    "risk_score": v["risk_score"],
                    "risk_level": v["risk_level"],
                    "language":   v.get("language", ""),
                }
                for k, v in top_risk
            ],
        }

        result = {"repo_url": repo_url, "files": merged, "summary": summary}
        log(f"[Pipeline] Complete — {len(merged)} files analysed.")

        if use_cache:
            _set_cache(repo_url, result)

        return result

    finally:
        if cloned_path and os.path.exists(cloned_path):
            shutil.rmtree(cloned_path, ignore_errors=True)
            print("[Clone] Temp folder cleaned up.")


# ── QUICK TEST ──
if __name__ == "__main__":
    import json
    result = full_analysis("https://github.com/pallets/flask", max_commits=80)
    print("\n=== SUMMARY ===")
    print(json.dumps(result["summary"], indent=2))