from datetime import datetime, timedelta

from airflow.sdk import DAG, task

default_args = {
    "retries": 2,
    "retry_delay": timedelta(minutes=2),
}

with DAG(
    dag_id="weather_etl",
    start_date=datetime(2026, 12, 1),
    schedule="@daily",
    catchup=False,
    is_paused_upon_creation=False,
    default_args=default_args,
    tags=["trial"],
) as dag:

    @task
    def extract_weather():
        from extract.extract import fetch_city, CITIES

        rows = []
        for city, (lat, lon) in CITIES.items():
            rows.extend(fetch_city(city, lat, lon))
        return rows

    @task
    def load_raw(rows):
        from load.load import load_rows

        load_rows(rows)
        return len(rows)

    @task
    def transform_sql(loaded_count):
        from transform.run_transform import run_transform

        run_transform()

    transform_sql(load_raw(extract_weather()))