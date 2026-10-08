"""Report support: actual XGD-1.2.0 outputs for three example images (one per decision), for the 'operator view' figure.
No label is read.

python -m experiments.report12_examples   ->  outputs/report12/EXAMPLES.json
"""
import json

import cv2

from experiments import lib as L
from src import xgd_analyzer as X
from src.followup_analyzer import FollowupAnalyzer

OUT = L.ROOT / "outputs" / "report12"
EXAMPLES = [  # (stem, image folder, calibration id, profile, why chosen)
    ("001_20200728_123129(2)", "data/extra_hold65/raw", "3호기", "dfl_src12", "ACCEPT: extra 3호기 image, quality normal"),
    ("001_20200622_203319(4)", "data/raw", "3호기", "dfl_src12", "REVIEW: development 3호기 image, prediction disagreement"),
    ("002_20200905_123103(4)", "data/raw", "1호기", "dfl_src3_2", "FULL: evaluation 1호기 image, unregistered resolution"),
]


def main():
    res = []
    an = {}
    for stem, folder, dev, prof, why in EXAMPLES:
        an.setdefault(prof, FollowupAnalyzer(prof, 17))
        path = L.ROOT / folder / f"{stem}.bmp"
        raw = X.read_image(path)
        disp = OUT / "examples" / f"{stem}_v3.png"            # display copy after inspection-mark removal (what the detector sees)
        disp.parent.mkdir(parents=True, exist_ok=True)
        cv2.imencode(".png", X.protocol(L.CFG)[0](raw))[1].tofile(str(disp))
        out = an[prof].analyze(image=raw, metadata={"calibration_id": dev, "session": stem.split("_")[1], "preprocessed": False})
        res.append({"stem": stem, "image": f"{folder}/{stem}.bmp", "display_v3": f"outputs/report12/examples/{stem}_v3.png", "calibration_id": dev, "profile": prof, "chosen_for": why,
                    "decision": out["decision"], "reason": out["reason"], "trust": out["trust"],
                    "detections": out["detections"], "quality": out["quality"], "signals_of_disagreement": out["signals_of_disagreement"],
                    "localization_spread": out["localization_spread"], "model_calls": out["model_calls"],
                    "native_resolution_registered": out["native_resolution_registered"]})
    L.jdump(OUT / "EXAMPLES.json", {"labels_read": 0, "examples": res})
    print(json.dumps([{k: r[k] for k in ("stem", "decision", "reason", "trust", "signals_of_disagreement")} for r in res], ensure_ascii=False, indent=1, default=str))


if __name__ == "__main__":
    main()
