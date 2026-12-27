"""West yard. Survey gable and shed, designed brick counter and loading court. See the matching research note for evidence by side."""

from math import atan2, hypot, radians
from mesh import Mesh


NAME = "cloud_ma-112596_900716"
IDS = ["ma-112596_900716"]


def build(b, lod, m, pieces):
    model = Mesh()
    near = lod == 0
    dark = "#303c43"
    zinc = "#abb4b6"

    def face(a, b, left, right, base, material, color, openings):
        """Cut the elevation in running metres. Positive local y goes indoors."""
        wall = Mesh()
        box = wall.box
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = hypot(dx, dy)

        def height(s):
            return left + (right - left) * s / length

        def pier(x, y):
            if y - x > 0.001:
                wall.poly(
                    [(x, 0, -1.2), (y, 0, -1.2), (y, 0, height(y)), (x, 0, height(x))], material, color
                )

        end = 0
        for center, width, sill, head, kind, panes in openings:
            x, y = center - width / 2, center + width / 2
            assert end <= x < y <= length and head < min(height(x), height(y))
            pier(end, x)
            end = y
            wall.poly([(x, 0, head), (y, 0, head), (y, 0, height(y)), (x, 0, height(x))], material, color)
            wall.poly([(x, 0, -1.2), (y, 0, -1.2), (y, 0, sill), (x, 0, sill)], material, color)
            glass = kind in ("entry", "light")
            paint = "#29434f" if glass else (trim if kind == "exit" else shutter)
            slot = "glass" if glass else "metal_panel"
            depth = 0.18 if near else 0
            wall.poly(
                [(x, depth, sill), (y, depth, sill), (y, depth, head), (x, depth, head)], slot, paint
            )
            if not near:
                continue
            for u in (x, y - 0.09):
                box(u, u + 0.09, -0.055, 0.19, sill + 0.025, head - 0.1, "metal", frame)
            box(x, y, -0.06, 0.20, head - 0.1, head, "metal", frame)
            box(x - 0.04, y + 0.04, -0.11, 0.21, sill - 0.055, sill + 0.025, "concrete", zinc)
            if glass:
                for j in range(1, panes):
                    u = x + width * j / panes
                    box(u - 0.036, u + 0.036, 0.035, 0.19, sill + 0.03, head - 0.1, "metal", frame)
                h = sill + 2.14 if kind == "entry" else head - (head - sill) * 0.26
                box(x + 0.09, y - 0.09, 0.028, 0.175, h - 0.035, h + 0.035, "metal", frame)
            if kind in ("entry", "exit"):
                for u in [center - 0.13, center + 0.13] if panes == 2 else [y - 0.22]:
                    box(u - 0.022, u + 0.022, 0.025, 0.185, sill + 0.87, sill + 1.23, "metal", zinc)
                box(x + 0.13, x + 0.43, 0.05, 0.185, sill + 1.98, sill + 2.055, "metal", dark)
                box(x + 0.09, y - 0.09, 0.095, 0.17, sill + 0.04, sill + 0.17, "metal", frame)
            if kind == "bay":
                for j in range(1, panes):
                    h = sill + (head - sill) * j / panes
                    box(x + 0.09, y - 0.09, 0.123, 0.181, h - 0.015, h + 0.015, "metal", dark)
                for j in range(4):
                    u = x + width * (j + 0.5) / 4
                    box(
                        u - 0.09 * width,
                        u + 0.09 * width,
                        0.08,
                        0.165,
                        sill + 1.52,
                        sill + 1.88,
                        "glass",
                        dark,
                    )
            if kind == "vent":
                for j in range(panes):
                    h = sill + 0.1 + j * (head - sill - 0.2) / panes
                    box(x + 0.09, y - 0.09, 0.01, 0.17, h, h + 0.048, "metal", dark)
        pier(end, length)
        if near:
            box(0.045, length - 0.045, -0.035, 0.035, -1.19, base, "concrete", "#82847f")
            wall.poly(
                [
                    (0, -0.06, left - 0.16),
                    (length, -0.06, right - 0.16),
                    (length, -0.06, right),
                    (0, -0.06, left),
                ],
                "metal",
                trim,
            )
            wall.poly(
                [(0, -0.06, left), (length, -0.06, right), (length, 0, right), (0, 0, left)],
                "metal",
                trim,
            )
        model.add(wall, (*a, 0), atan2(dy, dx))

    trim, frame, shutter = "#345452", "#dcc8a0", "#84948c"
    brick, siding = "#905844", "#b4b6a4"
    box = model.box
    # Ridge continues through the full depth, beyond the stepped east corner.
    a, b, c, d, e, f, g, h, i, j = [
        (-21.59, -13.03),
        (2.8, -13.03),
        (19.3, -13.03),
        (19.3, -5.38),
        (27.31, -5.38),
        (27.31, 17.58),
        (2.8, 17.58),
        (-21.59, 17.58),
        (-21.59, -38.77),
        (-15.66, -38.77),
    ]
    k = (-15.66, -13.03)

    def roof(points, z):
        model.poly([(x, y, z(x)) for x, y in points], "roof_membrane", "#deded6")

    roof([a, b, g, h], lambda x: 5.01 + 0.043 * (x - 2.8))
    roof([b, c, d, e, f, g], lambda x: 5.01 - 0.043 * (x - 2.8))
    roof([i, j, k, a], lambda x: 3.24 + 0.048 * (x + 21.59))

    def hall(p, q, openings, finish=brick):
        face(
            p,
            q,
            5.01 - 0.043 * abs(p[0] - 2.8),
            5.01 - 0.043 * abs(q[0] - 2.8),
            0.09,
            "brick" if finish == brick else "metal_panel",
            finish,
            openings,
        )

    hall(f, g, [(5, 3, 1.7, 3, "light", 4), (14, 4, 1.7, 3, "light", 5)], siding)
    hall(
        g,
        h,
        [
            (5, 4.6, 0.84, 3, "light", 5),
            (10, 2, 0.22, 3, "entry", 2),
            (14, 4, 0.84, 3, "light", 4),
            (20, 2.6, 1.2, 3, "light", 3),
        ],
    )
    hall(h, a, [(v, 3.4, 2.08, 3.1, "light", 4) for v in (4, 11, 18, 25)], siding)
    hall(
        k, b, [(4, 1.1, 0.18, 2.35, "exit", 1), (10, 4, 0.18, 3.7, "bay", 8), (15, 1.6, 2, 3, "vent", 7)]
    )
    hall(b, c, [(4, 4, 0.18, 3.7, "bay", 8), (11, 4, 0.18, 3.7, "bay", 8)])
    hall(c, d, [(3, 2, 1.3, 2.7, "light", 2)])
    hall(d, e, [(3, 1, 0.09, 2.25, "exit", 1), (6, 1.3, 1.8, 2.6, "vent", 6)])
    hall(e, f, [(s, 3.4, 1.5, 2.95, "light", 4) for s in (4, 10, 17)], siding)
    # Close the step above the lean-to on the south gable.
    model.poly([(*a, 3.24), (*k, 3.52), (*k, 4.216), (*a, 3.96)], "metal_panel", siding)
    face(a, i, 3.24, 3.24, 0.05, "block", siding, [(v, 1.6, 1.8, 2.55, "vent", 6) for v in (5, 19)])
    face(i, j, 3.24, 3.52, 0.05, "block", siding, [(3, 2, 1.45, 2.45, "light", 3)])
    face(
        j,
        k,
        3.52,
        3.52,
        0.05,
        "block",
        siding,
        [(v, 3.3, 0.16, 2.95, "bay", 7) for v in (4, 9, 14, 19)] + [(23, 1, 0.16, 2.3, "exit", 1)],
    )
    box(-14, 0, 17.5, 19.15, 3.13, 3.4, "metal", trim)
    box(-17.2, -14.9, 1.3, 3, 4.26, 5.94, "metal_panel", zinc)
    if near:
        box(-8.48, -5.92, 17.56, 18.86, -0.16, 0.205, "concrete", zinc)
        box(-8.58, -5.82, 18.86, 19.18, -0.2, 0.105, "concrete", zinc)
        for x in (-8.7, -5.65):
            box(x - 0.14, x + 0.14, 17.73, 17.95, 2.12, 2.48, "metal", dark)
            box(x - 0.105, x + 0.105, 17.95, 17.99, 2.15, 2.37, "lit_glass", "#f4d293")
        box(-17, -15.1, 1.45, 2.85, 5.94, 6, "metal", dark)
        box(-14, 0, 19.15, 19.2, 3.15, 3.21, "metal", frame)
        for x in (-13.75, -0.25):
            box(x - 0.08, x + 0.08, 18.82, 18.98, 0, 3.13, "metal", trim)
            box(x - 0.16, x + 0.16, 18.75, 19.05, -0.4, 0.45, "concrete", zinc)
        for x in (-20, -14.9, -8.7, -5.65, 1, 6, 10, 18, 25):
            box(x - 0.09, x + 0.09, 17.58, 17.74, 0.12, 3.94, "brick", brick)
        for y in (-34, -29, -24, -19):
            box(-15.66, -15.43, y - 0.24, y + 0.24, 3, 3.19, "metal", dark)
        for x in (-9.7, -4, 4, 9.5, 16.6):
            model.tube((x, -13.58, -0.2), (x, -13.58, 1.21), 0.105, slot="metal", color="#d59b38")
        for y in (-10, 2, 14):
            box(-21.75, -21.59, y - 0.07, y + 0.07, 0, 3.78, "metal", trim)

    m.add(model, yaw=radians(17.613))
