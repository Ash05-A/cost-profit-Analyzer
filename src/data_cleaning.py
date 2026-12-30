import sqlite3, json, pandas as pd
NUM=['units','unit_price','unit_cost','marketing_spend','other_opex','budget_opex']
KEY=['date','product','region']
def clean(raw):
    df=raw.copy(); rep={'raw_rows':len(df),'missing_values':int(df.isna().sum().sum())}
    for c in ['product','category','region']: df[c]=df[c].str.strip()
    df['region']=df['region'].str.title()
    df['date']=pd.to_datetime(df['date'],errors='coerce')
    for c in NUM: df[c]=pd.to_numeric(df[c],errors='coerce')
    def drop(mask,name):
        nonlocal df; rep[name]=int(mask.sum()); df=df[~mask]
    drop(df['date'].isna(),'invalid_dates')
    drop(df[NUM].isna().any(axis=1),'missing_or_non_numeric')
    drop((df[NUM]<0).any(axis=1),'negative_values')
    drop(df.duplicated(KEY),'duplicates')
    q=df.groupby('product')['units'].quantile([.25,.75]).unstack(); iqr=q[.75]-q[.25]
    lo=df['product'].map(q[.25]-1.5*iqr); hi=df['product'].map(q[.75]+1.5*iqr)
    df=df.assign(units_outlier=(df['units']<lo)|(df['units']>hi))
    rep['outliers_flagged_not_removed']=int(df['units_outlier'].sum()); rep['clean_rows']=len(df)
    return df.reset_index(drop=True),rep
if __name__=='__main__':
    df,rep=clean(pd.read_csv('data/raw/transactions.csv'))
    df.to_csv('data/processed/clean.csv',index=False)
    json.dump(rep,open('data/processed/quality_report.json','w'),indent=1)
    with sqlite3.connect('data/processed/business.db') as con:
        df.assign(date=df['date'].dt.strftime('%Y-%m-%d')).drop(columns='category').to_sql('sales',con,index=False,if_exists='replace')
        df[['product','category']].drop_duplicates().to_sql('products',con,index=False,if_exists='replace')
    print(rep)
