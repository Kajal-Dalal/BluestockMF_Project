# Data Dictionary — Bluestock MF Capstone Project

**Version:** 1.0  
**Last Updated:** June 2026  
**Source:** AMFI India public data + mfapi.in API

---

## Table of Contents
1. [dim_fund / 01_fund_master](#1-dim_fund--01_fund_master)
2. [fact_nav / 02_nav_history](#2-fact_nav--02_nav_history)
3. [fact_aum / 03_aum_by_fund_house](#3-fact_aum--03_aum_by_fund_house)
4. [dim_sip_inflows / 04_monthly_sip_inflows](#4-dim_sip_inflows--04_monthly_sip_inflows)
5. [dim_category_inflows / 05_category_inflows](#5-dim_category_inflows--05_category_inflows)
6. [dim_folio_count / 06_industry_folio_count](#6-dim_folio_count--06_industry_folio_count)
7. [fact_performance / 07_scheme_performance](#7-fact_performance--07_scheme_performance)
8. [fact_transactions / 08_investor_transactions](#8-fact_transactions--08_investor_transactions)
9. [fact_portfolio / 09_portfolio_holdings](#9-fact_portfolio--09_portfolio_holdings)
10. [fact_benchmark / 10_benchmark_indices](#10-fact_benchmark--10_benchmark_indices)

---

## 1. dim_fund / 01_fund_master

**Description:** Master reference table for all mutual fund schemes. One row per scheme.  
**Rows:** 40  
**Primary Key:** `amfi_code`

| Column | Type | Nullable | Description |
|---|---|---|---|
| amfi_code | INTEGER | No | Unique AMFI scheme code assigned by SEBI/AMFI. Used as FK in all fact tables. |
| fund_house | TEXT | No | AMC (Asset Management Company) name. E.g., "HDFC Mutual Fund" |
| scheme_name | TEXT | No | Full official scheme name as registered with SEBI |
| category | TEXT | Yes | Broad SEBI category: `Equity`, `Debt`, `Hybrid` |
| sub_category | TEXT | Yes | SEBI sub-category: `Large Cap`, `Mid Cap`, `Small Cap`, `Flexi Cap`, `ELSS`, etc. |
| plan | TEXT | Yes | `Direct` (no distributor) or `Regular` (via distributor) |
| launch_date | DATE | Yes | Date the scheme was launched / NFO closed |
| benchmark | TEXT | Yes | Index used for performance comparison. E.g., "Nifty 100 TRI" |
| expense_ratio_pct | REAL | Yes | Annual Total Expense Ratio (TER) as % of AUM. Range: 0.1–2.5% |
| exit_load_pct | REAL | Yes | Redemption penalty % if withdrawn before holding period |
| min_sip_amount | INTEGER | Yes | Minimum SIP instalment amount in INR |
| min_lumpsum_amount | INTEGER | Yes | Minimum one-time investment amount in INR |
| fund_manager | TEXT | Yes | Name(s) of the fund manager(s) |
| risk_category | TEXT | Yes | SEBI riskometer: `Low`, `Moderate`, `Moderately High`, `High`, `Very High` |
| sebi_category_code | TEXT | Yes | SEBI internal classification code |

---

## 2. fact_nav / 02_nav_history

**Description:** Daily Net Asset Value (NAV) history for all schemes.  
**Rows:** ~46,000 (raw); more after forward-fill  
**Primary Key:** `(amfi_code, date)`

| Column | Type | Nullable | Description |
|---|---|---|---|
| amfi_code | INTEGER | No | FK → dim_fund. Identifies the scheme. |
| date | DATE | No | NAV declaration date. Weekends/holidays forward-filled from last business day. |
| nav | REAL | No | Net Asset Value in INR per unit. Must be > 0. |

**Notes:**
- Forward-fill applied for weekends and public holidays using last valid NAV.
- Duplicates (same amfi_code + date) removed.

---

## 3. fact_aum / 03_aum_by_fund_house

**Description:** Monthly AUM (Assets Under Management) aggregated by fund house.  
**Rows:** 90  
**Primary Key:** `(date, fund_house)`

| Column | Type | Nullable | Description |
|---|---|---|---|
| date | DATE | No | Month-end date for AUM snapshot |
| fund_house | TEXT | No | AMC name |
| aum_lakh_crore | REAL | Yes | AUM in Lakh Crore (₹). 1 Lakh Crore = ₹1 Trillion |
| aum_crore | INTEGER | Yes | AUM in Crore (₹). 1 Crore = ₹10 Million |
| num_schemes | INTEGER | Yes | Number of active schemes under the fund house |

---

## 4. dim_sip_inflows / 04_monthly_sip_inflows

**Description:** Industry-wide monthly SIP (Systematic Investment Plan) statistics.  
**Rows:** 48

| Column | Type | Nullable | Description |
|---|---|---|---|
| month | DATE | No | First day of the month |
| sip_inflow_crore | INTEGER | Yes | Total SIP inflow that month in ₹ Crore |
| active_sip_accounts_crore | REAL | Yes | Total active SIP accounts in Crore |
| new_sip_accounts_lakh | REAL | Yes | New SIP registrations that month in Lakh |
| sip_aum_lakh_crore | REAL | Yes | Total SIP AUM in Lakh Crore |
| yoy_growth_pct | REAL | Yes | Year-over-Year growth in SIP inflows (%) |

---

## 5. dim_category_inflows / 05_category_inflows

**Description:** Monthly net inflows broken down by SEBI fund category.  
**Rows:** 144

| Column | Type | Nullable | Description |
|---|---|---|---|
| month | DATE | No | Month of data |
| category | TEXT | No | Fund category (Equity, Debt, Hybrid, etc.) |
| net_inflow_crore | REAL | Yes | Net inflow = gross purchases minus redemptions, in ₹ Crore. Negative = net outflow. |

---

## 6. dim_folio_count / 06_industry_folio_count

**Description:** Monthly industry-level investor folio counts.  
**Rows:** 21  
**Note:** A folio is a unique investor-scheme account.

| Column | Type | Nullable | Description |
|---|---|---|---|
| month | DATE | No | Month-end snapshot |
| total_folios_crore | REAL | Yes | Total folios across all categories in Crore |
| equity_folios_crore | REAL | Yes | Equity scheme folios in Crore |
| debt_folios_crore | REAL | Yes | Debt scheme folios in Crore |
| hybrid_folios_crore | REAL | Yes | Hybrid scheme folios in Crore |
| others_folios_crore | REAL | Yes | Other (ETF, FoF, etc.) folios in Crore |

---

## 7. fact_performance / 07_scheme_performance

**Description:** Risk and return performance metrics per scheme (point-in-time snapshot).  
**Rows:** 40  
**Primary Key:** `amfi_code`

| Column | Type | Nullable | Description |
|---|---|---|---|
| amfi_code | INTEGER | No | FK → dim_fund |
| scheme_name | TEXT | Yes | Scheme name (denormalised for convenience) |
| fund_house | TEXT | Yes | Fund house name |
| category | TEXT | Yes | Equity / Debt |
| plan | TEXT | Yes | Direct / Regular |
| return_1yr_pct | REAL | Yes | 1-year trailing return (%) |
| return_3yr_pct | REAL | Yes | 3-year CAGR (%) |
| return_5yr_pct | REAL | Yes | 5-year CAGR (%) |
| benchmark_3yr_pct | REAL | Yes | Benchmark 3-year CAGR (%) |
| alpha | REAL | Yes | Jensen's Alpha — excess return over benchmark-predicted return |
| beta | REAL | Yes | Market sensitivity. β < 1 = less volatile than market |
| sharpe_ratio | REAL | Yes | Risk-adjusted return (return − risk-free) / std dev. Higher is better. |
| sortino_ratio | REAL | Yes | Like Sharpe but penalises only downside volatility |
| std_dev_ann_pct | REAL | Yes | Annualised standard deviation of returns (%) — measure of volatility |
| max_drawdown_pct | REAL | Yes | Maximum peak-to-trough decline (%). Negative value. |
| aum_crore | INTEGER | Yes | Scheme AUM in ₹ Crore |
| expense_ratio_pct | REAL | Yes | Annual TER (%) |
| morningstar_rating | INTEGER | Yes | 1–5 star rating from Morningstar |
| risk_grade | TEXT | Yes | Qualitative risk grade: Low / Moderate / High / Very High |

---

## 8. fact_transactions / 08_investor_transactions

**Description:** Individual investor transactions — SIP, Lumpsum, and Redemptions.  
**Rows:** ~32,778  
**Primary Key:** auto-generated `txn_id`

| Column | Type | Nullable | Description |
|---|---|---|---|
| investor_id | TEXT | No | Anonymised investor identifier |
| transaction_date | DATE | No | Date of transaction |
| amfi_code | INTEGER | No | FK → dim_fund |
| transaction_type | TEXT | No | `SIP` / `Lumpsum` / `Redemption` |
| amount_inr | INTEGER | No | Transaction amount in INR. Must be > 0. |
| state | TEXT | Yes | Indian state of investor (e.g., "Maharashtra") |
| city | TEXT | Yes | City of investor |
| city_tier | TEXT | Yes | `Tier 1` / `Tier 2` / `Tier 3` — city classification |
| age_group | TEXT | Yes | Age bracket: e.g., "25-34", "35-44" |
| gender | TEXT | Yes | `Male` / `Female` / `Other` |
| annual_income_lakh | REAL | Yes | Investor annual income in Lakh INR |
| payment_mode | TEXT | Yes | `UPI` / `Net Banking` / `Cheque` etc. |
| kyc_status | TEXT | Yes | KYC compliance: `Verified` / `Pending` |

---

## 9. fact_portfolio / 09_portfolio_holdings

**Description:** Stock-level portfolio holdings for each fund scheme.  
**Rows:** 322

| Column | Type | Nullable | Description |
|---|---|---|---|
| amfi_code | INTEGER | No | FK → dim_fund |
| stock_symbol | TEXT | Yes | NSE/BSE ticker symbol |
| stock_name | TEXT | Yes | Full company name |
| sector | TEXT | Yes | GICS sector (e.g., "Financial Services", "IT") |
| weight_pct | REAL | Yes | % allocation of the stock in the fund's portfolio |
| market_value_cr | REAL | Yes | Market value of holding in ₹ Crore |
| current_price_inr | REAL | Yes | Stock price at portfolio date in INR |
| portfolio_date | DATE | Yes | Date of portfolio disclosure |

---

## 10. fact_benchmark / 10_benchmark_indices

**Description:** Daily closing values of benchmark indices used for performance comparison.  
**Rows:** 8,050  
**Primary Key:** `(date, index_name)`

| Column | Type | Nullable | Description |
|---|---|---|---|
| date | DATE | No | Trading date |
| index_name | TEXT | No | Index name: e.g., "Nifty 50", "Nifty 100 TRI", "BSE Sensex" |
| close_value | REAL | Yes | Index closing value for that day |

---

## Data Quality Notes

| Check | Result |
|---|---|
| AMFI codes in fund_master present in nav_history | ✔ All 40 codes matched |
| Duplicate rows in nav_history | Removed |
| NAV ≤ 0 in nav_history | None found |
| Amount ≤ 0 in investor_transactions | None found |
| Expense ratio outside 0.1–2.5% in scheme_performance | None found (range: 0.55–1.64%) |
| Transaction type standardisation | SIP / Lumpsum / Redemption confirmed |
| KYC status values | Verified / Pending only |

---

*Generated by Bluestock MF Capstone Project — data_cleaning.py*
