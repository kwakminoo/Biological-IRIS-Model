import csv
import json
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def record():
    guide = (ROOT / "docs/experiments/metadata.md").read_text(encoding="utf-8")
    return json.loads(guide.split("```json")[1].split("```")[0])


def run(tmp_path, record, *args):
    path = tmp_path / "run.json"
    path.write_text(record if isinstance(record, str) else json.dumps(record), encoding="utf-8")
    return subprocess.run(
        [sys.executable, "-B", ROOT / "scripts/metadata.py", path, *args],
        cwd=tmp_path, capture_output=True,
    )


def test_archived_example_and_create_once(tmp_path, record):
    with (ROOT / "experiments/04-gru-control/runs.csv").open(encoding="utf-8") as f:
        row = next(r for r in csv.DictReader(f)
                   if (r["seed"], r["model"], r["T"]) == ("901", "gru900", "64"))
    assert record["evaluation_metrics"] == {
        k: float(row[k]) for k in ("exact", "external_route", "both", "flip_pair_diff", "older")
    }
    run(tmp_path, record).check_returncode()
    assert not (tmp_path / "results").exists()
    run(tmp_path, record, "--save").check_returncode()
    saved = tmp_path / "results" / record["experiment_id"] / "metadata.json"
    assert json.loads(saved.read_text(encoding="utf-8")) == record
    original = saved.read_bytes()
    record["notes"] = "changed"
    assert run(tmp_path, record, "--save").returncode != 0
    assert saved.read_bytes() == original


@pytest.mark.parametrize("change", [
    {"experiment_id": "../escape"}, {"experiment_id": None}, {"status": "OK"},
    {"batch_size": True}, {"parameter_count": -1}, {"executed_at": "2027-01-02"},
    {"working_tree_dirty": "false"}, {"runtime": float("nan")},
])
def test_invalid_record_is_not_saved(tmp_path, record, change):
    assert run(tmp_path, record | change, "--save").returncode != 0
    assert not (tmp_path / "results").exists()


def test_missing_field(tmp_path, record):
    del record["git_commit"]
    assert run(tmp_path, record).returncode != 0


def test_duplicate_status(tmp_path, record):
    duplicate = '{"status":"FAIL",' + json.dumps(record)[1:]
    assert run(tmp_path, duplicate).returncode != 0
