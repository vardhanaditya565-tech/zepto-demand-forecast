"""A1. Clean raw daily sales per brief rules, in order."""
import numpy as np
import pandas as pd


def report(df, label):
    """Print row count and distinct sku_id count."""
    print(f"{label}: rows={len(df)}, distinct sku_id={df['sku_id'].nunique()}")


def main():
    """Apply A1 rules 1-5 and save data/clean_daily_sales.csv."""
    df = pd.read_csv("data/raw_daily_sales.csv", dtype={"sku_id": str, "selling_price": str})
    report(df, "A1 before any rule")
    before = len(df)
    df = df.drop_duplicates()
    print(f"A1 rule 1 drop exact duplicates: removed {before - len(df)} rows")
    report(df, "A1 after rule 1")
    changed = (df["sku_id"] != df["sku_id"].str.strip().str.upper()).sum()
    df["sku_id"] = df["sku_id"].str.strip().str.upper()
    print(f"A1 rule 2 strip/upper sku_id: changed {changed} values")
    report(df, "A1 after rule 2")
    df["price_inr"] = df["selling_price"].str.replace(r"[^0-9]", "", regex=True).astype(int)
    print(f"A1 rule 3 price text to price_inr: converted {len(df)} values, "
          f"range INR {df['price_inr'].min()} to INR {df['price_inr'].max()}")
    report(df, "A1 after rule 3")
    over = (df["units_sold"] > 1000).sum()
    df.loc[df["units_sold"] > 1000, "units_sold"] = np.nan
    print(f"A1 rule 4 units_sold above 1000 set blank: blanked {over} values")
    report(df, "A1 after rule 4")
    print(f"A1 rule 5 blanks stay blank: total blank units_sold = {df['units_sold'].isna().sum()}")
    report(df, "A1 after rule 5")
    out = df[["sale_date", "sku_id", "units_sold", "price_inr"]].sort_values(["sale_date", "sku_id"])
    out.to_csv("data/clean_daily_sales.csv", index=False)
    print(f"A1 saved data/clean_daily_sales.csv rows={len(out)}")


if __name__ == "__main__":
    main()
