"""Long Cape off East Plumtree Road.

MEASURED: 13.8 degree plan, three ridge heights and cross gables from lidar.
FOUND: the 2025 aerial shows the north approach and dark charcoal shingles.
INFERRED: the walk along the west wall meets the main entry. Sash, wall
finish, trim and entrance fittings are unverified.
"""
from math import dist
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shapely import constrained_delaunay_triangles
from shapely.geometry import Point, Polygon, box
from shapely.geometry.polygon import orient

from cloud_downtown_2_common import Body, W, bx, cells, stand, tile, trimmed
from old_campus_common import turned, uv

NAME = "East Plumtree Road Cape"
IDS = ["toa-5974"]
TRIM = "#f2ead9"
CLAP = "#d8bb79"
ROOF = "#656f71"


def draw(mesh, record, lod, pieces):
    ring = uv(record["ring"], draw.angle)
    outline = Polygon(ring).buffer(.32, join_style=2)
    tail = box(-15, -25, 15, -9.13)
    house = box(-15, -9.13, 15, 3.60)
    link = box(-15, 3.60, 15, 9.30)
    front = box(-15, 9.30, 15, 23)

    def pitch(part, axis, at, z, left, right):
        planes = [(k if axis == "u" else 0, k if axis == "v" else 0, z-k*at)
                  for k in (left, -right)]
        return Body(outline.intersection(part), planes, color=ROOF, trim=TRIM, thick=0)

    south = pitch(tail.buffer(.08), "u", -.38, 6.98, .98, 1.00)
    main = pitch(house.buffer(.08), "u", .07, 8.48, 1.01, 1.04)
    north = pitch(link.buffer(.08), "u", -.15, 7.40, .96, 1.03)
    cross = pitch(front.buffer(.08), "v", 11.94, 8.68, 1.00, .98)
    west1 = pitch(box(-7, -9.18, -1.0, -2.57), "v", -5.90, 7.82, .94, .97)
    west2 = pitch(box(-7, -3.5, -1.0, 3.66), "v", -.19, 7.90, .95, .98)
    east = pitch(box(3.7,-5.13,7,-.42), "v", -2.91, 5.58, .91, .93)
    zones = tile(ring, [
        ("south",tail,0,{"bodies":[south]}),
        ("central",house,0,{"bodies":[main,west1,west2,east]}),
        ("low link",link,0,{"bodies":[north]}),
    ], ("north",0,{"bodies":[cross]}))

    def look(zone, neighbour, length, side, start, end):
        ops = []
        north_entry = side == "N" and (start[1]+end[1])/2 > 16
        west_entry = side == "W" and min(start[1],end[1]) < -7 < max(start[1],end[1])
        if neighbour is None and length > 3.7:
            if north_entry or west_entry:
                center = length*.52 if north_entry else length*.36
                ops.append(W(center, 1.04, -.06, 2.06, door=True, frame=TRIM,
                             leaf="#59392e", glass="#4a5552", bars=(0,1), depth=.18))
            for x in [length*.14, length*.35, length*.66, length*.85] if length>11 else [length*.22, length*.78] if length>7 else [length*.49]:
                if any(o["x0"]-.58<x<o["x1"]+.58 for o in ops):
                    continue
                ops.append(W(x, 1.06, .74, 2.25, frame=TRIM, depth=.15,
                             bars=(1,2), case=TRIM))
                if side in ("S","W") or zone["name"] == "north":
                    ops.append(W(x, .95, 3.61, 4.99, frame=TRIM, depth=.14,
                                 bars=(1,1), case=TRIM))

        def details(f, span, openings):
            if lod or neighbour is not None:
                return
            if span > 3:
                trimmed(f, span, openings, TRIM, z0=.24)
            for o in openings:
                if not o.get("door"):
                    continue
                a,b = o["x0"],o["x1"]
                bx(f,a-.26,b+.26,0,.82,-.34,-.07,"#aaa297","concrete")
                bx(f,a-.19,b+.19,0,.52,-.08,.03,"#c0b8a8","stone")
                x=(a+b)/2
                lo,hi,z,ridge=a-.32,b+.32,2.30,2.74
                f.poly([(lo,-.88,z),(hi,-.88,z),(x,-.88,ridge)],"wood",TRIM)
                f.poly([(lo,0,z),(lo,-.94,z),(x,-.94,ridge),(x,0,ridge)],
                       "roof_asphalt",ROOF)
                f.poly([(x,0,ridge),(x,-.94,ridge),(hi,-.94,z),(hi,0,z)],
                       "roof_asphalt",ROOF)
                for p in (a-.22,b+.22):
                    bx(f,p-.065,p+.065,.61,.75,-.05,z,TRIM,"wood","du")
                bx(f,b+.18,b+.29,.02,.15,1.72,1.95,"#403a33","metal")
            if span > 5:
                bx(f,span-.23,span-.16,.016,.087,-.12,2.60,"#bdb7ab","metal")

        return dict(slot="clapboard", color=CLAP, ops=ops, extra=details,
                    base=(.22,"concrete","#9e9484"))

    bodies = stand(mesh,zones,lod,-.37,look)
    mesh.f[:] = [f for f in mesh.f if f[1] != "roof_asphalt"]
    for body,(a,b,c),plane in cells(bodies):
        for triangle in constrained_delaunay_triangles(plane.simplify(.002)).geoms:
            if triangle.area >= .00002:
                mesh.poly([(x,y,a*x+b*y+c) for x,y in orient(triangle).exterior.coords[:-1]],
                          body.slot,body.color)
        edge = orient(plane).exterior.coords
        for start,end in zip(edge,edge[1:]):
            mid = Point((start[0]+end[0])/2,(start[1]+end[1])/2)
            if dist(start,end) < .16 or outline.boundary.distance(mid) > .012:
                continue
            x0,y0 = start
            x1,y1 = end
            h0,h1 = a*x0+b*y0+c,a*x1+b*y1+c
            mesh.poly([(x0,y0,h0-.13),(x1,y1,h1-.13),(x1,y1,h1),(x0,y0,h0)],
                      "wood",TRIM)


draw.angle = 13.8
build = turned(draw)
