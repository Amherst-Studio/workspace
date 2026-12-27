"""Golden Court northwest. Survey gable and plan, individual entries per Housing
Authority. Brickwork, siding, fenestration and porch layout are designed.
"""

from pathlib import Path
from kit import module
from math import pi
from mesh import Mesh

court = module(str(Path(__file__).with_name("cloud_ma-110377_899894.py")))
TRIM, FLASH = court.TRIM, court.FLASH
gable, wall, place = court.gable, court.wall, court.place

NAME = "golden_court_nw"
IDS = ["ma-110381_899934"]


def build(b, lod, m, pieces):
    body = Mesh()

    def brick(span, schedule):
        return wall(span, schedule, "brick", "#97664f", "#744437", lod)

    x, y = 17.37, 4.41
    gable(body, x, y, -0.57, 4.15, "#696966", "#afb8ad", lod)
    # A staggered succession of bracketed hoods facing the aisle.
    doors = [-15.41, -6.9, -4.55, 4.23, 6.86, 14.93]
    face = [(j, 1.01, 0.058 if j < 10 else 0.035) for j in doors]
    for j in (-11.14, 0.02, 10.96):
        face.extend([(j - 1.43, 1.87, 0.77), (j + 1.37, 1.87, 0.77)])
    aisle = brick(x, face)
    for j in doors:
        floor = 0.045 if j < 10 else 0.022
        aisle.box(j - 0.96, j + 0.96, -1.38, 0.01, -0.46, floor, "concrete", "#bbb4a2")
        if j > 10:
            aisle.box(j - 1, j + 1, -1.77, -1.38, -0.43, -0.115, "concrete", "#aaa495")
        aisle.extrude(
            [(0, 2.55), (-1.02, 2.37), (-1.02, 2.26), (0, 2.44)],
            j - 0.91,
            j + 0.91,
            "metal_panel",
            "#55706c",
        )
        if not lod:
            for t in (1.47, 1.67):
                aisle.box(j - 0.32, j + 0.32, 0.021, 0.052, t, t + 0.025, "paint", TRIM)
            for t in (j - 0.85, j + 0.85):
                aisle.tube((t, -0.03, 2.01), (t, -0.84, 2.32), 0.057, n=4, color=TRIM)
                aisle.box(t - 0.052, t + 0.052, -0.092, 0, 1.97, 2.42, "wood", TRIM)
    body.add(aisle, (0, -y, 0))
    field = brick(
        x,
        [
            (-15, 1.61, 0.84),
            (-12, 0.82, 1.3),
            (-9.6, 1.55, 0.87),
            (-6.74, 1.54, 0.87),
            (-3, 0.9, 1.25),
            (-1, 1.45, 0.86),
            (2.5, 1.51, 0.84),
            (5.46, 0.88, 1.27),
            (8.65, 1.75, 0.85),
            (11.33, 1.44, 0.8),
            (14.95, 1.64, 0.8),
        ],
    )
    for j in (-5.12, 6.96):
        field.box(j - 0.27, j + 0.27, -0.11, 0.01, 1.71, 2.03, "metal", FLASH)
        if not lod:
            for h in (1.76, 1.84, 1.92):
                field.box(j - 0.26, j + 0.26, -0.15, -0.11, h, h + 0.03, "metal", TRIM)
    body.add(field, (0, y, 0), pi)
    body.add(brick(y, [(-2, 0.91, 1.11), (-0.6, 0.91, 1.11), (2.1, 1.36, 0.9)]), (x, 0, 0), pi / 2)
    body.add(brick(y, [(-2.25, 1.8, 0.8), (1.92, 1.8, 0.8)]), (-x, 0, 0), -pi / 2)
    # Squared stack behind the ridge, separate from the exterior wall.
    body.box(0.25, 1.02, 2.87, 3.8, 2.55, 5.49, "brick", "#835640")
    body.box(0.19, 1.08, 2.81, 3.86, 5.49, 5.61, "brick", "#91624a")
    body.box(0.13, 1.14, 2.75, 3.92, 5.61, 5.74, "concrete", "#c3bdaf")
    if not lod:
        body.box(0.39, 0.88, 3.08, 3.59, 5.74, 5.9, "metal", FLASH)
    place(m, body, b, 1)
