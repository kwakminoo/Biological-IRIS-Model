# 변경 이력

## 연구 문서 개정 · 2027-01-02

- [한국어](README.md)와 [영어](README.en.md) 개요에서 문제, 현재 결과, 향후 목표를 구분했다. 인용용 [CITATION.cff](CITATION.cff)를 추가했다.
- [일반 IRIS 예비 관찰](docs/background.ko.md)과 [과제별 집계](reports/iris-light-tasks.csv)를 공개했다. 개인 사용 로그 원문은 제외했다.
- [선행연구](docs/related-work.ko.md)에서 배선 효과에 관한 상반된 관찰을 비교하고 EntNet과 Fast Weights의 출처를 분리했다.
- [검증 가설](docs/hypotheses.ko.md)과 [수치 목표·측정 규칙](docs/evaluation.ko.md)을 로드맵에 연결했다. MK0.5.1의 원자료와 구현 범위는 유지했다.

## MK0.5.1 · 2027-01-02

- Python 3.13.7과 PyTorch 2.14.0의 CPU·CUDA 환경을 분리하고 [설치 방법](docs/environment/windows.md)을 기록했다.
- 원본을 보존하는 재현 도구, 장치 연산 검사, 실험 기록 검사 및 중복 저장 방지와 테스트를 추가했다.
- [검증 보고서](reports/reproducibility.md)에 CPU 재학습 결과, GPU 기본 정밀도 실패와 재검증 결과를 기록했다.
- [연구 상태](CURRENT_STATUS.md), [작업 지침](AGENTS.md), [로드맵](ROADMAP.md), [설계 결정](docs/decisions/mk0.5.1.md)을 연결했다.

## MK0.1~MK0.5 · 인수 기준

[3cb99d5](https://github.com/kwakminoo/Biological-IRIS-Model/commit/3cb99d5007cb5e537813ff1a0afa21d7e6a68ec5)에 연구 대화와 합성 과제 네 묶음이 보관돼 있다. 단계별 출처와 기록 단위는 [실험 인벤토리](docs/experiments/inventory.md)에 정리했다.
