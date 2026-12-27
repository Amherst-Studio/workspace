"""House with a long link and west garage in Whately, Massachusetts.
MEASURED  South ridge near 7.7 m turns into a narrower rear gable with a low east roof. Two successive link pitches run out to a 6.6 m west ridge. Paving reaches the north garage face and south link.
FOUND  MassGIS roofprint 3857254 and spring aerials bracketing the lidar.
https://services1.arcgis.com/hGdibHYSPO59RG1h/arcgis/rest/services/Building_Structures/FeatureServer/0/3857254
https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/LPC/Projects/MA_Western_B24/MA_Western_1_B24/LAZ/USGS_LPC_MA_Western_B24_18TXN694701.laz
https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/orthos2023/MapServer
https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025/MapServer
INFERRED  Use and approach at edge 6.
MADE UP  East return lights, north garage doors, west loft window, south entry surrounds and sash pattern. Tree returns obscure the east eaves.
"""

import numpy as np
from shapely import (
    Polygon,
    Point,
    LineString,
    box,
    get_parts,
    constrained_delaunay_triangles,
)
from shapely.geometry.polygon import orient
from mesh import Mesh


def below(a, b, c):
    """Half-plane a*x + b*y <= c in the local site frame."""
    axis = np.array([a, b])
    centre = c * axis / (axis @ axis)
    along = 100 * np.array([-b, a]) / np.linalg.norm(axis)
    inward = -200 * axis / np.linalg.norm(axis)
    return Polygon(
        [
            centre - along,
            centre + along,
            centre + along + inward,
            centre - along + inward,
        ]
    )


def pitches(*planes):
    """Clip measured planes to the ridges where they meet."""
    for a, b, c in planes:
        region = box(-60, -60, 60, 60)
        for u, v, w in planes:
            if (a, b) != (u, v):
                region = region.intersection(below(a - u, b - v, w - c))
        yield region, lambda x, y, a=a, b=b, c=c: a * x + b * y + c


NAME = "whately_292"
IDS = ["na312-292"]
# Local survey zero relative to the game foundation datum.
SEAT = {"na312-292": -0.2}
SIDING, WALL, TRIM, DOOR = "clapboard", "#c2b9a6", "#e1dece", "#536356"
ROOF, TIN = "roof_asphalt", "#655f58"
OPENINGS = {
    2: [(x, 4.06, 0.09, 2.76, "wagon") for x in (2.78, 8.09)],
    3: [(x, 0.95, 1.24, 1.07, "sash") for x in (2.18, 6.8)]
    + [(4.5, 1.05, 4.07, 1.1, "sash")],
    4: [(x, 1, 1, 1.17, "sash") for x in (2.43, 5.64, 8.88, 16.49, 19.71, 21.87)]
    + [(13.69, 1.02, 0.19, 2.1, "entry")],
    5: [(4.53, 1.05, 1.14, 1.17, "sash")],
    6: [
        (x, 1.06, z, 1.21, "sash")
        for x in (1.52, 3.86, 8.48, 10.82)
        for z in (1.04, 3.63)
    ]
    + [(6.16, 1.1, 0.35, 2.1, "entry"), (6.16, 1.06, 3.63, 1.21, "sash")],
    7: [
        (2.57, 1.12, 1.18, 1.2, "sash"),
        (2.57, 1.03, 3.77, 1.23, "sash"),
        (8.24, 1.07, 0.86, 1.05, "sash"),
        (11.92, 1.07, 0.86, 1.05, "sash"),
    ],
    8: [(x, 0.94, 0.93, 1.23, "sash") for x in (2.32, 6.04, 9.48, 13.81)],
    0: [(2.85, 1.33, 1.07, 1.19, "sash")],
}


def sections():
    # West garage is nearly square. Its ridge is rotated relative to the link.
    yield (
        below(1, 0.136, -7.45),
        pitches((-0.114, 0.639, 3.786), (0.106, -0.636, 9.477)),
    )
    # The tall street range runs across the end of the narrower rear gable.
    yield (
        below(-0.135, 1, -3.3).intersection(below(-1, -0.13, -5.42)),
        pitches((-0.119, 0.742, 12.896), (0.109, -0.753, 2.887)),
    )
    yield below(-1, -0.135, -12.82), pitches((-0.304, -0.042, 7.911))
    yield (
        below(-1, -0.135, -7.55),
        pitches((-0.366, -0.052, 10.194), (0.378, 0.05, 2.593)),
    )
    yield (
        below(-1, -0.135, -5.58).intersection(below(-0.13, 1, 0.75)),
        pitches((0.53, 0.069, 0)),
    )
    yield (
        below(1, 0.135, -0.29),
        pitches((0.037, -0.371, 5.525), (-0.073, 0.561, 3.794)),
    )
    yield box(-20, -10, 20, 10), pitches((0.11, -0.776, 6.483), (-0.114, 0.639, 3.786))


def details(m, lod, ring):
    m.box(4.55, 5.24, 1.91, 3.34, 3.83, 6.16, "brick", "#81523e")
    m.box(4.49, 5.3, 1.85, 3.4, 6.16, 6.25, "stone", "#948a7b")
    if lod:
        return
    entry = Mesh()
    entry.box(5.19, 7.14, -0.8, 0, -0.1, 0.26, "stone", "#908e86")
    entry.box(5.27, 7.05, -0.29, 0.01, 2.62, 2.8, "wood", TRIM)
    for x in (5.41, 6.92):
        entry.box(x - 0.09, x + 0.09, -0.16, 0, 0.26, 2.62, "wood", TRIM)
    m.add(entry, (*ring[6], 0), 0.1283)
    for x, y, z in [(-18.1, -2.39, 4.16), (6.98, -8.23, 5.81), (19.29, -6.42, 5.73)]:
        m.tube((x, y, -0.36), (x, y, z), 0.059, n=8, slot="metal", color=TRIM)


def build(b, lod, m, pieces):
    ring = np.asarray(b["ring"])
    footprint = Polygon(ring)
    planes = []
    remaining = footprint
    for mask, slopes in sections():
        part = remaining.intersection(mask)
        remaining = remaining.difference(mask)
        for half, height in slopes:
            for panel in get_parts(part.intersection(half)):
                if panel.area < 1e-7:
                    continue
                planes.append((panel, height))
                for tri in constrained_delaunay_triangles(panel).geoms:
                    m.poly(
                        [
                            (x, y, height(x, y))
                            for x, y in orient(tri).exterior.coords[:-1]
                        ],
                        ROOF,
                        TIN,
                    )
    assert remaining.area < 0.001
    # Close the exposed cheeks wherever adjacent roof sections change level.
    for i, (panel, height) in enumerate(planes):
        for other, h in planes[:i]:
            outline = np.array(orient(panel).exterior.coords)
            for start, end in zip(outline, outline[1:]):
                seam = LineString([start, end]).intersection(other.buffer(1e-7))
                for segment in get_parts(seam):
                    if segment.length < 0.001:
                        continue
                    a, b = np.asarray(segment.coords)[[0, -1]]
                    if max(abs(height(*p) - h(*p)) for p in (a, b)) < 0.001:
                        continue
                    d, e = height(*a) - h(*a), height(*b) - h(*b)
                    split = [a, a + (b - a) * d / (d - e), b] if d * e < 0 else [a, b]
                    for p, q in zip(split, split[1:]):
                        cheek = [(*p, h(*p)), (*q, h(*q))]
                        if abs(height(*q) - h(*q)) > 0.0001:
                            cheek.append((*q, height(*q)))
                        if abs(height(*p) - h(*p)) > 0.0001:
                            cheek.append((*p, height(*p)))
                        if len(cheek) > 2:
                            m.poly(cheek, SIDING, WALL)
    for j, (a, b) in enumerate(zip(ring, np.roll(ring, -1, axis=0))):
        edge = LineString([a, b])
        pts = []
        for panel, height in planes:
            for stretch in get_parts(panel.buffer(0.000001).intersection(edge)):
                if stretch.length < 0.0001:
                    continue
                ends = sorted(
                    (edge.project(Point(p)), height(*p)) for p in stretch.coords
                )
                pts.append((ends[0], ends[-1]))
        profile = []
        for start, end in sorted(pts):
            x = profile[-1][0] if profile else 0
            if not profile or abs(start[1] - profile[-1][1]) > 0.001:
                profile.append((x, start[1]))
            profile.append(end)
        profile[-1] = (edge.length, profile[-1][1])
        elevation(m, lod, a, b, profile, OPENINGS.get(j, []))
    details(m, lod, ring)


def elevation(m, lod, a, b, heights, openings):
    """Build the rake, cut the openings and return the reveals into the wall."""
    dx, dy = b - a
    length = np.hypot(dx, dy)
    face = Mesh()
    wall = Polygon([(0, -1.15), (length, -1.15), *reversed(heights)])
    for x, w, z, h, kind in openings:
        l, r, top = x - w / 2, x + w / 2, z + h
        cut = box(l, z, r, top)
        assert wall.contains(cut), (a, x, top, heights)
        wall = wall.difference(cut)
        pane = kind == "sash"
        colour = "#364850" if pane else DOOR
        face.box(
            l,
            r,
            0 if lod else 0.145,
            0.18,
            z,
            top,
            "glass" if pane else "wood",
            colour,
            skip="lrudb",
        )
        if lod:
            continue
        for u in (l, r):
            face.box(u - 0.053, u + 0.053, -0.052, 0.16, z, top, "wood", TRIM)
        face.box(l - 0.085, r + 0.085, -0.075, 0.16, top, top + 0.11, "wood", TRIM)
        face.box(
            l - 0.07,
            r + 0.07,
            -0.13,
            0.16,
            z - 0.078,
            z,
            "wood" if pane else "concrete",
            TRIM,
        )
        if lod:
            continue
        if pane:
            face.box(
                l + 0.053,
                r - 0.053,
                0.06,
                0.14,
                z + h * 0.47,
                z + h * 0.47 + 0.055,
                "wood",
                TRIM,
            )
            for u in (x - w / 6, x + w / 6):
                face.box(u - 0.014, u + 0.014, 0.09, 0.13, z, top, "wood", TRIM)
        else:
            if w > 2:
                face.box(
                    l - 0.24,
                    r + 0.24,
                    -0.17,
                    -0.06,
                    top + 0.12,
                    top + 0.2,
                    "metal",
                    "#49443f",
                )
                face.box(x - 0.04, x + 0.04, 0.04, 0.14, z, top, "wood", TRIM)
                for i in (l + 0.1, x + 0.09):
                    face.box(
                        i,
                        i + w / 2 - 0.19,
                        0.065,
                        0.14,
                        z + 0.2,
                        z + 0.32,
                        "wood",
                        TRIM,
                    )
                    face.box(
                        i,
                        i + w / 2 - 0.19,
                        0.065,
                        0.14,
                        top - 0.32,
                        top - 0.2,
                        "wood",
                        TRIM,
                    )
                    face.tube(
                        (i, 0.04, z + 0.33),
                        (i + w / 2 - 0.19, 0.04, top - 0.33),
                        0.049,
                        n=4,
                        slot="wood",
                        color=TRIM,
                    )
            else:
                face.box(
                    l + 0.13,
                    r - 0.13,
                    0.096,
                    0.14,
                    z + 1.14,
                    top - 0.15,
                    "glass",
                    "#40545a",
                )
                face.box(l + 0.1, r - 0.1, 0.06, 0.15, z + 1.1, z + 1.15, "wood", TRIM)
                face.box(
                    l - 0.18,
                    r + 0.18,
                    -0.64,
                    0.02,
                    z - 0.38,
                    z - 0.08,
                    "concrete",
                    "#938e83",
                )
                face.box(
                    r + 0.19,
                    r + 0.37,
                    -0.19,
                    0.01,
                    z + 1.7,
                    z + 1.98,
                    "glass",
                    "#d9c494",
                )
                face.box(
                    r + 0.16,
                    r + 0.4,
                    -0.22,
                    0.02,
                    z + 1.98,
                    z + 2.04,
                    "metal",
                    "#403c34",
                )
            u = x + 0.16 if w > 2 else r - 0.12
            face.box(
                u - 0.026,
                u + 0.026,
                -0.04,
                0.15,
                z + 0.88,
                z + 1.11,
                "metal",
                "#262725",
            )
    for tri in constrained_delaunay_triangles(wall).geoms:
        face.poly(
            [(x, 0, z) for x, z in orient(tri).exterior.coords[:-1]], SIDING, WALL
        )
    if not lod:
        for (x, z), (u, v) in zip(heights, heights[1:]):
            face.poly(
                [
                    (x, -0.035, z - 0.15),
                    (u, -0.035, v - 0.15),
                    (u, -0.035, v),
                    (x, -0.035, z),
                ],
                "wood",
                TRIM,
            )
        if length > 3:
            face.box(
                0.03, 0.16, -0.046, 0.01, -0.18, heights[0][1] - 0.16, "wood", TRIM
            )
            face.box(
                0.01, length - 0.01, -0.065, -0.005, -0.75, -0.14, "concrete", "#817e73"
            )
    m.add(face, (*a, 0), np.arctan2(dy, dx))
