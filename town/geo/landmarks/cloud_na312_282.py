"""Farmhouse with a long rear ell in Whately, Massachusetts.
MEASURED  Aerials show a grey-green north cross-gable, a narrow projection toward the road and a chain of lower south roofs turning west. The two principal ridges reach 7.9 m. Returns span the narrow join to the low west end.
FOUND  MassGIS roofprint 2876259 and spring aerials bracketing the lidar.
https://services1.arcgis.com/hGdibHYSPO59RG1h/arcgis/rest/services/Building_Structures/FeatureServer/0/2876259
https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/LPC/Projects/MA_Western_B24/MA_Western_1_B24/LAZ/USGS_LPC_MA_Western_B24_18TXN694701.laz
https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/orthos2023/MapServer
https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025/MapServer
INFERRED  Use and approach at edge 5.
MADE UP  North entry and lights, east side door, west sash spacing, south service openings, finishes and downpipes. The precise valley joints and west eaves are uncertain.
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


NAME = "whately_282"
IDS = ["na312-282"]
# Local survey zero relative to the game foundation datum.
SEAT = {"na312-282": -0.16}
SIDING, WALL, TRIM, DOOR = "clapboard", "#b4b7aa", "#e0ddce", "#36544e"
ROOF, TIN = "roof_asphalt", "#707974"
OPENINGS = {
    5: [
        (2.47, 1.04, 0.29, 2.1, "entry"),
        (1.03, 0.7, 0.98, 1.21, "sash"),
        (3.9, 0.7, 0.98, 1.21, "sash"),
    ],
    3: [(1.9, 1.12, z, 1.32, "sash") for z in (1, 3.39)],
    7: [(2.1, 1.1, z, 1.3, "sash") for z in (1, 3.39)],
    2: [(x, 1, z, 1.3, "sash") for x in (1.68, 5.62) for z in (1, 3.39)]
    + [(3.65, 0.86, 5.74, 0.84, "sash")],
    0: [(x, 1, 0.98, 1.22, "sash") for x in (2.35, 5.8, 11.8, 14.7)]
    + [(9.48, 1.04, 0.42, 2.1, "entry")],
    8: [(x, 1.05, 0.91, 1.24, "sash") for x in (2.4, 6, 9.6, 13.2, 17.8, 22)]
    + [(x, 0.98, 3.38, 1.2, "sash") for x in (2.4, 6, 9.6, 13.2)],
    10: [(2.58, 0.95, 0.72, 1.03, "sash")],
    12: [(2.71, 0.8, 0.24, 0.7, "sash")],
    15: [(2.94, 0.99, 0.02, 2.1, "entry")],
    19: [(2.14, 1.12, 0.89, 1.3, "sash")],
}


def sections():
    # The road-facing projection and the east side roof both sit below the eaves.
    yield box(2.8, 16.13, 7.95, 20), pitches((0.02, -0.18, 6.36))
    yield (
        below(-1, -0.085, -9.16)
        .intersection(below(-0.075, 1, 9.19))
        .intersection(below(0.08, -1, -1.1)),
        pitches((-0.19, -0.028, 5.052)),
    )
    # Two high ridges meet in a pair of valleys. The cross gable wins outside the ell.
    valley = Polygon(
        [
            (-15, 30),
            (-15, 8.2),
            (0.05, 8.2),
            (3.38, 12.31),
            (8.7, 9.15),
            (16, 9.69),
            (16, 30),
        ]
    )
    yield valley, pitches((0.066, -0.643, 15.649), (-0.063, 0.672, -0.117))
    yield (
        below(0.082, -1, -0.85),
        pitches((0.659, 0.058, 4.821), (-0.66, -0.059, 11.145)),
    )
    yield box(1.94, -2.82, 5.6, 1.2), pitches((0.248, 0.04, 4.957))
    yield below(0.074, -1, 8.24), pitches((0.658, 0.053, 2.70), (-0.652, -0.057, 9.894))
    yield (
        box(-14, -20, -3.05, -14.45).union(box(-14, -16, -4.26, -13.5)),
        pitches((0.025, 0.14, 4.67)),
    )
    yield below(-1, -0.07, -1.37), pitches((-0.09, 0.18, 5.16))
    yield (
        box(-15, -22, 15, 20),
        pitches((0.067, -0.682, -2.775), (-0.047, 0.765, 14.466)),
    )


def details(m, lod, ring):
    m.box(7.28, 7.94, 12.79, 13.62, 7.15, 8.43, "brick", "#916151")
    if lod:
        return
    for x, y in [(-0.88, 16.25), (11.55, 17.67), (2.73, 18.96), (7.65, 19.22)]:
        m.tube((x, y, 0), (x, y, 3.02), 0.062, n=8, slot="metal", color=TRIM)
    m.box(4.39, 6.17, 19.08, 19.92, -0.35, 0.18, "stone", "#8e8980")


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
                    min(-0.23, z - 0.38),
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
                0.05, 0.17, -0.049, 0.014, -0.18, heights[0][1] - 0.16, "wood", TRIM
            )
            face.box(
                0.01, length - 0.01, -0.065, -0.005, -0.75, -0.14, "concrete", "#817e73"
            )
    m.add(face, (*a, 0), np.arctan2(dy, dx))
