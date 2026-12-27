"""Roadside house with stepped east ell in Whately, Massachusetts.
MEASURED  The southwest block rises to 8.3 m with a chimney return above 9 m. Two progressively lower ridges step north toward a paved apron. Dark road roof and lighter rear pitches in aerials.
FOUND  MassGIS roofprint 3741269 and spring aerials bracketing the lidar.
https://services1.arcgis.com/hGdibHYSPO59RG1h/arcgis/rest/services/Building_Structures/FeatureServer/0/3741269
https://rockyweb.usgs.gov/vdelivery/Datasets/Staged/Elevation/LPC/Projects/MA_Western_B24/MA_Western_1_B24/LAZ/USGS_LPC_MA_Western_B24_18TXN694701.laz
https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/orthos2023/MapServer
https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025/MapServer
INFERRED  Use and approach at edge 1.
MADE UP  South five-bay entrance, east vehicle doors toward paving, west gable light, rear sash rhythm and painted trim.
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


NAME = "whately_289"
IDS = ["na312-289"]
# Local survey zero relative to the game foundation datum.
SEAT = {"na312-289": -0.11}
SIDING, WALL, TRIM, DOOR = "clapboard", "#c4bb9e", "#ece5ce", "#4c5b54"
ROOF, TIN = "roof_asphalt", "#525559"
# Five bays on the road side. The offset connector runs behind the east return.
OPENINGS = {
    1: [
        (x, 1.03, z, 1.36, "sash")
        for x in (1.38, 3.62, 6, 8.38, 10.62)
        for z in (1.03, 3.76)
        if (x, z) != (6, 1.03)
    ]
    + [(6, 1.06, 0.39, 2.1, "entry")],
    0: [(x, 1.04, z, 1.3, "sash") for x in (2.34, 6.81) for z in (1.05, 3.7)]
    + [(4.68, 0.78, 5.97, 0.93, "sash")],
    2: [(3.4, 1.1, 1, 1.38, "sash"), (3.4, 1.1, 3.77, 1.38, "sash")],
    3: [(1.34, 1.02, 0.27, 2.1, "entry"), (3.71, 1.46, 0.94, 1.16, "sash")],
    5: [(4.32, 5.3, 0.035, 2.3, "wagon")],
    6: [(2.5, 0.86, 0.93, 0.94, "sash"), (5, 0.86, 0.93, 0.94, "sash")],
    7: [(3.31, 0.84, 0.54, 0.74, "sash")],
    9: [(3, 1.16, 0.74, 1.24, "sash")],
    11: [(x, 1, z, 1.25, "sash") for x in (2, 5.8, 9.55) for z in (0.92, 3.1)],
}


def sections():
    yield (
        below(1, 0.073, -1.0).intersection(below(-0.071, 1, 0.68)),
        pitches((0.046, -0.716, 5.079), (-0.032, 0.661, 11.546)),
    )
    yield below(1, 0.1, 4.68), pitches((0.029, -0.491, 5.899), (-0.031, 0.495, 3.965))
    yield box(-14, -12, 14, 12), pitches((0.029, -0.491, 5.899), (-0.027, 0.501, 2.699))


def details(m, lod, ring):
    m.box(-7.43, -6.68, -5.36, -4.6, 7.53, 9.36, "brick", "#864e3e")
    m.box(-7.49, -6.62, -5.42, -4.54, 9.36, 9.45, "stone", "#97877a")
    if lod:
        return
    porch = Mesh()
    porch.box(5.07, 6.93, -0.81, 0.01, -0.18, 0.28, "stone", "#998e80")
    for x in (5.25, 6.75):
        porch.box(x - 0.085, x + 0.085, -0.155, -0.024, 0.31, 2.74, "wood", TRIM)
    porch.box(5, 7, -0.33, 0.01, 2.67, 2.83, "wood", TRIM)
    m.add(porch, (*ring[1], 0), 0.06657)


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
