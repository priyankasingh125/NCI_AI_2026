import pandas as pd
import requests


url = "https://data.cityofchicago.org/api/v3/views/94nw-re7c/query.json"
day = "date_trunc_ymd(trip_start_timestamp)"

params = {
    "$select": f"{day} AS date, count(*) AS taxi_trips",
    "$where": (
        "trip_start_timestamp >= '2026-01-01T00:00:00' "
        "AND trip_start_timestamp < '2027-01-01T00:00:00'"
    ),
    "$group": day,
    "$order": day,
    "$limit": 500,
}

response = requests.get(url, params=params, timeout=120)

if not response.ok:
    print("API response:", response.text)
    response.raise_for_status()

taxi_df = pd.DataFrame(response.json())
if taxi_df.empty:
    raise RuntimeError("The API returned no daily taxi counts for 2024.")

taxi_df["date"] = pd.to_datetime(taxi_df["date"]).dt.strftime("%Y-%m-%d")
taxi_df["taxi_trips"] = pd.to_numeric(taxi_df["taxi_trips"])
taxi_df.to_csv("taxi_daily_2024.csv", index=False)

print(taxi_df.head())
print(f"Saved {len(taxi_df)} daily rows to taxi_daily_2026.csv")