# Bluestock Mutual Fund Analytics — Capstone Project

> **Team:** Pradeep Tallapally · Pavankanade1110 · Kajaldalal081  
> **Duration:** 7-Day Sprint | June 2026

---

## Project Overview

End-to-end mutual fund data analytics platform built on 10 AMFI datasets covering NAV history, investor transactions, scheme performance, AUM, SIP inflows, and portfolio holdings.

---

## Project Structure

```
BluestockMF_Project/
├── data/
│   ├── raw/               # Original 10 CSVs + live NAV fetches
│   └── processed/         # Cleaned CSVs (10 files)
├── notebooks/             # Jupyter exploration notebooks
├── sql/
│   ├── schema.sql         # SQLite star schema DDL
│   └── queries.sql        # 10 analytical SQL queries
├── dashboard/             # Plotly / Dash dashboard files
├── reports/
│   └── data_dictionary.md # Full column-level documentation
├── data_ingestion.py      # Day 1: Load & inspect all datasets
├── live_nav_fetch.py      # Day 1: Fetch live NAV from mfapi.in
├── data_cleaning.py       # Day 2: Clean + load into SQLite
├── bluestock_mf.db        # SQLite database (generated)
└── requirements.txt
```

---

## Quick Start

```bash
# 1. Clone repo
git clone https://github.com/Kajal-Dalal/BluestockMF_Project.git
cd BluestockMF_Project

# 2. Install dependencies
pip install -r requirements.txt

# 3. Day 1 — Load & inspect all datasets
python data_ingestion.py

# 4. Day 1 — Fetch live NAV from mfapi.in
python live_nav_fetch.py

# 5. Day 2 — Clean data & build SQLite DB
python data_cleaning.py
```

---

## Datasets

| # | File | Description | Rows |
|---|---|---|---|
| 01 | fund_master.csv | Master scheme reference | 40 |
| 02 | nav_history.csv | Daily NAV per scheme | ~46,000 |
| 03 | aum_by_fund_house.csv | Monthly AUM by AMC | 90 |
| 04 | monthly_sip_inflows.csv | Industry SIP stats | 48 |
| 05 | category_inflows.csv | Net inflows by category | 144 |
| 06 | industry_folio_count.csv | Monthly folio counts | 21 |
| 07 | scheme_performance.csv | Risk & return metrics | 40 |
| 08 | investor_transactions.csv | Individual transactions | ~32,778 |
| 09 | portfolio_holdings.csv | Stock-level holdings | 322 |
| 10 | benchmark_indices.csv | Index closing values | 8,050 |

---

## Database Schema

Star schema in SQLite (`bluestock_mf.db`):

- **Dimensions:** `dim_fund`, `dim_date`, `dim_sip_inflows`, `dim_category_inflows`, `dim_folio_count`
- **Facts:** `fact_nav`, `fact_transactions`, `fact_performance`, `fact_aum`, `fact_portfolio`, `fact_benchmark`

---

## Day-by-Day Progress

| Day | Task | Status |
|---|---|---|
| 1 | Project setup, data ingestion, live NAV fetch | ✅ Done |
| 2 | Data cleaning, SQLite DB design & load | ✅ Done |
| 3 | EDA & visualisations | 🔲 Upcoming |
| 4 | Returns analysis & risk metrics | 🔲 Upcoming |
| 5 | Investor behaviour analytics | 🔲 Upcoming |
| 6 | Dashboard (Plotly/Dash) | 🔲 Upcoming |
| 7 | Final report & presentation | 🔲 Upcoming |

---

## Live NAV API

Source: [mfapi.in](https://api.mfapi.in)

```
GET https://api.mfapi.in/mf/{amfi_code}
```

Schemes fetched:
- HDFC Top 100 Direct — `125497`
- SBI Bluechip Direct — `119551`
- ICICI Prudential Bluechip Direct — `120503`
- Nippon India Large Cap Direct — `118632`
- Axis Bluechip Direct — `119092`
- Kotak Bluechip Direct — `120841`

---

## Tech Stack

`Python 3.11` · `Pandas` · `SQLAlchemy` · `SQLite` · `Plotly` · `Seaborn` · `Jupyter`
