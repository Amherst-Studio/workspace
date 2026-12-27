"""Sunderland hall opposite the apartment grounds.
MEASURED Long roof slopes about 0.416, road-facing cross gable about 0.65.
Square ridge feature reaches 10 m. Ground drops toward the southwest.
FOUND Map label identifies a meditation centre. State imagery confirms parking on
both sides and a central projection facing the road.
INFERRED Cupola with louvres and hipped cap, raised main double doors.
MADE UP Window rhythm, clapboard, colours, hardware and porch trim. See research.
"""

NAME = "cloud_na312_100"
IDS = ["na312-100"]

ANGLE = -43
ROOF = "#797977"
SIDING = "clapboard"
WALL = "#c7c2ad"
BASE = -1.32
DOOR = "#643d29"
PANEL = "#774b36"
GLAZE = "#495964"
drains = {2: [0.26, 12, 24.9, 36.6], 6: [0.24, 32.95]}
# Valley intersections on the uphill half.
cuts = [(0, 1, -0.75), (1, 0, 0), (0.65, -0.416, 0.87), (-0.65, -0.416, 0.87)]


def height(x, y):
    z = 7.59 - 0.416 * abs(y - 0.75)
    return max(z, 7.03 - 0.65 * abs(x)) if y > 0.75 else z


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
            w.box(l, r, -d, -e, z, h, slot, col, skip="b" if e <= 0 else "")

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
        rect(0, L, -1.45, BASE, "concrete", "#87847a")
        # Cut the masonry around each opening, with returns into the frame.
        openings = []

        def window(c, z, width=1.55, h=1.18):
            openings.append((c - width / 2, c + width / 2, z, z + h, False))

        def entry(c, z=0.17, width=1.05):
            openings.append((c - width / 2, c + width / 2, z, z + 2.1, True))

        if i == 6:
            c = ring[6, 0]
            for sign in [-1, 1]:
                for d in (4.2, 6.85, 9.5, 12.12, 14.81):
                    window(c + d * sign, 1.67, 1.4, 1.59)
                entry(c + 0.58 * sign, 0.98, 1.04)
                window(c + sign * 1.55, 1.24, 0.55, 1.78)
                t = c + sign * 2.14
                box(t - 0.11, t + 0.11, 1.06, 0.84, 1.12, 3.66)
                box(t - 0.17, t + 0.17, 1.12, 0.78, 0.89, 1.12, "concrete", "#8f8d84")
                if not lod:
                    box(t - 0.155, t + 0.155, 1.105, 0.795, 3.48, 3.65)
            box(c - 2.44, c + 2.44, 1.25, 0.59, -0.16, 0.89, "concrete", "#a29e91")
            box(c - 2.42, c + 2.42, 1.25, 0, 3.66, 3.83)
            box(c - 2.49, c + 2.49, 1.3, 0, 3.83, 3.92, "metal", IRON)
            box(c - 0.55, c + 0.55, 0.07, 0, 4.72, 5.46, "metal", IRON)
            if not lod:
                for h in np.arange(4.77, 5.45, 0.11):
                    box(c - 0.52, c + 0.52, 0.13, 0.07, h, h + 0.045)
        elif i == 2:
            for j, t in enumerate(np.linspace(2, 35, 12)):
                window(t, 1.5, 1.47, 1.62)
                if j not in (3, 8):
                    window(t, -0.98, 1.36, 1.16)
        elif i in (1, 3):
            for t in [3.64, 6.99, 10.35]:
                window(t, 1.53, 1.48, 1.62)
            if i == 3:
                box(1.2, 1.64, 0.22, 0, 0.45, 1.25, "metal", "#747875")
                box(1.39, 1.45, 0.09, 0, -0.45, 0.45, "metal", IRON)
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
    # Square vent at the ridge crossing. Cap footprint from the upper returns.
    tower = Mesh()
    tower.box(-1.07, 1.07, -1.07, 1.07, 6.83, 9.25, SIDING, WALL, skip="du")
    tower.box(-1.2, 1.2, -1.2, 1.2, 9.25, 9.4, "paint", TRIM)
    for j in range(4):
        wall = Mesh()
        wall.poly(
            [(-1.35, -1.35, 9.39), (1.35, -1.35, 9.39), (0, 0, 10.08)],
            "roof_asphalt",
            ROOF,
        )
        wall.box(-0.72, 0.72, -1.11, -1.075, 7.94, 9.07, "metal", IRON)
        if not lod:
            for z in np.arange(8, 9.05, 0.13):
                wall.box(-0.7, 0.7, -1.18, -1.105, z, z + 0.055, "paint", TRIM)
        tower.add(wall, yaw=j * np.pi / 2)
    shell.add(tower, (0, 0.75, 0))
    m.add(shell, yaw=a)
