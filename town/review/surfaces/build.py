"""Compile unmodified review shells from town/geo on a level stand."""

import json
import sys
import tempfile
from pathlib import Path

import mesh
import numpy as np

G = Path.cwd()
D = Path(tempfile.gettempdir()) / "surface438-review"
IDS = {"house": "toa-64", "shop": "ma-114259_902069",
       "block": "toa-7", "siding": "toa-17", "gray": "toa-13"}
sys.path.insert(0, str(G / "engine"))


# Representative fired faces (sRGB), ignoring mortar. Select in sRGB before conversion to linear.
BRICKS = {
    "trial_red": (165, 98, 68),
    "trial_brown": (111, 74, 64),
    "trial_buff": (149, 124, 102),
}
SCANS = {**dict(zip(BRICKS, (3.0, 1.07, 1.24))), "trial_roof": 2.24}
EXTRA = list(SCANS)


def assign(d, scheme):
    # Preview material indices only. Never write the remapped array to a mesh.
    d = dict(d, slot=d["slot"].copy())
    for i, c in enumerate(d["colors"]):
        mask = (d["slot"] == 4) & (d["color"] == i)
        if not mask.any():
            continue
        rgb = np.array(list(bytes.fromhex(scheme.get(c, c)[1:])))
        closest = min(BRICKS, key=lambda k: np.linalg.norm(rgb - BRICKS[k]))
        d["slot"][mask] = len(mesh.SLOTS) + EXTRA.index(closest)

    d["slot"][d["slot"] == 10] = len(mesh.SLOTS) + EXTRA.index("trial_roof")
    return d


def shells():
    import compile as compiler
    import pavement
    import terrain

    # Isolated review stand. Neither survey nor ground pages ship in this checkout.
    terrain.height = lambda *args: 0.0
    pavement.over = lambda *args: 0.0
    records = {
        r["id"]: r for r in json.loads(Path("records/buildings.json").read_text())
    }
    D.mkdir(parents=True, exist_ok=True)
    for key in IDS.values():
        r = records[key]
        assert not r["protected"] and not (G / "out/landmarks" / f"{key}.npz").exists()
        compiler.compile_to(r, str(D))


if __name__ == "__main__":
    shells()
