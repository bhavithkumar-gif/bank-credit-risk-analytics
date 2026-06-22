# Data Dictionary

Source: **UCI "Default of Credit Card Clients"** — 30,000 real credit-card
accounts from a Taiwanese bank (April–September 2005). Amounts in New Taiwan
Dollars (NT$). The raw file uses coded columns (`X1…X23`, `Y`);
`python/clean_data.py` decodes them and builds the star schema below.

## Model

```
 dim_sex          fact_account ── fact_payment_history (6 rows per account)
 dim_education ──     │
 dim_marriage ──      │
```

## fact_account  (grain: one credit-card account)

| Column | Type | Description |
|---|---|---|
| account_id | int (PK) | Account identifier |
| credit_limit | numeric | Credit limit (NT$) |
| limit_band | varchar | Credit-limit quintile (Q1 lowest … Q5 highest) |
| age | int | Customer age |
| age_band | varchar | <25 / 25-34 / 35-44 / 45-54 / 55+ |
| sex | varchar | Male / Female |
| education | varchar | Graduate school / University / High school / Other |
| marriage | varchar | Married / Single / Other |
| max_delinquency | int | Worst months-past-due across the last 6 statements |
| months_delinquent | int | How many of the 6 months were late (≥1) |
| ever_delinquent | smallint | 1 if late in any of the 6 months |
| recent_delinquency | smallint | 1 if late in the most recent month (Sep) |
| avg_bill | numeric | Average bill statement over 6 months (NT$) |
| avg_paid | numeric | Average payment over 6 months (NT$) |
| utilization | numeric | avg_bill / credit_limit (capped 0–2) |
| util_band | varchar | 0-10% / 10-30% / 30-60% / 60-90% / 90%+ |
| payment_ratio | numeric | total paid / total billed |
| **is_default** | smallint | **Target:** 1 = defaulted next month |

## fact_payment_history  (grain: one account × one statement month)

| Column | Type | Description |
|---|---|---|
| account_id | int | FK → fact_account |
| statement_seq | int | 1 = Apr (oldest) … 6 = Sep (newest) |
| statement_month | varchar | apr…sep |
| pay_status | int | Repayment status: −2/−1/0 = not late; ≥1 = months past due |
| is_delinquent | smallint | 1 if pay_status ≥ 1 |
| bill_amt | numeric | Bill statement that month (NT$) |
| paid_amt | numeric | Amount paid that month (NT$) |

## dim_sex / dim_education / dim_marriage
Small lookup tables of the decoded label values (used as Power BI dimensions).

## Notes on the source codes (for reference)
- `PAY_*` original values: −2 = no consumption, −1 = paid in full, 0 = revolving
  credit, 1–9 = that many months past due. We treat ≥1 as delinquent.
- `EDUCATION` codes 0/4/5/6 collapse to "Other/Unknown"; `MARRIAGE` 0 → "Other".
