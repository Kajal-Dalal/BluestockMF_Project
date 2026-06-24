"""
data_cleaning.py  –  Day 2 Task: Clean All Datasets & Load into SQLite
Bluestock Mutual Fund Capstone Project
"""

import os
import sqlite3
import pandas as pd
import numpy as np
import warnings

# sqlalchemy is optional – sqlite3 (built-in) is used as the primary engine
try:
    from sqlalchemy import create_engine, text
    HAS_SQLALCHEMY = True
except ImportError:
    HAS_SQLALCHEMY = False

warnings.filterwarnings("ignore")

RAW_DIR  = os.path.join(os.path.dirname(__file__), "data", "raw")
PROC_DIR = os.path.join(os.path.dirname(__file__), "data", "processed")
DB_PATH  = os.path.join(os.path.dirname(__file__), "bluestock_mf.db")

os.makedirs(PROC_DIR, exist_ok=True)


# ══════════════════════════════════════════════════════════════
#  TASK 1 – Clean nav_history
# ══════════════════════════════════════════════════════════════
def clean_nav_history() -> pd.DataFrame:
    print("\n[1/8] Cleaning nav_history …")
    df = pd.read_csv(os.path.join(RAW_DIR, "02_nav_history.csv"))
    before = len(df)

    # Parse dates
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"])

    # Remove duplicates
    df = df.drop_duplicates(subset=["amfi_code", "date"])

    # Sort
    df = df.sort_values(["amfi_code", "date"]).reset_index(drop=True)

    # Forward-fill missing NAV for holidays/weekends per fund
    df = df.set_index("date")
    filled = []
    for code, grp in df.groupby("amfi_code"):
        grp_full = grp.resample("B").ffill()   # business day frequency, forward fill
        grp_full["amfi_code"] = code
        filled.append(grp_full)
    df = pd.concat(filled).reset_index()
    df = df.rename(columns={"index": "date"})

    # Validate NAV > 0
    invalid = df[df["nav"] <= 0]
    if len(invalid):
        print(f"   ⚠  Removing {len(invalid)} rows where NAV <= 0")
        df = df[df["nav"] > 0]

    after = len(df)
    out = os.path.join(PROC_DIR, "02_nav_history_clean.csv")
    df.to_csv(out, index=False)
    print(f"   ✔  {before:,} → {after:,} rows  |  Saved: {out}")
    return df


# ══════════════════════════════════════════════════════════════
#  TASK 2 – Clean investor_transactions
# ══════════════════════════════════════════════════════════════
def clean_investor_transactions() -> pd.DataFrame:
    print("\n[2/8] Cleaning investor_transactions …")
    df = pd.read_csv(os.path.join(RAW_DIR, "08_investor_transactions.csv"))
    before = len(df)

    # Fix date formats
    df["transaction_date"] = pd.to_datetime(df["transaction_date"], errors="coerce")
    df = df.dropna(subset=["transaction_date"])

    # Standardise transaction_type
    mapping = {
        "sip": "SIP", "lumpsum": "Lumpsum", "redemption": "Redemption",
        "SIP": "SIP", "Lumpsum": "Lumpsum", "Redemption": "Redemption",
        "LUMPSUM": "Lumpsum", "REDEMPTION": "Redemption",
    }
    df["transaction_type"] = df["transaction_type"].str.strip().map(mapping).fillna(df["transaction_type"])

    # Validate amount > 0
    invalid = df[df["amount_inr"] <= 0]
    if len(invalid):
        print(f"   ⚠  Removing {len(invalid)} rows where amount_inr <= 0")
        df = df[df["amount_inr"] > 0]

    # Validate KYC enum
    valid_kyc = {"Verified", "Pending"}
    bad_kyc = df[~df["kyc_status"].isin(valid_kyc)]
    if len(bad_kyc):
        print(f"   ⚠  {len(bad_kyc)} rows with unexpected kyc_status values")

    # Remove duplicates
    df = df.drop_duplicates()

    after = len(df)
    out = os.path.join(PROC_DIR, "08_investor_transactions_clean.csv")
    df.to_csv(out, index=False)
    print(f"   ✔  {before:,} → {after:,} rows  |  Saved: {out}")
    return df


# ══════════════════════════════════════════════════════════════
#  TASK 3 – Clean scheme_performance
# ══════════════════════════════════════════════════════════════
def clean_scheme_performance() -> pd.DataFrame:
    print("\n[3/8] Cleaning scheme_performance …")
    df = pd.read_csv(os.path.join(RAW_DIR, "07_scheme_performance.csv"))

    return_cols = ["return_1yr_pct", "return_3yr_pct", "return_5yr_pct",
                   "benchmark_3yr_pct", "alpha", "beta", "sharpe_ratio",
                   "sortino_ratio", "std_dev_ann_pct", "max_drawdown_pct"]

    # Coerce all return columns to numeric
    for col in return_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")
        n_bad = df[col].isnull().sum()
        if n_bad:
            print(f"   ⚠  '{col}' has {n_bad} non-numeric values (set to NaN)")

    # Flag expense_ratio anomalies
    bad_exp = df[(df["expense_ratio_pct"] < 0.1) | (df["expense_ratio_pct"] > 2.5)]
    if len(bad_exp):
        print(f"   ⚠  {len(bad_exp)} rows with expense_ratio outside 0.1–2.5%:")
        print(bad_exp[["scheme_name", "expense_ratio_pct"]].to_string(index=False))

    out = os.path.join(PROC_DIR, "07_scheme_performance_clean.csv")
    df.to_csv(out, index=False)
    print(f"   ✔  {len(df)} rows  |  Saved: {out}")
    return df


# ══════════════════════════════════════════════════════════════
#  Clean Remaining Datasets (light cleaning)
# ══════════════════════════════════════════════════════════════
def clean_remaining(dfs_raw: dict) -> dict:
    cleaned = {}

    date_cols = {
        "fund_master":          "launch_date",
        "aum_by_fund_house":    "date",
        "monthly_sip_inflows":  "month",
        "category_inflows":     "month",
        "industry_folio_count": "month",
        "portfolio_holdings":   "portfolio_date",
        "benchmark_indices":    "date",
    }

    for name, col in date_cols.items():
        print(f"\n[clean] {name} …")
        df = dfs_raw[name].copy()
        df[col] = pd.to_datetime(df[col], errors="coerce")
        df = df.drop_duplicates().dropna(subset=[col])
        fname_map = {
            "fund_master":          "01_fund_master_clean.csv",
            "aum_by_fund_house":    "03_aum_by_fund_house_clean.csv",
            "monthly_sip_inflows":  "04_monthly_sip_inflows_clean.csv",
            "category_inflows":     "05_category_inflows_clean.csv",
            "industry_folio_count": "06_industry_folio_count_clean.csv",
            "portfolio_holdings":   "09_portfolio_holdings_clean.csv",
            "benchmark_indices":    "10_benchmark_indices_clean.csv",
        }
        out = os.path.join(PROC_DIR, fname_map[name])
        df.to_csv(out, index=False)
        print(f"   ✔  {len(df):,} rows  |  Saved: {out}")
        cleaned[name] = df

    return cleaned


# ══════════════════════════════════════════════════════════════
#  TASK 5 – Load into SQLite
# ══════════════════════════════════════════════════════════════
def load_to_sqlite(nav_df, txn_df, perf_df, cleaned: dict):
    print("\n\n[SQLite] Loading all cleaned data into bluestock_mf.db …")

    load_map = {
        "dim_fund":             cleaned["fund_master"],
        "fact_nav":             nav_df,
        "fact_transactions":    txn_df,
        "fact_performance":     perf_df,
        "fact_aum":             cleaned["aum_by_fund_house"],
        "dim_sip_inflows":      cleaned["monthly_sip_inflows"],
        "dim_category_inflows": cleaned["category_inflows"],
        "dim_folio_count":      cleaned["industry_folio_count"],
        "fact_portfolio":       cleaned["portfolio_holdings"],
        "fact_benchmark":       cleaned["benchmark_indices"],
    }

    if HAS_SQLALCHEMY:
        engine = create_engine(f"sqlite:///{DB_PATH}")
        with engine.connect() as conn:
            for table_name, df in load_map.items():
                df.to_sql(table_name, conn, if_exists="replace", index=False)
                result = conn.execute(text(f"SELECT COUNT(*) FROM {table_name}")).fetchone()[0]
                print(f"   ✔  {table_name:<28}  {result:>8,} rows")
    else:
        conn = sqlite3.connect(DB_PATH)
        for table_name, df in load_map.items():
            df.to_sql(table_name, conn, if_exists="replace", index=False)
            result = conn.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]
            print(f"   ✔  {table_name:<28}  {result:>8,} rows")
        conn.close()

    print(f"\n   💾  Database saved: {DB_PATH}")


# ══════════════════════════════════════════════════════════════
#  MAIN
# ══════════════════════════════════════════════════════════════
def main():
    print("=" * 65)
    print("  BLUESTOCK MF  –  DAY 2: Data Cleaning + SQLite Load")
    print("=" * 65)

    # Load raw files needed for clean_remaining
    raw_names = {
        "fund_master":          "01_fund_master.csv",
        "aum_by_fund_house":    "03_aum_by_fund_house.csv",
        "monthly_sip_inflows":  "04_monthly_sip_inflows.csv",
        "category_inflows":     "05_category_inflows.csv",
        "industry_folio_count": "06_industry_folio_count.csv",
        "portfolio_holdings":   "09_portfolio_holdings.csv",
        "benchmark_indices":    "10_benchmark_indices.csv",
    }
    dfs_raw = {k: pd.read_csv(os.path.join(RAW_DIR, v)) for k, v in raw_names.items()}

    # Clean primary datasets
    nav_df  = clean_nav_history()
    txn_df  = clean_investor_transactions()
    perf_df = clean_scheme_performance()

    # Clean remaining
    cleaned = clean_remaining(dfs_raw)

    # Load to SQLite
    load_to_sqlite(nav_df, txn_df, perf_df, cleaned)

    print("\n" + "=" * 65)
    print("  Day 2 – Data Cleaning + SQLite Load COMPLETE")
    print("  Next → run queries.sql in DB Browser or via Python")
    print("=" * 65)


if __name__ == "__main__":
    main()
