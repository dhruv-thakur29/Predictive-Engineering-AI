import os
from github import Github
from dotenv import load_dotenv

load_dotenv()

def get_github_data(repo_url: str) -> dict:
    """
    Takes a GitHub URL like https://github.com/owner/repo
    Returns a dictionary with repo metadata, issues, and PRs
    """
    # Extract "owner/repo" from the full URL
    # e.g. "https://github.com/pallets/flask" -> "pallets/flask"
    repo_path = repo_url.replace("https://github.com/", "").strip("/")

    token = os.getenv("GITHUB_TOKEN")
    g = Github(token)

    print(f"[GitHub Tool] Connecting to: {repo_path}")
    repo = g.get_repo(repo_path)

    # --- Basic repo info ---
    repo_info = {
        "name": repo.name,
        "description": repo.description,
        "stars": repo.stargazers_count,
        "forks": repo.forks_count,
        "open_issues": repo.open_issues_count,
        "language": repo.language,
        "created_at": str(repo.created_at),
        "updated_at": str(repo.updated_at),
    }

    # --- Fetch last 50 closed issues ---
    print("[GitHub Tool] Fetching issues...")
    issues_data = []
    issues = repo.get_issues(state="closed")
    count = 0
    for issue in issues:
        if count >= 50:
            break
        issues_data.append({
            "title": issue.title,
            "state": issue.state,
            "created_at": str(issue.created_at),
            "closed_at": str(issue.closed_at),
            "labels": [label.name for label in issue.labels],
        })
        count += 1

    # --- Fetch last 30 pull requests ---
    print("[GitHub Tool] Fetching pull requests...")
    prs_data = []
    prs = repo.get_pulls(state="closed")
    count = 0
    for pr in prs:
        if count >= 30:
            break
        prs_data.append({
            "title": pr.title,
            "state": pr.state,
            "merged": pr.merged,
            "created_at": str(pr.created_at),
            "merged_at": str(pr.merged_at),
        })
        count += 1

    print("[GitHub Tool] Done.")
    return {
        "repo_info": repo_info,
        "issues": issues_data,
        "pull_requests": prs_data,
    }


# ---- TEST: run this file directly to verify ----
if __name__ == "__main__":
    import json
    result = get_github_data("https://github.com/pallets/flask")
    print(json.dumps(result["repo_info"], indent=2))
    print(f"\nTotal issues fetched: {len(result['issues'])}")
    print(f"Total PRs fetched: {len(result['pull_requests'])}")