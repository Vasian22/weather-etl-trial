CREATE TABLE IF NOT EXISTS raw_weather (
    city text NOT NULL,
    ts timestamp NOT NULL,
    temp_c  REAL,
    humidity_pct INTEGER,
    precipitation_mm REAL,
    ingested_at timestamp NOT NULL DEFAULT NOW(),
    PRIMARY KEY (city, ts)

)