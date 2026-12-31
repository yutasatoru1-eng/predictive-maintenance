"""Test the approach on NASA's turbofan engine data (C-MAPSS, FD001).

The engines have other sensors than our machines, so model.cbm cannot read them:
we train a new model, in the same way, on NASA's data.
"""
import os
import zipfile

import pandas as pd
import requests
from catboost import CatBoostClassifier
from sklearn.metrics import precision_score, recall_score
from sklearn.tree import DecisionTreeClassifier

URL = "https://data.nasa.gov/docs/legacy/CMAPSSData.zip"
FILE = "nasa_data.zip"
FAILS_SOON = 30  # flights left

SENSORS = [f"sensor_{i}" for i in range(1, 22)]
COLUMNS = ["engine", "flight", "setting_1", "setting_2", "setting_3"] + SENSORS


def download():
    if not os.path.exists(FILE):
        print("Downloading NASA's data...")
        response = requests.get(URL, timeout=60)
        response.raise_for_status()
        with open(FILE, "wb") as file:
            file.write(response.content)


def read(name, columns):
    with zipfile.ZipFile(FILE) as archive:
        path = next(p for p in archive.namelist() if p.endswith(name))
        with archive.open(path) as file:
            return pd.read_csv(file, sep=r"\s+", header=None, names=columns)


def load():
    # Training engines run until they fail
    train = read("train_FD001.txt", COLUMNS)
    last_flight = train.groupby("engine")["flight"].transform("max")
    train["flights_left"] = last_flight - train["flight"]

    # Test engines stop before the failure: NASA gives the flights they had left
    test = read("test_FD001.txt", COLUMNS)
    left_at_end = read("RUL_FD001.txt", ["left"])["left"]
    left_at_end.index += 1  # engine numbers start at 1
    last_flight = test.groupby("engine")["flight"].transform("max")
    test["flights_left"] = (
        last_flight - test["flight"] + test["engine"].map(left_at_end)
    )

    for data in (train, test):
        data["fails_soon"] = (data["flights_left"] <= FAILS_SOON).astype(int)
    return train, test


def report(name, truth, predictions):
    precision = precision_score(truth, predictions, zero_division=0)
    recall = recall_score(truth, predictions)
    print(f"{name:22} precision={precision:.2f}  recall={recall:.2f}")


if __name__ == "__main__":
    download()
    train, test = load()

    # The best rule that looks at only one sensor
    rule = DecisionTreeClassifier(max_depth=1, class_weight="balanced")
    rule.fit(train[SENSORS], train["fails_soon"])
    model = CatBoostClassifier(iterations=200, random_seed=42, verbose=0)
    model.fit(train[SENSORS], train["fails_soon"])

    # The last flight of each engine: "should we repair it today?"
    today = test.groupby("engine").tail(1)
    for title, data in (("All flights", test), ("Last flight of each engine", today)):
        print(f"\n{title}: {len(data)}, of which {data['fails_soon'].sum()} dangerous")
        report("Rule on one sensor", data["fails_soon"], rule.predict(data[SENSORS]))
        report("CatBoost model", data["fails_soon"], model.predict(data[SENSORS]).astype(int))
