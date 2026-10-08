# 사용자 명세의 누락 control 구현 보완

원 사용자 명세에 포함된 object removal/sham/background controls를 실행 준비 과정에서
다시 확인했다. 초기 첨부 runner의 same-location 재삽입은 합성 generator 대조이며,
**배경에만 적용하는 sham inpaint**를 대체하지 못한다. 이 누락을 별도 runner로 채운다.

- all-object removed: TXT 박스+3px을 Telea로 제거한다. 합성 영상의 GT는 빈 집합이다.
  원본 TXT를 수정하거나 빈 original 라벨을 생성하지 않는다. 실제 정상 제품 자료로 부르지 않는다.
- sham: 원래 객체를 보존하고, 객체/표시에서 떨어진 제품 내부의 2개 배경 창만 같은 Telea로 처리한다.
- object-only context ablation: TXT 객체 창+8px은 보존하고 그 밖은 영상 median으로 채운다.

동결 DFL 2profile×3seed, 같은 X8/score/E0/top30으로 비교하며 gate/weight/threshold를 바꾸지 않는다.
이미 E1과 일부 고정 R1/R3 예측이 생성된 뒤의 구현 보완임을 공개한다. 결과가 좋은 attack을 고르는
탐색은 하지 않는다. 객체 제거는 GT=0이므로 recall/pFROC/P90을 N/A로 보고 FP와 판정 부담을 읽는다.
이 구현·보고 보완은 기존 detector 연구의 재개나 새로운 risk 후보가 아니다.

원 EXECUTION_SEAL은 그대로 두고 extra runner 및 현재 scorer/report hash를 별도
CONTROL_COMPLETION_LOCK.json에 저장한다. 기존 예측 cache의 source seal은 바꾸지 않는다.
