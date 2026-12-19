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


def count_table(label, counts, total):
    """Build a table of counts and percentages from a pandas Series."""
    rows = [[name, f"{n:,}", percent(n, total)] for name, n in counts.items()]
    return table([label, "Reviews", "%"], rows)


def build_report(raw_count, kept_count, removed, stored):
    """Create the report text. `stored` is everything in the database."""
    total = len(stored)
    oldest, newest = stored["review_date"].min(), stored["review_date"].max()
    days = (newest - oldest).total_seconds() / 86_400

    removal_rows = [
        ["Collected", f"{raw_count:,}", "100.0%"],
        *[[f"Removed: {reason}", f"{n:,}", percent(n, raw_count)] for reason, n in removed.items()],
        ["**Kept**", f"**{kept_count:,}**", f"**{percent(kept_count, raw_count)}**"],
    ]

    # View 1: all reviews
    ratings = stored["score"].value_counts().reindex(range(5, 0, -1), fill_value=0)
    months = stored["review_month"].value_counts().sort_index()
    versions = stored["app_version"].value_counts().head(5)

    # View 2: unique texts
    unique = stored[stored["is_duplicate_text"] == 0]
    repeats = total - len(unique)
    ignoring_case = stored["content"].str.lower().nunique()
    text_counts = stored["content"].value_counts()
    top_texts = text_counts.head(10).rename(lambda text: text.replace("|", "\\|"))
    used_once = (text_counts == 1).sum()

    no_version = stored["app_version"].isna().sum()
    short = stored["is_short"].sum()
    hindi = stored["content"].str.contains(HINDI_SCRIPT, regex=True).sum()
    contacts = stored["content"].str.contains(f"{PHONE}|{EMAIL}", regex=True).sum()

    return f"""# Phase 1: data quality report

Source: newest Google Play reviews of Swiggy (`in.swiggy.android`, India, English setting).
Times are in Indian Standard Time.

## Latest scrape

{table(["Step", "Reviews", "Share"], removal_rows)}

Reviews in the database: **{total:,}**, from {oldest:%Y-%m-%d} to {newest:%Y-%m-%d} \
(about {days:.0f} days).

## View 1: all reviews ({total:,})

Use this view for ratings and for measuring how common an issue is.

### Rating distribution

{count_table("Stars", ratings, total)}

Average rating: **{stored["score"].mean():.2f}**

### Replies and length

- Reviews with a reply from Swiggy: **{percent(stored["has_company_reply"].sum(), total)}**
- Average length: **{stored["word_count"].mean():.1f} words**
- Median length: **{stored["word_count"].median():.0f} words**

### Reviews by month

{count_table("Month", months, total)}

### Top 5 app versions

{count_table("Version", versions, total)}

## View 2: unique texts ({len(unique):,})

Use this view for LLM labelling: each text is labelled once, then the label is joined
back to every review with that text.

- Unique texts: **{len(unique):,}** ({percent(len(unique), total)} of all reviews)
- Repeats, flagged `is_duplicate_text`: **{repeats:,}** ({percent(repeats, total)})
- Texts that appear only once: {used_once:,}
- Unique texts if capital letters were ignored: {ignoring_case:,}

### Top 10 most repeated texts

Matching is exact, so "good" and "Good" count as different texts.

{count_table("Text", top_texts, total)}

## Data issues noticed

- **Repeated text is not an error.** Different people post the same short text. Average
  rating is {stored["score"].mean():.2f} across all reviews but {unique["score"].mean():.2f} \
across unique texts, so ratings
  should always come from View 1.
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


def report(raw_count, kept_count, removed, stored):
    """Print the report and save it."""
    text = build_report(raw_count, kept_count, removed, stored)
    print("\n" + text)
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(text, encoding="utf-8")
    print(f"Report saved to {REPORT_PATH}")
