"""Phase 0 check: confirms Python, the Play Store scraper and Gemini all work.

Run with:  python test_setup.py
"""

import os
import struct
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
APP_ID = "in.swiggy.android"
DEFAULT_MODEL = "gemini-3.5-flash-lite"

# Let the Windows terminal print emojis and Hindi text
sys.stdout.reconfigure(encoding="utf-8")


def check_python():
    """Streamlit's dependencies need 64-bit Python."""
    bits = struct.calcsize("P") * 8
    if bits != 64:
        raise RuntimeError(f"Python is {bits}-bit; a 64-bit version is required")
    return f"Python {sys.version.split()[0]}, {bits}-bit"


def check_scraper():
    """Fetch a few recent Swiggy reviews."""
    from google_play_scraper import Sort, reviews

    result, _ = reviews(APP_ID, lang="en", country="in", sort=Sort.NEWEST, count=5)
    if not result:
        raise RuntimeError("the scraper returned no reviews")
    sample = (result[0]["content"] or "").replace("\n", " ")[:80]
    return f"{len(result)} reviews fetched, e.g. {result[0]['score']}/5: {sample}"


def check_gemini():
    """Send one tiny prompt to Gemini."""
    from dotenv import load_dotenv
    from google import genai

    load_dotenv(PROJECT_ROOT / ".env", encoding="utf-8")
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is empty; add your key to .env")

    model = os.getenv("GEMINI_MODEL", DEFAULT_MODEL)
    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=model, contents="Reply with exactly one word: ready"
        )
    except Exception as error:
        # Make sure the key can never appear in an error message
        message = str(error).replace(api_key, "<hidden>")
        raise RuntimeError(message) from None
    if not response.text:
        raise RuntimeError(f"{model} returned an empty reply")
    return f"{model} replied: {response.text.strip()}"


def main():
    checks = {
        "Python": check_python,
        "Scraper": check_scraper,
        "Gemini": check_gemini,
    }
    failures = 0
    for name, check in checks.items():
        try:
            print(f"[PASS] {name}: {check()}")
        except Exception as error:
            failures += 1
            print(f"[FAIL] {name}: {error}")

    print("\nSetup complete." if not failures else f"\n{failures} check(s) failed.")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
