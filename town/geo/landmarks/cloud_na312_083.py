"""Wooded Sunderland house with a projecting cross gable.
MEASURED USGS resolves a taller centre, a lower southeast wing and northeast return.
FOUND State imagery shows grey roofing through canopy and a southwest approach.
INFERRED Single storey, lap siding and a side service entry.
MADE UP Fenestration, doors, materials, lights and trim. See research.
"""

NAME = "cloud_na312_083"
IDS = ["na312-083"]

ANGLE = -52.9
ROOF = "#656465"
SIDING = "clapboard"
WALL = "#acaa99"
BASE = -0.02
GLAZE = "#465560"
DOOR = "#584038"
PANEL = "#694e44"
drains = {0: [0.2, 22.55], 4: [0.22], 8: [10.95]}
# Central ridge, the dropped wing, and the transverse roof on the garden projection.
cuts = [
    (0, 1, 0.25),
    (1, 0, -7.8),
    (1, 0, -8.1),
    (1, 0, 1.58),
    (0, 1, -0.27),
    (1, -1, 4.08),
    (-1, -1, 0.92),
    (1, 0, 7.5),
    (1, 0, 8.1),
]


def height(x, y):
    drop = min(0.64, max(0, (x - 7.8) * 0.64 / 0.3))
    main = (
        min(5.3 - 0.49 * y, 5.55 + 0.49 * y - min(0.51, max(0, (-x - 7.5) * 0.85)))
        - drop
    )
    main = max(2.58, main)
    return max(main, 4.07 - 0.49 * abs(x + 1.58)) if y > 0 else main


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
        coords = list(orient(face).exterior.coords)[:-1]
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

        if i == 0:
            for x in [2.1, 5.2, 9.4, 15.6, 17.5, 20.7]:
                window(x, 0.76, 1.42)
            entry(12.3, 0.09)
            box(11.56, 13.05, 0.41, 0, 2.32, 2.41, "wood", TRIM)
        elif i == 2:
            entry(1.45, 0.17)
            window(5, 0.94, 1.98, 0.95)
        elif i == 3:
            window(3.9, 0.95, 1.25)
        elif i == 4:
            for x in [2.4, 6.6, 10.4]:
                window(x, 1.02, 1.32, 0.88)
        elif i == 6:
            window(2.9, 0.94, 2.44)
        elif i == 8:
            window(2.6, 0.95)
            window(8.2, 1.14, 1, 0.75)
        elif i == 9:
            for x in [2.7, 6.4]:
                window(x, 0.79, 1.36)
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
