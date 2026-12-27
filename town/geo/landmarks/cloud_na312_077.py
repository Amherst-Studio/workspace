"""Sunderland Self Storage, middle row of the northern group.
MEASURED USGS spring 2024. Shorter ridge at 5.43 m above its own pad.
FOUND MassGIS and state orthophoto show two access lanes and a warm grey roof.
INFERRED Twelve openings per aisle from the shorter run.
MADE UP Bay sizes, sage panels, locks, luminaires and gable details. See research.
"""

NAME = "cloud_na312_077"
IDS = ["na312-077"]

ANGLE = -43
ROOF = "#81796e"
SIDING = "metal_panel"
WALL = "#c4bfab"
BASE = 0.08
cuts = [(-0.009, 1, 0)]


def height(x, y):
    return min(5.43 + 0.408 * (y - 0.009 * x), 5.43 - 0.41 * (y - 0.009 * x))


layout = {
    1: [1.92 + 3.05 * j for j in range(12)],
    3: [1.86 + 3.06 * j for j in range(12)],
}
width = 2.55
head = 2.68
doors = ["#708176", "#687c70", "#69796e", "#73847a"]
flute = "#55695b"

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
        if i in (1, 3):
            centers = layout[i]
            edge = 0
            for j, c in enumerate(centers):
                x = c - width / 2
                y = c + width / 2
                rect(edge, x, BASE, cap)
                rect(x, y, head, cap)
                edge = y
                door = doors[j % len(doors)]
                rect(x, y, BASE, head, "metal_panel", door, 0.12)
                for t, s in [(x, 1), (y, -1)]:
                    box(t - 0.06, t + 0.06, 0.045, -0.14, BASE, head, "metal", TRIM)
                box(x - 0.07, y + 0.07, 0.07, -0.135, head, head + 0.11, "metal", TRIM)
                if lod:
                    continue
                box(x, y, 0.17, -0.13, BASE - 0.07, BASE, "concrete", "#aba697")
                for h in np.arange(BASE + 0.22, head - 0.07, 0.235):
                    box(
                        x + 0.07, y - 0.07, -0.093, -0.123, h, h + 0.026, "metal", flute
                    )
                box(
                    x + 0.07,
                    y - 0.07,
                    -0.068,
                    -0.121,
                    BASE + 0.02,
                    BASE + 0.1,
                    "metal",
                    IRON,
                )
                box(y - 0.32, y - 0.04, -0.042, -0.12, 0.94, 1.04, "metal", "#969591")
                box(y - 0.21, y - 0.16, 0.005, -0.05, 0.87, 1.01, "metal", IRON)
                for t in [c - 0.21, c + 0.21]:
                    box(t - 0.02, t + 0.02, -0.024, -0.122, 0.26, 0.31, "metal", IRON)
                box(c - 0.22, c + 0.22, -0.002, -0.03, 0.26, 0.305, "metal", IRON)
                if j % 3 == 1:
                    box(
                        c - 0.14,
                        c + 0.14,
                        0.16,
                        0.0,
                        head + 0.22,
                        head + 0.34,
                        "metal",
                        IRON,
                    )
                    box(
                        c - 0.11,
                        c + 0.11,
                        0.15,
                        0.03,
                        head + 0.18,
                        head + 0.22,
                        "lit_glass",
                        "#ffeece",
                    )
            rect(edge, L, BASE, cap)
            if not lod:
                box(0.02, L - 0.02, 0.14, 0, cap - 0.08, cap + 0.035, "metal", TRIM)
                for t in [0.15, L - 0.15]:
                    box(t - 0.05, t + 0.05, 0.105, 0, 0.09, cap - 0.085, "metal", TRIM)
        else:
            rect(0, L, BASE, cap)
            box(0.04, L - 0.04, 0.035, 0, 0.15, 0.3, "metal", flute)
            if not lod:
                for t in np.arange(0.35, L - 0.2, 0.76):
                    box(t, t + 0.022, 0.022, 0, 0.31, cap - 0.05, "metal", flute)
                box(
                    L / 2 - 0.45,
                    L / 2 + 0.45,
                    0.07,
                    0,
                    cap + 0.22,
                    cap + 0.82,
                    "metal",
                    IRON,
                )
                for h in np.arange(cap + 0.26, cap + 0.82, 0.09):
                    box(
                        L / 2 - 0.42,
                        L / 2 + 0.42,
                        0.11,
                        0.065,
                        h,
                        h + 0.038,
                        "metal",
                        TRIM,
                    )
                if i == 0:
                    box(0.65, 1.05, 0.18, 0, 0.95, 1.57, "metal", "#888782")
                    box(0.81, 0.87, 0.09, 0, 0.14, 0.95, "metal", IRON)
        shell.add(w, (*p, 0), np.arctan2(axis[1], axis[0]))
    m.add(shell, yaw=a)
