"""Step 2: clean the raw reviews and add helper columns."""

import pandas as pd

SHORT_REVIEW_WORDS = 3  # reviews with fewer words than this are flagged

# Raw column name -> database column name
COLUMN_NAMES = {
    "reviewId": "review_id",
    "thumbsUpCount": "thumbs_up",
    "appVersion": "app_version",
    "at": "review_date",
    "replyContent": "reply_content",
    "repliedAt": "replied_at",
    "scrapedAt": "scraped_at",
}


def load_raw(path):
    """Read a raw CSV as text, so a review saying "NA" isn't seen as missing."""
    return pd.read_csv(path, encoding="utf-8-sig", dtype=str, keep_default_na=False)


def normalize_spaces(column):
    """Collapse repeated spaces and line breaks; emojis and Hindi are untouched."""
    return column.str.split().str.join(" ")


def clean(raw):
    """Return (cleaned reviews, unique non-empty reviews, removal counts)."""
    df = raw.rename(columns=COLUMN_NAMES)
    df["content"] = normalize_spaces(df["content"])
    df["reply_content"] = normalize_spaces(df["reply_content"])
    df["score"] = df["score"].astype(int)
    df["thumbs_up"] = pd.to_numeric(df["thumbs_up"], errors="coerce").fillna(0).astype(int)
    for column in ("review_date", "replied_at", "scraped_at"):
        df[column] = pd.to_datetime(df[column].replace("", None))

    removed = {}

    # Oldest first, so the earliest copy of any duplicate text is the one kept
    df = df.sort_values(["review_date", "review_id"])
    before = len(df)
    df = df.drop_duplicates("review_id")
    removed["Same review ID"] = before - len(df)

    before = len(df)
    df = df[df["content"] != ""]
    removed["Empty review"] = before - len(df)
    unique = df.copy()  # used to measure the effect of the next step

    before = len(df)
    df = df.drop_duplicates("content").copy()
    removed["Exact duplicate text"] = before - len(df)

    df["word_count"] = df["content"].str.split().str.len()
    df["is_short"] = df["word_count"] < SHORT_REVIEW_WORDS
    df["has_company_reply"] = df["reply_content"] != ""
    df["review_month"] = df["review_date"].dt.strftime("%Y-%m")
    return df.reset_index(drop=True), unique, removed
