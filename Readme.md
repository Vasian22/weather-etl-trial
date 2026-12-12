Built a data pipeline project that collects hourly weather data (temperature, humidity, rainfall) for Chennai, Bengaluru and Mumbai from the free Open-Meteo API.
Set up a Python virtual environment, a clear folder structure, and a .env file for credentials that stays out of GitHub.
Runs PostgreSQL in Docker Compose, so the whole database starts with one command.
Wrote extract.py, which turns the API's parallel lists into one row per city per hour, with timeouts and error checks.
Issues hit: Docker engine not running, mixed-up environment variable names, and an inconsistent city spelling that would have broken the unique key.