"""Rebuild the trial maps from Poly Haven's CC0 1K scans and geo/tex profiles."""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "geo/tex"))
import make


def save(name, a):
    Image.fromarray(make.byte(a)).save(HERE / (name + ".png"))


def mask(name, ao, smooth):
    zero = np.zeros_like(ao)
    save(name + "_mask", np.dstack((zero, ao, zero, smooth)))


def cavities(height):
    loss = sum(
        np.maximum(0, gaussian_filter(height, r, mode="wrap") - height) for r in (2, 6)
    )
    return 1 - 0.42 * (1 - np.exp(-loss / 0.003))


# Paint gain remains linear. Vary the boards, leaving their existing lap relief intact.
tile, _, height, finish = make.clapboard()
ao = cavities(height)
grain = tile.noise(0.012)
smooth = 0.32 + 0.045 * tile.noise(0.19, 0.026) + 0.016 * grain + finish - 0.5
mask("clapboard", ao, np.clip(smooth * ao, 0.025, 0.48))
base = (
    np.asarray(
        Image.open(
            HERE.parents[3] / "game/Assets/Resources/Fabric/clapboard_base.png"
        ).convert("L")
    )
    / 255
)
row = np.floor((tile.V + 0.043) / 0.1).astype(int) % 30
gain = np.random.default_rng(438).uniform(0.894, 1.106, 30)
save("trial_lap_base", base * gain[row])

cache = Path("/tmp/ph438")
cache.mkdir(exist_ok=True)
for key, asset in {
    "red": "brick_wall_006",
    "brown": "red_brick_03",
    "buff": "brick_wall_003",
    "roof": "clean_asphalt",
}.items():
    files = json.loads(
        subprocess.check_output(
            ["curl", "-fsSL", "https://api.polyhaven.com/files/" + asset]
        )
    )

    def read(kind, files=files, asset=asset):
        src = files[kind]["1k"]["jpg"]
        path = cache / (asset + "_" + kind + ".jpg")
        if not path.exists():
            subprocess.run(["curl", "-fsSL", src["url"], "-o", str(path)], check=True)
        assert (
            hashlib.md5(path.read_bytes(), usedforsecurity=False).hexdigest()
            == src["md5"]
        )
        return np.asarray(Image.open(path).convert("RGB"), float) / 255

    rgb = read("Diffuse")
    rgb = np.where(rgb < 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    normal = read("nor_gl") * 2 - 1
    ao = read("AO")[:, :, 0]
    rough = read("Rough")[:, :, 0]
    if key == "roof":
        # Use the same scanned granules on every channel. Add the town's shingle
        # relief and vary the mineral blend slightly at each tab.
        t, _, h, _ = make.roof_asphalt()
        row = np.floor((t.V + 0.0518) / 0.14).astype(int) % 16
        col = np.floor((t.U - 0.053 - (row % 2) * 0.16) / 0.32).astype(int) % 7
        rng = np.random.default_rng(483)
        rgb *= (
            rng.uniform(0.69, 1.31, (16, 7, 1))[row, col]
            * rng.uniform(0.93, 1.07, (16, 7, 3))[row, col]
        )
        dv, du = np.gradient(h)
        normal[:, :, 0] -= du / t.px
        normal[:, :, 1] += dv / t.px
        ao *= cavities(h)
    normal /= np.maximum(1e-6, np.linalg.norm(normal, axis=2, keepdims=True))
    save("trial_" + key + "_base", rgb)
    save("trial_" + key + "_normal", normal * 0.5 + 0.5)
    mask("trial_" + key, ao, 1 - rough)
    print(key, asset)
