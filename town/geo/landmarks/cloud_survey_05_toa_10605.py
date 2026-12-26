"""Long process building between the Amherst plant yard and Mullins Way.

MEASURED: scan roof levels at 5.1 and 8.73 m, north roof monitor
around 9.85 m and the lower loading and entry projections.
FOUND: MassGIS spring 2025 aerial shows white roof sheets, grey
monitor, discrete plant housings, three lower ends or projections,
and parking and pads facing the west utility yard.
INFERRED: contemporary wall construction, door details and windows.
"""
import math
import os
import sys

from shapely import constrained_delaunay_triangles
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, bx, face, q, turned, uv, wall

NAME = 'cloud_survey_05_toa_10605'
IDS = ['toa-10605']
ANGLE = math.degrees(.287)
LOW = 5.08
HIGH = 8.72
WALL = '#b5b2a3'
BASE = '#9e9e91'
CAP = '#dad9cc'
ROOF = '#e8e7e1'
GLASS = '#515d5e'
STEEL = '#909389'


def service(f, x, w, z, large):
    return W(x, w, z, z+(3.18 if large else 2.10), frame=CAP, glass=STEEL if large else GLASS,
             depth=.18, bars=(0, 0), head=None, sill=False)


def draw(m, b, lod, pieces):
    ring = uv(b['ring'], ANGLE)
    plan = orient(Polygon(ring))
    high = orient(plan.intersection(box(-10, -30.79, 8.44, 36.76))
                  .difference(box(-10, 28.98, -6.60, 37)))
    low = plan.difference(high)

    for geom, z in ((high, HIGH), (low, LOW)):
        for tri in constrained_delaunay_triangles(geom).geoms:
            if tri.area > .0003:
                m.poly([(*p,z) for p in list(orient(tri).exterior.coords)[:-1]], 'roof_membrane', ROOF)

    # The taller process hall rises at the joins with the two end blocks.
    for a, c in zip(high.exterior.coords, list(high.exterior.coords)[1:]):
        lines = LineString([a, c]).intersection(low.boundary)
        for segment in getattr(lines, 'geoms', (lines,)):
            if segment.geom_type != 'LineString' or segment.length < .02:
                continue
            p, t = segment.coords[0], segment.coords[-1]
            if plan.boundary.distance(segment.interpolate(.5, normalized=True)) < .025:
                continue
            if math.dist(p,a) > math.dist(t,a):
                p, t = t, p
            face(m, p, t, lambda f,L: q(f, 0, L, LOW, HIGH, 0, WALL, 'concrete'))

    # Vehicular bays go on the yard pads. The east side faces the road
    # across the grass verge, with pedestrian access at the projections.
    door_locations = {
        1: [(6.0,2.8,-.16)],
        4: [(6.1,1.14,-.04)],
        6: [(4.5,1.45,.02)],
        8: [(8.8,1.2,.06)],
        10: [(11.8,1.2,-.22)],
        13: [(6.7,3.0,-1.26)],
        16: [(3.8,2.9,-1.13)],
        18: [(5.4,3.5,-.88)],
        20: [(5.5,3.3,-.86),(18.0,1.2,-.82),(24.5,3.12,-.90)],
    }
    for i,(a,c) in enumerate(zip(ring,ring[1:]+ring[:1])):
        edge = LineString([a,c])
        L=edge.length
        cuts=[0.]
        for x in sorted(edge.project(Point(p)) for p in high.exterior.coords
                        if edge.distance(Point(p)) < .004):
            if x-cuts[-1] > .03 and L-x > .03:
                cuts.append(x)
        cuts.append(L)

        def facade(f, L):
            for first,last in zip(cuts,cuts[1:]):
                z=HIGH if high.distance(edge.interpolate((first+last)/2)) < .01 else LOW
                ops=[service(f,x-first,w,g,w>2) for x,w,g in door_locations.get(i,())
                     if first+.32<x-w/2 and x+w/2<last-.32]
                part=type(f)()
                wall(part,last-first,-1.45,z,WALL,ops,lod,'concrete')
                f.add(part,at=(first,0,0))
                if lod:
                    continue
                q(f, first,last,z-.20,z,.026,CAP,'metal_panel')
                q(f, first,last,z-1.13,z-1.01,.017,BASE,'concrete')
                for o in ops:
                    x0,x1,z0,z1=first+o['x0'],first+o['x1'],o['z0'],o['z1']
                    bx(f,x0-.14,x1+.14,.012,.22,z1+.08,z1+.19,CAP,'metal_panel')
                    if x1-x0>2:
                        if i in (16,18,20):
                            for x in (x0-.22,x1+.22):
                                f.tube((x,-.33,z0-.13),(x,-.33,z0+.95),.065,
                                       n=8,slot='metal_panel',color='#ac9557')
                        for j in range(1,11):
                            level=z0+(z1-z0)*j/11
                            q(f,x0+.1,x1-.1,level,level+.026,-.135,BASE,'metal_panel')
                    else:
                        bx(f,x1-.25,x1-.17,-.147,-.075,z0+.94,z0+.985,CAP,'metal')
                        bx(f,x0,x1,.01,.20,z0-.10,z0,BASE,'concrete','bd')
        face(m,a,c,facade)

    # Long grey monitor and individual caps lifted from the aerial.
    m.box(.65,4.52,15.15,29.26,HIGH,9.80,'metal_panel','#a7a9a0','du')
    m.box(.58,4.59,15.10,29.31,9.80,9.87,'roof_membrane','#9e9d90','d')
    for x,y,w,d,h in ((-3.4,13.1,1.44,1.25,.80),(-3.15,7.7,1.5,1.56,.79),
                      (2.61,7.02,1.1,1.42,.65),(-1.53,-.88,1.28,1.18,.70),
                      (1.00,-.84,1.07,1.29,.63),(-1.0,-14.82,1.62,1.68,.74)):
        m.box(x-w/2,x+w/2,y-d/2,y+d/2,HIGH,HIGH+h,'metal_panel',CAP,'d')
        if not lod:
            m.tube((x,y,HIGH+h),(x,y,HIGH+h+.07),.29,n=8,slot='metal_panel',color=BASE)


draw.angle=ANGLE
build=turned(draw)
