"""Ideal split-bay row between the two east drives. See out/research/ma-112470_900493.md for observations and inferences."""

import math
import numpy as np
from mesh import Mesh

NAME = "ideal_split_drive"
IDS = ["ma-112470_900493"]


def build(b, lod, m, pieces):
    # Work in aisle coordinates, x across the building, y toward the trail.
    ring = np.array(b["ring"])
    sw, se, ne, nw = np.roll(ring, -int(ring[:, 1].argmin()), axis=0)
    width = np.linalg.norm(se - sw)
    length = np.linalg.norm(nw - sw)
    w, l = width / 2, length / 2
    row = Mesh()
    white, edge = "#e1e3df", "#f2f2ed"
    zinc, steel = "#b3bca5", "#737c7b"
    panel = "metal_panel"
    profile = [(-w, 3.11), (0.52, 3.265), (w, 3.15)]
    # Seated grade in centimetres, in wall drawing order (west then east).
    # Second pair sampled 1.5 m into each aisle.
    grades = [
        [-1, 0, 2, 3, -1, 2, 4, 6, 6, 6, 8, 7, 3, 1, -1, -1, -4, -5, -4, -2, -1, -1, -1, -3, -6],
        [-16, 0, 4, 4, 5, 3, 0, -1, -1, 0, -1, -1, 0, 0, 2, 4, 6, 6, 4, 4, 3, 1, 1, 0, -4],
        [0, 0, 0, -2, -5, -1, 1, 3, 3, 3, 5, 4, 2, 1, 1, 0, -2, -3, -4, -5, -6, -5, -4, -3, -3],
        [-19, -4, 0, 1, 2, 1, -2, -5, -5, -4, -4, -5, -5, -6, -4, -1, 2, 2, 1, 1, 1, -1, -2, -2, -6],
    ]

    # Folded roof and matching end infill. Keep the metal joints above the pans.
    for (a, za), (c, zc) in zip(profile, profile[1:]):
        row.poly([(a, -l, za), (c, -l, zc), (c, l, zc), (a, l, za)], "roof_seam", zinc)
        if not lod:
            for y in np.arange(-l + 0.76, l - 0.1, 0.76):
                row.poly(
                    [(a, y, za), (c, y, zc), (c, y + 0.026, zc + 0.024), (a, y + 0.026, za + 0.024)],
                    "metal",
                    "#a7adae",
                )
                row.poly(
                    [
                        (a, y + 0.026, za + 0.024),
                        (c, y + 0.026, zc + 0.024),
                        (c, y + 0.048, zc),
                        (a, y + 0.048, za),
                    ],
                    "metal",
                    edge,
                )
        for side in (-1, 1):
            y = side * l
            for base, colour in ((-0.55, white), (0, edge)):
                if base < 0:
                    face = [(a, y, base), (c, y, base), (c, y, zc - 0.16), (a, y, za - 0.16)]
                else:
                    face = [(a, y, za - 0.16), (c, y, zc - 0.16), (c, y, zc), (a, y, za)]
                row.poly(face if side < 0 else face[::-1], panel, colour)

    for side in (-1, 1):
        y = side * l
        for x in (-w, w):
            guard_y = y + side * 0.19
            row.tube(
                (x, guard_y, -0.36),
                (x, guard_y, 1.15),
                0.082,
                n=6 if lod else 12,
                slot="paint",
                color="#aaa935",
            )
        if lod:
            continue
        for x in np.arange(-w + 0.27, w - 0.1, 0.305):
            row.box(x, x + 0.024, y - 0.022, y + 0.022, 0.09, 2.98, panel, "#caced0", skip="ud")
        row.box(-w, w, y - 0.03, y + 0.03, -0.32, 0.09, "concrete", "#999992")
        row.box(-0.16, 0.16, y - 0.095, y + 0.095, 2.76, 2.91, "metal", "#434c4c")
        row.box(-0.115, 0.115, y - 0.101, y + 0.101, 2.735, 2.79, "lit_glass", "#f7efd7")

    if not lod:
        # Short meter bank almost on axis below the central fixture.
        row.box(-0.33, 0.08, -l - 0.132, -l + 0.01, 0.6, 1.21, "metal", "#a9b1af")
        row.tube((-0.18, -l - 0.13, 1.06), (-0.18, -l - 0.21, 1.06), 0.102, slot="metal", color=steel)
        for x in (-0.22, -0.09):
            row.box(x, x + 0.035, -l - 0.084, -l + 0.015, -0.2, 0.62, "metal", steel)

    def aisle(sign, bays, height, curtain):
        # Both schedules read from the road northward. Turn the west elevation.
        wall = Mesh()
        g, outer = grades[sign == 1], grades[2 + (sign == 1)]

        def sample(line, x):
            return np.interp(x, np.linspace(-l, l, len(line)), line) / 100

        wall.box(-l, l, 0, 0.18, height - 0.24, height, panel, edge, skip="lrud")
        start = -l
        for span in bays if sign == 1 else bays[::-1]:
            end = start + span
            a, c = start + 0.20, end - 0.20
            sill = max(sample(g, x) for x in np.linspace(a, c, 9)) + 0.035
            wall.box(start, end, -0.01, 0.19, -0.5, sill, "concrete", "#97978e", skip="lrbd")

            # A flush concrete apron blends into the lane, with buried toes.
            def toe(x):
                return (sample(g, x) + sample(outer, x)) * 0.5 - 0.018

            wall.poly(
                [(a, -0.75, toe(a)), (c, -0.75, toe(c)), (c, -0.01, sill), (a, -0.01, sill)],
                "concrete",
                "#9c9d95",
            )
            for x in (a, c):
                flank = [(x, -0.75, toe(x)), (x, -0.75, -0.31), (x, -0.01, -0.31), (x, -0.01, sill)]
                wall.poly(flank if x == c else flank[::-1], "concrete", "#858882")
            wall.box(start, end, 0, 0.16, 2.56, height - 0.24, panel, white, skip="lrub")
            wall.box(start, a, 0, 0.17, sill, 2.56, panel, white, skip="ludb")
            wall.box(c, end, 0, 0.17, sill, 2.56, panel, white, skip="rudb")
            wall.poly(
                [(a, 0.125, sill), (c, 0.125, sill), (c, 0.125, 2.56), (a, 0.125, 2.56)], panel, curtain
            )
            if not lod:
                for x in (a, c):
                    wall.box(x - 0.036, x + 0.036, -0.022, 0.095, sill, 2.57, "metal", edge)
                wall.box(a, c, 0.065, 0.129, sill, sill + 0.06, "metal", "#263732")
                wall.box(a - 0.05, c + 0.05, -0.034, 0.07, 2.54, 2.604, "metal", edge)
                for z in np.arange(sill + 0.15, 2.53, 0.102):
                    wall.poly(
                        [(a, 0.116, z), (c, 0.116, z), (c, 0.116, z + 0.015), (a, 0.116, z + 0.015)],
                        panel,
                        "#173632",
                    )
                wall.box(c - 0.28, c - 0.05, 0.058, 0.13, 0.77, 0.87, "metal", steel)
                wall.box(c - 0.14, c - 0.09, 0.024, 0.064, 0.73, 0.822, "metal", "#aaa58e")
                wall.box(
                    (a + c) / 2 - 0.13,
                    (a + c) / 2 + 0.13,
                    0.046,
                    0.13,
                    sill + 0.18,
                    sill + 0.22,
                    "metal",
                    "#b3b6af",
                )
            start = end
        row.add(wall, (sign * w, 0, 0), sign * math.pi / 2)

    # The west elevation changes from half modules to full at the last third.
    pitch = length / 30
    aisle(-1, [pitch / 2] * 38 + [pitch] * 11, 3.11, "#144939")
    # Outermost in the earlier southeast view, before the ninth row.
    aisle(1, [length / 30] * 30, 3.15, "#144939")

    # Map the four corners back to the surveyed quadrilateral, including rounding.
    for k, (x, y, z) in enumerate(row.v):
        u, v = (x + w) / width, (y + l) / length
        xy = (1 - v) * ((1 - u) * sw + u * se) + v * ((1 - u) * nw + u * ne)
        row.v[k] = (*xy, z)
    m.add(row)
