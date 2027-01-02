# 현재 연구 상태

2027-01-02 기준 MK0.1~MK0.5 연구 인수와 [MK0.5.1 환경 구축](reports/mk0.5.1.md)을 완료했다. 진행 중인 신규 실험은 없다. 다음 단계는 [MK0.6 통합 평가 시스템](ROADMAP.md)이며 착수 전이다.

## 연구 목표와 현재의 차이

[일반 IRIS의 예비 시험](docs/background.ko.md)은 별도 프로젝트에서 얻은 연구 동기다. [정량 목표](docs/evaluation.ko.md)와 [가설](docs/hypotheses.ko.md)을 문서화했다. V2, 커넥톰 대조, 앱의 성공당 에너지와 종합 개선 판정은 모두 **NOT RUN**이다. 새 모델 버전이나 신규 학습 성과는 없다.

## 확인한 범위

- 합성 입력에서 뉴런 비교, 예산 통제, 레지스터 쓰기·읽기 진단, 표준 GRU 대조를 구현했다. [예산 기록 629회](docs/experiments/inventory.md)와 GRU 대조의 본체 16개에서 나온 평가 144행을 구분한다.
- 900단계의 4비트 질의 평균은 길이 10·18·64에서 IRIS 99.24·91.63·39.23%, GRU 99.89·99.56·82.85%다. 같은 450개 배치를 두 번 학습했다. [긴 입력에서 두 값의 보존도 저하됐다](reports/reproducibility.md).
- IRIS Neuron V1은 후보이며 최종 채택하지 않았다. 기본 후보는 뉴런 4개에 이웃 4개다. 희소성이나 생물학적 구조의 우수성을 입증하지 않았다. 별도 슬롯 실험은 A/B용 위치 두 개를 미리 지정했다.
- 실제 FlyWire 커넥톰, 범용 장기기억과 지속 학습, 독립 언어·추론, 음성, 앱 통합은 미구현이다. 학습된 전체 모델 가중치도 없다.

## 검증 및 다음 작업

CPU에서 원본 무결성 검사와 01·03·04 재현, 02 대표 설정 재현이 통과했다. CUDA에서 FP32와 BF16 행렬곱, IRIS·GRU FP32 순전파 및 역전파가 통과했다. 기본 TF32의 GRU 수치 차이가 커서 검증 시 cuDNN RNN을 IEEE FP32로 설정했다. GPU 학습 성능은 미측정이다.

[환경 설치](docs/environment/windows.md) 후 저장소 루트에서 실행한다.

```powershell
.venv-cpu/Scripts/python.exe -B verify.py
.venv-cpu/Scripts/python.exe -B experiments/04-gru-control/replay.py
.venv-cpu/Scripts/python.exe -B scripts/reproduce.py
.venv-cpu/Scripts/python.exe -B -m pytest -q
.venv-gpu/Scripts/python.exe -B scripts/check_environment.py --cuda
```

MK0.6에서는 [설계 결정](docs/decisions/mk0.5.1.md)에 따라 새 평가 표본과 반복 노출을 구분하고 보존·선택 지표, 비용, 정밀도 규칙을 정한다. 기존 스크립트의 상대 경로와 import 부작용은 실행별 격리로 관리한다.
