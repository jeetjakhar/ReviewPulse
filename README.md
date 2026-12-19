# ReviewPulse

A multi-agent AI system that turns Swiggy's Google Play Store reviews into
product insights and a prioritized PRD.

> **Status:** in progress (Phase 0: setup)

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

## Folder structure

| Folder | Contents |
|---|---|
| `data/` | SQLite database (not committed) |
| `notebooks/` | Analysis notebooks |
| `agents/` | Collector, Analyst and PM agents |
| `docs/` | PRD and insights reports |

*Independent portfolio project, not affiliated with Swiggy.*
