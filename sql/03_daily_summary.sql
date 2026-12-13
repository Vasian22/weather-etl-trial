BEGIN;

DROP TABLE IF EXISTS daily_weather_summary;

CREATE TABLE daily_weather_summary AS
SELECT
    city,
    obs_date,
    ROUND(AVG(temp_c)::numeric, 1) AS avg_temp_c,
    MIN(temp_c) AS min_temp_c,
    MAX(temp_c) AS max_temp_c,
    ROUND(SUM(precipitation_mm)::numeric, 1) AS total_rain_mm,
    COUNT(*) AS hours_recorded
FROM stg_weather
GROUP BY city, obs_date;

COMMIT;