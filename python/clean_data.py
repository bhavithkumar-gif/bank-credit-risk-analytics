"""
clean_data.py
-------------
Cleans the UCI "Default of Credit Card Clients" dataset and builds the
analytical tables (star schema) for the credit-risk analysis.

    python python/clean_data.py

Input : data/raw/credit_default_raw.csv  (fetched by python/fetch_data.py)
Output: data/processed/*.csv

The raw file uses coded column names (X1..X23, Y). The UCI documentation maps
them as below - the first thing we do is rename to something a human (and a
recruiter) can read. Amounts are in New Taiwan Dollars (NT$).
"""

import os
import numpy as np
import pandas as pd

RAW = os.path.join("data", "raw", "credit_default_raw.csv")
OUT = os.path.join("data", "processed")

# UCI code -> readable name
RENAME = {
    "X1": "credit_limit", "X2": "sex_code", "X3": "education_code",
    "X4": "marriage_code", "X5": "age",
    # repayment status, most recent (Sep) to oldest (Apr)
    "X6": "pay_sep", "X7": "pay_aug", "X8": "pay_jul",
    "X9": "pay_jun", "X10": "pay_may", "X11": "pay_apr",
    # bill statement amount
    "X12": "bill_sep", "X13": "bill_aug", "X14": "bill_jul",
    "X15": "bill_jun", "X16": "bill_may", "X17": "bill_apr",
    # amount paid
    "X18": "paid_sep", "X19": "paid_aug", "X20": "paid_jul",
    "X21": "paid_jun", "X22": "paid_may", "X23": "paid_apr",
    "Y": "is_default",
}

SEX = {1: "Male", 2: "Female"}
EDUCATION = {1: "Graduate school", 2: "University", 3: "High school"}
MARRIAGE = {1: "Married", 2: "Single", 3: "Other"}

# chronological order Apr(oldest) -> Sep(newest); used for the long history table
MONTHS = ["apr", "may", "jun", "jul", "aug", "sep"]


def load():
    if not os.path.exists(RAW):
        raise SystemExit(f"Missing {RAW}. Run: python python/fetch_data.py")
    df = pd.read_csv(RAW).rename(columns=RENAME)
    df = df.reset_index(drop=True)
    df["account_id"] = df.index + 1          # raw file has no id column
    print(f"Loaded {df.shape[0]:,} accounts x {df.shape[1]} columns")
    return df


def decode(df):
    df["sex"] = df["sex_code"].map(SEX).fillna("Unknown")
    df["education"] = df["education_code"].map(EDUCATION).fillna("Other/Unknown")
    df["marriage"] = df["marriage_code"].map(MARRIAGE).fillna("Other/Unknown")
    return df


def engineer(df):
    pay_cols = [f"pay_{m}" for m in MONTHS]
    bill_cols = [f"bill_{m}" for m in MONTHS]
    paid_cols = [f"paid_{m}" for m in MONTHS]

    # delinquency: pay status >= 1 means that many months past due.
    # values -2/-1/0 mean no-use / paid-duly / revolving (not delinquent).
    delinq = df[pay_cols].clip(lower=0)
    df["max_delinquency"] = delinq.max(axis=1)
    df["months_delinquent"] = (df[pay_cols] >= 1).sum(axis=1)
    df["ever_delinquent"] = (df["max_delinquency"] >= 1).astype(int)
    df["recent_delinquency"] = (df["pay_sep"] >= 1).astype(int)  # most recent month

    # exposure / utilization
    df["avg_bill"] = df[bill_cols].clip(lower=0).mean(axis=1)
    df["avg_paid"] = df[paid_cols].mean(axis=1)
    df["utilization"] = (df["avg_bill"] / df["credit_limit"]).clip(lower=0, upper=2)

    total_bill = df[bill_cols].clip(lower=0).sum(axis=1)
    total_paid = df[paid_cols].sum(axis=1)
    df["payment_ratio"] = np.where(total_bill > 0, total_paid / total_bill, np.nan)

    # bands (these become the segments the CRO slices by)
    df["age_band"] = pd.cut(df["age"], [0, 25, 35, 45, 55, 200],
                            labels=["<25", "25-34", "35-44", "45-54", "55+"],
                            right=False)
    df["limit_band"] = pd.qcut(df["credit_limit"], 5,
                               labels=["Q1 lowest", "Q2", "Q3", "Q4", "Q5 highest"])
    df["util_band"] = pd.cut(df["utilization"], [-0.01, 0.1, 0.3, 0.6, 0.9, 5],
                             labels=["0-10%", "10-30%", "30-60%", "60-90%", "90%+"])
    return df


def build_payment_history(df):
    """Unpivot the 6 monthly columns into a long account-month table."""
    rows = []
    for i, m in enumerate(MONTHS, start=1):       # i = chronological seq (1=Apr)
        part = pd.DataFrame({
            "account_id": df["account_id"],
            "statement_seq": i,
            "statement_month": m,
            "pay_status": df[f"pay_{m}"],
            "is_delinquent": (df[f"pay_{m}"] >= 1).astype(int),
            "bill_amt": df[f"bill_{m}"],
            "paid_amt": df[f"paid_{m}"],
        })
        rows.append(part)
    return pd.concat(rows, ignore_index=True)


def main():
    os.makedirs(OUT, exist_ok=True)
    df = decode(load())
    df = engineer(df)

    fact_account = df[[
        "account_id", "credit_limit", "limit_band", "age", "age_band",
        "sex", "education", "marriage",
        "max_delinquency", "months_delinquent", "ever_delinquent",
        "recent_delinquency", "avg_bill", "avg_paid", "utilization",
        "util_band", "payment_ratio", "is_default",
    ]]

    dim_sex = pd.DataFrame({"sex": list(SEX.values())})
    dim_education = pd.DataFrame({"education": list(EDUCATION.values()) + ["Other/Unknown"]})
    dim_marriage = pd.DataFrame({"marriage": list(MARRIAGE.values()) + ["Other/Unknown"]})
    payment_history = build_payment_history(df)

    out = {
        "fact_account": fact_account,
        "fact_payment_history": payment_history,
        "dim_sex": dim_sex,
        "dim_education": dim_education,
        "dim_marriage": dim_marriage,
    }
    print("\nWriting processed tables ...")
    for name, t in out.items():
        p = os.path.join(OUT, f"{name}.csv")
        t.to_csv(p, index=False)
        print(f"  {name:22s} {t.shape[0]:>7,} rows -> {p}")

    print("\nSanity check (real numbers):")
    print(f"  Accounts                 : {len(fact_account):,}")
    print(f"  Overall default rate     : {fact_account['is_default'].mean():.1%}")
    print(f"  Avg credit limit         : NT$ {fact_account['credit_limit'].mean():,.0f}")
    print(f"  Ever-delinquent share    : {fact_account['ever_delinquent'].mean():.1%}")
    print("\n  Default rate by recent delinquency:")
    g = fact_account.groupby("recent_delinquency")["is_default"].mean()
    print(f"    not delinquent (Sep) : {g.get(0, float('nan')):.1%}")
    print(f"    delinquent (Sep)     : {g.get(1, float('nan')):.1%}")
    print("\n  Default rate by limit band:")
    print(fact_account.groupby("limit_band", observed=True)["is_default"].mean().round(3).to_string())
    print("\nDone.")


if __name__ == "__main__":
    main()
