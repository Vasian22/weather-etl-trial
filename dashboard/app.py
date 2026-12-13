import os

import pandas as pd
import psycopg2
import streamlit as st

st.set_page_config(page_title="Weather pipeline", layout="wide")
st.title("Weather pipeline dashboard")
st.caption("Source: Open-Meteo, loaded by an Airflow pipeline into PostgreSQL")


@st.cache_data(ttl=60)
def load_data():
    conn = psycopg2.connect(
        host=os.environ.get("POSTGRES_HOST", "localhost"),
        port=int(os.environ.get("POSTGRES_PORT", "5433")),
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
    )
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT city, obs_date, avg_temp_c, min_temp_c, max_temp_c, total_rain_mm "
                "FROM daily_weather_summary ORDER BY obs_date"
            )
            columns = [c[0] for c in cur.description]
            rows = cur.fetchall()
    finally:
        conn.close()
    df = pd.DataFrame(rows, columns=columns)
    numeric = ["avg_temp_c", "min_temp_c", "max_temp_c", "total_rain_mm"]
    df[numeric] = df[numeric].astype(float)
    return df


df = load_data()

if df.empty:
    st.warning("No data yet. Run the weather_etl DAG in Airflow first.")
    st.stop()

all_cities = sorted(df["city"].unique())
selected = st.multiselect("Cities", all_cities, default=all_cities)
df = df[df["city"].isin(selected)]

st.subheader("Average daily temperature (°C)")
st.line_chart(df.pivot(index="obs_date", columns="city", values="avg_temp_c"))

st.subheader("Total daily rainfall (mm)")
st.bar_chart(df.pivot(index="obs_date", columns="city", values="total_rain_mm"))

st.subheader("Daily summary table")
st.dataframe(df)