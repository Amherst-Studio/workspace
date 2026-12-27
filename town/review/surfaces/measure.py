"""From town/geo: ./run.sh py ../review/surfaces/measure.py"""

import colorsys
from pathlib import Path

import numpy as np
from PIL import Image

from build import BRICKS, EXTRA, IDS, D, mesh, assign

ROOT = Path(__file__).resolve().parent
Y = np.array([0.2126, 0.7152, 0.0722])


def metrics(rgb):
    L = 116 * (rgb @ Y) ** (1 / 3) - 16
    hue = colorsys.rgb_to_hsv(*(1.055 * rgb ** (1 / 2.4) - 0.055))[0] * 360
    return f"{L:.1f} / {hue:.1f}°"


old = (
    np.asarray(
        Image.open(
            ROOT.parents[3] / "game/Assets/Resources/Fabric/brick_base.png"
        ).convert("L")
    ).mean()
    * 1.25
    / 255
)
for label, key in IDS.items():
    d = assign(mesh.load(D / f"{key}.npz")[1][0], {})
    for i, color in enumerate(d["colors"]):
        for s in np.unique(d["slot"][d["color"] == i]):
            name = (mesh.SLOTS + EXTRA)[s]
            if name not in BRICKS:
                continue
            paint = (
                (np.array(list(bytes.fromhex(color[1:]))) / 255 + 0.055) / 1.055
            ) ** 2.4
            data = np.asarray(Image.open(ROOT / (name + "_base.png")), float) / 255
            coverage = data[:, :, 3:]
            result = (
                data[:, :, :3] * 2.5 * ((1 - coverage) * (paint @ Y) * [1.08, 1, 0.78] + coverage * paint)
            )
            print(
                label,
                color,
                metrics(paint),
                metrics(paint * old),
                metrics(result.mean((0, 1))),
                metrics(result[data[:, :, 3] > 0.95].mean(0)),
            )

# Same interior crops in the matched renders. Coordinates from the top left.
for label, dist, rect in [
    ("house", 15, (530, 122, 554, 150)),
    ("house", 3, (737, 618, 850, 637)),
    ("shop", 3, (393, 87, 551, 320)),
    ("shop", 3, (605, 85, 647, 395)),
    ("shop", 15, (145, 257, 221, 285)),
]:
    for light in ["sun", "overcast"]:
        values = []
        for stage in ["before", "after"]:
            tile = (
                Image.open(ROOT / f"{label}-{dist}m-{light}-{stage}.png")
                .convert("RGB")
                .crop(rect)
            )
            rgb = np.asarray(tile, float) / 255
            linear = np.where(
                rgb < 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4
            )
            values.append(metrics(linear.mean((0, 1))))
        print(label, dist, rect, light, *values)
