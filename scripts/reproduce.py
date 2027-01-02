"""Replay 01, one 02 confirmation and 03 in fresh directories, excluding timers."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / "experiments"


def neuron_scores(log):
    rows = [line.rsplit(",", 1)[0] for line in log.splitlines()
            if line.startswith(("101 ", "102 ", "103 "))]
    if len(rows) != 39:
        raise ValueError(f"Expected 39 neuron trials, found {len(rows)}")
    return rows


def compare(label, expected, actual):
    if expected != actual:
        raise ValueError(f"FAIL {label}: archived and replayed values differ")
    print(f"PASS {label}", flush=True)


def main():
    python = [sys.executable, "-B"]
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        pilot = EXP / "01-neuron"
        log = subprocess.check_output(python + [pilot / "IRIS_neuron_pilot.py"],
                                      cwd=work, text=True)
        compare("01 39 trials, parameters and four scores",
                neuron_scores((pilot / "reproduction.txt").read_text()), neuron_scores(log))

        for folder in ("02-budget", "03-memory"):
            target = work / folder
            target.mkdir()
            for source in (EXP / folder).glob("*.py"):
                shutil.copyfile(source, target / source.name)

        budget = work / "02-budget"
        (budget / "runs").mkdir()
        subprocess.run(python + ["-c", "import experiment as e; e.train(((16,16,4,1),501,'confirm'))"],
                       cwd=budget, check=True)
        name = "runs/confirm_D16_M16_K4_B1_501.json"
        with ZipFile(ROOT / "archives/IRIS_budget_raw_runs.zip") as archive:
            expected = json.loads(archive.read(name))
        actual = json.loads((budget / name).read_text())
        for record in (expected, actual):
            del record["parallel_ms"]
        compare(f"02 {name} test_macro={actual['test_macro']}", expected, actual)

        memory = work / "03-memory"
        shutil.copyfile(EXP / "03-memory/gate_runs.csv", memory / "gate_runs.csv")
        subprocess.run(python + ["memory_check.py"], cwd=memory, check=True)
        compare("03 all probes and seeds", (EXP / "03-memory/memory_check.csv").read_text(),
                (memory / "memory_check.csv").read_text())


if __name__ == "__main__":
    main()
