from catboost import CatBoostClassifier
from fastapi import FastAPI
from prometheus_client import Counter, Gauge, make_asgi_app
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