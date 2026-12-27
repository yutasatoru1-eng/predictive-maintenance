"""Train a new model on training_data.csv and keep it only if it is better.

Run this after drift, once a person has checked that the sensors are fine.
Retraining on a broken sensor would teach the model wrong numbers.
"""
import pandas as pd
from catboost import CatBoostClassifier
from sklearn.metrics import f1_score, precision_score, recall_score
from sklearn.model_selection import GroupShuffleSplit

FEATURES = ["temperature", "vibration", "pressure"]
MIN_GAIN = 0.02  # a smaller gain can be luck


def evaluate(name, model, test):
    predictions = model.predict(test[FEATURES]).astype(int)
    precision = precision_score(test["fails_soon"], predictions)
    recall = recall_score(test["fails_soon"], predictions)
    f1 = f1_score(test["fails_soon"], predictions)  # combines the two
    print(f"{name:10} precision={precision:.2f}  recall={recall:.2f}  f1={f1:.3f}")
    return f1


def retrain(data, model_path="model.cbm"):
    # Both models are compared on machines the new one never saw
    splitter = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42)
    train_idx, test_idx = next(splitter.split(data, groups=data["machine_id"]))
    train, test = data.iloc[train_idx], data.iloc[test_idx]

    old = CatBoostClassifier()
    old.load_model(model_path)
    new = CatBoostClassifier(iterations=200, random_seed=42, verbose=0)
    new.fit(train[FEATURES], train["fails_soon"])

    old_score = evaluate("Old model", old, test)
    new_score = evaluate("New model", new, test)
    better = new_score > old_score + MIN_GAIN
    if better:
        new.save_model(model_path)
    return better


if __name__ == "__main__":
    if retrain(pd.read_csv("training_data.csv")):
        print("New model saved to model.cbm")
    else:
        print("Old model kept: the new one is not clearly better")
