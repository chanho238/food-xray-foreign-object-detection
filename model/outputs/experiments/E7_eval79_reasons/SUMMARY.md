# E7. 평가 79장 자동 확정 중단 원인 분해 (정답 미사용)

- 사전 등록: docs/PREREG_E7_EVAL79_REASONS.md (2026-10-06 01:12 KST) — 사후 동기의 진단. 규칙·임계값·라우팅 변경 없음.
- 해상도(역할|장비): {'development|1호기': {'352x332': 124}, 'development|2호기': {'316x332': 132}, 'development|3호기': {'576x444': 100}, 'evaluation79|1호기': {'316x332': 32}, 'evaluation79|2호기': {'316x332': 45}, 'evaluation79|3호기': {'576x444': 2}}

## E7a. 켜진 중단 조건(분석기 출력)

- 1호기|FULL_REINSPECTION: {'quality_FULL': 22, 'quality_FULL + trust_below_lambda': 8}
- 1호기|REVIEW: {'quality_REVIEW': 2}
- 2호기|ACCEPT: {'(none)': 39}
- 2호기|REVIEW: {'trust_below_lambda': 5, 'quality_REVIEW + trust_below_lambda': 1}
- 3호기|FULL_REINSPECTION: {'quality_FULL': 1, 'quality_FULL + trust_below_lambda': 1}
- 품질만이 유일한 중단 조건인 영상: {'3호기|FULL_REINSPECTION': 1, '1호기|FULL_REINSPECTION': 22, '1호기|REVIEW': 2}
- |z|가 가장 큰 품질 신호: {'3호기|Q2': 2, '2호기|Q4': 40, '2호기|Q2': 5, '1호기|Q4': 32}

## E7b. 개발 1호기 124장을 316×332로 바꿨을 때 품질 판정(배포 기준 / LOSO 기준)

| 변환 | 배포 기준 N/R/F | LOSO 기준 N/R/F | FULL 비율(배포) | 사전 기준 판정 | Q4 중앙값 | Q4 z 중앙값(배포) |
| --- | --- | --- | --- | --- | --- | --- |
| original | 123/1/0 | 119/5/0 | 0.000 | CONTROL | 0.2007 | 0.33 |
| resample_area | 0/118/6 | 0/120/4 | 0.048 | NOT_SUFFICIENT_ALONE | 0.2692 | 5.10 |
| resample_linear | 3/120/1 | 3/119/2 | 0.008 | NOT_SUFFICIENT_ALONE | 0.2590 | 4.39 |
| crop_center | 123/1/0 | 119/5/0 | 0.000 | NOT_SUFFICIENT_ALONE | 0.2004 | 0.31 |
| crop_left | 114/10/0 | 114/7/3 | 0.000 | NOT_SUFFICIENT_ALONE | 0.1870 | -0.62 |
| crop_right | 123/1/0 | 119/5/0 | 0.000 | NOT_SUFFICIENT_ALONE | 0.2007 | 0.33 |

- 원본 arm의 전처리 결과가 저장된 전처리 영상과 픽셀 단위로 같은 수: 124/124

## E7c. 신호 분포와 교차 기준 판정(기술 통계)

- dev_1호기: Q2 중앙값 -4.2725, Q4 중앙값 0.2007 (Q4 p05~p95 0.1766~0.2124)
- dev_2호기: Q2 중앙값 -4.3305, Q4 중앙값 0.1552 (Q4 p05~p95 0.0321~0.1748)
- eval_1호기: Q2 중앙값 -4.4076, Q4 중앙값 0.0859 (Q4 p05~p95 0.0443~0.1118)
- eval_2호기: Q2 중앙값 -4.3347, Q4 중앙값 0.0590 (Q4 p05~p95 0.0296~0.0954)
- dev_2호기_under_1호기_reference: {'NORMAL': 81, 'REVIEW': 19, 'FULL_REINSPECTION': 32}
- dev_1호기_under_2호기_reference: {'NORMAL': 123, 'REVIEW': 1, 'FULL_REINSPECTION': 0}
- eval_1호기_under_1호기_reference(analyzer): {'NORMAL': 0, 'REVIEW': 2, 'FULL_REINSPECTION': 30}
- eval_1호기_under_2호기_reference: {'NORMAL': 29, 'REVIEW': 3, 'FULL_REINSPECTION': 0}
- eval_2호기_under_2호기_reference(analyzer): {'NORMAL': 44, 'REVIEW': 1, 'FULL_REINSPECTION': 0}

촬영일별 중앙값(첫 결과를 본 뒤 추가한 기술 통계, 판정 기준 없음):

- dev_1호기: 20200622(6장) Q4 0.169, 20200623(36장) Q4 0.202, 20200624(36장) Q4 0.201, 20200625(12장) Q4 0.201, 20200629(4장) Q4 0.197, 20200714(25장) Q4 0.204, 20200715(5장) Q4 0.198
- dev_2호기: 20200622(6장) Q4 0.145, 20200623(36장) Q4 0.162, 20200624(34장) Q4 0.159, 20200625(6장) Q4 0.154, 20200629(18장) Q4 0.158, 20200831(4장) Q4 0.086, 20200901(28장) Q4 0.074
- eval_1호기: 20200905(15장) Q4 0.093, 20200906(6장) Q4 0.080, 20200907(11장) Q4 0.060
- eval_2호기: 20200904(3장) Q4 0.062, 20200905(36장) Q4 0.057, 20200906(6장) Q4 0.058

- 보정 해상도 검사: XGD-1.1.0 has no explicit rule that the image resolution must match the resolution of the device's calibration images; the effective-scale envelope is profile-level. Recorded as a limitation, not changed (motivated by evaluation outputs).

## 해석 제한

- How the provider produced 316x332 1호기 images (resampling, cropping or another acquisition setting) is unknown.
- Without evaluation labels, a stop cannot be called a justified block or an over-block.
- Cross-reference states describe signal similarity only; they are not evidence of a device-label error and are not used for routing.
