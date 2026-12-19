"""Step 3: store cleaned reviews in SQLite."""

import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "reviews.db"

# Phase 2 will add a separate labels table linked by review_id
CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS reviews (
    review_id         TEXT PRIMARY KEY,
    content           TEXT NOT NULL,
    score             INTEGER NOT NULL,
    thumbs_up         INTEGER,
    app_version       TEXT,
    review_date       TEXT,
    review_month      TEXT,
    word_count        INTEGER,
    is_short          INTEGER,  -- 1 = true, 0 = false
    has_company_reply INTEGER,  -- 1 = true, 0 = false
    reply_content     TEXT,
    replied_at        TEXT,
    scraped_at        TEXT
)
"""

COLUMNS = [
    "review_id", "content", "score", "thumbs_up", "app_version",
    "review_date", "review_month", "word_count", "is_short",
    "has_company_reply", "reply_content", "replied_at", "scraped_at",
]


def to_db_rows(df):
    """Convert a cleaned table to plain values that SQLite understands."""
    out = df[COLUMNS].copy()
    for column in ("review_date", "replied_at", "scraped_at"):
        out[column] = out[column].dt.strftime("%Y-%m-%d %H:%M:%S")
    for column in ("is_short", "has_company_reply"):
        out[column] = out[column].astype(int)
    out = out.astype(object)
    out = out.where(out.notna() & (out != ""), None)  # missing values -> NULL
    return out.values.tolist()


def store(df, db_path=DB_PATH):
    """Add new reviews and return how many were added."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    placeholders = ", ".join("?" * len(COLUMNS))
    insert = f"INSERT OR IGNORE INTO reviews ({', '.join(COLUMNS)}) VALUES ({placeholders})"

    with closing(sqlite3.connect(db_path)) as connection, connection:
        connection.execute(CREATE_TABLE)
        # Also skip text already stored by an earlier run
        stored = {row[0] for row in connection.execute("SELECT content FROM reviews")}
        new = df[~df["content"].isin(stored)]
        before = connection.total_changes
        connection.executemany(insert, to_db_rows(new))
        return connection.total_changes - before


def load(db_path=DB_PATH):
    """Read every stored review into a pandas table."""
    with closing(sqlite3.connect(db_path)) as connection:
        return pd.read_sql_query(
            "SELECT * FROM reviews", connection, parse_dates=["review_date", "replied_at"]
        )
