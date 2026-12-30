from financial_metrics import summarise
def insights(d):
    out=[]; d=d.assign(year=d.date.dt.year)
    y=summarise(d,'year')
    if len(y)>1:
        a,b=y.iloc[-2],y.iloc[-1]
        out.append(('Year on year',f"Revenue {b.revenue/a.revenue-1:+.1%}; operating margin {a.operating_margin:.1%} to {b.operating_margin:.1%} ({int(a.year)} to {int(b.year)}).",
          'If margin falls while revenue rises, growth is costing more. Check unit costs and opex before chasing volume.'))
    p=summarise(d,'product'); w=p.loc[p.gross_margin.idxmin()]
    out.append(('Weakest product margin',f"{w['product']}: {w.revenue/p.revenue.sum():.0%} of revenue at {w.gross_margin:.1%} gross margin.",
      'Possible cause: pricing or input cost. Review supplier cost and test a price change.'))
    g=summarise(d,'region'); w=g.loc[g.operating_margin.idxmin()]
    share=d[d.region==w.region].marketing_spend.sum()/w.revenue
    out.append(('Weakest region',f"{w.region}: operating margin {w.operating_margin:.1%}; marketing is {share:.1%} of revenue against {d.marketing_spend.sum()/d.revenue.sum():.1%} overall.",
      'Marketing may be inefficient here. This is an association, not proof; trial a lower budget and compare.'))
    t=summarise(d,None)
    out.append(('Budget',f"Operating expense variance {t.opex_variance/t.budget_opex:+.1%} against budget.",'Review the months and regions with the largest overspend.'))
    return out
