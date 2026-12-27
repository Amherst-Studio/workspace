"""na312-097 · Sunderland. Lantern Court south bar with a recessed centre and south-shifted ridge.
MEASURED  MassGIS roofprint and spring 2024 USGS 18TXN699702 planes in metres.
FOUND  Aerial context and sources in out/research/na312-097.md.
INFERRED  Elevation materials and access from use and parking.
MADE UP  Exact glazing, door positions, trim and service details.
"""

import numpy as np
import shapely as s
from shapely.ops import split
from mesh import Mesh

NAME = "cloud_na312_097"
IDS = ["na312-097"]
ANGLE = 17
CAP = 4.69
ROOF = ("roof_asphalt", "#444750")
GABLE = ("wood", "#ac9b85")
FASCIA = "#d4d1c6"
# Along-axis limits, peak, ridge intercept, ridge drift, pitch
ROOFS = [
    (-50, -8.7, 8.179, -1.435, -0.015, 0.42),
    (-8.7, 8.9, 8.177, -2.036, -0.019, 0.422),
    (8.9, 50, 8.176, -1.51, -0.011, 0.419),
]


def design(j, length):
    bays = []
    access = {0: [(8.6, 0.33)], 2: [(8.7, 0.4)], 4: [(9, 0.31)]}
    garden = {6: [2.4, 5.6, 11.8, 15], 8: [2, 6.2, 11.7, 15.8], 10: [2.6, 6, 11.4, 15]}
    if j in access:
        for x, grade in access[j]:
            bays.append((x, 1.21, grade, grade + 2.1, "entry"))
            bays.append((x, 1.06, 3.02, 4.52, "sash"))
            for delta in [-6, -2.8, 2.8, 6]:
                bays.extend(
                    [
                        (x + delta, 1.56, 0.93, 2.21, "sash"),
                        (x + delta, 1.55, 3.37, 4.58, "sash"),
                    ]
                )
    if j in garden:
        for x in garden[j]:
            bays.extend([(x, 1.74, 0.82, 2.16, "pair"), (x, 1.51, 3.31, 4.56, "sash")])
    if j in [5, 11]:
        for x in [3.3, 8.2]:
            bays.extend([(x, 1.02, 1.03, 2.18, "sash"), (x, 1.03, 3.44, 4.57, "sash")])
    return bays, "brick", "#905b43" if j in access else "#844f3b"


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
        cap = CAP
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
    for j, (a, d) in enumerate(zip(ring, np.roll(ring, -1, axis=0))):
        length = np.linalg.norm(d - a)
        bays, skin, tone = design(j, length)
        elevation(m, lod, frame @ a, frame @ d, CAP, bays, skin, tone)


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
                wall.box(
                    x - 0.97,
                    x + 0.97,
                    -0.98,
                    -0.01,
                    head + 0.14,
                    head + 0.27,
                    "metal",
                    "#504b46",
                )
                for u in (x - 0.84, x + 0.84):
                    wall.tube(
                        (u, -0.03, head - 0.29),
                        (u, -0.79, head + 0.14),
                        0.035,
                        color="#444743",
                    )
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
