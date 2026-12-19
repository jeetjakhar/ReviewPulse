"""Step 1: download Swiggy reviews from the Play Store into a raw CSV file."""

import random
import re
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
from google_play_scraper import Sort, reviews
from google_play_scraper.exceptions import ReviewPageError

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"

APP_ID = "in.swiggy.android"
TARGET_REVIEWS = 10_000
PAGE_SIZE = 200
MAX_RETRIES = 3

# Store every time in Indian time, whatever the computer's own time zone is
IST = timezone(timedelta(hours=5, minutes=30))
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


def to_ist(value):
    """Convert the scraper's local datetime to an Indian-time string."""
    return value.astimezone(IST).strftime(DATE_FORMAT) if value else None


def hide_name(reply, user_name):
    """Replace the reviewer's name if a reply greets them by it ("Hi Asha")."""
    if not reply or not user_name or not user_name.strip():
        return reply
    names = [re.escape(user_name.strip()), re.escape(user_name.split()[0])]
    pattern = rf"^(\s*(?:hi|hello|hey|dear)[\s,]+)(?:{'|'.join(names)})(?!\w)"
    return re.sub(pattern, r"\1[name]", reply, flags=re.IGNORECASE)


def to_safe_row(review, scraped_at):
    """Keep only the fields we need. userName and userImage are never saved."""
    return {
        "reviewId": review["reviewId"],
        "content": review["content"],
        "score": review["score"],
        "thumbsUpCount": review["thumbsUpCount"],
        "appVersion": review["appVersion"],
        "at": to_ist(review["at"]),
        "replyContent": hide_name(review["replyContent"], review["userName"]),
        "repliedAt": to_ist(review["repliedAt"]),
        "scrapedAt": scraped_at,
    }


def fetch_page(token):
    """Fetch one page, retrying up to MAX_RETRIES times if it fails."""
    partial = []  # reviews received before a page failed part-way
    for attempt in range(MAX_RETRIES + 1):
        try:
            page, next_token = reviews(
                APP_ID,
                lang="en",
                country="in",
                sort=Sort.NEWEST,
                count=PAGE_SIZE,
                continuation_token=token,
            )
            return partial + page, next_token
        except Exception as error:
            if isinstance(error, ReviewPageError):
                # Keep what arrived and resume from where the page stopped
                partial += error.reviews
                token = error.continuation_token
            if attempt == MAX_RETRIES:
                if partial:
                    return partial, token
                raise
            wait = 5 * (attempt + 1)
            print(f"  Page failed ({error}). Retry {attempt + 1}/{MAX_RETRIES} in {wait}s")
            time.sleep(wait)


def new_raw_path():
    """Name the file by date; add the time if today's file already exists."""
    now = datetime.now(IST)
    path = RAW_DIR / f"reviews_raw_{now:%Y-%m-%d}.csv"
    if path.exists():
        path = RAW_DIR / f"reviews_raw_{now:%Y-%m-%d_%H%M%S}.csv"
    return path


def latest_raw_path():
    """Return the most recently saved raw file."""
    files = sorted(RAW_DIR.glob("reviews_raw_*.csv"), key=lambda p: p.stat().st_mtime)
    if not files:
        raise FileNotFoundError("No raw file found. Run without --skip-scrape first.")
    return files[-1]


def scrape(target=TARGET_REVIEWS):
    """Download up to `target` newest reviews and return the raw CSV's path."""
    scraped_at = datetime.now(IST).strftime(DATE_FORMAT)
    rows, token = [], None

    while len(rows) < target:
        try:
            page, token = fetch_page(token)
        except Exception as error:
            if not rows:
                raise
            print(f"  WARNING: stopped early, keeping {len(rows):,} reviews ({error})")
            break
        rows += [to_safe_row(review, scraped_at) for review in page]
        print(f"Fetched {min(len(rows), target):,} / {target:,}", flush=True)
        if token is None or token.token is None:
            print("No more reviews available.")
            break
        if len(rows) < target:
            time.sleep(random.uniform(1, 2))  # be polite to the server

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    path = new_raw_path()
    # utf-8-sig is UTF-8 with a marker that lets Excel show Hindi and emojis
    pd.DataFrame(rows[:target]).to_csv(path, index=False, encoding="utf-8-sig")
    return path
