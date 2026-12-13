BEGIN;

DROP TABLE IF EXISTS stg_weather;

CREATE TABLE stg_weather AS
SELECT
    city,
    ts,
    ts::date AS obs_date,
    temp_c,
    humidity_pct,
    precipitation_mm
FROM raw_weather
WHERE temp_c IS NOT NULL
  AND humidity_pct BETWEEN 0 AND 100
  AND precipitation_mm >= 0;

COMMIT;