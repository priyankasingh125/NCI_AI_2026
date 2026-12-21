-- schema.sql
-- Builds the whole database. Safe to re-run: it deletes and recreates everything.
-- Run it in MySQL Workbench 

DROP DATABASE IF EXISTS chicago_mobility;
CREATE DATABASE chicago_mobility CHARACTER SET utf8mb4;
USE chicago_mobility;

-- Lets Python bulk-load CSV files (needed once per server restart).
SET GLOBAL local_infile = 1;


-- ============ 1. RAW TABLES (data exactly as downloaded) ============

-- Divvy changed its file layout in 2020, so there are two raw tables,
-- each matching its files exactly. They are merged later, during cleaning.
-- Columns are kept as text (VARCHAR) where the files store odd values 

-- One row per Divvy trip, 2019 layout (all 12 columns).
CREATE TABLE raw_divvy_2019 (
    id                INT AUTO_INCREMENT PRIMARY KEY,
    trip_id           VARCHAR(20),
    start_time        DATETIME,
    end_time          DATETIME,
    bikeid            VARCHAR(10),
    tripduration      VARCHAR(20),   -- text with commas, e.g. "1,048.0"
    from_station_id   VARCHAR(10),
    from_station_name VARCHAR(100),
    to_station_id     VARCHAR(10),
    to_station_name   VARCHAR(100),
    usertype          VARCHAR(20),   -- Subscriber / Customer
    gender            VARCHAR(10),
    birthyear         VARCHAR(10),
    source_file       VARCHAR(100),
    INDEX (start_time)
);

-- One row per Divvy trip, 2020+ layout (all 13 columns).
CREATE TABLE raw_divvy_2020plus (
    id                 INT AUTO_INCREMENT PRIMARY KEY,
    ride_id            VARCHAR(50),
    rideable_type      VARCHAR(20),  -- classic_bike / electric_bike / ...
    started_at         DATETIME,
    ended_at           DATETIME,
    start_station_name VARCHAR(100),
    start_station_id   VARCHAR(50),  -- often empty for e-bikes
    end_station_name   VARCHAR(100),
    end_station_id     VARCHAR(50),
    start_lat          DECIMAL(9,6),
    start_lng          DECIMAL(9,6),
    end_lat            DECIMAL(9,6),
    end_lng            DECIMAL(9,6),
    member_casual      VARCHAR(20),  -- member / casual
    source_file        VARCHAR(100),
    INDEX (started_at)
);

-- One row per day of weather.
CREATE TABLE raw_weather_daily (
    date        DATE PRIMARY KEY,
    temp_max    DECIMAL(5,1),
    temp_min    DECIMAL(5,1),
    rain_mm     DECIMAL(6,1),
    snow_mm     DECIMAL(6,1),
    wind_speed  DECIMAL(5,1),
    source      VARCHAR(100)
);

-- One row per day of CTA boardings.
CREATE TABLE raw_cta_daily (
    date        DATE PRIMARY KEY,
    day_type    VARCHAR(5),        -- W = weekday, A = Saturday, U = Sunday/holiday
    bus         INT,
    rail        INT,
    total_rides INT
);

-- One row per day per source (taxi or rideshare), already summed by the city portal.
CREATE TABLE raw_fhv_daily (
    source       VARCHAR(20),      -- 'taxi' or 'rideshare'
    date         DATE,
    trips        INT,
    problem_rows INT,              -- trips with missing or impossible values
    PRIMARY KEY (source, date)
);


-- ============ 2. REFERENCE TABLE ============

-- One row per day, with the calendar facts the model needs.
CREATE TABLE calendar (
    date         DATE PRIMARY KEY,
    weekday      VARCHAR(10),
    is_holiday   BOOLEAN,
    holiday_name VARCHAR(50),
    period       VARCHAR(10)       -- 'pre' (2019) or 'post' (2023-25)
);


-- ============ 3. PROCESSED TABLES (cleaned, ready for modelling) ============

-- The main table: how many trips each mode had each day.
CREATE TABLE daily_demand (
    date  DATE,
    mode  VARCHAR(20),             -- divvy_member, divvy_casual, bus, rail, taxi, rideshare
    trips INT,
    PRIMARY KEY (date, mode)
);

-- One row per day with everything the model uses as input.
CREATE TABLE features (
    date            DATE PRIMARY KEY,
    temp_max        DECIMAL(5,1),
    rain_mm         DECIMAL(6,1),
    snow_mm         DECIMAL(6,1),
    wind_speed      DECIMAL(5,1),
    rain_yesterday  DECIMAL(6,1),
    snow_yesterday  DECIMAL(6,1)
);


-- ============ 4. EXPERIMENT TABLES (proof of every model run) ============

-- One row each time a model is trained and tested.
CREATE TABLE model_runs (
    run_id        INT AUTO_INCREMENT PRIMARY KEY,
    run_time      DATETIME DEFAULT CURRENT_TIMESTAMP,
    model_name    VARCHAR(50),     -- e.g. 'seasonal_naive', 'random_forest'
    mode          VARCHAR(20),
    train_period  VARCHAR(20),     -- e.g. '2019'
    test_period   VARCHAR(20),     -- e.g. '2023-2025'
    features_used VARCHAR(255),    -- e.g. 'calendar only' or 'calendar + weather'
    mae           DECIMAL(10,2),
    notes         VARCHAR(255)
);

-- Every single prediction a run made, so errors can be studied later.
CREATE TABLE predictions (
    run_id    INT,
    date      DATE,
    actual    INT,
    predicted DECIMAL(10,1),
    PRIMARY KEY (run_id, date),
    FOREIGN KEY (run_id) REFERENCES model_runs(run_id)
);
