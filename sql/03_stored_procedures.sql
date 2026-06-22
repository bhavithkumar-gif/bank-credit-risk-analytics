-- =====================================================================
-- 03_stored_procedures.sql  |  Parameterised functions + a procedure
-- =====================================================================
SET search_path TO analytics, public;

-- ---------------------------------------------------------------------
-- fn_segment_default(min_accounts) - ranked segments by default rate,
-- ignoring thin segments.  SELECT * FROM fn_segment_default(200);
-- ---------------------------------------------------------------------
CREATE OR REPLACE FUNCTION fn_segment_default(p_min_accounts INT DEFAULT 200)
RETURNS TABLE (
    limit_band       VARCHAR,
    age_band         VARCHAR,
    accounts         BIGINT,
    default_rate_pct NUMERIC,
    risk_rank        BIGINT
)
LANGUAGE sql
AS $$
    SELECT limit_band, age_band,
           COUNT(*)                          AS accounts,
           ROUND(100.0*AVG(is_default),1)    AS default_rate_pct,
           RANK() OVER (ORDER BY AVG(is_default) DESC) AS risk_rank
    FROM fact_account
    GROUP BY limit_band, age_band
    HAVING COUNT(*) >= p_min_accounts
    ORDER BY default_rate_pct DESC;
$$;

-- ---------------------------------------------------------------------
-- fn_expected_loss() - portfolio expected-loss proxy by limit band.
-- EL ~ default_rate * exposure(avg bill).
-- ---------------------------------------------------------------------
CREATE OR REPLACE FUNCTION fn_expected_loss()
RETURNS TABLE (
    limit_band          VARCHAR,
    accounts            BIGINT,
    default_rate_pct    NUMERIC,
    exposure            NUMERIC,
    expected_loss       NUMERIC
)
LANGUAGE sql
AS $$
    SELECT limit_band,
           COUNT(*)                         AS accounts,
           ROUND(100.0*AVG(is_default),1)   AS default_rate_pct,
           ROUND(SUM(avg_bill),0)           AS exposure,
           ROUND(SUM(is_default*avg_bill),0) AS expected_loss
    FROM fact_account
    GROUP BY limit_band
    ORDER BY expected_loss DESC;
$$;

-- ---------------------------------------------------------------------
-- sp_refresh_kpi_snapshot() - rebuild a small KPI table for the dashboard
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS kpi_snapshot (
    metric VARCHAR(50) PRIMARY KEY,
    value  NUMERIC,
    refreshed_at TIMESTAMP DEFAULT now()
);

CREATE OR REPLACE PROCEDURE sp_refresh_kpi_snapshot()
LANGUAGE plpgsql
AS $$
BEGIN
    TRUNCATE kpi_snapshot;
    INSERT INTO kpi_snapshot(metric, value)
    SELECT 'accounts',            COUNT(*)                        FROM fact_account;
    INSERT INTO kpi_snapshot(metric, value)
    SELECT 'default_rate_pct',    ROUND(100.0*AVG(is_default),1)  FROM fact_account;
    INSERT INTO kpi_snapshot(metric, value)
    SELECT 'ever_delinquent_pct', ROUND(100.0*AVG(ever_delinquent),1) FROM fact_account;
    INSERT INTO kpi_snapshot(metric, value)
    SELECT 'avg_credit_limit',    ROUND(AVG(credit_limit),0)      FROM fact_account;
    INSERT INTO kpi_snapshot(metric, value)
    SELECT 'expected_loss',       ROUND(SUM(is_default*avg_bill),0) FROM fact_account;
    RAISE NOTICE 'kpi_snapshot refreshed at %', now();
END;
$$;
