# 변경 이력

## 일반 IRIS 재측정 · 2027-01-02

- [작업 20건의 지연과 미완료 8건](reports/wave19/README.ko.md), 대화 반복·PDF·추론 강도·캐시 실험의 집계 자료를 추가했습니다.
- [H6 행동 선택](docs/hypotheses.ko.md)을 추가하고 기존 종합 평가를 H7로 옮겼습니다. [평가 계획](docs/evaluation.ko.md)에 외부 기억 대조군, 오류 복구, 조기 종료 검사를 반영했습니다.

## 연구 단계와 작업기억 실험 · 2027-01-02

- [한국어](README.md)와 [영어](README.en.md) README에 MK0~MK5 연구 단계와 MK0 실험 현황을 정리했습니다.
- 커넥톰 적용 전에 기본 뉴런의 기억과 선택을 시험하는 이유를 설명하고, V2의 65% 목표를 작업기억 결과 아래로 옮겼습니다.

## 문제 정의와 연구 가설 · 2027-01-02

- [한국어](README.md)와 [영어](README.en.md) README에서 로컬 모델 호출 124건과 일반 IRIS 작업 20건의 결과를 구분했습니다.
- [가설별 근거](docs/hypotheses.ko.md)를 추가하고 앱 최적화, 표준 순환 모델, 생물학적 설계의 효과를 구분하는 방법을 정리했습니다. 기존 실험 결과와 목표치는 유지했습니다.

## 실험 04 추가 분석 · 2027-01-02

- [마지막 기록 규칙](scripts/last_write.py)을 추가하고 시드와 입력 길이별로 [정답 수 24행](reports/last-write.csv)을 기록했습니다. 원본 실험과 체크섬은 유지했습니다.
- [비교 보고서](reports/last-write.ko.md)에서 최신 값과 이전 값을 묻는 경우를 나눴습니다. 한국어·영어 README와 그래프에 결과를 반영했습니다.
- [모델 구조](docs/architecture.ko.md)에 V1과 GRU의 갱신 방식, 생물학적 설계의 범위와 비교 조건을 추가했습니다.

## README와 연구 문서 정리 · 2027-01-02

- [한국어](README.md)와 [영어](README.en.md) README의 첫 부분에 V1 회로와 작업기억 실험을 배치했습니다.
- [뉴런의 상태 갱신과 신호 전달](docs/architecture.ko.md)을 그림으로 정리하고 [정답률 그래프](reports/query-accuracy.svg)에 시드 8개의 표본 표준편차를 추가했습니다.
- [연구 배경과 문제 정의](docs/research-background.ko.md)를 통합하고 기존 문서에 새 링크를 남겼습니다. 실험 코드와 원본 수치는 유지했습니다.

## 연구 문서 개정 · 2027-01-02

- [한국어](README.md)와 [영어](README.en.md) 개요에서 문제, 현재 결과, 향후 목표를 구분했습니다. 인용용 [CITATION.cff](CITATION.cff)를 추가했습니다.
- [일반 IRIS 예비 관찰](docs/research-background.ko.md)과 [과제별 집계](reports/iris-light-tasks.csv)를 공개했습니다. 개인 사용 로그 원문은 제외했습니다.
- [선행연구](docs/related-work.ko.md)에서 배선 효과에 관한 상반된 관찰을 비교하고 EntNet과 Fast Weights의 출처를 분리했습니다.
- [검증 가설](docs/hypotheses.ko.md)과 [수치 목표·측정 규칙](docs/evaluation.ko.md)을 로드맵에 연결했습니다. MK0.5.1의 원자료와 구현 범위는 유지했습니다.

## MK0.5.1 · 2027-01-02

- Python 3.13.7과 PyTorch 2.14.0의 CPU·CUDA 환경을 분리하고 [설치 방법](docs/environment/windows.md)을 기록했습니다.
- 원본을 보존하는 재현 도구, 장치 연산 검사, 실험 기록 검사 및 중복 저장 방지와 테스트를 추가했습니다.
- [검증 보고서](reports/reproducibility.md)에 CPU 재학습 결과, GPU 기본 정밀도 실패와 재검증 결과를 기록했습니다.
- [연구 상태](CURRENT_STATUS.md), [작업 지침](AGENTS.md), [로드맵](ROADMAP.md), [설계 결정](docs/decisions/mk0.5.1.md)을 연결했습니다.

## MK0.1~MK0.5 · 인수 기준

[3cb99d5](https://github.com/kwakminoo/Biological-IRIS-Model/commit/3cb99d5007cb5e537813ff1a0afa21d7e6a68ec5)에 연구 대화와 합성 과제 네 묶음이 보관돼 있습니다. 단계별 출처와 기록 단위는 [실험 인벤토리](docs/experiments/inventory.md)에 정리했습니다.
