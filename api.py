import os

import psycopg2
from catboost import CatBoostClassifier
from fastapi import FastAPI, HTTPException
from prometheus_client import Counter, Gauge, make_asgi_app
from psycopg2.extras import RealDictCursor
from pydantic import BaseModel

app = FastAPI(title="Predictive Maintenance API")

# Numbers that Prometheus reads from http://localhost:8000/metrics
PREDICTIONS = Counter("predictions_total", "Predictions made")
ALERTS = Counter("alerts_total", "Predictions that raised an alert")
PROBABILITY = Gauge("failure_probability", "Last failure probability")
app.mount("/metrics", make_asgi_app())

model = CatBoostClassifier()
model.load_model("model.cbm")


class Reading(BaseModel):
    temperature: float
    vibration: float
    pressure: float


def query(sql):
    """Run a SELECT and return a list of dictionaries."""
    try:
        db = psycopg2.connect(
            host=os.getenv("DB_HOST", "localhost"),
            port=os.getenv("DB_PORT", "5434"),
            dbname="maintenance",
            user="postgres",
            password=os.getenv("POSTGRES_PASSWORD"),
            connect_timeout=2,
        )
    except psycopg2.OperationalError:
        raise HTTPException(status_code=503, detail="Database unavailable")
    try:
        with db.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(sql)
            return cursor.fetchall()
    except psycopg2.errors.UndefinedTable:  # the consumer has not started yet
        return []
    finally:
        db.close()


@app.get("/readings")
def readings():
    """The last 60 readings, oldest first."""
    rows = query(
        "SELECT time, temperature, vibration, pressure "
        "FROM readings ORDER BY time DESC LIMIT 60"
    )
    return rows[::-1]


@app.get("/alerts")
def alerts():
    """The last 20 alerts, newest first."""
    return query("SELECT * FROM alerts ORDER BY time DESC LIMIT 20")


@app.post("/predict")
def predict(reading: Reading):
    # Same order as during training
    features = [reading.temperature, reading.vibration, reading.pressure]
    probability = float(model.predict_proba(features)[1])
    alert = probability >= 0.5

    PREDICTIONS.inc()
    PROBABILITY.set(probability)
    if alert:
        ALERTS.inc()

    return {
        "failure_probability": round(probability, 3),
        "alert": alert,
    }