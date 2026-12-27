"""Field gable. Surveyed roof sections, designed elevations. See out/research/ma-108994_899479.md."""

from math import pi, radians
from mesh import Mesh

NAME = "ma-108994_899479"
IDS = [NAME]
SIDING = "clapboard"
WALL = "#d9d3bc"
TRIM = "#f3edd6"
DOOR = "#335955"
ACCENT = "#51706a"
GLASS = "#415767"
MATERIAL = "roof_seam"
ROOF = "#c1c2bc"
SPLIT = 0.51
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

    # Narrow shed on the field side, high main block and shallow full-width portico.
    wing(
        -4.44,
        3.8,
        -6.91,
        2.51,
        [(-4.44, 4.8), (0.84, 8.73), (3.8, 6.45)],
        {
            "S": [
                door(-2.28),
                sash(0.34),
                sash(1.66),
                sash(-2.28, 3.93),
                sash(0.34, 3.93),
                sash(1.66, 3.93),
                sash(-0.13, 6.55, 0.61, 0.82, 2),
            ],
            "W": [sash(-4.94), sash(-1.96), sash(0.96), sash(-4.94, 3.05), sash(0.96, 3.05)],
            "E": [
                sash(-4.8),
                sash(-3.55),
                sash(0.71, 1.32, 1.2, 0.9),
                sash(-4.22, 3.66),
                sash(-0.34, 3.66),
            ],
            "N": [
                sash(-3.49),
                sash(-2.76, 4.38, 0.82, 1.19),
                sash(0.54, 4.85, 1.1, 1.25),
                sash(2.77, 4.38, 0.82, 1.19),
            ],
        },
    )
    wing(
        -2.42,
        3.79,
        2.27,
        8.28,
        [(-2.42, 2.88), (0.77, 4.64), (3.79, 3.13)],
        {
            "N": [door(0.18), sash(2.24, 1.14, 1, 0.94)],
            "W": [sash(4.2), sash(6.74)],
            "E": [sash(5.43, 1.08, 1.66, 1.04, 2)],
        },
        tone="#c5c1ac",
    )
    wing(-7.76, -6.84, -3.49, 3.43, [(-7.76, 3.31), (-6.84, 3.85)], {}, True)
    house.box(-3.41, 3.47, -7.69, -6.87, -1.2, 0.17, "stone", "#958e84")
    for x in [-3.23, -1.2, 3.28]:
        house.box(x - 0.1, x + 0.1, -7.62, -7.42, 0.17, 3.32, "wood", TRIM)
        house.box(x - 0.17, x + 0.17, -7.68, -7.36, 0.16, 0.83, "wood", ACCENT)
    house.box(-3.42, 3.46, -7.64, -7.4, 2.94, 3.3, "wood", TRIM)
    house.box(-3.14, -1.42, -8.08, -7.65, -1.2, 0.017, "stone", "#827968")
    house.box(0.06, 0.67, -2.49, -1.87, 6.98, 9.32, "brick", "#945c48")
    house.box(0, 0.73, -2.55, -1.81, 9.32, 9.45, "stone", "#79766e")
    m.add(house, yaw=radians(15.3))
