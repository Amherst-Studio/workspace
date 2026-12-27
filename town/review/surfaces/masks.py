"""Rebuild the surface maps from Poly Haven's CC0 1K scans and geo/tex profiles."""

import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.signal import find_peaks
from scipy.ndimage import gaussian_filter, uniform_filter1d, maximum_filter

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

cache = Path(tempfile.gettempdir()) / "ph"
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
        # Normalize each channel so the palette, including gray roofs, sets the hue.
        rgb = 0.4 * rgb / rgb.mean((0, 1))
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
        # Keep long bed and head joints. Isolated chips retain their dark
        # diffuse value but take clay paint, even across the tile boundary.
        span = {"brown": 43, "red": 15, "buff": 31}[key]
        support = np.maximum(*[
            uniform_filter1d(1 - face, span, axis=axis, mode="wrap")
            for axis in (0, 1)
        ])
        joint_area = maximum_filter(support, size=5, mode="wrap") > 0.57
        if key == "brown":
            # A wide stain actually touches a bed joint in red_brick_03.
            # Locate its 14 courses and five head joints per course from
            # the scan itself, then exclude spill deep into the faces.
            beds = find_peaks((1 - face).mean(1), distance=46, height=0.38)[0]
            assert len(beds) == 14
            x = np.arange(face.shape[1])
            for start, end in zip(beds, [*beds[1:], beds[0] + len(face)]):
                rows = np.arange(start + 11, end - 10) % len(face)
                heads = find_peaks((1 - face[rows]).mean(0), distance=115, height=0.5)[0]
                assert len(heads) == 5
                dx = abs(x[:, None] - heads)
                joint_area[rows] &= np.minimum(dx, len(x) - dx).min(1) <= 15
        face = 1 - (1 - face) * gaussian_filter(joint_area.astype(float), 1, mode="wrap")
        y = rgb @ np.array([0.2126, 0.7152, 0.0722])
        # Keep fine scan detail and a fraction of the per-brick chroma variation.
        detail = rgb / rgb[face > 0.95].mean(0)
        gray = y / y[face > 0.95].mean()
        clay = 0.4 * (0.18 * detail + 0.82 * gray[:, :, None])
        joint = (0.735 if key == "buff" else 0.65) * (y / y[face < 0.05].mean()) ** 0.55
        gains = clay * face[:, :, None] + joint[:, :, None] * (1 - face[:, :, None])
        rgb = np.dstack((gains, face))
    normal /= np.maximum(1e-6, np.linalg.norm(normal, axis=2, keepdims=True))
    save("trial_" + key + "_base", rgb)
    save("trial_" + key + "_normal", normal * 0.5 + 0.5)
    mask("trial_" + key, ao, 1 - rough)
    print(key, asset)
