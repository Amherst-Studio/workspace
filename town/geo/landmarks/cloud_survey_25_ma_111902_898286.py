"""Grand Oak Farm Road building on a two-family residential record.

MEASURED: five roof planes in the scan and rising ground on the west.
FOUND: MassGIS 2025 and 2023 aerials show the broad gray roof, two projecting
stacks on the west and a clear drive at the south gable.
INFERRED: siding, stack material and residential openings. LOOKS UNPROVEN.
"""
import math
import os
import sys

import shapely
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_west_condos_rows_common import bar, beam, done, door, lamp, slab, stoop, wall

NAME = "cloud_survey_25_ma_111902_898286"
IDS = ["ma-111902_898286"]
PALETTE = dict(wall="#c8bb9e", trim="#e4dbc3", sash="#ddd7c7", door="#50544c")
PLANES = (
    (1.5989, -.3704, 18.5531),
    (.5105, -.1167, 10.833),
    (-.4697, .1131, 7.7091),
    (-1.6437, .388, 8.6712),
    (-.3033, .0781, 5.6291),
)


def level(plane, p):
    a, b, c = plane
    return a*p[0] + b*p[1] + c


def joint(west, east, y):
    return ((east[1]-west[1])*y + east[2]-west[2]) / (west[0]-east[0])


def limits(y):
    return [-30, *(joint(a, b, y) for a, b in zip(PLANES, PLANES[1:])), 30]


def roof_height(point):
    x, y = point
    for plane, right in zip(PLANES, limits(y)[1:]):
        if x <= right:
            return level(plane, point)
    raise ValueError("point outside roof bands")


def wall_profile(a, b):
    profile = [(0, roof_height(a)), (math.dist(a,b), roof_height(b))]
    for left, right in zip(PLANES, PLANES[1:]):
        qa, qb = a[0]-joint(left,right,a[1]), b[0]-joint(left,right,b[1])
        if qa*qb < 0:
            t = qa/(qa-qb)
            p = tuple(x + t*(y-x) for x, y in zip(a,b))
            profile.append((math.dist(a,p), roof_height(p)))
    return sorted(profile)


def build(record, lod, mesh, pieces):
    ring = record["ring"]
    footprint = Polygon(ring)
    for i, plane in enumerate(PLANES):
        lower, upper = limits(-26), limits(26)
        band = Polygon([(lower[i],-26),(lower[i+1],-26),(upper[i+1],26),(upper[i],26)])
        for tri in shapely.constrained_delaunay_triangles(footprint.intersection(band)).geoms:
            if tri.area > .0001:
                mesh.poly([(*p,level(plane,p)) for p in orient(tri).exterior.coords[:-1]],
                          "roof_asphalt", "#999a95" if i != 3 else "#8d908b")

    openings = (
        [(3,4,1.05,2.48),(9.7,10.7,1.05,2.48),(16,17,1.05,2.48)],
        [(1.6,2.8,1.0,2.38),(14.2,15.4,1.0,2.38),(6.5,7.52,4.2,5.45)],
        [(2,3.05,1.1,2.5),(10.4,11.5,1.1,2.5),(17.7,18.8,1.1,2.5)],
        [(2.3,3.5,1.05,2.45),(8.5,9.8,1.05,2.45),(14.1,15.2,1.05,2.45)],
    )
    for i, start in enumerate(ring):
        end = ring[(i+1)%len(ring)]
        doors = (4.5, 12.7) if i == 1 else (14.1,) if i == 2 else ()
        rim = wall_profile(start,end)
        edge = wall(mesh,start,end,-.66,rim,PALETTE,lod,
                    wins=openings[i],holes=[(u-.46,u+.46,.22,2.32) for u in doors],k=i)
        for u in doors:
            door(edge,u,.22,PALETTE,lod)
            if not lod:
                stoop(edge,u,0,.22,-.12,1.28,lod)
                lamp(edge,u+.67,2.41)
                if i==1:
                    slab(edge,[(u-.72,-.72,2.64),(u+.72,-.72,2.64),
                               (u+.72,0,2.85),(u-.72,0,2.85)],
                         "#999a95",lod,t=.075,edge=PALETTE["trim"])
                    for b in (u-.55,u+.55):
                        beam(edge,(b,-.51,2.58),(b,-.04,2.39),.065,.07,PALETTE["trim"])
        if not lod:
            length = math.dist(start,end)
            for u in (.15,length-.15):
                bar(edge,u-.042,u+.042,-.4,roof_height(start if u<1 else end)-.13,0,.08,
                    PALETTE["trim"],"metal")
        for (s0,z0),(s1,z1) in zip(rim,rim[1:]):
            if s1-s0>.08:
                beam(edge,(s0+.019,-.148,z0-.065),(s1-.019,-.148,z1-.065),
                     .334,.126,PALETTE["trim"])
        done(mesh,edge)

    for x,y in ((-4.8,3.1),(-6.6,-5.7)):
        z = roof_height((x,y))
        mesh.box(x-.26,x+.26,y-.29,y+.29,z-.28,z+.7,"brick","#80766e","d")
        mesh.box(x-.31,x+.31,y-.34,y+.34,z+.7,z+.81,"concrete","#b2aca1","d")
