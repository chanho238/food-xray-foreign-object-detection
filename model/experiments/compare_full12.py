"""Fresh XGD-1.2 full reproduction vs the submitted weights, both run through the SAME isolated 1.2 path.

  python compare_full12.py <model root> <reference run dir> <full run dir> <out json>
  (also writes FULL12_TENSOR_IDENTITY.json next to <out json>: fresh vs submitted weight tensors, bit identity and max |difference|)

reference run = submitted 12 weights (integration12), full run = 12 weights trained fresh from COCO. Both collected development predictions,
recalibrated P2_bundle_6 and predicted the 79 evaluation images with src.followup_analyzer. Evaluation labels are never read.
Development scoring uses the model's own experiments.lib (3 px centre rule, E0 4 px, score 0.25).
"""
import json
import math
import os
import sys
from collections import Counter
from pathlib import Path

os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
ROOT, REF, FULL, OUT = (Path(p).resolve() for p in sys.argv[1:5])
sys.path.insert(0, str(ROOT))
import numpy as np  # noqa: E402
from experiments import lib as L  # noqa: E402
from src import xgd_analyzer as X  # noqa: E402

PROFILES = ("dfl_src12", "dfl_src3_2")
SEEDS = (17, 29, 43)
PATH_KEYS = {"model", "data", "project", "name", "save_dir"}


def load(p):
    return json.loads(Path(p).read_text(encoding="utf8"))


def cache(run, family, prof, seed):
    pred = run / "runtime/outputs/followup/cache/pred"
    keys = [d for d in pred.iterdir() if d.name.startswith(f"{family}_{prof}_s{seed}_")]
    assert len(keys) == 1, keys
    return load(keys[0] / "base" / "dev_clean.json"), keys[0].name


def metrics(raw, stems):
    recs, boxes = {}, {}
    for s in stems:
        r = raw[s]
        w, h = r["resolution"]
        b = X.e0(r["boxes"], w, h, 4.0)
        boxes[s] = b
        recs[s] = L.image_eval(b, L.gt(s), w, h)
    m = L.detection_metrics(recs)
    return {k: m[k] for k in ("F13", "R3", "P3", "F15", "F1_iou", "FP_per_image3", "FN", "FP", "success2px", "image_failure_rate")}


def weight_path(run_or_root, family, prof, seed, runtime=True):
    base = (run_or_root / "runtime") if runtime else run_or_root
    return base / (f"weights/{prof}_s{seed}.pt" if family == "dfl" else f"outputs/controls/v3only/retrain/{prof}_s{seed}/weights/last.pt")


def train_args(pt):
    import torch
    ck = torch.load(str(pt), map_location="cpu", weights_only=False)
    a = dict(ck.get("train_args") or {})
    return {k: v for k, v in a.items() if k not in PATH_KEYS}, ck.get("epoch")


def tensor_identity():
    import torch
    out = {}
    for family in ("dfl", "v3only"):
        for prof in PROFILES:
            for sd in SEEDS:
                a = torch.load(str(weight_path(ROOT, family, prof, sd, runtime=False)), map_location="cpu", weights_only=False)
                b = torch.load(str(weight_path(FULL, family, prof, sd)), map_location="cpu", weights_only=False)
                sa = {k: v.float() for k, v in (a.get("ema") or a["model"]).state_dict().items()}
                sb = {k: v.float() for k, v in (b.get("ema") or b["model"]).state_dict().items()}
                same = sa.keys() == sb.keys()
                out[f"{family}/{prof}/s{sd}"] = {"tensors_bit_identical": bool(same and all(torch.equal(sa[k], sb[k]) for k in sa)),
                                                 "max_abs_diff": float(max((sa[k] - sb[k]).abs().max() for k in sa)) if same else None,
                                                 "submitted_trained": str(a.get("date"))[:19], "fresh_trained": str(b.get("date"))[:19],
                                                 "ultralytics": [a.get("version"), b.get("version")]}
    return out


def centre_deltas(a, b):
    """Nearest-centre deltas (px) between two detection lists, greedy one-to-one within 8 px."""
    used, out = set(), []
    for d in a:
        best = None
        for j, e in enumerate(b):
            if j in used:
                continue
            v = math.hypot(d["center"][0] - e["center"][0], d["center"][1] - e["center"][1])
            if v <= 8 and (best is None or v < best[0]):
                best = (v, j)
        if best:
            used.add(best[1])
            out.append(best[0])
    return out, len(a) - len(out), len(b) - len(used)


def main():
    rep = {"reference_run": REF.name, "full_run": FULL.name, "evaluation79_GT_reads": 0,
           "scoring": "development held folds of each profile; experiments.lib 3 px centre rule, E0 4 px, score 0.25"}
    st_f, st_r = load(FULL / "STATUS.json"), load(REF / "STATUS.json")
    rep["status"] = {"full": {k: st_f.get(k) for k in ("status", "mode", "new_model_training_executed", "completed_stages")},
                     "reference": {k: st_r.get(k) for k in ("status", "mode", "new_model_training_executed")}}
    # ---- training receipts + arguments
    tr = {}
    for family in ("dfl", "v3only"):
        for prof in PROFILES:
            for sd in SEEDS:
                rec = load(FULL / f"runtime/outputs/reproduction_receipts/{family}_{prof}_{sd}.json")
                fa, fe = train_args(weight_path(FULL, family, prof, sd))
                ra, re_ = train_args(weight_path(ROOT, family, prof, sd, runtime=False))
                diff = sorted(k for k in set(fa) | set(ra) if fa.get(k) != ra.get(k))
                tr[f"{family}/{prof}/s{sd}"] = {"retrained": rec.get("retrained"), "epochs": rec.get("epochs"),
                                                "fresh_sha256": rec["sha256"], "submitted_sha256": L.X.sha256_file(weight_path(ROOT, family, prof, sd, runtime=False)),
                                                "train_args_equal_except_paths": not diff, "train_args_differences": diff,
                                                "init_sha256": rec.get("init_sha256")}
    rep["training"] = tr
    # ---- development metrics (held fold + in-sample) for both families
    dev = {}
    for family in ("dfl", "v3only"):
        for prof in PROFILES:
            held = L.targets(prof)
            train = sorted(s for s in L.DEV if s not in set(held) and s in L.XC.split(L.CFG)["schemes"]["t2"]["assignment"])
            row = {"held_images": len(held)}
            for tag, run in (("submitted", REF), ("fresh", FULL)):
                per = {}
                for sd in SEEDS:
                    raw, key = cache(run, family, prof, sd)
                    per[sd] = {"held": metrics(raw, held), "train_insample_F13": metrics(raw, [s for s in train if s in raw])["F13"], "cache_key": key}
                row[tag] = {"per_seed": per,
                            "held_F13_mean": float(np.mean([per[sd]["held"]["F13"] for sd in SEEDS])),
                            "held_F13_worst": float(min(per[sd]["held"]["F13"] for sd in SEEDS)),
                            "held_FP_per_image3_mean": float(np.mean([per[sd]["held"]["FP_per_image3"] for sd in SEEDS])),
                            "held_F15_mean": float(np.mean([per[sd]["held"]["F15"] for sd in SEEDS]))}
            row["delta_F13_mean"] = row["fresh"]["held_F13_mean"] - row["submitted"]["held_F13_mean"]
            dev[f"{family}/{prof}"] = row
    rep["development"] = dev
    # ---- calibration
    cal = {}
    cf, cr = load(FULL / "runtime/outputs/followup/deployment/CALIBRATION.json"), load(REF / "runtime/outputs/followup/deployment/CALIBRATION.json")
    for prof in PROFILES:
        for dev_name, dv in cr["profiles"][prof]["devices"].items():
            fv = cf["profiles"][prof]["devices"][dev_name]
            cal[f"{prof}/{dev_name}"] = {"grade": {"submitted": dv.get("grade"), "fresh": fv.get("grade")},
                                         "lambda": {sd: {"submitted": dv["seeds"][sd]["lambda"], "fresh": fv["seeds"][sd]["lambda"]} for sd in dv["seeds"]},
                                         "N": dv["seeds"]["17"]["N"]}
    rep["calibration"] = cal
    # ---- evaluation-79 decisions (no labels)
    tf, trf = load(FULL / "runtime/outputs/followup/deployment/TEST_PREDICTIONS.json")["images"], load(REF / "runtime/outputs/followup/deployment/TEST_PREDICTIONS.json")["images"]
    assert set(tf) == set(trf) and len(tf) == 79
    cross = Counter((trf[s]["decision"], tf[s]["decision"]) for s in tf)
    deltas, miss_a, miss_b = [], 0, 0
    for s in tf:
        d, ma, mb = centre_deltas(trf[s]["detections"], tf[s]["detections"])
        deltas += d
        miss_a += ma
        miss_b += mb
    rep["evaluation79"] = {"decision_crosstab_submitted_to_fresh": {f"{a}->{b}": n for (a, b), n in sorted(cross.items())},
                           "decision_agreement": sum(n for (a, b), n in cross.items() if a == b) / 79,
                           "object_count_equal": sum(len(tf[s]["detections"]) == len(trf[s]["detections"]) for s in tf) / 79,
                           "decisions": {"submitted": dict(Counter(trf[s]["decision"] for s in tf)), "fresh": dict(Counter(tf[s]["decision"] for s in tf))},
                           "centre_delta_px": {"matched": len(deltas), "median": float(np.median(deltas)) if deltas else None,
                                               "p90": float(np.percentile(deltas, 90)) if deltas else None, "max": float(max(deltas)) if deltas else None,
                                               "within_1px": float(np.mean(np.array(deltas) <= 1)) if deltas else None},
                           "unmatched_submitted_detections": miss_a, "unmatched_fresh_detections": miss_b}
    rep["repeat12_fresh"] = load(FULL / "runtime/outputs/followup/reproduction/REPEAT12.json").get("status")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf8")
    tid = tensor_identity()
    (OUT.parent / "FULL12_TENSOR_IDENTITY.json").write_text(json.dumps(tid, ensure_ascii=False, indent=1), encoding="utf8")
    rep["tensor_identity_bit_equal"] = {k: v["tensors_bit_identical"] for k, v in tid.items()}
    print(json.dumps({"development": {k: {"submitted": round(v["submitted"]["held_F13_mean"], 4), "fresh": round(v["fresh"]["held_F13_mean"], 4)} for k, v in dev.items()},
                      "evaluation79": {k: rep["evaluation79"][k] for k in ("decisions", "decision_agreement", "object_count_equal", "centre_delta_px")},
                      "train_args_equal": all(v["train_args_equal_except_paths"] for v in tr.values())}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
