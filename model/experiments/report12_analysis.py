"""Report analyses of the frozen XGD-1.2.0 (no training, no threshold change, evaluation-79 labels never read).

  python -m experiments.report12_analysis          (GPU, about 15 min) -> outputs/report12/REPORT12_ANALYSIS.json

A. Object-level influence and interaction analysis on the development held folds (device-held profiles, seeds 17/29/43,
   deployed DFL detector, X8, E0 4 px, score 0.25): every GT object with device, size, shape (aspect), contrast proxy
   (density proxy), distance to the product edge, position inside the product; per seed the 3 px hit, the centre error and the
   confidence. False positives with their position and distance to the nearest GT.
B. Acquisition-condition checks on the same held images: overlay residue kept (v3 without the darkening restoration step),
   integer translations and magnification changes.
C. Extra check on the 65 provided 3호기 images that XGD-1.2.0 never used (data/extra_hold65/, provided BMP and TXT):
   deployed 1.2 analyzer (decisions) and per-seed detectors. Same provider, possible re-shot specimens: not an independent test.
"""
import json
import math
from collections import defaultdict
from pathlib import Path

import cv2
import numpy as np

from experiments import lib as L
from src import xgd_analyzer as X

OUT = L.ROOT / "outputs" / "report12"
PROFILES = ("dfl_src12", "dfl_src3_2")
SHIFTS = [(1, 0), (0, 1), (2, 0), (0, 2), (3, 0), (0, 3), (1, 1), (2, 2)]
MAGS = [0.7, 0.85, 1.2, 1.4]
EXTRA = L.ROOT / "data" / "extra_hold65"


def v3_keep_overlay(raw):
    """v3 with the overlay-darkening restoration switched off: colour rings are inpainted exactly as in v3, the darkened
    interior (x0.80) stays. Used only to test that the detector does not rely on the mark residue."""
    chroma = raw.max(2).astype(int) - raw.min(2).astype(int)
    ring = chroma > 40
    g8 = cv2.cvtColor(raw, cv2.COLOR_BGR2GRAY)
    mask = cv2.dilate(ring.astype(np.uint8) * 255, np.ones((5, 5), np.uint8))
    if mask.any():
        g8 = cv2.inpaint(g8, mask, 3, cv2.INPAINT_TELEA)
        g = g8.astype(np.float32)
        resid = g - cv2.GaussianBlur(g, (0, 0), 1.5)
        m = mask > 0
        shifts = ((0, 26), (0, -26), (26, 0), (-26, 0), (26, 26), (-26, -26), (26, -26), (-26, 26))
        overlap = [int((np.roll(m, s, axis=(0, 1)) & m).sum()) for s in shifts]
        dy, dx = shifts[int(np.argmin(overlap))]
        src = np.roll(resid, (-dy, -dx), axis=(0, 1))
        g[m] = np.clip(g[m] + src[m], 0, 255)
        g8 = g.astype(np.uint8)
    return cv2.cvtColor(g8, cv2.COLOR_GRAY2BGR)


def predict(m, img):
    h, w = img.shape[:2]
    return m.predict(img, m.scale(w, h)["imgsz"])


def f1_of(boxes_by_stem, gts, sizes):
    recs = {s: L.image_eval(boxes_by_stem[s], gts[s], *sizes[s]) for s in gts}
    d = L.detection_metrics(recs)
    return {k: d[k] for k in ("F13", "R3", "P3", "F15", "FP_per_image3", "FN", "FP")}


def object_attrs(s, img_bgr, gts):
    g = L.gray(img_bgr)
    h, w = g.shape
    mask = L.product_mask()(g, empty=0)
    dist = cv2.distanceTransform(mask, cv2.DIST_L2, 5)
    ys, xs = np.nonzero(mask)
    bx0, bx1, by0, by1 = (xs.min(), xs.max(), ys.min(), ys.max()) if len(xs) else (0, w, 0, h)
    out = []
    for q in gts:
        x0, y0, x1, y1 = L.box_px(q, w, h)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        a, b, c, d = max(0, int(x0)), max(0, int(y0)), min(w, int(math.ceil(x1))), min(h, int(math.ceil(y1)))
        inn = g[b:d, a:c].astype(float)
        ring = g[max(0, b - 5):min(h, d + 5), max(0, a - 5):min(w, c + 5)].astype(float)
        out.append({"min_side_px": float(min(x1 - x0, y1 - y0)), "max_side_px": float(max(x1 - x0, y1 - y0)),
                    "aspect": float((x1 - x0) / max(1e-6, y1 - y0)),
                    "contrast": float((np.median(ring) - np.mean(inn)) / (np.std(ring) + 1e-6)) if inn.size and ring.size else None,
                    "edge_px": float(dist[min(h - 1, int(cy)), min(w - 1, int(cx))]),
                    "rel_x": float((cx - bx0) / max(1, bx1 - bx0)), "rel_y": float((cy - by0) / max(1, by1 - by0)),
                    "cx": cx, "cy": cy})
    return out, dist


def per_object(boxes, gts, w, h):
    """3 px one-to-one hit (XGD rule) and nearest-centre error / confidence of detections >= 0.25 (within 8 px)."""
    rows = L.centre_matches({"x": boxes}, {"x": gts}, {"x": (w, h)}, 3.0)
    hit = {z[3] for z in rows if z[1] and z[0] >= L.THR}
    conf = [b for b in boxes if b[4] >= L.THR]
    res = []
    for j, q in enumerate(gts):
        gx, gy = (q[0] + q[2]) / 2 * w, (q[1] + q[3]) / 2 * h
        best = None
        for b in conf:
            d = math.hypot((b[0] + b[2]) / 2 * w - gx, (b[1] + b[3]) / 2 * h - gy)
            if d <= 8 and (best is None or d < best[0]):
                best = (d, b[4], (b[0] + b[2]) / 2 * w - gx, (b[1] + b[3]) / 2 * h - gy)
        res.append({"hit3": j in hit, "err": best[0] if best else None, "conf": best[1] if best else None,
                    "dx": best[2] if best else None, "dy": best[3] if best else None})
    return res


def false_positives(boxes, gts, w, h, dist):
    rows = L.centre_matches({"x": boxes}, {"x": gts}, {"x": (w, h)}, 3.0)
    top = sorted(boxes, key=lambda p: -p[4])[:30]
    out = []
    for z, b in zip(rows, top):
        if z[1] or z[0] < L.THR:
            continue
        cx, cy = (b[0] + b[2]) / 2 * w, (b[1] + b[3]) / 2 * h
        near = min((math.hypot(cx - (q[0] + q[2]) / 2 * w, cy - (q[1] + q[3]) / 2 * h) for q in gts), default=float("inf"))
        out.append({"conf": b[4], "nearest_gt_px": near, "kind": "offset(≤8px)" if near <= 8 else "far",
                    "edge_px": float(dist[min(h - 1, int(cy)), min(w - 1, int(cx))])})
    return out


def part_a_b():
    objects, fps, cond = [], [], defaultdict(dict)
    for prof in PROFILES:
        stems = L.targets(prof)
        imgs = {s: L.clean_img(s) for s in stems}
        gts = {s: L.gt(s) for s in stems}
        sizes = {s: L.size_of(s) for s in stems}
        attrs = {}
        for s in stems:
            attrs[s] = object_attrs(s, imgs[s], gts[s])
        keep = {s: v3_keep_overlay(X.read_image(L.XC.raw_path(L.CFG, s))) for s in stems}
        per = {s: [dict(a, stem=s, device=L.META[s]["device"], date=L.META[s]["date"], n_objects=len(gts[s]), profile=prof, seeds={})
                   for a in attrs[s][0]] for s in stems}
        for sd in L.SEEDS:
            m = L.Model(prof, sd)
            base = {s: predict(m, imgs[s]) for s in stems}
            cond[prof].setdefault("v3", {})[sd] = f1_of(base, gts, sizes)
            for s in stems:
                w, h = sizes[s]
                for o, r in zip(per[s], per_object(base[s], gts[s], w, h)):
                    o["seeds"][sd] = r
                for fp in false_positives(base[s], gts[s], w, h, attrs[s][1]):
                    fps.append(dict(fp, stem=s, device=L.META[s]["device"], seed=sd, profile=prof))
            cond[prof].setdefault("overlay_kept", {})[sd] = f1_of({s: predict(m, keep[s]) for s in stems}, gts, sizes)
            for dx, dy in SHIFTS:
                g2 = {s: [[q[0] + dx / sizes[s][0], q[1] + dy / sizes[s][1], q[2] + dx / sizes[s][0], q[3] + dy / sizes[s][1]] for q in gts[s]] for s in stems}
                cond[prof].setdefault(f"shift_{dx}_{dy}", {})[sd] = f1_of({s: predict(m, L.shift_image(imgs[s], dx, dy)) for s in stems}, g2, sizes)
            for f in MAGS:
                pred = {}
                for s in stems:
                    w, h = sizes[s]
                    im = cv2.resize(imgs[s], (int(round(w * f)), int(round(h * f))), interpolation=cv2.INTER_AREA if f < 1 else cv2.INTER_LINEAR)
                    pred[s] = predict(m, im)          # normalized boxes: scored at the original resolution (tolerance in original px)
                cond[prof].setdefault(f"mag_{f}", {})[sd] = f1_of(pred, gts, sizes)
            print("A/B", prof, sd, flush=True)
            del m
        for s in stems:
            objects += per[s]
    return objects, fps, cond


def part_c():
    man = json.loads((EXTRA / "MANIFEST.json").read_text(encoding="utf8"))
    stems = [r["stem"] for r in man["records"]]
    for r in man["records"]:
        if X.sha256_file(EXTRA / "raw" / f"{r['stem']}.bmp") != r["raw_sha256"]:
            raise RuntimeError("extra image hash mismatch: " + r["stem"])
    gts = {s: X.read_truth(EXTRA / "labels" / f"{s}.txt") for s in stems}
    sizes = {}
    from src.followup_analyzer import FollowupAnalyzer
    an = FollowupAnalyzer("dfl_src12", 17)
    system, sys_boxes = {}, {}
    for r in man["records"]:
        s = r["stem"]
        img = X.read_image(EXTRA / "raw" / f"{s}.bmp")
        h, w = img.shape[:2]
        sizes[s] = (w, h)
        out = an.analyze(image=img, metadata={"calibration_id": "3호기", "session": r["date"], "preprocessed": False})
        system[s] = out["decision"]
        sys_boxes[s] = [[d["bbox_xyxy"][0] / w, d["bbox_xyxy"][1] / h, d["bbox_xyxy"][2] / w, d["bbox_xyxy"][3] / h, d["confidence"]] for d in out["detections"]]
    res = {"images": len(stems), "objects": sum(len(v) for v in gts.values()), "signature_ok": an.compatible,
           "system_detections": f1_of(sys_boxes, gts, sizes),
           "system_decisions": {k: sum(v == k for v in system.values()) for k in ("ACCEPT", "REVIEW", "FULL_REINSPECTION")},
           "system_accepted_failures": sum(1 for s in stems if system[s] == "ACCEPT" and L.image_eval(sys_boxes[s], gts[s], *sizes[s])["fail"])}
    del an
    v3 = {s: X.protocol(L.CFG)[0](X.read_image(EXTRA / "raw" / f"{s}.bmp")) for s in stems}
    for prof in PROFILES:
        for sd in L.SEEDS:
            m = L.Model(prof, sd)
            res.setdefault("detector", {}).setdefault(prof, {})[sd] = f1_of({s: predict(m, v3[s]) for s in stems}, gts, sizes)
            del m
    res["note"] = man["purpose"]
    return res


def summarize(objects, fps):
    def seedmean(o, key):
        v = [o["seeds"][sd][key] for sd in L.SEEDS if o["seeds"][sd][key] is not None]
        return float(np.mean(v)) if v else None
    for o in objects:
        o["miss_rate"] = float(np.mean([not o["seeds"][sd]["hit3"] for sd in L.SEEDS]))
        o["err_mean"] = seedmean(o, "err")
        o["conf_mean"] = seedmean(o, "conf")
    bins = {"min_side_px": [(0, 10), (10, 15), (15, 99)], "aspect": [(0, 0.8), (0.8, 1.25), (1.25, 99)],
            "contrast": [(-99, 0), (0, 0.5), (0.5, 1), (1, 99)], "edge_px": [(0, 30), (30, 60), (60, 999)],
            "rel_x": [(0, 0.33), (0.33, 0.67), (0.67, 1.01)], "rel_y": [(0, 0.33), (0.33, 0.67), (0.67, 1.01)]}
    def cell(rows):
        e = [r["err_mean"] for r in rows if r["err_mean"] is not None]
        return {"objects": len(rows), "miss_rate_3px": float(np.mean([r["miss_rate"] for r in rows])) if rows else None,
                "misses": float(sum(r["miss_rate"] for r in rows) * 3), "err_mean": float(np.mean(e)) if e else None,
                "err_p90": float(np.percentile(e, 90)) if e else None,
                "conf_mean": float(np.mean([r["conf_mean"] for r in rows if r["conf_mean"] is not None])) if rows else None}
    main = {}
    for var, bb in bins.items():
        for dev in ("1호기", "2호기", "3호기", "all"):
            for lo, hi in bb:
                rows = [o for o in objects if (dev == "all" or o["device"] == dev) and o[var] is not None and lo <= o[var] < hi]
                main.setdefault(var, {})[f"{dev}|{lo}-{hi}"] = cell(rows)
    inter = {}
    for (va, ba), (vb, bb2) in ((("min_side_px", bins["min_side_px"]), ("contrast", bins["contrast"])),
                                (("min_side_px", bins["min_side_px"]), ("aspect", bins["aspect"]))):
        for dev in ("1·2호기", "3호기"):
            for la, ha in ba:
                for lb, hb in bb2:
                    rows = [o for o in objects if (o["device"] == "3호기") == (dev == "3호기") and o[va] is not None and o[vb] is not None
                            and la <= o[va] < ha and lb <= o[vb] < hb]
                    inter.setdefault(f"{va}×{vb}", {})[f"{dev}|{la}-{ha}|{lb}-{hb}"] = cell(rows)
    # linear model of the centre error with device interactions (objects pooled over seeds), image-cluster bootstrap CI
    rows = [o for o in objects if o["err_mean"] is not None and o["contrast"] is not None]
    def design(rr):
        X3 = np.array([[1.0, float(o["device"] == "3호기"), math.log(o["min_side_px"]), abs(math.log(o["aspect"])), np.clip(o["contrast"], -3, 3),
                        min(o["edge_px"], 120) / 60, float(o["device"] == "3호기") * math.log(o["min_side_px"]),
                        float(o["device"] == "3호기") * np.clip(o["contrast"], -3, 3)] for o in rr])
        return X3, np.array([o["err_mean"] for o in rr])
    names = ["절편", "3호기", "log(최소 변)", "|log(종횡비)|", "대비", "제품 경계 거리(60px 단위)", "3호기×log(최소 변)", "3호기×대비"]
    Xd, y = design(rows)
    beta = np.linalg.lstsq(Xd, y, rcond=None)[0]
    stems = sorted({o["stem"] for o in rows})
    by = defaultdict(list)
    for o in rows:
        by[o["stem"]].append(o)
    rng = np.random.default_rng(20261008)
    boots = []
    for _ in range(500):
        pick = rng.choice(len(stems), len(stems))
        rr = [o for i in pick for o in by[stems[i]]]
        Xb, yb = design(rr)
        boots.append(np.linalg.lstsq(Xb, yb, rcond=None)[0])
    lo, hi = np.percentile(np.array(boots), [2.5, 97.5], axis=0)
    model = {n: {"coef": float(b), "ci95": [float(a), float(c)]} for n, b, a, c in zip(names, beta, lo, hi)}
    fp_sum = defaultdict(lambda: defaultdict(int))
    for f in fps:
        fp_sum[f["device"]][f["kind"]] += 1
        fp_sum[f["device"]]["edge<30px" if f["edge_px"] < 30 else "edge≥30px"] += 1
    return main, inter, model, {k: dict(v) for k, v in fp_sum.items()}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    objects, fps, cond = part_a_b()
    main_eff, inter, model, fp_sum = summarize(objects, fps)
    extra = part_c()
    res = {"evaluation79_label_reads": 0, "training_or_threshold_changes": 0, "detector": "deployed DFL (weights/), X8, E0 4 px, score 0.25",
           "objects": objects, "false_positives": fps, "main_effects": main_eff, "interactions": inter, "centre_error_model": model,
           "false_positive_summary": fp_sum, "acquisition_conditions": cond, "extra_hold65": extra}
    L.jdump(OUT / "REPORT12_ANALYSIS.json", res)
    print("REPORT12 analysis written", len(objects), "objects", len(fps), "false positives", flush=True)


if __name__ == "__main__":
    main()
