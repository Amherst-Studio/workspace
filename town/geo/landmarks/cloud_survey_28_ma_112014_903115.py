"""Mount Warner Road farmhouse with a long offset wing.

MEASURED: Two intersecting gable volumes, fitted independently to scan slopes.
FOUND: 2025 MassGIS aerial shows a light roof, stepped plan and south approach.
INFERRED: Entry is on the southwest eave, reached from Mount Warner Road.
MADE UP: Siding below the eaves, sash arrangement, door trim and service details.
"""
import math
from pathlib import Path
import sys

from shapely.geometry import LineString, Point, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import split

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, wall

NAME = "cloud_survey_28_ma_112014_903115"
IDS = ["ma-112014_903115"]

SIDING = "#c4c1b4"
TRIM = "#d6d2c3"
STONE = "#797972"
ROOF = "#b7bfbc"

MAIN = ((.231, .609, 4.824), (-.219, -.611, 11.644))
WING = ((.505, -.179, 12.121), (-.479, .162, 5.356))


def height(plane, p):
    a, b, c = plane
    return a * p[0] + b * p[1] + c


def ridge(planes):
    a, b, c = (x-y for x, y in zip(*planes))
    if abs(a) > abs(b):
        return LineString([((-c+40*b)/a, -40), ((-c-40*b)/a, 40)])
    return LineString([(-40, (-c+40*a)/b), (40, (-c-40*a)/b)])


def facade(mesh, a, b, planes, lod, layout):
    length = math.dist(a, b)
    end_a, end_b = (min(height(p, v) for p in planes) for v in (a, b))
    top = min(end_a, end_b)
    profile = [(0, end_a), (length, end_b)]
    da, db = (height(planes[0], v)-height(planes[1], v) for v in (a, b))
    if da * db < 0:
        t = da / (da-db)
        pt = tuple(x+t*(y-x) for x, y in zip(a, b))
        profile.insert(1, (length*t, height(planes[0], pt)))

    def draw(frame, span):
        for (x, z), (y, h) in zip(profile, profile[1:]):
            if max(z, h) > top + .002:
                frame.poly([(x, 0, top), (y, 0, top)]
                           + ([(y, 0, h)] if h > top+.002 else [])
                           + ([(x, 0, z)] if z > top+.002 else []), "clapboard", SIDING)
        ops = []
        if layout and span > 3:
            entry, bays, upper = layout
            for fraction in bays:
                x = fraction * span
                ops.append(W(x, .88, 1.04, 2.26, bars=(2, 2), head=None, frame=TRIM))
                if upper and top > 4.22:
                    ops.append(W(x, .81, 2.97, 4.08, bars=(2, 2), head=None, frame=TRIM))
            if entry:
                x = entry * span
                ops.append(W(x, 1.0, .14, 2.24, door=True, frame=TRIM, leaf="#474f4a"))
                bx(frame, x-.72, x+.72, .02, .41, -.36, .12, STONE, "stone")
                bx(frame, x-.74, x+.74, .012, .48, 2.36, 2.49, TRIM, "paint")
                if not lod:
                    bx(frame, x+.66, x+.77, .005, .17, 1.84, 2.07, "#48413a", "metal")
        wall(frame, span, -.58, top, SIDING, ops, lod, slot="clapboard")
        if not lod and layout:
            bx(frame, .08, .15, .005, .075, -.05, top-.08, TRIM, "paint")
            bx(frame, span-.15, span-.08, .005, .075, -.05, top-.08, TRIM, "paint")
    face(mesh, a, b, draw)


def build(record, lod, mesh, pieces):
    p = [tuple(x) for x in record["ring"]]
    sides = {
        frozenset((p[0], p[1])): (None, (.29, .70), True),
        frozenset((p[1], p[2])): (None, (.18, .48, .81), False),
        frozenset((p[2], p[3])): (None, (.28, .70), False),
        frozenset((p[3], p[4])): (.48, (.14, .29, .68, .86), False),
        frozenset((p[4], p[5])): (None, (.23, .64), False),
        frozenset((p[5], p[6])): (.75, (.19, .43), True),
        frozenset((p[6], p[7])): (None, (.27, .63), True),
        frozenset((p[7], p[0])): (None, (.15, .40, .65, .86), True),
    }
    footprint = Polygon(p)
    outer = footprint.buffer(.32, join_style="mitre")
    a, b = p[1], p[5]
    dx, dy = b[0]-a[0], b[1]-a[1]
    seam = LineString([(a[0]-20*dx, a[1]-20*dy), (b[0]+20*dx, b[1]+20*dy)])
    for zone in split(outer, seam).geoms:
        witness = zone.representative_point()
        planes = MAIN if dx*(witness.y-a[1])-dy*(witness.x-a[0]) > 0 else WING
        for cell in split(zone, ridge(planes)).geoms:
            xy = list(orient(cell.simplify(.004)).exterior.coords)[:-1]
            surface = [(*v, min(height(q, v) for q in planes)) for v in xy]
            mesh.poly(surface, "roof_seam", ROOF)
            for m, n in zip(surface, surface[1:]+surface[:1]):
                middle = Point((m[0]+n[0])/2, (m[1]+n[1])/2)
                if outer.boundary.distance(middle) < .006:
                    mesh.poly([(m[0],m[1],m[2]-.16),(n[0],n[1],n[2]-.16),n,m],
                              "paint", TRIM)
            exposed = cell.difference(footprint)
            parts = [exposed] if exposed.geom_type == "Polygon" else exposed.geoms
            for part in parts:
                if part.geom_type == "Polygon" and part.area > .0002:
                    xy = list(orient(part.simplify(.004), sign=-1).exterior.coords)[:-1]
                    mesh.poly([(*v, min(height(q, v) for q in planes)-.16) for v in xy],
                              "paint", TRIM)
    for loop, planes in (([p[1], *p[2:6]], WING), ([p[5], *p[6:], p[0], p[1]], MAIN)):
        rim = list(orient(Polygon(loop)).exterior.coords)
        for a, b in zip(rim, rim[1:]):
            facade(mesh, a, b, planes, lod, sides.get(frozenset((a, b))))
