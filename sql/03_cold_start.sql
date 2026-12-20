-- E3(a). SKUs with fewer than 4 non-festive weeks in weeks 133 to 144 (R2 rule at origin 144)
WITH counts AS (
    SELECT s.sku_id, s.sku_name, s.category,
           SUM(CASE WHEN w.is_festive_week = 0 AND w.week_no BETWEEN 133 AND 144 THEN 1 ELSE 0 END) AS non_festive_weeks_133_144
    FROM sku_master s
    LEFT JOIN weekly_demand w ON w.sku_id = s.sku_id
    GROUP BY s.sku_id, s.sku_name, s.category
)
SELECT sku_id, sku_name, category, non_festive_weeks_133_144
FROM counts
WHERE non_festive_weeks_133_144 < 4
ORDER BY sku_id;
