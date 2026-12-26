"""Connected roof complex off Old River Drive. LOOKS UNPROVEN.

MEASURED: The western gable, higher connecting ridge, east cross gable,
and low south projection have separate scan planes.
FOUND: MassGIS 2025 shows the drive court and gray roofs, including a darker
western wing and a pale roof facing the court.
INFERRED: The southern court is the approach. Current use is unconfirmed.
MADE UP: Wall cladding, door and window openings, and low service details.
"""
import math
import sys
from pathlib import Path

from shapely.geometry import LineString, Point, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import split

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, q, wall

NAME = "cloud_survey_12_ma_112061_907332"
IDS = ["ma-112061_907332"]
WEST = ((.128, -.61, 8.252), (-.149, .632, 10.840))
LINK = ((.138, -.642, 11.061), (-.146, .676, 4.739))
CROSS = ((.624, .139, -8.455), (-.625, -.133, 27.119))
SOUTH = ((.633, .143, 11.781), (-.622, -.132, 2.020))
SHED = (-.011, .113, 2.974)
ROOF = ("#7e8288", "#a09f95", "#90948b", "#747a76", "#6b6c62")
SIDING = ("#8a8476", "#aba793", "#9e9d8a", "#85806f", "#969480")
TRIM = "#bfb8a5"


def z(plane, p):
    a, b, c = plane
    return a*p[0] + b*p[1] + c


def divider(a, b):
    dx, dy, c = (p-q for p, q in zip(a, b))
    if abs(dx) > abs(dy):
        return LineString([(-(dy*y+c)/dx, y) for y in (-70, 70)])
    return LineString([(x, -(dx*x+c)/dy) for x in (-100, 100)])


def roof_at(i, p):
    if i == 4:
        return SHED
    if i == 2:
        return max((roof_at(1, p), min(CROSS, key=lambda plane: z(plane, p))),
                   key=lambda plane: z(plane, p))
    return min((WEST, LINK, CROSS, SOUTH)[i], key=lambda plane: z(plane, p))


def partition(shape, lines):
    parts = [shape]
    for line in lines:
        parts = [piece for part in parts for piece in split(part, line).geoms]
    return parts


def facade(mesh, a, b, za, zb, i, lod):
    def draw(f, span):
        top = min(za, zb)
        ground = (-.65, -.91, -1.32, -.61, -1.08)[i]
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
                elif top > base+2.05:
                    ops.append(W(center, min(1.22, span/count*.6), base+.83, base+1.95,
                                 bars=(1, 0), frame=TRIM, depth=.13, head=None))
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
    west_cut = divider((1, .19, 8.6), (0, 0, 0))
    cross_cut = divider((1, .19, -18.3), (0, 0, 0))
    south_cut = divider((.19, -1, -11.75), (0, 0, 0))
    shed_cut = divider((-.19, 1, -1.65), (0, 0, 0))
    all_planes = WEST + LINK + CROSS + SOUTH + (SHED,)
    lines = [west_cut, cross_cut, south_cut, shed_cut]
    lines.extend(divider(a, b) for j, a in enumerate(all_planes) for b in all_planes[j+1:]
                 if (a[0], a[1]) != (b[0], b[1]))

    def kind(p):
        x, y = p
        if x > 10.9 and y-.19*x < 1.65 and x+.19*y < 22.0:
            return 4
        if x > -10.3 and y-.19*x < -11.75 and x < -2:
            return 3
        if x+.19*y < -8.6 or (y-.19*x < -2.8 and x < -3):
            return 0
        return 2 if x+.19*y > 18.3 else 1

    lines.append(divider((1, 0, -10.3), (0, 0, 0)))
    lines.append(divider((1, 0, 2), (0, 0, 0)))
    lines.append(divider((1, 0, 3), (0, 0, 0)))
    lines.append(divider((-.19, 1, 2.8), (0, 0, 0)))
    lines.append(divider((1, 0, -10.9), (0, 0, 0)))
    lines.append(divider((1, .19, -22), (0, 0, 0)))
    # Merge cells on the same physical plane before laying out the walls.
    from shapely.ops import unary_union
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
            if not outline.covers(Point(p_out)):
                continue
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
