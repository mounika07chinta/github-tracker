"""Streamlit dashboard for GitHub repo analytics."""
import sqlite3
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from insights import ai_summary, facts_text, weekly_facts

DB_PATH = Path(__file__).parent / "data" / "github_tracker.db"

st.set_page_config(page_title="GitHub Tracker", page_icon="📈", layout="wide")


@st.cache_data(ttl=3600)
def load_data():
    """Read all three tables from the database."""
    conn = sqlite3.connect(DB_PATH)
    try:
        traffic = pd.read_sql("SELECT * FROM traffic", conn, parse_dates=["date"])
        repos = pd.read_sql("SELECT * FROM repo_snapshots", conn, parse_dates=["date"])
        profile = pd.read_sql("SELECT * FROM profile_snapshots", conn, parse_dates=["date"])
    finally:
        conn.close()
    return traffic, repos, profile


def daily_chart(data, y_title):
    """Line chart with one point per day and clean date labels."""
    chart = (
        alt.Chart(data)
        .mark_line(point=True)
        .encode(
            x=alt.X("date:T", title=None, axis=alt.Axis(format="%b %d", tickCount="day")),
            y=alt.Y("count:Q", title=y_title, axis=alt.Axis(tickMinStep=1, format="d")),
            color=alt.Color("metric:N", title=None),
            tooltip=[alt.Tooltip("date:T", format="%b %d, %Y"), "metric:N", "count:Q"],
        )
    )
    st.altair_chart(chart)


traffic, repos, profile = load_data()
latest_repos = repos[repos["date"] == repos["date"].max()]
latest_profile = profile.sort_values("date").iloc[-1]
followers = int(latest_profile["followers"])
total_stars = int(latest_repos["stars"].sum())

st.title("📈 GitHub Tracker")
st.caption(
    f"Tracking {latest_repos['repo'].nunique()} public repos · "
    f"history since {traffic['date'].min():%b %d, %Y} · "
    "GitHub itself only keeps 14 days of traffic"
)

# --- Headline numbers ---
col1, col2, col3, col4 = st.columns(4)
col1.metric("Followers", followers)
col2.metric("Total stars", total_stars)
col3.metric("Total views", int(traffic.loc[traffic["metric"] == "views", "count"].sum()))
col4.metric("Total clones", int(traffic.loc[traffic["metric"] == "clones", "count"].sum()))
st.caption("Clones include automated ones, such as deployment platforms and bots.")

# --- AI weekly summary ---
st.subheader("🤖 AI weekly summary")
table, end = weekly_facts(traffic)
facts = facts_text(table, end, followers, total_stars)
if st.button("Generate summary"):
    with st.spinner("Writing summary..."):
        st.markdown(ai_summary(facts))
with st.expander("Facts given to the AI (calculated by Python)"):
    st.text(facts)

# --- Traffic over time ---
st.subheader("Daily traffic (all repos)")
daily = traffic.groupby(["date", "metric"], as_index=False)["count"].sum()
daily_chart(daily, "Count per day")

# --- Compare repos ---
st.subheader("Traffic by repo")
by_repo = traffic.pivot_table(index="repo", columns="metric", values="count", aggfunc="sum").fillna(0)
st.bar_chart(by_repo, stack=False, horizontal=True)

# --- One repo in detail ---
st.subheader("Repo details")
repo_name = st.selectbox("Choose a repo", sorted(traffic["repo"].unique()))
repo_traffic = traffic[traffic["repo"] == repo_name]
left, right = st.columns(2)
left.metric("Views", int(repo_traffic.loc[repo_traffic["metric"] == "views", "count"].sum()))
right.metric("Clones", int(repo_traffic.loc[repo_traffic["metric"] == "clones", "count"].sum()))
daily_chart(repo_traffic[["date", "metric", "count"]], f"{repo_name}: count per day")

# --- Repo table ---
st.subheader("Repos")
st.dataframe(
    latest_repos[["repo", "stars", "forks", "language"]].sort_values("stars", ascending=False),
    hide_index=True,
)