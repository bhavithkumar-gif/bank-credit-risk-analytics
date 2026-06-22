-- =====================================================================
-- 04_business_queries.sql  |  The questions a Chief Risk Officer asks
-- ---------------------------------------------------------------------
-- One block = one question, the query, and what to look for. Run them
-- one at a time.
-- =====================================================================
SET search_path TO analytics, public;


-- Q1 -----------------------------------------------------------------
-- "Which customer segments are riskiest?"  Limit x age, ranked.
SELECT
    limit_band, age_band,
    COUNT(*)                                       AS accounts,
    ROUND(100.0 * AVG(is_default), 1)              AS default_rate_pct,
    RANK() OVER (ORDER BY AVG(is_default) DESC)    AS risk_rank
FROM fact_account
GROUP BY limit_band, age_band
HAVING COUNT(*) >= 200
ORDER BY default_rate_pct DESC
LIMIT 10;


-- Q2 -----------------------------------------------------------------
-- "Are we mispricing risk - giving big limits to risky customers?"
-- High-limit accounts (Q4/Q5) that are already delinquent.
SELECT
    limit_band,
    COUNT(*)                                                    AS accounts,
    COUNT(*) FILTER (WHERE ever_delinquent = 1)                 AS delinquent_accts,
    ROUND(100.0 * AVG(ever_delinquent), 1)                      AS delinquent_pct,
    ROUND(100.0 * AVG(is_default), 1)                           AS default_rate_pct,
    ROUND(AVG(credit_limit), 0)                                 AS avg_limit
FROM fact_account
WHERE limit_band IN ('Q4', 'Q5 highest')
GROUP BY limit_band;


-- Q3 -----------------------------------------------------------------
-- "Is recent delinquency an early-warning signal?"  (it's the best one)
SELECT
    CASE recent_delinquency WHEN 1 THEN 'Late in most recent month'
                            ELSE 'Current in most recent month' END AS recent_status,
    COUNT(*)                              AS accounts,
    ROUND(100.0 * AVG(is_default), 1)     AS default_rate_pct
FROM fact_account
GROUP BY recent_delinquency;


-- Q4 -----------------------------------------------------------------
-- "How does credit utilization relate to default?"
SELECT util_band,
       COUNT(*)                           AS accounts,
       ROUND(100.0 * AVG(is_default), 1)  AS default_rate_pct
FROM fact_account
WHERE util_band IS NOT NULL
GROUP BY util_band
ORDER BY util_band;


-- Q5 -----------------------------------------------------------------
-- "Default rate by education and marital status."
SELECT education, marriage,
       COUNT(*)                           AS accounts,
       ROUND(100.0 * AVG(is_default), 1)  AS default_rate_pct
FROM fact_account
GROUP BY education, marriage
HAVING COUNT(*) >= 200
ORDER BY default_rate_pct DESC
LIMIT 12;


-- Q6 -----------------------------------------------------------------
-- "Where is expected loss concentrated?"  Pareto with running total.
WITH seg AS (
    SELECT limit_band, age_band,
           SUM(is_default * avg_bill) AS expected_loss
    FROM fact_account
    GROUP BY limit_band, age_band
)
SELECT
    limit_band, age_band,
    ROUND(expected_loss, 0)                                              AS expected_loss,
    ROUND(100.0 * expected_loss / SUM(expected_loss) OVER (), 1)         AS pct_of_total,
    ROUND(100.0 * SUM(expected_loss) OVER (ORDER BY expected_loss DESC)
                / SUM(expected_loss) OVER (), 1)                         AS cumulative_pct
FROM seg
ORDER BY expected_loss DESC
LIMIT 12;


-- Q7 -----------------------------------------------------------------
-- "Is the book deteriorating month to month?"  Delinquency trend (LAG).
WITH monthly AS (
    SELECT statement_seq, statement_month,
           ROUND(100.0 * AVG(is_delinquent), 2) AS delinquent_pct
    FROM fact_payment_history
    GROUP BY statement_seq, statement_month
)
SELECT statement_seq, statement_month, delinquent_pct,
       ROUND(delinquent_pct - LAG(delinquent_pct) OVER (ORDER BY statement_seq), 2) AS mom_change
FROM monthly
ORDER BY statement_seq;


-- Q8 -----------------------------------------------------------------
-- "Does delinquency severity (how many months late) escalate default?"
SELECT months_delinquent,
       COUNT(*)                           AS accounts,
       ROUND(100.0 * AVG(is_default), 1)  AS default_rate_pct
FROM fact_account
GROUP BY months_delinquent
ORDER BY months_delinquent;
