import requests
import pandas as pd

url = 'https://data.cityofchicago.org/resource/wrvz-psew.json'
cta_endpoint = "https://data.cityofchicago.org/resource/6iiy-9s97.json"

response = requests.get(
    url,
    params={
            "$select": "date_trunc_ymd(trip_start_timestamp) as day, count(*) AS taxi_trips",
            "$where": "trip_start_timestamp >= '2016-01-01T00:00:00' AND trip_start_timestamp < '2020-01-01T00:00:00'",
            "$group": "date_trunc_ymd(trip_start_timestamp)",
            "$order": "day",
            "$limit": 5000},
    timeout=1024
)



response.raise_for_status()

df = pd.DataFrame(response.json())

print(len(df), "records obtained in",response.elapsed.total_seconds(),"seconds")

print("Saving results to disk...")
df.to_csv('taxi_daily_2016_2019.csv', index=False)
print('Saved')