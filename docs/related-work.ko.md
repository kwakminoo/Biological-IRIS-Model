# 선행연구와 실험 설계

## 초파리 연결망

[Dorkenwald 외](https://doi.org/10.1038/s41586-024-07558-y)는 성체 암컷 초파리 뇌에서 뉴런 139,255개와 약 5천만 개의 화학 시냅스를 기록했습니다. [Lappalainen 외](https://doi.org/10.1038/s41586-024-07939-3)는 초파리 시각계의 연결 정보를 모델에 반영해 신경 활동을 예측했습니다.

실제 배선을 사용할 때는 어떤 연결망과 비교하느냐에 따라 결과가 달라질 수 있습니다. 아래 두 사전 논문은 서로 다른 데이터와 과제를 사용했습니다.

| 연구 | 실험 결과 | IRIS에 반영할 조건 |
| --- | --- | --- |
| [MaleCNS 인지 과제](https://arxiv.org/abs/2610.10014) | 수컷 MaleCNS v1.0의 제한된 덧셈 과제에서 실제 배선 92.77%, 차수 보존 재배선 67.93% | 암컷 FlyWire와 데이터 범위·버전 구분 |
| [flyvis 대조군 분석](https://arxiv.org/abs/2604.04033) | 초기화와 노드별 연결 수를 맞추자 초기 손실과 활동량의 차이가 대부분 사라짐 | 같은 초기화 조건에서 무작위 배선과 여러 차수 보존 재배선 비교 |

MK1.1에서는 뉴런의 갱신식과 학습 절차를 고정하고 연결만 바꿀 계획입니다. 덧셈 과제의 24.84%p 차이가 작업기억이나 언어 과제에서도 나타날지는 아직 모릅니다.

## 작업기억과 회상

| 선행연구 | 실험에 적용한 내용 또는 후속 계획 |
| --- | --- |
| [Chatham 외](https://pubmed.ncbi.nlm.nih.gov/24559680/) · 작업기억 출력 선택 | 실험 03에서 두 값을 모두 맞힌 경우의 선택 정확도를 별도로 계산했습니다. |
| [Cho 외](https://aclanthology.org/D14-1179/) · GRU | [실험 04](../experiments/04-gru-control/README.ko.md)에서 길이 64로 평가했을 때 8개 시드 모두 GRU의 정답률이 더 높았습니다. |
| [외부 기억](https://doi.org/10.1038/nature20101)과 [EntNet](https://arxiv.org/abs/1612.03969) | 고정 슬롯, 학습한 주소, 개체별 상태 갱신을 비교할 예정입니다. |
| [Fast Weights](https://arxiv.org/abs/1610.06258) | 단기 기억 갱신과 장기 가중치 학습의 주기를 구분합니다. |
| [Zoology](https://arxiv.org/abs/2312.04927) | 고정된 두 위치에서 임의 키와 여러 질의로 과제를 확장할 계획입니다. |

## 실행 비용과 개인화

[RecurrentGemma](https://arxiv.org/abs/2404.07839)는 고정 크기의 순환 상태와 지역 어텐션을 결합했습니다. [Griffin](https://arxiv.org/abs/2402.19427), [minGRU](https://arxiv.org/abs/2410.01201), [xLSTM 7B](https://arxiv.org/abs/2503.13427), [Mamba-3](https://arxiv.org/abs/2603.15569)도 상태 크기와 실제 실행 비용을 비교할 후보입니다.

[The Complexity Trap](https://arxiv.org/abs/2508.21433)은 SWE-agent가 이전에 관찰한 내용 일부를 가려 비용을 줄였습니다. [일반 IRIS의 재측정](../reports/wave19/README.ko.md)에서는 검색과 설명 조회를 요청하는 응답 생성에 68.46초가 걸렸습니다. 문맥을 줄이는 실험과 행동을 직접 선택하는 실험을 분리해 입력 처리 시간과 생성 시간을 각각 비교합니다. [H6](hypotheses.ko.md)은 이 관찰에서 출발한 설계 가설입니다.

개인화 시험에는 [LongMemEval](https://arxiv.org/abs/2410.10813)의 세션 간 추론과 정정 반영, [τ-bench](https://arxiv.org/abs/2406.12045)의 최종 상태 검사와 반복 평가를 참고합니다. 사용자의 삭제 요청과 권한 철회도 포함할 예정입니다. 현재 공개한 수치는 자체 과제에서 얻었습니다.

[참고문헌](references.md) · [연구 가설](hypotheses.ko.md) · [평가 방법](evaluation.ko.md)
