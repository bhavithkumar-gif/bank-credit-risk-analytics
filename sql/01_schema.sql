-- =====================================================================
-- 01_schema.sql  |  Credit-risk analytics warehouse (PostgreSQL)
-- ---------------------------------------------------------------------
-- Builds the schema + tables and loads the processed CSVs produced by
-- python/clean_data.py.
--
--     createdb credit_risk
--     psql -d credit_risk -f sql/01_schema.sql      (run from project root)
-- =====================================================================

CREATE SCHEMA IF NOT EXISTS analytics;
SET search_path TO analytics, public;

DROP TABLE IF EXISTS fact_account, fact_payment_history,
    dim_sex, dim_education, dim_marriage CASCADE;

-- one row per credit-card account, with engineered risk features
CREATE TABLE fact_account (
    account_id          INTEGER PRIMARY KEY,
    credit_limit        NUMERIC,        -- NT$
    limit_band          VARCHAR(12),
    age                 INTEGER,
    age_band            VARCHAR(8),
    sex                 VARCHAR(10),
    education           VARCHAR(20),
    marriage            VARCHAR(15),
    max_delinquency     INTEGER,        -- worst months-past-due over last 6 statements
    months_delinquent   INTEGER,        -- count of the 6 months that were late
    ever_delinquent     SMALLINT,
    recent_delinquency  SMALLINT,       -- late in the most recent month?
    avg_bill            NUMERIC,
    avg_paid            NUMERIC,
    utilization         NUMERIC,        -- avg bill / credit limit
    util_band           VARCHAR(10),
    payment_ratio       NUMERIC,
    is_default          SMALLINT        -- target: defaulted next month
);

-- one row per account per statement month (6 months) - long format
CREATE TABLE fact_payment_history (
    account_id      INTEGER REFERENCES fact_account(account_id),
    statement_seq   INTEGER,            -- 1 = Apr (oldest) ... 6 = Sep (newest)
    statement_month VARCHAR(3),
    pay_status      INTEGER,            -- -2/-1/0 = not late; >=1 = months past due
    is_delinquent   SMALLINT,
    bill_amt        NUMERIC,
    paid_amt        NUMERIC,
    PRIMARY KEY (account_id, statement_seq)
);

CREATE TABLE dim_sex       (sex VARCHAR(10) PRIMARY KEY);
CREATE TABLE dim_education (education VARCHAR(20) PRIMARY KEY);
CREATE TABLE dim_marriage  (marriage VARCHAR(15) PRIMARY KEY);

-- ---- load (client-side \copy, paths relative to the project root) ----
\copy fact_account         FROM 'data/processed/fact_account.csv'         WITH (FORMAT csv, HEADER true);
\copy fact_payment_history FROM 'data/processed/fact_payment_history.csv' WITH (FORMAT csv, HEADER true);
\copy dim_sex              FROM 'data/processed/dim_sex.csv'              WITH (FORMAT csv, HEADER true);
\copy dim_education        FROM 'data/processed/dim_education.csv'        WITH (FORMAT csv, HEADER true);
\copy dim_marriage         FROM 'data/processed/dim_marriage.csv'        WITH (FORMAT csv, HEADER true);

SELECT 'fact_account' AS table, COUNT(*) FROM fact_account
UNION ALL SELECT 'fact_payment_history', COUNT(*) FROM fact_payment_history;
