"""Clean generated transaction data and build reporting outputs."""
import json
import sqlite3
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_FILE = PROJECT_ROOT / "data" / "raw" / "transactions.csv"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
CLEAN_FILE = PROCESSED_DIR / "clean.csv"
QUALITY_FILE = PROCESSED_DIR / "quality_report.json"
DATABASE_FILE = PROCESSED_DIR / "business.db"

NUM = ["units", "unit_price", "unit_cost", "marketing_spend", "other_opex", "budget_opex"]
KEY = ["date", "product", "region"]


def clean(raw):
    df = raw.copy()
    rep = {"raw_rows": len(df), "missing_values": int(df.isna().sum().sum())}

    for column in ["product", "category", "region"]:
        df[column] = df[column].str.strip()
    df["region"] = df["region"].str.title()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")

    for column in NUM:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    def drop(mask, name):
        nonlocal df
        rep[name] = int(mask.sum())
        df = df[~mask]

    drop(df["date"].isna(), "invalid_dates")
    drop(df[NUM].isna().any(axis=1), "missing_or_non_numeric")
    drop((df[NUM] < 0).any(axis=1), "negative_values")
    drop(df.duplicated(KEY), "duplicates")

    quartiles = df.groupby("product")["units"].quantile([0.25, 0.75]).unstack()
    iqr = quartiles[0.75] - quartiles[0.25]
    lower = df["product"].map(quartiles[0.25] - 1.5 * iqr)
    upper = df["product"].map(quartiles[0.75] + 1.5 * iqr)
    df = df.assign(units_outlier=(df["units"] < lower) | (df["units"] > upper))

    rep["outliers_flagged_not_removed"] = int(df["units_outlier"].sum())
    rep["clean_rows"] = len(df)
    return df.reset_index(drop=True), rep


if __name__ == "__main__":
    if not RAW_FILE.exists():
        raise FileNotFoundError(
            f"Raw dataset not found at {RAW_FILE}. "
            "Run 'python src/generate_data.py' from the project root first."
        )

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    df, report = clean(pd.read_csv(RAW_FILE))
    df.to_csv(CLEAN_FILE, index=False)

    with QUALITY_FILE.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=1)

    with sqlite3.connect(DATABASE_FILE) as connection:
        (
            df.assign(date=df["date"].dt.strftime("%Y-%m-%d"))
            .drop(columns="category")
            .to_sql("sales", connection, index=False, if_exists="replace")
        )
        df[["product", "category"]].drop_duplicates().to_sql(
            "products", connection, index=False, if_exists="replace"
        )

    print(report)
