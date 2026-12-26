"""Gooseberry Lane Colonial, 2002. LOOKS UNPROVEN.

MEASURED: A steep east gable and southern projecting gable, with lower roof
planes to the west and an exposed foundation on the hillside.
FOUND: MassGIS 2025 shows the split roof and driveway from the east.
INFERRED: The drive approaches the south-facing corner.
MADE UP: Inferred painted cladding, trim, opening layout and entry hardware.
"""
import math
import sys
from pathlib import Path

from shapely.geometry import LineString, Point, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import split, unary_union

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, q, wall

NAME = "cloud_survey_12_ma_112657_908212"
IDS = ["ma-112657_908212"]
WEST = ((.234,.024,7.096), (.116,-.224,6.345))
LINK = (.076,-.229,5.805)
EAST = ((.82,.132,3.91), (-.81,-.133,18.857))
SOUTH = ((.99,.158,14.716), (-.999,-.170,2.217))
ROOF = ("#807c70", "#897e6e", "#8b8171", "#797466", "#8b8171")
SIDING = ("#b0a48c", "#a89a83", "#b8ab93", "#aca18b", "#b0a48c")
TRIM = "#e2d4b9"


def kind(p):
    x,y=p
    if x+.16*y > 3.27:
        return 2
    if y-.145*x < -2.92 and x > -9.0:
        return 3
    if x+.15*y < -5.40:
        return 0
    return 1


def roof_at(i,p):
    if i == 1:
        return LINK
    return min({0: WEST, 2: EAST, 3: SOUTH}[i], key=lambda plane:z(plane,p))


def partition(shape, lines):
    parts = [shape]
    for line in lines:
        parts = [piece for part in parts for piece in split(part,line).geoms]
    return parts


def z(plane, p):
    a, b, c = plane
    return a*p[0] + b*p[1] + c


def divider(a, b):
    dx, dy, c = (p-q for p, q in zip(a, b))
    if abs(dx) > abs(dy):
        return LineString([(-(dy*y+c)/dx, y) for y in (-70, 70)])
    return LineString([(x, -(dx*x+c)/dy) for x in (-100, 100)])


def facade(mesh, a, b, za, zb, i, lod):
    def draw(f, span):
        top = min(za, zb)
        yard = b[0]-a[0] > span*.45
        ground = (.25, .10, .22, .43, .20)[i] if yard else -1.3
        base = ground + .18
        foundation = -.32 if yard else -2.46 if min(a[1],b[1]) > 3.1 else -1.48
        q(f, 0, span, foundation, base, 0, "#848078", "concrete")
        ops = []
        count = max(1, round(span / 4.1))
        if span > 2.3:
            for j in range(count):
                center = span*(j+.5)/count
                if yard and j == 0 and i == 2 and a[1] < -3.2 and top > base + 2.3:
                    ops.append(W(center, 1.06, base+.02, base+2.12, door=True,
                                 frame=TRIM, depth=.17, head=None))
                    if not lod:
                        bx(f, center-.69, center+.69, 0, .41, base-.13, base,
                           "#8d887b", "concrete")
                        bx(f, center-.76, center+.76, .38, .68, -.31, base-.16,
                           "#8d887b", "concrete")
                        bx(f, center-.65, center+.65, 0, .54, base+2.21, base+2.34,
                           TRIM, "wood")
                elif top > base+2.05:
                    ops.append(W(center, min(1.22, span/count*.6), base+.83, base+1.95,
                                 bars=(0, 1), frame=TRIM, depth=.13, head=None))
                if top > base+4.65 and i in (0, 2):
                    ops.append(W(center, .91, base+3.35, base+4.47, bars=(0, 1),
                                 frame=TRIM, depth=.12, head=None))
        wall(f, span, base, top, SIDING[i], ops, lod, slot="clapboard")
        if za > top+.003:
            f.poly([(0,0,top), (span,0,top), (0,0,za)], "clapboard", SIDING[i])
        if zb > top+.003:
            f.poly([(0,0,top), (span,0,top), (span,0,zb)], "clapboard", SIDING[i])
        f.poly([(0,-.035,za-.14), (span,-.035,zb-.14),
                (span,-.035,zb), (0,-.035,za)], "wood", TRIM)

    face(mesh, a, b, draw)


def build(record, lod, mesh, pieces):
    outline = Polygon(record["ring"])
    zero=(0,0,0)
    cuts=((1,.16,-3.27),(-.145,1,2.92),(1,0,9.0),(1,.15,5.40))
    planes=WEST+EAST+SOUTH+(LINK,)
    lines=[divider(c,zero) for c in cuts]
    lines.extend(divider(a,b) for j,a in enumerate(planes) for b in planes[j+1:])
    # Merge cells on the same physical plane before laying out the walls.
    grouped = {}
    for part in partition(outline, lines):
        p = tuple(part.representative_point().coords[0])
        i = kind(p)
        plane = roof_at(i, p)
        grouped.setdefault((i, plane), []).append(part)
        rim = list(orient(part).exterior.coords[:-1])
        for a, b in zip(rim, rim[1:]+rim[:1]):
            span = math.dist(a, b)
            if span < .02:
                continue
            dx, dy = b[0]-a[0], b[1]-a[1]
            x, y = (a[0]+b[0])/2, (a[1]+b[1])/2
            if outline.boundary.distance(Point(x,y)) < .004:
                continue
            p_out = (x+.002*dy/span, y-.002*dx/span)
            other = roof_at(kind(p_out), p_out)
            za, zb, la, lb = z(plane,a), z(plane,b), z(other,a), z(other,b)
            da, db = za-la, zb-lb
            if max(da,db) < .014:
                continue
            if min(da,db) < .003:
                if da < .003 and db < .003:
                    continue
                t = max(0,min(1,da/(da-db)))
                cross = (a[0]+t*dx,a[1]+t*dy,za+t*(zb-za))
                loop = [(*a,la),cross,(*a,za)] if da > db else [cross,(*b,lb),(*b,zb)]
            else:
                loop = [(*a,la),(*b,lb),(*b,zb),(*a,za)]
            mesh.poly(loop,"clapboard",SIDING[i])
    for (i, plane), cells in grouped.items():
        merged = unary_union(cells)
        parts = [merged] if merged.geom_type == "Polygon" else merged.geoms
        for part in parts:
            if part.area < .01:
                continue
            rim = list(orient(part.simplify(.012)).exterior.coords[:-1])
            mesh.poly([(*p, z(plane, p)) for p in rim], "roof_asphalt", ROOF[i])
            # Straight collinear boundary vertices are merged for façade bays.
            simplified = list(orient(part.simplify(.008)).exterior.coords[:-1])
            for a, b in zip(simplified, simplified[1:] + simplified[:1]):
                span = math.dist(a, b)
                if span < .035:
                    continue
                dx, dy = b[0]-a[0], b[1]-a[1]
                x, y = (a[0]+b[0])/2, (a[1]+b[1])/2
                za, zb = z(plane, a), z(plane, b)
                if max(outline.boundary.distance(Point(p)) for p in (a,b,(x,y))) < .008:
                    facade(mesh, a, b, za, zb, i, lod)
