"""C1-C3. Backtest at origins 94, 113, 134; accuracy tables; accuracy band."""
import numpy as np
import pandas as pd

from forecast import load_weekly, make_forecast


def ape(actual, forecast):
    """Absolute percentage error, in percent."""
    return abs(actual - forecast) / actual * 100


def run_backtest(weekly):
    """C1: forecast at three origins, attach actuals and no-uplift forecast."""
    frames = []
    for origin in (94, 113, 134):
        forecast = make_forecast(origin, weekly)
        actual = weekly[["sku_id", "week_no", "weekly_units", "is_festive_week", "category"]]
        merged = forecast.merge(actual, on=["sku_id", "week_no"], how="left")
        merged["origin"] = origin
        merged["no_uplift_units"] = merged["baseline_units"]
        merged["ape_model"] = ape(merged.weekly_units, merged.forecast_units)
        merged["ape_no_uplift"] = ape(merged.weekly_units, merged.no_uplift_units)
        frames.append(merged)
    result = pd.concat(frames, ignore_index=True)
    columns = ["origin", "sku_id", "category", "week_no", "week_start", "festival_label",
               "is_festive_week", "weekly_units", "baseline_units", "multiplier",
               "forecast_units", "no_uplift_units", "ape_model", "ape_no_uplift"]
    return result[columns].rename(columns={"weekly_units": "actual_units"})


def main():
    """Run C1, print C2/C3, add band columns to outputs/forecast_next4w.csv."""
    weekly = load_weekly()
    backtest = run_backtest(weekly)
    backtest.to_csv("outputs/backtest.csv", index=False)
    print(f"C1 backtest rows={len(backtest)}")
    print(f"C2 MAPE overall: model={backtest.ape_model.mean():.2f}%, "
          f"no-uplift={backtest.ape_no_uplift.mean():.2f}%")
    for flag, name in ((1, "festive"), (0, "non-festive")):
        part = backtest[backtest.is_festive_week == flag]
        print(f"C2 MAPE {name} weeks (n={len(part)}): model={part.ape_model.mean():.2f}%, "
              f"no-uplift={part.ape_no_uplift.mean():.2f}%")
    by_cat = backtest.groupby("category")[["ape_model", "ape_no_uplift"]].mean()
    for category, row in by_cat.iterrows():
        print(f"C2 MAPE {category}: model={row.ape_model:.2f}%, no-uplift={row.ape_no_uplift:.2f}%")
    error = (backtest.actual_units - backtest.forecast_units) / backtest.forecast_units
    mu, sd = error.mean(), error.std(ddof=1)
    within_1 = (error.between(mu - sd, mu + sd)).mean() * 100
    within_2 = (error.between(mu - 2 * sd, mu + 2 * sd)).mean() * 100
    lower_factor, upper_factor = 1 + mu - 1.96 * sd, 1 + mu + 1.96 * sd
    inside = backtest.actual_units.between(backtest.forecast_units * lower_factor,
                                           backtest.forecast_units * upper_factor).mean() * 100
    print(f"C3 mu={mu:.4f}, s={sd:.4f}")
    print(f"C3 share within mu +/- 1s = {within_1:.1f}% (empirical rule 68%); "
          f"within mu +/- 2s = {within_2:.1f}% (empirical rule 95%)")
    print(f"C3 band factors lower={lower_factor:.4f}, upper={upper_factor:.4f}; "
          f"backtest actuals inside band = {inside:.1f}%")
    forecast = pd.read_csv("outputs/forecast_next4w.csv")
    forecast["lower_units"] = forecast.forecast_units * lower_factor
    forecast["upper_units"] = forecast.forecast_units * upper_factor
    forecast.to_csv("outputs/forecast_next4w.csv", index=False)
    print(f"C3 added lower_units/upper_units to outputs/forecast_next4w.csv rows={len(forecast)}")


if __name__ == "__main__":
    main()
