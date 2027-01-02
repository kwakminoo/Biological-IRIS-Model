# MK0.5.1 재현성 검증 보고서

2027-01-02 · Windows x64 · [기준 커밋](https://github.com/kwakminoo/Biological-IRIS-Model/commit/3cb99d5007cb5e537813ff1a0afa21d7e6a68ec5) · [실행 명령](../docs/environment/windows.md)

## 원자료와 통계

| 대상 | 비교 방법 | 판정 |
| --- | --- | --- |
| [검증 목록](../SHA256SUMS) | `python -B verify.py`로 SHA-256 47건, 원본 ZIP 3개의 25·7·5개 항목을 실험 파일과 대조 | PASS |
| 별도 ZIP 629개 JSON | 189+120+120+80+120개. [추가 검사](../tests/test_research.py)에서 그룹·이름·시드별로 CSV를 JSON 값의 형으로 변환해 26,917개 필드 비교 | PASS, 차이 0건 |
| 02 재집계 | 임시 폴더에 원본 JSON, 코드와 `cpu.csv`만 복사. `select_cases.py`, `summary.py`, `audit.py`, `view.py` 순으로 생성한 후보 JSON·CSV·HTML 바이트 비교 | PASS, 차이 0건 |
| 03 요약 | 48행에서 6개 조건 × 10개 지표의 시드 평균을 백분율 소수 셋째 자리까지 비교 | PASS, 60개 일치 |
| 04 통계 | 144개 키와 파라미터, 5개 지표의 요약 90행과 대응 차이 15행을 원자료에서 재계산. 원본 허용 오차 0.00000501, 승수는 정수 일치 | PASS |

후보 목록을 추가 대조할 때 `screen.txt`의 튜플과 JSON 배열을 직접 비교한 검사에서 형식 차이로 실패했다. 배열을 튜플로 읽어 순서와 값 15건을 모두 확인했다. 두 파일은 변경하지 않았다.

## CPU 재학습

기존 환경과 같은 Python 3.13.7, torch 2.14.0+cpu, NumPy 2.3.4, pandas 3.0.2, SciPy 1.17.1을 사용했다. [04 재현](../experiments/04-gru-control/replay.py)을 실험 폴더 사본에서 먼저 실행했다. [01~03 재현](../scripts/reproduce.py)은 기존 실행별 JSON이 없는 임시 경로에서 실행했다. 01은 CPU 스레드 2개, 나머지는 1개다. 정확도와 실행 시간을 분리해 시간은 판정에서 제외했다.

| 실험 | 원래 결과 | 재현 결과 | 차이 및 판정 |
| --- | --- | --- | --- |
| 01 · 시드 101~103 | A·B·C·BC·BCfull의 300단계 XOR 평균 67.89·56.23·99.57·60.79·99.69% | 67.89·56.23·99.57·60.79·99.69% | PASS, 13구성 × 3시드의 파라미터와 100·300단계 회상·XOR 모두 로그 표시값과 일치 |
| 02 · confirm, D16_M16_K4_B1, 시드 501 | `test_macro` 0.791229248046875 | 0.791229248046875 | PASS, `parallel_ms`를 뺀 46개 필드 차이 0 |
| 03 · 길이 10, gated·read_only·slots | 53.879·96.036·100.000% | 53.879·96.036·100.000% | PASS, 표시 차이 0%p |
| 03 · 길이 18, 같은 순서 | 50.436·83.392·99.936% | 50.436·83.392·99.936% | PASS, 두 길이 48행 전체 CSV 텍스트 일치 |
| 04 · 901~908, 전체 조건 | 16개 본체, 144개 평가 행 | 144개 고유 키, 720개 지표 | PASS, 원본 `replay.py` 절대 오차 한도 1e-7. 별도 `review.py` 재실행에서 최대 절대 차이 0 |

01의 비교 기준은 최초 실험을 보관하면서 재실행한 [로그](../experiments/01-neuron/reproduction.txt)다. 02의 나머지 628건 재훈련 및 CPU 시간 프로파일 재측정은 SKIPPED다. 03은 02와 시험 표본을 공유한다.

### 04 본체 900단계의 4비트 질의 일치율

| 길이 | 원본 IRIS | 재현 IRIS | 원본 GRU | 재현 GRU | 재현 차이 |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 10 | 99.24% | 99.24% | 99.89% | 99.89% | 양쪽 0%p |
| 18 | 91.63% | 91.63% | 99.56% | 99.56% | 양쪽 0%p |
| 64 | 39.23% | 39.23% | 82.85% | 82.85% | 양쪽 0%p |

차이는 반올림 전 [시드별 기록](../experiments/04-gru-control/runs.csv)을 기준으로 계산했다. 길이 64의 GRU와 IRIS 간 평균 차이는 43.62183%p다. [시드별 대응 차이](../experiments/04-gru-control/paired.csv)의 95% t 구간은 38.21716~49.02649%p다. 8개 시드 모두 GRU가 앞섰다. 같은 훈련 배치를 두 번 보았으며 연산량과 지연을 맞추지 않았다.

## GPU 연산

[진단 코드](../scripts/check_environment.py)는 원본을 바꾸지 않고 03과 04의 모델을 불러온다. CUDA 환경 한 프로세스에서 초기화한 같은 가중치와 입력을 CPU와 GPU에 순서대로 넣었다. 시드 901, `registers(8, 10, 20901)`, 각 출력 8×13, 사전 기준 `rtol=0, atol=1e-5`로 FP32 로짓을 비교했다. GPU에서 제곱 평균 손실을 역전파하고 모든 파라미터 기울기가 유한한지 확인했다.

| 검사 | 관찰 | 판정 |
| --- | --- | --- |
| GPU 텐서 및 할당 | 1024×1024 FP32 텐서 생성 전·중·해제 후 `memory_allocated` 0 → 4,194,304 → 0바이트 | PASS |
| FP32·네이티브 BF16 행렬곱과 역전파 | 각각 16×16의 1 행렬 X에 대해 X@X 각 값 16, 합의 X 기울기 각 값 32, 오차 0 | PASS |
| IRIS Gated FP32 | CPU 대비 최대 절대 차이 1.19209e-7 | PASS |
| GRU 기본 cuDNN RNN `tf32` | 최대 6.91414e-5, 104개 중 70개 기준 초과 | FAIL |
| GRU cuDNN RNN `ieee` | 최대 1.54972e-6, 동일 허용치 | PASS |

기본 설정의 실패를 재현하려면 GPU 환경에서 아래 명령을 쓴다. 일반 검증 명령은 해당 프로세스에서만 `torch.backends.cudnn.rnn.fp32_precision = "ieee"`를 지정한다. 원본 CPU 평가 오차 한도는 바꾸지 않았다.

```powershell
.venv-gpu/Scripts/python.exe -B -c "import torch; from scripts.check_environment import models; torch.backends.cudnn.rnn.fp32_precision='tf32'; models(True)"
```

모델 실행 뒤 캐시 정리 후에도 67,108,864바이트가 남았다. 별도 진단에서 모델 실행을 세 번 반복해도 동일했고 cuBLAS 작업 공간을 해제하면 0이었다. 이는 프로세스 내 PyTorch 할당량이다. 장치 전체 점유량이나 장시간 메모리 안정성은 평가하지 않았다. BF16은 행렬곱 순전파·역전파만 확인했다. GPU 전체 재학습과 속도 비교는 NOT RUN이다.

## 실패 감지

임시 사본의 손상된 ZIP에서 `verify.py`가 해시 오류를 보고했다. CPU 빌드에서 `--cuda` 요청은 예상대로 BLOCKED로 종료했다. pytest로 01의 점수 변경과 누락, 비정상 기울기, 잘못된 메타데이터 및 중복 저장 거부를 검사했다. [메타데이터 예시](../docs/experiments/metadata.md)의 지표는 보관된 04의 해당 행과 일치했다.
