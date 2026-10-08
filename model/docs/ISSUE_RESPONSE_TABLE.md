# 후속 지시문(2026-10-06) 항목별 처리

처리 유형: 1 채택 / 2 trade-off 선택 / 3 완화 시나리오(채택 아님) / 4 기준선 유지·자료 부족. 표의 수치는 docs/FOLLOWUP_EXPERIMENTS.md에 있다.

| ID | 항목 | 조치 | 결과 | 유형 | 근거 |
| --- | --- | --- | --- | --- | --- |
| F01 | 놓친 이물 자동 확정(E9) | 영상 검출 완결성 확인 후보 P1/P2/P3 비교 후 선택 | 3호기 P2_bundle_6; 1·2호기 P2_bundle_6 | 1 채택 | docs/FOLLOWUP_EXPERIMENTS.md §1, outputs/followup/FINAL_SELECTION.json |
| F02 | 출력 점수와 잔여 후보 분리 | 출력 점수 0.15/0.35(P1b)와 잔여 확인(P1)을 따로 비교 | 표 참조 | 미채택 — P1_low0.05(2/2방향), P1_low0.1(2/2방향), P1_low0.15(2/2방향), P1b_score0.15(2/2방향) 관문 통과(괄호 = 통과 방향 수). 통과한 방향에서도 비용 규칙상 P2_bundle_6 선택 | docs/FOLLOWUP_EXPERIMENTS.md §1 |
| F03 | 예측 간 누락·개수·위치 불일치 | seed·view·v3only·묶음, 반경 3/6px | 표 참조 | 1 채택 | docs/FOLLOWUP_EXPERIMENTS.md §1 |
| F04 | 의심 영상 재검사 합집합 | 의심 영상만/항상 추가 view 합집합, 재보정 | 표 참조 | 미채택 — P3_always(1/2방향), P3_triggered(1/2방향) 관문 통과(괄호 = 통과 방향 수). 통과한 방향에서도 비용 규칙상 P2_bundle_6 선택 | docs/FOLLOWUP_EXPERIMENTS.md §1 |
| F05 | C3(seed 불일치)의 조건부 재평가 | 위험–자동 확정 비용 시나리오 10/50/100 | docs/RISK_COVERAGE_TRADEOFF.md | 1 채택(묶음 확인의 구성 요소) | docs/RISK_COVERAGE_TRADEOFF.md |
| F06 | 확인 범위·완결성 출력 | confirmation_scope·completeness_status·product_pass_certified 필드 | 운영 출력에 추가 | 1 채택 | src/followup_analyzer.py, src/followup_safety.py |
| F07 | 3~4px 위치 오차 분해 | 8px 진단 매칭으로 '빗나감'과 '없음' 분리(3px 기준 유지) | 실패 행 FINAL_FAILURE_ROWS.json | 1 채택(보고 지표) | outputs/followup/FINAL_FAILURE_ROWS.json |
| F08 | x/y 부호 오차 분포 | 장비·촬영일·seed·크기·위치별(E10) | 3호기 dx·dy ≈ −0.35px, 1·2호기 dx ≈ +0.9px의 일정한 치우침 | 기술 통계 | outputs/experiments/E10_localization_bias/ |
| F09 | TTA 좌표 결합 | 뒤집기(L1)·배율(L2) 중심 중앙값 | 표 참조 | 미채택 — L1_flip(1/2방향) 관문 통과(괄호 = 통과 방향 수). 통과한 방향에서도 비용 규칙상 P2_bundle_6 선택 | docs/FOLLOWUP_EXPERIMENTS.md §2 |
| F10 | 중심 편향 보정 | 원천 장비 학습 영상으로만 추정(L3, zero-shot) | 표 참조 | 4 기준선 유지(관문·위험·비용 기준 미달) | docs/FOLLOWUP_EXPERIMENTS.md §2 |
| F11 | 좌표 불확실성 신호 | view 흩어짐(L4), DFL 변 분포 진단 | DFL 분포는 보정된 중심 불확실성이 아님 | 4 기준선 유지(관문·위험·비용 기준 미달) | outputs/followup/DFL_DISTRIBUTION_DIAGNOSTIC.json |
| F12 | 합성 방법 충돌(M1/M2) | M2 ROI 정합 버전 M2v2, 짝지은 시험, 합성 점검 | ROI 어긋남 1027/1296쌍 | 1 채택(시험 방법) | outputs/followup/SYNTHESIS_GEOMETRY_PHOTOMETRY_AUDIT.json |
| F13 | 흔적 증강 강도 | 0 / 0.5배(신규 6개) / 1.0 비교 | 3호기 최종 dfl; 1·2호기 최종 dfl | 4 기준선 유지 | docs/FOLLOWUP_EXPERIMENTS.md §3 |
| F14 | 해상도 호환성 | 보정 등록부와 미등록 해상도 FULL | 등록부 밖 해상도 자동 확정 차단 | 1 채택(안전 수정) | docs/RESOLUTION_COMPATIBILITY.md |
| F15 | FULL↔REVIEW 배분 | FULL 경계 8(자동 확정 경계 유지) | 표 참조 | 4 기준선 유지(관문·위험·비용 기준 미달) | docs/FOLLOWUP_EXPERIMENTS.md §4 |
| F16 | 자동 확정 경계 완화 | REVIEW 4·5 / FULL 8, 재보정 후 열화 위험 | 표 참조 | 4 기준선 유지(관문·위험·비용 기준 미달) | docs/FOLLOWUP_EXPERIMENTS.md §4 |
| F17 | 품질 신호 필요성·추가 신호 | Q2만/Q4만, E11 추가 신호(진단) | E11: Q4가 약한 열화에 과민 | 4 기준선 유지(관문·위험·비용 기준 미달) | outputs/experiments/E11_quality_signals/ |
| F18 | 작은 보정 자료 등급 절차 | G1(촬영일 LODO), G2(분할 평가 없음) | 표 참조 | 4 기준선 유지(관문·위험·비용 기준 미달) | docs/FOLLOWUP_EXPERIMENTS.md §6 |
| F19 | LTT 절차·표본 요건 | 10점/3점/1점 Bonferroni, 고정 순서 | 확률 보장 불성립(교환가능성 미확인) | 4 기준선 유지(보고만) | outputs/followup/LTT_PROCEDURE_DIAGNOSTICS.json |
| F20 | 중복 억제 거리 | E0 2/6px | 표 참조 | 4 기준선 유지(관문·위험·비용 기준 미달) | docs/FOLLOWUP_EXPERIMENTS.md §2 |
| F21 | 고신뢰/약한 그룹 분리 | NCC ≥ 0.998 연결 성분은 분리 단위, NCC ≥ 0.98 등은 민감도 | 3호기 13장 이동으로 일부 촬영일이 두 절반에 걸침 | 1 채택(평가 설계) | outputs/followup/ANALYSIS_EXECUTION_LOCK.json |
| F22 | 선택·보정·평가 분리 | 반대 장비군 선택, 대상 장비군 날짜·그룹 분리 보정 | 선택 충돌 시 사전 규칙 | 1 채택(평가 설계) | docs/FOLLOWUP_SELECTION_CONTRACT.md |
| F23 | 불변 캐시·감시기 | 서명·완료 manifest·원자적 게시, 상태 파일만 감시 | 중단 3회(05:09 tuple/list 비교, 08:34 진단의 CPU/GPU head 불일치, 11:43 인코딩 이름)를 봉인 파일 수정 없이 래퍼로 재개 | 1 채택 | experiments/followup/common.py, outputs/followup/RESUME_AMENDMENT_01~03.json |
| F24 | 새 위험 회귀 테스트 | 잔여 후보·근접 객체·해상도·서명·고정 순서 LTT·미완료 캐시 등 | pytest 통과(로그) | 1 채택 | tests/test_followup_*.py |
| F25 | 새 의존성 설치 재현 | 기존 site-packages 없이 고정 wheel 설치 후 테스트·동결 추론 | PASS | 1 채택 | outputs/followup/reproduction/ |
| F26 | 평가 79장 최종 예측 | 최종 고정 뒤 한 번, 정답 미사용 | {'FULL_REINSPECTION': 76, 'REVIEW': 3} | 1 채택 | outputs/followup/deployment/TEST_PREDICTIONS.json |
| F27 | 제출 목록 | AGENTS.md·CLAUDE.md 제외, 개인 경로·자격 증명 검사 | READY_FOR_REVIEW(이 폴더 기준), 파일 2,914개·586.2MB, ZIP 미생성. 작업 폴더의 등록 패턴 목록(2,560개)은 실행에 필요한 tools/x14_records를 빠뜨려 이 폴더에서 바로잡았다. 모든 크기의 텍스트 파일을 같은 규칙으로 검사 | 1 채택 | outputs/followup/SUBMISSION_ALLOWLIST.json, PACKAGE_READINESS.json |
| F28 | 보고서·발표 반영 | 기존 원본은 옛 모델 기준이라 수정하지 않고 반영 자료·체크리스트 작성 | docs/REPORT_MATERIAL_XGD-1.2.md | 1 채택 | docs/REPORT_MATERIAL_XGD-1.2.md |
| F29 | 외부 자료 | 적합성·라이선스·중복 확인 가능한 외부 정상/이물 X-ray 없음 | 사용하지 않음 | 4 자료 부족 | docs/LIMITATIONS.md |

---

아래는 XGD-1.1 독립 평가 지적 대응표(역사 기록)다.
# 독립 평가 지적별 대응표

원 평가서(`../XGD_모델_독립평가_20261005.md`)는 수정하지 않았다. 상태는 네 가지 중 하나다:
수정·검증 완료 / 추가 실험으로 확인 / 가용 데이터로 확인 불가 / 근거상 지적 수정. '추가 실험으로 확인'은 실행 근거를 확보했다는 뜻이며 개선이나 shortcut 부재를 뜻하지 않는다.

| ID | 평가서 절 | 지적 | 재확인 근거 | 수정·실험과 측정 결과 | 완료 기준 | 상태 | 결과 경로 | 남은 한계 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E01 | §1 | '임의 새 장비 보장·모든 실패 감지·자동 확정 오류율 항상 5% 이하' 표현은 근거 없음 | README·config의 주장 문구 대조 | 주장을 'within-provider 경험적 보증'으로 제한하고 CRC 정의(전체 위험)·N/A 규칙을 문서화 | 과장 문구 제거·정의 명시 | 근거상 지적 수정 | README.md, docs/FINAL_SUMMARY.md, config.yaml(crc.risk_definition) | 외부 독립 검증 없음 |
| E02 | §1 | 검토자는 검출기를 다시 실행하지 않았음(저장 기록 기반 PASS) | 이번에 GPU로 직접 재실행 | X14 봉인 예측과 비트 단위 재현, 기존 기준값과 자체 재현(verify), 격리 사본 실행 | VERIFY_PASS·격리 재현 PASS | 수정·검증 완료 | outputs/validation/VERIFY_REPORT.json, outputs/experiments/resume/REPRODUCTION_REPORT.json | 같은 GPU·드라이버에서의 재현 |
| E03 | §1 | 전처리 캐시 168장만 포함(결함 아님) | prepare가 435장을 재생성하고 픽셀 해시 대조 | 변경 없음(설계 확인) | PREPROCESS_REPORT 일치 | 근거상 지적 수정 | outputs/validation/PREPROCESS_REPORT.json | - |
| E04 | §2·§10 | 서로 다른 검출기의 동일 조건 비교 부족(F1 없음) | 4개 구성 비교는 같은 DFL의 운영 방식 차이였음 | 같은 TXT·전처리·조리법·t2 분할·seed 17/29/43의 YOLO26s(reg_max 1)와 DFL 비교(X8·960 두 크기); X8 3px F1(YOLO26s → DFL): 3호기 0.923 → 0.988, 1·2호기 0.996 → 0.997 | 3 seed 비교표·F1(3/5px·IoU0.5) | 추가 실험으로 확인 | outputs/experiments/E3_scoring/RESULTS.json(controls.baseline) | seed 17 YOLO는 9/28 학습분(같은 조리법); DFL은 이미 선택된 모델이라 사후 비교 |
| E05 | §2 | F1·IoU 지표 부재, '정확도 99%' 단일 표현 위험 | F1을 3px/5px/IoU0.5로 분리 계산 | P/R/F1(3px·5px·IoU0.5), pFROC3, AP50(101점, mAP 아님) 동시 보고 | 지표별 분리 표 | 수정·검증 완료 | docs/FINAL_VALIDATION_REPORT.md, docs/RUBRIC_EVIDENCE.md | IoU F1은 mAP가 아님 |
| E06 | §2 | 독립 홀드아웃·외부 검증 없음 | 홀드아웃 65 원본 TXT 바이트 출처 미인증, 평가79 정답 미사용 | 독립 보정 설계(P-IND-strict)와 과거→미래(P-TIME)로 내부 검증 강화 | 설계 분리·결과 보고 | 가용 데이터로 확인 불가 | outputs/experiments/E3_scoring/RESULTS.json | 외부 장비·시험편·정상 제품 자료 필요 |
| E07 | §3 | 최종 DFL의 이물 크기·가장자리·형상·대비별 분석 부족 | 과거 표는 다른 모델 | 최종 DFL 3 seed의 객체별 미탐을 크기·제품 경계 거리·대비 대리지표·박스 종횡비·장비 구간으로 집계(표본 수 표시) | 구간별 표본 수와 미탐률 | 추가 실험으로 확인 | outputs/experiments/E4_audit/RESULTS.json(condition_breakdown) | 재질·밀도 정답 없음 — 대비는 영상 대리지표 |
| E08 | §3 | 색 표시 shortcut이 없다는 증명은 아님 | 가짜 흔적 학습만으로 제거 완료라 할 수 없음 | 흔적만 있는 자리·흔적 없는 이물·전처리 손상 시험과 흔적 무력화 없는 DFL 대조(3 seed) | 사전 기준 판정 | 추가 실험으로 확인 | outputs/experiments/E3_scoring/RESULTS.json | 3호기: 구별 불가: 두 모델 모두 경보 0, 사전 기준 미충족; 1·2호기: 구별 불가: 두 모델 모두 경보 0, 사전 기준 미충족 |
| E09 | §3 | 전처리 효과의 DFL 단독 대조 없음 | 과거 비교는 P2·seed 결합이 함께 바뀜 | 같은 DFL 조리법에서 학습 영상만 v3tr↔v3로 바꾼 대조 학습(3 seed × 2 profile) | 대조 학습 완료·비교 | 추가 실험으로 확인 | outputs/controls/v3only/, outputs/experiments/resume/CONTROL_LINEAGE.json | 합성 시험 기반 |
| E10 | §3 | 외부 초기 모델 출처·버전·라이선스 | COCO 초기값과 Ultralytics 사용 | 출처·버전·AGPL 고지·검증된 인용 정리 | 고지 문서 | 수정·검증 완료 | docs/THIRD_PARTY_AND_DATA_NOTICE.md, docs/REFERENCES.md, licenses/ | - |
| E11 | §3 | 제출물의 소속 식별 정보·개인 경로 | 기록에 로컬 경로가 남을 수 있음 | 출력은 상대 경로; weights/MANIFEST.json의 개인 경로 24곳을 상대 표기로 바꿈; preflight가 포함 대상 텍스트 파일의 자격 증명·홈 디렉터리 절대 경로·평가 정답 존재를 검사하고 발견 시 비정상 종료 | preflight 통과 | 수정·검증 완료 | outputs/experiments/resume/SUBMISSION_FILE_MANIFEST.json | 과거 가중치 내부 학습 인자에 로컬 경로 문자열(실행 미참조) |
| E12 | §3 | ACCEPT는 제품 합격이 아님, 장당 FP 정의 | 정상 제품 0장 | 모든 출력·문서에 'ACCEPT = 검출 위치 자동 확정' 명시, 검출 0개는 항상 REVIEW | 출력 필드·README 일치 | 수정·검증 완료 | src/xgd_analyzer.py(detections_confirmed), README.md | 정상 제품 특이도 평가 불가 |
| E13 | §4 | X8 검출 개선은 근거가 강함(같은 가중치) | X14 저장 예측 재채점 | 3px 0.940→0.988, FP/장 0.170→0.037 | 검토 수치 재현 | 추가 실험으로 확인 | outputs/experiments/E1_rules_x14/RESULTS.json | 물리 배율 아님 |
| E14 | §4 | P90/P95는 8px 안 매칭만 대상 | FN·매칭률 미병기 | P90와 함께 매칭률·FN·미탐 포함 2/3px 초과율 보고 | 모든 표에 병기 | 수정·검증 완료 | experiments/lib.py(detection_metrics), docs/FINAL_VALIDATION_REPORT.md | - |
| E15 | §4 | X8은 물리적 배율 보정이 아님 | imgsz/max(w,h) 정의 | config·README·출력에 '네트워크 입력 유효 배율' 명시 | 표현 정정 | 근거상 지적 수정 | config.yaml(scale_policy.meaning) | 물리 배율·pixel pitch 자료 없음 |
| E16 | §5.1 | dfl_src3_2는 2호기 32장을 학습(완전 미학습 아님) | t2 분할 확인(학습 2호기 32장 = 8/31·9/1 촬영, 보류 2호기 100장 = 6월 촬영) | profile 설명을 '1호기 미학습, 2호기 다른 날짜'로 정정 | config·README 일치 | 수정·검증 완료 | config.yaml, README.md | - |
| E17 | §5.1 | 새 장비는 안전 보류는 가능하나 생산적 자동 운영 보장 아님 | 보정 없으면 FULL | 문서에 명시(미등록·보정 부족 → FULL) | 표현 정정 | 근거상 지적 수정 | README.md | 새 장비마다 라벨 보정 자료 필요 |
| E18 | §5.2 | CRC 5%는 P(ACCEPT∧실패)이지 P(실패/ACCEPT)가 아님 | 3호기 3 seed: 조건부 위험·실패 포착 재계산 | 분모별 지표 분리: 3호기 전체 위험 0.030, 실패 포착 0.150(3 seed 평균) | 분모 명시 | 수정·검증 완료 | outputs/experiments/E1_rules_x14/RESULTS.json | 교환가능성 가정의 기대 위험 |
| E19 | §5.2 | 운영 seed17 3호기 실패 2장이 CRC 통과(신뢰도 0.5654·0.6316) | X14 저장 예측으로 재현 | 001_20200623_163222(9): 신뢰도 0.6316 ≥ λ 0.4887 → ACCEPT; 001_20200629_082834(2): 신뢰도 0.5654 ≥ λ 0.4976 → ACCEPT | 검토 수치 재현 | 추가 실험으로 확인 | outputs/experiments/E1_rules_x14/RESULTS.json, outputs/experiments/E8_failure_geometry/RESULTS.json | 고신뢰도 오판 방어 미해결 — E8: 3호기 실패 11장(3 seed) 중 11장은 예측이 정답 중심에서 3.04~4.02px 떨어진 위치 오차; 서로 다른 영상 8장 중 3장은 2개 이상 seed에서 반복; 1·2호기 실패 8장(3 seed) 중 5장은 예측이 정답 중심에서 3.06~3.72px 떨어진 위치 오차, 3장은 같은 영상(002_20200623_123055(5))의 반복 오탐(정답에서 약 24~25px); 서로 다른 영상 3장 중 3장은 2개 이상 seed에서 반복 |
| E20 | §5.3 | LTT α0.05 미성립, 3호기 분할 위험 초과율 22/29% | 보정 산출물의 분할 평가 | 확률 보장 필드 분리(preconditions_verified=false) | 주장 정정 | 가용 데이터로 확인 불가 | outputs/calibration/crc_*.json | 교환가능성·독립 표본 부족 |
| E21 | §5.3 | 3호기 촬영일 5개 — 반복 분할은 독립 표본이 아님 | C(5,2)=10, C(7,3)=35 | 분할 평가에 distinct_halves 기록, 독립 표본처럼 쓰지 않음 | 표현 정정 | 근거상 지적 수정 | src/xgd_analyzer.py(crc_split_assessment) | - |
| E22 | §5.3 | QUALIFIED는 경험적 등급, X14는 탐색 | 등급 enum과 확률 보장 분리 | operating_grade·probability_guarantee 별도 필드 | 출력 일치 | 수정·검증 완료 | src/xgd_analyzer.py | 외부 인증 아님 |
| E23 | §6 | 위치·문맥 의존성 미입증(3호기 GT x 범위 좁음) | 제품 기준 GT 중심 x 0.25~0.38(1·3호기) | 3호기 이동 M1 0.990/원위치 0.989, M2 0.517/0.919; 1·2호기 이동 M1 0.999/원위치 0.998, M2 0.773/0.964 | 사전 기준(두 방법 하락 ≤ 5%p) | 추가 실험으로 확인 | outputs/experiments/E3_scoring/RESULTS.json(R2a·R2b·R2c) | 3호기: 판단 불가(합성 방법 간 결론 불일치); 1·2호기: 판단 불가(합성 방법 간 결론 불일치) |
| E24 | §6 | Translation equivariance 미검증 | 이동량 대비 중심 변화 표 없음 | 3호기 14개 이동: 짝지은 중심 변위 P95 중앙값 0.709px, 최악 P95 0.861px(R1_0_2), 3px 검출률 최저 0.973(정상 0.988); 1·2호기 14개 이동: 짝지은 중심 변위 P95 중앙값 0.568px, 최악 P95 0.761px(R1_-1_-1), 3px 검출률 최저 0.996(정상 0.998) | 고정 14개 이동 결과 | 추가 실험으로 확인 | outputs/experiments/E3_scoring/RESULTS.json(R1_*) | 합성 이동(replicate 경계) |
| E25 | §6 | 장비 전이 비대칭(표본·학습 범위 차이) | 1·2→3호기와 3·2→1·2호기는 조건이 다름 | 장비군별 결과를 따로 보고하고 같은 날 다른 장비 시험편 배치 유사성(proxy)을 감사 | 분리 보고 | 가용 데이터로 확인 불가 | outputs/experiments/E4_audit/RESULTS.json(unproven_same_date_cross_device_layout_pairs) | 같은 날짜 다른 장비 정답 배치 일치 쌍 1792개(관련 영상 {'2호기': 96, '1호기': 86, '3호기': 96}; 시험편 공유 가능성, 미인증) |
| E26 | §6 | 운영 범위가 좁음(약한 열화도 FULL) | 3호기 흐림σ0.4 FULL 100% | 3호기 열화 16조건 평균 FULL 0.963, 검출률이 0.95 이상인데도 FULL 100%인 조건: cnoise1, disk1; 1·2호기 열화 10조건 평균 FULL 0.936, 검출률이 0.95 이상인데도 FULL 100%인 조건: aniso, cnoise1, disk1, motion3 | 조건별 coverage·보류 부담 보고 | 추가 실험으로 확인 | outputs/experiments/E3_scoring/RESULTS.json | 과차단 완화는 검증 자료 없이 시도하지 않음 |
| E27 | §6 | target 장비 threshold/fail-safe 부분 작동(포착 15%, seed17 2/2 통과) | E1에서 재현 | 이동·배율·seed 일관성 신호 3개를 사전 기준으로 평가: 사전 채택 기준을 충족한 후보 없음 — 3호기 판단 불가(주 설계에서 자동 확정된 실패 없음); 3 seed 전체 실패 중 신호가 표시한 수 C1 0/11, C2 1/11, C3 0/11 / 1·2호기 채택 기준 미충족(자동 확정된 실패 포착 0/3, 0/3, 0/3); 3 seed 전체 실패 중 신호가 표시한 수 C1 0/8, C2 0/8, C3 0/8. 합성 놓침 탐색(E9): 3호기(진단 설계, 흔적 없는 M2 합성 이물): 자동 확정 179장 중 110장 실패, FN 위험 0.367 대 FP 위험 0.023; seed 불일치(C3)는 M2 조건의 실패 영상 0.514~0.766를 표시하지만 정상 영상도 0.363~0.479를 표시; 1·2호기(독립 보정, 흔적 없는 M2 합성 이물): 자동 확정 144장 중 69장 실패, FN 위험 0.103 대 FP 위험 0.004; seed 불일치(C3)는 M2 조건의 실패 영상 0.473~0.883를 표시하지만 정상 영상도 0.188~0.401를 표시 | 사전 채택 기준(i)(ii)(iii) | 추가 실험으로 확인 | outputs/experiments/E3_scoring/SAFETY_SIGNALS.json | 자동 채택 없음 — 고신뢰도 오판 방어 미해결 |
| E28 | §6 | acquisition-domain shift 일부 개선 + 보류 방어 | 기존 4종 열화 | 상관 잡음·원판/운동/비등방 PSF·배율×흐림×잡음 격자 추가, 조건×seed 실제 최저 별도 | 조건별·seed별·실제 최저 | 추가 실험으로 확인 | outputs/experiments/E3_scoring/RESULTS.json(true_worst_condition_seed) | 합성 조건은 실제 장비 변화의 증명이 아님 |
| E29 | §6.1 | '최악 seed 0.960'은 조건별 최악의 평균(실제 최저 0.9133) | README 문구 대조 | 평균·조건별 최악·전체 최저를 분리 | 표현 정정 | 근거상 지적 수정 | docs/FINAL_VALIDATION_REPORT.md | - |
| E30 | §6.1 | '열화에서도 오류 0%'는 자동 확정 0을 뜻함(조건부 위험 N/A) | ACCEPT 0이면 N/A | decision_metrics에서 N/A 처리, 보류 부담 병기 | 표현 정정 | 수정·검증 완료 | experiments/lib.py | - |
| E31 | §6.2 | under 진단에서 1·2호기 ACCEPT 내부 실패율 18.4%·100% | E1 재현 | seed 17: ACCEPT 38, 실패 7; seed 29: ACCEPT 5, 실패 5; seed 43: ACCEPT 8, 실패 8 → v1.1은 배율 범위 밖 FULL | 진단과 운영 분리 | 수정·검증 완료 | outputs/experiments/E1_rules_x14/RESULTS.json | 진단 조건은 운영 성능이 아님 |
| E32 | §7.1 | 3호기·1호기 모든 영상 이물 3개, 위치 좁음 | 데이터 프로파일 | 개수·위치 분포 공개, 위치 사전확률 대조·정답 순열 대조·위치 sweep; 학습 위치 중앙값만 찍는 대조의 3px 검출률 3호기 0.000, 1·2호기 0.004, 다른 영상 정답과 짝지은 순열 대조 3호기 0.021, 1·2호기 0.075 → 예측은 영상별 내용에 따름(위치 shortcut 부재의 증명은 아님) | 분포·대조 결과 공개 | 가용 데이터로 확인 불가 | outputs/experiments/E6_data_profile/RESULTS.json, outputs/experiments/E4_audit/RESULTS.json | 넓은 위치·다양한 개수 자료 필요 |
| E33 | §7.2 | 시험편 분리 미인증(physical_specimen_disjoint_certified false) | 물리 ID 없음 | 근접 중복 탐색·배치 proxy로 감사 | proxy 결과 공개 | 가용 데이터로 확인 불가 | outputs/experiments/E4_audit/RESULTS.json | 물리적 시험편 ID 필요 |
| E34 | §7.2 | 실제 학습은 validation_split.json t2를 읽음 | 학습 목록과 t2 대조 | 학습 목록·계보 검사(CONTROL_LINEAGE) | 목록 일치 | 수정·검증 완료 | outputs/experiments/resume/CONTROL_LINEAGE.json, outputs/validation/TRAIN_CHECK.json | - |
| E35 | §7.2 | X14 품질 기준이 평가 절반의 무라벨 통계를 봄 | LOSO 설계 | P-IND-strict: 품질 기준·λ·등급을 반대 절반만으로 | 독립 보정 결과 | 추가 실험으로 확인 | outputs/experiments/E3_scoring/RESULTS.json | 절반 50장 수준이라 등급 미달이 많음 |
| E36 | §7.2 | 홀드아웃65·평가79 미채점 | 출처 미인증·정답 미사용 | 변경 없음(규칙 유지) | 정답 읽기 0회 기록 | 가용 데이터로 확인 불가 | outputs/experiments/resume/EXECUTION_SEAL.json | 독립 성능 증거 부족 |
| E37 | §7.2 | 개발 자료 반복 사용에 따른 선택 과적합 | 반복 분석 이력 | 실행 봉인·노출 이력 기록, 독립 확증이라 부르지 않음 | 기록 | 가용 데이터로 확인 불가 | outputs/experiments/resume/EXECUTION_SEAL.json | 새 독립 자료 필요 |
| E38 | §7.2 | 바이트 해시만 검사(이동·회전·재촬영 유사성 미검사) | dHash·NCC(±4px·±3°·0.9~1.1배) 탐색 | 후보 25662쌍 → NCC ≥ 0.98 근접 쌍 11841개; profile별 학습↔보류 근접 쌍 3호기: 0쌍(보류 영상 0장 제외 시 100장 3px 검출률 0.988), 1·2호기: 1116쌍(보류 영상 93장 제외 시 131장 3px 검출률 0.997) | 근접 쌍 제외 부분집합 재채점 | 추가 실험으로 확인 | outputs/experiments/E4_audit/RESULTS.json | 영상 격자 진단이며 물리적 재촬영 식별은 아님 |
| E39 | §8 | decide()가 qualification을 읽지 않음 | UNQUALIFIED·높은 신뢰도 → 1.0 ACCEPT 재현 | 등급 enum 집행(UNQUALIFIED·미등록 → FULL, REVIEW → 자동 확정 금지) | 회귀 테스트 | 수정·검증 완료 | tests/test_safety.py | - |
| E40 | §8 | operating_envelope_valid에 배율 범위 없음 | under/over/native 진단에서 자동 확정 발생 | 유효 입력 배율 [0.95×하한, 상한/0.95] 집행(3호기 X8 1568 통과) | 회귀 테스트 | 수정·검증 완료 | tests/test_safety.py | - |
| E41 | §8 | CRC 동점 미처리(25장 반례 3.85%) | 1.0 함수로 반례 재현 | 동점 묶음 처리·실제 수용 집합으로 상한 계산(LTT 포함) | 회귀 테스트 | 수정·검증 완료 | tests/test_safety.py | - |
| E42 | §8 | 검출 0개 명시적 차단 없음 | λ=0·검출 0 → 1.0 ACCEPT | 검출 0개는 항상 REVIEW | 회귀 테스트 | 수정·검증 완료 | tests/test_safety.py | - |
| E43 | §8 | 수정 후 새 버전·재계산 필요 | 규칙 변경 | XGD-1.1.0 버전, 보정 산출물 재생성(호환성 서명), 판정 재계산·변경 수 기록 | 버전·재생성 | 수정·검증 완료 | outputs/calibration/, docs/CHANGELOG_XGD-1.1.md | - |
| E44 | §9 | 평가 79장 자동 확정 49.4%, 원인(해상도·품질) 미분리 | 정답 없음 — 분석기 출력의 중단 조건으로 분해 | 새 규칙 판정 분포 ACCEPT 39, REVIEW 8, FULL 32(1.0과 영상별 동일); E7: 1호기 FULL 30·REVIEW 2는 배율·등급 통과 후 품질 gate(Q4)로 중단, 평가 1호기는 316×332·Q4 0.086(개발 1호기 352×332·0.201); 개발 1호기 316 리샘플 반사실 FULL 0.048, 0.008 → 해상도 변환만으로는 불충분(사전 기준) | 중단 조건 분해·반사실(사전 등록) | 추가 실험으로 확인 | outputs/test_predictions.json, outputs/experiments/E7_eval79_reasons/RESULTS.json | 정답·현장 검수 없이는 과차단/정당 차단 구분 불가; 보정 해상도 일치 규칙 없음 |
| E45 | §9 | 사람 재검사 처리량·정확도 미검증 | - | 실제 추론 시간 측정 + 가정 기반 작업 시간 시나리오(가정 명시) | 측정/가정 분리 | 가용 데이터로 확인 불가 | outputs/experiments/resume/OPERATIONAL_TIMING.json | 현장 검수 자료 필요 |
| E46 | §10 | 새 발명이 아니라 결합·검증의 기여로 표현 | - | 인용 확인 후 기여 범위 정정 | 문서 | 근거상 지적 수정 | docs/REFERENCES.md, README.md | 타 팀 제출물을 보지 않아 유일성 판단 불가 |
| E47 | 지시문 §7.6 | 다른 장치의 수치 허용오차·판정 변경 | 다른 GPU 없음 | 같은 가중치의 CPU 추론과 GPU 결과 비교(E5) | 연속 차이·이산 변경 수 | 추가 실험으로 확인 | outputs/experiments/E5_device_tolerance/RESULTS.json | 다른 GPU 모델 미검증 |
| E48 | 지시문 §7.6 | 재학습 경로 동작·성능 | - | 격리 사본에서 같은 조리법 6개 재학습 후 동결 가중치와 비교 | 재학습 완료·비교 | 추가 실험으로 확인 | outputs/experiments/resume/REPRODUCTION_REPORT.json | 비트 일치 기대하지 않음 |

상태별 개수: {'근거상 지적 수정': 7, '수정·검증 완료': 17, '추가 실험으로 확인': 16, '가용 데이터로 확인 불가': 8}
