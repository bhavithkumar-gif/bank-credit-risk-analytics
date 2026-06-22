"""
run_sql.py
----------
Runs the credit-risk analysis against the processed tables using DuckDB
(zero-install, PostgreSQL-style SQL). Reproduces the key business questions
so results are verifiable on any machine. Canonical scripts live in sql/.

    python python/run_sql.py     -> prints results + saves reports/sql_results/*.csv
"""

import os
import duckdb
import pandas as pd

PROC = os.path.join("data", "processed")
OUT = os.path.join("reports", "sql_results")
os.makedirs(OUT, exist_ok=True)
pd.options.display.width = 150

con = duckdb.connect()
con.execute(f"CREATE TABLE fact_account AS SELECT * FROM read_csv_auto('{PROC}/fact_account.csv', header=true)")
con.execute(f"CREATE TABLE fact_payment_history AS SELECT * FROM read_csv_auto('{PROC}/fact_payment_history.csv', header=true)")


def run(title, sql, save_as=None, show=12):
    print("\n" + "=" * 78 + f"\n{title}\n" + "=" * 78)
    df = con.execute(sql).fetchdf()
    print(df.head(show).to_string(index=False))
    if save_as:
        df.to_csv(os.path.join(OUT, save_as), index=False)
    return df


run("Q1 - Riskiest segments (limit x age), ranked  [RANK window]", """
SELECT limit_band, age_band, COUNT(*) AS accounts,
       ROUND(100.0*AVG(is_default),1) AS default_rate_pct,
       RANK() OVER (ORDER BY AVG(is_default) DESC) AS risk_rank
FROM fact_account GROUP BY 1,2 HAVING COUNT(*)>=200
ORDER BY default_rate_pct DESC LIMIT 10;
""", "q1_riskiest_segments.csv")

run("Q3 - Recent delinquency as an early-warning signal", """
SELECT CASE recent_delinquency WHEN 1 THEN 'Late most recent month'
                               ELSE 'Current most recent month' END AS recent_status,
       COUNT(*) AS accounts, ROUND(100.0*AVG(is_default),1) AS default_rate_pct
FROM fact_account GROUP BY recent_delinquency;
""", "q3_early_warning.csv")

run("Default rate by credit-limit band (the risk gradient)", """
SELECT limit_band, COUNT(*) AS accounts,
       ROUND(100.0*AVG(is_default),1) AS default_rate_pct,
       ROUND(AVG(credit_limit),0) AS avg_limit
FROM fact_account GROUP BY 1
ORDER BY default_rate_pct DESC;
""", "default_by_limit.csv")

run("Q4 - Utilization vs default", """
SELECT util_band, COUNT(*) AS accounts, ROUND(100.0*AVG(is_default),1) AS default_rate_pct
FROM fact_account WHERE util_band IS NOT NULL GROUP BY 1
ORDER BY default_rate_pct;
""", "q4_utilization.csv")

run("Q6 - Expected-loss concentration (Pareto, running total window)", """
WITH seg AS (
  SELECT limit_band, age_band, SUM(is_default*avg_bill) AS expected_loss
  FROM fact_account GROUP BY 1,2
)
SELECT limit_band, age_band, ROUND(expected_loss,0) AS expected_loss,
       ROUND(100.0*expected_loss/SUM(expected_loss) OVER (),1) AS pct_of_total,
       ROUND(100.0*SUM(expected_loss) OVER (ORDER BY expected_loss DESC)
                 /SUM(expected_loss) OVER (),1) AS cumulative_pct
FROM seg ORDER BY expected_loss DESC LIMIT 12;
""", "q6_expected_loss.csv")

run("Q7 - Delinquency trend across statement months (LAG window)", """
WITH monthly AS (
  SELECT statement_seq, statement_month, ROUND(100.0*AVG(is_delinquent),2) AS delinquent_pct
  FROM fact_payment_history GROUP BY 1,2
)
SELECT statement_seq, statement_month, delinquent_pct,
       ROUND(delinquent_pct - LAG(delinquent_pct) OVER (ORDER BY statement_seq),2) AS mom_change
FROM monthly ORDER BY statement_seq;
""", "q7_delinquency_trend.csv")

run("Q8 - Default rate by delinquency severity (months late)", """
SELECT months_delinquent, COUNT(*) AS accounts,
       ROUND(100.0*AVG(is_default),1) AS default_rate_pct
FROM fact_account GROUP BY 1 ORDER BY 1;
""", "q8_severity.csv")

print(f"\nAll results saved to {OUT}/")
con.close()
