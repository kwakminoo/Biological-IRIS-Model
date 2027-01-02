# Biological IRIS Model

**생물학적 신경 회로에서 아이디어를 얻어, 개인용 컴퓨터에서 학습하고 행동하는 IRIS 모델을 연구한다.**

현재 단계는 소규모 합성 과제를 이용한 뉴런 및 작업기억 실험이다. 이 저장소에는 실험 코드, 결과, 설계 논의와 원본 자료가 있다. 실제 초파리 커넥톰 적용, 한국어 학습, IRIS 앱 연결은 후속 과제다. 학습된 모델 가중치는 포함하지 않는다.

[연구 대화 8편](docs/conversation.ko.md) · [모델 설계와 다음 실험](docs/architecture.ko.md) · [자료 출처](docs/references.md) · [원본 아카이브](archives/)

## MK0.5.1 · 연구 인수와 개발 환경

기존 CPU 결과를 재현하고 별도 CUDA 환경에서 소규모 연산을 확인했다. 기존 IRIS 뉴런은 V1 후보다. 실제 커넥톰의 효과, 장기기억, 지속 학습 및 일반 개인용 컴퓨터에서의 실용성은 검증할 과제다. 다음 단계는 MK0.6 통합 평가 시스템이다.

- [현재 상태](CURRENT_STATUS.md) · [완료 보고](reports/mk0.5.1.md) · [변경 이력](CHANGELOG.md) · [로드맵](ROADMAP.md)
- [실험 인벤토리](docs/experiments/inventory.md) · [재현 결과와 한계](reports/reproducibility.md) · [연구 설계 결정](docs/decisions/mk0.5.1.md)
- [환경 설치 및 실행](docs/environment/windows.md) · [새 실험 기록](docs/experiments/metadata.md) · [개발 지침](AGENTS.md)

## MK0.5 · 더 오래 훈련하면 기억 문제가 해결될까?

[추가 대조 실험](experiments/04-gru-control/)에서 새 시드 8개로 기존 회로와 표준 GRU를 비교했다. 길이 10에서 IRIS 본체를 900단계 학습하면 질의 정답률이 **99.24%**까지 올랐다. 별도 읽기 기능이 꼭 필요하다고 결론 내릴 수 없다. 길이 64에서는 IRIS가 **39.23%**, GRU가 **82.85%**였다. 차이는 8개 시드 모두에서 같은 방향이었다. 긴 입력에서의 정보 보존이 다음 연구 과제다. 파라미터 수는 비슷하지만 실제 연산량과 실행 시간은 통제하지 않았다.

## 실험 03 · 어떤 데이터를 기억했는데도 답을 틀릴 수 있을까?

A와 B에 각각 4비트 값을 기록한 뒤 하나를 물었다. 길이 10의 입력에서 순환 모델은 두 값을 모두 정확히 출력한 경우에도 요청한 값을 **54.23%**만 맞혔다. 어떤 값을 꺼낼지 고르는 과정이 중요한 병목이었다.

| 실험 모델 | 길이 10 | 길이 18 | 비교할 때 주의할 점 |
| --- | ---: | ---: | --- |
| 입력 의존 갱신을 쓰는 순환 모델 | 53.88% | 50.44% | 두 레지스터와 최종 답을 함께 학습 |
| 본체 고정 후 읽기 계수 학습 | 96.04% | 83.39% | 파라미터 12개 추가, 450단계 추가 학습 |
| 미리 지정한 슬롯 두 개 | 100.00% | 99.94% | 입력 형식을 활용한 별도 모델 |

표는 모든 질의에서 요청한 4비트가 전부 맞은 비율의 8개 시드 평균이다. 위의 54.23%는 두 값이 모두 맞은 경우만 집계한 수치다. A/B가 명시된 과제이므로 자연어 회상이나 범용 장기기억에 대한 주장은 유보한다. [원본 결과 CSV](experiments/03-memory/results.csv)

## 실험 순서

| 단계 | 질문 | 기록 |
| --- | --- | --- |
| [01 · 뉴런 비교](experiments/01-neuron/) | 뉴런 내부 상태와 전달 폭을 바꾸면 회상과 XOR가 어떻게 달라지는가? | 13개 설정 × 3개 시드, 재실행 로그 |
| [02 · 예산 통제](experiments/02-budget/) | 뉴런 수와 내부 차원 중 어디에 연산을 쓸 것인가? | 629회 개별 결과, CSV, [HTML 보고서](experiments/02-budget/IRIS_budget_results.html) |
| [03 · 기억 진단](experiments/03-memory/) | 기록한 값이 사라졌는가, 다른 값을 골랐는가? | 3개 모델 × 8개 시드 × 시험 길이 2종 |
| [04 · GRU 대조](experiments/04-gru-control/) | 읽기 전용 추가 학습과 본체 추가 학습은 어떻게 다른가? | 본체 16개, 시드 8개 × 조건 6개 × 길이 3종, 평가 144행 |

02의 629회는 후보 탐색 189회, 확인 120회, 레지스터 과제 120회, 확장 80회, 갱신 방식 비교 120회를 합친 값이다. 01·03·04의 실행은 이 수에 들어가지 않는다. HTML 보고서는 내려받아 브라우저에서 열면 된다.

## 재현 방법

저장소 루트에서 `python -B verify.py`로 설치 전에도 보관 자료를 검사할 수 있다. 재학습은 [Windows 설치 안내](docs/environment/windows.md)에 따라 원본과 같은 Python 3.13.7, PyTorch 2.14.0+cpu, NumPy 2.3.4, pandas 3.0.2, SciPy 1.17.1 환경을 만든 뒤 실행한다.

```powershell
.venv-cpu/Scripts/python.exe -B verify.py
.venv-cpu/Scripts/python.exe -B experiments/04-gru-control/replay.py
.venv-cpu/Scripts/python.exe -B scripts/reproduce.py
.venv-cpu/Scripts/python.exe -B -m pytest -q
```

04는 03의 모듈을 읽어 CPU로 다시 학습하고 메모리에서 원본 144행과 비교한다. `scripts/reproduce.py`는 별도 임시 경로에서 01 전체, 02 확인 실험 한 건, 03 전체를 재현한다. pytest는 02의 629건을 재학습 없이 원본 JSON과 CSV의 모든 필드로 대조한다.

02와 03은 해당 폴더를 복사한 뒤 그 안에서 실행한다. 기존 결과 파일을 덮어쓸 수 있다. [02 실행 순서](experiments/02-budget/README.md)와 [03 실행 순서](experiments/03-memory/README.md)를 참고한다. 02의 개별 JSON은 코드가 이미 실행한 항목을 건너뛰는 데 쓰므로 처음부터 재학습할 경우 풀지 않는다.

## 데이터 보존

- [예산 실험 원본 ZIP](archives/IRIS_budget_experiment.zip) 및 [기억 진단 원본 ZIP](archives/IRIS_memory_pilot.zip)은 실험 당시 파일을 그대로 보존했다.
- [실행별 JSON 629개](archives/IRIS_budget_raw_runs.zip)는 원본 ZIP에 없던 기록을 별도로 묶은 파일이다. [후보 탐색 출력](experiments/02-budget/screen.txt)도 보존했다.
- [GRU 추가 대조 실험 원본 ZIP](archives/IRIS_MK1_control_901_908.zip)은 최초 파일명을 유지했다. 로드맵상 MK0.5에 해당한다.
- [검증 목록](SHA256SUMS)은 01~04의 실험 파일과 ZIP을 대상으로 한다. 검증 스크립트는 04의 요약과 대응 차이도 원자료에서 다시 계산한다. 검증에는 Python 표준 라이브러리만 필요하다.

연구 기록 기준일은 2027년 1월 2일이다.
