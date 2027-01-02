# 실험 기록 저장

실험마다 UTF-8 JSON 객체 하나를 준비합니다. 아래 예시는 [MK0.5 평가 원본](../../experiments/04-gru-control/runs.csv)에서 시드 901, `gru900`, 길이 64인 한 행을 옮겼습니다. `experiment_id`는 이 예시에 붙인 식별자입니다. `PASS`는 원본 자료의 무결성 확인을 뜻합니다.

```json
{
  "experiment_id": "mk0.5-gru900-901-t64",
  "experiment_name": "GRU 대조 실험",
  "experiment_version": "MK0.5",
  "executed_at": null,
  "git_commit": null,
  "working_tree_dirty": null,
  "model_type": "GRU",
  "model_configuration": {"input_size": 11, "hidden_size": 23, "output_size": 13},
  "neuron_count": null,
  "state_dimensions": 23,
  "parameter_count": 2796,
  "connection_count": null,
  "dataset_version": null,
  "dataset_seed": {"train": 920901, "test": 960901},
  "initialization_seed": 901,
  "training_steps": 900,
  "batch_size": 48,
  "optimizer": "Adam",
  "learning_rate": 0.009,
  "device": "cpu",
  "precision": "float32",
  "library_versions": {"python": "3.13.7", "torch": "2.14.0+cpu", "numpy": "2.3.4"},
  "evaluation_metrics": {
    "exact": 0.770751953125,
    "external_route": 0.81787109375,
    "both": 0.654296875,
    "flip_pair_diff": 0.5980774164199829,
    "older": 0.6782007217407227
  },
  "runtime": null,
  "memory_usage": null,
  "status": "PASS",
  "notes": "원본 무결성 확인. 길이 10의 동일한 450개 배치를 두 번 학습했습니다. 길이 64의 새 사례 4096개에서 평가한 비율입니다."
}
```

[학습 코드](../../experiments/04-gru-control/review.py)는 초기화 시드에 학습용 20000과 길이 64 시험용 60000을 각각 더합니다. [데이터 생성기](../../experiments/03-memory/gate.py)는 900000을 더해 NumPy를 초기화합니다. 예시의 `dataset_seed`는 이렇게 계산한 값입니다. 원본 실행 시점의 커밋은 확인할 수 없어 비워 두었습니다.

## 후속 비교에 기록할 조건

[평가 계획](../evaluation.ko.md)의 가설 ID와 비교군, 과제 버전, 사전 기준, 미측정 이유를 기존 `notes`에 적습니다. `evaluation_metrics`에는 분자·분모와 단위가 드러나는 키로 값을 남깁니다. 예를 들어 `full_success_count`, `total_tasks`, `elapsed_seconds`, `system_energy_joules`, `peak_vram_bytes`를 구분합니다. 에너지를 측정하지 않았을 때는 0으로 대체하지 않습니다. 이는 후속 기록 지침이며 현재 검증기의 필수 키는 유지합니다.

## 새 결과 기록 절차

1. 저장소 루트에서 예시를 `.tmp/run.json`으로 복사한 뒤 실제 조건과 결과로 바꿉니다. 필요하면 `.tmp` 폴더를 만듭니다. ID는 영문자 또는 숫자로 시작하고 영문자, 숫자, 점, 밑줄, 하이픈만 씁니다. 끝에 점을 쓰지 않습니다.
2. 실행 직전의 `git rev-parse HEAD`와 `git status --porcelain` 결과로 전체 커밋 SHA와 변경 여부를 기록합니다. 변경이 있으면 `working_tree_dirty`를 `true`로 설정하고 변경 내용을 따로 보관합니다. `executed_at`은 시간대를 포함한 ISO 8601 형식입니다.
3. 모든 키를 유지합니다. ID, 이름, 버전, 상태는 필수 값이고 나머지는 미측정 또는 미확인이면 `null`로 둡니다. `runtime`은 초, `memory_usage`는 바이트로 기록합니다. 측정 범위와 판정 근거를 `notes`에 적습니다. 상태는 `PASS`, `FAIL`, `BLOCKED`, `SKIPPED`, `NOT RUN` 중 하나입니다.
4. 아래 첫 명령으로 형식을 검사합니다. 두 번째 명령은 검사 후 현재 디렉터리 아래에 `results/<experiment_id>/metadata.json`을 만듭니다. 같은 ID의 폴더가 있으면 저장을 거부합니다. 재실행 시 새 ID를 씁니다.

```powershell
.venv-cpu/Scripts/python.exe -B scripts/metadata.py .tmp/run.json
.venv-cpu/Scripts/python.exe -B scripts/metadata.py .tmp/run.json --save
```

검사기는 기록 형식만 확인합니다. 지표의 정확도와 실험 성공 여부는 원자료로 별도 검증합니다. `results/`는 로컬에 보존합니다. 공유할 때는 개인 정보와 인증정보를 제거한 요약과 실행 조건을 보고서에 남깁니다.
