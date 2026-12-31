from fastapi.testclient import TestClient

from api import app

client = TestClient(app)


def predict(temperature, vibration, pressure):
    response = client.post(
        "/predict",
        json={
            "temperature": temperature,
            "vibration": vibration,
            "pressure": pressure,
        },
    )
    assert response.status_code == 200
    return response.json()


def test_healthy_machine_has_no_alert():
    assert predict(61, 2.1, 7.9)["alert"] is False


def test_worn_machine_raises_alert():
    assert predict(89, 6.8, 5.1)["alert"] is True


def test_missing_value_is_rejected():
    response = client.post("/predict", json={"temperature": 70})
    assert response.status_code == 422


def test_predictions_are_counted():
    predict(89, 6.8, 5.1)
    metrics = client.get("/metrics/").text
    assert "predictions_total" in metrics
    assert "alerts_total" in metrics


def test_readings_without_a_database(monkeypatch):
    monkeypatch.setenv("DB_HOST", "localhost")
    monkeypatch.setenv("DB_PORT", "1")  # nothing listens here
    assert client.get("/readings?machine=M1").status_code == 503
    assert client.get("/machines").status_code == 503
    assert client.get("/alerts").status_code == 503
