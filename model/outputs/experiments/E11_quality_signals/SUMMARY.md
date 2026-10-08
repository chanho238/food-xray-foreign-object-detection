# E11. 추가 품질 신호 진단 (채택 없음)

- 신호: Q2·Q4(운영), Q4x·Q4y·Q4aniso(잡음 상관 방향성), SBR(고/중주파 에너지 비), SHARP(경계 선명도).
- 기준: 장비별 개발 정상 영상의 다중 촬영일 기준(X12와 같은 방식). 정상 오경보는 자기 촬영일 제외(LOSO).
- 실패: 봉인된 비교의 동결 DFL P0, seed 17, 날짜·그룹 분리 설계 행.

| 신호 | 정상 오경보(|z|>3, 장비 평균) | 실패 적은 열화(≤5%)에서 경보 | 실패 많은 열화(≥20%)에서 경보 | |z|의 실패 AUROC |
| --- | --- | --- | --- | --- |
| Q2 | 0.011 | 0.776 | 0.975 | 0.806 |
| Q4 | 0.039 | 0.896 | 1.000 | 0.688 |
| Q4x | 0.034 | 0.817 | 1.000 | 0.685 |
| Q4y | 0.003 | 0.677 | 0.875 | 0.640 |
| Q4aniso | 0.006 | 0.263 | 0.580 | 0.577 |
| SBR | 0.025 | 0.486 | 0.843 | 0.736 |
| SHARP | 0.011 | 0.227 | 0.561 | 0.656 |

- 실패가 적은 열화(P0 seed17 실패율 ≤ 5%): dfl_src12|STRESS_blur04, dfl_src12|STRESS_cnoise1, dfl_src12|STRESS_cnoise2, dfl_src12|STRESS_disk1, dfl_src12|STRESS_noise2, dfl_src3_2|STRESS_aniso, dfl_src3_2|STRESS_blur04, dfl_src3_2|STRESS_cnoise1, dfl_src3_2|STRESS_cnoise2, dfl_src3_2|STRESS_disk1, dfl_src3_2|STRESS_motion3, dfl_src3_2|STRESS_noise2, dfl_src3_2|STRESS_noise4, dfl_src3_2|STRESS_resample085
- 실패가 많은 열화(≥ 20%): dfl_src12|STRESS_blur08+noise4, dfl_src12|STRESS_blur16, dfl_src12|STRESS_composition, dfl_src12|STRESS_disk2, dfl_src12|STRESS_noise4, dfl_src12|STRESS_noise8, dfl_src12|STRESS_resample05, dfl_src3_2|STRESS_blur08+noise4, dfl_src3_2|STRESS_blur16, dfl_src3_2|STRESS_composition, dfl_src3_2|STRESS_disk2, dfl_src3_2|STRESS_noise8, dfl_src3_2|STRESS_resample05

## 해석 제한

- 합성 열화이며 실제 장비 변화의 증명이 아니다. 품질 신호의 변화는 실패 확률이 아니며, 실패 확률로 쓰려면 라벨 있는 보정 근거가 필요하다.
- 이 진단으로 운영 규칙을 바꾸지 않았다.
