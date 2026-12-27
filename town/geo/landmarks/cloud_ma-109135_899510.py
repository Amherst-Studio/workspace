"""Wraparound conversion. Surveyed roof sections, designed elevations. See out/research/ma-109135_899510.md."""

from math import pi, radians
from mesh import Mesh

NAME = "ma-109135_899510"
IDS = [NAME]
SIDING = "clapboard"
WALL = "#a3b3b0"
TRIM = "#f5ebd5"
DOOR = "#7f382e"
ACCENT = "#944e39"
GLASS = "#374e5e"
MATERIAL = "roof_asphalt"
ROOF = "#97948c"
SPLIT = 0.58
PANES = 3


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
        -1.56,
        4.44,
        -4.73,
        5.13,
        [(-1.56, 5.96), (2.14, 8.55), (4.44, 6.87)],
        {
            "S": [
                door(-0.52),
                sash(1.26),
                sash(2.56),
                sash(-0.51, 4.44),
                sash(1.15, 4.44),
                sash(2.45, 4.44),
                sash(2.14, 6.84, 0.83, 0.76),
            ],
            "E": [
                sash(-3.12),
                sash(-0.21),
                sash(3.66),
                sash(-3.12, 3.85),
                sash(-0.21, 3.85),
                sash(3.66, 3.85),
            ],
            "W": [door(-2.52), sash(-2.52, 4.46, 0.9, 1.18)],
            "N": [sash(3.26), sash(0.18, 4.75), sash(2.81, 4.75)],
        },
    )
    wing(
        -0.78,
        4.42,
        0.11,
        4.4,
        [(-0.78, 6.05), (2.13, 7.79), (4.42, 5.89)],
        {
            "N": [sash(0.64), sash(1.94), sash(3.24), sash(1.29, 3.96), sash(2.59, 3.96)],
            "W": [sash(3.42)],
            "E": [sash(3.39)],
        },
        True,
    )
    wing(
        -2.22,
        1.6,
        4.96,
        7.37,
        [(-2.22, 3.08), (-0.12, 4.36), (1.6, 3.15)],
        {"N": [door(-1.22), sash(0.54)], "E": [sash(6.21)], "W": [sash(6.1)]},
        skin="wall_shingle",
    )
    # Two shed planes share the diagonal hip over the southwest post.
    corner = (-4.49, -6.52, 3.63)
    inside = (-1.49, -4.65, 4.26)
    for plane in (
        [corner, (4.39, -6.52, 3.63), (4.39, -4.65, 4.26), inside],
        [corner, inside, (-1.49, -0.62, 4.26), (-4.49, -0.62, 3.63)],
    ):
        soffit = [(x, y, z - 0.14) for x, y, z in plane]
        house.poly(plane, MATERIAL, ROOF)
        house.poly(soffit[::-1], "wood", TRIM)
        for j in range(4):
            if plane[j] in (corner, inside) and plane[j - 1] in (corner, inside):
                continue
            house.poly([soffit[j - 1], soffit[j], plane[j], plane[j - 1]], "wood", TRIM)
    house.box(-4.34, 4.33, -6.24, -4.69, -1.2, 0.15, "wood", "#87786b")
    house.box(-4.33, -1.52, -4.69, -0.42, -1.2, 0.15, "wood", "#87786b")
    for x, y in [
        (-4.11, -6.06),
        (-1.66, -6.06),
        (0.49, -6.06),
        (2, -6.06),
        (4.08, -6.06),
        (-4.16, -3.62),
        (-4.16, -1.38),
    ]:
        house.box(x - 0.09, x + 0.09, y - 0.09, y + 0.09, 0.15, 3.54, "wood", TRIM)
        for z in (0.18, 2.93, 3.14):
            house.box(x - 0.15, x + 0.15, y - 0.15, y + 0.15, z, z + 0.14, "wood", ACCENT)
    house.box(-4.32, 4.25, -6.19, -5.94, 3.17, 3.57, "wood", TRIM)
    house.box(-4.28, -4.04, -5.94, -0.46, 3.18, 3.58, "wood", TRIM)
    for l, r in [(-4.15, -1.66), (0.49, 4.15)]:
        house.box(l, r, -6.13, -6, 1, 1.09, "wood", DOOR)
        if not lod:
            for j in range(1, round((r - l) / 0.16)):
                x = l + j * 0.16
                house.box(x - 0.024, x + 0.024, -6.09, -6.03, 0.139, 1, "wood", TRIM)
    house.box(-1.39, 0.29, -6.69, -6.23, -1.2, -0.02, "stone", "#8a8076")
    house.box(-4.8, -4.32, -3.27, -1.77, -1.2, -0.02, "stone", "#8a8076")
    m.add(house, yaw=radians(14.1))
