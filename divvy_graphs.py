# divvy_graphs.py

#
# Run in Anaconda Prompt from the project folder:   python divvy_graphs.py
# (The two database queries take a few minutes - 9+ million trips.)

import os

import matplotlib.pyplot as plt
import mysql.connector
import pandas as pd
from dotenv import load_dotenv

# One fixed colour per year, so 2019 is always blue in every graph.
COLOURS = {2019: "#257de0", 2023: "#f47230", 2024: "#00b894"}

os.makedirs("graphs", exist_ok=True)


# ------------------------------------------------------------------
# 1. GET THE DATA FROM MYSQL
# ------------------------------------------------------------------

def load_data():
    load_dotenv()
    db = mysql.connector.connect(
        host="localhost",
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database="chicago_mobility",
    )

    # Trips per day per rider type. The two tables use different names,
    # so 2019's Subscriber/Customer are renamed member/casual here.
    daily = pd.read_sql("""
        SELECT DATE(start_time) AS day,
               IF(usertype = 'Subscriber', 'member', 'casual') AS rider,
               COUNT(*) AS trips
        FROM raw_divvy_2019
        GROUP BY day, rider
        UNION ALL
        SELECT DATE(started_at), member_casual, COUNT(*)
        FROM raw_divvy_2020plus
        WHERE YEAR(started_at) IN (2023, 2024)
        GROUP BY 1, 2
    """, db)

    # Trips per hour of the day, weekdays only (WEEKDAY 0-4 = Mon-Fri).
    hourly = pd.read_sql("""
        SELECT YEAR(start_time) AS year, HOUR(start_time) AS hour, COUNT(*) AS trips
        FROM raw_divvy_2019
        WHERE WEEKDAY(start_time) < 5
        GROUP BY year, hour
        UNION ALL
        SELECT YEAR(started_at), HOUR(started_at), COUNT(*)
        FROM raw_divvy_2020plus
        WHERE YEAR(started_at) IN (2023, 2024) AND WEEKDAY(started_at) < 5
        GROUP BY 1, 2
    """, db)

    db.close()

    # Save the numbers too - useful evidence, and the source of every graph.
    daily.to_csv("graphs/divvy_daily.csv", index=False)
    hourly.to_csv("graphs/divvy_hourly.csv", index=False)
    return daily, hourly


# Small helper: a clean, simple look for every graph.
def tidy(ax, title, ylabel):
    ax.set_title(title, loc="left", fontsize=12)
    ax.set_ylabel(ylabel)
    ax.grid(axis="y", color="#e5e5e5")
    ax.yaxis.set_major_formatter("{x:,.0f}")   # 20000 -> 20,000
    ax.spines[["top", "right"]].set_visible(False)


# ------------------------------------------------------------------
# 2. THE GRAPHS
# ------------------------------------------------------------------

def graph_through_the_year(daily):
    """Daily trips across the year, one line per year (7-day average to smooth it)."""
    totals = daily.groupby("day")["trips"].sum().reset_index()
    totals["day"] = pd.to_datetime(totals["day"])

    fig, ax = plt.subplots(figsize=(10, 4.5))
    for year, data in totals.groupby(totals["day"].dt.year):
        data = data.sort_values("day")
        smooth = data["trips"].rolling(7, center=True).mean()
        ax.plot(data["day"].dt.dayofyear, smooth, color=COLOURS[year], lw=2, label=str(year))

    months = pd.date_range("2023-01-01", periods=12, freq="MS")
    ax.set_xticks(months.dayofyear, months.strftime("%b"))
    tidy(ax, "Divvy trips per day through the year (7-day average)", "Trips per day")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig("graphs/1_trips_through_year.png", dpi=200)


def graph_monthly_by_rider(daily):
    """Monthly trips, members and casual riders in separate panels."""
    d = daily.copy()
    d["day"] = pd.to_datetime(d["day"])
    d["year"] = d["day"].dt.year
    d["month"] = d["day"].dt.month
    monthly = d.groupby(["rider", "year", "month"])["trips"].sum().reset_index()

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), sharey=True)
    for ax, rider in zip(axes, ["member", "casual"]):
        for year, data in monthly[monthly["rider"] == rider].groupby("year"):
            ax.plot(data["month"], data["trips"] / 1000, color=COLOURS[year],
                    lw=2, marker="o", markersize=5, label=str(year))
        ax.set_xticks(range(1, 13), ["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"])
        tidy(ax, f"{rider.capitalize()} riders", "Trips per month (thousands)")
    axes[0].legend(frameon=False)
    fig.suptitle("Monthly Divvy trips by rider type", x=0.01, ha="left", fontsize=13)
    fig.tight_layout()
    fig.savefig("graphs/2_monthly_by_rider.png", dpi=200)


def graph_weekday_by_rider(daily):
    """Average trips on each day of the week, members and casual riders."""
    d = daily.copy()
    d["day"] = pd.to_datetime(d["day"])
    d["year"] = d["day"].dt.year
    d["weekday"] = d["day"].dt.dayofweek          # 0 = Monday
    avg = d.groupby(["rider", "year", "weekday"])["trips"].mean().reset_index()

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), sharey=True)
    for ax, rider in zip(axes, ["member", "casual"]):
        for year, data in avg[avg["rider"] == rider].groupby("year"):
            ax.plot(data["weekday"], data["trips"], color=COLOURS[year],
                    lw=2, marker="o", markersize=5, label=str(year))
        ax.set_xticks(range(7), ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])
        tidy(ax, f"{rider.capitalize()} riders", "Average trips per day")
    axes[0].legend(frameon=False)
    fig.suptitle("Divvy trips by day of the week", x=0.01, ha="left", fontsize=13)
    fig.tight_layout()
    fig.savefig("graphs/3_weekday_by_rider.png", dpi=200)


def graph_hour_of_day(hourly):
    """Share of weekday trips in each hour - shows the commuting peaks."""
    fig, ax = plt.subplots(figsize=(10, 4.5))
    for year, data in hourly.groupby("year"):
        data = data.sort_values("hour")
        share = 100 * data["trips"] / data["trips"].sum()
        ax.plot(data["hour"], share, color=COLOURS[year], lw=2, label=str(year))
    ax.set_xticks(range(0, 24, 3), [f"{h:02d}:00" for h in range(0, 24, 3)])
    tidy(ax, "When weekday Divvy trips start (% of the day's trips per hour)", "% of weekday trips")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig("graphs/4_weekday_hour_of_day.png", dpi=200)


# ------------------------------------------------------------------
# 3. RUN EVERYTHING
# ------------------------------------------------------------------

if __name__ == "__main__":
    print("Getting data from MySQL (a few minutes)...")
    daily, hourly = load_data()
    graph_through_the_year(daily)
    graph_monthly_by_rider(daily)
    graph_weekday_by_rider(daily)
    graph_hour_of_day(hourly)
    print("Done - 4 graphs saved in the 'graphs' folder.")
