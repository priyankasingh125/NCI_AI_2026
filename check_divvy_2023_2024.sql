-- check_divvy_2023.sql
-- Data-quality checks for the 2020+ Divvy layout (currently 2023, 2024).
-- Each query below gives its own result tab in Workbench.

USE chicago_mobility;

-- 1. MONTHLY SUMMARY
--    One row per month: how many trips, and how many look suspicious.
SELECT
    YEAR(started_at)                                           AS year,
    MONTH(started_at)                                          AS month,
    COUNT(*)                                                   AS trips,
    COUNT(DISTINCT DATE(started_at))                           AS days,
    ROUND(COUNT(*) / COUNT(DISTINCT DATE(started_at)))         AS trips_per_day,
    ROUND(100 * AVG(member_casual = 'casual'), 1)              AS pct_casual,
    SUM(TIMESTAMPDIFF(SECOND, started_at, ended_at) < 60
        AND ended_at >= started_at)                            AS under_1_min,
    SUM(TIMESTAMPDIFF(MINUTE, started_at, ended_at) > 1440)    AS over_24h,
    SUM(ended_at < started_at)                                 AS negative,
    SUM(start_station_id IS NULL)                              AS no_start_station,
    SUM(end_lat IS NULL)                                       AS no_end_location
FROM raw_divvy_2020plus
WHERE YEAR(started_at) IN (2023, 2024)
GROUP BY year, month
ORDER BY year, month;

-- 2. MEMBER VS CASUAL, EACH YEAR
SELECT
    YEAR(started_at)                                           AS year,
    member_casual,
    COUNT(*)                                                   AS trips,
    ROUND(100 * COUNT(*) / SUM(COUNT(*)) OVER (PARTITION BY YEAR(started_at)), 1) AS pct
FROM raw_divvy_2020plus
WHERE YEAR(started_at) IN (2023, 2024)
GROUP BY year, member_casual
ORDER BY year, member_casual;


-- 3. NEGATIVE DURATIONS: 
SELECT
    DATE(started_at)  AS day,
    COUNT(*)          AS negative_trips,
    MIN(started_at)   AS first_start,
    MAX(started_at)   AS last_start
FROM raw_divvy_2020plus
WHERE ended_at < started_at
GROUP BY day
ORDER BY negative_trips DESC;


-- 4. NEGATIVE DURATIONS: THE ACTUAL TRIPS (first 100)
SELECT
    ride_id,
    rideable_type,
    started_at,
    ended_at,
    TIMESTAMPDIFF(MINUTE, started_at, ended_at) AS minutes
FROM raw_divvy_2020plus
WHERE ended_at < started_at
ORDER BY started_at
LIMIT 100;


-- 5. MISSING STATIONS BY BIKE TYPE

SELECT
    rideable_type,
    COUNT(*)                                                   AS trips,
    SUM(start_station_id IS NULL)                              AS no_start_station,
    ROUND(100 * AVG(start_station_id IS NULL), 1)              AS pct_no_start_station
FROM raw_divvy_2020plus
WHERE YEAR(started_at) = 2023
GROUP BY rideable_type;


-- 6. THE 10 QUIETEST DAYS 
SELECT
    DATE(started_at)  AS day,
    DAYNAME(started_at) AS weekday,
    COUNT(*)          AS trips
FROM raw_divvy_2020plus
WHERE YEAR(started_at) = 2023
GROUP BY day, weekday
ORDER BY trips
LIMIT 10;
