import csv
import json
from pathlib import Path
from zipfile import ZipFile

import pytest
import torch

from scripts.check_environment import check_tensor
from scripts.reproduce import compare, neuron_scores

ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / "experiments"


def test_budget_all_fields():
    raw = {}
    with ZipFile(ROOT / "archives/IRIS_budget_raw_runs.zip") as archive:
        for path in archive.namelist():
            row = json.loads(archive.read(path))
            folder = path.split("/")[0]
            group = row["stage"] if folder == "runs" else folder
            key = group, row["name"], row["seed"]
            assert key not in raw
            raw[key] = row
    assert len(raw) == 629
    fields = 0
    for group in ("screen", "confirm", "commands", "gate", "scale"):
        with (EXP / f"02-budget/{group}_runs.csv").open(encoding="utf-8-sig") as f:
            for csv_row in csv.DictReader(f):
                key = group, csv_row["name"], int(csv_row["seed"])
                row = raw.pop(key)
                assert row.keys() == csv_row.keys()
                for name, value in row.items():
                    assert type(value)(csv_row[name]) == value, (key, name)
                fields += len(row)
    assert not raw and fields == 26917


def test_neuron_log_excludes_only_timing():
    log = (EXP / "01-neuron/reproduction.txt").read_text()
    expected = neuron_scores(log)
    compare("time", expected, neuron_scores(log.replace("1.043]", "2.0]", 1)))
    with pytest.raises(ValueError, match="FAIL"):
        compare("accuracy", expected, neuron_scores(log.replace("96.58", "96.59", 1)))
    with pytest.raises(ValueError, match="39"):
        neuron_scores(log.replace("101 A ", "", 1))


def test_invalid_gradient():
    check_tensor(torch.ones(1))
    for value in (None, torch.tensor(float("nan")), torch.tensor(float("inf"))):
        with pytest.raises(ValueError):
            check_tensor(value)
