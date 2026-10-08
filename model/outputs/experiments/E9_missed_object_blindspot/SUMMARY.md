# E9. 놓친 이물의 자동 확정(탐색, 사후 동기)

- 사전 기록: docs/PREREG_E9_MISSED_OBJECT_BLINDSPOT.md (2026-10-06 01:49 KST). 규칙·임계값 변경 없음, C3 채택 없음.

## dfl_src12

| 조건 | 설계 | ACCEPT(3 seed 합) | 그중 실패 | FN 위험(평균) | FP 위험(평균) | C3 표시: 실패 영상 | C3 표시: 정상 영상 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| clean | P-IND-strict | 0 | 0 | 0.000 | 0.000 | 0/11 | 0/289 |
| clean | P-IND-deployment-grade | 237 | 9 | 0.030 | 0.030 | 0/11 | 0/289 |
| R2f_free_M1 | P-IND-strict | 0 | 0 | 0.000 | 0.000 | 8/19 | 10/281 |
| R2f_free_M1 | P-IND-deployment-grade | 220 | 17 | 0.057 | 0.033 | 8/19 | 10/281 |
| R2f_free_M2 | P-IND-strict | 0 | 0 | 0.000 | 0.000 | 78/137 | 78/163 |
| R2f_free_M2 | P-IND-deployment-grade | 179 | 110 | 0.367 | 0.023 | 78/137 | 78/163 |
| R2a_move_M1_0 | P-IND-strict | 0 | 0 | 0.000 | 0.000 | 2/10 | 4/290 |
| R2a_move_M1_0 | P-IND-deployment-grade | 210 | 6 | 0.020 | 0.017 | 2/10 | 4/290 |
| R2a_move_M2_0 | P-IND-strict | 0 | 0 | 0.000 | 0.000 | 74/144 | 67/156 |
| R2a_move_M2_0 | P-IND-deployment-grade | 162 | 114 | 0.380 | 0.013 | 74/144 | 67/156 |
| R2a_same_M2_0 | P-IND-strict | 0 | 0 | 0.000 | 0.000 | 1/18 | 2/282 |
| R2a_same_M2_0 | P-IND-deployment-grade | 181 | 7 | 0.023 | 0.023 | 1/18 | 2/282 |
| R2c_context_M2 | P-IND-strict | 0 | 0 | 0.000 | 0.000 | 95/124 | 76/176 |
| R2c_context_M2 | P-IND-deployment-grade | 173 | 97 | 0.323 | 0.013 | 95/124 | 76/176 |
| R2g_mark_M2 | P-IND-strict | 0 | 0 | 0.000 | 0.000 | 62/99 | 73/201 |
| R2g_mark_M2 | P-IND-deployment-grade | 168 | 80 | 0.267 | 0.023 | 62/99 | 73/201 |

## dfl_src3_2

| 조건 | 설계 | ACCEPT(3 seed 합) | 그중 실패 | FN 위험(평균) | FP 위험(평균) | C3 표시: 실패 영상 | C3 표시: 정상 영상 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| clean | P-IND-strict | 143 | 3 | 0.004 | 0.004 | 0/8 | 0/664 |
| clean | P-IND-deployment-grade | 571 | 8 | 0.007 | 0.012 | 0/8 | 0/664 |
| R2f_free_M1 | P-IND-strict | 144 | 5 | 0.007 | 0.004 | 2/10 | 4/662 |
| R2f_free_M1 | P-IND-deployment-grade | 545 | 10 | 0.010 | 0.012 | 2/10 | 4/662 |
| R2f_free_M2 | P-IND-strict | 144 | 69 | 0.103 | 0.004 | 99/194 | 120/478 |
| R2f_free_M2 | P-IND-deployment-grade | 467 | 161 | 0.237 | 0.013 | 99/194 | 120/478 |
| R2a_move_M1_0 | P-IND-strict | 147 | 2 | 0.003 | 0.003 | 0/8 | 0/664 |
| R2a_move_M1_0 | P-IND-deployment-grade | 547 | 7 | 0.006 | 0.010 | 0/8 | 0/664 |
| R2a_move_M2_0 | P-IND-strict | 104 | 37 | 0.055 | 0.003 | 144/163 | 204/509 |
| R2a_move_M2_0 | P-IND-deployment-grade | 366 | 125 | 0.185 | 0.013 | 144/163 | 204/509 |
| R2a_same_M2_0 | P-IND-strict | 134 | 3 | 0.004 | 0.004 | 1/15 | 2/657 |
| R2a_same_M2_0 | P-IND-deployment-grade | 496 | 11 | 0.012 | 0.015 | 1/15 | 2/657 |
| R2c_context_M2 | P-IND-strict | 127 | 25 | 0.037 | 0.000 | 107/123 | 169/549 |
| R2c_context_M2 | P-IND-deployment-grade | 455 | 94 | 0.137 | 0.018 | 107/123 | 169/549 |
| R2g_mark_M2 | P-IND-strict | 132 | 51 | 0.076 | 0.007 | 79/167 | 95/505 |
| R2g_mark_M2 | P-IND-deployment-grade | 468 | 126 | 0.182 | 0.021 | 79/167 | 95/505 |

## 해석 제한

- 합성 이물(특히 M2)은 실제 새 이물 분포의 증거가 아니다. C3는 같은 학습 자료의 seed 간 불일치이며 독립 검출기가 아니다.
- 이 결과로 운영 규칙을 바꾸지 않았다.
