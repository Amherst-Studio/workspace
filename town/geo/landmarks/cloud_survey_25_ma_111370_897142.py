"""Long gable beside Lawrence Plain Road, Hadley.

MEASURED: two scan planes, a 38 m ridge direction and a small east projection.
FOUND: the 2023 and 2025 MassGIS aerials show a bright roof and an east drive
touching the projection while the road runs west of the long wall.
INFERRED: utility building form and door positions. LOOKS UNPROVEN.
"""
import math
import os
import sys

import shapely
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_west_condos_rows_common import bar, done, door, lamp, wall

NAME = "cloud_survey_25_ma_111370_897142"
IDS = ["ma-111370_897142"]
WEST = (.5951, .0126, 8.4313)
EAST = (-.6080, -.005, 7.0289)
FINISH = dict(wall="#a3a096", trim="#c5c4b9", sash="#b2b4a8", door="#72766c")


def height(plane, point):
    x, y = point
    a, b, c = plane
    return a*x+b*y+c


def ridge(y):
    return (-1.4024-.0176*y)/1.2031


def level(p):
    return min(height(WEST,p),height(EAST,p))


def profile(a,b):
    length = math.dist(a,b)
    heights = [(0,level(a)),(length,level(b))]
    da,db = a[0]-ridge(a[1]),b[0]-ridge(b[1])
    if da*db < 0:
        t = da/(da-db)
        p = tuple(x+t*(y-x) for x,y in zip(a,b))
        heights.insert(1,(length*t,level(p)))
    return heights


def service_door(frame,lod):
    if lod:
        bar(frame,2.64,6.74,.03,3.51,0,.014,FINISH["door"],"metal_panel")
        return
    bar(frame,2.64,6.74,.03,3.51,-.21,-.17,FINISH["door"],"metal_panel","")
    for x in (2.64,6.74):
        bar(frame,x-.078,x+.078,.02,3.57,-.17,.035,FINISH["trim"],"metal")
    bar(frame,2.56,6.82,3.48,3.62,-.17,.05,FINISH["trim"],"metal")
    for z in (.51,.99,1.47,1.95,2.43,2.91):
        bar(frame,2.72,6.67,z,z+.027,-.165,-.144,"#666b62","metal")
    bar(frame,4.51,4.86,.54,.62,-.14,-.061,"#51554f","metal")


def build(record,lod,mesh,pieces):
    ring = record["ring"]
    footprint = Polygon(ring)
    for plane,section in (
        (WEST,Polygon([(-18,-28),(ridge(-28),-28),(ridge(28),28),(-18,28)])),
        (EAST,Polygon([(ridge(-28),-28),(18,-28),(18,28),(ridge(28),28)])),
    ):
        for tri in shapely.constrained_delaunay_triangles(footprint.intersection(section)).geoms:
            if tri.area > .0001:
                mesh.poly([(*p,height(plane,p)) for p in orient(tri).exterior.coords[:-1]],
                          "roof_seam","#c1c4c0" if plane==EAST else "#c6c8c2")
    windows = {1: [(2.1,3.23,2.12,2.72)], 2: [(7.3,8.49,2.12,2.76),(21.8,23.03,2.12,2.76)],
               4: [(12.1,13.26,2.18,2.80),(22.1,23.2,2.18,2.8)]}
    for i, start in enumerate(ring):
        end = ring[(i+1)%len(ring)]
        doors = {6: 1.64, 2: 27.4}.get(i)
        holes = [(2.64,6.74,.03,3.51)] if i==3 else []
        if doors is not None:
            holes.append((doors-.46,doors+.46,.12,2.22))
        frame = wall(mesh,start,end,-.58,profile(start,end),FINISH,lod,
                     wins=windows.get(i,()),holes=holes,k=i,slot="metal_panel")
        if i==3:
            service_door(frame,lod)
        if doors is not None:
            door(frame,doors,.12,FINISH,lod,storm=False)
            if not lod:
                lamp(frame,doors+.6,2.28)
                bar(frame,doors-.57,doors+.57,-.17,.10,0,.34,"#a19e93","concrete","")
        if not lod:
            width = math.dist(start,end)
            bar(frame,0,width,-.57,.25,0,.035,"#8c8b82","concrete")
        done(mesh,frame)
