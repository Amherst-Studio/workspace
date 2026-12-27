"""From geo, enumerate public model IDs only. Include placed kit usage."""

import csv
from pathlib import Path

import mesh
import numpy as np


def uses(d, kit=False):
    # pack_kit keeps brick, but folds roof_asphalt into paint.
    return [
        bool(np.any(d["slot"] == mesh.SLOTS.index(s)))
        and not (kit and s == "roof_asphalt")
        for s in ["brick", "roof_asphalt"]
    ]


kits = {p.stem: uses(mesh.load(p)[1][0], True) for p in Path("out/kit").glob("*.npz")}
rows = []
for path in sorted(Path("out/landmarks").glob("*.npz")):
    m, l = mesh.load(path)
    brick, roof = uses(l[0])
    pieces = sorted({p[0] for p in m["pieces"] if kits.get(p[0], [False])[0]})
    if brick or roof or pieces:
        rows.append([path.stem, int(brick), int(roof), " ".join(pieces)])
with Path(__file__).with_name("landmarks.csv").open("w", newline="") as f:
    out = csv.writer(f, lineterminator="\n")
    out.writerow(["model_id", "brick_shell", "asphalt_shell", "brick_kit"])
    out.writerows(rows)
print(len(rows), sum(r[1] or bool(r[3]) for r in rows), sum(r[2] for r in rows))
