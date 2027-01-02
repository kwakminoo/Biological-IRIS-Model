# Biological IRIS

생물학적 신경계의 정보 처리 방식을 참고해 개인용 PC에서 학습하고 작동하는 AI 모델을 개발하고 있습니다.

[English](README.en.md) · [모델 구조](docs/architecture.ko.md) · [실험 기록](docs/experiments/inventory.md) · [로드맵](ROADMAP.md)

## 연구 배경

개인용 AI 에이전트 IRIS를 개발하면서 GPT-OSS, Qwen, Gemma를 로컬에서 사용해 봤습니다. 한 번은 파일을 다 쓴 뒤에도 완료 보고에 실패해 작업 관리 도구를 여덟 번이나 호출했습니다.

기존 IRIS에 GPT-OSS 20B를 연결해 RTX 5070 Ti 16GB에서 [작업 20건](docs/research-background.ko.md)을 테스트했습니다. 15건을 완료했고, 한 건에 평균 42.2초가 걸렸습니다.

작업 기록을 매번 다시 읽는 비용을 줄이기 위해, 모델이 필요한 정보를 얼마나 오래 기억할 수 있는지부터 살펴봤습니다. 장기적으로는 사용자의 정정과 선호를 기억하고 문서 작성, 파일 관리 같은 일을 돕는 개인 AI를 목표로 합니다.

## IRIS Neuron V1

작업기억 실험에는 뉴런 4개를 사용했습니다. 각 뉴런은 16차원 상태를 유지합니다. 새 입력이 들어오면 이전 상태를 얼마나 남기고 새 값으로 얼마나 바꿀지 채널별로 계산합니다.

![IRIS V1의 입력과 이전 상태가 다음 상태로 갱신되는 과정](reports/iris-v1.svg)

각 뉴런은 자기 자신을 포함한 네 뉴런에서 신호를 받습니다. 전달할 채널은 학습 전에 무작위로 배정합니다. 초파리의 실제 신경 연결 지도는 아직 적용하지 않았습니다.

[뉴런 구현](experiments/03-memory/gate.py) · [상태 갱신 수식과 연결 방식](docs/architecture.ko.md)

## 작업기억 실험

A와 B에 각각 4비트 값을 한두 번씩 기록하고, 중간에 관련 없는 입력을 섞었습니다. 마지막에 A 또는 B를 지정하면 해당 위치에 가장 최근에 쓴 값을 네 비트 모두 맞혀야 합니다.

IRIS V1(파라미터 2,765개)과 GRU(2,796개)를 길이 10인 입력으로 900단계 학습한 뒤, 길이 10·18·64에서 테스트했습니다. 아래 그래프는 각 모델을 8개 시드로 학습한 결과입니다.

![4비트 정답률의 시드별 평균과 표준편차. 입력 길이 10, 18, 64 순으로 IRIS V1은 99.24%, 91.63%, 39.23%, GRU는 99.89%, 99.56%, 82.85%](reports/query-accuracy.svg)

길이 10에서는 두 모델 모두 99% 이상 맞혔습니다. 길이 64에서는 **IRIS V1이 39.23%, GRU가 82.85%**를 기록했습니다. 두 값을 모두 기억한 비율도 각각 16.62%, 73.90%였습니다. 다음 실험에서는 마지막으로 값을 쓴 뒤 지난 시간과 방해 입력의 수를 나눠서 비교할 예정입니다.

| 실험 | 내용 |
| --- | --- |
| [01 · 뉴런 구조](experiments/01-neuron/) | 내부 상태 차원과 신호 전달 폭에 따른 회상·XOR 정확도 |
| [02 · 연산 예산](experiments/02-budget/) | 같은 연산 예산에서 뉴런 수와 내부 차원을 바꾼 629회 실험 |
| [03 · 기억과 선택](experiments/03-memory/) | 두 값을 기억하고도 요청한 값을 잘못 고르는 경우 분석 |
| [04 · GRU 비교](experiments/04-gru-control/README.ko.md) | 추가 학습과 입력 길이에 따른 정확도 변화 |

[실험별 통계](experiments/04-gru-control/summary.csv) · [시드별 결과](experiments/04-gru-control/runs.csv) · [재현 보고서](reports/reproducibility.md)

## 연구 목표

V2의 첫 목표는 길이 64에서 정답률을 65% 이상으로 높이는 것입니다. V1과 GRU의 격차를 절반 이상 줄이는 기준입니다.

앱 연동 후에는 같은 PC에서 최적화한 일반 IRIS와 비교할 예정입니다. 아래 수치는 [시스템 평가 목표](docs/evaluation.ko.md)입니다.

| 지표 | 일반 IRIS 대비 목표 |
| --- | ---: |
| 작업 성공률 | 5%p 이상 향상 |
| 평균 작업 시간 | 20% 이상 단축 |
| 성공한 작업 1건당 에너지 소비량 | 20% 이상 절감 |
| 최대 VRAM 및 RAM 사용량 | 각각 기존 수준 이하 |

## 실험 재현

저장소 루트에서 `python -B verify.py`를 실행하면 Python 표준 라이브러리만으로 원본 파일과 통계표를 확인할 수 있습니다.

[Windows 환경 설정](docs/environment/windows.md)을 마친 뒤 다음 명령으로 실험 04를 다시 학습하고 원본 144행과 비교할 수 있습니다.

```powershell
.venv-cpu/Scripts/python.exe -B experiments/04-gru-control/replay.py
```

## 개발 현황

**MK0.5.1**에서 CPU 재현과 CUDA 연산 검사를 마쳤습니다. 다음 단계인 **MK0.6**에서는 정확도와 실행 시간, 메모리 사용량을 같은 조건에서 측정할 평가 도구를 만들 예정입니다.

[현재 상태](CURRENT_STATUS.md) · [선행연구](docs/related-work.ko.md) · [참고문헌](docs/references.md) · [인용 정보](CITATION.cff)
