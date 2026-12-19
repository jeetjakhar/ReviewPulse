# Phase 1: data quality report

Source: newest Google Play reviews of Swiggy (`in.swiggy.android`, India, English setting).
Times are in Indian Standard Time.

## Latest scrape

| Step | Reviews | Share |
| --- | --- | --- |
| Collected | 10,000 | 100.0% |
| Removed: Same review ID | 0 | 0.0% |
| Removed: Empty review | 0 | 0.0% |
| **Kept** | **10,000** | **100.0%** |

Reviews in the database: **10,000**, from 2026-11-16 to 2026-12-18 (about 32 days).

## View 1: all reviews (10,000)

Use this view for ratings and for measuring how common an issue is.

### Rating distribution

| Stars | Reviews | % |
| --- | --- | --- |
| 5 | 5,641 | 56.4% |
| 4 | 929 | 9.3% |
| 3 | 403 | 4.0% |
| 2 | 267 | 2.7% |
| 1 | 2,760 | 27.6% |

Average rating: **3.64**

### Replies and length

- Reviews with a reply from Swiggy: **99.8%**
- Average length: **9.3 words**
- Median length: **2 words**

### Reviews by month

| Month | Reviews | % |
| --- | --- | --- |
| 2026-11 | 4,458 | 44.6% |
| 2026-12 | 5,542 | 55.4% |

### Top 5 app versions

| Version | Reviews | % |
| --- | --- | --- |
| 4.122.0 | 3,788 | 37.9% |
| 4.121.2 | 2,130 | 21.3% |
| 4.124.1 | 982 | 9.8% |
| 4.123.1 | 900 | 9.0% |
| 4.120.3 | 391 | 3.9% |

## View 2: unique texts (5,147)

Use this view for LLM labelling: each text is labelled once, then the label is joined
back to every review with that text.

- Unique texts: **5,147** (51.5% of all reviews)
- Repeats, flagged `is_duplicate_text`: **4,853** (48.5%)
- Texts that appear only once: 4,826
- Unique texts if capital letters were ignored: 5,037

### Top 10 most repeated texts

Matching is exact, so "good" and "Good" count as different texts.

| Text | Reviews | % |
| --- | --- | --- |
| good | 1,719 | 17.2% |
| nice | 407 | 4.1% |
| super | 232 | 2.3% |
| good 👍 | 219 | 2.2% |
| ok | 210 | 2.1% |
| very good | 131 | 1.3% |
| best | 127 | 1.3% |
| Good | 124 | 1.2% |
| good service | 123 | 1.2% |
| 👍 | 77 | 0.8% |

## Data issues noticed

- **Repeated text is not an error.** Different people post the same short text. Average
  rating is 3.64 across all reviews but 2.79 across unique texts, so ratings
  should always come from View 1.
- **Short reviews:** 5,879 (58.8%) have fewer than 3 words. They are
  flagged with `is_short`, not deleted.
- **Missing app version:** 1,005 (10.1%).
- **Short time window:** the data covers about 32 days, and the first and last
  months may be incomplete. This limits what can be said about long-term trends.
- **Language:** 23 reviews contain Hindi script. The scraper requests English, so
  reviews in other languages may be under-represented.
- **Contact details:** 0 reviews matched a simple phone number or email
  pattern. Any matches should be masked before text is sent to an LLM.
- **Not all customers:** Play Store reviewers choose to post, and iPhone users are missing.
