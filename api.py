from catboost import CatBoostClassifier
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Predictive Maintenance API")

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
    return {
        "failure_probability": round(probability, 3),
        "alert": probability >= 0.5,
    }