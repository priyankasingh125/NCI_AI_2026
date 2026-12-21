from pathlib import Path

import pandas as pd

# Repository root (one folder up: legacy/ -> repo), so the script works from any working directory
REPO_ROOT = Path(__file__).resolve().parents[1]

monthly_dfs = []

for month in range(1, 13):
    # Read the CSV file for the current month
    df = pd.read_csv(REPO_ROOT / 'datasets' / 'taxirides' / '2023' / f'taxi_2023_{month:02d}.csv')
    monthly_dfs.append(df)
    
    # Append the DataFrame to the list
yearly_df = pd.concat(monthly_dfs, ignore_index=True)

yearly_df['day'] = pd.to_datetime(yearly_df['day'])
print(yearly_df.shape)
print(yearly_df.isna().sum())
print(yearly_df['day'].duplicated().sum())
print(yearly_df['day'].min())
print(yearly_df['day'].max())
print(yearly_df['taxi_trips'].sum())