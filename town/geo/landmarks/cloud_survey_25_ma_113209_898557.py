"""Swamp Road residence with a diagonal wing and several solar arrays.

MEASURED: the main east-west gable, north–south cross roof, and diagonal
west roof run. FOUND: MassGIS 2023 and 2025 show the angled wings, forecourt,
porch-side landscaping and dark solar rows. INFERRED: cream and ochre
clapboard, door, garage and window pattern. LOOKS UNPROVEN.
"""
import math
import os
import sys

from shapely.geometry import Point
from mesh import Mesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_survey_25_common import emit, height, projected_zone, solar

NAME = "cloud_survey_25_ma_113209_898557"
IDS = ["ma-113209_898557"]
MAIN = (.9989,.047)
DIAGONAL = (.904,.4275)
FINISH = dict(wall="#ccbc92", trim="#eee7d1", sash="#dedbc9", door="#686150")


def build(record,lod,mesh,pieces):
    wings = (
        ((-5.65,-7,22,12),MAIN,((.0577,-.8216,11.2933),(-.0547,.8179,8.4481))),
        ((-27,-8,-19.62,9),DIAGONAL,((.1793,.0514,7.4418),)),
        ((-19.62,-8,.20,9),DIAGONAL,((.3494,-.7162,10.0504),(-.3797,.7566,6.2096),
                                   (.8844,.4357,25.63))),
        ((4.5,-6.9,16.6,12),MAIN,((.9815,.0659,-.0826),(-.9725,-.0665,19.8805))),
        ((-16.3,-3.8,-9.9,4.9),DIAGONAL,((.8844,.4357,20.2544),(-.8666,-.4224,-3.62),
                                         (-.3523,.7486,6.10))),
    )
    panels = emit(mesh,record,lod,[(projected_zone(area,axis),planes) for area,axis,planes in wings],
                  FINISH,{
                      1:[(.85,2.07,1.04,2.48),(3.82,5.07,1.04,2.48)],
                      3:[(3.4,4.6,1.02,2.42),(9.6,10.78,1.04,2.48),(15.8,16.87,1.05,2.44)],
                      4:[(1.5,2.64,1.05,2.43)], 5:[(8.45,9.64,.99,2.44),(12.1,13.25,1.0,2.4)],
                      7:[(1.05,2.26,.94,2.47),(7.5,8.65,1.01,2.45),(11.70,12.9,1.01,2.47)],
                      10:[(1.6,2.91,1.04,2.42),(5.3,6.51,1.02,2.44)],
                      11:[(1.13,2.32,1.08,2.48)],13:[(1.2,2.32,1.08,2.48),(4.5,5.62,1.09,2.48)]},
                  {3:(8.03,),7:(5.02,13.85)}, "#777c77",garage=(5,3.21,7.35))
    solar(mesh,panels,MAIN,[(1.2,-.53,6,1),(12.7,-.82,4,1)],lod)
    solar(mesh,panels,DIAGONAL,[(-18.9,-2.60,3,2),(-14.20,-2.63,3,2)],lod)
    x,y=11.95,1.2
    z=max(height(plane,(x,y)) for area,plane in panels if area.buffer(.002).covers(Point(x,y)))
    mesh.box(x-.24,x+.24,y-.24,y+.24,z-.30,z+.54,"brick","#8c7463","d")
    mesh.box(x-.30,x+.30,y-.29,y+.29,z+.54,z+.65,"concrete","#b8b1a4","d")

    # The forecourt entry has a shallow hood and wood jamb brackets.
    hood = Mesh()
    hood.poly([(-.91,-.65,2.59),(.91,-.65,2.59),(.91,.05,2.81),(-.91,.05,2.81)],
              "roof_asphalt","#777c77")
    hood.poly([(-.91,.05,2.73),(.91,.05,2.73),(.91,-.65,2.51),(-.91,-.65,2.51)],
              "paint",FINISH["trim"])
    hood.box(-.92,.92,-.673,-.63,2.51,2.59,"paint",FINISH["trim"])
    for side in (-.72,.72):
        hood.box(side-.048,side+.048,-.51,.005,2.43,2.52,"paint",FINISH["trim"])
        hood.box(side-.044,side+.044,-.035,.012,2.22,2.50,"paint",FINISH["trim"])
    start,end=record["ring"][7:9]
    angle=math.atan2(end[1]-start[1],end[0]-start[0])
    mesh.add(hood,at=(start[0]+5.02*math.cos(angle),start[1]+5.02*math.sin(angle),0),yaw=angle)
