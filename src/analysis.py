import numpy as np, pandas as pd
from financial_metrics import summarise
def monthly(d):
    m=summarise(d,'date').sort_values('date')
    m['revenue_mom']=m.revenue.pct_change(); m['revenue_yoy']=m.revenue.pct_change(12)
    return m
def pareto(d,by='product'):
    s=d.groupby(by).revenue.sum().sort_values(ascending=False)
    return pd.DataFrame({'revenue':s,'cumulative_share':s.cumsum()/s.sum()})
def backtest(series,test=12):
    """Rolling one-step-ahead MAPE; each forecast sees only earlier months."""
    y=np.asarray(series,float); err={'naive':[],'seasonal_naive':[],'linear_trend':[]}
    if len(y)<test+12: return None
    for t in range(len(y)-test,len(y)):
        b,a=np.polyfit(np.arange(t),y[:t],1)
        for k,f in zip(err,[y[t-1],y[t-12],a+b*t]): err[k].append(abs(y[t]-f)/abs(y[t]))
    return {k:float(np.mean(v)) for k,v in err.items()}
