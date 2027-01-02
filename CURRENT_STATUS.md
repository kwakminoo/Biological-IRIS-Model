# 연구 현황

**MK0.5.1 · 2027-01-02** | [변경 이력](CHANGELOG.md) · [로드맵](ROADMAP.md)

## 완료한 작업

- 뉴런 구조와 연산 예산을 비교하고 작업기억 실험에서 GRU를 대조군으로 사용했습니다. [실험 목록](docs/experiments/inventory.md)
- 길이 64에서 IRIS V1 후보는 39.23%, GRU는 82.85%를 기록했습니다. 현재 실험에는 초파리의 실제 배선을 사용하지 않았습니다. [결과와 한계](reports/reproducibility.md)
- CPU에서 실험 01·03·04와 02의 대표 설정 하나를 재현했습니다. CUDA에서는 FP32·BF16 행렬곱과 두 모델의 FP32 순전파·역전파를 확인했습니다. GRU 검증은 cuDNN RNN을 IEEE FP32로 설정했습니다. [환경 설정](docs/environment/windows.md)

## 다음 작업

**MK0.6 · 통합 평가 시스템**에서 반복 학습과 새 표본 학습을 분리하고, 기억 보존율·선택 정확도·실행 시간·메모리를 함께 기록할 예정입니다. [평가 계획](docs/evaluation.ko.md)

V2, 실제 커넥톰, 지속 학습, 한국어·음성 처리, 앱 통합은 후속 과제입니다. GPU 학습 성능과 성공당 에너지는 아직 측정하지 않았습니다. [일반 IRIS의 예비 시험](docs/research-background.ko.md)은 별도 프로젝트에서 진행했습니다.
