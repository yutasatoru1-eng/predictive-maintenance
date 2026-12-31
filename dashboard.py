import os

import pandas as pd
import psycopg2
import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()
API_URL = "http://localhost:8000/predict"
SENSORS = ["temperature", "vibration", "pressure"]


def latest_readings(machine):
    db = psycopg2.connect(
        host="localhost",
        port=5434,
        dbname="maintenance",
        user="postgres",
        password=os.getenv("POSTGRES_PASSWORD"),
    )
    try:
        with db.cursor() as cursor:
            cursor.execute(
                "SELECT time, temperature, vibration, pressure "
                "FROM readings WHERE machine_id = %s ORDER BY time DESC LIMIT 60",
                (machine,),
            )
            rows = cursor.fetchall()
    finally:
        db.close()
    data = pd.DataFrame(rows, columns=["time"] + SENSORS)
    return data.sort_values("time").set_index("time")


@st.fragment(run_every=2)  # refresh every 2 seconds
def live_view(machine):
    data = latest_readings(machine)
    if data.empty:
        st.info("No readings yet. Start the consumer and the simulator.")
        return

    last = data.iloc[-1]
    st.caption(f"Last reading: {data.index[-1]}")

    try:
        response = requests.post(
            API_URL,
            json={"machine_id": machine} | {s: float(last[s]) for s in SENSORS},
            timeout=2,
        )
        response.raise_for_status()
        result = response.json()
        risk = f"Failure probability: {result['failure_probability']:.0%}"
        if result["alert"]:
            st.error(f"ALERT: machine about to fail. {risk}")
        else:
            st.success(f"Machine OK. {risk}")
    except requests.RequestException:
        st.warning("API unreachable. Is uvicorn running?")

    for column, sensor in zip(st.columns(3), SENSORS):
        column.metric(sensor.capitalize(), f"{last[sensor]:.2f}")
        column.line_chart(data[[sensor]])


st.title("Predictive Maintenance Dashboard")
live_view(st.selectbox("Machine", ["M1", "M2", "M3"]))