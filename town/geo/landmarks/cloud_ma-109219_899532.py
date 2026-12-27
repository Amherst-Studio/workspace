"""Offset cottage. Surveyed roof sections, designed elevations. See out/research/ma-109219_899532.md."""

from math import pi, radians
from mesh import Mesh

NAME = "ma-109219_899532"
IDS = [NAME]
SIDING = "wall_shingle"
WALL = "#677772"
TRIM = "#e5dfca"
DOOR = "#b76735"
ACCENT = "#88442c"
GLASS = "#425361"
MATERIAL = "roof_asphalt"
ROOF = "#56585b"
SPLIT = 0.52
PANES = 1


def build(b, lod, m, pieces):
    house = Mesh()

    def wing(x0, x1, y0, y1, profile, sides, cross=False, skin=SIDING, tone=WALL, tile=ROOF):
        """Coordinates along each elevation are in site metres. Cross ridges use y, -x."""
        part = Mesh()
        for (a, h), (d, k) in zip(profile, profile[1:]):
            slope = (k - h) / (d - a)
            left = a - (0.19 if a == x0 else 0)
            right = d + (0.19 if d == x1 else 0)
            z = h + slope * (left - a)
            top = k + slope * (right - d)
            p = [
                (left, y0 - 0.22, z),
                (right, y0 - 0.22, top),
                (right, y1 + 0.22, top),
                (left, y1 + 0.22, z),
            ]
            bottom = [(x, y, t - 0.16) for x, y, t in p]
            part.poly(p, MATERIAL, tile)
            part.poly(bottom[::-1], "wood", TRIM)
            for j in range(4):
                n = (j + 1) % 4
                part.poly([bottom[j], bottom[n], p[n], p[j]], "wood", TRIM)
        for index, (side, anchor, start, end, sign) in enumerate(
            [
                ("S", (0, y0, 0), x0, x1, 1),
                ("E", (x1, 0, 0), y0, y1, 1),
                ("N", (0, y1, 0), -x1, -x0, -1),
                ("W", (x0, 0, 0), -y1, -y0, -1),
            ]
        ):
            if side not in sides:
                continue
            wall = Mesh()
            line = (
                sorted((sign * x, h - 0.08) for x, h in profile)
                if index % 2 == 0
                else [
                    (start, profile[-1 if sign == 1 else 0][1] - 0.08),
                    (end, profile[-1 if sign == 1 else 0][1] - 0.08),
                ]
            )

            def face(l, r, z, t, depth, mat, col):
                wall.poly([(l, depth, z), (r, depth, z), (r, depth, t), (l, depth, t)], mat, col)

            def trim(l, r, z, t, depth=0.075, col=TRIM, mat="wood"):
                if lod:
                    face(l, r, z, t, -depth, mat, col)
                else:
                    wall.box(l, r, -depth, 0.008, z, t, mat, col, skip="bd" if z == 0.103 else "b")

            cuts = {start, end}
            holes = []
            for station, sill, width, height, kind in sides[side]:
                x = sign * station
                l, r = x - width / 2, x + width / 2
                t = sill + height
                assert start < l < r < end, (side, l, r)
                holes.append((l, r, sill, t))
                cuts.update((l, r))
                door = kind in ("door", "bay")
                face(
                    l,
                    r,
                    sill,
                    t,
                    0.012 if door else 0.115,
                    "wood" if door else "glass",
                    DOOR if door else GLASS,
                )
                for edge in (l, r):
                    wall.box(edge - 0.052, edge + 0.052, -0.065, 0.13, sill, t, "wood", TRIM, skip="bdu")
                trim(l - 0.09, r + 0.09, t, t + 0.115)
                trim(l - 0.08, r + 0.08, sill - 0.08, sill, 0.14)
                if lod:
                    continue
                wall.box(l, r, -0.014, 0.119, t - 0.025, t + 0.03, "wood", TRIM)
                wall.box(l, r, -0.016, 0.118, sill - 0.03, sill + 0.02, "wood", TRIM)
                if kind == "door":
                    trim(l + 0.14, r - 0.14, t - 0.88, t - 0.15, 0.025, GLASS, "glass")
                    for u in (x - 0.17, x + 0.17):
                        trim(u - 0.123, u + 0.123, sill + 0.16, t - 1, 0.032, ACCENT)
                    trim(x - 0.018, x + 0.018, t - 0.86, t - 0.17, 0.051)
                    trim(l + 0.13, r - 0.13, t - 0.54, t - 0.50, 0.055)
                    trim(r - 0.16, r - 0.09, sill + 0.86, sill + 1.09, 0.086, "#ae8548", "metal")
                    if sill < 1:
                        wall.box(
                            l - 0.27, r + 0.27, -0.84, 0.02, -1.16, sill - 0.045, "stone", "#918b80"
                        )
                        if sill > 0.19:
                            wall.box(
                                l - 0.33, r + 0.33, -1.16, -0.82, -1.18, sill - 0.195, "stone", "#817e75"
                            )
                    trim(l - 0.32, l - 0.16, t - 0.46, t - 0.13, 0.135, "#424342", "metal")
                    trim(l - 0.30, l - 0.18, t - 0.41, t - 0.19, 0.165, "#ffdda0", "lit_glass")
                elif kind == "bay":
                    for j in range(1, 6):
                        v = sill + j * height / 6
                        trim(l + 0.05, r - 0.05, v, v + 0.04, 0.026, ACCENT)
                    for j in range(4):
                        u = l + (j + 0.5) * width / 4
                        trim(u - 0.24, u + 0.24, t - 0.74, t - 0.43, 0.05, GLASS, "glass")
                else:
                    mid = sill + height * SPLIT
                    trim(l, r, mid - 0.032, mid + 0.032, 0.049, ACCENT)
                    for j in range(1, kind):
                        u = l + j * width / kind
                        trim(u - 0.021, u + 0.021, sill, t, 0.027, TRIM)
                    if kind == 3:
                        trim(l, r, (mid + t) / 2 - 0.016, (mid + t) / 2 + 0.016, 0.032)
                    trim(l - 0.12, r + 0.12, t + 0.11, t + 0.15, 0.105)
            cuts.update(x for x, h in line)
            for l, r in zip(sorted(cuts), sorted(cuts)[1:]):
                if r - l < 0.0001:
                    continue
                a, h = max(q for q in line if q[0] <= l)
                d, k = min(q for q in line if q[0] >= r)

                def high(x):
                    return h + (x - a) * (k - h) / (d - a)

                face(l, r, -1.2, 0.08, 0, "stone", "#867e72")
                z = 0.08
                for low, up in sorted((low, up) for i, j, low, up in holes if i <= l and j >= r):
                    assert low >= z and up < min(high(l), high(r)), (
                        side,
                        l,
                        r,
                        low,
                        up,
                        high(l),
                        high(r),
                    )
                    if low > z:
                        face(l, r, z, low, 0, skin, tone)
                    z = up
                wall.poly([(l, 0, z), (r, 0, z), (r, 0, high(r)), (l, 0, high(l))], skin, tone)
            for u, v in [(start, start + 0.12), (end - 0.12, end)]:
                trim(u, v, 0.103, (line[0 if u == start else -1][1] - 0.1), 0.038)
            if not lod and index % 2:
                eave = line[0][1] - 0.177
                trim(start + 0.012, end - 0.012, eave - 0.1, eave, 0.17, TRIM, "metal")
                wall.tube(
                    (start + 0.17, -0.12, 0.05),
                    (start + 0.17, -0.12, eave),
                    0.05,
                    n=6,
                    slot="metal",
                    color=TRIM,
                    caps=False,
                )
            part.add(wall, anchor, index * pi / 2)
        house.add(part, yaw=pi / 2 if cross else 0)

    def sash(x, z=0.89, w=0.94, h=1.43, n=PANES):
        return x, z, w, h, n

    def door(x, z=0.21):
        return x, z, 1.02, 2.13, "door"

    wing(
        -5.12,
        1.16,
        -5.74,
        1.45,
        [(-5.12, 4.99), (-1.61, 7.54), (1.16, 5.61)],
        {
            "S": [
                sash(-4.16),
                sash(-2.99),
                door(-0.6),
                sash(-3.46, 3.48, 1.08, 1.32, 2),
                sash(-1.51, 3.48, 1.08, 1.32, 2),
                sash(-2.54, 5.74, 0.64, 0.71, 3),
            ],
            "W": [
                sash(-4.44, 1, 1.32, 1.29),
                sash(-1.18),
                sash(0.07),
                sash(-3.38, 3.41, 0.91, 1.14),
                sash(-0.51, 3.41, 0.91, 1.14),
            ],
            "E": [sash(-4.58, 3.69, 0.76, 1.03)],
            "N": [sash(-4.14, 3.49), sash(-1.28, 4.42, 0.91, 1.21)],
        },
    )
    wing(
        -5.69,
        1.38,
        -4.23,
        -1.09,
        [(-5.69, 2.82), (-1, 4.99), (1.38, 4.17)],
        {
            "W": [
                sash(-3.63, 0.83, 0.82, 1.29, 2),
                sash(-2.64, 0.83, 0.82, 1.29, 2),
                sash(-1.65, 0.83, 0.82, 1.29, 2),
            ],
            "S": [sash(-3.94), sash(-1.12), sash(0.09)],
        },
        True,
        skin="clapboard",
        tone="#a2aa98",
    )
    wing(
        1.34,
        5.99,
        -4.22,
        1.71,
        [(1.34, 4.19), (5.99, 2.87)],
        {
            "E": [sash(-3.21), sash(-1.79), sash(0.63, 1.33, 0.77, 0.83)],
            "N": [door(3.42), sash(4.87)],
            "S": [sash(3.69, 1.06, 1.63, 1.02)],
            "W": [sash(0.52, 1.1, 1.35, 1.02)],
        },
        True,
    )
    wing(
        0.48,
        3.07,
        5.94,
        7.86,
        [(0.48, 2.48), (1.82, 2.91), (3.07, 2.48)],
        {
            "N": [sash(1.76, 0.98, 1.48, 1.01, 2)],
            "W": [sash(6.89, 1.16, 0.72, 0.78)],
            "E": [sash(6.89, 1.16, 0.72, 0.78)],
        },
    )
    wing(-1.58, 0.38, -6.66, -5.69, [(-1.58, 2.64), (-0.6, 3.42), (0.38, 2.64)], {}, tile="#484743")
    for x in (-1.42, 0.22):
        house.box(x - 0.075, x + 0.075, -6.53, -6.38, -1.2, 2.67, "wood", TRIM)
        house.tube((x, -6.46, 2.12), (-0.6, -6.46, 3.09), 0.052, slot="wood", color=TRIM)
    house.box(-1.53, 0.33, -6.57, -6.35, 2.46, 2.63, "wood", TRIM)
    house.box(-2.04, -1.39, -4.32, -3.62, 6.83, 8.29, "brick", "#8a5643")
    house.box(-2.11, -1.32, -4.39, -3.55, 8.29, 8.42, "stone", "#a39281")
    m.add(house, yaw=radians(13.1))
