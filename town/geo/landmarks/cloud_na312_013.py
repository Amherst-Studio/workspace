"""Angled drive court, high central gable, lower wrapping slopes and splayed garage. Openings inferred."""
import os
import sys
import math
import shapely as s
from shapely.affinity import rotate
from mesh import Mesh
sys.path.insert(0,os.path.dirname(__file__))
from cloud_na312_012 import plane, elevation, IRON, TRIM

NAME='cloud_na312_013'
IDS=['na312-013']


def build(b,lod,m,pieces):
    angle=-5
    body=Mesh()
    plan=rotate(s.Polygon(b['ring']),-angle,origin=(0,0))
    base=2.82
    wall=('clapboard','#b6afa2')
    roof=('roof_asphalt','#80817e')
    edge=list(plan.exterior.coords)
    garage=s.Polygon(edge[:4])
    house=s.Polygon([edge[0]]+edge[3:-1])
    def face(area,h):
        plane(body,area,h,base,wall,roof,lod)
    # Upper break runs parallel to the oblique motor court.
    high=s.Polygon([(-15,-5.97),(15,20.74),(15,30),(-15,30)])
    face(garage & high,lambda x,y:8.22+.11*x-.12*y)
    face(garage-high,lambda x,y:2.83-.54*x+.61*y)
    # Three gable dormers on the steep court slope. Profiles across the
    # drive in scan coordinates peak near u=2.7, 7.0 and 11.1 m.
    court=Mesh()
    for u in (2.7,7,11.1):
        cap=Mesh()
        cap.extrude([(-1.58,4.19),(1.58,4.19),(1.58,6.23),(0,6.97),(-1.58,6.23)],1.64,5.27,*wall)
        cap.extrude([(-1.69,6.18),(0,6.97),(1.69,6.18),(1.69,6.31),(0,7.1),(-1.69,6.31)],1.48,5.32,*roof)
        for v in (-.55,.55):
            cap.box(1.56,1.63,v-.46,v+.46,4.72,6.01,'paint',TRIM)
            cap.box(1.54,1.56,v-.38,v+.38,4.8,5.93,'glass','#455967')
            if not lod:
                cap.box(1.51,1.54,v-.38,v+.38,5.32,5.37,'paint',TRIM)
        court.add(cap,(u,0,0),math.pi/2)
    body.add(court,yaw=math.radians(40))
    core=s.box(-5.42,-11.55,1.26,-1.48)
    face(house & core & s.box(-6,-14,-1.78,2),lambda x,y:8.63+.46*x)
    face(house & core & s.box(-1.78,-14,5,2),lambda x,y:6.94-.49*x)
    skirt=house-core
    # Hipped termination at the south patio.
    south=s.Polygon([(-13,-20),(4,-20),(4,-16.5),(-5.9,-8.96),(-13,-16)])
    face(skirt & south,lambda x,y:9.44+.33*y)
    face((skirt-south) & s.box(-15,-20,-4.15,8),lambda x,y:5.75+.2*x-.02*y)
    face((skirt-south) & s.box(-4.15,-20,1.26,8),lambda x,y:4.08-.32*x+.001*y)
    face((skirt-south) & s.box(1.26,-20,5,8),lambda x,y:4.2-.1*x)
    openings={0:[(t,3.45,.06,2.55,'slide') for t in (2.45,6.55,10.65)],
              1:[(4,1.12,.9,2.2,'window')],
              2:[(t,1.04,1.18,2.27,'window') for t in (3,7,11)],
              5:[(1.75,1,.05,2.17,'door')],
              8:[(2,1.15,.9,2.22,'window'),(6,1.5,.83,2.23,'window'),
                 (10,1.13,.04,2.17,'door'),(14,1.5,.83,2.23,'window')],
              9:[(t,1.35,.84,2.2,'window') for t in (2,5.8,9.6)],
              10:[(2.7,1.55,.8,2.21,'window')],
              12:[(2,1.3,.85,2.2,'window'),(5.5,1.1,.04,2.17,'door'),(9,1.3,.85,2.2,'window')]}
    if lod:
        openings={j:bays[::2] for j,bays in openings.items()}
    edge=list(plan.exterior.coords)
    for j,line in enumerate(zip(edge,edge[1:])):
        elevation(body,line,base,wall,openings.get(j,[]),lod)
    m.add(body,yaw=math.radians(angle))
