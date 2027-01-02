"""Validate one experiment record and optionally reserve a new local result directory."""
import argparse
from datetime import datetime
import json
import os
from pathlib import Path
import re


REQUIRED = ("experiment_id", "experiment_name", "experiment_version", "status")
FIELDS = dict.fromkeys(REQUIRED + (
    "executed_at", "git_commit", "model_type", "dataset_version",
    "optimizer", "device", "precision", "notes",
), (str,))
FIELDS.update(dict.fromkeys((
    "neuron_count", "state_dimensions", "parameter_count", "connection_count",
    "initialization_seed", "training_steps", "batch_size", "memory_usage",
), (int,)))
FIELDS.update(dict.fromkeys(("model_configuration", "library_versions", "evaluation_metrics"), (dict,)))
FIELDS.update(working_tree_dirty=(bool,), dataset_seed=(int, dict),
              learning_rate=(int, float), runtime=(int, float))


def unique_keys(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Duplicate JSON key")
    return obj


def validate(record):
    if not isinstance(record, dict):
        raise ValueError("Expected one JSON object")
    for key, expected in FIELDS.items():
        if key not in record:
            raise ValueError(f"Missing {key}")
        value = record[key]
        if value is None and key not in REQUIRED:
            continue
        if type(value) not in expected:
            raise ValueError(f"Invalid type for {key}")
        if (key in REQUIRED and not value.strip()) or (type(value) in (int, float) and value < 0):
            raise ValueError(f"Invalid {key}")
    name = record["experiment_id"]
    if (not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", name) or name.endswith(".")
            or (os.name == "nt" and os.path.isreserved(name))):
        raise ValueError("Invalid experiment_id")
    if record["status"] not in ("PASS", "FAIL", "BLOCKED", "SKIPPED", "NOT RUN"):
        raise ValueError("Invalid status")
    commit = record["git_commit"]
    if commit is not None and not re.fullmatch("[0-9a-fA-F]{40}", commit):
        raise ValueError("Invalid git_commit")
    stamp = record["executed_at"]
    if stamp is not None and datetime.fromisoformat(stamp).tzinfo is None:
        raise ValueError("Include the time zone in executed_at")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--save", action="store_true", help="create results/<experiment_id>/metadata.json")
    args = parser.parse_args()
    try:
        record = json.loads(args.file.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_keys)
        validate(record)
        text = json.dumps(record, ensure_ascii=False, allow_nan=False, indent=2)
        if args.save:
            folder = Path("results") / record["experiment_id"]
            folder.mkdir(parents=True)
            with (folder / "metadata.json").open("x", encoding="utf-8") as output:
                output.write(text + "\n")
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print("OK:", record["experiment_id"])


if __name__ == "__main__":
    main()
