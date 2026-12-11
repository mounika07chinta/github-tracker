"""Collect today's GitHub data and save it to the database. Run once a day."""
from datetime import datetime, timezone

from database import connect, save_profile, save_repo, save_traffic
from github_api import get_my_repos, get_profile, get_traffic


def main():
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    conn = connect()

    save_profile(conn, today, get_profile())

    public_repos = [repo for repo in get_my_repos() if not repo["private"]]
    for repo in public_repos:
        save_repo(conn, today, repo)
        traffic = get_traffic(repo["name"])
        save_traffic(conn, repo["name"], "views", traffic["views"])
        save_traffic(conn, repo["name"], "clones", traffic["clones"])

    conn.commit()
    traffic_rows = conn.execute("SELECT COUNT(*) FROM traffic").fetchone()[0]
    snapshot_days = conn.execute("SELECT COUNT(*) FROM profile_snapshots").fetchone()[0]
    conn.close()

    print(f"Saved data for {len(public_repos)} public repos on {today}.")
    print(f"Database now has {traffic_rows} traffic rows and {snapshot_days} day(s) of snapshots.")


if __name__ == "__main__":
    main()