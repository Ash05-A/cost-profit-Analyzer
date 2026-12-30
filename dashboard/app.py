import sys, json, pathlib, pandas as pd, plotly.express as px, streamlit as st
ROOT=pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'src'))
from financial_metrics import add_metrics, summarise
from analysis import monthly, pareto, backtest
from insights import insights
st.set_page_config(page_title='Cost & Profit Analytics',layout='wide')
st.title('Cost & Profit Analytics'); st.caption('Synthetic data. Not a real company.')
all_=add_metrics(pd.read_csv(ROOT/'data/processed/clean.csv',parse_dates=['date']))
d=all_
for col in ['category','region','product']:
    pick=st.sidebar.multiselect(col.title(),sorted(all_[col].unique()))
    if pick: d=d[d[col].isin(pick)]
years=st.sidebar.multiselect('Year',sorted(all_.date.dt.year.unique()))
if years: d=d[d.date.dt.year.isin(years)]
if d.empty: st.warning('No records match these filters.'); st.stop()
t=summarise(d,None)
for c,(k,v) in zip(st.columns(4),[('Revenue',f'₹{t.revenue/1e7:.2f} Cr'),('Gross margin',f'{t.gross_margin:.1%}'),('Operating profit',f'₹{t.operating_profit/1e7:.2f} Cr'),('Operating margin',f'{t.operating_margin:.1%}')]): c.metric(k,v)
tabs=st.tabs(['Trends','Products & regions','Costs','Insights','Data quality'])
m=monthly(d)
with tabs[0]:
    st.plotly_chart(px.line(m,x='date',y=['revenue','gross_profit','operating_profit']))
    st.plotly_chart(px.line(m,x='date',y=['gross_margin','operating_margin']))
    b=backtest(m.revenue)
    st.write('Forecast backtest, revenue MAPE (last 12 months):',{k:f'{v:.1%}' for k,v in b.items()} if b else 'Needs at least 24 months.')
with tabs[1]:
    for by in ['product','region']: st.plotly_chart(px.bar(summarise(d,by),x=by,y=['revenue','operating_profit'],barmode='group'))
    st.dataframe(pareto(d))
with tabs[2]:
    st.plotly_chart(px.pie(values=[d.cogs.sum(),d.marketing_spend.sum(),d.other_opex.sum()],names=['COGS','Marketing','Other opex']))
    st.plotly_chart(px.line(m,x='date',y=['opex','budget_opex']))
with tabs[3]:
    for title,evidence,action in insights(d): st.subheader(title); st.write(evidence); st.write(action)
with tabs[4]: st.json(json.load(open(ROOT/'data/processed/quality_report.json')))
st.download_button('Download monthly report',m.to_csv(index=False),'monthly_report.csv')
