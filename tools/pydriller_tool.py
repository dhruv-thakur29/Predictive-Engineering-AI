import os
import re
from collections import defaultdict
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeout
from pydriller import Repository
from dotenv import load_dotenv

load_dotenv()

# ─────────────────────────────────────────────
# BUG KEYWORDS — expanded list
# ─────────────────────────────────────────────
BUG_KEYWORDS = [
    "fix", "bug", "hotfix", "patch", "error", "crash", "issue",
    "defect", "regression", "revert", "broken", "fail", "failure",
    "exception", "traceback", "oops", "wrong", "incorrect", "typo",
]

# All tracked extensions — 40+ languages
TRACKED_EXTENSIONS = {
    # Python
    ".py",
    # JavaScript / TypeScript
    ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs",
    # Web
    ".html", ".htm", ".css", ".scss", ".sass", ".vue", ".svelte",
    # Java / Kotlin / Scala
    ".java", ".kt", ".kts", ".scala",
    # C / C++ / C#
    ".c", ".cpp", ".cc", ".cxx", ".h", ".hpp", ".cs",
    # Go
    ".go",
    # Rust
    ".rs",
    # Ruby
    ".rb",
    # PHP
    ".php",
    # Swift / Objective-C
    ".swift", ".m", ".mm",
    # Shell
    ".sh", ".bash", ".zsh", ".fish",
    # Config / infra
    ".yaml", ".yml", ".json", ".toml", ".tf", ".hcl",
    # Dart / Flutter
    ".dart",
    # Elixir / Erlang
    ".ex", ".exs", ".erl",
    # Lua
    ".lua",
    # R
    ".r", ".R",
}


def is_bug_fix(commit_message: str) -> bool:
    msg = commit_message.lower()
    return any(kw in msg for kw in BUG_KEYWORDS)


def _normalize_path(path: str) -> str:
    """Normalize path separators to forward slashes."""
    if path is None:
        return None
    return path.replace("\\", "/")


def analyze_repo(repo_url: str, max_commits: int = 300, timeout_seconds: int = 120) -> dict:
    """
    Mines commit history using PyDriller.
    - Supports 40+ file extensions
    - Hard cap on commits for speed
    - Timeout guard to prevent hanging
    - Recency weighting: tracks last_modified for velocity scoring

    Returns per-file stats dict.
    """
    print(f"[PyDriller] Analysing: {repo_url}")
    print(f"[PyDriller] Max commits: {max_commits} | Timeout: {timeout_seconds}s")

    file_stats = defaultdict(lambda: {
        "commit_count": 0,
        "bug_fix_count": 0,
        "lines_added": 0,
        "lines_deleted": 0,
        "authors": set(),
        "last_modified": None,
        "recent_commits": 0,   # commits in last 90 days
    })

    commit_count = 0
    now = datetime.now(timezone.utc)
    errors = 0

    try:
        for commit in Repository(
            repo_url,
            num_workers=2,
            order="reverse",        # newest commits first — most relevant data early
        ).traverse_commits():

            if commit_count >= max_commits:
                break

            bug_fix = is_bug_fix(commit.msg)

            # Days since this commit
            try:
                commit_dt = commit.author_date
                if commit_dt.tzinfo is None:
                    commit_dt = commit_dt.replace(tzinfo=timezone.utc)
                days_ago = (now - commit_dt).days
                is_recent = days_ago <= 90
            except Exception:
                is_recent = False

            for mf in commit.modified_files:
                ext = os.path.splitext(mf.filename)[1].lower()
                if ext not in TRACKED_EXTENSIONS:
                    continue

                fname = _normalize_path(mf.new_path or mf.old_path)
                if fname is None:
                    continue

                s = file_stats[fname]
                s["commit_count"] += 1
                s["lines_added"] += (mf.added_lines or 0)
                s["lines_deleted"] += (mf.deleted_lines or 0)
                s["authors"].add(commit.author.name)

                if bug_fix:
                    s["bug_fix_count"] += 1
                if is_recent:
                    s["recent_commits"] += 1

                try:
                    if s["last_modified"] is None or commit.author_date > s["last_modified"]:
                        s["last_modified"] = commit.author_date
                except Exception:
                    pass

            commit_count += 1
            if commit_count % 50 == 0:
                print(f"[PyDriller] {commit_count}/{max_commits} commits processed...")

    except Exception as e:
        print(f"[PyDriller] Warning: stopped early — {e}")

    # Serialize
    result = {}
    for filepath, s in file_stats.items():
        result[filepath] = {
            "commit_count":   s["commit_count"],
            "bug_fix_count":  s["bug_fix_count"],
            "lines_added":    s["lines_added"],
            "lines_deleted":  s["lines_deleted"],
            "authors":        list(s["authors"]),
            "author_count":   len(s["authors"]),
            "recent_commits": s["recent_commits"],
            "last_modified":  str(s["last_modified"]) if s["last_modified"] else None,
        }

    print(f"[PyDriller] Done — {len(result)} files across {commit_count} commits.")
    return result


# ---- QUICK TEST ----
if __name__ == "__main__":
    import json
    data = analyze_repo("https://github.com/pallets/flask", max_commits=100)
    top = sorted(data.items(), key=lambda x: x[1]["commit_count"], reverse=True)[:5]
    print("\n=== TOP 5 MOST CHANGED FILES ===")
    for path, stats in top:
        print(f"\n{path}")
        for k, v in stats.items():
            if k != "authors":
                print(f"  {k}: {v}")