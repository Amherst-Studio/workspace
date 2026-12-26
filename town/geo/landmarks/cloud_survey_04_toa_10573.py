"""Multi-wing farmyard building. LOOKS UNPROVEN at ground level.

MEASURED: The tall cross-gable, northwest gable, long south wing and
two low appendages are separated by the lidar ridge and height breaks.
FOUND: MassGIS 2025 shows red roofs, a dark northwest roof and parking
along the east yard. INFERRED: Doors face the work yards. MADE UP:
Wall finish, door panels and fenestration.
"""
import math
from pathlib import Path
import sys

from shapely.geometry import Point, Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, q, wall

NAME = "cloud_survey_04_toa_10573"
IDS = ["toa-10573"]
ANGLE = math.radians(8.19)
C, S = math.cos(ANGLE), math.sin(ANGLE)
PANEL, TRIM, PLINTH = "#a49482", "#c2b6a6", "#8f8578"


def to_uv(x, y):
    return C*x-S*y, S*x+C*y


def to_xy(u, v):
    return C*u+S*v, -S*u+C*v


def gable(axis, ridge, peak, left, right):
    def height(u, v):
        dist = (u if axis == "u" else v) - ridge
        return peak + min(left*dist, -right*dist)
    return height


def roof_spec():
    return [
        (box(-45, 9.5, -12.05, 40), "v", 15.55, 7.83, .54, .53, "#525352"),
        (box(-12.05, 4.09, 35, 40), "v", 9.94, 11.96, .682, .593, "#a06655"),
        (box(-30, .42, -8.85, 4.09), "v", 3.15, 4.25, .40, .24, "#906653"),
        (box(-8.85, -4.07, .28, 4.09), "u", 1.0, 3.3, .075, .16, "#976454"),
        (box(-30, -12.05, 2.9, -4.07), "v", -8.04, 4.57, .62, .46, "#a46959"),
        (box(-30, -40, 35, 40), "u", 5.87, 5.68, .469, .492, "#a76a58"),
    ]


def polygons(section):
    if section.geom_type == "Polygon":
        if section.area > .001:
            yield orient(section)
    else:
        for part in getattr(section, "geoms", ()):
            if part.geom_type in ("Polygon", "MultiPolygon", "GeometryCollection"):
                yield from polygons(part)


def lines(section):
    if section.geom_type == "LineString" and section.length > .005:
        yield section
    elif section.geom_type in ("MultiLineString", "GeometryCollection"):
        for part in section.geoms:
            yield from lines(part)


def siding(mesh, a, b, z0, z1, lod):
    top = min(z0,z1)
    # East service court. A vehicle bay sits in the long lower wing.
    service = b[1]-a[1] > 9 and max(z0,z1) < 4
    people = b[1]-a[1] > 7 and max(z0,z1) > 6
    def draw(f, length):
        openings = []
        if people:
            openings.append(W(length*.46, 1.05, -.96, 1.14, door=True,
                              depth=.18, frame=TRIM, leaf="#61564b"))
        if length > 3 and not service and top > 2.5:
            for t in (.24,.72) if length > 6 else (.5,):
                openings.append(W(length*t,.94,1.32,2.28,bars=(0,1),
                                  depth=.14,frame=TRIM,head=None))
                if top > 5:
                    openings.append(W(length*t,.94,3.32,4.34,bars=(0,1),
                                      depth=.14,frame=TRIM,head=None))
        wall(f, length, -1.42, top, PANEL, openings, lod, "board_batten")
        if abs(z0-z1) > .003:
            poly = [(0,0,top),(length,0,top)]
            if z1 > top:
                poly.append((length,0,z1))
            if z0 > top:
                poly.append((0,0,z0))
            f.poly(poly, "board_batten", PANEL)
        f.poly([(0,-.049,z0-.14),(length,-.049,z1-.14),
                (length,-.049,z1),(0,-.049,z0)], "wood", TRIM)
        if people:
            x = length*.46
            bx(f,x-.65,x+.65,.01,.51,-1.16,-.97,PLINTH,"concrete")
            bx(f,x-.64,x+.64,.01,.32,1.21,1.32,TRIM,"wood")
        if service:
            x = length * .42
            q(f,x-1.65,x+1.65,-1.04,1.55,.031,"#73675b","metal_panel")
            bx(f,x-1.75,x-1.64,.02,.13,-1.04,1.55,TRIM,"metal")
            bx(f,x+1.64,x+1.75,.02,.13,-1.04,1.55,TRIM,"metal")
            bx(f,x-1.75,x+1.75,.02,.13,1.55,1.65,TRIM,"metal")
            if not lod:
                for z in (-.55,-.06,.43,.92):
                    q(f,x-1.60,x+1.60,z,z+.03,.05,"#877768","metal")
        if length > 5 and not lod:
            f.tube((.24,-.08,.18),(.24,-.08,z0-.13),.036,n=6,
                   slot="metal_panel",color=TRIM)

    face(mesh, a, b, draw)


def build(record, lod, mesh, pieces):
    footprint = orient(Polygon([to_uv(*p) for p in record["ring"]]))
    remaining = footprint
    patches = []
    for bounds, axis, ridge, peak, rise, fall, color in roof_spec():
        section = remaining.intersection(bounds)
        remaining = remaining.difference(bounds)
        h = gable(axis,ridge,peak,rise,fall)
        halves = (box(-60,-60,ridge,60),box(ridge,-60,60,60)) if axis == "u" else (
            box(-60,-60,60,ridge),box(-60,ridge,60,60))
        for half in halves:
            for p in polygons(section.intersection(half)):
                patches.append((p,h))
                mesh.poly([(*to_xy(u,v),h(u,v)) for u,v in p.exterior.coords[:-1]],
                          "roof_seam",color)

    for i,(p,h) in enumerate(patches):
        coords = list(p.exterior.coords)
        for a,b in zip(coords,coords[1:]):
            if math.dist(a,b) < .012:
                continue
            midpoint = tuple((x+y)/2 for x,y in zip(a,b))
            if footprint.boundary.distance(Point(midpoint)) < 1e-6:
                siding(mesh,to_xy(*a),to_xy(*b),h(*a),h(*b),lod)
        for other,lower in patches[:i]:
            for seam in lines(p.boundary.intersection(other.boundary)):
                for a,b in zip(seam.coords,list(seam.coords)[1:]):
                    mid = tuple((x+y)/2 for x,y in zip(a,b))
                    if abs(h(*mid)-lower(*mid)) < .005:
                        continue
                    # A CCW ring keeps its roof patch to the left of its edge.
                    before = p.exterior.project(Point(a))
                    after = p.exterior.project(Point(b))
                    if (after-before) % p.exterior.length > p.exterior.length/2:
                        a,b = b,a
                    gaps = (h(*a)-lower(*a), h(*b)-lower(*b))
                    segments = [(a,b)]
                    if gaps[0]*gaps[1] < -1e-10:
                        t = gaps[0]/(gaps[0]-gaps[1])
                        cross = tuple(x+t*(y-x) for x,y in zip(a,b))
                        segments = [(a,cross),(cross,b)]
                    for first,last in segments:
                        middle = tuple((x+y)/2 for x,y in zip(first,last))
                        if h(*middle) < lower(*middle):
                            first,last = last,first
                        low,high = sorted((h,lower),key=lambda f:f(*middle))
                        vertices = [(*to_xy(*first),low(*first)),(*to_xy(*last),low(*last))]
                        for end in (last,first):
                            if high(*end) > low(*end)+1e-5:
                                vertices.append((*to_xy(*end),high(*end)))
                        if len(vertices) >= 3:
                            mesh.poly(vertices,"board_batten",PANEL)

    if not lod:
        for v in (-19.1,-12.7,-5.5):
            x,y = to_xy(5.92,v)
            mesh.tube((x,y,5.56),(x,y,5.96),.14,n=8,slot="metal_panel",color="#92887c")
