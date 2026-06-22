-- =====================================================================
-- 05_performance_optimization.sql  |  Indexing + before/after timing
-- =====================================================================
SET search_path TO analytics, public;

-- ---- BEFORE: segment aggregation with no supporting index -----------
EXPLAIN (ANALYZE, BUFFERS)
SELECT limit_band, age_band, AVG(is_default)
FROM fact_account
GROUP BY limit_band, age_band;

-- ---- Indexes for the common slice/group patterns --------------------
CREATE INDEX IF NOT EXISTS idx_acct_limit_band  ON fact_account (limit_band);
CREATE INDEX IF NOT EXISTS idx_acct_age_band    ON fact_account (age_band);
CREATE INDEX IF NOT EXISTS idx_acct_default     ON fact_account (is_default);
-- composite for the limit x age segment view
CREATE INDEX IF NOT EXISTS idx_acct_segment     ON fact_account (limit_band, age_band);
-- payment history is filtered/grouped by month
CREATE INDEX IF NOT EXISTS idx_pay_seq          ON fact_payment_history (statement_seq);

ANALYZE fact_account;
ANALYZE fact_payment_history;

-- ---- AFTER: same query, should use the composite index --------------
EXPLAIN (ANALYZE, BUFFERS)
SELECT limit_band, age_band, AVG(is_default)
FROM fact_account
GROUP BY limit_band, age_band;
