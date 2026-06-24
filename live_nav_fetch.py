"""
live_nav_fetch.py  –  Day 1 Task: Fetch Live NAV from mfapi.in
Bluestock Mutual Fund Capstone Project

Fetches live NAV for 6 key schemes and saves each as a raw CSV.
"""

import os
import requests
import pandas as pd
from datetime import datetime

# ─────────────────────────────────────────────
# SCHEMES TO FETCH  (Task 4 + Task 5)
# ─────────────────────────────────────────────
SCHEMES = {
    125497: "HDFC Top 100 Direct",
    119551: "SBI Bluechip Direct",
    120503: "ICICI Prudential Bluechip Direct",
    118632: "Nippon India Large Cap Direct",
    119092: "Axis Bluechip Direct",
    120841: "Kotak Bluechip Direct",
}

RAW_DIR  = os.path.join(os.path.dirname(__file__), "data", "raw")
BASE_URL = "https://api.mfapi.in/mf"


def fetch_nav(amfi_code: int, scheme_name: str) -> pd.DataFrame | None:
    """Fetch full NAV history for a scheme and return as DataFrame."""
    url = f"{BASE_URL}/{amfi_code}"
    print(f"  Fetching [{amfi_code}] {scheme_name} …", end=" ")

    try:
        response = requests.get(url, timeout=15)
        response.raise_for_status()
        data = response.json()

        meta = data.get("meta", {})
        nav_data = data.get("data", [])

        if not nav_data:
            print("❌  No data returned")
            return None

        df = pd.DataFrame(nav_data)
        df.columns = ["date", "nav"]
        df["amfi_code"]   = amfi_code
        df["scheme_name"] = scheme_name
        df["fund_house"]  = meta.get("fund_house", "")
        df["scheme_type"] = meta.get("scheme_type", "")
        df["scheme_category"] = meta.get("scheme_category", "")
        df["fetched_at"]  = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Reorder columns
        df = df[["amfi_code", "scheme_name", "fund_house", "scheme_type",
                 "scheme_category", "date", "nav", "fetched_at"]]

        # Clean NAV
        df["nav"] = pd.to_numeric(df["nav"], errors="coerce")
        df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y", errors="coerce")
        df = df.sort_values("date").reset_index(drop=True)

        print(f"✔  {len(df):,} records  |  Latest NAV: {df.iloc[-1]['nav']}  ({df.iloc[-1]['date'].date()})")
        return df

    except requests.exceptions.ConnectionError:
        print("❌  Connection error (check internet)")
        return None
    except requests.exceptions.Timeout:
        print("❌  Request timed out")
        return None
    except Exception as e:
        print(f"❌  Error: {e}")
        return None


def save_to_csv(df: pd.DataFrame, amfi_code: int):
    """Save a DataFrame to data/raw/ with a consistent filename."""
    filename = f"live_nav_{amfi_code}.csv"
    path = os.path.join(RAW_DIR, filename)
    df.to_csv(path, index=False)
    print(f"     💾  Saved → {path}")


def main():
    print("=" * 65)
    print("  BLUESTOCK MF  –  Live NAV Fetch (mfapi.in)")
    print("=" * 65)

    all_frames = []

    for amfi_code, scheme_name in SCHEMES.items():
        df = fetch_nav(amfi_code, scheme_name)
        if df is not None:
            save_to_csv(df, amfi_code)
            all_frames.append(df)

    if all_frames:
        combined = pd.concat(all_frames, ignore_index=True)
        combined_path = os.path.join(RAW_DIR, "live_nav_all_schemes.csv")
        combined.to_csv(combined_path, index=False)
        print(f"\n  ✔  Combined file saved → {combined_path}")
        print(f"     Total records: {len(combined):,}")

        # Summary table
        summary = combined.groupby(["amfi_code", "scheme_name"]).agg(
            records=("nav", "count"),
            latest_date=("date", "max"),
            latest_nav=("nav", "last"),
        ).reset_index()
        print("\n  Summary:")
        print(summary.to_string(index=False))
    else:
        print("\n  ⚠  No data fetched. Will use local nav_history.csv as fallback.")

    print("\n" + "=" * 65)
    print("  Live NAV Fetch COMPLETE")
    print("=" * 65)


if __name__ == "__main__":
    main()
