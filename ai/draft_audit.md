# D2. Audit of the supplied AI draft

Question asked: Diwali-week uplift for 2024 by category = Diwali-week units divided by average weekly units of the 12 weeks before it, excluding festive weeks. The draft was run on the raw tables; its output is the "Draft" columns below.

## Defects found (six; at least four required)

1. **Wrong Diwali week.** Draft uses week_no = 95, but calendar shows week 95 (21 Oct 2024) is "Diwali run-up" and week 96 (28 Oct 2024) is "Diwali". Proof: `SELECT DISTINCT week_no, week_start, festival_label FROM calendar WHERE week_no IN (95, 96)`. Fix: week_no = 96, baseline weeks 84–95.
2. **Festive weeks not excluded from baseline.** Draft averages weeks 83–94 with no is_festive_week filter; that window contains 4 festive weeks (86 Raksha Bandhan, 88 Ganesh Chaturthi, 92–93 Navratri), leaving only 8 non-festive weeks, and it is also the wrong 12 weeks for Diwali week 96 (84–95, of which 7 are non-festive). Fix: `WHERE week_no BETWEEN 84 AND 95 AND is_festive_week = 0`.
3. **Raw table and join loss.** Draft joins raw_daily_sales to sku_master on uncleaned sku_id; raw has 96 distinct sku_id values versus 33 clean, and 2,149 of 30,374 rows fail the join (lowercase or trailing-space IDs), silently dropping about 7% of sales. Fix: use cleaned weekly_demand (A1/A2), where all 33 SKUs join.
4. **SUM instead of R1 weekly units.** Draft sums daily units_sold, so blank days (254 blanks after cleaning; 24 in weeks 83–96) count as zero sales. R1 defines weekly_units = 7 times the mean of non-blank daily units. Fix: sum weekly_units from weekly_demand.
5. **Entry errors and duplicates included.** Raw data contains 12 units_sold values above 1,000 (one in the window: SKU012, 28 Sep 2024, 4,347 units, week 91) and 50 exact duplicate rows (1 in weeks 83–96); the draft includes both. Fix: A1 cleaning blanks values above 1,000 and drops duplicates before aggregating.
6. **Ratio of sums, not mean of SKU ratios (where R4 applies).** For the Part B multiplier, R4 is the mean of per-SKU R3 ratios; the draft's category-sum ratio weights big SKUs more. For this D2 question the category ratio is what was asked, so the corrected query keeps it, but it must not be reused as the R4 multiplier.

## Corrected query (cleaned tables)

```sql
WITH catwk AS (
    SELECT s.category, w.week_no, w.is_festive_week, SUM(w.weekly_units) AS units
    FROM weekly_demand w
    INNER JOIN sku_master s ON w.sku_id = s.sku_id
    GROUP BY s.category, w.week_no, w.is_festive_week
),
base AS (
    SELECT category, AVG(units) AS base_units, COUNT(*) AS base_weeks
    FROM catwk
    WHERE week_no BETWEEN 84 AND 95 AND is_festive_week = 0
    GROUP BY category
)
SELECT w.category, ROUND(w.units, 1) AS diwali_week_units,
       ROUND(b.base_units, 1) AS base_units, b.base_weeks,
       ROUND(w.units / b.base_units, 2) AS uplift
FROM catwk w
INNER JOIN base b ON w.category = b.category
WHERE w.week_no = 96
ORDER BY w.category;
```

## Before and after: uplift by category

| Category | Draft Diwali units | Draft base | Draft uplift | Corrected Diwali units | Corrected base (7 weeks) | Corrected uplift |
|---|---:|---:|---:|---:|---:|---:|
| Beverages | 3,415 | 3,036 | 1.12 | 3,970.0 | 3,383.3 | 1.17 |
| Diyas & Decor | 1,905 | 1,280 | 1.49 | 3,033.2 | 941.6 | 3.22 |
| Dry Fruits | 1,953 | 1,192 | 1.64 | 2,689.0 | 1,184.0 | 2.27 |
| Snacks | 4,829 | 3,545 | 1.36 | 6,813.2 | 3,683.1 | 1.85 |
| Staples | 4,112 | 4,034 | 1.02 | 5,162.0 | 4,059.5 | 1.27 |
| Sweets | 2,362 | 1,600 | 1.48 | 3,670.0 | 1,492.6 | 2.46 |

The corrected uplifts are higher mainly because the draft measured the Diwali run-up week instead of Diwali week and inflated its baseline with festive weeks, while also losing about 7% of rows in the raw join and treating blank days as zero sales.
