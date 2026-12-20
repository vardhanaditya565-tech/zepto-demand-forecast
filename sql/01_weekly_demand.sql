-- A2. Weekly demand table (R1: weekly_units = 7 * mean of non-blank daily units)
SELECT d.sku_id,
       c.week_no,
       c.week_start,
       c.is_festive_week,
       c.festival_label,
       7 * AVG(d.units_sold) AS weekly_units,
       MAX(d.price_inr) AS price_inr
FROM clean_daily_sales d
INNER JOIN calendar c ON d.sale_date = c.date
GROUP BY d.sku_id, c.week_no, c.week_start, c.is_festive_week, c.festival_label
ORDER BY d.sku_id, c.week_no;
