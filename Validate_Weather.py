import pandas as pd
from pathlib import Path
import numpy as np


# Define output file location
data_dir = Path(__file__).resolve().parent / "datasets" / "weather"
INPUT_FILE = data_dir / "weather_daily_2016_2026.csv"
CLEAN_FILE = data_dir / "weather_dataset_clean.csv"

def show(number, title, result):
    print(f"\n[{number}] {title}")
    print(result)


def main():
    weather_dfs = []
    # Read the CSV file for the weather
    df = pd.read_csv(data_dir / INPUT_FILE)
    weather_dfs.append(df)

    weather_df = weather_dfs[0]
    print("Before transformation:")
    print(weather_df.columns.tolist())
    weather_df.rename(columns={
       "time": "Date",
       "temperature_2m_mean": "Avg_Temperature",
       "precipitation_sum": "Total_Precipitation",
        "snowfall_sum": "Total_Snowfall",
        "wind_speed_10m_max": "Max_Wind_Speed"
    }, inplace=True)

    print("After transformation:")
    ##missing values
    print(weather_df.columns.tolist())
    print("Total records:", len(weather_df))

    weather_df.to_csv(
        "weather_clean.csv",
        index=False,
        date_format="%Y-%m-%d"
    )

    print("Clean weather CSV created successfully.")

    print("Duplicate records:",
          weather_df.duplicated().sum())

    print("Duplicate dates:",
          weather_df["Date"].duplicated().sum())

    print("Unique dates:",
          weather_df["Date"].nunique())

    weather_df["Date"] = pd.to_datetime(
        weather_df["Date"],
        format="%Y-%m-%d",
        errors="coerce"
    ).dt.normalize()

    monthly_count = weather_df.groupby([
        weather_df["Date"].dt.year.rename("Year"),
        weather_df["Date"].dt.month.rename("Month")
    ]).size()

    expected_months = pd.MultiIndex.from_product(
        [range(2016, 2027), range(1, 13)],
        names=["Year", "Month"]
    )

    monthly_count = monthly_count.reindex(
        expected_months, fill_value=0
    )

    print(monthly_count.to_string())
    expected_months = pd.period_range(
        start="2016-01",
        end="2026-12",
        freq="M"
    )

    actual_months = weather_df["Date"].dt.to_period("M")

    missing_months = expected_months.difference(actual_months)

    print("Number of missing months:", len(missing_months))
    print("Missing months:", missing_months.tolist())

    expected_dates = pd.date_range(
        start="2016-01-01",
        end="2016-01-04",
        freq="D"
    )
    actual_dates = pd.DatetimeIndex(df["Date"].dropna())

    missing_dates = expected_dates.difference(actual_dates)

    if missing_dates.empty:
        print("PASS: No missing dates")
    else:
        print("FAIL: Missing dates found")
        print(missing_dates)

    unusual_temperatures = weather_df[
            (weather_df["Avg_Temperature"] < -40) |
            (weather_df["Avg_Temperature"] > 45)
            ]

    print("Unusual temperatures:", len(unusual_temperatures))
    print(unusual_temperatures)
    numeric_columns = [
        "Avg_Temperature",
        "Total_Precipitation",
        "Total_Snowfall",
        "Max_Wind_Speed"
    ]
    numeric_columns = [
        "Avg_Temperature",
        "Total_Precipitation",
        "Total_Snowfall",
        "Max_Wind_Speed"
    ]

    for column in numeric_columns:
        converted = pd.to_numeric(
            weather_df[column], errors="coerce"
        )

        invalid = (
                converted.isna() &
                weather_df[column].notna()
        )

        print(column, "Invalid numeric values:", invalid.sum())
        print(weather_df.dtypes)
        validation_rules = {
            "Avg_Temperature": ~weather_df["Avg_Temperature"].between(-40, 45),
            "Total_Precipitation": weather_df["Total_Precipitation"] < 0,
            "Total_Snowfall": weather_df["Total_Snowfall"] < 0,
            "Max_Wind_Speed": weather_df["Max_Wind_Speed"] < 0
        }

        for column, condition in validation_rules.items():

            invalid = condition & weather_df[column].notna()

            print(column, "Invalid or unusual entries:", invalid.sum())

            if invalid.any():
                print(weather_df.loc[invalid, ["Date", column]])

            weather_df.to_csv(
                    data_dir / CLEAN_FILE,
                    index=False,
                    date_format="%Y-%m-%d"
                )

            print("Clean weather CSV created successfully.")

if __name__ == "__main__":
    main()
