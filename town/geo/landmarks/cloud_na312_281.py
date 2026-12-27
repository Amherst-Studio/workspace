"""Bank barn with a ridge lantern in Whately, Massachusetts.
MEASURED  Steep main pitches meet near 10.55 m. A roughly 3 m square pale cap at 12.6–13 m and a low southeast apron are visible in both aerials. North and south approaches rise about a metre.
FOUND  MassGIS roofprint 4562546 and spring aerials bracketing the lidar.
https://services1.arcgis.com/hGdibHYSPO59RG1h/arcgis/rest/services/Building_Structures/FeatureServer/0/4562546
https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/LPC/Projects/MA_Western_B24/MA_Western_1_B24/LAZ/USGS_LPC_MA_Western_B24_18TXN694701.laz
https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/orthos2023/MapServer
https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025/MapServer
INFERRED  Use and approach at edge 2.
MADE UP  North and south raised wagon doors, east service doors, west personnel door, side lights, lantern louvers and cladding. The low apron enclosure is uncertain.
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


NAME = "whately_281"
IDS = ["na312-281"]
# Local survey zero relative to the game foundation datum.
SEAT = {"na312-281": -0.6}
SIDING, WALL, TRIM, DOOR = "board_batten", "#884b3e", "#c4b99f", "#683e34"
ROOF, TIN = "roof_asphalt", "#797570"
# Bank barn with a raised threshing floor between the north and south ramps.
OPENINGS = {
    2: [
        (5.25, 4.25, 1.21, 4.23, "wagon"),
        (5.25, 1.2, 6.7, 1.4, "sash"),
        (10.25, 1, 0.46, 1.24, "sash"),
    ],
    6: [(5.65, 3.75, 1.23, 4.3, "wagon"), (5.65, 1.05, 6.6, 1.29, "sash")],
    5: [(x, 1.14, 1.4, 1.29, "sash") for x in (3.2, 7.3, 11.4, 19.4, 23.5)]
    + [(15.3, 1.06, 0.28, 2.1, "entry")],
    1: [
        (x, 1.22, 1.27, 1.31, "sash")
        for x in (7.6, 12, 16.4, 20.8, 29.6, 34, 38.4, 42.8)
    ]
    + [(25.2, 3.7, 0.115, 3.45, "wagon")],
    3: [(3.2, 1.31, 0.72, 1.1, "sash"), (9.2, 1.31, 0.72, 1.1, "sash")],
}


def sections():
    # The low southeast run falls away from the raised southern door.
    yield below(-0.075, 1, -18.25), pitches((-0.026, 0.30, 8.217))
    yield box(-12, -25, 12, 25), pitches((0.746, 0.064, 9.43), (-0.729, -0.061, 11.617))


def details(m, lod, ring):
    # Broad white ridge lantern with a shallow hipped cap.
    cap = Mesh()
    cap.box(-1.42, 1.42, -1.48, 1.48, 9.23, 12.51, "clapboard", "#d4cfc0", skip="du")
    corners = [
        (-1.59, -1.65, 12.52),
        (1.59, -1.65, 12.52),
        (1.59, 1.65, 12.52),
        (-1.59, 1.65, 12.52),
    ]
    for a, b in zip(corners, corners[1:] + corners[:1]):
        cap.poly([a, b, (0, 0, 12.97)], "roof_seam", "#bbc2bf")
    cap.box(-1.59, 1.59, -1.65, 1.65, 12.4, 12.52, "wood", TRIM, skip="u")
    for j in range(4):
        panel = Mesh()
        depth = 1.48 if j % 2 == 0 else 1.42
        panel.box(-1.06, 1.06, -depth - 0.04, -depth, 10.88, 12.15, "metal", "#403f39")
        if not lod:
            for z in np.arange(10.91, 12.14, 0.14):
                panel.box(
                    -1.07,
                    1.07,
                    -depth - 0.11,
                    -depth - 0.03,
                    z,
                    z + 0.063,
                    "wood",
                    TRIM,
                )
        cap.add(panel, yaw=j * np.pi / 2)
    m.add(cap, (1.39, 1.34, 0), 0.081)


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
            for seam in get_parts(panel.boundary.intersection(other.boundary)):
                if seam.length < 0.001:
                    continue
                a, b = np.array(seam.coords)[[0, -1]]
                midpoint = (a + b) / 2
                if max(abs(height(*p) - h(*p)) for p in (a, b)) < 0.001:
                    continue
                dx, dy = b - a
                left = panel.contains(Point(midpoint + np.array([-dy, dx]) * 0.00001))
                if not left:
                    a, b = b, a
                d, e = height(*a) - h(*a), height(*b) - h(*b)
                split = [a, a + (b - a) * d / (d - e), b] if d * e < 0 else [a, b]
                for p, q in zip(split, split[1:]):
                    m.poly(
                        [(*p, h(*p)), (*q, h(*q)), (*q, height(*q)), (*p, height(*p))],
                        SIDING,
                        WALL,
                    )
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
        assert wall.contains(cut), (a, x, top)
        wall = wall.difference(cut)
        pane = kind == "sash"
        colour = "#364850" if pane else DOOR
        face.box(
            l, r, 0.145, 0.18, z, top, "glass" if pane else "wood", colour, skip="lrudb"
        )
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
                0.01, length - 0.01, -0.026, 0.01, -0.75, -0.1, "concrete", "#817e73"
            )
    m.add(face, (*a, 0), np.arctan2(dy, dx))
