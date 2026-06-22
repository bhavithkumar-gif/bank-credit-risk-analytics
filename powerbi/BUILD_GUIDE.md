# Power BI Build Guide — CRO Credit Risk Dashboard

Exact steps + every DAX measure to build `credit_risk.pbix`. Connect to the
processed CSVs in `data/processed/`.

## 1. Load
Get Data → Text/CSV → load **`fact_account.csv`** and **`fact_payment_history.csv`**
(the dim CSVs are optional — `fact_account` already holds the labels we slice by).

Check column types after load (Data view): `credit_limit, age, max_delinquency,
months_delinquent, ever_delinquent, recent_delinquency, avg_bill, avg_paid,
utilization, payment_ratio, is_default` should all be **numbers**; the `*_band`,
`sex`, `education`, `marriage` columns are **text**.

## 2. Model
One relationship: `fact_payment_history[account_id]` → `fact_account[account_id]`
(many-to-one, single direction).

## 3. Measures (in a `_measures` table)
```DAX
Accounts            = COUNTROWS ( fact_account )
Default Accounts    = CALCULATE ( COUNTROWS ( fact_account ), fact_account[is_default] = 1 )
Default Rate        = DIVIDE ( [Default Accounts], [Accounts] )
Avg Credit Limit    = AVERAGE ( fact_account[credit_limit] )
Ever Delinquent %   = AVERAGE ( fact_account[ever_delinquent] )
Recent Delinquent % = AVERAGE ( fact_account[recent_delinquency] )
Expected Loss       = SUMX ( fact_account, fact_account[is_default] * fact_account[avg_bill] )
Delinquency Rate    = AVERAGE ( fact_payment_history[is_delinquent] )
```
Format `Default Rate`, `Ever Delinquent %`, `Recent Delinquent %`,
`Delinquency Rate` as **Percentage (1 dp)**; `Avg Credit Limit` and
`Expected Loss` as whole numbers.

**Sort fix:** select `fact_payment_history[statement_month]` → Column tools →
**Sort by column** → `statement_seq` (so Apr…Sep plot in order).

## 4. Pages

**Page 1 — Portfolio Risk Overview**
- Cards: Accounts, Default Rate, Avg Credit Limit, Ever Delinquent %, Expected Loss
- Column: Default Rate by `limit_band` (the risk gradient)
- Column: Default Rate by `max_delinquency` (the staircase: ~12% → ~84%)
- Bar: Default Rate by `age_band`

**Page 2 — Segment Deep-Dive**
- Column: Default Rate by `util_band`
- Bar: Default Rate by `education`
- Matrix: rows `limit_band`, columns `age_band`, values **Default Rate** →
  add **conditional formatting** (background colour scale) = a risk heatmap
- Column: Expected Loss by `limit_band`

**Page 3 — Early Warning & Trend**
- Card/column: Default Rate by `recent_delinquency` (0 = current, 1 = late) — the headline (13.8% vs 50.3%)
- Line: `Delinquency Rate` by `statement_month` (rises 10% → 23%)
- Column: Default Rate by `months_delinquent` (severity)
- Text box: scorecard note — "Logistic regression AUC 0.745; top drivers =
  recent/max/months delinquency" (+ `assets/scorecard_drivers.png`)

## 5. Interactivity
- Slicers: `limit_band`, `age_band`, `education`, `sex` (sync across pages)
- Title each visual as the insight, not the field name.

## 6. Export
- Save as `powerbi/credit_risk.pbix`
- `File → Export → PDF` → `reports/dashboard.pdf`
- Snip each page to `assets/dashboard_pageN.png` for the README
