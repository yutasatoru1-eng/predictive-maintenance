"""Test the approach on NASA's turbofan engine data (C-MAPSS, FD001).

The engines have other sensors than our machines, so model.cbm cannot read them:
we train a new model, in the same way, on NASA's data.
"""
import os
import zipfile

import pandas as pd
import requests
from catboost import CatBoostClassifier
from sklearn.metrics import precision_recall_curve, precision_score, recall_score
from sklearn.model_selection import GroupKFold, cross_val_predict
from sklearn.tree import DecisionTreeClassifier

URL = "https://data.nasa.gov/docs/legacy/CMAPSSData.zip"
FILE = "nasa_data.zip"
FAILS_SOON = 30     # flights left
WINDOW = 20         # flights in each average, chosen on the training engines
TARGET_RECALL = 0.9  # we want to catch at least 90% of the dangerous flights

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


def trends(data):
    """For each sensor: its recent average, and how much that average changed."""
    average = (
        data.groupby("engine")[SENSORS]
        .rolling(WINDOW, min_periods=1).mean()
        .droplevel("engine").sort_index()
    )
    # Empty for the first flights of an engine: CatBoost accepts that
    change = average - average.groupby(data["engine"]).shift(WINDOW)
    return average.join(change.add_suffix("_change"))


def new_model():
    return CatBoostClassifier(iterations=200, random_seed=42, verbose=0)


def choose_limit(features, train):
    """The highest alert limit that reaches the target recall.

    Each training engine is predicted by a model that has not seen it.
    The test engines are not used here.
    """
    probabilities = cross_val_predict(
        new_model(), features, train["fails_soon"], groups=train["engine"],
        cv=GroupKFold(5), method="predict_proba",
    )[:, 1]
    _, recall, limits = precision_recall_curve(train["fails_soon"], probabilities)
    return limits[recall[:-1] >= TARGET_RECALL].max()


def report(name, truth, predictions):
    precision = precision_score(truth, predictions, zero_division=0)
    recall = recall_score(truth, predictions)
    false_alarms = ((truth == 0) & (predictions == 1)).sum()
    missed = ((truth == 1) & (predictions == 0)).sum()
    print(f"{name:22} precision={precision:.2f}  recall={recall:.2f}  "
          f"false alarms={false_alarms}  missed={missed}")


if __name__ == "__main__":
    download()
    train, test = load()

    # The best rule that looks at only one sensor
    rule = DecisionTreeClassifier(max_depth=1, class_weight="balanced")
    rule.fit(train[SENSORS], train["fails_soon"])
    one_flight = new_model().fit(train[SENSORS], train["fails_soon"])

    train_trends, test_trends = trends(train), trends(test)
    limit = choose_limit(train_trends, train)
    print(f"Alert limit chosen on the training engines: {limit:.2f}")
    with_trend = new_model().fit(train_trends, train["fails_soon"])

    test["rule"] = rule.predict(test[SENSORS])
    test["one_flight"] = one_flight.predict(test[SENSORS])
    test["with_trend"] = with_trend.predict_proba(test_trends)[:, 1] >= limit

    # The last flight of each engine: "should we repair it today?"
    today = test.groupby("engine").tail(1)
    for title, data in (("All flights", test), ("Last flight of each engine", today)):
        print(f"\n{title}: {len(data)}, of which {data['fails_soon'].sum()} dangerous")
        report("Rule on one sensor", data["fails_soon"], data["rule"])
        report("CatBoost, one flight", data["fails_soon"], data["one_flight"])
        report("CatBoost, with trend", data["fails_soon"], data["with_trend"])
