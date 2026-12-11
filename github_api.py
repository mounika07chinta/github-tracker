"""Tool to fetch data from the GitHub API: profile, repos and traffic."""
import os

import requests
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("GITHUB_TOKEN")
USERNAME = os.getenv("GITHUB_USERNAME")
API = "https://api.github.com"
HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
}


def _get(path, params=None):
    """Call the GitHub API and return the JSON, with clear error messages."""
    if not TOKEN:
        raise SystemExit("GITHUB_TOKEN not found. Check your .env file.")
    response = requests.get(f"{API}{path}", headers=HEADERS, params=params, timeout=20)
    if response.status_code == 401:
        raise SystemExit("GitHub rejected the token (401). Check GITHUB_TOKEN in .env.")
    if response.status_code == 403:
        raise RuntimeError(f"Access denied (403) for {path}. The token may be missing a permission.")
    response.raise_for_status()
    return response.json()


def get_profile():
    """Follower and repo counts for the user."""
    data = _get(f"/users/{USERNAME}")
    return {
        "followers": data["followers"],
        "following": data["following"],
        "public_repos": data["public_repos"],
    }


def get_my_repos():
    """All repos the user owns (public and private), with basic stats."""
    repos = _get("/user/repos", params={"type": "owner", "per_page": 100})
    return [
        {
            "name": repo["name"],
            "private": repo["private"],
            "fork": repo["fork"],
            "stars": repo["stargazers_count"],
            "forks": repo["forks_count"],
            "language": repo["language"],
            "pushed_at": repo["pushed_at"],
        }
        for repo in repos
    ]


def get_traffic(repo_name):
    """Daily views and clones for the last 14 days (GitHub keeps only 14 days)."""
    views = _get(f"/repos/{USERNAME}/{repo_name}/traffic/views")
    clones = _get(f"/repos/{USERNAME}/{repo_name}/traffic/clones")
    return {"views": views["views"], "clones": clones["clones"]}


if __name__ == "__main__":
    profile = get_profile()
    print(f"Followers: {profile['followers']}, public repos: {profile['public_repos']}\n")

    repos = get_my_repos()
    print(f"Found {len(repos)} repos you own:\n")
    for repo in repos:
        traffic = get_traffic(repo["name"])
        total_views = sum(day["count"] for day in traffic["views"])
        total_clones = sum(day["count"] for day in traffic["clones"])
        label = "private" if repo["private"] else "public"
        print(f"- {repo['name']} ({label}): {repo['stars']} stars, "
              f"{total_views} views, {total_clones} clones in last 14 days")