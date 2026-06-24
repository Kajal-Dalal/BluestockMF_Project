"""
data_ingestion.py  –  Day 1 Task: Load & Explore All 10 CSV Datasets
Bluestock Mutual Fund Capstone Project
"""

import os
import pandas as pd
import numpy as np
import warnings

warnings.filterwarnings("ignore")

# ─────────────────────────────────────────────
# PATHS
# ─────────────────────────────────────────────
RAW_DIR = os.path.join(os.path.dirname(__file__), "data", "raw")

DATASETS = {
    "fund_master":           "01_fund_master.csv",
    "nav_history":           "02_nav_history.csv",
    "aum_by_fund_house":     "03_aum_by_fund_house.csv",
    "monthly_sip_inflows":   "04_monthly_sip_inflows.csv",
    "category_inflows":      "05_category_inflows.csv",
    "industry_folio_count":  "06_industry_folio_count.csv",
    "scheme_performance":    "07_scheme_performance.csv",
    "investor_transactions": "08_investor_transactions.csv",
    "portfolio_holdings":    "09_portfolio_holdings.csv",
    "benchmark_indices":     "10_benchmark_indices.csv",
}

# ─────────────────────────────────────────────
# TASK 3 – Load & Inspect All Datasets
# ─────────────────────────────────────────────
def load_all_datasets():
    dfs = {}
    print("=" * 70)
    print("  BLUESTOCK MF CAPSTONE  –  DAY 1: Data Ingestion")
    print("=" * 70)

    for name, filename in DATASETS.items():
        path = os.path.join(RAW_DIR, filename)
        df = pd.read_csv(path)
        dfs[name] = df

        print(f"\n{'─'*60}")
        print(f"  Dataset : {filename}")
        print(f"  Shape   : {df.shape[0]:,} rows × {df.shape[1]} columns")
        print(f"\n  Column Data Types:")
        print(df.dtypes.to_string(header=False))
        print(f"\n  First 3 Rows:")
        print(df.head(3).to_string())

        # Anomaly checks
        anomalies = []
        for col in df.select_dtypes(include="object").columns:
            n_null = df[col].isnull().sum()
            if n_null:
                anomalies.append(f"  ⚠  '{col}' has {n_null} null values")
        for col in df.select_dtypes(include="number").columns:
            n_null = df[col].isnull().sum()
            if n_null:
                anomalies.append(f"  ⚠  '{col}' has {n_null} null values")
            if (df[col] < 0).any():
                anomalies.append(f"  ⚠  '{col}' contains negative values")
        dups = df.duplicated().sum()
        if dups:
            anomalies.append(f"  ⚠  {dups} duplicate rows found")

        if anomalies:
            print(f"\n  Anomalies detected:")
            for a in anomalies:
                print(a)
        else:
            print(f"\n  ✔  No anomalies detected")

    return dfs


# ─────────────────────────────────────────────
# TASK 6 – Explore Fund Master
# ─────────────────────────────────────────────
def explore_fund_master(dfs):
    fm = dfs["fund_master"]
    print("\n\n" + "=" * 70)
    print("  FUND MASTER EXPLORATION")
    print("=" * 70)

    print(f"\n  Unique Fund Houses ({fm['fund_house'].nunique()}):")
    for fh in sorted(fm["fund_house"].unique()):
        print(f"    • {fh}")

    print(f"\n  Categories: {fm['category'].unique().tolist()}")
    print(f"  Sub-Categories ({fm['sub_category'].nunique()}):")
    for sc in sorted(fm["sub_category"].unique()):
        print(f"    • {sc}")

    print(f"\n  Risk Grades: {fm['risk_category'].unique().tolist()}")

    print(f"\n  AMFI Code Structure (sample):")
    print(fm[["amfi_code", "fund_house", "scheme_name", "category"]].head(8).to_string(index=False))


# ─────────────────────────────────────────────
# TASK 7 – Validate AMFI Codes
# ─────────────────────────────────────────────
def validate_amfi_codes(dfs):
    fm_codes  = set(dfs["fund_master"]["amfi_code"].unique())
    nav_codes = set(dfs["nav_history"]["amfi_code"].unique())
    txn_codes = set(dfs["investor_transactions"]["amfi_code"].unique())
    perf_codes= set(dfs["scheme_performance"]["amfi_code"].unique())

    missing_in_nav  = fm_codes - nav_codes
    missing_in_txn  = fm_codes - txn_codes
    missing_in_perf = fm_codes - perf_codes

    print("\n\n" + "=" * 70)
    print("  DATA QUALITY SUMMARY")
    print("=" * 70)
    print(f"\n  fund_master unique AMFI codes : {len(fm_codes)}")
    print(f"  nav_history unique AMFI codes : {len(nav_codes)}")
    print(f"  investor_transactions codes   : {len(txn_codes)}")
    print(f"  scheme_performance codes      : {len(perf_codes)}")

    if missing_in_nav:
        print(f"\n  ⚠  AMFI codes in fund_master but NOT in nav_history: {missing_in_nav}")
    else:
        print(f"\n  ✔  All fund_master codes are present in nav_history")

    if missing_in_txn:
        print(f"  ℹ  AMFI codes in fund_master but NOT in transactions: {missing_in_txn} (acceptable)")
    else:
        print(f"  ✔  All fund_master codes are present in investor_transactions")

    if missing_in_perf:
        print(f"  ℹ  AMFI codes in fund_master but NOT in performance: {missing_in_perf} (acceptable)")
    else:
        print(f"  ✔  All fund_master codes are present in scheme_performance")

    nav = dfs["nav_history"]
    neg_nav = (nav["nav"] <= 0).sum()
    print(f"\n  nav_history: NAV <= 0 count = {neg_nav} {'✔' if neg_nav == 0 else '⚠'}")

    txn = dfs["investor_transactions"]
    neg_amt = (txn["amount_inr"] <= 0).sum()
    print(f"  investor_transactions: amount_inr <= 0 count = {neg_amt} {'✔' if neg_amt == 0 else '⚠'}")

    perf = dfs["scheme_performance"]
    bad_exp = perf[(perf["expense_ratio_pct"] < 0.1) | (perf["expense_ratio_pct"] > 2.5)]
    print(f"  scheme_performance: expense_ratio outside 0.1–2.5% = {len(bad_exp)} {'✔' if len(bad_exp) == 0 else '⚠'}")

    print("\n  Transaction types   :", txn["transaction_type"].unique().tolist())
    print("  KYC status values   :", txn["kyc_status"].unique().tolist())
    print("\n  ✔  Data quality check complete\n")


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────
if __name__ == "__main__":
    dfs = load_all_datasets()
    explore_fund_master(dfs)
    validate_amfi_codes(dfs)
    print("=" * 70)
    print("  Day 1 – Data Ingestion COMPLETE")
    print("  Next → run live_nav_fetch.py to pull live NAV from mfapi.in")
    print("=" * 70)
