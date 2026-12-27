"""Paddock barn. Measured crossing at the south end and lower outer bay. Stall lights inferred."""
import os
import sys
import math
import shapely as s
from shapely.affinity import rotate
from mesh import Mesh
sys.path.insert(0,os.path.dirname(__file__))
from cloud_na312_012 import plane, elevation, IRON, TRIM

NAME='cloud_na312_043'
IDS=['na312-043']


def build(b,lod,m,pieces):
    angle=74
    body=Mesh()
    plan=rotate(s.Polygon(b['ring']),-angle,origin=(0,0))
    wall=('board_batten','#844339')
    roof=('roof_seam','#959a9f')
    base=2.4
    def face(area,h):
        plane(body,plan & area,h,base,wall,roof,lod)
    # Intersect the main east pitch with the return gable in two valleys.
    east=s.box(-26,-11.45,26,1.96)
    cross=s.Polygon([(-23,-11.45),(-12.9,-11.45),(-12.9,-4.62),
                     (-18.25,.5),(-23,-4.3)])
    face(s.box(-26,1.96,26,10),lambda x,y:7.76-.49*y)
    face(east-cross,lambda x,y:5.84+.49*y)
    face(cross & s.box(-26,-12,-18.25,2),lambda x,y:14.85+.48*x)
    face(cross & s.box(-18.25,-12,0,2),lambda x,y:-2.67-.48*x)
    face(s.box(-26,-13.75,0,-11.45),lambda x,y:-1.02-.35*y)
    face(s.box(-26,-20,0,-13.75),lambda x,y:8.75+.36*y)
    openings={0:[(4,1.05,.05,2.16,'door')],
              1:[(3,1.2,1,2,'window'),(8,1.2,1,2,'window')],
              2:[(t,1.35,1.03,2.09,'window') for t in (3,7,11,15)]+
                [(18.9,2.8,.05,2.22,'slide')]+
                [(t,1.35,1.03,2.09,'window') for t in (23,27,31,35)],
              3:[(5.8,3.7,.05,2.22,'slide')],
              4:[(4,1,.06,2.1,'door')]+[(t,1.1,1.15,2.04,'window') for t in (10,15,20,25,30,35,40)],
              5:[(5.8,3.7,.05,2.22,'slide'),(17,1.05,.05,2.16,'door')]}
    # Small projecting cover midway along the yard side.
    body.extrude([(-5.6,3.24),(-2.1,4.95),(-2.1,5.2),(-5.6,4.48)],4.3,6.7,*roof)
    if lod:
        openings={j:[bay for bay in bays if bay[-1]!="window"] for j,bays in openings.items()}
    edge=list(plan.exterior.coords)
    for j,line in enumerate(zip(edge,edge[1:])):
        elevation(body,line,base,wall,openings.get(j,[]),lod)
    m.add(body,yaw=math.radians(angle))
