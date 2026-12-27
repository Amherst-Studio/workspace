"""2019 store. Measured deck and towers, frontage informed by the locator illustration. See the matching research note for evidence by side."""

from math import atan2, hypot, radians
from mesh import Mesh


NAME = "cloud_ma-112683_900769"
IDS = ["ma-112683_900769"]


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

    trim, frame, shutter = "#edece5", "#cfd2cf", "#6a767c"
    body, base = "#858a8f", "#547182"
    box = model.box
    x, y = 14.78, 25.28
    a, b, c, d = (x, -y), (x, y), (-x, y), (-x, -y)
    model.poly([(*a, 5.76), (*b, 5.76), (*c, 6.39), (*d, 6.39)], "roof_membrane", "#ecece6")
    face(
        b,
        c,
        5.76,
        6.39,
        -0.29,
        "block",
        body,
        [(3, 1.15, -0.16, 2.04, "exit", 1), (10, 8.6, 1, 3.69, "light", 7)],
    )
    face(
        c,
        d,
        6.39,
        6.39,
        0.02,
        "block",
        body,
        [
            (10, 7.6, 0.95, 3.69, "light", 6),
            (19.8, 2.7, 0.36, 3.68, "light", 2),
            (22.48, 2.5, 0.12, 3.68, "entry", 2),
            (25.16, 2.7, 0.36, 3.68, "light", 2),
            (34, 6, 0.95, 3.69, "light", 5),
            (46, 1.12, 0.1, 2.33, "exit", 1),
        ],
    )
    face(
        d,
        a,
        6.39,
        5.76,
        -0.05,
        "block",
        body,
        [
            (4, 1.1, 0.1, 2.29, "exit", 1),
            (12, 3.8, 0.12, 4.14, "bay", 9),
            (21, 3.8, 0.12, 4.14, "bay", 9),
            (27, 1.6, 2, 3, "vent", 7),
        ],
    )
    face(
        a,
        b,
        5.76,
        5.76,
        0.25,
        "block",
        body,
        [
            (6, 1.15, 0.43, 2.61, "exit", 1),
            (14, 2, 2.9, 4, "vent", 8),
            (28, 2, 2.9, 4, "vent", 8),
            (42, 1.15, 0.45, 2.63, "exit", 1),
        ],
    )

    # Two high returns in the laser data. The west one straddles the doors.
    def fascia(origin, angle, length, center, columns, skirt):
        w = Mesh()
        panel = w.box
        panel(0.01, length - 0.01, -0.11, 0.12, 3.81, 6.54, "stucco", trim)
        panel(0.02, length - 0.02, -0.18, 0.18, 6.48, 6.64, "metal", frame)
        for lo, hi in skirt:
            panel(lo + 0.01, hi - 0.01, -0.045, 0.01, 0.02, 0.84, "block", base)
            panel(lo + 0.02, hi - 0.02, -0.07, 0.03, 0.84, 0.93, "metal", trim)
        for s in columns:
            panel(s - 0.13, s + 0.13, -0.17, 0.04, -0.16, 6.46, "stucco", trim)
        panel(center - 4.68, center + 4.68, -0.36, 1.1, 3.76, 7.48, "stucco", trim)
        panel(center - 4.8, center + 4.8, -0.45, 1.2, 7.44, 7.61, "metal", frame)
        for s in (center - 4.31, center + 4.31):
            panel(s - 0.34, s + 0.34, -0.38, 0.12, -0.2, 4.08, "stucco", trim)
        if near:
            panel(center - 3.39, center + 3.39, -0.392, -0.36, 4.51, 4.83, "metal", base)
            for j in range(-3, 4):
                s = center + j
                w.tube((s, -0.36, 6.42), (s, -0.92, 6.61), 0.043, slot="metal", color=dark)
                panel(s - 0.16, s + 0.16, -1.1, -0.77, 6.47, 6.64, "metal", dark)
            for s in columns[1:-1]:
                panel(s + 0.24, s + 0.75, -0.34, 0.01, 3.66, 3.92, "metal", dark)
        model.add(w, (*origin, 0), radians(angle))

    fascia(b, 180, 29.56, 20, [0.35, 5.1, 14.9, 29.17], [(0, 2.37), (3.64, 29.56)])
    fascia(
        c,
        270,
        50.56,
        22.48,
        [0.35, 5.5, 14.5, 29.8, 38, 44, 50.21],
        [(0, 18.3), (26.7, 45.4), (46.6, 50.56)],
    )
    box(-16.28, -14.79, -0.98, 6.56, 3.72, 3.94, "metal", dark)
    for v in (17.35, 4.85, -8.15, -18.2):
        box(0.16, 3.45, v - 1, v + 1, 5.92, 7.48, "metal_panel", zinc)
        if near:
            for u in (1, 2.58):
                model.tube((u, v, 7.48), (u, v, 7.57), 0.61, n=16, slot="metal", color=dark)
            for j in range(6):
                box(0.39, 3.25, v - 1.03, v - 0.99, 6.42 + j * 0.14, 6.48 + j * 0.14, "metal", dark)
    if near:
        box(-16.47, -14.76, 0.96, 4.64, -0.23, 0.104, "concrete", zinc)
        for v in (-0.43, 6.03):
            model.tube((-16.06, v, -0.22), (-16.06, v, 1.05), 0.103, slot="metal", color=frame)
        for v in (-23, -16, -8, 0, 7, 14, 22):
            box(x, x + 0.21, v - 0.11, v + 0.11, 0.22, 5.69, "metal", frame)
        for v in (1, 4.6):
            box(-15.92, -15.49, v - 0.12, v + 0.12, 3.65, 3.72, "lit_glass", "#f8edcc")
        for u in (-5.2, -0.4, 3.8, 8.6):
            model.tube((u, -25.94, -0.1), (u, -25.94, 1.15), 0.105, slot="metal", color="#d99c33")

    m.add(model, yaw=radians(6.916))
