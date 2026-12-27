"""Stepped condominium near Old Montague Road.

MEASURED: eaves, parallel ridges, raised cross gable and low driveway wing.
FOUND: MassGIS 2025 confirms the roof order and south/east drive approach.
INFERRED: the east projection serves the driveway. Wall colors, openings,
entry hardware and the garage configuration are unverified.
"""
from math import dist
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shapely import constrained_delaunay_triangles
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient

from cloud_downtown_2_common import Body, W, bx, cells, stand, tile, trimmed
from old_campus_common import turned, uv

NAME = "Old Montague Road stepped condominium"
IDS = ["toa-5879"]
TRIM = "#f1ead9"
SIDING = "#7496ad"
ROOF = "#959c99"


def draw(mesh, record, lod, pieces):
    ring = uv(record["ring"], draw.angle)
    outline = Polygon(ring).buffer(.28, join_style=2)

    def roof(part, axis, ridge, height, slope_left, slope_right):
        planes = [(k if axis == "u" else 0, k if axis == "v" else 0, height-k*ridge)
                  for k in (slope_left, -slope_right)]
        return Body(outline.intersection(part), planes, color=ROOF, trim=TRIM, thick=0)

    north = box(-12, 4.45, .53, 14)
    south = box(-10, -14, 2.00, -4.43)
    center = Polygon([(-10,-4.43), (.18,-4.43), (.17,.3), (-1.43,1.2),
                      (-1.43,4.45), (-10,4.45)])
    long_north = roof(north.buffer(.09), "u", -1.89, 8.02, .79, .84)
    long_south = roof(south.buffer(.09), "u", -.22, 8.03, .77, .83)
    tall = roof(center.buffer(.09), "v", -.36, 10.57, .98, .83)
    tall.planes.extend([(.61, 0, 12.85), (-1.23, 0, 7.38)])
    east_low = outline.difference(north.union(south).union(center)).buffer(.11).intersection(outline)
    spur = roof(east_low, "v", -.26, 4.56, .229, .249)
    east_north = Body(east_low.intersection(box(-20,4.42,20,20)),
                       [(-.25, 0, 4.37)], color=ROOF, trim=TRIM, thick=0)
    east_south = Body(east_low.intersection(box(-20,-20,20,-4.41)),
                       [(-.24, 0, 4.77)], color=ROOF, trim=TRIM, thick=0)
    west_north = roof(north.buffer(.07).intersection(box(-11,4.45,-4.38,12)),
                      "v", 8.18, 6.06, .73, .68)
    west_south = roof(south.buffer(.07).intersection(box(-9,-12.3,-2.9,-4.41)),
                      "v", -8.38, 6.10, .66, .70)

    def look(zone, neighbour, length, side, p0, p1):
        ops = []
        entry = neighbour is None and side == "S" and length > 11
        if entry:
            ops.append(W(length*.56, 1.00, .19, 2.30, door=True, frame=TRIM,
                         leaf="#78473e", bars=(1, 1), depth=.17))
        elif neighbour is None and min(p0[0], p1[0]) > 9 and side == "E" and length > 3.7:
            ops.append(W(length*.52, min(3.0, length-.5), -.14, 2.03, door=True,
                         solid=True, leaf="#d1cec4", frame=TRIM, depth=.13))
        if neighbour is None and length > 3.2:
            for x in (length*.14, length*.38, length*.73, length*.88) if length > 11 else (length*.23, length*.72) if length > 7 else (length*.49,):
                if any(o["x0"]-.65<x<o["x1"]+.65 for o in ops):
                    continue
                ops.append(W(x, 1.18, .76, 2.30, frame=TRIM, depth=.15,
                             bars=(1, 1), case=TRIM))
                if max(p0[0],p1[0]) < 9:
                    ops.append(W(x, 1.05, 3.28, 4.78, frame=TRIM, depth=.14,
                                 bars=(1, 1), case=TRIM))

        def detail(f, span, openings):
            if lod or neighbour is not None:
                return
            if span > 2.8:
                trimmed(f, span, openings, TRIM, z0=.24)
            if entry:
                door = next((item for item in openings if item.get("door")), None)
                if door:
                    a, b = door["x0"], door["x1"]
                    bx(f,a-.37,b+.37,0,.89,-.33,.16,"#a99f8d","concrete")
                    bx(f,a-.34,b+.34,.89,1.15,-.29,.07,"#b7ae9e","stone")
                    bx(f, b+.19, b+.35, 0, .14, 1.74, 1.98, "#4a4944", "metal")
                    f.extrude([(-1.04,2.53),(0,2.77),(0,2.91),(-1.04,2.67)],
                              a-.48,b+.48,"roof_asphalt",ROOF)
                    bx(f,a-.46,b+.46,.99,1.06,2.51,2.67,TRIM,"wood","b")
                    for x in (a-.24,b+.24):
                        bx(f,x-.055,x+.055,.71,.83,.16,2.59,TRIM,"wood","du")
            if span > 3.5:
                bx(f, .30, .36, .01, .09, .0, 2.95, "#a4a99e", "metal")

        return dict(color=SIDING, slot="clapboard", ops=ops, extra=detail,
                    base=(.21, "concrete", "#a49f93"))

    roofs = [long_north, long_south, tall, spur, east_north,
             east_south, west_north, west_south]
    exterior = tile(ring, [], ("house", 0, {"bodies": roofs}))
    bodies = stand(mesh, exterior, lod, -.32, look)
    inside = Polygon(ring).buffer(-.055)
    roof_cells = cells(bodies)
    if not lod:
        # Corner boards close the vertical joints where the tall mass
        # changes direction above the low driveway wing.
        for x,y,z0,z1 in ((2.07,-4.34,3.53,5.94),(.25,.28,4.43,6.7)):
            mesh.box(x-.063,x+.063,y-.063,y+.063,z0-.10,z1,"wood",TRIM,"d")
    mesh.f[:] = [f for f in mesh.f if f[1] != "roof_asphalt"]
    for body, (a, b, c), plane in roof_cells:
        for triangle in constrained_delaunay_triangles(plane.simplify(.002)).geoms:
            if triangle.area >= .00002:
                mesh.poly([(x, y, a*x+b*y+c) for x, y in orient(triangle).exterior.coords[:-1]],
                          body.slot, body.color)
        perimeter = orient(plane).exterior.coords
        for start, end in zip(perimeter, perimeter[1:]):
            length = dist(start,end)
            if length < .025:
                continue
            ux,uy = (end[0]-start[0])/length,(end[1]-start[1])/length
            nx,ny = uy,-ux
            outer = LineString([(x+.016*nx,y+.016*ny) for x,y in (start,end)])
            breaks = {0., length}
            for other in bodies:
                crossing = outer.intersection(other.poly.boundary)
                for item in getattr(crossing,"geoms",[crossing]):
                    for xy in getattr(item,"coords",()):
                        breaks.add(outer.project(Point(xy)))
            for lo,hi in zip(sorted(breaks),sorted(breaks)[1:]):
                if hi-lo < .010:
                    continue
                mid = outer.interpolate((lo+hi)/2)
                if not inside.contains(mid):
                    continue
                below = [roof for roof in bodies if roof.poly.covers(mid)]
                if not below:
                    continue
                lower = max(below,key=lambda other: other.z(mid.x,mid.y))
                d,e,f = min(lower.planes,key=lambda q:q[0]*mid.x+q[1]*mid.y+q[2])
                x0,y0 = start[0]+ux*lo, start[1]+uy*lo
                x1,y1 = start[0]+ux*hi, start[1]+uy*hi
                h0,h1 = a*x0+b*y0+c, a*x1+b*y1+c
                l0,l1 = min(h0,d*x0+e*y0+f),min(h1,d*x1+e*y1+f)
                if max(h0-l0,h1-l1) < .025:
                    continue
                wall = [(x0,y0,l0),(x1,y1,l1),(x1,y1,h1),(x0,y0,h0)]
                mesh.poly(list(dict.fromkeys(wall)),"clapboard",SIDING)
            mid = outer.interpolate(.5, normalized=True)
            if length < .16 or outline.boundary.distance(mid) > .020:
                continue
            x0,y0 = start[0]+.01*ux+.008*nx,start[1]+.01*uy+.008*ny
            x1,y1 = end[0]-.01*ux+.008*nx,end[1]-.01*uy+.008*ny
            h0,h1 = a*x0+b*y0+c, a*x1+b*y1+c
            mesh.poly([(x0,y0,h0-.12),(x1,y1,h1-.12),(x1,y1,h1),(x0,y0,h0)],
                      "wood", TRIM)


draw.angle = 7.9
build = turned(draw)
