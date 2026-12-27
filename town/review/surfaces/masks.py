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
# Remove neighbouring low-frequency bias without changing the phase of the laps.
rng = np.random.default_rng(438)
g = rng.uniform(-1, 1, 30)
g -= 0.5 * (np.roll(g, 1) + np.roll(g, -1))
gain = 1 + 0.053 * g / np.max(np.abs(g))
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
            rng.uniform(0.845, 1.155, (16, 7, 1))[row, col]
            * rng.uniform(0.965, 1.035, (16, 7, 3))[row, col]
        )
        dv, du = np.gradient(h)
        normal[:, :, 0] -= du / t.px
        normal[:, :, 1] += dv / t.px
        ao *= cavities(h)
    else:
        # Derive face coverage from clay chroma and recessed joints in each scan.
        chroma = (rgb[:, :, 0] ** (1 / 2.4) - rgb[:, :, 1] ** (1 / 2.4)) * 255
        if key == "brown":
            field = (chroma - 7) / 10
        elif key == "red":
            field = (chroma - 32) / 16 + 0.3 * (ao - 0.8)
        else:
            field = (ao - 0.55) / 0.24
        face = gaussian_filter(np.clip(field, 0, 1), 0.85, mode="wrap")
        face = face * face * (3 - 2 * face)
        y = rgb @ np.array([0.2126, 0.7152, 0.0722])
        # Keep fine scan detail and a fraction of the per-brick chroma variation.
        detail = rgb / rgb[face > 0.95].mean(0)
        gray = y / y[face > 0.95].mean()
        clay = 0.4 * (0.5 * detail + 0.5 * gray[:, :, None])
        joint = (0.735 if key == "buff" else 0.65) * (y / y[face < 0.05].mean()) ** 0.55
        gains = clay * face[:, :, None] + joint[:, :, None] * (1 - face[:, :, None])
        rgb = np.dstack((gains, face))
    normal /= np.maximum(1e-6, np.linalg.norm(normal, axis=2, keepdims=True))
    save("trial_" + key + "_base", rgb)
    save("trial_" + key + "_normal", normal * 0.5 + 0.5)
    mask("trial_" + key, ao, 1 - rough)
    print(key, asset)

# Upper half repeats horizontally over 2.4 m. Lower quadrants map to separate sill ends.
rng = np.random.default_rng(438)
x, y = np.meshgrid((np.arange(512) + 0.5) / 512, (np.arange(256) + 0.5) / 256)


def noise(sigma):
    a = gaussian_filter(rng.standard_normal(x.shape), sigma, mode="wrap")
    return a / a.std()


h = 0.77 + 0.064 * noise((25, 16)) + 0.032 * noise((4, 3))
splash = 0.61 * np.clip(1 - y / h, 0, 1) * (1 + 0.09 * noise((9, 4)))
flecks = gaussian_filter(
    (rng.random(x.shape) < 0.0018).astype(float), (2, 1), mode="wrap"
)
splash += 3.5 * flecks * np.sin(np.pi * y) ** 2
u = x * 2 % 1
drift = np.where(x < 0.5, 0.05 * np.sin(6 * y), -0.11 * y)
r = (u - 0.5 - drift - 0.01 * noise((30, 4))) / (0.22 - 0.09 * y)
flow = np.exp(-r * r) * np.clip(1 - y, 0, 1) ** 1.65
flow *= np.where(x < 0.5, 0.32, 0.24) * (1 + 0.14 * noise((25, 6)))
flow *= np.clip((0.5 - abs(u - 0.5)) * 12, 0, 1)
save("trial_marks", np.dstack((np.ones((512, 512, 3)), np.vstack((splash, flow)))))
