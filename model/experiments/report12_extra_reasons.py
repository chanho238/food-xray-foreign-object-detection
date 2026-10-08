"""Report support: XGD-1.2.0 decisions, reasons and X12 quality z-scores over time for 3호기 (no label is read).

  * the 100 development 3호기 images (June; the 3호기 calibration images of the dfl_src12 profile)
  * the 65 extra 3호기 images in data/extra_hold65/ (July 27 - August 31; never used by XGD-1.2.0)

python -m experiments.report12_extra_reasons   ->  outputs/report12/EXTRA65_DECISIONS.json
"""
import json
from collections import Counter, defaultdict

from experiments import lib as L
from src import xgd_analyzer as X
from src.followup_analyzer import FollowupAnalyzer

OUT = L.ROOT / "outputs" / "report12"
EXTRA = L.ROOT / "data" / "extra_hold65"


def run(an, items):
    rows = []
    for stem, path, date in items:
        out = an.analyze(image=X.read_image(path), metadata={"calibration_id": "3호기", "session": date, "preprocessed": False})
        z = out["quality"]["z"]
        rows.append({"stem": stem, "date": date, "decision": out["decision"], "reason": out["reason"], "state": out["quality"]["state"],
                     "Q2_z": z.get("Q2"), "Q4_z": z.get("Q4"), "detections": out["object_count"]})
    return rows


def summary(rows):
    by = defaultdict(Counter)
    for r in rows:
        by[r["date"]][r["decision"]] += 1
    reasons = Counter()
    for r in rows:
        for t in r["reason"]:
            reasons[t.split(" → ")[-1] if "CRC" in t else t] += 1
    return {"decisions": dict(Counter(r["decision"] for r in rows)), "quality_state": dict(Counter(r["state"] for r in rows)),
            "by_date": {d: dict(c) for d, c in sorted(by.items())}, "reasons": dict(reasons.most_common())}


def main():
    an = FollowupAnalyzer("dfl_src12", 17)
    dev = [(s, L.ROOT / "data" / "raw" / f"{s}.bmp", L.META[s]["date"]) for s in L.DEV if L.META[s]["device"] == "3호기"]
    man = json.loads((EXTRA / "MANIFEST.json").read_text(encoding="utf8"))
    for r in man["records"]:
        if X.sha256_file(EXTRA / "raw" / f"{r['stem']}.bmp") != r["raw_sha256"]:
            raise RuntimeError("extra image hash mismatch: " + r["stem"])
    extra = [(r["stem"], EXTRA / "raw" / f"{r['stem']}.bmp", r["date"]) for r in man["records"]]
    res = {"labels_read": 0, "signature_ok": an.compatible, "profile": "dfl_src12", "seed": 17,
           "dev_3호기": run(an, dev), "extra_hold65": run(an, extra)}
    res["summary"] = {k: summary(res[k]) for k in ("dev_3호기", "extra_hold65")}
    OUT.mkdir(parents=True, exist_ok=True)
    L.jdump(OUT / "EXTRA65_DECISIONS.json", res)
    print(json.dumps(res["summary"], ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
