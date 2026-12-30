-- 1. Monthly revenue, gross profit and month-on-month change
WITH m AS (SELECT date, SUM(units*unit_price) revenue, SUM(units*(unit_price-unit_cost)) gross_profit FROM sales GROUP BY date)
SELECT *, gross_profit-LAG(gross_profit) OVER (ORDER BY date) profit_change FROM m ORDER BY date;
-- 2. Which products and categories earn the most? (join + ranking)
SELECT p.category, s.product, SUM(units*(unit_price-unit_cost)-marketing_spend-other_opex) op_profit,
 RANK() OVER (ORDER BY SUM(units*(unit_price-unit_cost)-marketing_spend-other_opex) DESC) rnk
FROM sales s JOIN products p ON p.product=s.product GROUP BY p.category,s.product;
-- 3. Which regions under-perform? (CASE)
SELECT region, margin, CASE WHEN margin<0.10 THEN 'Review' ELSE 'On track' END status FROM
 (SELECT region, SUM(units*(unit_price-unit_cost)-marketing_spend-other_opex)*1.0/SUM(units*unit_price) margin FROM sales GROUP BY region);
-- 4. Cost composition
WITH c AS (SELECT 'COGS' item, SUM(units*unit_cost) amt FROM sales
 UNION ALL SELECT 'Marketing', SUM(marketing_spend) FROM sales UNION ALL SELECT 'Other opex', SUM(other_opex) FROM sales)
SELECT item, amt, amt/SUM(amt) OVER () share FROM c ORDER BY amt DESC;
-- 5. Opex against budget by region and year
SELECT region, substr(date,1,4) year, SUM(marketing_spend+other_opex-budget_opex) variance FROM sales GROUP BY region,year ORDER BY variance DESC;
