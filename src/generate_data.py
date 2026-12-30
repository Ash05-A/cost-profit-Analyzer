"""Synthetic monthly records, 2023-2025. Patterns are planted on purpose."""
import numpy as np, pandas as pd
PRODUCTS={'Basic Sensor':('Hardware',800,620,260),'Pro Sensor':('Hardware',2200,1300,80),
          'Analytics Licence':('Software',3000,900,45),'Support Plan':('Services',1500,800,60)}
REGIONS={'West':1.3,'South':1.1,'North':0.9,'East':0.6}
def generate(seed=42):
    r=np.random.default_rng(seed); rows=[]
    for i,d in enumerate(pd.date_range('2023-01-01','2025-12-01',freq='MS')):
        for p,(cat,price,cost,base) in PRODUCTS.items():
            for reg,size in REGIONS.items():
                season=1.2 if d.month in (10,11,12) else 1.0
                units=int(base*size*season*(1+0.006*i)*r.normal(1,.08))
                inflation=1+(0.009*max(i-23,0) if cat=='Hardware' else 0)
                revenue=units*price
                mkt=revenue*(0.13 if reg=='East' else 0.06)*r.normal(1,.1)
                opex=base*size*price*0.09*r.normal(1,.05)
                rows.append([d.strftime('%Y-%m-%d'),p,cat,reg,units,price,round(cost*inflation*r.normal(1,.02),2),
                             round(mkt,2),round(opex,2),round(base*size*price*(0.09+0.07*season),2)])
    df=pd.DataFrame(rows,columns='date product category region units unit_price unit_cost marketing_spend other_opex budget_opex'.split())
    bad=df.iloc[[5,50,200,300]].copy()
    bad.iloc[0,0]='not-a-date'; bad.iloc[1,5]=-10; bad.iloc[2,4]=np.nan; bad.iloc[3,3]=' west '
    return pd.concat([df,bad.iloc[:3],df.iloc[[300]].assign(region=' west ')],ignore_index=True)
if __name__=='__main__': generate().to_csv('data/raw/transactions.csv',index=False)
