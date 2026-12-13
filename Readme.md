# weather-etl-trial

A small end-to-end data pipeline that collects hourly weather data for Chennai, Bengaluru and Mumbai, stores it in PostgreSQL, transforms it with SQL, schedules it with Apache Airflow, and shows it on a dashboard. Built as a hands-on learning project, and everything runs locally for free.

## Architecture

```
Open-Meteo API
      |  extract (Python, requests)
      v
raw_weather            <- load: idempotent upsert, key (city, ts)
      |  transform (SQL)
      v
stg_weather            <- cleaned, typed, filtered
      |
      v
daily_weather_summary  <- avg/min/max temp, total rain per city per day
      |
      v
Streamlit dashboard

Airflow DAG (daily, 2 retries): extract -> load -> transform
```

This is an ELT design: raw data is loaded first and kept unchanged, and transformations are done in SQL inside the database.

## Tech stack
Python (requests, psycopg2), PostgreSQL 16, SQL, Docker and Docker Compose, Apache Airflow 3.3.2, Streamlit, Git and GitHub.

## How to run
1. Copy `.env.example` to `.env` and set a password (letters and numbers only).
2. Start everything: `docker compose up -d --build`
3. Airflow: http://localhost:8080 (the `weather_etl` DAG runs by itself; trigger it manually if you want another run)
4. Dashboard: http://localhost:8501
5. Stop: `docker compose stop` (add nothing else, because `down -v` deletes the data)

## Project structure
- `extract/` fetches hourly data per city from the API
- `load/` upserts rows into `raw_weather`
- `transform/` and `sql/` build the staging and summary tables
- `dags/` the Airflow DAG
- `dashboard/` the Streamlit app and its Dockerfile
- `docker/` database init script

## Design decisions
- **Idempotent load:** primary key on (city, ts) plus `ON CONFLICT DO UPDATE`, so re-running never creates duplicates and refreshes values the API revised.
- **Raw table kept unchanged:** transforms can be fixed and rebuilt without calling the API again.
- **Transforms rebuild their tables inside a transaction,** so they are repeatable and never leave a half-built table.
- **Airflow retries** are safe because every step is idempotent.
- **Separate databases** for the weather data and Airflow's own metadata.
- **Secrets in `.env`,** which is never committed.

## Data quality
A check on the summary table confirms every city-day has 24 hourly records (30 city-days, 720 rows).

## Things that broke and how I fixed them
1. Docker engine not running, so `docker compose up` failed. Started Docker Desktop and waited for the engine.
2. Compose warned that variables were unset, because I had put values inside `${...}`. The compose file uses names, `.env` holds values.
3. The virtual environment disappeared after a restart. It deactivates when the terminal closes, so I re-activate it each time.
4. `extract.py` key names didn't match the JSON. I read the real response before writing the code.
5. City spelled "Bangalore" in one place and "Bengaluru" in another. Because city is part of the unique key, that could have created duplicates, so I use one spelling everywhere.
6. `<` redirection failed in PowerShell, so I used cmd.
7. SQL error from `NOT_NULL` instead of `NOT NULL`, found with the error's line number and marker.
8. `UndefinedColumn`: the load code used `temperature_c` but the table column was `temp_c`. I checked the table with `\d raw_weather` and made both agree.
9. Airflow crashed because its metadata database `airflow` didn't exist. I created it, and later added an init script so it happens automatically.
10. After changing the compose file, the weather data volume was empty and the DAG failed. The load step now creates its table if missing, so the pipeline rebuilds itself from nothing.
11. Inside a container `localhost` is the container itself, so database host and port now come from environment variables.

## Limitations and next steps
- Postgres stands in for a cloud warehouse such as Snowflake or Databricks, because the project had to be free. The layers and SQL would transfer.
- Data passes between Airflow tasks through XCom, which suits small data. A larger pipeline would write to storage and pass a path.
- Airflow's auth is disabled for local use only.
- Next: add data quality checks as Airflow tasks, alert on failure, and try a cloud warehouse's free tier.

## Screenshots
![Airflow DAG run](docs/airflow.png)
![Dashboard](docs/dashboard.png)
## Did it in 5 phases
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