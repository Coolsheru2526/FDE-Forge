-- Sales per open day, month by month, for one store, January to July 2015.
-- Reviewed with the sql-quality-check skill (v1.0.0).
-- Run it with: run_query("store_month_sales", {"store": 1}, conn)
SELECT substr(Date, 1, 7) AS month,
       ROUND(AVG(Sales), 2) AS sales_per_day,
       COUNT(*) AS store_days
FROM store_days
WHERE Store = :store AND Date >= '2015-01-01'
GROUP BY month
ORDER BY month
