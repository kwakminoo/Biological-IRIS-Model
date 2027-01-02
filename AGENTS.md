# Biological IRIS Model 작업 지침

[공식 저장소](https://github.com/kwakminoo/Biological-IRIS-Model)의 기본 브랜치는 `main`이다. 개인용 컴퓨터에서 새로운 경험을 학습할 수 있는 독립적인 신경망을 연구한다. Project-IRIS-Light, IRIS-Model, 기존 앱은 별개 프로젝트다. 이 저장소의 작업으로 다른 프로젝트를 수정하지 않는다.

## 시작할 때

1. [현재 상태](CURRENT_STATUS.md), [로드맵](ROADMAP.md), [변경 이력](CHANGELOG.md), [설계 결정](docs/decisions/mk0.5.1.md)을 확인한다. MK0.5.1까지 완료했다. 다음 계획은 MK0.6이다.
2. `git rev-parse --show-toplevel`, `git remote -v`, `git status -sb`, `git log -1`과 원격 최신 커밋을 확인한다. 기존 변경과 새 원격 이력을 보존한다. 강제 푸시와 기존 이력 재작성을 피한다.
3. [설치 안내](docs/environment/windows.md)에 따라 CPU 재현에는 `.venv-cpu`, CUDA 검증에는 `.venv-gpu`를 사용한다. 시스템 Python과 다른 프로젝트 환경을 변경하지 않는다.

## 원본과 실행

- `experiments/`와 `archives/`는 [인수 자료](docs/experiments/inventory.md)다. `SHA256SUMS`와 함께 보존한다. 불일치가 나면 원인과 차이를 기록한다. 수치·허용치·해시를 바꿔 일치시키지 않는다.
- `scripts/`는 재현·환경·기록 도구, `tests/`는 검증, `requirements/`는 버전 목록이다. 02·03은 임시 사본에서 실행한다. 01과 02의 `view.py`는 import에도 부작용이 있다.
- 루트에서 아래 명령으로 검증한다. 마지막 명령은 CUDA용이다.

```powershell
.venv-cpu/Scripts/python.exe -B verify.py
.venv-cpu/Scripts/python.exe -B experiments/04-gru-control/replay.py
.venv-cpu/Scripts/python.exe -B scripts/reproduce.py
.venv-cpu/Scripts/python.exe -B scripts/check_environment.py
.venv-cpu/Scripts/python.exe -B -m pytest -q
.venv-gpu/Scripts/python.exe -B scripts/check_environment.py --cuda
```

## 연구와 보고

- 실제 데이터와 코드에 근거한다. 생물학적 구조의 우수성을 가정하지 않는다. 표준 모델과 같은 평가 자료·지표를 사용하고 통제하지 못한 비용을 공개한다.
- 파라미터 수, 이론상 연산량, 실측 실행 시간과 메모리를 구분한다. 측정값·계산값·추정값·연구 가설을 명시한다.
- 재현을 우선한다. [기록 형식](docs/experiments/metadata.md)에 코드 버전, 변경 여부, 데이터 분할과 시드, 반복 노출, 학습·평가 조건을 기록한다. 단일 시드 결과를 일반화하지 않는다. 재사용 자료와 새 평가 자료를 구분한다.
- `results/<experiment_id>/`에 새 결과를 보관한다. 재실행에는 새 ID를 쓴다. 부정적인 결과도 보존한다. 공개 가능한 근거와 요약은 `reports/`에 둔다. 인증정보, 개인 경로, 사용자 데이터, 음성, 대형 가중치를 커밋하지 않는다.
- 구현과 성능 검증을 구분한다. 수행 결과는 `PASS`, `FAIL`, `BLOCKED`, `SKIPPED`, `NOT RUN` 중 하나로 기록한다. 실행하지 않은 검사를 성공으로 표시하지 않는다.
- 작업 후 `CURRENT_STATUS.md`와 `CHANGELOG.md`를 갱신한다. 변경한 범위에 따라 로드맵, 실행 안내, 설계 결정과 실험 보고서를 연결한다. `git diff`와 스테이징한 파일을 검토하고 사용자 작업을 섞지 않는다.
