# Credit Risk Review — Recommendation to the Chief Risk Officer

**Portfolio:** 30,000 credit-card accounts · **Prepared by:** [Your Name]
**Data:** 6 months of behaviour + default outcome

> Source for the 1-page PDF. All figures computed in `python/eda.py`,
> `python/run_sql.py`, and `python/scorecard.py`. Keep to one page when exported.

---

### Situation
The card book carries a **22.1% default rate**. Risk is not evenly spread — it
concentrates in identifiable segments and is preceded by clear behavioural signals.
This review pinpoints where to act.

### Key findings
1. **Recent delinquency is the strongest early warning.** Accounts late in the
   most recent month default at **50.3%** vs **13.8%** for current accounts (3.6×).
   Severity compounds: 6 late months → **70.3%** default.
2. **Low credit limits = the risky book.** Default falls from **31.8%** (lowest
   quintile) to **13.8%** (highest). High utilization adds risk (**32.6%** at 90%+).
3. **The book was deteriorating** — monthly delinquency rose **10.3% → 22.7%**
   over the window.
4. **A transparent scorecard ranks risk well** (ROC-AUC **0.745**), driven by
   delinquency history — defensible to regulators.

### Recommendations (prioritised by impact × effort)
| # | Action | Why | Expected impact |
|---|---|---|---|
| 1 | Hard early-warning trigger on recent delinquency | 6,818 accounts at ~50% default | Intervene before charge-off on the highest-PD pool |
| 2 | Re-underwrite low-limit / high-utilization segment | Default concentrates there (31.8%) | Cut new-vintage losses in the risky book |
| 3 | Deploy the scorecard for monthly monitoring | AUC 0.745, interpretable | Systematic, auditable risk ranking |

### Limitations
- Expected loss is a proxy (default rate × average bill); a production model would
  use PD × EAD × LGD.
- Single snapshot (2005) — directional, not a live PD model.

### Next steps
- Stand up the Power BI risk dashboard as a monthly risk-committee view.
- Pilot the early-warning trigger on a hold-out and measure roll-rate reduction.
