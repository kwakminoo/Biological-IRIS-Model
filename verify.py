"""Check the archived experiment files using only the Python standard library."""
from pathlib import Path
import csv
import hashlib
import json
from itertools import product
from statistics import mean, stdev
import zipfile

ROOT = Path(__file__).resolve().parent
EXP = ROOT / "experiments"
ARCH = ROOT / "archives"


def check(ok, label):
    if not ok:
        raise ValueError(f"Mismatch in {label}")


def verify_control():
    folder = EXP / "04-gru-control"

    def read_csv(filename):
        with (folder / filename).open(encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f))

    seeds = range(901, 909)
    lengths = (10, 18, 64)
    params = {"iris450": 2765, "iris900": 2765, "irisRead": 2777,
              "gru450": 2796, "gru900": 2796, "gruRead": 2808}
    metrics = ("exact", "external_route", "both", "flip_pair_diff", "older")
    runs = read_csv("runs.csv")
    scores = {}
    for row in runs:
        model, length, seed = row["model"], int(row["T"]), int(row["seed"])
        key = (model, length, seed)
        check(key not in scores and int(row["params"]) == params[model], key)
        scores[key] = {m: float(row[m]) * 100 for m in metrics}
        check(all(0 <= v <= 100 for v in scores[key].values()), key)
    check(set(scores) == set(product(params, lengths, seeds)), "control trial matrix")

    def values(model, length, metric="exact"):
        return [scores[model, length, seed][metric] for seed in seeds]

    # Both archived tables use five decimal places in percent or percentage points.
    def compare(row, fields, expected):
        for field, target in zip(fields, expected, strict=True):
            check(abs(float(row[field]) - target) <= 0.00000501, (field, row))

    pending = set(product(params, lengths, metrics))
    for row in read_csv("summary.csv"):
        key = (row["model"], int(row["T"]), row["metric"])
        pending.remove(key)
        v = values(*key)
        compare(row, ("mean_pct", "sd_pp", "min_pct", "max_pct"),
                (mean(v), stdev(v), min(v), max(v)))
    check(not pending, "incomplete control summary")

    pairs = [("gru900", "iris900"), ("iris900", "irisRead"), ("gru450", "iris450"),
             ("irisRead", "iris450"), ("gruRead", "irisRead")]
    pending = set(product(pairs, lengths))
    for row in read_csv("paired.csv"):
        a, b, length = row["left"], row["right"], int(row["T"])
        pending.remove(((a, b), length))
        d = [x - y for x, y in zip(values(a, length), values(b, length))]
        half_width = 2.364624251 * stdev(d) / len(d) ** 0.5  # 95% t, 7 df
        compare(row, ("mean_delta_pp", "lo95_pp", "hi95_pp"),
                (mean(d), mean(d) - half_width, mean(d) + half_width))
        check(int(row["wins"]) == sum(x > 0 for x in d), row)
    check(not pending, "incomplete paired comparisons")
    return len(runs)


def main():
    lines = (ROOT / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    for line in lines:
        expected, name = line.split("  ", 1)
        check(hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected, name)

    for archive, folder in [("IRIS_budget_experiment.zip", "02-budget"),
                            ("IRIS_memory_pilot.zip", "03-memory"),
                            ("IRIS_MK1_control_901_908.zip", "04-gru-control")]:
        with zipfile.ZipFile(ARCH / archive) as z:
            for member in z.namelist():
                check(z.read(member) == (EXP / folder / member).read_bytes(), member)

    counts = {"screen": 189, "confirm": 120, "commands": 120, "scale": 80, "gate": 120}
    with zipfile.ZipFile(ARCH / "IRIS_budget_raw_runs.zip") as z:
        check(len(z.namelist()) == len(set(z.namelist())) == sum(counts.values()), "JSON count")
        raw = {}
        for item in z.namelist():
            row = json.loads(z.read(item))
            folder = item.split("/")[0]
            group = row["stage"] if folder == "runs" else folder
            key = (group, row["name"], int(row["seed"]))
            check(key not in raw, key)
            raw[key] = row
    for group, count in counts.items():
        with (EXP / "02-budget" / (group + "_runs.csv")).open(encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
        check(len(rows) == count, group)
        for row in rows:
            key = (group, row["name"], int(row["seed"]))
            record = raw.pop(key)
            for field in ("v450_macro", "test_macro", "test_command_exact"):
                if field in record and row.get(field):
                    check(abs(float(record[field]) - float(row[field])) < 1e-10, (key, field))
    check(not raw, "unmatched JSON records")
    n = verify_control()
    print(f"OK: {len(lines)} file hashes, 3 original ZIPs, {sum(counts.values())} budget trials, "
          f"{n} control rows and both control statistics tables.")


if __name__ == "__main__":
    main()
