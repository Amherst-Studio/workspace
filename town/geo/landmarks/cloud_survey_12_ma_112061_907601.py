"""Long connected River Drive homestead. LOOKS UNPROVEN.

MEASURED: Western and eastern pitched roofs, two lower link sections,
and the survey's sloping ground.
FOUND: The 2025 MassGIS aerial shows the standing outline, south drive,
light lower roofs and a dark solar array above the court.
INFERRED: The main approach is from the southwest driveway.
MADE UP: The window and door spacing, exterior trim and service hardware.
"""
import math
import sys
from pathlib import Path

from shapely.geometry import LineString, Point, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import split, unary_union

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, q, wall

NAME = "cloud_survey_12_ma_112061_907601"
IDS = ["ma-112061_907601"]
WEST = ((-.100,.563,8.85), (.081,-.621,8.43))
EAST = ((-.125,.570,9.31), (.084,-.622,8.61))
LINK = ((.103,-.604,6.655),(-.103,.591,7.055))
NORTH = (.071,-.375,5.584)
LOWER = (-.042,.161,4.027)
PORCH = (-.09,.497,6.245)
ROOF = ("#b7b8ad", "#858980", "#b6b8af", "#bdbfb3", "#8d9187")
SIDING = ("#b1a68d", "#a49b83", "#aaa38b", "#b9b197", "#9f976b")
TRIM = "#d6cbb1"


def kind(p):
    x,y=p
    u=x+.18*y
    v=y-.19*x
    if u > 7.0:
        return 4 if u > 22.9 and v > 1.5 else 2
    if u < -8.0:
        return 3 if v < -4.0 and x > -25 else 0
    return 3 if v < 2.0 or v > 3.6 else 1


def roof_at(i,p):
    x,y=p
    if i == 3:
        if x+.18*y < -8.0:
            return PORCH
        return NORTH if y-.19*x > 3.6 else LOWER
    if i == 4:
        return NORTH
    return min({0: WEST,1: LINK,2: EAST}[i],key=lambda plane:z(plane,p))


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
        ground = (-.26, -.35, -.57, -.35, -.42)[i]
        base = ground + .18
        q(f, 0, span, ground-.13, base, 0, "#848078", "concrete")
        yard = b[0]-a[0] > span*.45
        ops = []
        count = max(1, round(span / 4.1))
        if span > 2.3:
            for j in range(count):
                center = span*(j+.5)/count
                if yard and j == 0 and i in (0, 1, 4) and top > base + 2.3:
                    ops.append(W(center, 1.06, base+.02, base+2.12, door=True,
                                 frame=TRIM, depth=.17, head=None))
                    if not lod:
                        bx(f, center-.69, center+.69, 0, .41, base-.13, base,
                           "#8d887b", "concrete")
                        bx(f, center-.68, center+.68, 0, .44, base+2.19, base+2.31,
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
    cuts=((1,.18,-7),(1,.18,-22.9),(1,.18,8.0),(1,0,25),(-.19,1,-1.5),
          (-.19,1,4.0),(-.19,1,-2.0),(-.19,1,-3.6))
    planes=WEST+EAST+LINK+(NORTH,LOWER,PORCH)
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


    # Dark modules visible on the southeast-facing part of the central link.
    for row in range(2):
        for column in range(6):
            x = -1.4 + column * .97
            y = 1.3 + .19 * x - row * .86
            loop = [(x,y-.79), (x+.91,y-.62), (x+.91,y+.17), (x,y)]
            if all(outline.covers(Point(p)) and kind(p) == 3 for p in loop):
                mesh.poly([(*p, z(LOWER,p)+.055) for p in loop],
                          "metal_panel", "#39454a")
