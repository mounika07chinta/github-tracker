"""Turn the traffic data into facts with Python, then have an LLM write a short summary."""
import os

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")

RULES = """You write a short weekly report about a developer's GitHub activity.
Rules:
- Use ONLY the numbers in FACTS. Never invent, estimate or calculate new numbers.
- Write 3 to 5 bullet points: which repo got the most attention, what changed
  compared with the previous week, and one practical suggestion
  (for example, share a repo on LinkedIn or improve a README).
- If clones are much higher than views, say that clones include automated ones
  (deployment platforms and bots), so views are the better measure of real visitors.
- Keep it under 120 words. Friendly, plain English."""


def weekly_facts(traffic):
    """Compare the last 7 days with the 7 days before, per repo and metric."""
    end = traffic["date"].max()
    last_week = traffic[traffic["date"] > end - pd.Timedelta(days=7)]
    prev_week = traffic[
        (traffic["date"] <= end - pd.Timedelta(days=7))
        & (traffic["date"] > end - pd.Timedelta(days=14))
    ]
    table = pd.DataFrame({
        "last_7_days": last_week.groupby(["repo", "metric"])["count"].sum(),
        "previous_7_days": prev_week.groupby(["repo", "metric"])["count"].sum(),
    }).fillna(0).astype(int)
    table["change"] = table["last_7_days"] - table["previous_7_days"]
    return table.reset_index(), end


def facts_text(table, end, followers, stars):
    """Write the facts as plain text lines for the LLM."""
    lines = [f"Week ending {end:%b %d, %Y}. Followers: {followers}. Total stars: {stars}."]
    for row in table.itertuples():
        lines.append(
            f"- {row.repo} {row.metric}: {row.last_7_days} in the last 7 days "
            f"(previous 7 days: {row.previous_7_days}, change {row.change:+d})"
        )
    return "\n".join(lines)


@st.cache_data(ttl=86400)
def ai_summary(facts):
    """Ask the LLM for a summary. Cached for a day, so repeat clicks don't use the API."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        return "⚠️ GROQ_API_KEY is not set, so the AI summary is turned off."
    client = Groq(api_key=api_key)
    response = client.chat.completions.create(
        model=MODEL,
        temperature=0.3,
        max_completion_tokens=2048,
        messages=[
            {"role": "system", "content": RULES},
            {"role": "user", "content": f"FACTS:\n{facts}"},
        ],
    )
    choice = response.choices[0]
    if choice.finish_reason == "length":
        return "⚠️ The summary was cut off. Please try again."
    return choice.message.content