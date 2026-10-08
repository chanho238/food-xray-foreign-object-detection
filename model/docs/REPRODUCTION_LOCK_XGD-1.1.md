# 재현 검증 실행 계약 (결과 전 고정)

목적은 새로운 검출기 선택이 아니라 제출 폴더의 실행·재학습 경로 검증이다.
DFL/Champion을 교체하거나 조리법을 조정하지 않는다.

- 별도 작업 사본은 source/data/weights/old reference만 복사하고 전처리 산출물은 새로 만든다.
- 새 virtual environment를 만들되 설치된 고정 라이브러리를 공유한다. **독립 wheel 재설치/새 OS 검증은 아니다.**
- 사본에서 `prepare → check → calibrate → verify → predict`를 실행한다.
- 예측·픽셀은 기존 봉인 reference와 비교한다. 사본의 새 출력을 기대값으로 대체하지 않는다.
- 이어서 `run_all.py full`: 동일 40 epoch·960·batch4·원본 TXT·초기값·seed17/29/43·t2 두 profile.
- historical frozen weights에서 이어 학습하지 않고 generic COCO 초기값에서 시작한다.
- 마지막 checkpoint만 사용. epoch/threshold/recipe 탐색 또는 제출 가중치 교체 없음.
- 재학습 결과의 recipe/data/seed/완료 수를 검증하고 frozen DFL와 각 seed/Fold의 검출 지표를 그대로 비교한다.
- 재학습 비트 일치를 가정하지 않는다. 단일 점수의 차이로 조리법 변경을 하지 않는다.
- 구현/좌표/출처/실행 실패는 nonzero exit로 멈춘다. 성능 차이는 숨기지 않고 별도 재현 한계로 보고한다.

고정 모델의 GPU 추론 재현, 새 가상환경의 standalone 실행, 재학습 동작/성능 재현은 서로 다른 증거다.
개발356 반복 사용과 과거 seed17 비교 모델의 환경 차이를 소급 제거했다고 주장하지 않는다.
