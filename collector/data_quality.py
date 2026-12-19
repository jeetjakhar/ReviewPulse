"""Step 4: print a data quality report and save it to docs/."""

from pathlib import Path

REPORT_PATH = Path(__file__).resolve().parent.parent / "docs" / "phase1_data_quality.md"

PHONE = r"(?<!\d)(?:\+?91[\s-]?)?[6-9]\d{9}(?!\d)"
EMAIL = r"[\w.+-]+@[\w-]+\.\w+"
HINDI_SCRIPT = r"[\u0900-\u097F]"


def percent(part, whole):
    return f"{100 * part / whole:.1f}%" if whole else "n/a"


def table(headers, rows):
    """Build a Markdown table."""
    lines = [headers, ["---"] * len(headers), *rows]
    return "\n".join("| " + " | ".join(map(str, line)) + " |" for line in lines)


def build_report(raw_count, kept_count, unique, removed, stored):
    """Create the report text. `stored` is everything in the database."""
    total = len(stored)
    oldest, newest = stored["review_date"].min(), stored["review_date"].max()
    days = (newest - oldest).total_seconds() / 86_400

    removal_rows = [
        ["Collected", f"{raw_count:,}", "100.0%"],
        *[[f"Removed: {reason}", f"{n:,}", percent(n, raw_count)] for reason, n in removed.items()],
        ["Total removed", f"{raw_count - kept_count:,}", percent(raw_count - kept_count, raw_count)],
        ["**Kept**", f"**{kept_count:,}**", f"**{percent(kept_count, raw_count)}**"],
    ]

    ratings = []
    for star in range(5, 0, -1):
        n, n_before = (stored["score"] == star).sum(), (unique["score"] == star).sum()
        ratings.append([
            f"{star} star", f"{n:,}", percent(n, total),
            f"{n_before:,}", percent(n_before, len(unique)),
        ])
    ratings.append([
        "Average", f"{stored['score'].mean():.2f}", "",
        f"{unique['score'].mean():.2f}", "",
    ])

    versions = stored["app_version"].value_counts().head(5)
    version_rows = [[v, f"{n:,}", percent(n, total)] for v, n in versions.items()]
    months = stored["review_month"].value_counts().sort_index()
    month_rows = [[m, f"{n:,}"] for m, n in months.items()]

    before_avg, after_avg = unique["score"].mean(), stored["score"].mean()
    no_version = stored["app_version"].isna().sum()
    short = stored["is_short"].sum()
    hindi = stored["content"].str.contains(HINDI_SCRIPT, regex=True).sum()
    contacts = stored["content"].str.contains(f"{PHONE}|{EMAIL}", regex=True).sum()

    return f"""# Phase 1: data quality report

Source: newest Google Play reviews of Swiggy (`in.swiggy.android`, India, English setting).
Times are in Indian Standard Time.

## Reviews in the latest scrape

{table(["Step", "Reviews", "Share"], removal_rows)}

Reviews in the database: **{total:,}**. The sections below describe these reviews.

## Date range

{oldest:%Y-%m-%d} to {newest:%Y-%m-%d} (about {days:.0f} days)

{table(["Month", "Reviews"], month_rows)}

## Rating distribution

"Before" is the latest scrape before duplicate text was removed.

{table(["Rating", "Database", "%", "Before", "% before"], ratings)}

## Replies and length

- Reviews with a reply from Swiggy: **{percent(stored["has_company_reply"].sum(), total)}** \
(before duplicate text was removed: {percent((unique["reply_content"] != "").sum(), len(unique))})
- Average length: **{stored["word_count"].mean():.1f} words**
- Median length: **{stored["word_count"].median():.0f} words**

## Top 5 app versions

{table(["Version", "Reviews", "%"], version_rows)}

## Data issues noticed

- **Duplicate removal changes the ratings.** Different people often post the same short
  text, such as "good". Removing repeats moved the average rating from
  {before_avg:.2f} to {after_avg:.2f}. Use the "before" figures to describe overall ratings.
- **Short reviews:** {short:,} ({percent(short, total)}) have fewer than 3 words. They are
  flagged with `is_short`, not deleted.
- **Missing app version:** {no_version:,} ({percent(no_version, total)}).
- **Short time window:** the data covers about {days:.0f} days, and the first and last
  months may be incomplete. This limits what can be said about long-term trends.
- **Language:** {hindi:,} reviews contain Hindi script. The scraper requests English, so
  reviews in other languages may be under-represented.
- **Contact details:** {contacts:,} reviews matched a simple phone number or email
  pattern. Any matches should be masked before text is sent to an LLM.
- **Not all customers:** Play Store reviewers choose to post, and iPhone users are missing.
"""


def report(raw_count, kept_count, unique, removed, stored):
    """Print the report and save it."""
    text = build_report(raw_count, kept_count, unique, removed, stored)
    print("\n" + text)
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(text, encoding="utf-8")
    print(f"Report saved to {REPORT_PATH}")
