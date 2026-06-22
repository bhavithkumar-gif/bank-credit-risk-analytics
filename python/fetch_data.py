"""
fetch_data.py
-------------
Downloads the UCI "Default of Credit Card Clients" dataset (id 350) straight
from the UCI ML Repository - no account or API key needed - and saves it to
data/raw/.

    python python/fetch_data.py
"""

import os
import pandas as pd
from ucimlrepo import fetch_ucirepo


def main():
    os.makedirs(os.path.join("data", "raw"), exist_ok=True)
    print("Fetching UCI dataset 350 (Default of Credit Card Clients) ...")
    d = fetch_ucirepo(id=350)
    df = pd.concat([d.data.features, d.data.targets], axis=1)
    out = os.path.join("data", "raw", "credit_default_raw.csv")
    df.to_csv(out, index=False)
    print(f"Saved {df.shape[0]:,} rows x {df.shape[1]} cols -> {out}")


if __name__ == "__main__":
    main()
