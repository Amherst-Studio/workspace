"""na312-094 · Sunderland. Pale roof row with low gabled bookends and two western offsets.
MEASURED  MassGIS roofprint and spring 2024 USGS 18TXN699702 planes in metres.
FOUND  Aerial context and sources in out/research/na312-094.md.
INFERRED  Elevation materials and access from use and parking.
MADE UP  Exact glazing, door positions, trim and service details.
"""

import numpy as np
import shapely as s
from shapely.ops import split
from mesh import Mesh

NAME = "cloud_na312_094"
IDS = ["na312-094"]
ANGLE = 110.5
CAP = 4.13
ROOF = ("roof_seam", "#a5aaab")
GABLE = ("clapboard", "#d1cec2")
FASCIA = "#d4d1c6"
LOW = [2, 3, 4, 16]
# Along-axis limits, peak, ridge intercept, ridge drift, pitch
ROOFS = [
    (-50, -32.5, 4.6, 0.1, 0, 0.402),
    (-32.5, -20.9, 7.4, 0.91, 0.008, 0.405),
    (-20.9, -9.9, 7.43, 2.346, -0.009, 0.409),
    (-9.9, 10.3, 7.44, 0.624, 0.001, 0.41),
    (10.3, 21.6, 7.43, 2.632, -0.015, 0.41),
    (21.6, 31.5, 7.39, 0.384, 0.007, 0.406),
    (31.5, 50, 4.56, 0, 0, 0.409),
]


def design(j, length):
    front = {1: [5.7], 17: [9], 19: [5.2], 21: [5.5, 16], 23: [4.8]}
    rear = {
        5: [2.4, 7.9],
        7: [2.5, 8.3],
        9: [2.6, 7, 13.4, 18],
        11: [2.7, 8],
        13: [3, 8],
    }
    bays = []
    if j in front:
        for x in front[j]:
            bays.extend(
                [(x - 0.58, 1, 0.16, 2.26, "entry"), (x + 0.58, 1, 0.16, 2.26, "entry")]
            )
            for side in (-1, 1):
                y = x + side * 3.1
                bays.extend(
                    [(y, 1.9, 0.84, 2.03, "pair"), (y, 1.72, 3.07, 4.02, "pair")]
                )
    if j in rear:
        for x in rear[j]:
            bays.extend([(x, 1.65, 0.82, 2.06, "pair"), (x, 1.48, 3.09, 4.03, "pair")])
    if j in (2, 16):
        bays.append((length / 2, 1.13, 0.7, 1.85, "sash"))
    return (
        (bays, "clapboard", "#d0cfc6")
        if j in (7, 11, 19, 23)
        else (bays, "brick", "#9a6b47")
    )


def build(b, lod, m, pieces):
    c, t = np.cos(np.radians(ANGLE)), np.sin(np.radians(ANGLE))
    frame = np.array([[c, -t], [t, c]])
    ring = np.array(b["ring"]) @ frame
    plan = s.Polygon(ring)

    def point(p, z):
        return (*(frame @ p), z)

    def divide(poly, a, b):
        return split(poly, s.LineString([a, b])).geoms

    for lo, hi, h, v, k, pitch in ROOFS:
        strip = plan.intersection(s.box(lo, -20, hi, 20))
        cap = min(CAP, 1.95) if h < 5 else CAP
        for half in divide(strip, (-50, v - 50 * k), (50, v + 50 * k)):
            side = np.sign(half.centroid.y - v - k * half.centroid.x)

            def main(x, y):
                return h - side * pitch * (y - v - k * x)

            panels = [(half, main)]
            for panel, height in panels:
                loop = list(s.orient_polygons(panel).exterior.coords)
                m.poly([point(a, height(*a)) for a in loop[:-1]], *ROOF)
                for a, d in zip(loop, loop[1:]):
                    # Close gable ends and offsets between adjacent roof runs.
                    seam = abs(a[0] - d[0]) < 1e-6 and (
                        abs(a[0] - lo) < 1e-6 or abs(a[0] - hi) < 1e-6
                    )
                    if (
                        not seam
                        and plan.boundary.distance(s.Point(np.mean([a, d], axis=0)))
                        > 0.0001
                    ):
                        continue
                    ha, hd = height(*a), height(*d)
                    m.poly(
                        [
                            point(a, cap),
                            point(d, cap),
                            point(d, hd - 0.12),
                            point(a, ha - 0.12),
                        ],
                        *GABLE,
                    )
                    m.poly(
                        [
                            point(a, ha - 0.12),
                            point(d, hd - 0.12),
                            point(d, hd),
                            point(a, ha),
                        ],
                        "metal",
                        FASCIA,
                    )
        if h < 5:
            # Low end wings meet a two-storey party wall.
            x = hi if lo == -50 else lo
            line = plan.intersection(s.LineString([(x, -15), (x, 15)]))
            a, d = list(line.coords)
            if lo == -50:
                a, d = d, a
            m.poly([point(a, cap), point(d, cap), point(d, CAP), point(a, CAP)], *GABLE)
    for j, (a, d) in enumerate(zip(ring, np.roll(ring, -1, axis=0))):
        length = np.linalg.norm(d - a)
        bays, skin, tone = design(j, length)
        if LOW:
            for cut in (-32.5, 31.5):
                if (a[0] - cut) * (d[0] - cut) < 0:
                    mid = a + (d - a) * ((cut - a[0]) / (d[0] - a[0]))
                    if abs(a[0]) > abs(d[0]):
                        elevation(m, lod, frame @ a, frame @ mid, 1.95, [], skin, tone)
                        bays = [
                            (x - np.linalg.norm(mid - a), *args) for x, *args in bays
                        ]
                        a = mid
                    else:
                        elevation(m, lod, frame @ mid, frame @ d, 1.95, [], skin, tone)
                        d = mid
        top = 1.95 if j in LOW else CAP
        elevation(m, lod, frame @ a, frame @ d, top, bays, skin, tone)


def elevation(m, lod, a, b, cap, bays, skin, color):
    """Bays are (centre, width, sill, head, type) along the surveyed edge."""
    wall = Mesh()
    length = np.linalg.norm(b - a)
    trim = "#ddd9c9"

    def pane(x, y, l, h, depth, mat, tone):
        wall.poly(
            [(x, depth, l), (y, depth, l), (y, depth, h), (x, depth, h)], mat, tone
        )

    pane(0, length, -1.25, 0.04, 0, "concrete", "#898580")
    base = 0.04
    for sill in sorted(set(t[2] > 3 for t in bays)):
        row = sorted(t for t in bays if (t[2] > 3) == sill)
        sill = min(t[2] for t in row)
        high = max(t[3] for t in row)
        if sill > base:
            pane(0, length, base, sill, 0, skin, color)
        last = 0
        floor = sill
        for x, w, sill, head, kind in row:
            l, r = x - w / 2, x + w / 2
            assert l >= last and r <= length and base <= sill and head <= cap
            if sill > floor:
                pane(l, r, floor, sill, 0, skin, color)
            pane(last, l, floor, high, 0, skin, color)
            if head < high:
                pane(l, r, head, high, 0, skin, color)
            last = r
            door = kind == "entry"
            pane(
                l,
                r,
                sill,
                head,
                0.14 if not lod else 0,
                "paint" if door else "glass",
                "#31475a" if door else "#465964",
            )
            if lod:
                continue
            for u in (l, r):
                wall.box(u - 0.04, u + 0.04, -0.04, 0.145, sill, head, "paint", trim)
            wall.box(l - 0.06, r + 0.06, -0.06, 0.15, head, head + 0.085, "paint", trim)
            wall.box(
                l - 0.08,
                r + 0.08,
                -0.22 if door else -0.12,
                0.15,
                sill - 0.055,
                sill,
                "stone",
                "#b4afa4",
            )
            if door:
                pane(
                    l + 0.15, r - 0.15, head - 1, head - 0.16, 0.125, "glass", "#506472"
                )
                wall.box(
                    r - 0.13,
                    r - 0.09,
                    0.035,
                    0.14,
                    sill + 0.9,
                    sill + 1.16,
                    "metal",
                    "#c4bba0",
                )
                wall.box(
                    l - 0.07,
                    r + 0.07,
                    -0.76,
                    -0.015,
                    -0.38,
                    sill - 0.06,
                    "concrete",
                    "#a49e93",
                )
                if sill > 0.29:
                    wall.box(
                        l - 0.105,
                        r + 0.105,
                        -1.07,
                        -0.77,
                        -0.38,
                        sill - 0.215,
                        "stone",
                        "#aaa499",
                    )
                if any(0 < other - x < 1.5 for other, *_ in row):
                    # Paired townhouse hoods, based on the property gallery.
                    mid = x + 0.58
                    wall.box(
                        mid - 1.44, mid + 1.44, -1.06, -0.01, 2.4, 2.52, "paint", trim
                    )
                    for sign in (-1, 1):
                        u = mid + 1.34 * sign
                        wall.box(
                            u - 0.045, u + 0.045, -1, -0.91, -0.22, 2.4, "wood", trim
                        )
                    e = [
                        (mid - 1.45, -1.07, 2.52),
                        (mid + 1.45, -1.07, 2.52),
                        (mid + 1.45, 0, 2.52),
                        (mid - 1.45, 0, 2.52),
                    ]
                    peak = (mid, 0, 3.47)
                    for start, end in zip(e, e[1:]):
                        wall.poly([start, end, peak], "roof_seam", "#777a77")
                    continue
                wall.box(
                    r + 0.2,
                    r + 0.38,
                    -0.14,
                    0.01,
                    head - 0.37,
                    head - 0.08,
                    "metal",
                    "#353633",
                )
                pane(
                    r + 0.22,
                    r + 0.36,
                    head - 0.32,
                    head - 0.13,
                    -0.15,
                    "lit_glass",
                    "#fae5af",
                )
            else:
                wall.box(x - 0.025, x + 0.025, 0.025, 0.14, sill, head, "metal", trim)
                if kind == "sash":
                    wall.box(l, r, 0.01, 0.023, sill + 0.61, sill + 0.66, "paint", trim)
        pane(last, length, floor, high, 0, skin, color)
        base = high
    pane(0, length, base, cap, 0, skin, color)
    if not lod and length > 8:
        wall.box(0.13, 0.22, -0.13, -0.035, -0.2, cap, "metal", "#807e79")
    m.add(wall, (*a, 0), np.arctan2(*(b - a)[::-1]))
