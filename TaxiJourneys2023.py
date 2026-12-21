import requests
import pandas as pd
import time

url = 'https://data.cityofchicago.org/resource/wrvz-psew.json'
monthly_dfs = []

for month in range(12,13):
    print('Downloading data set for month =',month)
    start = pd.Timestamp(year=2023,month=month,day=1)
    end = start + pd.DateOffset(months=1)
    print("start =", start.isoformat())
    print('end =', end.isoformat())

    attempt = 1
    while attempt < 9:
        try:
            print('Sleeping for 32 seconds')
            time.sleep(32)
            print('Up again :)')
            print("Attempt ",attempt, "in progress")
            response = requests.get(
    url,
    params={
            "$select": "date_trunc_ymd(trip_start_timestamp) as day, count(*) AS taxi_trips",
            "$where": f"trip_start_timestamp >= '{start.isoformat()}' AND trip_start_timestamp < '{end.isoformat()}'",
            "$group": "date_trunc_ymd(trip_start_timestamp)",
            "$order": "day",
            "$limit": 5000},
    timeout=512
    )
            print('Month',month, 'downloaded')

            response.raise_for_status()
        except Exception as e:
            print("Attempt", attempt, "failed")
            attempt += 1
        else:
            break
    if attempt >= 9:
        raise RuntimeError('Failed after 8 attempts')
    df = pd.DataFrame(response.json())
    print(len(df), "records obtained in",response.elapsed.total_seconds(),"seconds")
    print('Writting checkpoint on disk for month =',month)
    df.to_csv(f'taxi_2023_{month:02d}.csv', index=False)
    print('Checkpoint written')
    monthly_dfs.append(df)
    print('Sleeping for 8 seconds')
    time.sleep(8)
    print('Up again :)')


yearly_df = pd.concat(monthly_dfs, ignore_index=True)

print("Saving results to disk...")
yearly_df.to_csv('taxi_daily_2023_2023.csv', index=False)
print('Saved')