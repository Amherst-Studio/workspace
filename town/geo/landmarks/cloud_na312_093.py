"""Cliffside, staggered central block.
MEASURED Two offset hips and transverse link. USGS slopes 0.28 to 0.30.
FOUND Light grey roof beside a short lot and path on the state orthophoto.
INFERRED Two floors and brick from neighbouring blocks.
MADE UP Entrance positions, fenestration, hoods, colours and fittings. See research.
"""

NAME = "cloud_na312_093"
IDS = ["na312-093"]

SIDING = "brick"
WALL = "#ca7536"
BASE = 0.015
GLAZE = "#465968"
DOOR = "#253d65"
PANEL = "#2c4973"

ANGLE = -52.75
ROOF = "#b8b6b0"
drains = {0: [0.25, 23.95], 2: [0.35], 4: [0.25, 23.15], 6: [0.23]}
# Distances to hip ridges and short perpendicular link in the local frame.
cuts = [
    (0, 1, 7.23),
    (0, 1, -7.47),
    (1, 0, 0.14),
    (1, 1, 17.88),
    (1, -1, 3.42),
    (-1, 1, 4.47),
    (-1, -1, -9.99),
    (1, 1, -5.0),
    (1, -1, 9.94),
    (-1, 1, 3.17),
    (-1, -1, 18.11),
    (1, 1, 4.47),
    (-1, -1, 5.0),
    (0, 1, 0.12),
]


def height(x, y):
    west = max(abs(y + 7.23), -10.65 - x, x + 2.76)
    east = max(abs(y - 7.47), x - 10.64, 2.48 - x)
    link = max(abs(x + 0.14) + 2.62, abs(y - 0.12) - 7.35)
    return 7.81 - 0.292 * min(west, east, link)


from mesh import Mesh
import numpy as np
from shapely.geometry import LineString, Polygon
from shapely.ops import split
from shapely.geometry.polygon import orient

TRIM = "#e6e3d6"
IRON = "#44464a"


def build(b, lod, m, pieces):
    a = np.radians(ANGLE)
    ring = np.asarray(b["ring"]) @ [[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]
    shell = Mesh()
    footprint = Polygon(ring)
    # Intersect the surveyed roof planes in the ridge frame.
    faces = [footprint]
    for A, B, C in cuts:
        normal = np.array([A, B])
        start = -C * normal / (normal @ normal)
        along = np.array([B, -A]) * 100 / np.linalg.norm(normal)
        line = LineString([start - along, start + along])
        faces = [g for f in faces for g in split(f, line).geoms if g.area > 1e-7]
    for face in faces:
        coords = list(orient(face.simplify(0.0001)).exterior.coords)[:-1]
        shell.poly([(x, y, height(x, y)) for x, y in coords], "roof_asphalt", ROOF)
    for i, (p, q) in enumerate(zip(ring, np.roll(ring, -1, axis=0))):
        w = Mesh()
        L = np.linalg.norm(q - p)
        axis = (q - p) / L

        def rect(l, r, z, h, slot=SIDING, col=WALL, y=0):
            if r - l > 0.0001 and h - z > 0.0001:
                w.poly([(l, y, z), (r, y, z), (r, y, h), (l, y, h)], slot, col)

        def box(l, r, d, e, z, h, slot="paint", col=TRIM):
            w.box(l, r, -d, -e, z, h, slot, col, skip="b")

        stops = [0, L]
        for A, B, C in cuts:
            k = A * axis[0] + B * axis[1]
            if abs(k) > 1e-7:
                t = -(A * p[0] + B * p[1] + C) / k
                if 0.0001 < t < L - 0.0001:
                    stops.append(t)
        stops = sorted(set(stops))

        def top(t):
            return height(*(p + axis * t))

        cap = min(map(top, stops)) - 0.18
        for l, r in zip(stops, stops[1:]):
            if r - l < 1e-6:
                continue
            u, v = top(l), top(r)
            for z, h, mat, c in [(0, 0.13, "paint", TRIM), (0.13, None, SIDING, WALL)]:
                w.poly(
                    [
                        (l, 0, u - h if h else cap),
                        (r, 0, v - h if h else cap),
                        (r, 0, v - z),
                        (l, 0, u - z),
                    ],
                    mat,
                    c,
                )
        rect(0, L, -1.2, BASE, "concrete", "#87847a")
        # Cut the masonry around each opening, with returns into the frame.
        openings = []

        def window(c, z, width=1.55, h=1.18):
            openings.append((c - width / 2, c + width / 2, z, z + h, False))

        def entry(c, z=0.17, width=1.05):
            openings.append((c - width / 2, c + width / 2, z, z + 2.1, True))

        def porch(c, z=0.19):
            entry(c, z)
            box(c - 0.95, c + 0.95, 0.83, 0, z + 2.3, z + 2.42, "paint", TRIM)
            if not lod:
                for t in [c - 0.84, c + 0.84]:
                    box(t - 0.06, t + 0.06, 0.75, 0.63, -0.1, z + 2.3)
                    box(
                        t - 0.1,
                        t + 0.1,
                        0.79,
                        0.59,
                        -0.12,
                        z + 0.12,
                        "concrete",
                        "#a5a298",
                    )
                box(c - 0.97, c + 0.97, 0.87, 0.59, z + 2.42, z + 2.49, "metal", IRON)

        def pair(c):
            window(c, 0.87)
            window(c, 3.58)

        if i in (0, 4):
            bays = (
                [1.8, 4.65, 7.55, 10.4, 13.5, 16.5, 19.65, 22.18]
                if i == 0
                else [1.58, 4.36, 7.1, 10.15, 13.12, 16.08, 19.0, 21.91]
            )
            for j, x in enumerate(bays):
                if j in (2, 5):
                    porch(x, 0.13 if i == 0 else 0.17)
                    window(x, 3.7, 1.04, 0.93)
                else:
                    pair(x)
        elif i in (1, 5):
            for x in [2.4, 5.9, 9.4, 12.6]:
                pair(x)
        elif i in (2, 6):
            for x in [2, 5.25, 8.34, 11.23]:
                window(x, 3.45, 1.24)
                if x == 5.25:
                    entry(x)
                else:
                    window(x, 0.97, 1.24)
        else:
            pair(3.25)
            pair(L - 3.25)
            box(L / 2 - 0.26, L / 2 + 0.26, 0.18, 0, 1, 1.8, "metal", "#82827a")
        stops = sorted({0, L, *[x for l, r, *_ in openings for x in (l, r)]})
        for l, r in zip(stops, stops[1:]):
            z = BASE
            for x, y, u, v, door in sorted(openings, key=lambda a: a[2]):
                if x < (l + r) / 2 < y:
                    assert u >= z and v < cap and l > 0 and r < L, (
                        i,
                        x,
                        y,
                        z,
                        u,
                        v,
                        cap,
                        L,
                    )
                    rect(l, r, z, u)
                    z = v
            rect(l, r, z, cap)
        for l, r, u, v, door in openings:
            c = (l + r) / 2
            shade = GLAZE if not door else DOOR
            slot = "wood" if door else "glass"
            if lod:
                rect(l, r, u, v, slot, shade)
                continue
            rect(l, r, u, v, slot, shade, 0.151)
            for t in (l, r):
                box(t - 0.044, t + 0.044, 0.055, -0.16, u, v)
            box(l - 0.055, r + 0.055, 0.058, -0.16, v, v + 0.085)
            box(l - 0.07, r + 0.07, 0.13, -0.16, u - 0.055, u, "concrete", "#c2bfb4")
            if door:
                for h in (u + 0.34, u + 1.05):
                    box(l + 0.13, r - 0.13, -0.12, -0.15, h, h + 0.51, "wood", PANEL)
                box(
                    l + 0.13,
                    r - 0.13,
                    -0.105,
                    -0.152,
                    v - 0.38,
                    v - 0.12,
                    "glass",
                    GLAZE,
                )
                box(
                    r - 0.18, r - 0.10, -0.08, -0.152, u + 0.86, u + 1.07, "metal", IRON
                )
                box(
                    r - 0.27,
                    r - 0.13,
                    -0.027,
                    -0.09,
                    u + 0.95,
                    u + 0.985,
                    "metal",
                    "#bcb299",
                )
                box(
                    l - 0.12,
                    r + 0.12,
                    0.57,
                    0.14,
                    -0.15,
                    u - 0.06,
                    "concrete",
                    "#aca899",
                )
                t = r + 0.18
                box(
                    t - 0.065,
                    t + 0.065,
                    0.18,
                    0,
                    u + 1.85,
                    u + 2.04,
                    "lit_glass",
                    "#eddfb8",
                )
                box(t - 0.085, t + 0.085, 0.2, 0, u + 2.04, u + 2.1, "metal", IRON)
            else:
                if r - l > 1.25:
                    box(c - 0.039, c + 0.039, -0.05, -0.16, u + 0.01, v - 0.01)
                box(
                    l + 0.045,
                    r - 0.045,
                    -0.086,
                    -0.148,
                    u + 0.51 * (v - u),
                    u + 0.51 * (v - u) + 0.045,
                )
        if not lod and L > 5:
            for t in drains.get(i, []):
                box(t - 0.045, t + 0.045, 0.095, 0, 0.12, top(t) - 0.14, "metal", TRIM)
                box(t - 0.055, t + 0.055, 0.185, 0, 0.06, 0.12, "metal", IRON)
            if i in drains:
                box(0.04, L - 0.04, 0.115, 0, cap - 0.09, cap + 0.02, "metal", TRIM)
        shell.add(w, (*p, 0), np.arctan2(axis[1], axis[0]))
    m.add(shell, yaw=a)
