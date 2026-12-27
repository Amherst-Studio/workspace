"""Hadley ranch. Measured stepped ridge and cross gable, designed mid-century fenestration."""

from mesh import Mesh
from math import pi

NAME = "loop_south_ranch"
IDS = ["ma-110875_899628"]
sage = "#97a697"
cream = "#f3ebd6"
cedar = "#92462c"
ash = "#696967"
bronze = "#443d36"


def build(b, lod, m, pieces):
    house = Mesh()
    # Two ridge levels with continuous western rake above the entry.
    for a, z, h in [(-10.8, -2.82, 5.23), (-2.82, 10.8, 5.52)]:
        roof = Mesh()
        for edge in [-5.65, 5.65]:
            e = h - abs(edge - 0.22) * 0.44
            roof.extrude(
                [(0.22, h), (edge, e), (edge, e - 0.14), (0.22, h - 0.14)],
                a,
                z,
                "roof_asphalt",
                ash,
            )
            roof.box(
                a + 0.018,
                z - 0.018,
                edge - 0.05,
                edge + 0.05,
                e - 0.19,
                e - 0.018,
                "paint",
                cream,
            )
        house.add(roof, yaw=pi / 2)
    house.poly(
        [(-5.16, -2.82, 3.14), (5.15, -2.82, 2.84), (-0.22, -2.82, 5.45)],
        "paint",
        cream,
    )
    house.extrude(
        [
            (-2.86, 3.11),
            (0, 4.56),
            (2.86, 3.11),
            (2.86, 2.96),
            (0, 4.41),
            (-2.86, 2.96),
        ],
        -5.96,
        -2.05,
        "roof_asphalt",
        ash,
    )
    house.poly(
        [(-5.88, 2.73, 3.02), (-5.88, -2.73, 3.02), (-5.88, 0, 4.45)], "clapboard", sage
    )
    if not lod:
        for j in range(6):
            width = 0.43 - 0.05 * j
            house.box(
                -5.925,
                -5.87,
                -width,
                width,
                3.46 + j * 0.082,
                3.51 + j * 0.082,
                "wood",
                cream,
            )
    house.box(-5.89, -5.1, -2.75, 2.75, 2.87, 3.06, "paint", cream)
    for y in [-2.42, 2.42]:
        house.box(-5.76, -5.61, y - 0.075, y + 0.075, 0.08, 2.9, "wood", cream)
        house.box(-5.83, -5.54, y - 0.145, y + 0.145, -0.5, 0.63, "brick", cedar)
    house.box(-5.96, -5.1, -2.71, 2.71, -0.42, 0.105, "concrete", "#b4ab9c")
    house.box(-2.46, -1.56, 9.56, 10.49, 3.9, 6.21, "brick", cedar)
    house.box(-2.53, -1.49, 9.49, 10.56, 6.21, 6.34, "concrete", ash)

    def elevation(x, y, angle, half, top, lights, peak=None):
        w = Mesh()

        def part(a, c, l, h, d, col, slot="paint"):
            w.box(
                a, c, -d, -0.08 if d in (0.117, 0.109) else 0, l, h, slot, col, skip="b"
            )

        # Sawn vertical boards at the sheltered entrance.
        w.box(-half, half, 0, 0.16, -1.2, 0.31, "concrete", "#a29788", skip="lrbdu")
        for a, c in zip(
            [-half] + ([-2.3, 2.3] if x < 0 else []),
            ([-2.3, 2.3] if x < 0 else []) + [half],
        ):
            w.box(
                a,
                c,
                0,
                0.12,
                0.31,
                top,
                "board_batten" if a == -2.3 else "clapboard",
                cedar if a == -2.3 else sage,
                skip="lrbdu",
            )
        if peak:
            w.poly(
                [(-half, 0, top), (half, 0, top), (peak[0], 0, peak[1])],
                "clapboard",
                sage,
            )
            for j in range(1 if lod else 8):
                part(-0.5, 0.5, 3.82 + j * 0.06, 3.865 + j * 0.06, 0.065, bronze)
        else:
            a, c = (-half, 2.82) if x < 0 else (-2.82, half)
            part(a, c, top - 0.02, top + 0.27, 0.055, sage, "clapboard")
            part(-half, half, top - 0.19, top - 0.01, 0.08, cream)
        for u, width, sill in lights:
            a = u - width / 2
            c = u + width / 2
            h = 2.31
            part(a - 0.085, c + 0.085, sill - 0.06, h + 0.09, 0.06, cream)
            part(a, c, sill, h, 0.08, "#374957", "glass")
            if lod:
                continue
            for jamb in (a - 0.076, c + 0.006):
                part(jamb, jamb + 0.07, sill + 0.01, h + 0.075, 0.143, cream)
            part(a - 0.12, c + 0.12, sill - 0.09, sill, 0.17, cream)
            for dx in ([-0.28, 0.28] if width > 2 else [0]):
                k = u + width * dx
                part(k - 0.032, k + 0.032, sill, h, 0.117, cream)
            if width > 2:
                for left, right in [(a, u - width * 0.28), (u + width * 0.28, c)]:
                    part(left, right, 1.61, 1.66, 0.109, cream)
        if x > 0 and not lod:
            part(-6.54, -6.19, 0.8, 1.36, 0.13, ash, "metal")
            part(-6.41, -6.34, 0.01, 0.8, 0.11, bronze, "metal")
            part(-6.47, -6.26, 1, 1.2, 0.16, cream)
        if x < 0:
            part(-0.99, 0.59, 0.11, 2.38, 0.10, cream)
            part(-0.89, -0.57, 0.24, 2.28, 0.13, "#68777a", "glass")
            part(-0.49, 0.49, 0.13, 2.28, 0.14, "#d1a24e", "wood")
            if not lod:
                for j in range(3):
                    z = 1.22 + j * 0.31
                    part(-0.38, 0.38, z, z + 0.22, 0.165, bronze)
                    part(-0.34, 0.34, z + 0.03, z + 0.19, 0.18, "#46595b", "glass")
                part(0.31, 0.39, 0.91, 1.14, 0.21, bronze, "metal")
                part(0.34, 0.51, 1, 1.04, 0.25, cream, "metal")
                part(-1.29, -1.13, 1.62, 1.98, 0.16, bronze)
                part(-1.27, -1.15, 1.68, 1.92, 0.19, "#ffe0a2", "lit_glass")
        if not lod:
            for k in (-half, half - 0.115):
                part(
                    k, k + 0.115, 0.28, top - (0.22 if not peak else 0.03), 0.04, cream
                )
            if not peak:
                for k in (-half + 0.26, half - 0.26):
                    part(k, k + 0.085, 0.04, top - 0.15, 0.14, cream, "metal")
        house.add(w, (x, y, 0), angle)

    elevation(
        -5.14,
        0,
        -pi / 2,
        10.42,
        2.99,
        [
            (-7.9, 1.83, 1),
            (-4.54, 1.83, 1),
            (1.52, 1.05, 0.86),
            (5.23, 3.49, 0.62),
            (8.76, 1.6, 1.1),
        ],
    )
    elevation(
        5.14,
        0,
        pi / 2,
        10.42,
        2.81,
        [
            (-8, 2.39, 1),
            (-4.4, 1.8, 0.94),
            (-1.55, 1.1, 1.55),
            (1, 1.45, 1.18),
            (4.8, 2.55, 0.82),
            (8.4, 1.8, 0.98),
        ],
    )
    elevation(0, 10.42, pi, 5.14, 3.11, [(-2.3, 1.7, 1), (2.4, 2, 1)], (0.22, 5.45))
    elevation(
        0,
        -10.42,
        0,
        5.14,
        2.83,
        [(-2.65, 1.48, 1.28), (0.86, 3.1, 0.78)],
        (-0.22, 5.16),
    )
    m.add(house, yaw=0.056)
