"""
get_tnp_daily.py - daily rideshare (TNP) trip counts for Chicago, 2019 and 2023-2024.

Source: City of Chicago Data Portal (Socrata SODA API)
  2019       m6dm-c72p  Transportation Network Providers - Trips (2018-2022)
  2023-2024  n26f-ihde  Transportation Network Providers - Trips (2023-2024)

Trips are counted on the server (SoQL count(*) per day), so the trip-level
files are never downloaded. One day per request, PARALLEL requests at a time,
with retries. Each day is saved to tnp_daily_partial.csv as soon as it arrives,
so re-running the script resumes where it stopped.

Output:   tnp_daily.csv   columns: date, rideshare_trips, source_dataset
Usage:    python get_tnp_daily.py
Optional: SOCRATA_APP_TOKEN in .env
"""

import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date, timedelta

import pandas as pd
import requests
from dotenv import load_dotenv

load_dotenv()
APP_TOKEN = os.getenv("SOCRATA_APP_TOKEN")  # optional
HEADERS = {"X-App-Token": APP_TOKEN} if APP_TOKEN else {}

BASE = "https://data.cityofchicago.org/resource/{id}.json"

# (dataset id, years, days per request)
DATASETS = [
    ("n26f-ihde", [2023, 2024], 1),   # one day per request (weeks timed out)
    ("m6dm-c72p", [2019], 1),         # slow dataset: one day per request
]

PARALLEL = 2          # requests running at the same time (portal overloaded)
TIMEOUT = 900         # seconds to wait for one request (15 min)
TRIES = 4
OUT_FILE = "tnp_daily.csv"
PARTIAL_FILE = "tnp_daily_partial.csv"


def fetch(dataset_id, start, end):
    """Trips per day for start <= day < end. Returns a list of dicts."""
    where = (f"trip_start_timestamp >= '{start}T00:00:00' "
             f"AND trip_start_timestamp < '{end}T00:00:00'")
    if (end - start).days == 1:
        # single day: plain count, no date function 
        params = {"$select": "count(*) AS trips", "$where": where}
    else:
        params = {
            "$select": "date_trunc_ymd(trip_start_timestamp) AS day, count(*) AS trips",
            "$where": where,
            "$group": "date_trunc_ymd(trip_start_timestamp)",
            "$order": "date_trunc_ymd(trip_start_timestamp)",
            "$limit": 1000,
        }

    for attempt in range(1, TRIES + 1):
        try:
            t0 = time.time()
            r = requests.get(BASE.format(id=dataset_id), params=params,
                             headers=HEADERS, timeout=TIMEOUT)
            r.raise_for_status()
            rows = r.json()
            secs = time.time() - t0
            if (end - start).days == 1:
                out = [{"date": start, "rideshare_trips": int(rows[0]["trips"]),
                        "source_dataset": dataset_id}]
            else:
                out = [{"date": pd.to_datetime(x["day"]).date(),
                        "rideshare_trips": int(x["trips"]),
                        "source_dataset": dataset_id} for x in rows]
                expected = (end - start).days
                if len(out) != expected:
                    print(f"  WARNING {start}: {len(out)} days returned, expected "
                          f"{expected} (missing days = data-quality finding)")
            print(f"  ok {dataset_id} {start} ({secs:.0f}s)", flush=True)
            return out
        except (requests.RequestException, ValueError, KeyError, IndexError) as e:
            wait = 30 * attempt
            print(f"  {start} attempt {attempt} failed ({e}); retrying in {wait}s",
                  flush=True)
            time.sleep(wait)
    print(f"  GAVE UP on {dataset_id} {start} - run the script again later to retry it")
    return []


def main():
    if not APP_TOKEN:
        print("No SOCRATA_APP_TOKEN found - running without one (may be slower).")

    # Resume: dates already fetched in an earlier run are skipped
    if os.path.exists(PARTIAL_FILE):
        done = pd.read_csv(PARTIAL_FILE, parse_dates=["date"])
        done["date"] = done["date"].dt.date
        print(f"Resuming: {len(done)} days already saved in {PARTIAL_FILE}")
    else:
        done = pd.DataFrame(columns=["date", "rideshare_trips", "source_dataset"])
    have = set(done["date"])

    # Build the list of requests still needed.
    # Within each dataset, days are fetched in a spread-out order (every 4th
    # day of the year first, then the next set, ...). If a run is cut short,
    # what has been saved is an even sample across the year and across
    # weekdays (4 and 7 share no factor), not just January onwards.
    jobs = []
    for dataset_id, years, step in DATASETS:
        ds_jobs = []
        for year in years:
            start, year_end = date(year, 1, 1), date(year + 1, 1, 1)
            while start < year_end:
                end = min(start + timedelta(days=step), year_end)
                needed = {start + timedelta(days=i) for i in range((end - start).days)}
                if not needed <= have:
                    ds_jobs.append((dataset_id, start, end))
                start = end
        ds_jobs.sort(key=lambda j: ((j[1] - date(j[1].year, 1, 1)).days % 4, j[1]))
        jobs.extend(ds_jobs)
    print(f"{len(jobs)} requests to make, {PARALLEL} at a time.", flush=True)

    with ThreadPoolExecutor(max_workers=PARALLEL) as pool:
        futures = [pool.submit(fetch, *job) for job in jobs]
        for i, fut in enumerate(as_completed(futures), 1):
            rows = fut.result()
            if rows:
                done = pd.concat([done, pd.DataFrame(rows)], ignore_index=True)
                done = done.drop_duplicates("date", keep="last")
                done.to_csv(PARTIAL_FILE, index=False)   # save progress every time
            if i % 10 == 0 or i == len(jobs):
                print(f"Progress: {i}/{len(jobs)} requests done, "
                      f"{len(done)} days saved", flush=True)

    daily = done.sort_values("date").reset_index(drop=True)
    daily.to_csv(OUT_FILE, index=False)

    # Quick summary 
    daily["year"] = pd.to_datetime(daily["date"]).dt.year
    summary = daily.groupby("year").agg(days=("date", "count"),
                                        trips=("rideshare_trips", "sum"),
                                        min_day=("rideshare_trips", "min"),
                                        max_day=("rideshare_trips", "max"))
    print("\nSaved", OUT_FILE)
    print(summary.to_string())
    print("\nExpected days: 2019 = 365, 2023 = 365, 2024 = 366. "
          "If any are short, run the script again to fill the gaps.")


if __name__ == "__main__":
    main()
