# 과제④ X-ray 이물 위치 탐지·재검사 판정 분석기 — XGD-1.2.0

완제품 X-ray 영상에서 작은 이물(대부분 폭 5~21px)의 **위치를 찾아 표시**하고, 영상마다 다음 세 판정 중 하나와 사유를 붙인다.

| 판정 | 뜻 | 현장 조치 |
| --- | --- | --- |
| **ACCEPT** | 검출한 이물 위치를 자동 확인 | 표시된 위치의 이물을 제거·기록 |
| **REVIEW** | 예측 사이 불일치 등 확인 필요 | 위치 후보를 보고 작업자가 확인 |
| **FULL_REINSPECTION** | 검증된 촬영 범위 밖 | 전수 재검사, 장비·촬영 조건 점검 |

ACCEPT는 '검출한 위치를 자동 확인'한다는 뜻이며 제품 합격이나 '놓친 이물 없음'의 보장이 아니다. 개발 자료에 정상 제품 영상이 없어 검출 0개 영상은 항상 REVIEW다.

재현 보완본: 검출 가중치·정책은 XGD-1.2.0과 동일하고 실행 진입점만 보완했다. 이전 소스코드 ZIP은 보존하며 새 ZIP은 별도 파일이다.

## 1. 빠른 실행

검증 환경: Windows 11, **Python 3.13.15**, NVIDIA GPU 12GB(CUDA 13.0), `requirements.txt`의 고정 버전.

```bash
pip install -r requirements.txt
python run_all.py                 # 전처리 → XGD-1.2 평가 79장 판정 → 제출 예측과 비교 (약 1분)
python -m pytest -q tests -p no:cacheprovider     # 회귀 테스트 89개 (실행 경로·재개 보호 검사 포함)
```

- `python run_all.py`가 하는 일:
  1. 원본 BMP 435장에서 검사기 색 표시를 지운 영상(v3)과 흔적 무력화 학습 영상(v3tr)을 만들고 픽셀 해시를 기록과 대조한다.
  2. 고정된 XGD-1.2 설정·보정으로 평가 79장을 판정해 `outputs/followup/rerun/TEST_PREDICTIONS_RERUN.json`에 쓴다.
  3. 제출 예측과 판정·검출 수·중심 좌표를 비교한다. 하나라도 다르면 0이 아닌 종료 코드로 멈춘다.

### 환경이 다를 때 (중요)

- 운영 코드는 Python 버전(3.13.15)·라이브러리 버전·코드·가중치·보정 파일을 서명으로 확인한다. 검증하지 않은 환경에서 자동 확정을 막는 안전장치다. 운영 분석기는 서명이 다르면 모든 영상을 FULL_REINSPECTION으로 판정한다.
- 그래서 `python run_all.py`(제출 예측을 그대로 다시 판정해 비교)는 **Python 3.13.15와 `requirements.txt`의 고정 버전**에서만 통과한다. 하나라도 다르면 `Submitted 1.2 signature incompatible; reproduction blocked`를 내고 멈춘다. 이는 고장이 아니라 의도한 동작이다.
- Python이나 라이브러리 버전이 다른 환경에서는 아래 명령을 쓴다. 둘 다 그 환경에서 보정과 서명을 새로 만든 뒤 평가 79장을 판정하므로, 서명 문제 없이 끝까지 실행된다.
  - `python run_all.py integration12`: 제출 가중치로 전처리 → 보정 → 79장 판정 경로를 다시 실행한다(학습 없음, 약 16분).
  - `python run_all.py full`: 검출기 12개를 새로 학습하는 것부터 전부 다시 실행한다(약 75분, GPU 12GB).
- `python -m pytest -q tests -p no:cacheprovider`(테스트 89개)는 환경과 무관하게 통과해야 정상이다.

**영상 1장 판정:**

```bash
python -m src.followup_analyzer --image data/raw/<파일명>.bmp --metadata meta.json --profile dfl_src3_2 --out result.json
```

- `meta.json` 예: `{"calibration_id": "2호기", "preprocessed": false}`
- profile은 1·2호기 영상이면 `dfl_src3_2`, 3호기 영상이면 `dfl_src12`를 쓴다.

## 2. 제출 예측 결과 (평가 79장)

`test_predictions/`에 있다. `outputs/followup/deployment/`와 같은 파일이다.

| 파일 | 내용 |
| --- | --- |
| `test_predictions_images.csv` | 영상별 판정·검출 수·사유 |
| `test_predictions_boxes.csv` | 검출 박스(원본 픽셀 좌표)·점수 |
| `test_predictions_yolo/*.txt` | YOLO 형식(클래스, 중심 x, 중심 y, 폭, 높이, 점수; 정규화) |
| `TEST_PREDICTIONS.json` | 위 내용 전체와 판정 사유·서명 |

- 79장 모두 이물 위치를 출력한다(검출 79개).
- 판정은 FULL 76, REVIEW 3이다. 평가 영상은 학습·보정에 없던 9월 촬영이고, 1호기는 새 해상도(316×332)다. 그래서 위치는 표시하되 자동 확정은 하지 않았다.
- 평가 79장의 정답 라벨은 사용하지 않았다.

## 3. 1.2 전체 경로 재현

```bash
python run_all.py full --plan    # 단계와 고정 조리법 확인
python run_all.py full           # DFL 6개 + v3only 6개 새 학습 → 새 1.2 보정 → 실제 1.2 예측
python run_all.py integration12  # 제출 가중치로 재보정/운영 경로 검사 (새 학습 아님)
python run_all.py check          # 기존 DFL 학습 재현 계약 확인
```

- 전체 실행은 `outputs/reproduction12/<모드>_<시각>/runtime/`에 격리한다. 기존 제출 가중치·보정·결과를 바꾸지 않는다.
- COCO 초기값과 기존 40epoch/960/batch4/seed17·29·43 조리법을 유지한다. v3only 6개가 완결성 확인에 필요하므로 full 안에서 함께 학습한다.
- 정책은 현재 `P2_bundle_6`으로 고정한다. 새 가중치로 개발용 원본 TXT 예측을 수집하여 **1.2 보정**을 다시 만들고, `FollowupAnalyzer`의 서명과 완료 계약이 맞을 때만 79장을 예측한다. 평가 정답을 읽지 않는다.
- 과거의 `full`이 연결하던 1.1 재학습/보정 결과를 1.2 전체 재현 증거로 사용하지 않는다. 당시 결과와 진입점은 보존한다.
- `integration12`는 새 캐시·재보정·계약·79장 반복 예측 검사이며 **12개 새 재학습 완료를 뜻하지 않는다**. 새 full 완료 여부는 각 실행의 `STATUS.json` / `FULL12_REPORT.json`으로 확인한다.
- 기존 학습 기록과 날짜·원본 TXT의 한계도 보존한다. [가중치 12개 메타데이터](weights/REPRODUCTION_MANIFEST.json), [날짜 분리 설명](docs/DATE_SPLIT_EXPLANATION.md)을 확인한다.

전체 단계·중단 후 재개·증거 범위: [FULL12_REPRODUCTION.md](docs/FULL12_REPRODUCTION.md).

**실행 결과 (2026-10-06, `outputs/reproduction12/full_20261006_215400_336988/`, 약 1시간 13분):** `python run_all.py full` **PASS**.

- 12개 검출기를 COCO 초기값부터 새로 학습하고, 1.2 보정과 평가 79장 판정까지 마쳤다(8단계 모두 통과).
- 같은 경로를 제출 가중치로 돌린 결과(`reference_20261006_203209_509827`)와 비교:

  | 항목 | 제출 가중치 | 새 학습 |
  | --- | --- | --- |
  | 3호기 경로 3px F1 (seed 3개 평균) | 0.9878 | 0.9872 |
  | 1·2호기 경로 3px F1 | 0.9968 | 0.9968 |
  | 장비별 운영 등급 | 3대 모두 QUALIFIED | 3대 모두 QUALIFIED |
  | 평가 79장 판정 | FULL 76 · REVIEW 3 | 79/79 같은 판정 |
  | 검출 중심 차 | - | 최대 0.98px |

- v3only 대조 검출기 6개는 텐서까지 비트 단위로 같게 다시 만들어졌다. DFL 6개는 원래 학습 시점(9/28)과 환경이 달라 텐서는 다르지만 성능과 판정은 같은 수준이다.
- 자세한 표: [FULL12_RESULT.md](docs/FULL12_RESULT.md). 새 가중치 파일은 용량 때문에 패키지에 넣지 않고 해시만 남겼다(`outputs/reproduction12/full_20261006_215400_336988/runtime/outputs/reproduction_receipts/`).

## 4. 분석 흐름 (`src/followup_analyzer.py`)

원본 BMP → ① 색 표시 제거(v3) → ② 입력 배율 정규화(X8) → ③ DFL 검출(YOLO26s, reg_max 16) + 4px 중복 제거 → ④ 검출 완결성 확인 → ⑤ 촬영 품질 검사(X12) → ⑥ 장비별 위험 통제 임계값(CRC, α 0.05) → ⑦ 해상도 등록부·서명 확인 → ACCEPT / REVIEW / FULL

- **④ 검출 완결성 확인:** 아래 8회 예측의 확정 검출이 6px 안에서 하나씩 짝지어지지 않으면 REVIEW로 보낸다.
  - 학습 seed 3개
  - 좌우·상하 뒤집기와 배율 ±32 view
  - 흔적 증강 없이 학습한 대조 모델
- **⑤ 촬영 품질 검사:** 잡음·선명도 신호가 보정 영상 분포에서 크게 벗어나면 REVIEW 또는 FULL로 보낸다.

## 5. 핵심 결과 (개발 자료 356장, 장비 단위 검증, seed 17·29·43 평균)

| 항목 | 3호기(학습에 없던 장비) | 1·2호기 |
| --- | --- | --- |
| 3px F1, 베이스라인 YOLO26s(입력 960) → XGD | 0.845 → **0.988** | - → **0.997** |
| 3px F1, 같은 X8 입력의 YOLO26s → XGD | 0.923 → **0.988** | 0.996 → **0.997** |
| 정상 화질 3px 재현율 | 0.9878 | 0.9975 |
| 놓친 이물이 자동 확정될 위험(14조건 평균), 1.1 정책 → 1.2 | 0.0698 → **0.0014** | 0.0287 → **0.0070** |
| 처리 시간 | 장당 평균 0.151초(모델 호출 8회) | 같음 |

**한계:** 같은 공급처가 준 개발 자료 안의 내부 검증이며, 정상 제품과 외부 장비 자료는 없다. 자세한 내용은 `docs/LIMITATIONS.md`에 있다.

### 결과보고서 분석 재현 (`outputs/report12/`)

결과보고서 1·2·3·4장의 추가 분석은 아래 스크립트가 다시 만든다. 모두 제출 가중치·설정을 그대로 쓰며, 학습·임계값 변경과 평가 79장 정답 읽기는 0회다.

```bash
python -m experiments.report12_analysis        # 영향변수·상호작용·FN/FP·촬영 조건 변화·추가 65장 (GPU 약 5분)
python -m experiments.report12_extra_reasons   # 3호기 6월 보정 영상과 추가 65장의 판정·사유·촬영 품질 z (약 1분)
python -m experiments.report12_examples        # 판정 화면 예시 3건(ACCEPT·REVIEW·FULL)
python -m experiments.report12_inventory "<제공 원본>/dataset"   # 제공 원본 폴더 목록(파일 수·중복·장비×월), 원본 폴더 필요
```

| 결과 파일 | 내용 |
| --- | --- |
| `REPORT12_ANALYSIS.json` | 장비 단위 검증 평가 쪽 이물 971개 × seed 3의 크기·형상·대비·경계 거리·위치별 3px 놓침과 중심 오차, 장비 상호작용(선형 모형, 영상 단위 부트스트랩 95% 구간), 오탐 19개 유형, 표시 흔적·영상 이동·배율 변화 F1, 추가 65장 결과 |
| `EXTRA65_DECISIONS.json` | 날짜별 판정·사유·Q2/Q4 z (추가 65장: ACCEPT 2 · REVIEW 24 · FULL 39, 모두 촬영 품질 사유) |
| `EXAMPLES.json`, `examples/` | 판정 화면 예시 3건의 실제 출력과 표시 제거 후 영상 |
| `PROVIDER_INVENTORY.json` | 제공 BMP 2,809개(고유 파일명 2,529, 같은 이름 280쌍), TXT 500개, 장비×월 영상 수 |

**추가 확인 자료 65장(`data/extra_hold65/`):** 대회 제공 TXT 정답이 있는 영상 500장 중 XGD-1.2.0의 개발·선택·보정·평가에 쓰지 않은 3호기 영상 65장(7/27~8/31, 영상당 이물 1개)이다. 제공 원본 BMP·TXT를 해시 대조해 복사했다(`MANIFEST.json`). 최종 모델을 고정한 뒤 한 번 채점했다. 검출 F1(3px, seed 3개 평균) 0.995, 시스템 판정의 자동 확정된 실패 0건. 과거 모델 버전의 내부 보류 시험에 쓰인 적이 있고 같은 공급처·재촬영 시험편이 섞일 수 있어 **독립 검증이 아니라 추가 확인**으로만 부른다.

## 6. 폴더 구성

| 경로 | 내용 |
| --- | --- |
| `run_all.py` | 단일 실행 진입점 |
| `src/` | 운영 코드: 1.2 분석기, 안전 규칙, 전처리, 검출기 학습, 지표 |
| `experiments/` | 검증·비교 실험 코드(E1~E11, 1.2 후속 실험) |
| `config.yaml`, `outputs/followup/deployment/` | 공통 설정, 1.2 운영 설정·보정·평가 79장 예측 |
| `weights/` | DFL 검출기 6개(장비 전이 방향 2 × seed 3)와 MANIFEST |
| `outputs/controls/v3only/retrain/` | 완결성 확인용 대조 검출기 6개 |
| `data/raw/`, `data/labels_orig/` | 학습용 데이터: 제공 원본 BMP 435장, 개발 정답 TXT 356개 |
| `data/extra_hold65/` | 추가 확인 자료: 제공 원본 3호기 BMP·TXT 65쌍(학습·보정·선택에 미사용) |
| `outputs/report12/` | 결과보고서 추가 분석 결과(`experiments/report12_*.py`) |
| `data/clean_v3/`, `data/v3tr_orig/` | 전처리 영상(`python run_all.py`가 다시 만듦) |
| `tests/` | 회귀 테스트 89개 (실행 경로·재개 보호 검사 포함) |
| `outputs/reproduction12/` | 1.2 전체 재현 실행 기록: 새 학습 `full_…`, 제출 가중치 통합 검사 `reference_…`, 비교 결과 `FULL12_COMPARISON.json`·`FULL12_TENSOR_IDENTITY.json` |
| `docs/` | 결과·검증 문서(요약, 선택 근거, 위험–자동확정 분석, 한계, 참고문헌) |
| `licenses/` | Ultralytics AGPL-3.0 |

## 7. 블라인드 처리

- 가중치 12개 안의 학습 당시 절대 경로를 패키지 상대 경로로 바꿨다.
  - 텐서는 원래 학습 결과와 비트 단위로 같다.
  - 바뀐 해시로 운영 설정과 보정 파일의 서명만 다시 했고, 보정값과 판정 결과는 그대로다(`BLIND_EXPORT.json`).
- 연구 기록 파일에 남은 원래 해시는 `BLIND_EXPORT.json`에서 새 해시와 대응시킬 수 있다.
- 1.2 전체 재현 실행 기록(로그·영수증·설정)은 가벼운 증거만 넣었고, 안의 PC 경로를 `<PACKAGE_ROOT>`로 바꿨다. 원래 해시와 바꾼 뒤 해시는 `outputs/reproduction12/EVIDENCE_EXPORT.json`에 있다. 새로 학습한 가중치 12개는 용량 때문에 넣지 않고 해시만 남겼다.

## 8. 데이터와 라이선스

- KAMP 「X-ray 검사장비 AI 데이터셋」(대회 제공)을 사용했다. 외부 영상 데이터는 쓰지 않았다. 검출기 학습 시작점으로 Ultralytics가 공개 배포한 COCO 사전학습 가중치(`data/initial/coco_yolo26s.pt`)를 썼다.
- 정답은 제공 TXT만 쓴다. 영상의 색 표시는 정답이나 특징으로 쓰지 않고 지운다.
- 검출기 구현은 Ultralytics 8.4.157(AGPL-3.0)을 따른다.
