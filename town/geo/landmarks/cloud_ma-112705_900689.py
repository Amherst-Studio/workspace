"""South service. Two measured pitches at different levels. Designed workshop and office. See the matching research note for evidence by side."""

from math import atan2, hypot, radians
from mesh import Mesh


NAME = "cloud_ma-112705_900689"
IDS = ["ma-112705_900689"]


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

    trim, frame, shutter = "#244369", "#283746", "#c8cbca"
    box = model.box
    # Tall shed drifts west towards the north. The narrow east margin
    # stays low, as does the dogleg beyond the south eave.
    outline = [
        (-10.48, -16.16),
        (-5.39, -19.21),
        (-5.39, -13.45),
        (9.7, -13.44),
        (8.87, -9.75),
        (11.44, -9.75),
        (11.44, 14.12),
        (-8.55, 14.12),
        (-10.48, 13.46),
    ]

    def low(y):
        return 4.86 + 0.041 * y

    def high(y):
        return 8.65 + 0.041 * y

    def clad(j, openings):
        p, q = outline[j], outline[(j + 1) % 9]
        face(
            p,
            q,
            low(p[1]),
            low(q[1]),
            [-0.1, 0, 0.17, 0.18, 0.28, 0.27, -0.05, -0.08, -0.11][j],
            "block",
            "#a6a49a",
            openings,
        )

    clad(0, [(3, 2, 1.6, 2.57, "light", 3)])
    clad(1, [(3, 1.5, 1.95, 2.9, "vent", 6)])
    clad(2, [(3, 1.1, 0.26, 2.41, "exit", 1), (9, 3.6, 0.29, 3.87, "bay", 8)])
    clad(3, [(2, 1.3, 2.1, 3, "vent", 6)])
    clad(4, [(1.3, 1.1, 1.68, 2.73, "light", 2)])
    clad(
        5,
        [
            (4, 3, 0.41, 3.98, "bay", 8),
            (10, 1.6, 2.4, 3.6, "vent", 8),
            (15, 1.2, 0.4, 2.6, "exit", 1),
            (20, 2.5, 1.72, 3.3, "light", 4),
        ],
    )
    clad(
        6,
        [
            (3.5, 4.2, 0.12, 4.49, "bay", 10),
            (9, 4.2, 0.1, 4.49, "bay", 10),
            (14.5, 4.2, 0.08, 4.49, "bay", 10),
            (18.4, 1.1, 0.05, 2.21, "exit", 1),
        ],
    )
    clad(7, [(1, 1, 1.2, 2.65, "light", 1)])
    clad(
        8,
        [
            (4, 4.8, 0.79, 2.87, "light", 4),
            (8, 2, 0.79, 2.87, "light", 2),
            (10.46, 1.16, 0.03, 2.87, "entry", 1),
            (13.4, 3, 0.79, 2.87, "light", 3),
            (20, 2, 1.97, 3, "light", 3),
            (26, 1.8, 1.9, 2.9, "vent", 7),
        ],
    )
    upper = [(-5.37, -9.49), (9.78, -9.49), (9.23, 14.12), (-6.15, 14.12)]
    model.poly([(*p, low(p[1])) for p in outline], "roof_membrane", "#cdd1cd")
    model.poly([(*p, high(p[1])) for p in upper], "roof_seam", "#e3e2dc")
    for j, p in enumerate(upper):
        q = upper[(j + 1) % 4]
        # Build a separate clerestory above the low roof.
        strip = Mesh()
        dx, dy = q[0] - p[0], q[1] - p[1]
        run = hypot(dx, dy)
        l, r = low(p[1]), low(q[1])
        strip.poly(
            [(0, 0, l), (run, 0, r), (run, 0, r + 3.79), (0, 0, l + 3.79)], "metal_panel", "#e3e4df"
        )
        count = 5 if j % 2 else 3
        for k in range(count):
            u = run * (k + 0.5) / count
            z = l + (r - l) * u / run + 1.21
            strip.box(u - 1.82, u + 1.82, -0.115, 0, z, z + 1.22, "metal", trim)
            strip.box(u - 1.71, u + 1.71, -0.14, -0.112, z + 0.1, z + 1.12, "glass", "#405868")
            if near:
                for s in (-0.86, 0, 0.86):
                    strip.box(
                        u + s - 0.035, u + s + 0.035, -0.19, -0.135, z + 0.09, z + 1.13, "metal", frame
                    )
        strip.tube((0, 0, l + 3.69), (run, 0, r + 3.69), 0.13, n=8, slot="metal", color=trim, caps=False)
        model.add(strip, (*p, 0), atan2(dy, dx))
    box(-12.12, -10.48, 0.83, 5.25, 3, 3.29, "metal", trim)
    box(-12.16, -12.12, 0.83, 5.25, 3.01, 3.1, "metal", "#e4a042")
    if near:
        for y in (1.12, 4.96):
            box(-11.95, -11.82, y - 0.065, y + 0.065, -0.17, 3, "metal", frame)
            box(-12.02, -11.75, y - 0.13, y + 0.13, -0.27, 0.31, "concrete", zinc)
        for x in (-6.97, -1.52, 3.95, 9.57):
            model.tube((x, 14.69, -0.22), (x, 14.69, 1.17), 0.115, slot="metal", color="#dc9926")
        for x in (-4.8, 0.7, 6.2):
            box(x - 0.33, x + 0.33, 14.12, 14.43, 4.71, 4.99, "metal", frame)
            box(x - 0.27, x + 0.27, 14.43, 14.45, 4.74, 4.88, "lit_glass", "#f6e0b8")
        for y in (-9, -2, 8, 13):
            box(11.44, 11.61, y - 0.07, y + 0.07, 0.1, low(y) - 0.17, "metal", trim)
        for y in (2.02, 3.93):
            box(-10.71, -10.48, y - 0.11, y + 0.11, 2.01, 2.36, "metal", trim)
            box(-10.74, -10.71, y - 0.08, y + 0.08, 2.06, 2.28, "lit_glass", "#f2d197")
        box(-12.22, -10.46, 1.57, 4.43, -0.25, 0.017, "concrete", zinc)
        box(-3.19, -1.55, -13.93, -13.43, -0.3, 0.24, "concrete", zinc)
        box(-3.34, -1.4, -14.27, -13.93, -0.2, 0.12, "concrete", zinc)
        for x in range(-5, 10, 2):
            model.tube(
                (x, -9.47, high(-9.47)), (x, 14.1, high(14.1)), 0.026, n=6, slot="metal", color=zinc
            )

    m.add(model, yaw=radians(5.078))
