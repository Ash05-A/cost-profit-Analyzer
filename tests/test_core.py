from pathlib import Path
import sqlite3
import sys

import pandas as pd
import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from generate_data import generate
from data_cleaning import clean
from financial_metrics import add_metrics, summarise
from analysis import backtest


def test_formulas():
    row = add_metrics(pd.DataFrame([{
        "units": 10,
        "unit_price": 100,
        "unit_cost": 60,
        "marketing_spend": 50,
        "other_opex": 100,
        "budget_opex": 120,
    }])).iloc[0]
    assert (row.revenue, row.gross_profit, row.operating_profit) == (1000, 400, 250)


def test_cleaning():
    df, report = clean(generate())
    assert report["clean_rows"] == 576
    assert report["invalid_dates"] == 1
    assert report["negative_values"] == 1
    assert not df.duplicated(["date", "product", "region"]).any()


def test_sql_matches_pandas():
    database = PROJECT_ROOT / "data" / "processed" / "business.db"
    sql_file = PROJECT_ROOT / "sql" / "business_analysis.sql"
    assert database.exists(), "Run src/data_cleaning.py before running the test suite."

    data = add_metrics(clean(generate())[0])
    with sqlite3.connect(database) as connection:
        total = connection.execute(
            "SELECT SUM(units * unit_price) FROM sales"
        ).fetchone()[0]
        for query in sql_file.read_text(encoding="utf-8").split(";"):
            if query.strip():
                assert connection.execute(query).fetchall()

    assert total == pytest.approx(summarise(data, None).revenue)


def test_backtest_needs_history():
    assert backtest([1, 2, 3]) is None


def test_app_runs():
    from streamlit.testing.v1 import AppTest

    app_file = PROJECT_ROOT / "dashboard" / "app.py"
    app_test = AppTest.from_file(str(app_file), default_timeout=60).run()
    assert not app_test.exception
    app_test.sidebar.multiselect[1].set_value(["East"]).run()
    assert not app_test.exception
