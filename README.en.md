# Biological IRIS

We study how a neural network can retain and update information on a personal computer. Our long-term goal is a local assistant that learns from user feedback.

[한국어](README.md) · [Architecture](docs/architecture.ko.md) · [Experiments](docs/experiments/inventory.md) · [Roadmap](ROADMAP.md)

## Background

While developing the IRIS desktop agent, we saw it repeatedly process the same history after writing a file because it failed to report completion. In a [20-task pilot](docs/research-background.ko.md) on an RTX 5070 Ti (16GB), the agent running GPT-OSS 20B completed 15 tasks and averaged 42.2 seconds per attempt.

We can fix retry errors in the app. To reduce repeated context processing, we are separately studying how a recurrent circuit retains two values and selects the one requested.

## IRIS Neuron V1

The working memory circuit has four units, each with a 16-dimensional state. An input-dependent gate controls how much of each channel to update.

![Input and recurrent paths in the V1 update](reports/iris-v1.svg)

Each unit receives four channels from each of the four units, including itself. Routing is randomized once and held fixed. The GRU control uses reset and update gates over a 23-dimensional hidden state. V1 uses an input-dependent update gate with no separate reset gate. These are engineering choices inspired by neural signaling. We have yet to test fly connectome wiring.

[Implementation](experiments/03-memory/gate.py) · [Equations and routing](docs/architecture.ko.md)

## Working memory

Each sequence contains one or two writes to each of two registers, A and B, interleaved with distractors. The last input asks for the latest value of one register. All four bits must match.

IRIS V1 (2,765 parameters) and GRU (2,796) trained on two passes over the same 450 batches of length 10. Training steps were matched, but compute and runtime were not. A third, untrained rule recognizes writes and always returns the last written value, ignoring the requested register. All three used 4,096 cases per seed and length, with eight seeds.

![Exact match at lengths 10, 18 and 64. Last write scored 53.28%, 53.41%, 53.49%. IRIS V1 scored 99.24%, 91.63%, 39.23%. GRU scored 99.89%, 99.56%, 82.85%. Bars show one sample standard deviation across seeds.](reports/query-accuracy.svg)

At length 64, **V1 scored 39.23%, last write 53.49%, and GRU 82.85%**. The rule always gets the newest register right. On queries for the older register, V1 scored 18.74% versus 6.69% for the rule. V1 output both register values correctly in 16.62% of cases, compared with 73.90% for GRU. We will vary delay and distractor count separately to investigate retention and selection errors.

[Comparison method](reports/last-write.ko.md) · [Rule counts](reports/last-write.csv)

| Experiment | Focus |
| --- | --- |
| [01 · Neurons](experiments/01-neuron/) | State width and signal channels in recall and XOR |
| [02 · Budget](experiments/02-budget/) | Unit count versus state size across 629 trials |
| [03 · Memory](experiments/03-memory/) | Retaining both values and selecting the requested one |
| [04 · GRU](experiments/04-gru-control/) | Additional training and longer test sequences |

[Summary](experiments/04-gru-control/summary.csv) · [Per-seed results](experiments/04-gru-control/runs.csv) · [Reproduction report](reports/reproducibility.md)

## Targets

The interim V2 target is 65% exact match at length 64. This would close over half the gap between V1 and GRU.

After app integration, we plan to compare against an optimized IRIS agent on the same PC. These are [evaluation targets](docs/evaluation.ko.md).

| Metric | Target change |
| --- | ---: |
| Task success rate | At least +5 percentage points |
| Mean task time | At least 20% lower |
| Energy per successful task | At least 20% lower |
| Peak VRAM and RAM | No increase in either |

## Reproduction

Run `python -B verify.py` from the repository root to check the archived files and statistics with the standard library. After [Windows setup](docs/environment/windows.md), run the first command to check the last-write counts. The second retrains experiment 04 and checks all 144 rows.

```powershell
.venv-cpu/Scripts/python.exe -B scripts/last_write.py
.venv-cpu/Scripts/python.exe -B experiments/04-gru-control/replay.py
```

## Status

MK0.5.1 covers CPU reproduction and CUDA operation checks. MK0.6 will introduce a shared evaluation harness for accuracy, runtime and memory.

[Status](CURRENT_STATUS.md) · [Related work](docs/related-work.ko.md) · [References](docs/references.md) · [Citation](CITATION.cff)
