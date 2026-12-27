"""Sunderland field shed. Rust roof from above, measured twin pitches.
Inferred weathered vent boards, tracks and end doors."""
import os
import sys
import math
import shapely as s
from shapely.affinity import rotate
from mesh import Mesh
sys.path.insert(0,os.path.dirname(__file__))
from cloud_na312_012 import plane, elevation, IRON, TRIM

NAME='cloud_na312_015'
IDS=['na312-015']


def build(b,lod,m,pieces):
    angle=-15.1
    body=Mesh()
    plan=rotate(s.Polygon(b['ring']),-angle,origin=(0,0))
    wall=('board_batten','#786053')
    base=3.98
    roof=('roof_seam','#77534a')
    plane(body,plan & s.box(-30,-8,30,-.88),lambda x,y:7.97+.61*y,base,wall,roof,lod)
    plane(body,plan & s.box(-30,-.88,30,8),lambda x,y:6.89-.62*y,base,wall,roof,lod)
    openings={0:[(4.4,4.1,.06,3.64,'slide')],2:[(4.5,4.1,.06,3.64,'slide')],
              3:[(7,1.18,.05,2.28,'door'),(37.5,3.6,.06,3.35,'slide')]}
    if not lod:
        # Hinged vertical air boards set between the two long girts.
        for side in (-1,1):
            for x in range(-25,26):
                if side<0 and (abs(x+18.7)<1 or abs(x-11.8)<2.5): continue
                y=side*(4.54-.001*x)
                body.box(x-.14,x+.14,y-.05,y+.05,.35,3.78,'wood','#594538')
                for z in (.61,3.42):
                    body.box(x-.18,x+.18,y-.065,y+.065,z,z+.057,'metal',IRON)
    edge=list(plan.exterior.coords)
    for j,line in enumerate(zip(edge,edge[1:])):
        elevation(body,line,base,wall,openings.get(j,[]),lod)
    m.add(body,yaw=math.radians(angle))
