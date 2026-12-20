"""B1-B2. Festive-uplift forecast functions (R2, R4, R5) and origin-144 forecast."""
import numpy as np
import pandas as pd


def load_weekly():
    """Load weekly demand joined to SKU category."""
    weekly = pd.read_csv("data/weekly_demand.csv")
    master = pd.read_csv("data/sku_master.csv")
    return weekly.merge(master[["sku_id", "category"]], on="sku_id", how="left")


def baseline(weekly, sku_id, week):
    """R2 baseline for week W: mean weekly_units of non-festive weeks in W-12..W-1.

    Returns (baseline_units, n_weeks); baseline is None if fewer than 4 such weeks.
    """
    rows = weekly[(weekly.sku_id == sku_id) & (weekly.is_festive_week == 0)
                  & (weekly.week_no.between(week - 12, week - 1))]
    if len(rows) < 4:
        return None, len(rows)
    return rows.weekly_units.mean(), len(rows)


def qualifying_skus(weekly, origin):
    """SKUs qualifying at origin: at least 4 non-festive weeks in origin-11..origin (R2 for week origin+1)."""
    out = []
    for sku_id in sorted(weekly.sku_id.unique()):
        value, _ = baseline(weekly, sku_id, origin + 1)
        if value is not None:
            out.append(sku_id)
    return out


def festive_multipliers(weekly, origin):
    """R4 multipliers: mean R3 ratio per (category, festival_label), festive weeks <= origin only."""
    ratios = []
    festive = weekly[(weekly.is_festive_week == 1) & (weekly.week_no <= origin)]
    for row in festive.itertuples():
        base, _ = baseline(weekly, row.sku_id, row.week_no)
        if base is not None:
            ratios.append({"category": row.category, "festival_label": row.festival_label,
                           "ratio": row.weekly_units / base})
    frame = pd.DataFrame(ratios)
    return frame.groupby(["category", "festival_label"]).ratio.mean().to_dict()


def make_forecast(origin, weekly=None):
    """R5 forecast for weeks origin+1..origin+4 for every qualifying SKU.

    Uses only weeks up to origin. Calendar labels for future weeks come from
    data/calendar.csv (fixed by the brief); no sales after origin are read.
    """
    if weekly is None:
        weekly = load_weekly()
    calendar = pd.read_csv("data/calendar.csv")
    future = (calendar[calendar.week_no.between(origin + 1, origin + 4)]
              .drop_duplicates("week_no")[["week_no", "week_start", "festival_label"]])
    multipliers = festive_multipliers(weekly, origin)
    rows = []
    for sku_id in qualifying_skus(weekly, origin):
        base, _ = baseline(weekly, sku_id, origin + 1)
        sku_rows = weekly[weekly.sku_id == sku_id]
        category = sku_rows.category.iloc[0]
        price = sku_rows.price_inr.max()
        for week in future.itertuples():
            label = week.festival_label if isinstance(week.festival_label, str) else ""
            multiplier = multipliers.get((category, label), 1.0) if label else 1.0
            forecast_units = base * multiplier
            rows.append({"sku_id": sku_id, "week_no": week.week_no, "week_start": week.week_start,
                         "festival_label": label, "baseline_units": base, "multiplier": multiplier,
                         "forecast_units": forecast_units, "price_inr": price,
                         "value_inr": forecast_units * price})
    return pd.DataFrame(rows)


def cold_start_forecast(weekly, origin=144):
    """E3(b)-(d): forecast cold-start SKUs from own non-festive baseline; print checks."""
    multipliers = festive_multipliers(weekly, origin)
    calendar = pd.read_csv("data/calendar.csv")
    future = (calendar[calendar.week_no.between(origin + 1, origin + 4)]
              .drop_duplicates("week_no")[["week_no", "festival_label"]])
    qualifying = set(qualifying_skus(weekly, origin))
    rows = []
    for sku_id in sorted(set(weekly.sku_id) - qualifying):
        sku_rows = weekly[weekly.sku_id == sku_id]
        category, price = sku_rows.category.iloc[0], sku_rows.price_inr.max()
        non_festive = sku_rows[sku_rows.is_festive_week == 0]
        base, n = non_festive.weekly_units.mean(), len(non_festive)
        sd = non_festive.weekly_units.std(ddof=1)
        half = 1.96 * sd / np.sqrt(n)
        print(f"E3(d) {sku_id}: n={n}, baseline={base:.1f}, SD={sd:.1f}, "
              f"baseline interval {base - half:.1f} to {base + half:.1f} units")
        navratri_multiplier = multipliers[(category, "Navratri")]
        for week_no in (143, 144):
            actual = sku_rows[sku_rows.week_no == week_no].weekly_units.iloc[0]
            predicted = base * navratri_multiplier
            print(f"E3(c) {sku_id} week {week_no}: actual={actual:.1f}, predicted={predicted:.1f}, "
                  f"ape={abs(actual - predicted) / actual * 100:.2f}%")
        for week in future.itertuples():
            label = week.festival_label if isinstance(week.festival_label, str) else ""
            multiplier = multipliers.get((category, label), 1.0) if label else 1.0
            rows.append({"sku_id": sku_id, "week_no": week.week_no, "festival_label": label,
                         "n_weeks": n, "baseline_units": base, "multiplier": multiplier,
                         "forecast_units": base * multiplier, "price_inr": price,
                         "value_inr": base * multiplier * price})
    result = pd.DataFrame(rows)
    result.to_csv("outputs/forecast_cold_start.csv", index=False)
    print(f"E3(b) cold-start rows={len(result)}, units={result.forecast_units.sum():,.1f}, "
          f"value=INR {result.value_inr.sum():,.0f}")
    return result


def main():
    """B2: run at origin 144, save outputs/forecast_next4w.csv, print cluster totals."""
    weekly = load_weekly()
    forecast = make_forecast(144, weekly)
    forecast.to_csv("outputs/forecast_next4w.csv", index=False)
    print(f"B2 forecast rows={len(forecast)}, SKUs={forecast.sku_id.nunique()}")
    summary = forecast.groupby(["week_no", "week_start", "festival_label"])[["forecast_units", "value_inr"]].sum()
    for (week_no, week_start, label), row in summary.iterrows():
        print(f"B2 week {week_no} ({week_start}, {label or 'non-festive'}): "
              f"units={row.forecast_units:,.1f}, value=INR {row.value_inr:,.0f}")
    all_skus = sorted(pd.read_csv("data/sku_master.csv").sku_id)
    cold = [s for s in all_skus if s not in set(forecast.sku_id)]
    print(f"B2 cold-start SKUs left out: {', '.join(cold)}")
    cold_start_forecast(weekly, 144)


if __name__ == "__main__":
    main()
