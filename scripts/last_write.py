"""Reproduce a query-blind last-write baseline on experiment 04's test splits."""
import argparse
import csv
import io
from pathlib import Path
from statistics import mean, stdev
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "last-write.csv"
SIZE = 4096
OFFSETS = {10: 40000, 18: 50000, 64: 60000}


def predict(x):
    """Keep only the payload of the most recent SET_A or SET_B in each stream."""
    payload = x[:, :, :4]
    commands = x[:, :, 4:].argmax(axis=2)
    writes = (commands == 3) | (commands == 4)
    if not writes.any(axis=1).all():
        raise ValueError("Every stream must contain a write")
    last = writes.shape[1] - 1 - writes[:, ::-1].argmax(axis=1)
    return payload[np.arange(len(x)), last] > 0


def generate(registers):
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(["seed", "T", "cases", "correct", "older_cases", "older_correct"])
    for seed in range(901, 909):
        for length, offset in OFFSETS.items():
            x, y = registers(SIZE, length, seed + offset)
            guess = predict(x.numpy())
            # Only scoring uses targets. y[8] flags B as the newest register.
            target = y.numpy().astype(bool)
            hit = (guess == target[:, 9:13]).all(axis=1)
            older = x[:, -1, 10].numpy().astype(bool) != target[:, 8]
            if not hit[~older].all():
                raise ValueError(f"Missed a latest-value query: {seed=}, {length=}")
            writer.writerow([seed, length, len(x), hit.sum(), older.sum(), hit[older].sum()])
    return output.getvalue()


def summarize(data):
    """Pair each baseline run with the two archived 900-step checkpoints."""
    with (ROOT / "experiments/04-gru-control/runs.csv").open(encoding="utf-8") as f:
        models = {(r["seed"], r["T"], r["model"]): r for r in csv.DictReader(f)}
    for length in OFFSETS:
        rows = [r for r in csv.DictReader(io.StringIO(data)) if int(r["T"]) == length]
        scores = {"last": [], "iris900": [], "gru900": []}
        for row in rows:
            size, older = int(row["cases"]), int(row["older_cases"])
            for name, values in scores.items():
                if name == "last":
                    hits, past = int(row["correct"]), int(row["older_correct"])
                else:
                    model = models[row["seed"], row["T"], name]
                    hits = round(float(model["exact"]) * size)
                    past = round(float(model["older"]) * older)
                values.append((hits, past / older, (hits - past) / (size - older)))
        for name, values in scores.items():
            hits, past, recent = zip(*values)
            total = len(hits) * SIZE
            print(f"T={length} {name}: {sum(hits)}/{total} ({sum(hits) / total:.2%}) "
                  f"sd={100 * stdev(hits) / SIZE:.2f}pp "
                  f"older={mean(past):.2%} newest={mean(recent):.2%}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", action="store_true", help="emit regenerated counts to stdout")
    args = parser.parse_args()
    # The archived generator changes torch settings. Load it only in this CLI.
    sys.path.insert(0, str(ROOT / "experiments" / "03-memory"))
    from gate import registers

    data = generate(registers)
    if args.csv:
        sys.stdout.write(data)
        return
    if data != REPORT.read_text(encoding="utf-8"):
        raise SystemExit("FAIL: regenerated counts differ from reports/last-write.csv")
    summarize(data)
    print("PASS: all 24 rows match reports/last-write.csv")


if __name__ == "__main__":
    main()
