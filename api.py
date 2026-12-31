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
PROBABILITY = Gauge("failure_probability", "Last failure probability", ["machine"])
app.mount("/metrics", make_asgi_app())

ALERT_LIMIT = 0.5  # an alert starts at this failure probability

model = CatBoostClassifier()
model.load_model("model.cbm")


class Reading(BaseModel):
    machine_id: str = "unknown"
    temperature: float
    vibration: float
    pressure: float


def failure_probability(temperature, vibration, pressure):
    # Same order as during training
    return float(model.predict_proba([temperature, vibration, pressure])[1])


def query(sql, values=()):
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
            cursor.execute(sql, values)
            return cursor.fetchall()
    except psycopg2.errors.UndefinedTable:  # the consumer has not started yet
        return []
    finally:
        db.close()


@app.get("/machines")
def machines():
    """The latest reading and failure probability of each machine."""
    rows = query(
        "SELECT DISTINCT ON (machine_id) * FROM readings "
        "ORDER BY machine_id, time DESC"
    )
    for row in rows:
        probability = failure_probability(
            row["temperature"], row["vibration"], row["pressure"]
        )
        row["failure_probability"] = round(probability, 3)
        row["alert"] = probability >= ALERT_LIMIT
    return rows


@app.get("/readings")
def readings(machine: str):
    """The last 60 readings of one machine, oldest first."""
    rows = query(
        "SELECT time, temperature, vibration, pressure FROM readings "
        "WHERE machine_id = %s ORDER BY time DESC LIMIT 60",
        (machine,),
    )
    return rows[::-1]


@app.get("/alerts")
def alerts():
    """The last 20 alerts, newest first."""
    return query("SELECT * FROM alerts ORDER BY time DESC LIMIT 20")


@app.post("/predict")
def predict(reading: Reading):
    probability = failure_probability(
        reading.temperature, reading.vibration, reading.pressure
    )
    alert = probability >= ALERT_LIMIT

    PREDICTIONS.inc()
    PROBABILITY.labels(reading.machine_id).set(probability)
    if alert:
        ALERTS.inc()

    return {
        "failure_probability": round(probability, 3),
        "alert": alert,
    }