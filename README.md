# 📈 GitHub Tracker — Automated GitHub Analytics Pipeline

![Python](https://img.shields.io/badge/Python-3.13-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-dashboard-red)
![SQLite](https://img.shields.io/badge/SQLite-database-lightgrey)
![License](https://img.shields.io/badge/License-MIT-green)
[![Daily data collection](https://github.com/mounika07chinta/github-tracker/actions/workflows/collect.yml/badge.svg)](https://github.com/mounika07chinta/github-tracker/actions/workflows/collect.yml)

**🌐 Live dashboard:** [mounika-repo-tracker.streamlit.app](https://mounika-repo-tracker.streamlit.app)

GitHub only keeps **14 days** of repository traffic data. This project builds an **automated data pipeline** that collects my GitHub stats every day, stores them in a **SQLite database**, and shows the full history on a **live dashboard** — with an **AI-written weekly summary** based on numbers calculated in Python.

![Dashboard](images/dashboard.jpeg)

---

## ✨ Features

- 🔄 **Automated daily pipeline** — GitHub Actions runs the collector every night, even when my laptop is off
- 🗄️ **Long-term history** — stores traffic that GitHub deletes after 14 days
- 📊 **Interactive dashboard** — daily traffic trends, repo comparison and per-repo details
- 🤖 **AI weekly summary** — Python calculates week-over-week changes; an LLM (Groq) only writes the text
- 🔒 **Privacy by design** — only public repos are stored, and the token is read-only

![Traffic charts](images/traffic.jpeg)

---

## 🏗️ How It Works

```mermaid
flowchart LR
    A[GitHub Actions<br/>daily schedule] --> B[collect.py]
    B --> C[GitHub REST API]
    C --> B
    B --> D[(SQLite database)]
    D --> E[Commit to repo]
    E --> F[Streamlit Cloud<br/>auto-redeploy]
    F --> G[Dashboard]
    G --> H[insights.py<br/>Python facts → Groq LLM]
```

1. **Collect:** every day, GitHub Actions runs `collect.py`, which calls the GitHub REST API for profile stats, repos, and 14 days of views and clones.
2. **Store:** data is saved to SQLite with `INSERT OR REPLACE`, so overlapping 14-day windows never create duplicates.
3. **Publish:** the workflow commits the updated database, and Streamlit Cloud redeploys automatically.
4. **Summarize:** Python compares the last 7 days with the previous 7 days, and the LLM turns those facts into a short report.

![Repo details](images/repo-details.jpeg)

---

## 🗄️ Database Schema

| Table | Primary key | What it stores |
|---|---|---|
| `profile_snapshots` | date | followers, following, public repo count |
| `repo_snapshots` | date, repo | stars, forks, language |
| `traffic` | date, repo, metric | daily views and clones (total and unique) |

---

## 🧠 Engineering Decisions

| Decision | Why |
|---|---|
| **Idempotent upserts** (`INSERT OR REPLACE` + composite primary keys) | The collector can run any number of times without creating duplicate rows |
| **Public repos only** | The database lives in a public repo, so private repo names are never stored |
| **Fine-grained, read-only token** | Least privilege: the token can read traffic but cannot change anything |
| **Python calculates, LLM writes** | Prevents the LLM from inventing or miscalculating numbers (the facts are shown next to the summary) |
| **UTC dates** | Matches GitHub's traffic timestamps, so days line up correctly |
| **Cached AI summary (24 h)** | The dashboard is public, so caching protects the free API quota |

---

## 🛠️ Tech Stack

**Python** · **GitHub REST API** · **SQLite** · **pandas** · **GitHub Actions** · **Streamlit** · **Altair** · **Groq LLM API** · **Streamlit Community Cloud**

---

## 📁 Project Structure

```
github-tracker/
├── .github/workflows/
│   └── collect.yml     # Daily scheduled pipeline
├── data/
│   └── github_tracker.db
├── images/             # README screenshots
├── app.py              # Streamlit dashboard
├── collect.py          # Pipeline: API → database
├── database.py         # SQLite schema and save functions
├── github_api.py       # GitHub API client
├── insights.py         # Weekly facts (Python) + AI summary (LLM)
├── requirements.txt
└── .env.example
```

---

## 🚀 Run Locally

```bash
git clone https://github.com/mounika07chinta/github-tracker.git
cd github-tracker
python -m venv venv
venv\Scripts\activate        # Windows  (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and add:
- a **fine-grained GitHub token** with read-only **Administration** and **Contents** permissions
- your GitHub username
- a free [Groq](https://console.groq.com) API key (optional, for the AI summary)

Then run:

```bash
python collect.py
streamlit run app.py
```

---

## ⚠️ Limitations

- **Clones include automated ones** (deployment platforms, bots), so views are the better measure of real visitors.
- History starts from the first run; earlier traffic can't be recovered once GitHub deletes it.
- The AI only sees numbers, so its suggestions can miss context (for example, suggesting a better README for a repo that already has one).
- GitHub may pause scheduled workflows in repositories with no activity for a long time.

## 🔮 Future Improvements

- Track referrers (where visitors come from) and popular pages
- Add an EDA notebook once more history is collected
- Forecast traffic trends
- Add automated tests for the pipeline

---

## 🙏 Credits

Inspired by [GitPulse](https://github.com/KalyanM45/GitPulse) from [AI-Project-Gallery](https://github.com/KalyanM45/AI-Project-Gallery). GitPulse is a full-stack Next.js + FastAPI app; this is an independent, all-Python version focused on data engineering, automation and analytics.

## 📄 License

MIT

---

**Built by Mounika Chinta** · [GitHub](https://github.com/mounika07chinta)