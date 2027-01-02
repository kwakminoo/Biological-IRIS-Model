# 선행연구와 IRIS의 실험 선택

[자료 목록](references.md) · [연구 가설](hypotheses.ko.md) · [대조군과 평가 방법](evaluation.ko.md)

## 배선 자체에 효과가 있는가

[Dorkenwald 외, Nature 2024](https://doi.org/10.1038/s41586-024-07558-y)는 성체 암컷 초파리 뇌의 뉴런 139,255개와 약 5천만 개 화학 시냅스를 기록했다. [Lappalainen 외, Nature 2024](https://doi.org/10.1038/s41586-024-07939-3)는 초파리 시각계를 대상으로 연결 정보로 모델을 제약하고 신경 활동을 예측했다. IRIS는 공개 지도를 후속 배선 실험의 입력으로 검토한다. 시각계에서 얻은 결과를 언어나 데스크톱 조작에 그대로 적용할 수는 없다.

두 사전 논문은 대조군 선택의 중요성을 보여준다.

| 연구 | 해당 연구의 관찰 | IRIS의 설계 결정 |
| --- | --- | --- |
| [A Drosophila Whole-Connectome Network Can Learn Human-Designed Cognitive Tasks](https://arxiv.org/abs/2610.10014) | 수컷 MaleCNS v1.0을 사용한 제한된 덧셈 과제에서 원본 92.77%, 차수 보존 재배선 67.93% | 차이 24.84%p는 해당 과제 결과다. 암컷 FlyWire와 데이터 범위·버전을 분리한다. |
| [Topological Sensitivity in Connectome-Constrained Neural Networks](https://arxiv.org/abs/2604.04033) | flyvis 기반 시험에서 초기화와 노드별 차수를 통제하자 초기 손실과 활동량에서 관찰한 이점이 대부분 사라졌다. | 새 초기화에서 실험하고 단순 무작위 대조군과 여러 차수 보존 재배선을 모두 둔다. |

과제와 배선 자료가 다르므로 두 결과의 수치를 직접 대조하지 않는다. MK1.1에서 같은 뉴런 수식과 학습 절차로 실제 배선의 추가 효과를 검증한다.

## 기억이 사라졌는가, 대상을 잘못 골랐는가

| 근거 | IRIS에서 시험할 내용 |
| --- | --- |
| [Chatham 외, 2014](https://pubmed.ncbi.nlm.nih.gov/24559680/)의 작업기억 출력 선택 | 두 값을 모두 맞힌 표본에서도 최종 선택이 틀리는지 구분한다. 생리 회로를 그대로 구현했다고 가정하지 않는다. |
| [Cho 외, 2014](https://aclanthology.org/D14-1179/)의 게이트 순환 단위 | 실제 비교에 사용한 GRU는 강한 기준선이다. [실험 04](../experiments/04-gru-control/README.ko.md)의 길이 64에서 모든 시드가 V1보다 우수했다. |
| [Graves 외, 2016](https://doi.org/10.1038/nature20101)의 외부 기억과 [EntNet](https://arxiv.org/abs/1612.03969)의 개체 상태 | 미리 배정한 슬롯, 학습한 주소, 개체별 갱신을 분리한다. |
| [Fast Weights](https://arxiv.org/abs/1610.06258) | 단기 기억 갱신과 장기 가중치 학습의 시간 척도를 나눠 검토한다. |
| [Zoology](https://arxiv.org/abs/2312.04927)의 다중 질의 연관 회상 | 두 개의 고정 레지스터에서 성공한 회로를 임의 키와 복수 질의로 확장한다. |

## 내부 상태가 실제 비용을 줄이는가

[RecurrentGemma](https://arxiv.org/abs/2404.07839)는 고정 크기 순환 상태와 지역 어텐션을 결합했다. [Griffin](https://arxiv.org/abs/2402.19427), [minGRU](https://arxiv.org/abs/2410.01201), [xLSTM 7B](https://arxiv.org/abs/2503.13427), [Mamba-3](https://arxiv.org/abs/2603.15569)는 상태 갱신과 언어 처리 비교 후보들이다. IRIS에서는 파라미터, 상태 크기, 메모리 이동, 실행 시간을 구분한다.

[The Complexity Trap](https://arxiv.org/abs/2508.21433)은 SWE-agent 실험에서 오래된 관찰을 가리는 간단한 전략만으로도 비용을 줄일 수 있음을 보고했다. 일반 IRIS에서 같은 개선과 캐시·오류 처리 최적화를 적용하고 그 위에서 기억 모듈의 추가 이득을 측정한다. 외부 연구의 비용 절감률을 로컬 GPU의 전력 절감률로 환산하지 않는다.

[LongMemEval](https://arxiv.org/abs/2410.10813)의 세션 간 추론·지식 갱신·답변 유보와 [τ-bench](https://arxiv.org/abs/2406.12045)의 최종 상태 검사·반복 신뢰성을 참고한다. 향후 개인화 시험에는 사용자의 삭제·정정과 권한 철회도 포함한다. 이 저장소의 4비트 합성 과제나 일반 IRIS의 20건은 두 벤치마크의 공식 점수가 아니다.
