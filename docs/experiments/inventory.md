# MK0.1~MK0.5 실험 인벤토리

인수 기준은 `3cb99d5007cb5e537813ff1a0afa21d7e6a68ec5`다. MK0.1의 [연구 대화](../conversation.ko.md), [설계 메모](../architecture.ko.md), [참고 문헌](../references.md)은 연구 배경과 가설을 담고 있다. 이후 네 실험은 합성 입력만 사용했다. 실제 FlyWire 배선과 학습된 전체 모델 가중치는 포함하지 않는다.

## 원본과 집계 단위

[SHA256SUMS](../../SHA256SUMS)의 47개 파일은 실험 폴더 43개 파일과 [아카이브](../../archives/) 4개다. 루트에서 `python -B verify.py`를 실행하면 해시, 원본 ZIP 3개의 내부 파일과 실험 폴더의 일치 여부, 별도 예산 JSON 묶음과 CSV의 대응, GRU 통계표를 검사한다.

| 단계 | 기록 | 원본 ZIP과 보완 자료 |
| --- | --- | --- |
| [MK0.2 뉴런](../../experiments/01-neuron/) | 13개 구성 × 시드 101~103, 39건 | 최초 개별 로그 미보존. [reproduction.txt](../../experiments/01-neuron/reproduction.txt)는 보관 당시 재실행 출력 |
| [MK0.3 예산](../../experiments/02-budget/) | 5개 그룹 합계 629회 | `IRIS_budget_experiment.zip` 25개 파일. 별도 `IRIS_budget_raw_runs.zip` 629개 JSON과 `screen.txt` |
| [MK0.4 기억](../../experiments/03-memory/) | 3개 조건 × 시드 501~508 × 길이 10·18, 48행 | `IRIS_memory_pilot.zip` 7개 파일. `experiment.py`, `gate.py`, `gate_runs.csv`는 02와 동일 |
| [MK0.5 GRU](../../experiments/04-gru-control/) | 본체 16개, 6개 조건 × 시드 901~908 × 길이 10·18·64, 144행 | `IRIS_MK1_control_901_908.zip` 5개 파일. MK1은 원본 파일명에 남은 표기. 저장소에 `README.md`와 `replay.py` 추가 |

## 측정값의 의미

**01** · [IRIS_neuron_pilot.py](../../experiments/01-neuron/IRIS_neuron_pilot.py)는 밀집 연결에서 8개 입력 후 회상과 XOR의 비트별 정확도를 측정한다. 300단계 XOR 평균은 A 67.89%, B 56.23%, C 99.57%, BC 60.79%, BCfull 99.69%다. 구성별 예산이 다르다. `rankK`는 채널을 평균한 뒤 다시 펼친다. 로그 끝의 희소 그래프 비용은 계산값이다.

**02** · [실험 코드](../../experiments/02-budget/experiment.py)는 상태 수 H=N×D를 고정하고 뉴런 수 N, 내부 차원 D, 송신 채널 M, 이웃 수 K, 분기 수 B를 바꾼다. 길이 10에서 H=64는 파라미터 2,765개와 주요 순전파 MAC 18,752회, H=128은 5,517개와 37,504회다. 이 계산에서 비선형 연산, 메모리 이동 및 역전파는 제외했다.

| 그룹과 코드 | 구성 수와 시드 범위 | 대응 파일 |
| --- | --- | --- |
| 혼합 과제 선별 `experiment.py` | 63개, 101~103 | `screen_runs.csv` 189행, `screen_means.csv` |
| 혼합 과제 확인 `experiment.py confirm` | 15개, 501~508 | `confirm_runs.csv` 120행, `results.csv` |
| 레지스터 고정 갱신 `commands.py` | 15개, 501~508 | `commands_runs.csv` 120행, `baseline.csv`는 최근 쓰기 기준 |
| 혼합 과제 H=128 `scale.py` | 10개, 601~608 | `scale_runs.csv` 80행, `scale_means.csv` |
| 레지스터 입력 의존 갱신 `gate.py` | 15개, 501~508 | `gate_runs.csv` 120행, `gate_means.csv`, `gate_diff.csv` |

인수 시 `screen.txt` 마지막 줄과 `selected.json`의 15개 선정을 대조했다. JSON의 그룹은 `runs/` 아래에서만 `stage`를 쓰고 나머지는 폴더 이름을 쓴다. 그룹·구성명·시드를 키로 629개 JSON의 모든 필드를 CSV와 대조한 결과 26,917개가 일치했다. 기존 `verify.py`는 이 중 키와 주요 지표 최대 3개를 대조한다.

혼합 점수 `macro`는 4개 과제 정확도의 평균이다. D16_M16_K2_B1과 스칼라 대조군의 차이는 H=64에서 +2.04%p, H=128에서 +0.06%p다. H가 바뀌면 연결 밀도도 바뀐다. [대응 비교](../../experiments/02-budget/paired.csv) 140행과 별도로 `profile_cpu.py`가 기록한 `cpu.csv` 75행은 15개 구성의 5회 반복 측정이다. `saved_KiB`는 역전파용 저장량이며 최대 메모리 사용량을 나타내지 않는다.

**03** · [memory_check.py](../../experiments/03-memory/memory_check.py)는 02의 레지스터 시험 표본을 재사용한다. [48행](../../experiments/03-memory/memory_check.csv)의 지표별 시드 평균을 백분율 소수 셋째 자리로 반올림하면 [요약](../../experiments/03-memory/results.csv) 6행의 60개 값과 일치한다. 길이 10에서 `gated`의 전체 질의 4비트 일치율은 53.879%, A와 B를 모두 맞힌 경우의 조건부 일치율은 54.233%다. `read_only`는 같은 훈련 표본으로 450단계를 더 학습했다. `slots`는 두 위치와 값 형식을 지정한 별도 모델이다.

**04** · [review.py](../../experiments/04-gru-control/review.py)는 03과 다른 시드로 길이별 4,096개 시험 표본을 생성해 여섯 조건이 공유한다. 900단계는 같은 450개 배치를 순서대로 두 번 사용한다. Read는 450단계 본체를 고정하고 파라미터 12개만 추가 학습한다. [실험 설명](../../experiments/04-gru-control/README.ko.md)의 기울기 노름 제한 1은 본체의 `step`에 적용된다. `train_read`에는 이 제한이 없다.

| 본체 900단계 | 파라미터 | 길이 10 | 길이 18 | 길이 64 |
| --- | ---: | ---: | ---: | ---: |
| IRIS V1 후보 D16_M16_K4_B1 | 2,765 | 99.24% | 91.63% | 39.23% |
| GRU 은닉 크기 23 | 2,796 | 99.89% | 99.56% | 82.85% |

[요약 90행](../../experiments/04-gru-control/summary.csv)의 `exact` 평균은 인수 수치와 일치한다. [대응 비교 15행](../../experiments/04-gru-control/paired.csv)에서 길이 64의 GRU 우위는 8개 시드 모두에 나타났다. 평균 차이는 43.62%p이며 다중비교 보정 전 95% t 구간은 38.22~49.03%p다. A/B 표지는 명시적이고 길이가 늘어도 각 대상의 쓰기는 1~2회다. IRIS 후보는 N=4, K=4로 자기 연결을 포함한 뉴런 쌍 밀도가 100%다. 희소 연결의 효과와 동일 실행 비용에서의 우열은 미검증이다.

## 경로와 실행 부작용

- 01은 import만으로 학습을 시작한다. 02의 `commands.py`와 `gate.py`는 import 시 `experiment`의 데이터 생성 함수와 출력 경로 등을 바꾼다. 각 실험은 별도 프로세스에서 실행한다.
- 02는 현재 디렉터리에서 `selected.json`을 찾고 같은 이름의 실행 JSON이 있으면 학습을 건너뛴다. 사본에서만 [원래 순서](../../experiments/02-budget/README.md)를 따른다. `select_cases.py`, `summary.py`, `audit.py` 등은 결과를 다시 쓴다. `view.py`는 import 때도 [HTML](../../experiments/02-budget/IRIS_budget_results.html)을 쓴다. 표는 CSV를 읽지만 머리말과 기준 수치는 코드에 고정돼 있다.
- 03은 현재 디렉터리의 `gate_runs.csv`를 읽고 `memory_check.csv`를 다시 쓴다. 04의 `review.py`가 참조하는 `memory_check`는 03에 있다. 두 폴더를 나란히 두고 [replay.py](../../experiments/04-gru-control/replay.py)를 실행하면 모듈 경로를 설정하고 표준 출력을 메모리에서 비교한다.
