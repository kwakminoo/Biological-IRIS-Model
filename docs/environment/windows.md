# Windows에서 설치하고 검증하기

저장소 루트의 PowerShell에서 실행한다. 확인한 도구는 Windows 11 x64, CPython 3.13.7, uv 0.12.18, Git 2.51.1.windows.1이다. 설치 전 `py -0p`로 경로를 확인한다. `python -B verify.py`에는 표준 라이브러리만 필요하다.

## 가상환경 만들기

기존 환경이 있다면 생성 단계를 생략한다. 활성화 없이 각 환경의 Python을 직접 호출한다. 시스템 패키지, 드라이버, 전역 CUDA 설정을 바꿀 필요가 없다.

```powershell
git status -sb
python -B verify.py
uv venv --python 3.13.7 .venv-cpu
uv pip install --python .venv-cpu/Scripts/python.exe -r requirements/cpu.txt --index https://download.pytorch.org/whl/cpu --index-strategy unsafe-best-match
uv pip check --python .venv-cpu/Scripts/python.exe
```

NVIDIA GPU를 검증할 때만 아래 환경을 추가한다. 이 호스트에서 GPU용 torch 다운로드 크기는 약 1.9 GiB였다.

```powershell
nvidia-smi
uv venv --python 3.13.7 .venv-gpu
uv pip install --python .venv-gpu/Scripts/python.exe -r requirements/gpu.txt --index https://download.pytorch.org/whl/cu132 --index-strategy unsafe-best-match
uv pip check --python .venv-gpu/Scripts/python.exe
```

[PyTorch 공식 설치표의 2.14.0 항목](https://pytorch.org/get-started/previous-versions/)에서 Windows CPU와 cu132를 선택했다. [기존 버전 목록](../../requirements.txt)에 [개발 의존성](../../requirements/dev.txt)과 [Windows 간접 의존성](../../requirements/windows-py313.txt)을 적용하고 [CPU](../../requirements/cpu.txt)와 [GPU](../../requirements/gpu.txt)의 torch 빌드를 구분했다. 양쪽 모두 NumPy 2.3.4, pandas 3.0.2, SciPy 1.17.1, pytest 9.0.3을 쓴다.

`unsafe-best-match`는 두 인덱스에서 후보를 함께 찾는다. 여기서는 기본 PyPI와 공식 PyTorch만 사용했다. 사설 인덱스나 추가 미러를 섞지 않는다. 21개 버전을 고정했으며 배포 파일의 해시까지 고정하지는 않았다. 다른 OS나 Python 버전의 조합은 검증하지 않았다.

## 실행 순서

```powershell
.venv-cpu/Scripts/python.exe -B verify.py
.venv-cpu/Scripts/python.exe -B experiments/04-gru-control/replay.py
.venv-cpu/Scripts/python.exe -B scripts/reproduce.py
.venv-cpu/Scripts/python.exe -B scripts/check_environment.py
.venv-cpu/Scripts/python.exe -B -m pytest -q
.venv-gpu/Scripts/python.exe -B scripts/check_environment.py --cuda
git status -sb
```

- `verify.py`는 [보관 파일](../../SHA256SUMS)을 대조한다. 오류가 나면 파일 경로와 Git 변경부터 확인한다. 검사를 통과하도록 체크섬을 다시 만들지 않는다.
- 04는 출력 CSV를 메모리에서 대조한다. [01~03 재현 도구](../../scripts/reproduce.py)는 새 임시 폴더에서 실행하며 02는 확인 실험 한 건만 학습한다. 출력의 `PASS`와 종료 코드를 함께 본다. 02·03 폴더에서 원본 쓰기 스크립트를 직접 실행하면 결과가 바뀔 수 있다.
- [환경 검사](../../scripts/check_environment.py)는 기본으로 CPU를 검사한다. `--cuda`는 CUDA를 요구한다. CUDA가 없으면 `BLOCKED`로 종료하고 네이티브 BF16만 없으면 그 항목을 `SKIPPED`로 표시한다. 실패하면 `nvidia-smi`, torch 빌드, `torch.cuda.is_available()`, cuDNN 정밀도를 [검증 기록](../../reports/reproducibility.md)과 대조한다.
- 새 실험을 기록하는 방법은 [메타데이터 안내](../experiments/metadata.md)를 따른다. 로컬 경로와 계정 정보가 들어간 원본 콘솔 로그는 공유하지 않는다.
