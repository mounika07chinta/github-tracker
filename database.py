"""SQLite storage: keeps the daily history that GitHub deletes after 14 days."""
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "data" / "github_tracker.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS profile_snapshots (
    date TEXT PRIMARY KEY,
    followers INTEGER,
    following INTEGER,
    public_repos INTEGER
);
CREATE TABLE IF NOT EXISTS repo_snapshots (
    date TEXT,
    repo TEXT,
    stars INTEGER,
    forks INTEGER,
    language TEXT,
    PRIMARY KEY (date, repo)
);
CREATE TABLE IF NOT EXISTS traffic (
    date TEXT,
    repo TEXT,
    metric TEXT,
    count INTEGER,
    uniques INTEGER,
    PRIMARY KEY (date, repo, metric)
);
"""


def connect():
    """Open the database and create the tables if they don't exist yet."""
    DB_PATH.parent.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.executescript(SCHEMA)
    return conn


def save_profile(conn, date, profile):
    conn.execute(
        "INSERT OR REPLACE INTO profile_snapshots VALUES (?, ?, ?, ?)",
        (date, profile["followers"], profile["following"], profile["public_repos"]),
    )


def save_repo(conn, date, repo):
    conn.execute(
        "INSERT OR REPLACE INTO repo_snapshots VALUES (?, ?, ?, ?, ?)",
        (date, repo["name"], repo["stars"], repo["forks"], repo["language"]),
    )


def save_traffic(conn, repo_name, metric, days):
    """Save daily views or clones. Re-saving the same day updates it (no duplicates)."""
    for day in days:
        conn.execute(
            "INSERT OR REPLACE INTO traffic VALUES (?, ?, ?, ?, ?)",
            (day["timestamp"][:10], repo_name, metric, day["count"], day["uniques"]),
        )