-- check_divvy.sql


USE chicago_mobility;

SELECT
    QUARTER(start_time)                                    AS quarter,
    COUNT(*)                                               AS trips,
    COUNT(DISTINCT DATE(start_time))                       AS days,
    ROUND(COUNT(*) / COUNT(DISTINCT DATE(start_time)))     AS trips_per_day,
    ROUND(100 * AVG(usertype = 'Customer'), 1)             AS pct_casual,
    SUM(TIMESTAMPDIFF(MINUTE, start_time, end_time) > 1440) AS over_24h,
    SUM(end_time < start_time)                             AS negative
FROM raw_divvy_2019
GROUP BY quarter
ORDER BY quarter;
