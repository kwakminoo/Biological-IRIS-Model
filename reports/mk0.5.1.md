# MK0.5.1 연구 인수 완료 보고

2027-01-02 · 판정 **COMPLETE** · 다음 단계 MK0.6 미착수

공식 [Biological IRIS Model](https://github.com/kwakminoo/Biological-IRIS-Model) 저장소를 빈 작업 폴더에 복제했다. 최초 원격 `main`과 로컬 HEAD는 모두 `3cb99d5007cb5e537813ff1a0afa21d7e6a68ec5`였다. 저장소 루트와 개발 경로가 같다. [보관 자료](../docs/experiments/inventory.md)는 그대로 유지했다.

## 실제 환경

| 항목 | 확인 결과 |
| --- | --- |
| 호스트 | Windows 11 Home 10.0.26300, AMD Ryzen 7 9700X, 물리 8코어·논리 16개, 설치 RAM 48 GiB |
| 디스크 | C 드라이브 여유 공간 설치 전 약 204.69 GiB, 환경 구성 후 약 201.03 GiB. 시스템 전체의 시점별 값 |
| GPU | NVIDIA GeForce RTX 5070 Ti, `nvidia-smi` 총 16,303 MiB, 드라이버 610.88, Compute Capability 12.0, 네이티브 BF16 지원 |
| CUDA | `nvidia-smi` UMD 13.3, `torch.version.cuda` 13.2, `cudaRuntimeGetVersion` 13030 즉 13.3 |
| Toolkit | 호스트와 샌드박스에서 PATH의 `nvcc`와 표준 설치 폴더 미발견. 사용자 지정 경로 설치 여부 미확인 |
| 시스템 Python | 3.13.7, 기존 torch 2.14.0+cpu, CUDA 사용 불가. 기존 과학 패키지 버전 일치 |
| 프로젝트 | uv로 만든 `.venv-cpu`와 `.venv-gpu`. 각각 torch 2.14.0+cpu와 2.14.0+cu132, CUDA 가용 여부 False·True. CPU 빌드의 `torch.version.cuda`는 None |
| 공통 | Python 3.13.7, NumPy 2.3.4, pandas 3.0.2, SciPy 1.17.1, pytest 9.0.3. 각 환경 21개 패키지 의존성 검사 통과 |

샌드박스에서 CIM 접근이 제한돼 OS·CPU·설치 RAM은 호스트 CIM으로 조회했다. 양쪽에서 GPU·드라이버·VRAM 정보가 같았다. 가상환경의 CPU 재현과 CUDA 연산은 샌드박스 안에서 실행했다. GitHub 연결과 패키지 다운로드는 네트워크 접근이 가능한 호스트에서 진행했다. 시스템 설정이나 다른 프로젝트 환경은 변경하지 않았다.

[PyTorch 설치표](https://pytorch.org/get-started/previous-versions/)에서 CPU와 같은 버전의 CUDA 빌드를 골랐다. [NVIDIA 런타임 문서](https://docs.nvidia.com/cuda/cuda-runtime-api/cuda_runtime_api/group__CUDART____VERSION.html)에 따르면 Windows의 CUDA 13부터 드라이버와 함께 제공된 런타임 버전이 앱 빌드 버전과 다를 수 있다. 설치된 GPU 빌드에서 `sm_120` 지원과 실제 연산을 확인했다.

## 판정 근거

- [재현 보고서](reproducibility.md)에서 원본 47개, 예산 629건, GRU 144행 및 통계표를 검증했다. 01·03·04 전체와 02 한 건을 재학습했다.
- [환경 검사](../scripts/check_environment.py)에서 GPU 할당·해제, FP32·BF16 행렬곱과 역전파, 기존 IRIS와 GRU를 검증했다. 기본 TF32 수치 기준 실패를 기록했고 IEEE FP32에서 같은 기준을 통과했다.
- CPU와 GPU 환경에서 각각 pytest 14건을 통과했다. [기록 도구](../scripts/metadata.py)는 필드 형식을 검사하고 같은 ID의 저장 요청을 거부한다. 공개할 결과는 식별 정보와 민감 데이터를 제거한 뒤 별도로 선별한다.
- [실행 가이드](../docs/environment/windows.md), [연구 결정](../docs/decisions/mk0.5.1.md), [로드맵](../ROADMAP.md)에 다음 작업의 기준을 남겼다. 별도 통합 모델 패키지와 벤치마크 코드는 만들지 않았다.

이 판정은 연구 환경과 인수 범위에 한정한다. 다음 단계에서는 미사용 평가 시드, 연산 비용 산정, 장치별 정밀도와 기억 유지·선택 지표를 먼저 정해야 한다.
