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
from old_campus_common import W, bx, face, q, wall

NAME = "cloud_survey_28_ma_112014_903115"
IDS = ["ma-112014_903115"]

SIDING = "#e5dfcd"
TRIM = "#f5efdf"
STONE = "#8a8174"
SHUTTER = "#52654f"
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
                for low, high, width in [(1.01, 2.42, .91)] + (
                    [(2.89, 4.19, .84)] if upper and top > 4.28 else []
                ):
                    ops.append(W(x, width, low, high, bars=(3, 2), head=None,
                                 sill=False, frame=TRIM))
                    if not lod:
                        left, right = x-width/2, x+width/2
                        for jamb in (left-.075,right):
                            bx(frame,jamb,jamb+.075,.006,.042,low,high,TRIM,"wood")
                        bx(frame,left-.075,right+.075,.006,.052,low-.053,low,TRIM,"wood")
                        bx(frame,left-.075,right+.075,.006,.042,high,high+.067,TRIM,"wood")
                        for shutter in (left-.335,right+.081):
                            bx(frame,shutter,shutter+.25,.011,.045,low+.026,
                               high-.023,SHUTTER,"wood")
            if entry:
                x = entry * span
                ground = .29 if span > 13 else .16
                head = ground+2.12
                ops.append(W(x,1.0,ground,head,door=True,frame=TRIM,leaf="#793f31"))
                bx(frame,x-.76,x+.76,.015,.58,-.36,ground-.018,STONE,"stone")
                if ground > .2:
                    bx(frame,x-.73,x+.73,.58,.87,-.37,ground-.17,STONE,"stone")
                    bx(frame,x-.67,x+.67,.015,.30,head+.17,head+.29,TRIM,"wood")
                    if not lod:
                        for post in (x-.59,x+.50):
                            bx(frame,post,post+.09,.014,.070,ground,head+.28,TRIM,"wood")
                if not lod:
                    bx(frame,x+.66,x+.77,.005,.17,ground+1.63,ground+1.87,"#48413a","metal")
                q(frame,0,x-.51,-.55,.34,.013,STONE,"stone")
                q(frame,x+.51,span,-.55,.34,.013,STONE,"stone")
            else:
                q(frame,0,span,-.55,.34,.013,STONE,"stone")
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
        frozenset((p[3], p[4])): (.48, (.11, .26, .72, .87), False),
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
