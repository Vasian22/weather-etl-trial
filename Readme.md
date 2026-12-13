PHASE 1

Built a data pipeline project that collects hourly weather data (temperature, humidity, rainfall) for Chennai, Bengaluru and Mumbai from the free Open-Meteo API.
Set up a Python virtual environment, a clear folder structure, and a .env file for credentials that stays out of GitHub.
Runs PostgreSQL in Docker Compose, so the whole database starts with one command.
Wrote extract.py, which turns the API's parallel lists into one row per city per hour, with timeouts and error checks.
Issues hit: Docker engine not running, mixed-up environment variable names, and an inconsistent city spelling that would have broken the unique key.

PHASE 2

Created a raw_weather table in PostgreSQL with a primary key on (city, timestamp), so the database itself prevents duplicate rows.
Wrote load.py, which inserts rows in bulk with ON CONFLICT DO UPDATE (an upsert), so the pipeline is idempotent: re-running it never creates duplicates and refreshes values if the API revises them.
Loads each city inside a transaction, so a failure never leaves partially loaded data.
Proved idempotency by running the load twice and checking the row counts stayed at 240 per city, with zero missing values.
Issues hit: SQL typo (NOT_NULL), a PowerShell-only redirection problem, and a column name mismatch (temp_c vs temperature_c) between the table and the load code.

PHASE 3 
Built a staging table that filters impossible values and adds a date column, and a daily_weather_summary with average, min and max temperature and total rainfall per city per day.
Transforms are plain SQL files that rebuild their tables each run, so they are repeatable (idempotent), like the load.
A data quality check (hours_recorded = 24) confirmed every day is complete (30 city-days).
Layers follow the raw, staging, summary.

PHASE 4 
Orchestrated the pipeline with an Apache Airflow DAG (extract, load, transform) that runs daily with 2 retries and a 2-minute delay.
Airflow runs in Docker Compose, pinned to a specific version, with its own metadata database separate from the weather data.
Made the code container-ready by reading the database host and port from environment variables.
The load step creates its table if missing, so the pipeline rebuilds itself from an empty database.
Issues hit: Airflow's metadata database didn't exist, and a changed volume left the database empty.