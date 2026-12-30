"""Synthetic monthly records, 2023-2025. Patterns are planted on purpose."""
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
OUTPUT_FILE = RAW_DATA_DIR / "transactions.csv"

PRODUCTS = {
    "Basic Sensor": ("Hardware", 800, 620, 260),
    "Pro Sensor": ("Hardware", 2200, 1300, 80),
    "Analytics Licence": ("Software", 3000, 900, 45),
    "Support Plan": ("Services", 1500, 800, 60),
}
REGIONS = {"West": 1.3, "South": 1.1, "North": 0.9, "East": 0.6}


def generate(seed=42):
    r = np.random.default_rng(seed)
    rows = []

    for i, d in enumerate(pd.date_range("2023-01-01", "2025-12-01", freq="MS")):
        for product, (category, price, cost, base) in PRODUCTS.items():
            for region, size in REGIONS.items():
                season = 1.2 if d.month in (10, 11, 12) else 1.0
                units = int(base * size * season * (1 + 0.006 * i) * r.normal(1, 0.08))
                inflation = 1 + (0.009 * max(i - 23, 0) if category == "Hardware" else 0)
                revenue = units * price
                marketing = revenue * (0.13 if region == "East" else 0.06) * r.normal(1, 0.1)
                opex = base * size * price * 0.09 * r.normal(1, 0.05)
                rows.append([
                    d.strftime("%Y-%m-%d"), product, category, region, units, price,
                    round(cost * inflation * r.normal(1, 0.02), 2),
                    round(marketing, 2), round(opex, 2),
                    round(base * size * price * (0.09 + 0.07 * season), 2),
                ])

    columns = (
        "date product category region units unit_price unit_cost "
        "marketing_spend other_opex budget_opex"
    ).split()
    df = pd.DataFrame(rows, columns=columns)

    # Add known data-quality cases for demonstrating the cleaning pipeline.
    bad = df.iloc[[5, 50, 200, 300]].copy()
    bad.iloc[0, 0] = "not-a-date"
    bad.iloc[1, 5] = -10
    bad.iloc[2, 4] = np.nan
    bad.iloc[3, 3] = " west "
    return pd.concat(
        [df, bad.iloc[:3], df.iloc[[300]].assign(region=" west ")],
        ignore_index=True,
    )


if __name__ == "__main__":
    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
    generate().to_csv(OUTPUT_FILE, index=False)
    print(f"Generated dataset: {OUTPUT_FILE}")
