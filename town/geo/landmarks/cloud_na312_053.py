"""Leverett cross gable. MEASURED 3DEP slopes, north return and lower south end.
FOUND dark roofing and west approach in MassGIS 2025 (link in research).
INFERRED dwelling. MADE UP clapboards, bays, doors and lights.
"""
import math
import os
import shapely as sh
from kit import module
from mesh import Mesh

joinery = module(os.path.join(os.path.dirname(__file__), "cloud_na312_066.py"))
gable, valley, half = joinery.gable, joinery.valley, joinery.half

NAME = "leverett_cross_gable"
IDS = ["na312-053"]


def build(b, lod, m, pieces):
    shift = (1.096,-.775)
    p, mat = joinery.frame(b,-4.6,shift)
    wing = p.intersection(half(0,1,7.32))
    west = gable(wing.intersection(half(-1,0,.45)),(.988,0,12.60),(-.983,0,3.20))
    wing = wing.intersection(half(1,0,4.82)).intersection(half(0,-1,5.4))
    center = wing.intersection(sh.box(1.05,-12,8.62,10))
    main = gable(center,(0,.66,8.77),(0,-.654,7.63))
    main += gable(wing.difference(center),(0,.66,8.77),(0,-.656,6.43))
    dormer = gable(center.intersection(half(0,1,0)),(.975,0,2.52),(-.927,0,11.98))
    faces = valley(west,valley(main,dormer))
    faces += gable(p.intersection(half(0,-1,-7.32)),(.988,0,12.6),(-.94,0,.84))
    remaining = p.intersection(half(0,1,-5.4)).intersection(half(1,0,-.45))
    faces += gable(remaining,(0,-.65,7.64))
    joinery.roof(m,faces,mat,shift,'roof_asphalt','#42474b','clapboard','#bec1b5',2.72)
    def sash(*xs):
        return [(x,1.19,.72,1.54,'sash') for x in xs]
    bays = {0:sash(1.18),2:sash(1.3,4.2,7.3),6:sash(1.5),
            7:[(x,2.63,0,2.43,'slide') for x in (2.1,5.98)],
            8:sash(2,5.1,11.7,14.4,17.1)+[(8.45,1.08,0,2.1,'door')],
            9:sash(1.6,4),10:sash(1.75),
            11:[(x,2.24,.49,1.73,'pair') for x in (2.3,6.8,11.8)],
            12:sash(1.8,4.2,8.8)+[(6.45,.94,0,2.1,'door')]}
    for i in range(13):
        joinery.elevation(m,b,i,lod,'clapboard','#bec1b5' if i!=7 else '#a7ada3',
                          '#e5e4db','#4d625e',bays.get(i,[]),2.72)
    if lod:
        return
    detail = Mesh()
    for y in (-8.9,-2,5.9,8.2):
        detail.tube((-9.97,y,.11),(-9.97,y,3.73),.055,n=7,slot='metal',color='#b8bbb3')
    detail.box(-11.53,-9.81,-1.16,1.87,2.52,2.67,'roof_seam','#515658')
    for y in (-1,1.69):
        detail.box(-11.33,-11.18,y-.08,y+.08,.05,2.52,'wood','#dddfd4')
    detail.box(-11.55,-9.82,-1.19,1.88,-.13,.085,'concrete','#999587')
    m.add(detail,yaw=math.radians(-4.6))
