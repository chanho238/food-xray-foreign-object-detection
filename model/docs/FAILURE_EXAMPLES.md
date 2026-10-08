# 운영 seed17 실제 FN/FP 사례

초록 = TXT GT, 빨강 = score≥.25 예측. 원본 좌표로 표시한 뒤 3배 확대했다.

![001_20200623_163222(9) FN=1, FP=1](../outputs/experiments/E4_audit/examples/dfl_src12_001_20200623_163222(9).png)
![001_20200629_082834(2) FN=1, FP=1](../outputs/experiments/E4_audit/examples/dfl_src12_001_20200629_082834(2).png)
![002_20200623_123055(5) FN=0, FP=1](../outputs/experiments/E4_audit/examples/dfl_src3_2_002_20200623_123055(5).png)
![002_20200624_123122(6) FN=1, FP=1](../outputs/experiments/E4_audit/examples/dfl_src3_2_002_20200624_123122(6).png)

<!-- FOLLOWUP_FINAL_UPDATE -->
# XGD 후속 실험 결과

실행 시각: 2026-10-06T11:43:36.719899+09:00. 최종 서명: `63f7be983b9666d98ea104a05740d2bc9f3e0df85c0ded3f1060b4d68ffb4270`. 기존 1.1 산출물은 versions/XGD-1.1.0과 기존 outputs에 보존했다.

| profile | family / policy | R3 baseline→selected | F1 baseline→selected | FP/img baseline→selected | worst R3 | P90 baseline→selected |
|---|---|---|---|---|---|---|
| dfl_src12 | dfl / P2_bundle_6 | 0.9878→0.9878 | 0.9878→0.9878 | 0.0367→0.0367 | 0.9833 | 2.166→2.166 |
| dfl_src3_2 | dfl / P2_bundle_6 | 0.9975→0.9975 | 0.9968→0.9968 | 0.0119→0.0119 | 0.9970 | 1.952→1.952 |
| profile | coverage | joint risk | conditional risk | REVIEW | FULL | cost50 |
|---|---|---|---|---|---|---|
| dfl_src12/17/baseline | 0.3700 | 0.0100 | 0.0270 | 0.0200 | 0.6100 | 1.9500 |
| dfl_src12/29/baseline | 0.3200 | 0.0200 | 0.0625 | 0.0700 | 0.6100 | 2.1000 |
| dfl_src12/43/baseline | 0.3600 | 0.0200 | 0.0556 | 0.0300 | 0.6100 | 2.0600 |
| dfl_src12/17/selected | 0.3100 | 0.0100 | 0.0323 | 0.0800 | 0.6100 | 2.0100 |
| dfl_src12/29/selected | 0.3200 | 0.0200 | 0.0625 | 0.0700 | 0.6100 | 2.1000 |
| dfl_src12/43/selected | 0.3600 | 0.0200 | 0.0556 | 0.0300 | 0.6100 | 2.0600 |
| dfl_src3_2/17/baseline | 0.2679 | 0.0089 | 0.0333 | 0.0223 | 0.7098 | 2.2411 |
| dfl_src3_2/29/baseline | 0.2768 | 0.0089 | 0.0323 | 0.0134 | 0.7098 | 2.2321 |
| dfl_src3_2/43/baseline | 0.2723 | 0.0089 | 0.0328 | 0.0179 | 0.7098 | 2.2366 |
| dfl_src3_2/17/selected | 0.2634 | 0.0089 | 0.0339 | 0.0268 | 0.7098 | 2.2455 |
| dfl_src3_2/29/selected | 0.2768 | 0.0089 | 0.0323 | 0.0134 | 0.7098 | 2.2321 |
| dfl_src3_2/43/selected | 0.2723 | 0.0089 | 0.0328 | 0.0179 | 0.7098 | 2.2366 |

원본 TXT는 primary GT다. 8px 진단 매칭은 미검출과 3px 위치 실패를 분해할 뿐 성공 기준을 바꾸지 않는다. 같은 seed/영상 반복은 독립 표본이 아니다. 합성 donor/recipient는 날짜·보정 역할을 넘을 수 있으며 추가 독립 표본으로 세지 않는다. 고신뢰 이미지 그룹은 실제 시험편 ID를 인증하지 않는다. 이 pipeline의 실제 정상 제품 검증 0장, qualified 외부 독립 장비/시험편 자료 부재, 반복 개발 노출로 formal qualification=UNQUALIFIED다. ACCEPT는 검출 위치 확인만 의미하며 product pass/completeness 보장이 아니다.

후속 근거: FOLLOWUP_EXPERIMENTS.md → FINAL_SELECTION.md → RISK_COVERAGE_TRADEOFF.md → RESOLUTION_COMPATIBILITY.md. 숫자는 기존 역사 결과와 합산하지 않는다.
