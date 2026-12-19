# ReviewPulse

A multi-agent AI system that turns Swiggy's Google Play Store reviews into
product insights and a prioritized PRD.

> **Status:** in progress (Phase 1 of 5 complete: data collection)

## Planned pipeline

1. **Collector agent** - scrapes and cleans reviews, stores them in SQLite
2. **Analyst agent** - finds sentiment, themes and trends
3. **PM agent** - scores themes with RICE, drafts a PRD and a weekly report
4. **Dashboard** - presents the results in Streamlit

## Tech stack

Python, Google Gemini (free tier), pandas, SQLite, CrewAI, Streamlit

## Setup (Windows PowerShell)

Requires 64-bit Python 3.12.

```powershell
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
Copy-Item .env.example .env   # then add your Gemini API key to .env
python test_setup.py
```

If PowerShell blocks the activate script, run
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` and try again.

## Phase 1: collect the reviews

```powershell
.venv\Scripts\activate
python run_phase1.py
```

This downloads up to 10,000 of the newest reviews, cleans them, stores them in
`data/reviews.db` and writes a [data quality report](docs/phase1_data_quality.md).
Running it again adds only new reviews.

Reviews that repeat the same text (such as "good") are kept, because they come from
different people, and flagged with `is_duplicate_text`.

To re-process the last download without scraping again:

```powershell
python run_phase1.py --skip-scrape
```

Reviewer names and profile pictures are never saved.

## Folder structure

| Folder | Contents |
|---|---|
| `collector/` | Phase 1 code: scrape, clean, store, report |
| `data/` | Raw CSV files and SQLite database (not committed) |
| `notebooks/` | Analysis notebooks |
| `agents/` | Collector, Analyst and PM agents |
| `docs/` | PRD and insights reports |

*Independent portfolio project, not affiliated with Swiggy.*
