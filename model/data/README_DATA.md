# 데이터 배치

대회 데이터는 이 저장소에 없습니다. KAMP에서 「X-ray 검사장비 AI 데이터셋」을 받아 아래처럼 넣습니다.

- `raw/`: 원본 BMP 435장(개발 356 + 평가 79). 파일명과 SHA-256은 `metadata.json`에 있습니다.
- `labels_orig/`: 개발 356장의 정답 TXT
- `initial/coco_yolo26s.pt`: Ultralytics COCO 사전학습 YOLO26s
- `../tools/x14_records/provider_labels/`: 회귀 검사용 정답 TXT 사본(개발 324장)

같은 이유로 `tools/x14_records/TRUTH_baseline_targets.json`도 공개하지 않았습니다.
