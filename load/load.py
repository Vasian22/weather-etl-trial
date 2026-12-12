import os
import psycopg2
from dotenv import load_dotenv
from psycopg2.extras import execute_values

from extract.extract import fetch_city, CITIES

load_dotenv()


def get_connection():
    return psycopg2.connect(
        host="localhost",
        port=5433,
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
    )


UPSERT_SQL = """
    INSERT INTO raw_weather (city, ts, temp_c, humidity_pct, precipitation_mm)
    VALUES %s
    ON CONFLICT (city,ts) DO UPDATE SET
        temp_c = EXCLUDED.temp_c,
        humidity_pct = EXCLUDED.humidity_pct,
        precipitation_mm = EXCLUDED.precipitation_mm
"""


def load_rows(rows):
    conn = get_connection()
    try:
        with conn:
            with conn.cursor() as cur:
                execute_values(cur, UPSERT_SQL, rows)
    finally:
        conn.close()


if __name__ == "__main__":
    for city, (lat, lon) in CITIES.items():
        rows = fetch_city(city, lat, lon)
        load_rows(rows)
        print(city, "loaded", len(rows), "rows")