import pandas as pd

from drift import THRESHOLD, WINDOW, drift_scores

training = pd.read_csv("training_data.csv")
# The last readings of one machine
recent = training[training["machine_id"] == 0].tail(WINDOW)


def test_normal_readings_have_no_drift():
    scores = drift_scores(training, recent)
    assert all(abs(score) < THRESHOLD for score in scores.values())


def test_shifted_temperature_is_detected():
    shifted = recent.assign(temperature=recent["temperature"] + 5)
    scores = drift_scores(training, shifted)
    assert scores["temperature"] > THRESHOLD
    assert abs(scores["vibration"]) < THRESHOLD
