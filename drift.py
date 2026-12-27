"""Check whether recent readings still look like the training data.

A sensor value alone says little: 80 degrees is normal on a worn machine and
strange on a new one. So we compare readings at the same pressure instead.
"""
import os

import numpy as np
import pandas as pd

WINDOW = 50      # how many recent readings to check
THRESHOLD = 1.0  # drift if the average gap exceeds 1 normal variation


def drift_scores(training, recent):
    """Average gap per sensor, measured in normal variations."""
    scores = {}
    for sensor in ["temperature", "vibration"]:
        # Learn the usual value of this sensor at each pressure
        curve = np.polyfit(training["pressure"], training[sensor], 2)
        normal_gap = training[sensor] - np.polyval(curve, training["pressure"])
        recent_gap = recent[sensor] - np.polyval(curve, recent["pressure"])
        scores[sensor] = float(recent_gap.mean() / normal_gap.std())
    return scores


def latest_readings():
    import psycopg2
    from dotenv import load_dotenv

    load_dotenv()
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
                "SELECT temperature, vibration, pressure "
                "FROM readings ORDER BY time DESC LIMIT %s",
                (WINDOW,),
            )
            rows = cursor.fetchall()
    finally:
        db.close()
    return pd.DataFrame(rows, columns=["temperature", "vibration", "pressure"])


if __name__ == "__main__":
    recent = latest_readings()
    if len(recent) < WINDOW:
        print(f"Not enough readings: {len(recent)} of {WINDOW}")
    else:
        scores = drift_scores(pd.read_csv("training_data.csv"), recent)
        for sensor, score in scores.items():
            status = "DRIFT" if abs(score) > THRESHOLD else "ok"
            print(f"{sensor:12} {score:+.2f}  {status}")
