import pandas as pd
from catboost import CatBoostClassifier
from sklearn.metrics import precision_score, recall_score
from sklearn.model_selection import GroupShuffleSplit

FEATURES = ["temperature", "vibration", "pressure"]

data = pd.read_csv("training_data.csv")

# Split by machine: test machines are never seen during training
splitter = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42)
train_idx, test_idx = next(splitter.split(data, groups=data["machine_id"]))
train, test = data.iloc[train_idx], data.iloc[test_idx]

model = CatBoostClassifier(iterations=200, random_seed=42, verbose=0)
model.fit(train[FEATURES], train["fails_soon"])


def report(name, predictions):
    precision = precision_score(test["fails_soon"], predictions)
    recall = recall_score(test["fails_soon"], predictions)
    print(f"{name:20} precision={precision:.2f}  recall={recall:.2f}")


report("Rule: temp > 80", (test["temperature"] > 80).astype(int))
report("CatBoost model", model.predict(test[FEATURES]).astype(int))

model.save_model("model.cbm")
print("Model saved to model.cbm")