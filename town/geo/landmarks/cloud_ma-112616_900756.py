"""Road end. Measured asymmetric roof with a west extension. Designed display room. See the matching research note for evidence by side."""

from math import atan2, hypot, radians
from mesh import Mesh


NAME = "cloud_ma-112616_900756"
IDS = ["ma-112616_900756"]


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

    trim, frame, shutter = "#873f32", "#363c40", "#ada698"
    box = model.box
    north, south = 16.92, -14.1
    a, b, c, d = (8.54, north), (1.85, north), (-4.9, north), (-4.9, 2)
    e, f, g, h = (-10.88, 2), (-10.88, south), (1.85, south), (8.54, south)

    def z(x):
        return 4.47 - abs(x - 1.85) * 0.083

    for outline in ([g, h, a, b], [f, g, b, c, d, e]):
        model.poly([(x, y, z(x)) for x, y in outline], "roof_seam", "#d4d4c8")

    def side(p, q, openings, paint="#ddcfac"):
        face(p, q, z(p[0]), z(q[0]), 0.13, "stucco", paint, openings)

    side(a, b, [(3.3, 5, 0.69, 2.96, "light", 5)])
    side(b, c, [(1.15, 1.25, 0.29, 2.98, "entry", 1), (4.35, 3.72, 0.69, 2.96, "light", 3)])
    side(c, d, [(3, 4, 0.69, 2.96, "light", 4), (10, 3.8, 1.22, 2.8, "light", 3)])
    side(d, e, [(3, 2.3, 1.55, 2.6, "light", 3)])
    side(
        e,
        f,
        [
            (3, 1.12, 0.18, 2.32, "exit", 1),
            (7.7, 3.4, 0.17, 2.96, "bay", 7),
            (13, 2, 1.55, 2.57, "light", 2),
        ],
        "#baae96",
    )
    side(f, g, [(4, 2, 2, 2.9, "vent", 7), (9, 2, 2, 2.9, "vent", 7)])
    side(g, h, [(3, 2, 1.95, 3, "light", 3)])
    side(h, a, [(v, 2.2, 1.9, 2.95, "light", 3) for v in (4, 11, 18, 26)], "#cabea2")
    # Folded red brow turns just the display corner.
    box(-5.1, 8.52, north, 18.22, 3.02, 3.31, "metal", trim)
    box(-6.05, -4.9, 10.85, north, 3.02, 3.31, "metal", trim)
    for l, r in [(-4.74, -0.1), (1.48, 8.35)]:
        box(l, r, 16.92, 17.04, 0.31, 0.58, "brick", "#915939")
    box(-0.2, 1.53, 16.89, 17.68, -0.25, 0.27, "concrete", "#aea696")
    if near:
        box(-0.38, 1.71, 17.68, 18.01, -0.22, 0.14, "concrete", zinc)
        for y in (-12, -6, 0, 8, 14):
            box(8.54, 8.68, y - 0.065, y + 0.065, -0.12, 3.72, "metal", trim)
        for x in (-4.56, 1.85, 8.2):
            box(x - 0.12, x + 0.12, north, 17.14, 0.07, 3.02, "brick", "#904c36")
        for x in (-4.35, 1.67, 7.94):
            model.tube((x, 17, 3.77), (x, 18.04, 3.3), 0.035, slot="metal", color=dark)
        for x in (-0.13, 1.55):
            box(x - 0.09, x + 0.09, 16.92, 17.28, 2.13, 2.48, "metal", dark)
            box(x - 0.06, x + 0.06, 17.28, 17.31, 2.18, 2.42, "lit_glass", "#ffe6b8")
        for y in (-13, 1):
            box(-11.03, -10.88, y - 0.07, y + 0.07, 0.1, 3.4, "metal", trim)
        for x in (-5.1, 5.7):
            box(x - 0.32, x + 0.32, -2.9, -2.23, z(x) - 0.12, 4.95, "metal", zinc)
            box(x - 0.42, x + 0.42, -3, -2.13, 4.95, 5.08, "metal", dark)
        for y in range(-13, 17, 2):
            for x in (-10.88 if y < 2 else -4.9, 8.54):
                model.tube((1.85, y, 4.47), (x, y, z(x)), 0.027, n=6, slot="metal", color=zinc)

    m.add(model, yaw=radians(8.474))
