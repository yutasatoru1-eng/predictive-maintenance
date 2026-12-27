import shutil

import pandas as pd

from retrain import retrain

data = pd.read_csv("training_data.csv")


def test_model_is_kept_when_nothing_changed(tmp_path):
    path = str(tmp_path / "model.cbm")
    shutil.copy("model.cbm", path)
    assert retrain(data, path) is False


def test_model_is_replaced_under_heavy_load(tmp_path):
    path = str(tmp_path / "model.cbm")
    shutil.copy("model.cbm", path)
    heavy_load = data.assign(
        temperature=data["temperature"] + 5, vibration=data["vibration"] + 2
    )
    assert retrain(heavy_load, path) is True
