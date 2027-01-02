"""Replay the archived CPU comparison and check scores without overwriting data."""
import contextlib
import csv
import io
import math
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent


def indexed(stream):
    rows = list(csv.DictReader(stream))
    index = {(row["seed"], row["model"], row["T"]): row for row in rows}
    if len(index) != 144 or len(rows) != len(index):
        raise ValueError("Expected 144 unique (seed, model, T) rows")
    return index


def main():
    sys.path.insert(0, str(HERE.parent / "03-memory"))
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        runpy.run_path(str(HERE / "review.py"), run_name="__main__")
    with (HERE / "runs.csv").open(encoding="utf-8", newline="") as reference:
        expected = indexed(reference)
    actual = indexed(io.StringIO(output.getvalue()))
    if expected.keys() != actual.keys():
        raise ValueError("Different seed, model or length")
    errors = []
    for key, row in expected.items():
        for field, value in row.items():
            if value == actual[key][field]:
                continue
            if field == "params" or not math.isclose(
                float(value), float(actual[key][field]), rel_tol=0, abs_tol=1e-7
            ):
                errors.append((key, field, value, actual[key][field]))
    if errors:
        raise ValueError(f"{len(errors)} mismatches (expected, actual): {errors[:5]}")
    print(f"OK: all {len(expected)} rows match the archived run within 1e-7.")


if __name__ == "__main__":
    main()
