# 연구 참고문헌과 데이터 출처

[선행연구 분석](related-work.ko.md) · [연구 대화](conversation.ko.md) · [실험 인벤토리](experiments/inventory.md) · [일반 IRIS 자료의 범위](background.ko.md)

논문·코드·데이터를 설계 참고용으로 구분해 기록한다. 실제 실험 01~04는 합성 입력을 사용했다. 외부 연구에 보고된 수치, 다른 프로젝트의 집계, 이 저장소의 측정값은 서로 구분한다.

## 평가 설계에 추가한 자료

- [Cho 외, EMNLP 2014 · GRU 원 논문](https://aclanthology.org/D14-1179/) — 실험 04의 대조군
- [Lappalainen 외, Nature 2024 · 초파리 시각계](https://doi.org/10.1038/s41586-024-07939-3) · [배선 대조군의 민감도, 사전 논문](https://arxiv.org/abs/2604.04033)
- [Zoology · 다중 질의 연관 회상](https://arxiv.org/abs/2312.04927) · [RecurrentGemma · 고정 크기 상태](https://arxiv.org/abs/2404.07839)
- [LongMemEval · 장기 대화 기억](https://arxiv.org/abs/2410.10813) · [τ-bench · 작업 신뢰성](https://arxiv.org/abs/2406.12045) · [The Complexity Trap · 관찰 기록 관리](https://arxiv.org/abs/2508.21433)

FlyWire 데이터와 외부 코드를 도입할 때는 릴리스·식별자·원저자·사용 조건·변환 내역을 기록한다. 아래 링크는 참조한 자료이며 이 저장소에 재배포한 데이터 목록과 구분한다.

## 초파리의 신경 회로

- [성체 초파리 뇌의 연결 지도](https://www.nature.com/articles/s41586-024-07558-y)
- [초파리 뇌의 네트워크 통계와 구조](https://www.nature.com/articles/s41586-024-07968-y)
- [FlyWire 공개 데이터](https://zenodo.org/records/10676866)
- [flyvis](https://github.com/TuragaLab/flyvis) · [FlyControl](https://github.com/THU-NeuroML/FlyControl)
- [커넥톰 기반 계산에 관한 논의 자료](https://arxiv.org/abs/2610.10014) · [운동 제어 연구](https://arxiv.org/abs/2612.27285)

## 언어, 학습, 뉴런

- [언어와 사고의 관계](https://pubmed.ncbi.nlm.nih.gov/38609551/)
- [증류와 강화학습](https://arxiv.org/abs/2501.12948) · [학습 데이터 구성](https://arxiv.org/abs/2406.18518)
- [Mamba-3](https://arxiv.org/abs/2603.15569) · [xLSTM](https://arxiv.org/abs/2503.13427) · [Hawk와 Griffin](https://arxiv.org/abs/2402.19427) · [minGRU](https://arxiv.org/abs/2410.01201)
- [수상돌기의 계산](https://pubmed.ncbi.nlm.nih.gov/31896716/) · [뉴런 모델 연구](https://www.nature.com/articles/s41467-025-56297-9)

## 기억과 회상

- [작업기억 연구](https://pubmed.ncbi.nlm.nih.gov/24559680/) · [기억 이론](https://pubmed.ncbi.nlm.nih.gov/27315762/)
- [사건 요소와 연합 회상](https://www.nature.com/articles/ncomms8462)
- [외부 기억을 읽고 쓰는 신경망](https://www.nature.com/articles/nature20101) · [EntNet · 개체별 상태 갱신](https://arxiv.org/abs/1612.03969)
- [Ba 외, 2016 · Fast Weights](https://arxiv.org/abs/1610.06258)
