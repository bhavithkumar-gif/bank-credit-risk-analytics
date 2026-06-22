"""
scorecard.py
------------
A simple, interpretable credit-default scorecard: logistic regression on the
engineered features. Reports AUC and the drivers of default. Interpretability
matters more than raw accuracy in credit risk - regulators (and a CRO) need to
understand *why* an account is flagged.

    python python/scorecard.py
"""

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, classification_report

PROC = os.path.join("data", "processed")
ASSETS = "assets"
sns.set_theme(style="whitegrid")
os.makedirs(ASSETS, exist_ok=True)

FEATURES = [
    "credit_limit", "age", "max_delinquency", "months_delinquent",
    "recent_delinquency", "avg_bill", "avg_paid", "utilization", "payment_ratio",
]


def main():
    df = pd.read_csv(os.path.join(PROC, "fact_account.csv"))
    df["payment_ratio"] = df["payment_ratio"].fillna(df["payment_ratio"].median())

    X = df[FEATURES].values
    y = df["is_default"].values

    X_tr, X_te, y_tr, y_te = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y)

    scaler = StandardScaler().fit(X_tr)
    model = LogisticRegression(max_iter=1000, class_weight="balanced")
    model.fit(scaler.transform(X_tr), y_tr)

    proba = model.predict_proba(scaler.transform(X_te))[:, 1]
    auc = roc_auc_score(y_te, proba)

    print(f"\nTest ROC-AUC: {auc:.3f}")
    print("\nClassification report (threshold 0.5):")
    print(classification_report(y_te, (proba >= 0.5).astype(int),
                                target_names=["no default", "default"]))

    # standardized coefficients = relative driver strength
    coef = pd.Series(model.coef_[0], index=FEATURES).sort_values()
    print("Default drivers (standardized logistic coefficients):")
    print(coef.round(3).to_string())

    plt.figure(figsize=(8, 4.5))
    colors = ["#27AE60" if v < 0 else "#C0392B" for v in coef.values]
    plt.barh(coef.index, coef.values, color=colors)
    plt.axvline(0, color="black", linewidth=0.8)
    plt.title(f"Default Drivers (Logistic Regression, AUC={auc:.3f})")
    plt.xlabel("Standardized coefficient  (red = raises default risk)")
    plt.tight_layout()
    plt.savefig(os.path.join(ASSETS, "scorecard_drivers.png"), dpi=120)
    plt.close()
    print(f"\nSaved {ASSETS}/scorecard_drivers.png")


if __name__ == "__main__":
    main()
