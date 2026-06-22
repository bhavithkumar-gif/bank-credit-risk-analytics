# Risk Advisory Deck — Storyboard

8 slides, consulting-style (Situation → Insight → Action). Build in PowerPoint;
pull charts from `assets/`. Titles are written as the *takeaway* — the habit
Big-4 interviewers look for. This deck is the differentiator for consulting roles.

| # | Slide title (the message) | Visual |
|---|---|---|
| 1 | Credit Risk Review — *where default concentrates and what to do* | Title + 3 KPIs (22.1% default, 33.6% ever-delinquent, AUC 0.745) |
| 2 | One in five accounts defaults — but the risk is not evenly spread | Default rate KPI + segment teaser |
| 3 | Recent delinquency is our strongest early warning (13.8% → 50.3%) | `assets/default_by_delinquency.png` |
| 4 | The lower the credit limit, the higher the default | `assets/default_by_limit.png` |
| 5 | High utilization flags stress (32.6% default at 90%+) | `assets/default_by_utilization.png` |
| 6 | The book was deteriorating — delinquency 10% → 23% in six months | delinquency trend (SQL Q7) |
| 7 | A transparent scorecard ranks risk (AUC 0.745), driven by delinquency | `assets/scorecard_drivers.png` |
| 8 | Three actions, prioritised by impact × effort | recommendation table |

**Delivery tips**
- One message per slide; the title states it, the chart proves it.
- Quantify every claim (%, ×, NT$).
- Lead with the recommendation and expected impact, not the chart.
- Name the limitation (proxy EL, single snapshot) — shows risk maturity.
