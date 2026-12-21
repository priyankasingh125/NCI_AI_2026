# load_divvy.py
# Loads every Divvy zip in data/divvy/ into MySQL, keeping all columns.
#   2019 files      -> raw_divvy_2019
#   2020+ files     -> raw_divvy_2020plus
#
# Before running:
#   1. Run schema.sql in MySQL Workbench.
#   2. pip install mysql-connector-python python-dotenv pandas
#   3. Make a file called .env next to this script containing:
#        DB_USER=root
#        DB_PASSWORD=your_password
#   4. Put the zips you downloaded into data/divvy/

import glob
import os
import zipfile

import mysql.connector
import pandas as pd
from dotenv import load_dotenv

# Q2 2019 uses long column names - map them to the normal 2019 names
RENAME_Q2 = {
    "01 - Rental Details Rental ID": "trip_id",
    "01 - Rental Details Local Start Time": "start_time",
    "01 - Rental Details Local End Time": "end_time",
    "01 - Rental Details Bike ID": "bikeid",
    "01 - Rental Details Duration In Seconds Uncapped": "tripduration",
    "03 - Rental Start Station ID": "from_station_id",
    "03 - Rental Start Station Name": "from_station_name",
    "02 - Rental End Station ID": "to_station_id",
    "02 - Rental End Station Name": "to_station_name",
    "User Type": "usertype",
    "Member Gender": "gender",
    "05 - Member Details Member Birthday Year": "birthyear",
}

TEMP_CSV = os.path.abspath("temp_load.csv").replace("\\", "/")  # MySQL wants / not \

load_dotenv()  # reads DB_USER and DB_PASSWORD from the .env file
db = mysql.connector.connect(
    host="localhost",
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database="chicago_mobility",
    allow_local_infile=True,  # lets us send whole CSV files to MySQL
)
cursor = db.cursor()

# Which zips are already in the database? (So re-running never loads a file twice.)
already_loaded = set()
for table in ["raw_divvy_2019", "raw_divvy_2020plus"]:
    cursor.execute(f"SELECT DISTINCT source_file FROM {table}")
    for row in cursor.fetchall():
        already_loaded.add(row[0])

for zip_path in sorted(glob.glob("data/divvy/*.zip")):

    if os.path.basename(zip_path) in already_loaded:
        print(f"{zip_path}: already loaded - skipped")
        continue

    # 1. Read the real CSV from the zip (skip the __MACOSX copy).
    #    dtype=str keeps every value exactly as written in the file.
    with zipfile.ZipFile(zip_path) as z:
        real = [n for n in z.namelist()
                if n.endswith(".csv") and not n.startswith("__MACOSX")][0]
        with z.open(real) as f:
            df = pd.read_csv(f, dtype=str)

    df = df.rename(columns=RENAME_Q2)            # only changes Q2 2019
    df["source_file"] = os.path.basename(zip_path)

    # 2. Which layout is it? New files have a ride_id column.
    table = "raw_divvy_2020plus" if "ride_id" in df.columns else "raw_divvy_2019"

    # 3. Save a tidy temporary CSV.  Missing values become \N, which MySQL reads as NULL.
    df.to_csv(TEMP_CSV, index=False, na_rep="\\N", lineterminator="\n")

    # 4. Ask MySQL to load that whole file in one go.
    columns = ", ".join(df.columns)
    cursor.execute(f"""
        LOAD DATA LOCAL INFILE '{TEMP_CSV}'
        INTO TABLE {table}
        CHARACTER SET utf8mb4
        FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
        LINES TERMINATED BY '\\n'
        IGNORE 1 LINES
        ({columns})
    """)
    db.commit()
    print(f"{zip_path}: {len(df):,} rows in file -> {cursor.rowcount:,} loaded into {table}")

if os.path.exists(TEMP_CSV):
    os.remove(TEMP_CSV)
cursor.close()
db.close()
