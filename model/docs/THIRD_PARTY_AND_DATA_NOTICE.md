# 자료 및 의존성 출처

- KAMP 과제④ 원본 BMP/TXT: 대회 제공 자료. 이 폴더의 학습용 데이터 포함은 대회가
  명시한 소스코드 ZIP 구성에 따른다. 무제한 공개 재배포 권리를 의미하지 않는다.
- 개발356의 `labels_orig`는 historical serialization이다. provider-original TXT와
  수치 동등성을 별도 감사했고 metadata에 양쪽 SHA와 최대 수치 차이를 남겼다.
  TXT 우선 규칙을 유지하며 색 표시/XML/corrected 라벨로 대체하지 않는다.
- COCO generic pretrained YOLO26s와 Ultralytics 8.4.157: 학습 초기값/구현 출처를
  `weights/MANIFEST.json`에 보존했다. Ultralytics AGPL-3.0 고지는
  `licenses/ULTRALYTICS_AGPL-3.0.txt`와 원 모델 YAML의 attribution을 유지한다.
- DFL/GFL, Conformal Risk Control, Learn-then-Test는 기존 연구다. 이 프로젝트의
  기여는 데이터의 표시/배율/장비 실패조건을 분석하고 검출과 보류 위험을 함께 검증한 구성이다.
- 새 외부 X-ray 학습 데이터는 이번 재개 작업에서 추가하지 않았다.

코드 ZIP의 상대 경로 include manifest는 `outputs/experiments/resume/SUBMISSION_FILE_MANIFEST.json`.
원본 연구 기록은 삭제하지 않고 제출 대상에서 cache/venv/intermediate/run-local 파일만 제외한다.
모델 checkpoint의 과거 학습 인자에 로컬 경로가 남아 있을 수 있으나 실행은 이를 참조하지 않는다.
이 바이트를 임의로 고쳐 기존 checkpoint SHA를 바꾸지 않는다.
