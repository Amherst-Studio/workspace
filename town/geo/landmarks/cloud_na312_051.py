"""Tall barn. Two measured pitches and shallow northeast shed. Inferred timber walls and access bays."""
import os
import sys
import math
import shapely as s
from shapely.affinity import rotate
from mesh import Mesh
sys.path.insert(0,os.path.dirname(__file__))
from cloud_na312_012 import plane, elevation, IRON, TRIM

NAME='cloud_na312_051'
IDS=['na312-051']


def build(b,lod,m,pieces):
    angle=74.3
    body=Mesh()
    plan=rotate(s.Polygon(b['ring']),-angle,origin=(0,0))
    base=2.84
    wall=('wood','#746354')
    roof=('roof_seam','#8b9097')
    shed=plan & (s.box(8.9,-12,21,-3.9)|s.box(16.53,-12,21,-2.62))
    main=plan-shed
    plane(body,main & s.box(-22,4.32,21,14),lambda x,y:10.76-.48*y,base,wall,roof,lod)
    plane(body,main & s.box(-22,-6,21,4.32),lambda x,y:6.656+.47*y,base,wall,roof,lod)
    plane(body,shed,lambda x,y:4.12+.11*y,base,wall,roof,lod)
    openings={0:[(6,3.5,.05,2.65,'slide')],
              1:[(4,1,.05,2.18,'door'),(9,1.2,1.18,2.36,'window'),
                 (15,1.2,1.18,2.36,'window'),(22,3.4,.05,2.56,'slide'),
                 (29,1.2,1.18,2.36,'window')],
              2:[(2,1.05,.05,2.2,'door'),(7,4.6,.05,2.69,'slide')],
              3:[(x,1.56,1.1,2.28,'window') for x in (3,7,11,15,19,23)],
              5:[(2.2,1,.05,2.1,'door'),(6,1.6,.94,2.2,'window')]}
    # Dark flue beside the outer edge of the low extension.
    body.tube((13,-8.8,2.9),(13,-8.8,4.82),.17,slot='metal',color=IRON)
    body.tube((13,-8.8,4.82),(13,-8.8,4.95),.25,slot='metal',color=IRON)
    # South loft hatch and a slatted high vent.
    body.box(-18.38,-18.22,2.1,5.9,3.2,5.95,"board_batten","#614d3f")
    for y in (2.1,4.,5.9):
        body.box(-18.45,-18.36,y-.06,y+.06,3.2,5.95,"wood",TRIM)
    for z in (3.18,5.95):
        body.box(-18.46,-18.34,2,6,z,z+.1,"wood",TRIM)
    for j in range(6):
        body.box(-18.47,-18.14,3.57,5.05,6.48+.11*j,6.55+.11*j,"metal",IRON)
    if lod:
        openings={j:bays[::2] for j,bays in openings.items()}
    edge=list(plan.exterior.coords)
    for j,line in enumerate(zip(edge,edge[1:])):
        elevation(body,line,base,wall,openings.get(j,[]),lod)
    m.add(body,yaw=math.radians(angle))
