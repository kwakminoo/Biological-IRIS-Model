# Biological IRIS

Biological IRIS draws on research into how the brain stores and retrieves information. We aim to build a model that runs on a personal computer and learns from user corrections and preferences. Can it complete multi-step tasks such as editing documents and managing files **faster and more accurately while rereading less of the history**?

[한국어](README.md) · [Hypotheses](docs/hypotheses.ko.md) · [Related work](docs/related-work.ko.md) · [Architecture](docs/architecture.ko.md) · [Experiments](docs/experiments/inventory.md) · [Roadmap](ROADMAP.md)

## What we observed on a local PC

During one test of the IRIS desktop agent, eight attempts to update the task status failed after the file had already been written. The task took 24 model calls and 175.27 seconds.

We measured model requests and agent tasks separately on the same PC with a Ryzen 7 9700X, an RTX 5070 Ti (16 GB) and about 48 GB of RAM.

| Sample | Observation |
| --- | --- |
| [124 Ollama calls](docs/research-background.ko.md) across GPT-OSS 20B, Qwen 3.5 9B and two Gemma 4 variants (12B and 26B) | Mean time to complete a response was 24.75 s. 23 calls (18.5%) took over 30 s. |
| [20 IRIS tasks](reports/iris-light-tasks.csv) with GPT-OSS 20B | 15 tasks (75%) passed all checks. Six (30%) passed within 30 s. |
| Mean cost per attempt across those 20 tasks | 42.20 s, 6.75 model calls and about 27,747 input tokens |

Requests and settings varied, and task times included retries. These logs cannot isolate the source of delay or establish how local models perform in general. Our [comparison baseline](docs/evaluation.ko.md) will first address status reporting, retries, caching and context management.

## Why study biological memory?

Suppose you edit document A and then open B. “The file I edited” refers to A, while “the last file I viewed” refers to B. Keeping only the latest event may lose A. Even with both files in memory, an agent can still choose the wrong one.

[A study of human working memory](https://pubmed.ncbi.nlm.nih.gov/24559680/) examined control over what enters memory and which stored information guides behavior. We hypothesize that **separating writing, retention and retrieval will help a model with limited state select the right target**. If the model retains the target and the changes accurately, later steps may need less of the tool history. Our memory tests represent the two documents as two values.

| Hypothesis | Comparison | Expected outcome |
| --- | --- | --- |
| H1 · Task state | Full history vs. incremental state updates | Less input processing and lower latency at the same accuracy |
| H2 · Connectivity | Fly wiring vs. rewiring that preserves each unit’s input and output counts | Fewer training examples to reach the same accuracy |
| H3 · Memory and selection | Current circuit vs. separate write, retain and read operations | Better retention and accuracy when the query changes |
| H4 · Selective activation | Full circuit vs. input-dependent subsets | Lower runtime and energy including routing costs |
| H5 · Personalization | Immediate updates, periodic retraining and their combination | Learn corrections while retaining prior preferences |

[Fixed-size recurrent state](https://arxiv.org/abs/2404.07839) is already used in other models. We compare against a standard GRU to test what the IRIS design adds. V1 currently tests retention and selection on synthetic inputs. Fly wiring and selective execution remain future work.

[Evidence and tests by hypothesis](docs/hypotheses.ko.md) · [Related work and controls](docs/related-work.ko.md)

## Targets

At length 64, V1 scored 39.23% exact match and GRU scored 82.85%. The first V2 target of **at least 65%** would close more than half that gap.

After app integration, we will compare standalone Biological IRIS with the optimized IRIS agent on the same tasks and PC. [H6 requires all four targets](docs/evaluation.ko.md). Speed and energy savings on real tasks remain unmeasured.

| Metric | Target change |
| --- | ---: |
| Task success rate | At least +5 percentage points |
| Mean task time | At least 20% lower |
| Energy per successful task | At least 20% lower |
| Peak VRAM and RAM | No increase in either |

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

## Reproduction

Run `python -B verify.py` from the repository root to check the archived files and statistics with the standard library. After [Windows setup](docs/environment/windows.md), run the first command to check the last-write counts. The second retrains experiment 04 and checks all 144 rows.

```powershell
.venv-cpu/Scripts/python.exe -B scripts/last_write.py
.venv-cpu/Scripts/python.exe -B experiments/04-gru-control/replay.py
```

## Status

MK0.5.1 covers CPU reproduction and CUDA operation checks. MK0.6 will introduce a shared evaluation harness for accuracy, runtime and memory.

[Status](CURRENT_STATUS.md) · [Related work](docs/related-work.ko.md) · [References](docs/references.md) · [Citation](CITATION.cff)
