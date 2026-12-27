"""Cliffside, poolside row.
MEASURED USGS gable with a lower roof at the northeast end. Four stoop projections.
FOUND Cliffside gallery header matches the four paired blue entrances, pediments
and eight upper windows. Pool view shows paired rear sash and pale equipment faces.
INFERRED End wing connection, soffit line and rear bay spacing.
MADE UP Hardware, flashings, individual utility boxes. See research.
"""

NAME = "cloud_na312_098"
IDS = ["na312-098"]

ANGLE = 41.5
ROOF = "#a7a6a1"
SIDING = "brick"
WALL = "#ca7536"
BASE = 0.045
GLAZE = "#556976"
DOOR = "#173561"
PANEL = "#224474"
drains = {0: [0.19, 7.94, 15.6, 23.05, 30.35], 2: [0.28, 30.24]}
cuts = [(-0.01, 1, 0.88)]


def height(x, y):
    return 7.79 - 0.415 * abs(y + 0.88 - 0.01 * x)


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
    # The four squared projections below the eave are entry pads, not full-height bays.
    survey = ring
    west, east = survey[6, 0], survey[1, 0]
    front, back = survey[6, 1], survey[4, 1]
    ring = np.array([[west, front], [east, front], [east, back], [west, back]])
    footprint = Polygon(ring)
    # Low northeast appendage. Its ridge follows the short return.
    annex = Mesh()
    annex.extrude(
        [(-1.6, -1.15), (5, -1.15), (5, 2.5), (0.85, 3.84), (-1.6, 2.58)],
        east,
        survey[3, 0],
        "brick",
        WALL,
    )
    annex.extrude(
        [
            (-1.64, 2.56),
            (0.85, 3.82),
            (5.05, 2.48),
            (5.05, 2.59),
            (0.85, 3.95),
            (-1.64, 2.67),
        ],
        east - 0.04,
        survey[3, 0] + 0.04,
        "roof_asphalt",
        ROOF,
    )
    annex.box(east + 0.34, east + 1.42, -1.69, -1.61, 0.04, 2.15, "wood", DOOR)
    shell.add(annex)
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
            for t in [2.35, 6.28, 9.81, 13.79, 17.39, 21.38, 24.89, 28.8]:
                window(t, 3.61, 1.58, 1.26)
            for t in [1.35, 6.42, 9.14, 13.94, 16.69, 21.5, 24.4, 29.17]:
                window(t, 0.98, 1.18, 1.1)
            for j, (left, right) in enumerate([(8, 9), (12, 13), (16, 17), (20, 21)]):
                c = (survey[left, 0] + survey[right, 0]) * 0.5 - p[0]
                z = [0.26, 0.27, 0.18, 0.13][j]
                depth = -survey[left, 1] + p[1]
                entry(c - 0.58, z, 0.93)
                entry(c + 0.58, z, 0.93)
                box(
                    c - 1.34,
                    c + 1.34,
                    depth,
                    0.6,
                    -0.1,
                    z - 0.06,
                    "concrete",
                    "#b4af9c",
                )
                box(c - 1.4, c + 1.4, 0.65, 0, z + 2.26, z + 2.41)
                w.poly(
                    [
                        (c - 1.38, -0.58, z + 2.41),
                        (c + 1.38, -0.58, z + 2.41),
                        (c, -0.58, z + 3.0),
                    ],
                    "clapboard",
                    TRIM,
                )
                for sign in [-1, 1]:
                    side = c + 1.48 * sign
                    a0 = [
                        (c, -0.72, z + 3.09),
                        (side, -0.72, z + 2.46),
                        (side, 0, z + 2.46),
                        (c, 0, z + 3.09),
                    ]
                    w.poly(a0 if sign > 0 else a0[::-1], "roof_asphalt", ROOF)
                    w.tube((c, -0.71, z + 3.065), (side, -0.71, z + 2.435), 0.067, n=4)
        elif i == 2:
            for j, t in enumerate(
                [1.91, 5.76, 9.62, 13.35, 17.26, 20.94, 24.73, 28.55]
            ):
                window(t, 0.92, 1.64)
                window(t, 3.63, 1.62)
                if not lod:
                    box(t + 0.95, t + 1.58, 0.16, 0, 4.29, 4.7, "metal", "#ccc6af")
        elif i == 3:
            box(2.3, 2.81, 0.2, 0, 0.82, 1.62, "metal", "#807e77")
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
                    0.61,
                    0.14,
                    -0.15,
                    u - 0.062,
                    "concrete",
                    "#aca899",
                )
                t = (
                    r + 0.18
                    if any(
                        abs(c - (h[0] + h[1]) / 2) < 0.01
                        for h in [q for q in openings if q[4]][1::2]
                    )
                    else l - 0.18
                )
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
