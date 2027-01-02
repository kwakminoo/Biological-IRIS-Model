# Biological IRIS Model

[한국어](README.md) · [Current status](CURRENT_STATUS.md) · [Results](reports/reproducibility.md) · [Roadmap](ROADMAP.md) · [References](docs/references.md)

**Can an AI running on a personal computer learn from its user and complete everyday tasks with less time and energy?** We study how neuron dynamics, connectivity and memory selection affect this trade-off.

**MK0.5.1 · 2027-01-02.** We have tested small recurrent circuits on synthetic tasks. The next milestone is a shared evaluation system (MK0.6). FlyWire wiring, continual personalization, natural language and desktop integration remain planned. This repository does not ship a trained assistant.

## From desktop work to a memory test

A user edits document A and opens B. Later they ask for the document they edited. Did the assistant forget A, or did it remember both documents and select B? We test these failure modes separately using two registers holding four bits each.

The motivation comes from a separate local agent, Project-IRIS-Light. On a desktop with an RTX 5070 Ti (16GB), GPT-OSS 20B completed 6 of 10 tasks before stabilization and 7 of the same 10 afterwards. Total time rose from 296.38 to 462.02 seconds. One long task accounted for about 71% of the increase. Retrying a failed completion report could explain part of this cost. We therefore plan to compare with an agent whose retry logic and context management have already been improved.

[Observation methods and limits](docs/background.ko.md) · [Task aggregates](reports/iris-light-tasks.csv) · [Research questions](docs/problem-definition.ko.md)

## Circuit results

After 900 training steps on length-10 sequences (450 batches seen twice), exact match on a four-bit query averaged over eight paired seeds was as follows.

![IRIS V1 and GRU query accuracy at lengths 10, 18 and 64](reports/query-accuracy.svg)

| Circuit | Length 10 | Length 18 | Length 64 |
| --- | ---: | ---: | ---: |
| IRIS V1 candidate | 99.24% | 91.63% | 39.23% |
| GRU | 99.89% | 99.56% | 82.85% |

GRU led on all eight seeds at length 64. Both registers were correct in 16.62% of IRIS cases and 73.90% of GRU cases. Parameter counts were close (2,765 and 2,796), but compute and runtime were not matched. The interim V2 target of 65% at length 64 would close over half the gap and still trail GRU.

[Neuron comparison](experiments/01-neuron/) · [Budget controls](experiments/02-budget/) · [Memory diagnostics](experiments/03-memory/) · [GRU control](experiments/04-gru-control/) · [Per-seed data](experiments/04-gru-control/runs.csv)

## Experimental plan

We will compare real fly wiring with random and degree-preserving rewired graphs, holding the neuron update rule fixed. The proposed model retains task state and chooses actions. The app checks permissions, executes actions and returns observations. We will test memory updates, user corrections and deletion across sessions.

The **system target** is at least a 5 percentage point gain in full success, 20% lower mean task time and 20% less energy per successful task, with no increase in peak GPU or system memory. The comparator will be a freshly measured, optimized general IRIS agent. On the historical pilot of 20 tasks (15 full successes, 42.20 seconds on average), the first two thresholds would translate to 80% and 33.76 seconds. Energy was not measured. The longer-term design goals are 95% success, a 15-second mean, half the energy per success and at most 8GB VRAM on comparable work.

[Related work](docs/related-work.ko.md) · [Hypotheses](docs/hypotheses.ko.md) · [Architecture](docs/architecture.ko.md) · [Evaluation protocol](docs/evaluation.ko.md)

## Reproduction and citation

Run `python -B verify.py` from the repository root to check the archives and derived statistics with the Python standard library. After [Windows setup](docs/environment/windows.md), run the following commands in the CPU environment.

```powershell
.venv-cpu/Scripts/python.exe -B experiments/04-gru-control/replay.py
.venv-cpu/Scripts/python.exe -B scripts/reproduce.py
.venv-cpu/Scripts/python.exe -B -m pytest -q
```

The reproduction script covers experiments 01 and 03 and one representative setting of 02. Run original scripts from copies to avoid overwriting archived results. See the [change log](CHANGELOG.md), [maintainer](https://github.com/kwakminoo), [contribution history](https://github.com/kwakminoo/Biological-IRIS-Model/graphs/contributors) and [citation metadata](CITATION.cff). Cite the exact commit and experiment. No repository-wide license has been specified.
