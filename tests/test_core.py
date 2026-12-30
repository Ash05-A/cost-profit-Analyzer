import sys, sqlite3, pandas as pd, pytest
sys.path.insert(0,'src')
from generate_data import generate
from data_cleaning import clean
from financial_metrics import add_metrics, summarise
from analysis import backtest
def test_formulas():
    r=add_metrics(pd.DataFrame([dict(units=10,unit_price=100,unit_cost=60,marketing_spend=50,other_opex=100,budget_opex=120)])).iloc[0]
    assert (r.revenue,r.gross_profit,r.operating_profit)==(1000,400,250)
def test_cleaning():
    df,rep=clean(generate())
    assert rep['clean_rows']==576 and rep['invalid_dates']==1 and rep['negative_values']==1
    assert not df.duplicated(['date','product','region']).any()
def test_sql_matches_pandas():
    d=add_metrics(clean(generate())[0])
    with sqlite3.connect('data/processed/business.db') as con:
        total=con.execute('select sum(units*unit_price) from sales').fetchone()[0]
        for q in open('sql/business_analysis.sql').read().split(';'):
            if q.strip(): assert con.execute(q).fetchall()
    assert total==pytest.approx(summarise(d,None).revenue)
def test_backtest_needs_history(): assert backtest([1,2,3]) is None
def test_app_runs():
    from streamlit.testing.v1 import AppTest
    at=AppTest.from_file('../dashboard/app.py',default_timeout=60).run(); assert not at.exception
    at.sidebar.multiselect[1].set_value(['East']).run(); assert not at.exception
