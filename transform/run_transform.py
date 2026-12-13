import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

SQL_FILES = ["sql/02_staging.sql", "sql/03_daily_summary.sql"]


def run_transform():
    conn = psycopg2.connect(
        host="localhost",
        port=5433,
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
    )
    try:
        with conn:
            with conn.cursor() as cur:
                for path in SQL_FILES:
                    with open(path) as f:
                        cur.execute(f.read())
                    print("ran", path)
    finally:
        conn.close()


if __name__ == "__main__":
    run_transform()