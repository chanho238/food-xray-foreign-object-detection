# XGD-1.2 전체 실행과 재현 범위

기존 `full`은 1.1 보정·예측 코드로 연결되어 있었다. 재현완성 패키지는 검출·정책·제출 가중치를 바꾸지 않고 이 연결을 수정했다. 이전 진입점과 README는 `docs/reproduction_previous/`에 보존한다.

## 실행 명령

```bash
pip install -r requirements.txt
python run_all.py                 # 제출 가중치 + 제출 1.2 보정으로 79장 재현
python run_all.py check           # 기존 제출 DFL 학습 계약 검증
python -m pytest -q tests -p no:cacheprovider
python run_all.py full --plan     # 단계·12개 모델·고정 정책 확인, 실행 없음
python run_all.py full            # COCO 초기값부터 12개 새 학습 → 새 1.2 보정 → 1.2 예측
python run_all.py integration12   # 제출 12개 가중치로 후반 경로 검증; 새 학습 아님
```

출력은 매번 `outputs/reproduction12/<mode>_<시각>/` 아래 새 디렉터리에 생성한다. 같은 폴더에 제출 가중치를 덮어쓰지 않는다. `runtime/`은 자료·코드를 독립적으로 복사한 실행 공간이며, `config.yaml`의 역사적 `version: XGD-1.1.0`은 기존 검출기/공통 조리법의 출처다. 실제 1.2 판정 설정은 이 공간의 `outputs/followup/deployment/CONFIG.json`이다.

## full이 실행하는 순서

| 단계 | 내용 | 검증·출력 |
| --- | --- | --- |
| prepare | 원본 435장 → v3 435장 / v3tr 356장 | 원본 SHA·전처리 픽셀 해시 |
| train | DFL 6개 + v3only 6개, 각 40epoch | COCO 초기값·seed·학습 목록·args·last.pt 해시 |
| seal_predictions | 새 12개 가중치 및 개발 원본 TXT 봉인 | RAW_COLLECTION_LOCK |
| collect | 새 가중치로 개발 356장의 view 예측 수집 | 가중치·입력·코드 서명이 맞는 신규 캐시 |
| calibrate12 | 고정 P2_bundle_6으로 다시 보정 | 신규 1.2 CONFIG/CALIBRATION, 12개 가중치·환경 서명 |
| completed_contract12 | 배치/좌표/반복 실행 및 캐시-운영 판정 일치 | COMPLETED_PIPELINE_CONTRACT |
| predict12 | 실제 FollowupAnalyzer로 평가 79장 | JSON·CSV·YOLO, 정답 미사용 |
| repeat12 | 같은 79장을 다시 판정 | 판정·검출 수 동일, 중심 차이 ≤0.05px |

`P2_bundle_6`, 점수 0.25, E0 4px, 대응 반경 6px 및 정책/품질 절차는 고정한다. 후보 선택, best epoch 선택, threshold sweep, 평가 정답 채점은 실행하지 않는다. 기존 1.1 보정값이나 제출 1.2 보정값을 새 학습 결과에 붙이지 않는다.

## 중단 후 재개

```bash
python run_all.py full --resume outputs/reproduction12/full_<실행시각>
python run_all.py integration12 --resume outputs/reproduction12/reference_<실행시각>
```

소스·입력·환경 또는 완료 산출물 해시가 다르면 재개를 거부한다. 완료 모델과 완료 단계를 건너뛰며, 미완료 예측 캐시는 입력/가중치 서명이 일치할 때만 이어 쓴다. **학습 epoch 중간에 중단된 모델은 자동으로 덮어쓰거나 완료로 처리하지 않는다.** 미봉인 중간 학습 디렉터리가 있으면 중단하고 해당 기록을 보존한다. 이 경우 새 실행 공간에서 시작하거나 별도의 재개 provenance 검토가 필요하다.

## 증거 구분과 한계

- 기본 명령의 PASS: 기존 제출 가중치·보정·1.2 예측의 재현.
- `integration12`의 PASS: 제출 가중치를 사용한 **신규 캐시 → 재보정 → 완료 계약 → 1.2 예측** 통합 검사. 12개 재학습 완료 증거가 아니다.
- `full`의 PASS: 12개 새 학습을 포함한 전체 경로 실행. `FULL12_REPORT.json`에서 모드와 `new_model_training_executed`를 확인한다. 새 가중치가 제출 가중치와 byte-identical하거나 일반화 성능이 개선됐다는 뜻은 아니다.
- 실제 실행: `full_20261006_215400_336988`(2026-10-06 21:54~23:06) PASS. 제출 가중치 대비 결과는 [FULL12_RESULT.md](FULL12_RESULT.md)에 있다.

개발 자료의 반복 사용과 일부 날짜 중복은 유지된다. 새로운 독립 정상 영상/장비/시험편 qualification이 없으므로 formal qualification은 UNQUALIFIED다. 새 학습 출력이 기존 제출본을 자동 교체하지 않는다.

관련 자료: [가중치별 lineage](../weights/REPRODUCTION_MANIFEST.json), [날짜 분리 설명](DATE_SPLIT_EXPLANATION.md), [최종 정책](FINAL_SELECTION.md), [한계](LIMITATIONS.md).
