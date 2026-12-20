# Zepto — SKU-Level Demand-Forecasting Model

Applied AI & Data Intelligence, Vishlesan i-hub – IIT Patna, Batch WE-DA-EN-II-2608. One Mumbai dark-store cluster; forecast weeks 145–148 (6 Oct–2 Nov 2025), Diwali in week 147. Money in INR. Assumption: calendar festival labels and fixed SKU prices are as fixed by the brief; data is synthetic.

## Run order (E5)

```text
python generate_data.py
python clean_data.py
python run_sql.py sql/01_weekly_demand.sql data/weekly_demand.csv
python forecast.py
python backtest.py
python run_sql.py sql/02_rank_forecast.sql outputs/rank_forecast.csv
python run_sql.py sql/03_cold_start.sql outputs/cold_start_list.csv
```

`forecast.py` writes outputs/forecast_next4w.csv and outputs/forecast_cold_start.csv; `backtest.py` writes outputs/backtest.csv and adds lower_units/upper_units to the forecast. No absolute paths; supplied scripts generate_data.py and run_sql.py are unchanged.

## A1/A3. Cleaning and data-quality log

Pasted run output:

```text
A1 before any rule: rows=30374, distinct sku_id=96
A1 rule 1 drop exact duplicates: removed 50 rows
A1 after rule 1: rows=30324, distinct sku_id=96
A1 rule 2 strip/upper sku_id: changed 2143 values
A1 after rule 2: rows=30324, distinct sku_id=33
A1 rule 3 price text to price_inr: converted 30324 values, range INR 85 to INR 1070
A1 after rule 3: rows=30324, distinct sku_id=33
A1 rule 4 units_sold above 1000 set blank: blanked 12 values
A1 after rule 4: rows=30324, distinct sku_id=33
A1 rule 5 blanks stay blank: total blank units_sold = 254
A1 saved data/clean_daily_sales.csv rows=30324
```

| Rule | Rows/values affected | Check proving the fix |
|---|---:|---|
| 1. Drop exact duplicates | 50 rows removed | 30,374 to 30,324 rows |
| 2. Strip/uppercase sku_id | 2,143 values changed | Distinct sku_id 96 to 33, matching sku_master |
| 3. Price text to price_inr | 30,324 values converted | Whole numbers, INR 85 to INR 1,070, no text remains |
| 4. units_sold above 1,000 blanked | 12 values | Maximum remaining daily units is at most 1,000 |
| 5. Other blanks stay blank | 254 blanks total | Blank count reported; no zero-fill |

A3 blank units_sold: yes, the column is needed because it is the demand measure. A blank means unrecorded sales, not zero sales. Filling it (for example with 0 or a mean) would invent information, so R1 averages only non-blank days and scales by 7.

A2: sql/01_weekly_demand.sql produces data/weekly_demand.csv with 4,332 rows; SKU031–SKU033 have 4 weeks each.

## B2. Forecast at origin 144

```text
B2 forecast rows=120, SKUs=30
B2 week 145 (2025-10-06, non-festive): units=17,603.7, value=INR 6,908,891
B2 week 146 (2025-10-13, Diwali run-up): units=23,751.0, value=INR 9,592,995
B2 week 147 (2025-10-20, Diwali): units=29,851.7, value=INR 12,222,899
B2 week 148 (2025-10-27, Post-Diwali): units=16,500.8, value=INR 6,245,979
B2 cold-start SKUs left out: SKU031, SKU032, SKU033
```

## B3. Top 3 SKUs per category by 4-week INR value (sql/02_rank_forecast.sql)

| Category | Rank | SKU | 4-week value (INR) | Share of category % |
|---|---:|---|---:|---:|
| Beverages | 1 | SKU025 | 1,009,204.85 | 30.52 |
| Beverages | 2 | SKU024 | 860,388.74 | 26.02 |
| Beverages | 3 | SKU022 | 760,680.77 | 23.00 |
| Diyas & Decor | 1 | SKU012 | 1,070,670.31 | 37.12 |
| Diyas & Decor | 2 | SKU011 | 878,182.87 | 30.45 |
| Diyas & Decor | 3 | SKU015 | 363,876.34 | 12.62 |
| Dry Fruits | 1 | SKU006 | 1,938,768.07 | 24.49 |
| Dry Fruits | 2 | SKU007 | 1,894,293.36 | 23.93 |
| Dry Fruits | 3 | SKU008 | 1,609,152.36 | 20.33 |
| Snacks | 1 | SKU016 | 1,119,986.19 | 36.65 |
| Snacks | 2 | SKU020 | 591,581.14 | 19.36 |
| Snacks | 3 | SKU018 | 475,725.03 | 15.57 |
| Staples | 1 | SKU029 | 3,449,487.31 | 28.42 |
| Staples | 2 | SKU026 | 2,982,037.91 | 24.57 |
| Staples | 3 | SKU030 | 2,794,611.32 | 23.03 |
| Sweets | 1 | SKU005 | 1,582,578.83 | 27.90 |
| Sweets | 2 | SKU004 | 1,273,620.09 | 22.46 |
| Sweets | 3 | SKU002 | 1,254,076.05 | 22.11 |

## C2. Accuracy tables

```text
C1 backtest rows=360
C2 MAPE overall: model=8.81%, no-uplift=16.22%
C2 MAPE festive weeks (n=150): model=10.39%, no-uplift=28.17%
C2 MAPE non-festive weeks (n=210): model=7.69%, no-uplift=7.69%
C2 MAPE Beverages: model=7.93%, no-uplift=11.05%
C2 MAPE Diyas & Decor: model=10.07%, no-uplift=20.11%
C2 MAPE Dry Fruits: model=10.10%, no-uplift=18.59%
C2 MAPE Snacks: model=8.70%, no-uplift=16.27%
C2 MAPE Staples: model=8.17%, no-uplift=9.21%
C2 MAPE Sweets: model=7.92%, no-uplift=22.10%
```

- Overall: the model halves the no-uplift MAPE, showing the festive multiplier carries most of the gain.
- Festive weeks: model 10.39% versus no-uplift 28.17% shows uplift is essential in festival weeks.
- Non-festive weeks: both are 7.69%, as expected because the model equals the baseline there.
- By category: Dry Fruits (10.10%) and Diyas & Decor (10.07%) are hardest to forecast; Sweets improves most versus no-uplift (7.92% versus 22.10%).

## C3. Accuracy band

```text
C3 mu=0.0192, s=0.1115
C3 share within mu +/- 1s = 66.9% (empirical rule 68%); within mu +/- 2s = 96.9% (empirical rule 95%)
C3 band factors lower=0.8007, upper=1.2377; backtest actuals inside band = 96.7%
```

Verdict: relative errors are close to the empirical rule and 96.7% of backtest actuals fall inside the band, so the band is usable for ordering, slightly wide rather than narrow.

## E3. Cold-start extension

E3(a) sql/03_cold_start.sql returns SKU031, SKU032, SKU033, each with 2 non-festive weeks in weeks 133–144. E3(b) outputs/forecast_cold_start.csv has 12 rows, 8,747.7 units, INR 4,043,766.

```text
E3(d) SKU031: n=2, baseline=613.0, SD=59.4, baseline interval 530.7 to 695.3 units
E3(c) SKU031 week 143: actual=886.0, predicted=764.8, ape=13.68%
E3(c) SKU031 week 144: actual=718.0, predicted=764.8, ape=6.51%
E3(d) SKU032: n=2, baseline=505.5, SD=84.1, baseline interval 388.9 to 622.1 units
E3(c) SKU032 week 143: actual=804.0, predicted=630.7, ape=21.56%
E3(c) SKU032 week 144: actual=791.0, predicted=630.7, ape=20.27%
E3(d) SKU033: n=2, baseline=304.5, SD=43.1, baseline interval 244.7 to 364.3 units
E3(c) SKU033 week 143: actual=409.0, predicted=337.4, ape=17.51%
E3(c) SKU033 week 144: actual=370.0, predicted=337.4, ape=8.81%
```

E3(c) note: the category Navratri multipliers already include weeks 143–144 for the 30 main SKUs, so this reality check is partly in-sample for the multiplier and flatters the cold-start forecasts; even so ape reaches 21.56%.

E3(d) trust (at most 80 words): Trust these three far less than the 30 main SKUs: each baseline rests on n = 2 non-festive weeks, so one unusual week moves it heavily. With n = 2 a t-multiplier (12.71 rather than 1.96) would make each interval about 6.5 times wider, so these intervals are optimistic. Order conservatively and re-forecast after more weeks.

## Model card

E2. Forecasts weekly units and INR value for 30 core SKUs, weeks 145–148 (6 Oct–2 Nov 2025), Diwali week 147; cold-start SKU031–SKU033 forecast separately. Data: synthetic daily sales, 2 Jan 2023–5 Oct 2025 (144 weeks), cleaned to weekly demand (4,332 rows). Method in five lines: (1) clean duplicates, IDs, prices, entry errors; blanks stay blank. (2) R1 weekly units = 7 times mean non-blank daily units. (3) R2 baseline = mean of non-festive weeks in prior 12, minimum 4. (4) R3/R4 category-festival multipliers from past festive ratios up to origin only. (5) R5 forecast = baseline times multiplier, valued at fixed price. Accuracy: backtest MAPE 8.81% versus 16.22% no-uplift; festive 10.39% versus 28.17%; band factors 0.8007–1.2377, 96.7% of backtest actuals inside. Drift risks: (i) latest 4 weeks' average ape above 1.5 times backtest MAPE (13.2%) triggers re-fit; (ii) baseline trend shift, watch 12-week baseline change, re-fit if it moves over 15% in 4 weeks; (iii) festival response change, watch latest festive ratio versus multiplier, re-fit if it differs by over 25%. Limitations: data is synthetic, not Zepto's; each festival has only two or three past occurrences, so multipliers are noisy; fixed prices, one cluster, no stock, promotion, weather or competitor effects, so causes are unknown.
