# Biological IRIS

We study how a neural network can retain and update information on a personal computer. Our long-term goal is a local assistant that learns from user feedback.

[한국어](README.md) · [Architecture](docs/architecture.ko.md) · [Experiments](docs/experiments/inventory.md) · [Roadmap](ROADMAP.md)

## Background

While developing the IRIS desktop agent, we saw it repeatedly process the same history after writing a file because it failed to report completion. In a [20-task pilot](docs/research-background.ko.md) on an RTX 5070 Ti (16GB), the agent running GPT-OSS 20B completed 15 tasks and averaged 42.2 seconds per attempt.

Our first experiments isolate one part of that problem: how long a small recurrent network can retain two values and retrieve the one requested.

## IRIS Neuron V1

The working memory circuit has four units, each with a 16-dimensional state. An input-dependent gate controls how much of each channel to update.

![Input and recurrent paths in the V1 update](reports/iris-v1.svg)

Each unit receives signals from all four units, including itself. The experiment randomizes channel assignments. We have yet to test wiring derived from the fly connectome.

[Implementation](experiments/03-memory/gate.py) · [Equations and routing](docs/architecture.ko.md)

## Working memory

Each sequence contains one or two writes to each of two registers, A and B, interleaved with distractors. The last input asks for the latest value of one register. All four bits must match.

We trained IRIS V1 (2,765 parameters) and GRU (2,796 parameters) for 900 steps on sequences of length 10 and tested them at lengths 10, 18 and 64. The chart shows means and standard deviations across eight seeds.

![Exact match at lengths 10, 18 and 64. IRIS V1 scored 99.24%, 91.63%, 39.23%. GRU scored 99.89%, 99.56%, 82.85%.](reports/query-accuracy.svg)

Both models exceeded 99% at length 10. At length 64, **IRIS V1 scored 39.23% and GRU scored 82.85%**. Both registers were correct in 16.62% and 73.90% of cases, respectively. We plan to vary the delay since the last write separately from the number of distractors.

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

Run `python -B verify.py` from the repository root to check the archived files and statistics with the standard library. After [Windows setup](docs/environment/windows.md), retrain experiment 04 and compare all 144 rows with the original results.

```powershell
.venv-cpu/Scripts/python.exe -B experiments/04-gru-control/replay.py
```

## Status

MK0.5.1 covers CPU reproduction and CUDA operation checks. MK0.6 will introduce a shared evaluation harness for accuracy, runtime and memory.

[Status](CURRENT_STATUS.md) · [Related work](docs/related-work.ko.md) · [References](docs/references.md) · [Citation](CITATION.cff)
