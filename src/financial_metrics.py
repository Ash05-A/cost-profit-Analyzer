import pandas as pd


SUMS = [
    "revenue",
    "cogs",
    "gross_profit",
    "opex",
    "budget_opex",
    "operating_profit"
]


REQUIRED_COLUMNS = [
    "units",
    "unit_price",
    "unit_cost",
    "marketing_spend",
    "other_opex",
    "budget_opex"
]


def add_metrics(df):
    """
    Calculate financial metrics for each transaction.

    Returns a copy of the input DataFrame with additional
    revenue, cost, profit and operating expense columns.
    """

    if df.empty:
        raise ValueError("Input DataFrame is empty.")

    missing_columns = [
        col for col in REQUIRED_COLUMNS if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    d = df.copy()

    for col in REQUIRED_COLUMNS:
        d[col] = pd.to_numeric(d[col], errors="raise")

    d["revenue"] = d["units"] * d["unit_price"]

    d["cogs"] = d["units"] * d["unit_cost"]

    d["gross_profit"] = d["revenue"] - d["cogs"]

    d["opex"] = (
        d["marketing_spend"] + d["other_opex"]
    )

    d["operating_profit"] = (
        d["gross_profit"] - d["opex"]
    )

    return d


def summarise(d, by=None):
    """
    Generate financial summaries overall or by a grouping column.

    Positive opex_variance indicates overspending.
    Negative opex_variance indicates underspending.
    """

    missing_columns = [
        col for col in SUMS if col not in d.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing financial metric columns: {missing_columns}"
        )

    if by is not None and by not in d.columns:
        raise ValueError(
            f"Grouping column '{by}' does not exist."
        )

    if by:
        g = d.groupby(by)[SUMS].sum()
    else:
        g = d[SUMS].sum().to_frame().T

    g["gross_margin"] = (
        g["gross_profit"] /
        g["revenue"].where(g["revenue"] != 0)
    )

    g["operating_margin"] = (
        g["operating_profit"] /
        g["revenue"].where(g["revenue"] != 0)
    )

    g["opex_variance"] = (
        g["opex"] - g["budget_opex"]
    )

    return g.reset_index() if by else g.iloc[0]