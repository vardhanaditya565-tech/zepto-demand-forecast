# D1. Prompt for the multiplier step (R2, R3, R4)

**Task:** Write Python (pandas) functions `baseline`, `festive_multipliers(origin)` and the R3 ratio step exactly as defined below, returning a dictionary keyed by (category, festival_label).

**Context:** One Mumbai dark-store cluster; weekly SKU demand history, weeks 1–144; forecast origin O is given. Tables and columns, use only the columns listed: `weekly_demand` (sku_id TEXT, week_no INTEGER, week_start TEXT, is_festive_week INTEGER 0/1, festival_label TEXT or blank, weekly_units REAL, price_inr INTEGER) and `sku_master` (sku_id TEXT, sku_name TEXT, category TEXT, launch_date TEXT).

**Constraints:**
- R2 baseline for week W = mean weekly_units of that SKU's non-festive weeks (is_festive_week = 0) among weeks W-12 to W-1; qualify only with at least 4 such weeks, otherwise cold-start and excluded.
- R3 festive ratio = weekly_units of festive week W divided by baseline for W, qualifying SKUs only.
- R4 multiplier for (category, festival_label) = mean R3 ratio over qualifying SKUs of that category and festive weeks with that label and week_no at or before origin O; use nothing after O.
- Filter non-festive weeks with is_festive_week = 0, never festival_label = '' (blank is NaN/NULL).
- List assumptions instead of guessing; if a rule is ambiguous, state the assumption and stop.
- No external packages beyond pandas and NumPy; snake_case names; docstrings.

**Format:** One code block with the three functions, then a short list of assumptions, then example output for origin 144 as a table of category, festival_label, multiplier.

# D3. Library entry

- **Name:** Festive multiplier from weekly demand (R2–R4)
- **Use When:** Building or checking a category-by-festival uplift multiplier from a weekly SKU table with a fixed forecast origin.
- **Inputs:** {origin_week}, {weekly_demand_table}, {sku_master_table}, {baseline_window_weeks}, {minimum_baseline_weeks}
- **Prompt:** "Task: implement R2 baseline, R3 ratio and R4 multiplier for origin {origin_week} using only the columns listed for {weekly_demand_table} and {sku_master_table}. Context: baseline window {baseline_window_weeks} weeks, minimum {minimum_baseline_weeks} non-festive weeks to qualify. Constraints: non-festive means is_festive_week = 0; use no week after {origin_week}; list assumptions instead of guessing. Format: code block, assumptions list, example output table."
- **Check Before Sending:**
  - Correct Diwali/festival week number verified against calendar festival_label, not assumed.
  - Baseline window excludes festive weeks (is_festive_week = 0) and matches the 12 weeks before the festival week.
  - Cleaned tables named (weekly_demand), not raw_daily_sales.
  - SKU IDs cleaned (trimmed, uppercase) so the join to sku_master loses no rows.
  - Weekly units use R1 (7 times mean of non-blank daily units), not SUM over blanks.
  - Entry errors above 1,000 and exact duplicates already removed/blanked in cleaning.
  - Category aggregation method stated (mean of SKU ratios, R4, not ratio of category sums) where R4 is required.
- **Last Updated:** 20 December 2026
