"""Russell crossing. Surveyed roof sections, designed elevations. See out/research/ma-109176_899520.md."""

from math import pi, radians
from mesh import Mesh

NAME = "ma-109176_899520"
IDS = [NAME]
SIDING = "clapboard"
WALL = "#c8ad76"
TRIM = "#f1e3ce"
DOOR = "#5f3030"
ACCENT = "#75473c"
GLASS = "#3c5261"
MATERIAL = "roof_asphalt"
ROOF = "#787571"
SPLIT = 0.5
PANES = 2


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
        -4.88,
        4.18,
        -7.08,
        4.19,
        [(-4.88, 5.53), (0.48, 9.96), (4.18, 6.68)],
        {
            "S": [
                sash(-4.16),
                door(-2.26),
                sash(0.19),
                sash(1.47),
                sash(2.75),
                sash(-4.16, 3.7, 0.81, 1.34),
                door(-2.26, 3.36),
                sash(1.47, 3.87),
                sash(-1.12, 6.76, 0.85, 1.32),
                sash(0.12, 6.76, 0.85, 1.32),
            ],
            "E": [sash(-5.26), sash(-5.26, 3.82), sash(3.12), sash(3.12, 3.82)],
            "W": [sash(-4.73), sash(-4.73, 3.72), sash(1.32), sash(2.75), sash(2.01, 3.71)],
            "N": [sash(2.53), sash(2.53, 3.79), sash(-0.45, 7.66, 0.66, 0.72)],
        },
    )
    wing(
        -3.72,
        1.93,
        -8.48,
        -3.46,
        [(-3.72, 5.09), (-2.02, 6.84), (1.93, 3.44)],
        {
            "S": [sash(-2.45), sash(-0.65), sash(-1.66, 3.68)],
            "E": [door(-6.8), sash(-4.82)],
            "W": [sash(-7.24), sash(-5.99), sash(-4.74), sash(-6, 3.28, 0.83, 1.24)],
        },
        True,
        tone="#bb995f",
    )
    wing(
        -4.74,
        1.02,
        4.13,
        9.07,
        [(-4.74, 4.97), (-1.07, 7.87), (1.02, 6.18)],
        {
            "N": [door(-3.61), sash(-1.47), sash(-0.22), sash(-3.44, 3.34), sash(-0.44, 3.57)],
            "W": [sash(5.15, 3.28), sash(7.39, 3.28)],
            "E": [sash(5.69), sash(7.59), sash(6.68, 3.51)],
        },
    )
    wing(
        -6.49,
        -4.69,
        5.99,
        9.02,
        [(-6.49, 2.52), (-4.69, 3.21)],
        {
            "W": [sash(7.46, 1.02, 1.35, 0.92)],
            "S": [sash(-5.58, 1.1, 0.74, 0.94)],
            "N": [sash(-5.62, 1.06, 0.77, 0.89)],
        },
    )
    wing(
        -2.94,
        0.04,
        1.55,
        6.03,
        [(-2.94, 6.47), (-1.96, 8.59), (0.04, 6.65)],
        {
            "N": [
                sash(-2.18),
                sash(-0.78),
                sash(-2.18, 3.98),
                sash(-0.78, 3.98),
                sash(-1.5, 6.42, 0.68, 0.91),
            ]
        },
        True,
    )
    # Projecting upper gallery with a recessed entry below.
    wing(-8.14, -7.05, -3.43, 3.38, [(-8.14, 6.19), (-7.05, 6.46)], {}, True)
    house.box(-3.56, 3.57, -8.04, -7.04, 3.02, 3.29, "wood", TRIM)
    for x in (-3.43, -1.06, 1.16, 3.44):
        house.box(x - 0.12, x + 0.12, -7.99, -7.75, -1.2, 6.2, "wood", TRIM)
        for z in (0.12, 2.64, 3.32, 5.68):
            house.box(x - 0.18, x + 0.18, -8.05, -7.69, z, z + 0.22, "wood", ACCENT)
    house.box(-3.54, 3.53, -8.02, -7.73, 5.91, 6.17, "wood", TRIM)
    for l, r, y in [(-3.48, 3.48, -7.87)]:
        house.box(l, r, y - 0.08, y + 0.08, 4.17, 4.28, "wood", ACCENT)
        for j in range(1, 40):
            x = l + j * 0.174
            house.box(x - 0.03, x + 0.03, y - 0.03, y + 0.03, 3.29, 4.17, "wood", TRIM)
    for x in (-3.43, 3.44):
        house.box(x - 0.06, x + 0.06, -7.85, -7.05, 4.17, 4.28, "wood", ACCENT)
        if not lod:
            for y in (-7.67, -7.5, -7.33, -7.16):
                house.box(x - 0.03, x + 0.03, y - 0.03, y + 0.03, 3.28, 4.17, "wood", TRIM)
    m.add(house, yaw=radians(12.9))
