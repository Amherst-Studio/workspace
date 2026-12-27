"""East Street Commons · ma-110946_900095.

Surveyed roof runs and porch breaks, 2019 one-storey condo record.
Openings, trim, finishes and subdivision below the ridges are designed.
"""

from math import atan2, hypot, radians
from mesh import Mesh

NAME = "cloud_ma-110946_900095"
IDS = ["ma-110946_900095"]
SIDING = "#e0d4bf"
ROOF = "#9c8361"
DOOR = "#344957"
TRIM = "#f5f2e8"
GLASS = "#344451"
IRON = "#434542"


def build(b, lod, m, pieces):
    house = Mesh()

    def slope(a, b, c, d):
        # Shingle skin, soffit and the four edges of the rake.
        top = [a, b, c, d]
        if (b[0] - a[0]) * (c[1] - a[1]) < (b[1] - a[1]) * (c[0] - a[0]):
            top.reverse()
        under = [(x, y, z - 0.16) for x, y, z in top]
        house.poly(top, "roof_asphalt", ROOF)
        house.poly(under[::-1], "paint", TRIM)
        for j in range(4):
            house.poly([under[j - 1], under[j], top[j], top[j - 1]], "paint", TRIM)

    def ridge(axis, start, end, left, peak, right, height, ends, eave=3.56):
        # Axis of run, then the three cross-section stations in survey metres.
        def p(u, v, z):
            return (u, v, z) if axis == "x" else (v, u, z)

        for edge in (left, right):
            slope(p(start, edge, eave), p(end, edge, eave), p(end, peak, height), p(start, peak, height))
        for sign in ends:
            u = start + 0.23 if sign == "-" else end - 0.23
            face = [
                p(u, left, 3.4),
                p(u, right, 3.4),
                p(u, right, eave - 0.12),
                p(u, peak, height - 0.12),
                p(u, left, eave - 0.12),
            ]
            if (sign == "-") == (axis == "x"):
                face.reverse()
            house.poly(face, "clapboard", SIDING)
            if not lod and height > 5.6 and end - start > 2.45:
                vent = Mesh()
                vent.box(-0.32, 0.32, -0.06, 0.015, 4.59, 5.27, "paint", TRIM)
                vent.box(-0.25, 0.25, -0.08, -0.06, 4.66, 5.2, "metal", IRON)
                for j in range(6):
                    z = 4.67 + j * 0.09
                    vent.box(-0.26, 0.26, -0.11, -0.08, z, z + 0.04, "metal", TRIM)
                house.add(
                    vent, p(u, peak, 0), radians((90 if axis == "x" else 180) + (180 if sign == "-" else 0))
                )

    def wall(a, b, openings=(), floor=0.08):
        # Walk the outside counterclockwise. Stations start at the first corner.
        f = Mesh()
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = hypot(dx, dy)

        def panel(l, r, y, z, t, slot, col):
            f.poly([(l, y, z), (r, y, z), (r, y, t), (l, y, t)], slot, col)

        def trim(l, r, z, t, depth=0.07, col=TRIM):
            f.box(l, r, -depth, 0.13, z, t, "paint", col, skip="b" if l > 0 and r < length else "blrud")

        panel(0, length, 0, -1.2, floor, "concrete", "#999387")
        cursor = 0
        for x, kind in openings:
            width = {
                "garage": 2.84,
                "entry": 1.05,
                "patio": 2.32,
                "pair": 1.85,
                "sash": 0.93,
                "high": 0.76,
                "trio": 2.65,
            }[kind]
            l, r = x - width / 2, x + width / 2
            assert l > cursor + 0.13 and r < length - 0.13, (a, x, length)
            z = {"sash": 0.81, "pair": 0.78, "trio": 0.67, "high": 1.42}.get(kind, floor)
            t = floor + 2.36 if kind == "garage" else floor + 2.14 if kind in ("entry", "patio") else 2.32
            panel(cursor, l, 0, floor, 3.4, "clapboard", SIDING)
            if z > floor:
                panel(l, r, 0, floor, z, "clapboard", SIDING)
            panel(l, r, 0, t, 3.4, "clapboard", SIDING)
            cursor = r
            color = DOOR if kind == "entry" else TRIM if kind == "garage" else GLASS
            panel(
                l, r, 0 if lod else 0.115, z, t, "paint" if kind in ("entry", "garage") else "glass", color
            )
            if lod:
                if kind == "garage":
                    panel(l + 0.2, r - 0.2, -0.02, t - 0.49, t - 0.18, "glass", GLASS)
                continue
            trim(l - 0.095, l + 0.04, z, t)
            trim(r - 0.04, r + 0.095, z, t)
            trim(l - 0.115, r + 0.115, t - 0.035, t + 0.12, 0.088)
            trim(l - 0.085, r + 0.085, z - 0.05, z + 0.04, 0.12)
            if kind == "garage":
                # Bronze coach lamp and glazed upper row.
                f.box(l - 0.43, l - 0.23, -0.19, 0, 1.88, 2.16, "lit_glass", "#fff1d7")
                f.box(l - 0.47, l - 0.19, -0.24, 0, 2.16, 2.22, "metal", IRON)
                f.box(l - 0.45, l - 0.21, -0.21, 0, 1.82, 1.88, "metal", IRON)
                for j in range(4):
                    h = z + 0.08 + j * 0.57
                    for k in range(4):
                        u = l + 0.1 + k * 0.67
                        f.box(u, u + 0.61, 0.07, 0.118, h, h + 0.48, "paint", "#d8d7cc")
                        f.box(
                            u + 0.05,
                            u + 0.56,
                            0.045,
                            0.07,
                            h + 0.06,
                            h + 0.42,
                            "glass" if j == 3 else "paint",
                            GLASS if j == 3 else TRIM,
                        )
                f.box(l - 0.1, r + 0.1, -0.55, 0.02, z - 0.12, z - 0.015, "concrete", "#ada89e")
            elif kind == "entry":
                trim(l + 0.1, r - 0.1, t - 0.9, t - 0.14, 0.015)
                panel(l + 0.15, r - 0.15, -0.022, t - 0.84, t - 0.2, "glass", GLASS)
                for u in [x - 0.14, x + 0.14]:
                    trim(u - 0.012, u + 0.012, t - 0.84, t - 0.2, 0.035)
                trim(l + 0.14, r - 0.14, t - 0.53, t - 0.51, 0.04)
                for u in (l + 0.12, x + 0.04):
                    trim(u, u + 0.36, z + 0.18, z + 1.06, 0.01, DOOR)
                f.box(r - 0.16, r - 0.09, -0.07, 0.12, z + 0.88, z + 1.13, "metal", IRON)
                f.box(r - 0.28, r - 0.1, -0.12, -0.06, z + 0.98, z + 1.02, "metal", IRON)
                f.box(l - 0.39, l - 0.23, -0.22, 0, 1.78, 2.1, "lit_glass", "#ffe6ac")
                for h in [1.74, 2.1]:
                    f.box(l - 0.43, l - 0.19, -0.255, 0, h, h + 0.05, "metal", IRON)
            else:
                n = {"pair": 2, "patio": 2, "trio": 3}.get(kind, 1)
                for j in range(1, n):
                    u = l + width * j / n
                    trim(u - 0.045, u + 0.045, z + 0.04, t - 0.035, 0.04)
                if kind != "patio":
                    h = (z + t) / 2
                    trim(l + 0.04, r - 0.04, h - 0.027, h + 0.027, 0.023)
                    for j in range(n):
                        u = l + width * (j + 0.5) / n
                        trim(u - 0.012, u + 0.012, h + 0.03, t - 0.04, 0.012)
                else:
                    f.box(x + 0.09, x + 0.13, -0.07, 0.12, 1, 1.32, "metal", IRON)
        panel(cursor, length, 0, floor, 3.4, "clapboard", SIDING)
        if not lod:
            trim(0, 0.115, floor, 3.26, 0.04)
            trim(length - 0.115, length, floor, 3.26, 0.04)
            trim(0, length, 3.26, 3.4, 0.06)
        house.add(f, (*a, 0), atan2(dy, dx))

    def porch(l, r, wall_y, lip, posts, level):
        s = 1 if lip > wall_y else -1
        house.box(l, r, wall_y, lip, -0.65, level, "concrete", "#bbb5a8")
        y = lip - s * 0.22
        house.box(l, r, y - 0.11, y + 0.11, 3.04, 3.46, "wood", TRIM)
        for x in posts:
            house.box(x - 0.105, x + 0.105, y - 0.105, y + 0.105, level, 3.04, "wood", TRIM, skip="du")
            if not lod:
                for z in [level, 2.88]:
                    house.box(x - 0.15, x + 0.15, y - 0.15, y + 0.15, z, z + 0.155, "paint", TRIM)

    def rain(x, y):
        if lod:
            return
        house.box(x - 0.052, x + 0.052, y - 0.052, y + 0.052, 0.15, 3.43, "metal", TRIM)
        for h in [0.38, 2.72]:
            house.box(x - 0.06, x + 0.06, y - 0.06, y + 0.06, h, h + 0.045, "metal", "#969588")

    def rail(l, r, y, z):
        for h in (z + 0.16, z + 0.89):
            house.box(l, r, y - 0.052, y + 0.052, h, h + 0.074, "wood", TRIM)
        count = round((r - l) / 0.14)
        for j in range(count):
            x = l + (r - l) * (j + 0.5) / count
            house.box(x - 0.021, x + 0.021, y - 0.022, y + 0.022, z + 0.234, z + 0.89, "wood", TRIM)

    def meter(x, y):
        house.box(x - 0.17, x + 0.17, y - 0.18, y, 1, 1.49, "metal", "#898c89")
        house.tube((x, y - 0.18, 1.28), (x, y - 0.26, 1.28), 0.108, n=14, slot="glass", color="#9ca8a7")
        house.box(x - 0.034, x + 0.034, y - 0.11, y - 0.04, -0.12, 1, "metal", IRON)

    # Keep the west rake inside the narrow slot. Low shed on the east.
    ridge("x", -6.9, 7.87, -7.48, -3.19, 1.18, 6.97, "+-")
    ridge("y", -3.23, 9.14, -5.98, -1.78, 2.43, 6.99, "+")
    slope((-0.23, -1.7, 5.78), (6.66, -1.7, 3.57), (6.66, 5.35, 3.57), (-0.23, 5.35, 5.78))
    ridge("y", -7.77, -4.18, -1.58, 0.47, 2.53, 6.11, "-")
    wall((-6.66, -7.19), (-1.36, -7.19), [(1.38, "sash"), (3.62, "pair")], -0.14)
    wall((-1.36, -7.19), (-1.36, -5.32))
    wall((-1.36, -5.32), (2.27, -5.32), [(1, "sash"), (2.52, "entry")], -0.14)
    wall((2.27, -5.32), (2.27, -7.19))
    wall((2.27, -7.19), (7.63, -7.19), [(2.94, "garage")], -0.21)
    wall((7.63, -7.19), (7.63, 0.9), [(2.38, "high"), (5.8, "pair")])
    wall((7.63, 0.9), (6.38, 0.9))
    wall((6.38, 0.9), (6.38, 5.08), [(1.97, "pair")])
    wall((6.38, 5.08), (2.16, 5.08), [(2.13, "patio")])
    wall((2.16, 5.08), (2.16, 8.9), [(1.92, "sash")])
    wall((2.16, 8.9), (-5.69, 8.9), [(1.83, "pair"), (5.32, "trio")])
    wall((-5.69, 8.9), (-5.69, 0.9), [(2.06, "sash"), (4.17, "sash"), (6.53, "high")])
    wall((-5.69, 0.9), (-6.66, 0.9))
    wall((-6.66, 0.9), (-6.66, -7.19), [(2.28, "high"), (5.73, "high")])
    porch(-1.38, 2.29, -5.32, -7.55, [-1.14, 2.05], -0.145)
    rain(7.7, -6.92)
    rain(-5.76, 8.64)
    house.poly(
        [(6.38, 5.07, 3.4), (-0.23, 5.07, 3.4), (-0.23, 5.07, 5.69), (6.38, 5.07, 3.56)],
        "clapboard",
        SIDING,
    )
    if not lod:
        rail(-1.03, 0.13, -7.33, -0.145)
        house.box(0.18, 2.22, -7.98, -7.55, -0.58, -0.27, "concrete", "#b6b2a9")
        house.box(0.06, 0.2, -7.4, -7.26, -0.145, 0.94, "wood", TRIM)
        meter(2.86, -7.19)
    # Small galvanized flue on the garden slope, like the entrance photograph.
    if not lod:
        x, y, roof = -2.76, 3.4, 6.18
        house.tube((x, y, roof - 0.35), (x, y, roof + 0.66), 0.098, n=12, slot="metal", color="#a5a6a3")
        house.tube((x, y, roof + 0.66), (x, y, roof + 0.74), 0.15, n=12, slot="metal", color=IRON)
    m.add(house, at=(1.78, 0.36, 0), yaw=radians(11.45))
