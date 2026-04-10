import os
import re
import tempfile
from collections import defaultdict
from pydriller import Repository
from dotenv import load_dotenv

load_dotenv()

# Keywords that indicate a bug-fix commit
BUG_KEYWORDS = ["fix", "bug", "hotfix", "patch", "error", "crash", "issue", "defect"]

def is_bug_fix(commit_message: str) -> bool:
    """Returns True if the commit message contains bug-related keywords."""
    msg = commit_message.lower()
    return any(keyword in msg for keyword in BUG_KEYWORDS)


def analyze_repo(repo_url: str, max_commits: int = 200) -> dict:
    """
    Mines commit history of a GitHub repo using PyDriller.
    
    Returns per-file stats:
    - commit_count     : how many times this file was changed
    - bug_fix_count    : how many of those were bug-fix commits
    - lines_added      : total lines added across all commits
    - lines_deleted    : total lines deleted across all commits
    - authors          : set of unique authors who touched the file
    - last_modified    : date of the most recent commit to this file
    """
    print(f"[PyDriller Tool] Analyzing: {repo_url}")
    print(f"[PyDriller Tool] Reading up to {max_commits} commits...")

    # Per-file statistics dictionary
    file_stats = defaultdict(lambda: {
        "commit_count": 0,
        "bug_fix_count": 0,
        "lines_added": 0,
        "lines_deleted": 0,
        "authors": set(),
        "last_modified": None,
    })

    commit_count = 0

    # PyDriller streams commits directly from GitHub — no need to clone manually
    for commit in Repository(repo_url, num_workers=1).traverse_commits():
        if commit_count >= max_commits:
            break

        bug_fix = is_bug_fix(commit.msg)

        for modified_file in commit.modified_files:
            # Only track Python files (you can expand this later)
            if not modified_file.filename.endswith(".py"):
                continue

            fname = modified_file.new_path or modified_file.old_path
            if fname is None:
                continue

            stats = file_stats[fname]
            stats["commit_count"] += 1
            stats["lines_added"] += modified_file.added_lines
            stats["lines_deleted"] += modified_file.deleted_lines
            stats["authors"].add(commit.author.name)

            if bug_fix:
                stats["bug_fix_count"] += 1

            # Track most recent modification date
            if stats["last_modified"] is None or commit.author_date > stats["last_modified"]:
                stats["last_modified"] = commit.author_date

        commit_count += 1
        if commit_count % 50 == 0:
            print(f"[PyDriller Tool] Processed {commit_count} commits...")

    # Convert sets to lists so it's JSON-serializable
    result = {}
    for filepath, stats in file_stats.items():
        result[filepath] = {
            "commit_count": stats["commit_count"],
            "bug_fix_count": stats["bug_fix_count"],
            "lines_added": stats["lines_added"],
            "lines_deleted": stats["lines_deleted"],
            "authors": list(stats["authors"]),
            "author_count": len(stats["authors"]),
            "last_modified": str(stats["last_modified"]),
        }

    print(f"[PyDriller Tool] Done. Found {len(result)} Python files across {commit_count} commits.")
    return result


# ---- TEST: run this file directly to verify ----
if __name__ == "__main__":
    import json

    data = analyze_repo("https://github.com/pallets/flask", max_commits=100)

    # Show top 5 most-changed files
    sorted_files = sorted(data.items(), key=lambda x: x[1]["commit_count"], reverse=True)

    print("\n=== TOP 5 MOST CHANGED FILES ===")
    for filepath, stats in sorted_files[:5]:
        print(f"\n{filepath}")
        print(f"  Commits      : {stats['commit_count']}")
        print(f"  Bug fixes    : {stats['bug_fix_count']}")
        print(f"  Lines added  : {stats['lines_added']}")
        print(f"  Lines deleted: {stats['lines_deleted']}")
        print(f"  Authors      : {stats['authors']}")