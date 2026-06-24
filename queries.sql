-- ══════════════════════════════════════════════════════════════
--  queries.sql  –  Bluestock MF Capstone  –  10 Analytical Queries
--  Day 2 Task 6
-- ══════════════════════════════════════════════════════════════


-- ─────────────────────────────────────────────
-- Q1. Top 5 Funds by AUM (latest snapshot)
-- ─────────────────────────────────────────────
SELECT
    fp.scheme_name,
    fp.fund_house,
    fp.category,
    fp.aum_crore,
    fp.expense_ratio_pct,
    fp.morningstar_rating
FROM fact_performance fp
ORDER BY fp.aum_crore DESC
LIMIT 5;


-- ─────────────────────────────────────────────
-- Q2. Average Monthly NAV per Scheme (last 12 months)
-- ─────────────────────────────────────────────
SELECT
    fn.amfi_code,
    df.scheme_name,
    df.fund_house,
    strftime('%Y-%m', fn.date) AS month,
    ROUND(AVG(fn.nav), 4)       AS avg_nav
FROM fact_nav fn
JOIN dim_fund df ON fn.amfi_code = df.amfi_code
WHERE fn.date >= date('now', '-12 months')
GROUP BY fn.amfi_code, month
ORDER BY fn.amfi_code, month;


-- ─────────────────────────────────────────────
-- Q3. SIP Year-over-Year Growth
-- ─────────────────────────────────────────────
SELECT
    strftime('%Y', month)               AS year,
    SUM(sip_inflow_crore)               AS total_sip_crore,
    ROUND(AVG(yoy_growth_pct), 2)       AS avg_yoy_growth_pct,
    ROUND(AVG(active_sip_accounts_crore), 4) AS avg_active_accounts_crore
FROM dim_sip_inflows
GROUP BY year
ORDER BY year;


-- ─────────────────────────────────────────────
-- Q4. Total Transactions by State (Top 10)
-- ─────────────────────────────────────────────
SELECT
    state,
    COUNT(*)                        AS total_transactions,
    ROUND(SUM(amount_inr) / 1e7, 2) AS total_amount_crore,
    ROUND(AVG(amount_inr), 0)       AS avg_transaction_inr
FROM fact_transactions
GROUP BY state
ORDER BY total_transactions DESC
LIMIT 10;


-- ─────────────────────────────────────────────
-- Q5. Funds with Expense Ratio < 1%
-- ─────────────────────────────────────────────
SELECT
    df.amfi_code,
    df.scheme_name,
    df.fund_house,
    df.category,
    df.expense_ratio_pct,
    fp.return_3yr_pct,
    fp.sharpe_ratio
FROM dim_fund df
JOIN fact_performance fp ON df.amfi_code = fp.amfi_code
WHERE df.expense_ratio_pct < 1.0
ORDER BY df.expense_ratio_pct ASC;


-- ─────────────────────────────────────────────
-- Q6. Best Risk-Adjusted Funds (Sharpe Ratio Top 10)
-- ─────────────────────────────────────────────
SELECT
    scheme_name,
    fund_house,
    category,
    sharpe_ratio,
    sortino_ratio,
    return_3yr_pct,
    std_dev_ann_pct,
    risk_grade
FROM fact_performance
WHERE sharpe_ratio IS NOT NULL
ORDER BY sharpe_ratio DESC
LIMIT 10;


-- ─────────────────────────────────────────────
-- Q7. Monthly Net Inflow Trend by Category
-- ─────────────────────────────────────────────
SELECT
    strftime('%Y', month)   AS year,
    category,
    ROUND(SUM(net_inflow_crore), 2) AS total_inflow_crore
FROM dim_category_inflows
GROUP BY year, category
ORDER BY year, total_inflow_crore DESC;


-- ─────────────────────────────────────────────
-- Q8. Transaction Mix by Type and City Tier
-- ─────────────────────────────────────────────
SELECT
    city_tier,
    transaction_type,
    COUNT(*)                          AS txn_count,
    ROUND(SUM(amount_inr) / 1e7, 2)  AS total_crore,
    ROUND(AVG(amount_inr), 0)         AS avg_amount_inr
FROM fact_transactions
GROUP BY city_tier, transaction_type
ORDER BY city_tier, txn_count DESC;


-- ─────────────────────────────────────────────
-- Q9. Top Sectors by Portfolio Weight (across all funds)
-- ─────────────────────────────────────────────
SELECT
    fp.sector,
    COUNT(DISTINCT fp.amfi_code)          AS num_funds_holding,
    ROUND(AVG(fp.weight_pct), 2)          AS avg_weight_pct,
    ROUND(SUM(fp.market_value_cr), 2)     AS total_market_value_cr
FROM fact_portfolio fp
GROUP BY fp.sector
ORDER BY total_market_value_cr DESC
LIMIT 15;


-- ─────────────────────────────────────────────
-- Q10. Fund Alpha vs Benchmark (Outperformers)
-- ─────────────────────────────────────────────
SELECT
    fp.scheme_name,
    fp.fund_house,
    fp.return_3yr_pct,
    fp.benchmark_3yr_pct,
    ROUND(fp.return_3yr_pct - fp.benchmark_3yr_pct, 2) AS excess_return_pct,
    fp.alpha,
    fp.beta,
    fp.max_drawdown_pct,
    fp.morningstar_rating
FROM fact_performance fp
WHERE fp.return_3yr_pct IS NOT NULL
  AND fp.benchmark_3yr_pct IS NOT NULL
ORDER BY excess_return_pct DESC;
