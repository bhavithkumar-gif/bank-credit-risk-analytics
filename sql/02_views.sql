-- =====================================================================
-- 02_views.sql  |  Analytical views for the credit-risk review
-- =====================================================================
SET search_path TO analytics, public;

-- ---------------------------------------------------------------------
-- 1) Default rate by credit-limit band, with RANK (window function)
-- ---------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_default_by_limit AS
SELECT
    limit_band,
    COUNT(*)                                        AS accounts,
    ROUND(100.0 * AVG(is_default), 1)               AS default_rate_pct,
    ROUND(AVG(credit_limit), 0)                      AS avg_limit,
    RANK() OVER (ORDER BY AVG(is_default) DESC)      AS risk_rank
FROM fact_account
GROUP BY limit_band;

-- ---------------------------------------------------------------------
-- 2) Default rate by worst delinquency (the strongest signal)
-- ---------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_default_by_delinquency AS
SELECT
    max_delinquency,
    COUNT(*)                              AS accounts,
    ROUND(100.0 * AVG(is_default), 1)     AS default_rate_pct
FROM fact_account
GROUP BY max_delinquency;

-- ---------------------------------------------------------------------
-- 3) Segment risk table - default rate + expected loss by segment.
--    Expected-loss proxy = default rate * average exposure (avg bill).
-- ---------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_segment_risk AS
SELECT
    limit_band, age_band, education,
    COUNT(*)                                              AS accounts,
    ROUND(100.0 * AVG(is_default), 1)                     AS default_rate_pct,
    ROUND(AVG(credit_limit), 0)                           AS avg_limit,
    ROUND(SUM(is_default * avg_bill), 0)                  AS expected_loss_proxy
FROM fact_account
GROUP BY limit_band, age_band, education;

-- ---------------------------------------------------------------------
-- 4) Delinquency trend across the 6 statement months (LAG window)
--    Share of the book delinquent each month, and the MoM change.
-- ---------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_delinquency_trend AS
WITH monthly AS (
    SELECT statement_seq, statement_month,
           ROUND(100.0 * AVG(is_delinquent), 2) AS delinquent_pct
    FROM fact_payment_history
    GROUP BY statement_seq, statement_month
)
SELECT
    statement_seq, statement_month, delinquent_pct,
    ROUND(delinquent_pct - LAG(delinquent_pct) OVER (ORDER BY statement_seq), 2) AS mom_change
FROM monthly
ORDER BY statement_seq;

-- ---------------------------------------------------------------------
-- 5) Utilization band vs default
-- ---------------------------------------------------------------------
CREATE OR REPLACE VIEW vw_default_by_utilization AS
SELECT
    util_band,
    COUNT(*)                            AS accounts,
    ROUND(100.0 * AVG(is_default), 1)   AS default_rate_pct
FROM fact_account
WHERE util_band IS NOT NULL
GROUP BY util_band;
