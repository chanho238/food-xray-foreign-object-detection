"""Report support: inventory of the provider's original folder (BMP files, TXT labels, duplicates, device x month).

The provider folder is not part of this package; pass its path. Only file names, folder names and byte hashes are read
(no label content).

python -m experiments.report12_inventory "<...>/4. X-ray 검사장비 AI 데이터셋/dataset"  ->  outputs/report12/PROVIDER_INVENTORY.json
"""
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from experiments import lib as L

OUT = L.ROOT / "outputs" / "report12"


def main(root):
    root = Path(root)
    paths = defaultdict(list)
    for p in (root / "test1").rglob("*"):
        if p.suffix.lower() == ".bmp":
            paths[p.stem].append(p)
    labels = {p.stem for p in (root / "라벨링 6종 세트" / "labels").glob("*.txt")}
    device_of = {}
    for stem, ps in paths.items():
        m = re.search(r"([123])호기", str(ps[0].parent.parent.name))
        device_of[stem] = f"{m.group(1)}호기" if m else "unknown"
    dups = {k: v for k, v in paths.items() if len(v) > 1}
    identical = sum(len({hashlib.sha256(p.read_bytes()).hexdigest() for p in v}) == 1 for v in dups.values())
    folder_kind = Counter(p.parent.name.split("_")[-1] for ps in paths.values() for p in ps)
    grid = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    for stem in paths:
        month = stem.split("_")[1][:6]
        grid[device_of[stem]][month][0] += 1
        grid[device_of[stem]][month][1] += stem in labels
    res = {"bmp_files": sum(len(v) for v in paths.values()), "unique_stems": len(paths), "duplicate_stems": len(dups),
           "duplicate_extra_files": sum(len(v) - 1 for v in dups.values()), "duplicates_byte_identical": identical,
           "txt_labels": len(labels), "labels_with_bmp": len(labels & set(paths)), "folder_suffix": dict(folder_kind),
           "device_month_total_labeled": {d: {m: v for m, v in sorted(ms.items())} for d, ms in sorted(grid.items())}}
    OUT.mkdir(parents=True, exist_ok=True)
    L.jdump(OUT / "PROVIDER_INVENTORY.json", res)
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
