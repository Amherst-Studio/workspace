"""Golden Court northeast. Survey gable and plan, individual entries per Housing
Authority. Brickwork, siding, fenestration and porch layout are designed.
"""

from pathlib import Path
from kit import module
from math import pi
from mesh import Mesh

court = module(str(Path(__file__).with_name("cloud_ma-110377_899894.py")))
TRIM, FLASH = court.TRIM, court.FLASH
gable, wall, place = court.gable, court.wall, court.place

NAME = "golden_court_ne"
IDS = ["ma-110414_899943"]


def build(b, lod, m, pieces):
    body = Mesh()

    def brick(span, schedule):
        return wall(span, schedule, "brick", "#92624f", "#31586b", lod)

    x, y = 11.58, 4.36
    gable(body, x, y, -0.61, 4.12, "#636463", "#c2c4b4", lod)
    # Paired lean-tos with broad end fins facing the turning circle.
    turn = brick(
        x,
        [
            (-9.55, 1.52, 0.86),
            (-6.96, 1.04, 0.062),
            (-4.39, 1.04, 0.062),
            (-1.96, 1.59, 0.75),
            (1.68, 1.86, 0.75),
            (4.17, 1.04, 0.062),
            (6.87, 1.04, 0.062),
            (9.59, 1.66, 0.85),
        ],
    )
    for a, bay in [(-7.98, -3.38), (3.15, 7.97)]:
        turn.box(a, bay, -1.51, 0.02, -0.41, 0.049, "concrete", "#b9b5a9")
        turn.extrude(
            [(0, 2.57), (-1.37, 2.39), (-1.37, 2.25), (0, 2.43)], a, bay, "metal_panel", "#667577"
        )
        for j in (a + 0.08, bay - 0.08):
            turn.box(j - 0.075, j + 0.075, -1.24, 0, 0.049, 2.31, "brick", "#895844")
            if not lod:
                turn.box(j - 0.09, j + 0.09, -1.26, -1.22, 0.06, 2.29, "paint", TRIM)
        if not lod:
            c = (a + bay) / 2
            turn.box(c - 0.44, c + 0.44, -0.44, 0, 0.41, 0.49, "wood", "#947458")
            for h in (0.57, 0.7, 0.83):
                turn.box(c - 0.44, c + 0.44, -0.056, 0, h, h + 0.091, "wood", "#896846")
            for j in (c - 0.33, c + 0.33):
                turn.box(j - 0.04, j + 0.04, -0.36, -0.07, 0.049, 0.41, "metal", FLASH)
    body.add(turn, (0, -y, 0))
    field = brick(
        x,
        [
            (-9.74, 1.46, 0.82),
            (-7.66, 1, 0.97),
            (-4.48, 1.83, 0.79),
            (-1.37, 0.91, 1.37),
            (1.17, 1.09, 1.2),
            (3.8, 1.76, 0.77),
            (7, 0.88, 1.37),
            (9.5, 1.72, 0.77),
        ],
    )
    for j in (-6.22, 5.56):
        field.tube((j, -0.16, 0), (j, -0.16, 1.36), 0.045, n=6, slot="metal", color=FLASH)
        field.box(j - 0.19, j + 0.19, -0.23, 0, 1.03, 1.44, "metal", "#a19e92")
    body.add(field, (0, y, 0), pi)
    body.add(brick(y, [(-1.32, 2.26, 0.7), (2.14, 0.82, 1.26)]), (x, 0, 0), pi / 2)
    body.add(brick(y, [(-2.12, 1.58, 0.79), (1.7, 1.53, 0.79)]), (-x, 0, 0), -pi / 2)
    place(m, body, b, 2)
