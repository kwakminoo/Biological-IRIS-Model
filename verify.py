"""Check the archived experiment files using only the Python standard library."""
from pathlib import Path
import csv
import hashlib
import json
import zipfile

ROOT = Path(__file__).resolve().parent
EXP = ROOT / "experiments"
ARCH = ROOT / "archives"


def check(ok, label):
    if not ok:
        raise ValueError(f"Mismatch in {label}")


def main():
    lines = (ROOT / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    for line in lines:
        expected, name = line.split("  ", 1)
        check(hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected, name)

    for archive, folder in [("IRIS_budget_experiment.zip", "02-budget"),
                            ("IRIS_memory_pilot.zip", "03-memory")]:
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
    print(f"OK: {len(lines)} file hashes, both original ZIPs and {sum(counts.values())} trial records.")


if __name__ == "__main__":
    main()
