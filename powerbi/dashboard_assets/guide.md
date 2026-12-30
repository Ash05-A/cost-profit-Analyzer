# Power BI implementation guide (no .pbix is included; DAX is untested)
Load data/processed/clean.csv as `Sales`. Create a date table, relate it to Sales[date] and mark it as the date table:
Calendar = CALENDAR(DATE(2023,1,1), DATE(2025,12,31))
## Measures
Revenue = SUMX(Sales, Sales[units]*Sales[unit_price])
COGS = SUMX(Sales, Sales[units]*Sales[unit_cost])
Gross Profit = [Revenue]-[COGS]
Opex = SUM(Sales[marketing_spend])+SUM(Sales[other_opex])
Operating Profit = [Gross Profit]-[Opex]
Gross Margin % = DIVIDE([Gross Profit],[Revenue])
Operating Margin % = DIVIDE([Operating Profit],[Revenue])
Opex Variance = [Opex]-SUM(Sales[budget_opex])
Revenue MoM % = VAR p=CALCULATE([Revenue],DATEADD('Calendar'[Date],-1,MONTH)) RETURN DIVIDE([Revenue]-p,p)
Revenue YoY % = VAR p=CALCULATE([Revenue],SAMEPERIODLASTYEAR('Calendar'[Date])) RETURN DIVIDE([Revenue]-p,p)
## Pages
1. Executive: KPI cards and monthly trend.
2. Products and regions: clustered bars and a margin matrix.
3. Costs: composition donut, opex against budget.
Slicers: year, region, category, product.
