# make_divvy_daily.py
# Makes one simple CSV for the team: Divvy trips per day (members, casual, total).
# Run from the project folder:   python make_divvy_daily.py

import os

import mysql.connector
import pandas as pd
from dotenv import load_dotenv

OUTPUT = "divvy_daily_v1_draft.csv"

# ---- CLEANING RULES (none yet in v1) --------------------------------------
# Add conditions here when decided, starting each with AND. For example:
#   "AND TIMESTAMPDIFF(SECOND, start_time, end_time) >= 60"   (2019 names)
#   "AND TIMESTAMPDIFF(SECOND, started_at, ended_at) >= 60"   (2020+ names)
RULES_2019 = ""
RULES_2020PLUS = ""
# ---------------------------------------------------------------------------

load_dotenv()
db = mysql.connector.connect(host="localhost", user=os.getenv("DB_USER"),
                             password=os.getenv("DB_PASSWORD"), database="chicago_mobility")

daily = pd.read_sql(f"""
    SELECT DATE(start_time)                AS date,
           SUM(usertype = 'Subscriber')    AS divvy_member,
           SUM(usertype = 'Customer')      AS divvy_casual
    FROM raw_divvy_2019
    WHERE YEAR(start_time) = 2019 {RULES_2019}
    GROUP BY date
    UNION ALL
    SELECT DATE(started_at),
           SUM(member_casual = 'member'),
           SUM(member_casual = 'casual')
    FROM raw_divvy_2020plus
    WHERE YEAR(started_at) IN (2023, 2024) {RULES_2020PLUS}
    GROUP BY 1
    ORDER BY date
""", db)
db.close()

daily[["divvy_member", "divvy_casual"]] = daily[["divvy_member", "divvy_casual"]].astype(int)  # 2155.0 -> 2155
daily["divvy_total"] = daily["divvy_member"] + daily["divvy_casual"]
daily.to_csv(OUTPUT, index=False)

# Quick check: every year should have 365 days (366 for 2024).
print(daily.groupby(pd.to_datetime(daily["date"]).dt.year).agg(
    days=("date", "count"), trips=("divvy_total", "sum")))
print(f"Saved {OUTPUT}")
