"""
convert_tnp_to_pipeline.py - turn get_tnp_daily.py output into the team
pipeline format 
Usage (from the repository root):
    python convert_tnp_to_pipeline.py (uses tnp_daily.csv)
    python convert_tnp_to_pipeline.py tnp_daily_partial.csv  (if the run is not finished)

"""
import sys
from pathlib import Path

import pandas as pd

SOURCE = sys.argv[1] if len(sys.argv) > 1 else "tnp_daily.csv"
OUT_DIR = Path("datasets") / "ridehailings"
YEARS = [2019, 2023, 2024]

df = pd.read_csv(SOURCE, parse_dates=["date"])
df = df.drop_duplicates("date").sort_values("date")
OUT_DIR.mkdir(parents=True, exist_ok=True)

for year in YEARS:
    part = df[df["date"].dt.year == year]
    all_days = pd.date_range(f"{year}-01-01", f"{year}-12-31", freq="D")
    missing = all_days.difference(part["date"])
    out = pd.DataFrame({
        "day": part["date"].dt.strftime("%Y-%m-%dT00:00:00.000"),
        "ridehail_trips": part["rideshare_trips"].astype(int),
    })
    path = OUT_DIR / f"ridehail_daily_{year}.csv"
    if path.exists():
        print(f"{year}: {path} already exists - not overwriting (delete it to regenerate)")
        continue
    out.to_csv(path, index=False)
    print(f"{year}: saved {path} - {len(out)} days, {out['ridehail_trips'].sum():,} trips, "
          f"{len(missing)} days missing")
    if len(missing):
        shown = ", ".join(d.strftime("%Y-%m-%d") for d in missing[:10])
        more = f" ... (+{len(missing) - 10} more)" if len(missing) > 10 else ""
        print(f"      missing: {shown}{more}")
