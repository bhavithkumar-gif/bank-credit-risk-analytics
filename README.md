# Retail Bank Credit Default Risk Analytics

A credit-risk advisory case study on **30,000 real credit-card accounts**:
**SQL → Python → Power BI**, framed as a deliverable for a bank's Chief Risk
Officer. The goal — find *where default risk concentrates* and turn it into a
defensible, quantified lending-policy recommendation.

> **Stack:** PostgreSQL · Python (pandas, scikit-learn) · Power BI · 30K accounts × 6 months of behaviour

---

## Dashboard

A 3-page Chief-Risk-Officer dashboard built in Power BI on the real data.

**Page 1 — Portfolio Risk Overview**
![Portfolio Risk Overview](assets/dashboard_page1.png)

**Page 2 — Segment Deep-Dive**
![Segment Deep-Dive](assets/dashboard_page2.png)

**Page 3 — Early Warning & Trend**
![Early Warning & Trend](assets/dashboard_page3.png)

---

## The business question

The card portfolio's default rate is **22.1%**. Leadership needs to know:
- Which **customer segments** default most?
- What **early-warning signals** predict default?
- How much **capital is at risk**, and where should we **tighten policy**?

## Dataset

[UCI "Default of Credit Card Clients"](https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients)
— 30,000 accounts from a Taiwanese bank (2005), with credit limit, demographics,
6 months of repayment status / bill / payment, and a default flag. Real bank
data, downloads with no account needed (`python/fetch_data.py`).
Full schema in [`documentation/data_dictionary.md`](documentation/data_dictionary.md).

## Architecture

```
UCI ML Repository (fetch_data.py)
      │
      ▼  python/clean_data.py        decode codes, engineer risk features, star schema
data/processed/ (fact_account + fact_payment_history + dims)
      │
      ├──▼ python/eda.py             risk charts + headline numbers
      ├──▼ python/scorecard.py       logistic-regression default model (AUC 0.745)
      ├──▼ sql/ + python/run_sql.py  segment risk, delinquency, expected loss
      └──▼ Power BI                  CRO risk dashboard
                  │
                  ▼
        Risk dashboard + advisory deck + policy recommendation
```

## Key findings (all from the real data)

- **Recent delinquency is the #1 early-warning signal.** Accounts current in the
  most recent month default **13.8%**; those late default **50.3%** — a **3.6×**
  jump. Severity compounds it: 0 late months → **11.7%** default, 6 late months → **70.3%**.
- **Risk falls as credit limit rises.** Default drops monotonically from **31.8%**
  (lowest-limit quintile) to **13.8%** (highest) — low-limit customers are the risky book.
- **High utilization signals stress.** Default climbs **15.6% → 32.6%** as
  utilization goes from low to 90%+.
- **The book deteriorated into the observation window** — monthly delinquency rose
  from **10.3% (Apr) to 22.7% (Sep)**.
- **A simple, interpretable scorecard** (logistic regression) reaches **ROC-AUC 0.745**,
  with delinquency history as the dominant driver — defensible for regulators.

## Recommendations (executive)

1. **Make recent delinquency a hard early-warning trigger** — proactively manage
   the 6,818 recently-late accounts (50% default risk) before charge-off.
2. **Re-underwrite the low-limit / high-utilization segment** — that's where
   default concentrates; tighten limit increases and tighten new approvals there.
3. **Deploy the scorecard for monitoring** — score the book monthly and route
   high-PD accounts to collections/limit-management early.

Full write-up in [`reports/cro_risk_recommendation.md`](reports/) and the deck in [`presentation/`](presentation/).

## Reproduce

```bash
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt
python python/fetch_data.py        # downloads the UCI data
python python/clean_data.py        # builds data/processed/*
python python/eda.py               # charts + headline numbers
python python/scorecard.py         # the default model
python python/run_sql.py           # runs the analysis (DuckDB) -> reports/sql_results/

# or load into PostgreSQL:
createdb credit_risk
psql -d credit_risk -f sql/01_schema.sql
psql -d credit_risk -f sql/02_views.sql
psql -d credit_risk -f sql/03_stored_procedures.sql
```

## Skills demonstrated

`SQL` (CTEs, window functions, stored procedures, optimization) ·
`Python` (pandas feature engineering, scikit-learn scorecard) ·
`Power BI` (modelling, DAX, CRO dashboard) ·
`Credit Risk` (default rates, delinquency analysis, expected loss, segmentation, scorecard) ·
`Consulting` (root-cause + a policy recommendation deck)
