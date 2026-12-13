import os
from pathlib import Path

import psycopg2
from dotenv import load_dotenv

load_dotenv()

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"
SQL_FILES = ["02_staging.sql", "03_daily_summary.sql"]


def run_transform():
    conn = psycopg2.connect(
        host=os.environ.get("POSTGRES_HOST", "localhost"),
        port=int(os.environ.get("POSTGRES_PORT", "5433")),
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
    )
    try:
        with conn:
            with conn.cursor() as cur:
                for name in SQL_FILES:
                    cur.execute((SQL_DIR / name).read_text())
                    print("ran", name)
    finally:
        conn.close()


if __name__ == "__main__":
    run_transform()