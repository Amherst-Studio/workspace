"""Whately Public Works yard garage.
MEASURED  2024 USGS 18TXN694701, pitch changes on the southeast and a short east gable.
FOUND  MassGIS orthos2023 and 2025, brown roof, apron to south, pipe near ridge.
INFERRED  Vehicle bays toward apron, block construction.
MADE UP  Bay count, paint, fenestration, service fittings.
"""
import sys
from pathlib import Path

import shapely as sh
from mesh import Mesh

sys.path.insert(0, str(Path(__file__).parent))
from cloud_na312_265 import plan, planes, gable, edge, opening

NAME = 'whately_works_yard'
IDS = ['na312-255']


def build(b,lod,m,pieces):
    land,t = plan(b,5.2)
    p = list(land.exterior.coords)
    q = Mesh()
    roof = ('roof_asphalt','#ae8362')
    wall = ('block','#b5aa91')
    trim = '#694d36'
    shed = sh.Polygon([p[0],p[1],p[6],p[7]])
    hall = land - shed
    office = hall & sh.box(7.35,-10,20,10)
    gable(q,hall & sh.box(-30,-10,7.35,10),1,-.365,6.15,.404,.404,roof,wall,trim)
    gable(q,office,1,-.365,6.15,.257,.404,roof,wall,trim)
    gable(q,shed,1,2.13,4.56,.37,.404,('roof_seam','#806f61'),wall,trim)
    q.tube((-3,.48,5.65),(-3,.48,6.98),.14,slot='metal',color='#443d38')
    front = Mesh()
    for x in (2.65,7.2,11.75,16.3,20.85):
        opening(front,lod,x,3.88,-.64,3.32,'overhead',trim,'#c5bdad')
        if not lod:
            for a in (x-2.06,x+2.06):
                front.tube((a,-.42,-.88),(a,-.42,.27),.085,slot='metal',color='#dbab43')
    opening(front,lod,26.6,1.12,-.49,2.1,'entry',trim,'#544c3c')
    for x in (24.5,28.8):
        opening(front,lod,x,1.66,.44,1.24,'light',trim,'#455861')
    if not lod:
        front.box(25.4,27.8,-1.1,.04,2.81,2.96,'metal',trim)
        for x in (25.6,27.6):
            front.tube((x,-.9,2.83),(x,-.02,3.46),.035,slot='metal',color=trim)
    edge(q,land,4,front)
    rear = Mesh()
    for x in (4,10,15,20,25):
        opening(rear,lod,x,2.4,2.14,1.0,'light',trim,'#43575d')
    opening(rear,lod,28.6,1.05,-.63,2.1,'entry',trim,'#856c51')
    if not lod:
        for x in (.28,15.5,30.55):
            rear.tube((x,-.09,-.98),(x,-.09,3.55),.065,slot='metal',color=trim)
    edge(q,land,2,rear)
    for i,x,z in [(3,5.9,3.6),(5,3,2.45),(7,1.9,2.1)]:
        end = Mesh()
        opening(end,lod,x,1.5,z,.78,'vent',trim,'#514c45')
        edge(q,land,i,end)
    m.add(q,yaw=t)
