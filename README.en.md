# Biological IRIS

Biological IRIS draws on biological information processing and the wiring of the fruit fly brain. Our goal is a standalone AI model that runs on a personal computer and learns from user feedback and preferences.

[한국어](README.md) · [Hypotheses](docs/hypotheses.ko.md) · [Related work](docs/related-work.ko.md) · [Architecture](docs/architecture.ko.md) · [Experiments](docs/experiments/inventory.md) · [Roadmap](ROADMAP.md)

## Problem

We ran the same 20 tasks twice with GPT-OSS 20B in the existing IRIS agent on a Ryzen 7 9700X PC with an RTX 5070 Ti (16 GB) and 48 GB of RAM. Each run included one attempt per task.

| Existing IRIS | Full success | Success within 30 s | Mean time | Model calls |
| --- | ---: | ---: | ---: | ---: |
| 2026-12-31 | 15/20 | 6/20 | 42.20 s | 135 |
| 2027-01-02 | 12/20 | 12/20 | 13.69 s | 96 |

In the second run, **token generation accounted for 81.7% of elapsed time**. Generating requests for tool search and descriptions alone took 68.46 seconds (25.0%). The cache served 81.5% of input tokens. Processing fresh input took 2.5% of the total time. The eight incomplete tasks accounted for 62% of generated tokens.

The agent sometimes left an empty file or failed to request approval after access was denied. Early failures count toward the mean. Runtime versions and task order differed between runs.

[Timing and failures](reports/wave19/README.ko.md) · [Earlier tasks and 124 model calls](docs/research-background.ko.md)

## Hypotheses

We will test whether a circuit can retain the task target and the last result, then select an action and target directly. This could reduce time spent generating repeated tool requests.

| ID | Mechanism | Expected effect |
| --- | --- | --- |
| H1 | Persistent state | Less repeated processing and lower latency |
| H2 | Fly connectivity | Fewer training examples to reach the same accuracy |
| H3 | Separate writing, retention and selection | Better retention and recall |
| H4 | Selective activation | Lower inference time and energy use |
| H5 | Plasticity and continual learning | Learn corrections while retaining prior knowledge |
| H6 | Action and target selection from task state | Fewer incorrect calls and less repeated generation |

## Related work

| Study | Focus | Application to IRIS |
| --- | --- | --- |
| [Dorkenwald et al., 2024](https://www.nature.com/articles/s41586-024-07558-y) | Adult fly brain reconstruction | Source of wiring data |
| [Lappalainen et al., 2024](https://doi.org/10.1038/s41586-024-07939-3) | Predicting activity in the fly visual system | Compare learning across wiring patterns |
| [Chatham et al., 2014](https://pubmed.ncbi.nlm.nih.gov/24559680/) | Input and output gating in working memory | Distinguish retention and selection errors |
| [RecurrentGemma, 2024](https://arxiv.org/abs/2404.07839) | Fixed-size recurrent state and local attention | Compare context processing costs |
| [Kumaran et al., 2016](https://pubmed.ncbi.nlm.nih.gov/27315762/) | Rapid learning of experiences and gradual acquisition of knowledge | Separate immediate updates from long-term learning |

[Rationale](docs/hypotheses.ko.md) · [Study design](docs/related-work.ko.md) · [References](docs/references.md)

## Targets

[H7 requires all four targets](docs/evaluation.ko.md) on the same PC and tasks. The baseline will be IRIS with optimized tool discovery, retries and caching.

| Metric | Target change |
| --- | ---: |
| Task success rate | At least +5 percentage points |
| Mean task time | At least 20% lower |
| Energy per successful task | At least 20% lower |
| Peak VRAM and RAM | No increase in either |

## Research stages

| Stage | Scope | Status |
| --- | --- | --- |
| **MK0** | **Design and test the basic neuron** | **In progress** |
| MK1 | Fly connectome and memory circuits | Planned |
| MK2 | Language, reasoning, planning and action selection | Planned |
| MK3 | Speech and desktop integration | Planned |
| MK4 | Network integration and runtime optimization | Planned |
| MK5 | Independent biologically inspired architectures | Planned |

The fly connectome maps connections between neurons. To run the network we also need a rule for how each neuron updates its internal state and computes outgoing signals.

MK0 tests that rule in small circuits. MK1 will hold the rule fixed and compare the original wiring with rewired networks that preserve each neuron's input and output counts. This isolates the effect of the wiring pattern.

### MK0 · Basic neuron

| Experiment | Focus | Status |
| --- | --- | --- |
| [01 · Neurons](experiments/01-neuron/) | State width and signal channels in recall and XOR | Complete |
| [02 · Budget](experiments/02-budget/) | Unit count and state size across 629 trials | Complete |
| [03 · Memory](experiments/03-memory/) | Retaining both values and selecting the requested one | Complete |
| [04 · GRU](experiments/04-gru-control/) | Additional training and longer test sequences | Complete |
| MK0.6 · Evaluation | Memory and simulated action selection accuracy, runtime and memory | Planned |
| MK0.7 · Neuron V2 | Effects of the update rule on retention and selection | Planned |
| MK0.8 · Scaling | Learning and resource use as neuron count increases | Planned |

[Full roadmap](ROADMAP.md)

## IRIS Neuron V1

V1 is a candidate neuron design from MK0. The working memory circuit has four units, each with a 16-dimensional state. An input-dependent gate controls how much of each channel to update.

![Input and recurrent paths in the V1 update](reports/iris-v1.svg)

Each unit receives four channels from each of the four units, including itself. Routing is randomized once and held fixed. The GRU control uses reset and update gates over a 23-dimensional hidden state. V1 uses an input-dependent update gate with no separate reset gate. These are engineering choices inspired by neural signaling. We have yet to test fly connectome wiring.

[Implementation](experiments/03-memory/gate.py) · [Equations and routing](docs/architecture.ko.md)

## Working memory

A multi-step task requires keeping track of an earlier target as new inputs arrive. We test retention and selection separately using two values, without language processing or tool calls.

Each sequence contains one or two writes to each of two registers, A and B, interleaved with distractors. The last input asks for the latest value of one register. All four bits must match.

IRIS V1 (2,765 parameters) and GRU (2,796) trained on two passes over the same 450 batches of length 10. Training steps were matched, but compute and runtime were not. A third, untrained rule recognizes writes and always returns the last written value, ignoring the requested register. All three used 4,096 cases per seed and length, with eight seeds.

![Exact match at lengths 10, 18 and 64. Last write scored 53.28%, 53.41%, 53.49%. IRIS V1 scored 99.24%, 91.63%, 39.23%. GRU scored 99.89%, 99.56%, 82.85%. Bars show one sample standard deviation across seeds.](reports/query-accuracy.svg)

At length 64, **V1 scored 39.23%, last write 53.49%, and GRU 82.85%**. The rule always gets the newest register right. On queries for the older register, V1 scored 18.74% versus 6.69% for the rule. V1 output both register values correctly in 16.62% of cases, compared with 73.90% for GRU. Selecting the requested register externally from V1’s two outputs raised accuracy by 1.55 percentage points to 40.78%. We will test retention and readout separately.

**V2 target** — At least **65%** exact match at length 64. This would close more than half the 43.62 percentage point gap between V1 and GRU.

[Comparison method](reports/last-write.ko.md) · [Rule counts](reports/last-write.csv)

[Summary](experiments/04-gru-control/summary.csv) · [Per-seed results](experiments/04-gru-control/runs.csv) · [Reproduction report](reports/reproducibility.md)

## Reproduction

Run `python -B verify.py` from the repository root to check the archived files and statistics with the standard library. After [Windows setup](docs/environment/windows.md), run the first command to check the last-write counts. The second retrains experiment 04 and checks all 144 rows.

```powershell
.venv-cpu/Scripts/python.exe -B scripts/last_write.py
.venv-cpu/Scripts/python.exe -B experiments/04-gru-control/replay.py
```

## Status

MK0.5.1 covers CPU reproduction and CUDA operation checks. MK0.6 will introduce a shared evaluation harness for working memory, simulated action selection, runtime and memory.

[Status](CURRENT_STATUS.md) · [Related work](docs/related-work.ko.md) · [References](docs/references.md) · [Citation](CITATION.cff)
