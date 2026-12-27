"""Golden Court southeast. Survey gable and plan, individual entries per Housing
Authority. Brickwork, siding, fenestration and porch layout are designed.
"""

from pathlib import Path
from kit import module
from math import pi
from mesh import Mesh

court = module(str(Path(__file__).with_name("cloud_ma-110377_899894.py")))
TRIM, FLASH = court.TRIM, court.FLASH
gable, wall, place = court.gable, court.wall, court.place

NAME = "golden_court_se"
IDS = ["ma-110419_899894"]


def build(b, lod, m, pieces):
    body = Mesh()

    def brick(span, schedule):
        return wall(span, schedule, "brick", "#ab795f", "#536140", lod)

    x, y = 11.55, 4.42
    gable(body, x, y, 0.46, 4.11, "#716e68", "#d9d2bb", lod)
    # A central double porch and two independent end stoops.
    court = brick(
        x,
        [
            (-9.85, 1, 0.06),
            (-7, 2.16, 0.65),
            (-4.14, 1.54, 0.83),
            (-1.36, 1, 0.06),
            (1.36, 1, 0.06),
            (4.05, 1.54, 0.83),
            (6.99, 2.16, 0.65),
            (9.85, 1, 0.06),
        ],
    )
    for c, r in [(-9.85, 1.08), (0, 2.49), (9.85, 1.08)]:
        court.box(c - r, c + r, -1.53, 0.01, -0.4, 0.048, "concrete", "#b4ac99")
        court.box(c - r, c + r, -1.34, 0, 2.29, 2.39, "metal", "#646a61")
        court.box(c - r, c + r, -1.36, -1.33, 2.22, 2.37, "paint", "#ded8be")
        for j in (c - r + 0.13, c + r - 0.13):
            court.box(j - 0.13, j + 0.13, -1.3, -1.04, 0.048, 0.76, "brick", "#915f49")
            court.box(j - 0.065, j + 0.065, -1.23, -1.10, 0.83 if not lod else 0.76, 2.29, "wood", TRIM)
            if not lod:
                court.box(j - 0.17, j + 0.17, -1.34, -1, 0.76, 0.83, "concrete", TRIM)
    if not lod:
        for j in (-0.26, 0.26):
            court.box(j - 0.19, j + 0.19, -0.13, 0, 1.01, 1.36, "metal", "#525c50")
            court.box(j - 0.21, j + 0.21, -0.16, 0, 1.36, 1.41, "metal", "#394238")
            court.box(j - 0.12, j + 0.12, -0.14, -0.13, 1.19, 1.24, "metal", "#c6bda0")
    body.add(court, (0, -y, 0))
    garden = brick(
        x,
        [
            (-9, 1.74, 0.82),
            (-6.44, 0.87, 1.36),
            (-3.96, 1.62, 0.82),
            (-1.71, 0.79, 1.34),
            (1.73, 0.79, 1.34),
            (4, 1.62, 0.82),
            (6.6, 0.86, 1.36),
            (9.2, 1.74, 0.82),
        ],
    )
    for j in (-0.41, 0.41):
        garden.box(j - 0.22, j + 0.22, -0.18, 0, 0.8, 1.47, "metal", "#878e87")
        garden.box(j - 0.038, j + 0.038, -0.12, 0, -0.19, 0.8, "metal", FLASH)
    body.add(garden, (0, y, 0), pi)
    body.add(brick(y, [(-2.32, 0.8, 1.3), (1.32, 2.04, 0.74)]), (x, 0, 0), pi / 2)
    body.add(brick(y, [(-1.93, 1.17, 0.9), (0.03, 1.17, 0.9), (2, 1.17, 0.9)]), (-x, 0, 0), -pi / 2)
    place(m, body, b, 3)
