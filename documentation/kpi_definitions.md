# KPI Definitions

Single source of truth for every metric in the dashboard and deck.

| KPI | Definition | Formula | Where |
|---|---|---|---|
| **Default Rate** | Share of accounts that defaulted next month | `AVG(is_default)` | DAX `Default Rate`, view `vw_default_by_limit` |
| **Accounts** | Number of credit accounts | `COUNT(account_id)` | DAX `Accounts` |
| **Avg Credit Limit** | Mean credit limit (NT$) | `AVG(credit_limit)` | DAX `Avg Credit Limit` |
| **Ever-Delinquent %** | Share late in any of the last 6 months | `AVG(ever_delinquent)` | DAX `Ever Delinquent %` |
| **Recent-Delinquent %** | Share late in the most recent month | `AVG(recent_delinquency)` | DAX `Recent Delinquent %` |
| **Expected Loss (proxy)** | Default rate × exposure | `SUM(is_default × avg_bill)` | DAX `Expected Loss`, `fn_expected_loss` |
| **Default Rate by Segment** | Default rate per limit/age/education band | `AVG(is_default)` grouped | views, SQL Q1/Q5 |
| **Delinquency Rate (monthly)** | Share of the book delinquent in a month | `AVG(is_delinquent)` | `vw_delinquency_trend`, SQL Q7 |
| **Utilization** | Credit used vs limit | `avg_bill / credit_limit` | engineered, SQL Q4 |
| **Model AUC** | Scorecard ranking power | ROC-AUC on holdout | `python/scorecard.py` |

## Business rules / decisions
- **Default** = the dataset target "default payment next month" (renamed
  `is_default` to avoid the SQL reserved word).
- **Delinquent** = repayment status ≥ 1 month past due (codes −2/−1/0 are *not*
  delinquent — they mean no-use / paid-in-full / revolving).
- **Expected Loss is a proxy** (default rate × average bill as exposure); a real
  EL would use PD × EAD × LGD, which we note as a limitation.
- **Exposure** uses average bill amount as a stand-in for balance at risk.
