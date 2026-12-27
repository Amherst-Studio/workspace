"""From town/geo run ./run.sh py ../review/surfaces/masks.py"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "geo/tex"))
import make

for maker in (make.brick, make.clapboard, make.roof_asphalt):
    tile, grey, height, finish = maker()
    # Loss of sky in local depressions, with periodic boundaries like the height map.
    valley = sum(
        np.maximum(0, gaussian_filter(height, r, mode="wrap") - height) for r in (2, 6)
    )
    ao = 1 - 0.42 * (1 - np.exp(-valley / 0.003))
    grain = tile.noise(0.012)
    if maker == make.brick:
        smooth = 0.055 + 0.18 * np.clip(height / 0.006, 0, 1) + 0.023 * grain
    elif maker == make.clapboard:
        smooth = 0.32 + 0.045 * tile.noise(0.19, 0.026) + 0.016 * grain + finish - 0.5
    else:
        smooth = 0.12 + 0.025 * grain + 0.02 * tile.noise(0.09) + finish - 0.5
    a = make.byte(np.clip(smooth * ao, 0.025, 0.48))
    zero = np.zeros_like(a)
    Image.fromarray(np.dstack((zero, make.byte(ao), zero, a))).save(
        HERE / (maker.__name__ + "_mask.png")
    )
    print(maker.__name__, ao.min(), a.min(), a.max())
