-- ══════════════════════════════════════════════════════════════
--  schema.sql  –  Bluestock MF Capstone  –  SQLite Star Schema
--  Day 2: Database Design
-- ══════════════════════════════════════════════════════════════

PRAGMA journal_mode = WAL;
PRAGMA foreign_keys = ON;

-- ─────────────────────────────────────────────
--  DIMENSION TABLES
-- ─────────────────────────────────────────────

-- dim_fund: Master fund/scheme information
CREATE TABLE IF NOT EXISTS dim_fund (
    amfi_code           INTEGER PRIMARY KEY,
    fund_house          TEXT    NOT NULL,
    scheme_name         TEXT    NOT NULL,
    category            TEXT,               -- Equity / Debt / Hybrid
    sub_category        TEXT,               -- Large Cap / Mid Cap / etc.
    plan                TEXT,               -- Direct / Regular
    launch_date         DATE,
    benchmark           TEXT,
    expense_ratio_pct   REAL    CHECK (expense_ratio_pct BETWEEN 0.0 AND 3.0),
    exit_load_pct       REAL,
    min_sip_amount      INTEGER,
    min_lumpsum_amount  INTEGER,
    fund_manager        TEXT,
    risk_category       TEXT,               -- Low / Moderate / High / Very High
    sebi_category_code  TEXT
);

-- dim_date: Calendar dimension for time intelligence
CREATE TABLE IF NOT EXISTS dim_date (
    date_key    INTEGER PRIMARY KEY,        -- YYYYMMDD integer key
    full_date   DATE    NOT NULL UNIQUE,
    year        INTEGER NOT NULL,
    quarter     INTEGER NOT NULL,           -- 1–4
    month       INTEGER NOT NULL,           -- 1–12
    month_name  TEXT    NOT NULL,
    week        INTEGER NOT NULL,           -- ISO week number
    day_of_week INTEGER NOT NULL,           -- 0=Mon … 6=Sun
    is_weekend  INTEGER NOT NULL DEFAULT 0  -- 0 or 1
);

-- ─────────────────────────────────────────────
--  FACT TABLES
-- ─────────────────────────────────────────────

-- fact_nav: Daily NAV per scheme
CREATE TABLE IF NOT EXISTS fact_nav (
    nav_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    amfi_code   INTEGER NOT NULL REFERENCES dim_fund(amfi_code),
    date        DATE    NOT NULL,
    nav         REAL    NOT NULL CHECK (nav > 0),
    UNIQUE (amfi_code, date)
);

-- fact_transactions: Individual investor transactions
CREATE TABLE IF NOT EXISTS fact_transactions (
    txn_id              INTEGER PRIMARY KEY AUTOINCREMENT,
    investor_id         TEXT    NOT NULL,
    transaction_date    DATE    NOT NULL,
    amfi_code           INTEGER NOT NULL REFERENCES dim_fund(amfi_code),
    transaction_type    TEXT    NOT NULL CHECK (transaction_type IN ('SIP','Lumpsum','Redemption')),
    amount_inr          REAL    NOT NULL CHECK (amount_inr > 0),
    state               TEXT,
    city                TEXT,
    city_tier           TEXT,               -- Tier 1 / Tier 2 / Tier 3
    age_group           TEXT,
    gender              TEXT,
    annual_income_lakh  REAL,
    payment_mode        TEXT,
    kyc_status          TEXT    CHECK (kyc_status IN ('Verified','Pending'))
);

-- fact_performance: Scheme return & risk metrics (point-in-time snapshot)
CREATE TABLE IF NOT EXISTS fact_performance (
    perf_id             INTEGER PRIMARY KEY AUTOINCREMENT,
    amfi_code           INTEGER NOT NULL REFERENCES dim_fund(amfi_code),
    scheme_name         TEXT,
    fund_house          TEXT,
    category            TEXT,
    plan                TEXT,
    return_1yr_pct      REAL,
    return_3yr_pct      REAL,
    return_5yr_pct      REAL,
    benchmark_3yr_pct   REAL,
    alpha               REAL,
    beta                REAL,
    sharpe_ratio        REAL,
    sortino_ratio       REAL,
    std_dev_ann_pct     REAL,
    max_drawdown_pct    REAL,
    aum_crore           INTEGER,
    expense_ratio_pct   REAL,
    morningstar_rating  INTEGER,
    risk_grade          TEXT
);

-- fact_aum: Monthly AUM by fund house
CREATE TABLE IF NOT EXISTS fact_aum (
    aum_id          INTEGER PRIMARY KEY AUTOINCREMENT,
    date            DATE    NOT NULL,
    fund_house      TEXT    NOT NULL,
    aum_lakh_crore  REAL,
    aum_crore       INTEGER,
    num_schemes     INTEGER,
    UNIQUE (date, fund_house)
);

-- ─────────────────────────────────────────────
--  SUPPORTING TABLES
-- ─────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS dim_sip_inflows (
    month                       DATE    PRIMARY KEY,
    sip_inflow_crore            INTEGER,
    active_sip_accounts_crore   REAL,
    new_sip_accounts_lakh       REAL,
    sip_aum_lakh_crore          REAL,
    yoy_growth_pct              REAL
);

CREATE TABLE IF NOT EXISTS dim_category_inflows (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    month           DATE    NOT NULL,
    category        TEXT    NOT NULL,
    net_inflow_crore REAL,
    UNIQUE (month, category)
);

CREATE TABLE IF NOT EXISTS dim_folio_count (
    month               DATE PRIMARY KEY,
    total_folios_crore  REAL,
    equity_folios_crore REAL,
    debt_folios_crore   REAL,
    hybrid_folios_crore REAL,
    others_folios_crore REAL
);

CREATE TABLE IF NOT EXISTS fact_portfolio (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    amfi_code           INTEGER REFERENCES dim_fund(amfi_code),
    stock_symbol        TEXT,
    stock_name          TEXT,
    sector              TEXT,
    weight_pct          REAL,
    market_value_cr     REAL,
    current_price_inr   REAL,
    portfolio_date      DATE
);

CREATE TABLE IF NOT EXISTS fact_benchmark (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    date        DATE    NOT NULL,
    index_name  TEXT    NOT NULL,
    close_value REAL,
    UNIQUE (date, index_name)
);

-- ─────────────────────────────────────────────
--  INDEXES for query performance
-- ─────────────────────────────────────────────
CREATE INDEX IF NOT EXISTS idx_nav_amfi_date       ON fact_nav(amfi_code, date);
CREATE INDEX IF NOT EXISTS idx_txn_date            ON fact_transactions(transaction_date);
CREATE INDEX IF NOT EXISTS idx_txn_amfi            ON fact_transactions(amfi_code);
CREATE INDEX IF NOT EXISTS idx_txn_state           ON fact_transactions(state);
CREATE INDEX IF NOT EXISTS idx_aum_date            ON fact_aum(date);
CREATE INDEX IF NOT EXISTS idx_benchmark_date      ON fact_benchmark(date, index_name);
