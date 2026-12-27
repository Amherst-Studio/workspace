"""East Street Commons · ma-110970_900102.

Surveyed roof runs and porch breaks, 2019 one-storey condo record.
Openings, trim, finishes and subdivision below the ridges are designed.
"""

from math import atan2, hypot, radians
from mesh import Mesh

NAME = "cloud_ma-110970_900102"
IDS = ["ma-110970_900102"]
SIDING = "#c3c2af"
ROOF = "#957e5c"
DOOR = "#654035"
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
                trim(l + 0.1, r - 0.1, t - 0.65, t - 0.14, 0.015)
                panel(l + 0.15, r - 0.15, -0.022, t - 0.59, t - 0.2, "glass", GLASS)
                for u in [x]:
                    trim(u - 0.012, u + 0.012, t - 0.59, t - 0.2, 0.035)
                trim(l + 0.14, r - 0.14, t - 0.41, t - 0.39, 0.04)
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

    def bench(l, r, y):
        for x in (l + 0.17, r - 0.17):
            house.box(x - 0.045, x + 0.045, y - 0.18, y + 0.18, -0.12, 0.38, "metal", IRON)
        for j in range(4):
            v = y - 0.21 + j * 0.11
            house.box(l, r, v, v + 0.097, 0.38, 0.44, "wood", "#93694b")

    # Porch opens south. The garden wing narrows north of the valley.
    ridge("x", -12.28, 3.1, -4.02, -0.34, 3.99, 6.75, "-")
    ridge("y", -8.85, 6.38, -0.81, 3.27, 7.39, 7.46, "+-")
    ridge("y", 6.15, 11.02, 1.07, 4.25, 7.45, 6.58, "+")
    slope((-0.81, -8.59, 4.37), (7.38, -8.59, 4.37), (7.38, -10.96, 3.56), (-0.81, -10.96, 3.56))
    wall((-12.04, -3.7), (-0.52, -3.7), [(2.34, "garage"), (6.2, "garage"), (9.55, "sash")], 0.04)
    wall((-0.52, -3.7), (-0.52, -8.61), [(1.46, "high"), (3.62, "sash")])
    wall((-0.52, -8.61), (7.11, -8.61), [(1.67, "entry"), (4.88, "trio")], -0.09)
    wall(
        (7.11, -8.61),
        (7.11, 10.78),
        [(2.36, "pair"), (6.12, "sash"), (8.15, "sash"), (12.27, "high"), (16.84, "pair")],
    )
    wall((7.11, 10.78), (1.36, 10.78), [(1.85, "patio"), (4.34, "pair")])
    wall((1.36, 10.78), (1.36, 6.14), [(2.17, "sash")])
    wall((1.36, 6.14), (-0.52, 6.14), [(0.94, "high")])
    wall((-0.52, 6.14), (-0.52, 3.68))
    wall((-0.52, 3.68), (-12.04, 3.68), [(2.39, "trio"), (6.5, "high"), (9.75, "high")])
    wall((-12.04, 3.68), (-12.04, -3.7), [(2, "pair"), (5.45, "sash")])
    porch(-0.56, 7.15, -8.61, -10.7, [-0.31, 2.84, 5.02, 6.91], -0.095)
    rain(7.18, 10.54)
    rain(-11.83, 3.75)
    if not lod:
        rail(2.95, 4.91, -10.48, -0.095)
        rail(5.13, 6.8, -10.48, -0.095)
        bench(4.06, 5.92, -9.12)
        house.box(-0.47, 2.93, -11.14, -10.7, -0.68, -0.23, "concrete", "#a9a599")
    # Small galvanized flue on the garden slope, like the entrance photograph.
    if not lod:
        x, y, roof = 5.15, 1.28, 5.69
        house.tube((x, y, roof - 0.35), (x, y, roof + 0.66), 0.098, n=12, slot="metal", color="#a5a6a3")
        house.tube((x, y, roof + 0.66), (x, y, roof + 0.74), 0.15, n=12, slot="metal", color=IRON)
    m.add(house, yaw=radians(12.3))
