# Legacy scripts

The original proof-of-concept acquisition scripts, kept **unchanged** so they
can be read and compared with the refactored versions. Don't use them for new
downloads.

| Script | What it did | Replaced by |
|---|---|---|
| `TaxiJourneys.py` | Taxi 2016–2019 in one request | `src/acquisition/taxi_journeys.py` |
| `TaxiJourneys2023.py` | Taxi 2023 month by month (month range edited by hand) | `src/acquisition/taxi_journeys.py` |
| `build_2023.py` | Combined the 2023 monthly files in memory and printed checks (saved nothing). Only its folder path was adjusted so it still runs from `legacy/`. | `src/acquisition/build_taxi_daily_2023.py` + `src/validation/validate_dataset.py` |
| `trad_26.py` | Taxi 2026 (endpoint `94nw-re7c`, API v3). **Bug:** it always saves to `taxi_daily_2024.csv`, which is why `datasets/taxirides/taxi_daily_2024.csv` contains 2025 data. | `src/acquisition/taxi_journeys.py` |
