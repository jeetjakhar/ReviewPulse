"""Run all of Phase 1: scrape -> clean -> store -> report.

python run_phase1.py                 scrape new reviews and process them
python run_phase1.py --skip-scrape   re-process the latest saved raw file
"""

import argparse
import sys

from collector import clean_reviews, data_quality, database, scrape_reviews

# Let the Windows terminal print emojis and Hindi text
sys.stdout.reconfigure(encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Collect and store Swiggy reviews")
    parser.add_argument("--skip-scrape", action="store_true", help="use the latest raw file")
    args = parser.parse_args()

    print("1/4 Scraping reviews...")
    if args.skip_scrape:
        raw_path = scrape_reviews.latest_raw_path()
    else:
        raw_path = scrape_reviews.scrape()
    print(f"Raw file: {raw_path}")

    print("2/4 Cleaning...")
    raw = clean_reviews.load_raw(raw_path)
    cleaned, unique, removed = clean_reviews.clean(raw)

    print("3/4 Storing in SQLite...")
    added = database.store(cleaned)
    print(f"Added {added:,} new reviews")

    print("4/4 Writing the data quality report...")
    data_quality.report(len(raw), len(cleaned), unique, removed, database.load())


if __name__ == "__main__":
    main()
