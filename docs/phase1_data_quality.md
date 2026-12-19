# Phase 1: data quality report

Source: newest Google Play reviews of Swiggy (`in.swiggy.android`, India, English setting).
Times are in Indian Standard Time.

## Reviews in the latest scrape

| Step | Reviews | Share |
| --- | --- | --- |
| Collected | 10,000 | 100.0% |
| Removed: Same review ID | 0 | 0.0% |
| Removed: Empty review | 0 | 0.0% |
| Removed: Exact duplicate text | 4,853 | 48.5% |
| Total removed | 4,853 | 48.5% |
| **Kept** | **5,147** | **51.5%** |

Reviews in the database: **5,147**. The sections below describe these reviews.

## Date range

2026-11-16 to 2026-12-18 (about 32 days)

| Month | Reviews |
| --- | --- |
| 2026-11 | 2,446 |
| 2026-12 | 2,701 |

## Rating distribution

"Before" is the latest scrape before duplicate text was removed.

| Rating | Database | % | Before | % before |
| --- | --- | --- | --- | --- |
| 5 star | 1,947 | 37.8% | 5,641 | 56.4% |
| 4 star | 298 | 5.8% | 929 | 9.3% |
| 3 star | 179 | 3.5% | 403 | 4.0% |
| 2 star | 191 | 3.7% | 267 | 2.7% |
| 1 star | 2,532 | 49.2% | 2,760 | 27.6% |
| Average | 2.79 |  | 3.64 |  |

## Replies and length

- Reviews with a reply from Swiggy: **99.7%** (before duplicate text was removed: 99.8%)
- Average length: **16.8 words**
- Median length: **6 words**

## Top 5 app versions

| Version | Reviews | % |
| --- | --- | --- |
| 4.122.0 | 1,820 | 35.4% |
| 4.121.2 | 1,125 | 21.9% |
| 4.123.1 | 433 | 8.4% |
| 4.124.1 | 432 | 8.4% |
| 4.120.3 | 199 | 3.9% |

## Data issues noticed

- **Duplicate removal changes the ratings.** Different people often post the same short
  text, such as "good". Removing repeats moved the average rating from
  3.64 to 2.79. Use the "before" figures to describe overall ratings.
- **Short reviews:** 1,187 (23.1%) have fewer than 3 words. They are
  flagged with `is_short`, not deleted.
- **Missing app version:** 712 (13.8%).
- **Short time window:** the data covers about 32 days, and the first and last
  months may be incomplete. This limits what can be said about long-term trends.
- **Language:** 23 reviews contain Hindi script. The scraper requests English, so
  reviews in other languages may be under-represented.
- **Contact details:** 0 reviews matched a simple phone number or email
  pattern. Any matches should be masked before text is sent to an LLM.
- **Not all customers:** Play Store reviewers choose to post, and iPhone users are missing.
