"""Low hipped house with an angled west wing in Whately, Massachusetts.
MEASURED  The south lawn faces the road. Flat perimeter and west section at 2.86 m frame intersecting hips up to 4.4 m. Both aerials confirm the long east range and skew southwest link under canopy. Ground falls toward the northeast.
FOUND  MassGIS roofprint 3458940 and spring aerials bracketing the lidar.
https://services1.arcgis.com/hGdibHYSPO59RG1h/arcgis/rest/services/Building_Structures/FeatureServer/0/3458940
https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/LPC/Projects/MA_Western_B24/MA_Western_1_B24/LAZ/USGS_LPC_MA_Western_B24_18TXN694701.laz
https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/orthos2023/MapServer
https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025/MapServer
INFERRED  Use and approach at edge 13.
MADE UP  South recessed entry and grouped lights, west garage doors, north service door, east windows and shingle siding. Exact valley lines and function of flat portions uncertain.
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


NAME = "whately_305"
IDS = ["na312-305"]
# Local survey zero relative to the game foundation datum.
SEAT = {"na312-305": -0.35}
SIDING, WALL, TRIM, DOOR = "wall_shingle", "#917f69", "#ddd6bd", "#42595c"
ROOF, TIN = "roof_asphalt", "#79786e"
# Broad low roof with projecting eaves and a skew garage link.
OPENINGS = {
    0: [(x, 1.37, 0.75, 1.29, "sash") for x in (1.78, 4.23, 6.68)],
    1: [(x, 1.01, 0.55, 1.24, "sash") for x in (2.6, 5.65, 8.7)],
    2: [(x, 1.45, 0.38, 1.37, "sash") for x in (2.02, 4.62, 10.41, 13.02, 15.62)]
    + [(7.52, 1.06, -0.45, 2.1, "entry")],
    4: [(x, 1.4, 0.73, 1.16, "sash") for x in (2.11, 4.61, 7.11)],
    5: [(3.46, 1.4, 0.91, 1.13, "sash"), (8.25, 1.05, 0.88, 1.18, "sash")],
    8: [(2.98, 1.05, 1.37, 1.03, "sash")],
    10: [(3.95, 5.16, 0.49, 2.02, "wagon"), (10.63, 1.03, 0.35, 2.1, "entry")],
    11: [(x, 1.37, 0.93, 1.11, "sash") for x in (1.83, 4.15, 6.47)],
    13: [(1.59, 1.09, 0.04, 2.1, "entry"), (4.14, 1.18, 0.81, 1.3, "sash")],
}


def sections():
    # Hip ends, clipped at the level perimeter and at the valleys between runs.
    west = (0.394, 0.016, 5.575)
    north = (0.013, -0.391, 5.208)
    south = (-0.023, 0.403, 3.49)
    end = (-0.381, -0.021, 10.157)
    level = (0, 0, 2.865)

    def hip(mask, *planes):
        for a, b, c in planes:
            if a or b:
                mask = mask.intersection(below(-a, -b, c - level[2]))
        return mask, pitches(*planes)

    yield hip(
        Polygon(
            [
                (-3.1, 2.04),
                (1.06, 6.27),
                (20, 7),
                (20, 2),
                (16, 2.8),
                (12, -1.5),
                (3.6, -1.55),
                (-0.32, 2.05),
            ]
        ),
        north,
        south,
        end,
    )
    yield hip(box(11.5, -4, 20, 3.1), end, (-0.005, 0.335, 3.857), (0.40, 0.017, -2.05))
    yield hip(
        box(-8, -7, 5, 2.06),
        west,
        (-0.019, 0.398, 5.381),
        (-0.421, -0.025, 4.274),
        (0, 0, 4.37),
    )
    yield hip(box(-8, -1, 2, 10), west, (0, -0.396, 6.37), (-0.41, -0.013, 3.296))
    yield box(-21, -12, 21, 12), pitches(level)


def details(m, lod, ring):
    if lod:
        return
    # Low horizontal casing beneath the eave line on the level wing.
    for j in (0, 1, 2, 4, 8, 9, 10, 11, 13):
        a, b = ring[j], ring[j + 1]
        dx, dy = b - a
        f = Mesh()
        f.box(
            0.02, np.hypot(dx, dy) - 0.02, -0.081, 0.018, 2.69, 2.83, "wood", "#6f6153"
        )
        m.add(f, (*a, 0), np.arctan2(dy, dx))
    m.box(5.51, 7.02, -2.35, -1.29, -0.55, -0.05, "concrete", "#9b9183")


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
                0.065, 0.19, -0.052, 0.019, -0.18, heights[0][1] - 0.16, "wood", TRIM
            )
            face.box(
                0.01, length - 0.01, -0.065, -0.005, -1.04, min([-0.14] + [z-.10 for _,_,z,_,kind in openings if kind!="sash"]), "concrete", "#817e73"
            )
    m.add(face, (*a, 0), np.arctan2(dy, dx))
