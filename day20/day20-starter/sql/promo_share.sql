-- Share of open days with a daily promo, per store type, in 2015.
-- Reviewed with the sql-quality-check skill (v1.0.0).
-- Run it with: run_query("promo_share", {}, conn)
SELECT StoreType,
       ROUND(100.0 * SUM(Promo) / COUNT(*), 1) AS promo_share
FROM store_days
WHERE Date >= '2015-01-01' AND Date <= '2015-12-31'
GROUP BY StoreType
ORDER BY StoreType
