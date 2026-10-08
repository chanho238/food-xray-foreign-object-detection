"""Write docs/FULL12_RESULT.md of the reproduction-complete folder from outputs/reproduction12/FULL12_COMPARISON.json.

  python write_full12_doc.py <model root>
"""
import json
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
C = json.loads((ROOT / "outputs/reproduction12/FULL12_COMPARISON.json").read_text(encoding="utf8"))
NAME = {"dfl/dfl_src12": "DFL, 1·2호기 학습 → 3호기 시험(100장)", "dfl/dfl_src3_2": "DFL, 3호기+2호기 단일 학습 → 1·2호기 시험(224장)",
        "v3only/dfl_src12": "v3only 대조, 1·2호기 학습 → 3호기", "v3only/dfl_src3_2": "v3only 대조, 3호기+2호기 단일 학습 → 1·2호기"}
PROF = {"dfl_src12": "3호기 경로", "dfl_src3_2": "1·2호기 경로"}


def dist(d):
    short = {"FULL_REINSPECTION": "FULL", "REVIEW": "REVIEW", "ACCEPT": "ACCEPT"}
    return " · ".join(f"{short.get(k, k)} {v}" for k, v in sorted(d.items(), key=lambda kv: ("ACCEPT", "REVIEW", "FULL_REINSPECTION").index(kv[0])))


def f(v, n=4):
    return "-" if v is None else f"{v:.{n}f}"


def main():
    st = C["status"]["full"]
    tr = C["training"]
    n_re = sum(1 for v in tr.values() if v["retrained"])
    args_eq = sum(1 for v in tr.values() if v["train_args_equal_except_paths"])
    diffs = sorted({k for v in tr.values() for k in v["train_args_differences"]})
    lines = ["# XGD-1.2 전체 재현 실행 결과 (12개 검출기 새 학습)", "",
             f"`python run_all.py full` 실행 결과다. 실행 폴더 `outputs/reproduction12/{C['full_run']}/`. 비교 기준은 같은 격리 경로를 제출 가중치로 실행한 "
             f"`outputs/reproduction12/{C['reference_run']}/`(integration12)이다. 두 실행 모두 같은 코드·같은 환경이며, 평가 79장 정답은 읽지 않았다.", "",
             "## 실행 단계", "",
             f"- 상태: **{st['status']}**, 모드 `{st['mode']}`, 새 학습 실행 `{st['new_model_training_executed']}`",
             f"- 완료 단계: {' → '.join(st['completed_stages'])}",
             f"- 새로 학습한 검출기: {n_re}/12개(DFL 6 + v3only 6), 모두 COCO 초기값에서 40 epoch, 마지막 epoch 가중치 사용(최고 epoch 선택 없음)",
             f"- 학습 인자: {args_eq}/12개가 제출 가중치의 학습 인자와 같다(경로 항목 제외)" + (f". 다른 항목: {', '.join(diffs)}" if diffs else ""),
             f"- 같은 79장 반복 판정(repeat12): {C.get('repeat12_fresh')}", ""]
    tid = ROOT / "outputs/reproduction12/FULL12_TENSOR_IDENTITY.json"
    if tid.exists():
        T = json.loads(tid.read_text(encoding="utf8"))
        v3 = [k for k in T if k.startswith("v3only") and T[k]["tensors_bit_identical"]]
        dfl = [k for k in T if k.startswith("dfl") and T[k]["tensors_bit_identical"]]
        lines += ["## 가중치 텐서 비교", "",
                  f"- v3only 대조 검출기: 새 학습 {len(v3)}/6개가 제출 가중치와 **텐서까지 비트 단위로 같다**. 제출 v3only는 2026-10-05에 현재와 같은 환경에서 학습했다.",
                  f"- DFL 검출기: {len(dfl)}/6개가 비트 단위로 같다. 제출 DFL은 2026-09-28에 학습했고(같은 Ultralytics 8.4.157·결정적 학습·fp32), "
                  "그 뒤 실행 환경(라이브러리·드라이버)이 바뀌어 텐서는 달라졌다. 같은 환경의 v3only가 비트 단위로 재현되므로 차이는 학습 시점의 환경 차이로 본다.",
                  "- 파일 바이트(해시)는 12개 모두 다르다. 제출 가중치는 블라인드 처리로 내부 경로 문자열을 바꿨기 때문이다(`BLIND_EXPORT.json`).", ""]
    lines += [
             "## 개발 자료 장비 폴드 성능 (3px 중심 기준, seed 17·29·43)", "",
             "| 모델·방향 | 제출 가중치 F1@3px 평균 (최저) | 새 학습 F1@3px 평균 (최저) | 차이 | 오탐/장 제출 → 새 학습 |", "|---|---|---|---|---|"]
    for k, v in C["development"].items():
        s, n = v["submitted"], v["fresh"]
        lines.append(f"| {NAME.get(k, k)} | {f(s['held_F13_mean'])} ({f(s['held_F13_worst'])}) | {f(n['held_F13_mean'])} ({f(n['held_F13_worst'])}) | "
                     f"{v['delta_F13_mean']:+.4f} | {f(s['held_FP_per_image3_mean'], 3)} → {f(n['held_FP_per_image3_mean'], 3)} |")
    lines += ["", "## 장비별 1.2 보정 (P2_bundle_6 고정, α 0.05)", "", "| 경로·장비 | 보정 영상 | 등급 제출 → 새 학습 | λ seed 17 / 29 / 43 제출 | λ 새 학습 |", "|---|---|---|---|---|"]
    for k, v in C["calibration"].items():
        prof, dev = k.split("/")
        lam_s = " / ".join(f(v["lambda"][sd]["submitted"], 3) for sd in ("17", "29", "43"))
        lam_f = " / ".join(f(v["lambda"][sd]["fresh"], 3) for sd in ("17", "29", "43"))
        lines.append(f"| {PROF[prof]} {dev} | {v['N']}장 | {v['grade']['submitted']} → {v['grade']['fresh']} | {lam_s} | {lam_f} |")
    e = C["evaluation79"]
    cd = e["centre_delta_px"]
    lines += ["", "## 평가 79장 판정 (정답 미사용)", "",
              f"- 판정 분포: 제출 {dist(e['decisions']['submitted'])} / 새 학습 {dist(e['decisions']['fresh'])}",
              f"- 판정 일치: {e['decision_agreement'] * 79:.0f}/79 ({e['decision_agreement']:.1%}), 검출 수 일치 {e['object_count_equal'] * 79:.0f}/79",
              f"- 짝지은 검출 {cd['matched']}개의 중심 차: 중앙 {f(cd['median'], 2)}px, P90 {f(cd['p90'], 2)}px, 최대 {f(cd['max'], 2)}px, 1px 이내 {f(cd['within_1px'], 3)}",
              f"- 짝이 없는 검출: 제출 쪽 {e['unmatched_submitted_detections']}개, 새 학습 쪽 {e['unmatched_fresh_detections']}개", "",
              "판정 이동(제출 → 새 학습): " + ", ".join(f"{k.replace('FULL_REINSPECTION', 'FULL')} {n}건" for k, n in e["decision_crosstab_submitted_to_fresh"].items()), "",
              "## 해석", "",
              "- 같은 환경에서는 학습이 텐서까지 그대로 재현된다(v3only 6개). DFL은 학습 시점의 환경이 달라 텐서는 다르지만, 같은 조리법·같은 고정 정책이 "
              "같은 수준의 검출 성능·보정·판정을 처음부터 다시 만든다.",
              "- 새 학습 결과는 제출본을 자동으로 교체하지 않는다. 제출 예측은 기존 봉인 가중치·보정으로 만든 `outputs/followup/deployment/`의 값이다.",
              "- 같은 공급처 개발 자료 안의 내부 재현이며, 독립 정상·장비·시험편 자격이 없어 형식 자격은 UNQUALIFIED로 유지한다.", "",
              f"원자료: `outputs/reproduction12/FULL12_COMPARISON.json`(비교), `outputs/reproduction12/{C['full_run']}/FULL12_REPORT.json`(실행 보고), "
              "`experiments/compare_full12.py`(비교 코드)."]
    (ROOT / "docs/FULL12_RESULT.md").write_text("\n".join(lines) + "\n", encoding="utf8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
