-- B3. Top 3 SKUs per category by 4-week INR value, with share of category value
WITH sku_value AS (
    SELECT f.sku_id, s.category, SUM(f.value_inr) AS value_4w_inr
    FROM forecast_next4w f
    INNER JOIN sku_master s ON f.sku_id = s.sku_id
    GROUP BY f.sku_id, s.category
),
ranked AS (
    SELECT sku_id, category, value_4w_inr,
           RANK() OVER (PARTITION BY category ORDER BY value_4w_inr DESC) AS rank_in_category,
           SUM(value_4w_inr) OVER (PARTITION BY category) AS category_value_inr
    FROM sku_value
)
SELECT category, rank_in_category, sku_id,
       ROUND(value_4w_inr, 2) AS value_4w_inr,
       ROUND(100.0 * value_4w_inr / category_value_inr, 2) AS share_of_category_pct
FROM ranked
WHERE rank_in_category <= 3
ORDER BY category, rank_in_category;
