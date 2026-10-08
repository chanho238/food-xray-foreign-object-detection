# XGD-1.1 변경 기록

| 구분 | XGD-1.0.0 | XGD-1.1.0 |
| --- | --- | --- |
| 검출 가중치 | DFL t2 폴드 6개 | 같음(교체 없음) |
| 전처리·X8·품질 신호·임계값 값 | 봉인 값 | 같음 |
| 장비 운영 등급 | 기록만 함 | enum 집행: UNQUALIFIED·미등록·알 수 없음 → FULL, REVIEW → 자동 확정 금지 |
| 배율 범위 | 판정에 미사용 | 유효 입력 배율이 [0.95×학습 하한, 학습 상한/0.95] 밖이면 FULL |
| CRC/LTT 동점 | 순위 중간에서 자를 수 있음 | 동점 묶음 단위, 실제 수용 집합으로 상한 계산 |
| 검출 0개 | λ>0이면 REVIEW(암묵적) | 항상 REVIEW(명시) |
| 비정상 입력·보정 불일치 | NaN이 NORMAL로 흐를 수 있음 | FULL(입력·신호·메타데이터·보정 형식·호환성 서명 검사) |
| 보정 산출물 | 텍스트 등급 | enum 등급 + 확률 보장 필드 분리 + 호환성 서명(가중치·전처리·규칙·소스 해시) |

## X14 조건에서 판정 변경 수(1.0 → 1.1, X14 설계, 3 seed 합)

| 집합 | 조건(배율 방식, 열화) | 변경 |
| --- | --- | --- |
| DFL-B | 배율 under, 열화 clean | {'REVIEW->FULL_REINSPECTION': 300} |
| DFL-B | 배율 over, 열화 clean | {'ACCEPT->FULL_REINSPECTION': 99, 'REVIEW->FULL_REINSPECTION': 201} |
| DFL-B | 배율 native, 열화 clean | {'ACCEPT->FULL_REINSPECTION': 129, 'REVIEW->FULL_REINSPECTION': 171} |
| DFL-B | 배율 under, 열화 noise2 | {'REVIEW->FULL_REINSPECTION': 48} |
| DFL-B | 배율 over, 열화 noise2 | {'REVIEW->FULL_REINSPECTION': 48} |
| DFL-A | 배율 under, 열화 clean | {'REVIEW->FULL_REINSPECTION': 621, 'ACCEPT->FULL_REINSPECTION': 51} |
| DFL-A | 배율 over, 열화 clean | {'REVIEW->FULL_REINSPECTION': 430, 'ACCEPT->FULL_REINSPECTION': 242} |
| DFL-A | 배율 under, 열화 blur04 | {'REVIEW->FULL_REINSPECTION': 636, 'ACCEPT->FULL_REINSPECTION': 36} |
| DFL-A | 배율 over, 열화 blur04 | {'REVIEW->FULL_REINSPECTION': 485, 'ACCEPT->FULL_REINSPECTION': 187} |
| DFL-A | 배율 under, 열화 noise2 | {'REVIEW->FULL_REINSPECTION': 51} |
| DFL-A | 배율 over, 열화 noise2 | {'REVIEW->FULL_REINSPECTION': 51} |

정상 X8(rule) 조건의 판정은 모든 열화 조건에서 바뀌지 않았다. 바뀐 것은 진단용 강제 배율(under/over/native)뿐이다.

## 평가 79장 판정 분포

- 1.0.0: ACCEPT 39, REVIEW 8, FULL 32
- 1.1.0: ACCEPT 39, REVIEW 8, FULL 32 (영상별 판정·검출 좌표 모두 1.0.0과 같음)
- 정답이 없으므로 정확도 비교가 아니다. 분포를 보고 규칙을 바꾸지 않았다.

## 추가 실험(모델·규칙 변경 없음)

- E1: X14 저장 예측으로 1.0.0 판정 재현과 1.1.0 규칙 재채점.
- E2·E3: 강건성 예측과 채점. 이동, 위치·문맥, 흔적, 열화, 배율 격자, 일관성 신호, 비교 모델.
- E4: 근접 중복, 시험편 배치 proxy, 위치 사전확률·정답 순열 대조, 객체 조건별 미탐.
- E5: CPU 대 GPU 판정 일관성.
- E6: 데이터 프로파일.
- E7: 평가 79장 중단 원인을 정답 없이 분해하고 해상도 반사실을 시험(사후 동기, 실행 전 사전 등록 docs/PREREG_E7_EVAL79_REASONS.md).
- E8: 정상 조건 실패의 위치 기하 분류(실행 전 사전 등록 docs/PREREG_E8_FAILURE_GEOMETRY.md).
- E9: 합성 이물을 놓친 영상의 자동 확정과 seed 불일치 신호(탐색, 사후 동기, 실행 전 기록 docs/PREREG_E9_MISSED_OBJECT_BLINDSPOT.md).

## 추가된 모델(비교·대조용, 운영 교체 아님)

- 일반 YOLO26s(reg_max 1): seed 17은 9/28 학습분, seed 29·43 × 2 profile을 같은 조리법으로 새로 학습 → weights/baseline_yolo26s/.
- 흔적 무력화 없는 DFL(v3only): seed 17·29·43 × 2 profile → outputs/controls/v3only/.
- 격리 사본 재학습 DFL 6개(재현 검증용) → outputs/isolated_package/outputs/full_run/.

## 보존

- 원본 BMP·TXT·DFL 가중치·봉인 X14 기록은 바꾸지 않았다. 1.0.0 코드·산출물은 versions/XGD-1.0.0/, 중단 시점 코드는 versions/XGD-1.1-interrupted-20261005/에 있다.
