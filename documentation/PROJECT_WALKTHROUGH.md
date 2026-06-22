# Project Walkthrough

Stage-by-stage record of how the credit-risk analysis was built.

## Architecture
```
UCI ML Repository (fetch_data.py)
   │
   ▼ python/clean_data.py     decode codes, engineer risk features, star schema
data/processed/ (fact_account + fact_payment_history + dims)
   │
   ├─▼ python/eda.py          risk charts + headline numbers
   ├─▼ python/scorecard.py    logistic-regression default model (AUC 0.745)
   ├─▼ sql/ + run_sql.py      segment risk, delinquency, expected loss
   └─▼ Power BI               CRO risk dashboard (3 pages)
              │
              ▼
     Risk dashboard + advisory deck + policy recommendation
```

## Stage 1 — Data
UCI "Default of Credit Card Clients": 30,000 accounts, a Taiwan bank, 6 months of
behaviour + a default flag. Fetched directly (no account) via `ucimlrepo`.

## Stage 2 — ETL (`python/clean_data.py`)
- Decodes coded columns (X1..X23 → readable names; sex/education/marriage labels).
- Engineers risk features: `max_delinquency`, `months_delinquent`,
  `recent_delinquency`, `utilization`, `payment_ratio`, plus limit/age/util bands.
- Builds two facts: **fact_account** (one row per account) and
  **fact_payment_history** (one row per account-month, by unpivoting the 6 months).
- Renames the target to `is_default` (avoids the SQL reserved word).

## Stage 3 — EDA (`python/eda.py`)
Headline: recent delinquency lifts default 13.8% → 50.3% (3.6×); risk falls as
credit limit rises (31.8% → 13.8%); high utilization adds risk (→ 32.6%).

## Stage 4 — Scorecard (`python/scorecard.py`)
Interpretable logistic regression, ROC-AUC **0.745**. Standardised coefficients
show delinquency history (recent/max/months) as the dominant default drivers and
high credit limit as protective. Interpretability > raw accuracy in credit risk.

## Stage 5 — SQL (`sql/`)
Schema + load, risk views, functions + a procedure, business queries, and
indexing. Window functions: RANK (segment risk), LAG (delinquency trend),
SUM() OVER (expected-loss Pareto). Reproducible via `python/run_sql.py` (DuckDB);
results in `reports/sql_results/`.

## Stage 6 — Model (Power BI)
Two facts related on `account_id` (fact_payment_history → fact_account). Risk
bands precomputed in Python, so they slice cleanly with no calculated columns.

## Stage 7 — Dashboard (3 pages)
- **Portfolio Risk Overview** — KPIs, default by limit, the delinquency staircase, default by age.
- **Segment Deep-Dive** — utilization, education, limit×age risk matrix, expected loss.
- **Early Warning & Trend** — recent-delinquency headline, delinquency trend, severity, scorecard note.

## Key findings
- Recent delinquency: 13.8% → 50.3% default (3.6×); severity 11.7% → 70.3%.
- Risk falls with credit limit (31.8% → 13.8%); rises with utilization (→ 32.6%).
- Book deteriorated: monthly delinquency 10.3% → 22.7%.
- Scorecard AUC 0.745, driven by delinquency history.

## Recommendations
1. Hard early-warning trigger on recent delinquency (6,818 accounts ~50% PD).
2. Re-underwrite the low-limit / high-utilization segment.
3. Deploy the scorecard for monthly monitoring.

## Limitations
Expected loss is a proxy (default rate × avg bill); a production model would use
PD × EAD × LGD. Single 2005 snapshot — directional, not a live PD model.
