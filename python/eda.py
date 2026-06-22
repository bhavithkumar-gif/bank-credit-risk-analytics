"""
eda.py
------
Exploratory analysis on the cleaned credit tables. Produces the charts used in
the README/deck and prints the headline risk numbers - all from the real data.

    python python/eda.py
"""

import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

PROC = os.path.join("data", "processed")
ASSETS = "assets"
sns.set_theme(style="whitegrid")
os.makedirs(ASSETS, exist_ok=True)


def load():
    return pd.read_csv(os.path.join(PROC, "fact_account.csv"))


def _rate_plot(df, col, order, fname, title, xlabel):
    g = (df.groupby(col, observed=True)["is_default"].mean() * 100).reindex(order)
    plt.figure(figsize=(8, 4.5))
    ax = sns.barplot(x=g.index.astype(str), y=g.values, color="#C0392B")
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel("Default rate (%)")
    for i, v in enumerate(g.values):
        ax.text(i, v + 0.4, f"{v:.0f}%", ha="center", fontsize=9)
    plt.tight_layout()
    plt.savefig(os.path.join(ASSETS, fname), dpi=120)
    plt.close()


def main():
    df = load()

    print("\n============= HEADLINE RISK NUMBERS (real data) =============")
    print(f"Accounts                 : {len(df):,}")
    print(f"Overall default rate     : {df['is_default'].mean():.1%}")
    print(f"Avg credit limit         : NT$ {df['credit_limit'].mean():,.0f}")
    print(f"Ever-delinquent share    : {df['ever_delinquent'].mean():.1%}")
    nd = df.loc[df.recent_delinquency == 0, "is_default"].mean()
    d = df.loc[df.recent_delinquency == 1, "is_default"].mean()
    print(f"\nDefault rate - clean last month   : {nd:.1%}")
    print(f"Default rate - late last month    : {d:.1%}")
    print(f"=> recent delinquency lifts default {d/nd:.1f}x")
    print("============================================================\n")

    _rate_plot(df, "limit_band",
               ["Q1 lowest", "Q2", "Q3", "Q4", "Q5 highest"],
               "default_by_limit.png",
               "Default Rate by Credit-Limit Band", "Credit limit (quintile)")

    _rate_plot(df, "max_delinquency",
               sorted(df["max_delinquency"].unique()),
               "default_by_delinquency.png",
               "Default Rate by Worst Delinquency (months past due)",
               "Max months past due in last 6 months")

    _rate_plot(df, "age_band",
               ["<25", "25-34", "35-44", "45-54", "55+"],
               "default_by_age.png",
               "Default Rate by Age Band", "Age band")

    _rate_plot(df, "util_band",
               ["0-10%", "10-30%", "30-60%", "60-90%", "90%+"],
               "default_by_utilization.png",
               "Default Rate by Credit Utilization", "Utilization band")

    print(f"Charts saved to {ASSETS}/ "
          "(default_by_limit, default_by_delinquency, default_by_age, default_by_utilization)")


if __name__ == "__main__":
    main()
