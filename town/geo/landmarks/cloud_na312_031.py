"""Three connected roofs, state north inset and mapped south steps. Fenestration inferred."""
import os
import sys
import math
import shapely as s
from shapely.affinity import rotate
from mesh import Mesh
sys.path.insert(0,os.path.dirname(__file__))
from cloud_na312_012 import plane, elevation, IRON, TRIM

NAME='cloud_na312_031'
IDS=['na312-031']


def build(b,lod,m,pieces):
    angle=-13.2
    body=Mesh()
    plan=rotate(s.Polygon(b['ring']),-angle,origin=(0,0))
    base=2.38
    wall=('clapboard','#c5c0b3')
    west=plan & s.box(-20,-9,-5.5,8)
    east=plan & s.box(.8,-9,20,8)
    link=plan & s.box(-5.5,-8,.8,8)
    def face(area,h,tone):
        plane(body,area,h,base,wall,('roof_asphalt',tone),lod)
    face(west & s.box(-20,-9,0,-1.77),lambda x,y:7.03+.62*y,'#706b68')
    face(west & s.box(-20,-1.77,0,8),lambda x,y:4.82-.63*y,'#615f5e')
    face(east & s.box(0,-9,20,-.27),lambda x,y:6.04+.75*y,'#745f57')
    face(east & s.box(0,-.27,20,8),lambda x,y:5.69-.55*y,'#5f534c')
    face(link & s.box(-10,-8,3,.04),lambda x,y:4.23+.35*y,'#989796')
    face(link & s.box(-10,.04,3,9),lambda x,y:4.27-.48*y,'#898887')
    openings={0:[(3,1.15,.86,2.09,'window')],
              1:[(t,1.06,.9,2.03,'window') for t in (2,5,10)],
              3:[(t,1.1,.85,2,'window') for t in (2,5,9,13,15)],
              4:[(2,1.12,.8,2,'window'),(6,1.12,.8,2,'window')],
              5:[(1.7,1.5,.85,2.08,'window'),(5,1,.04,2.16,'door'),(8,1.5,.85,2.08,'window')],
              7:[(3.3,2.2,.89,2.1,'window')],
              9:[(2,1,.05,2.12,'door'),(5,1.4,.91,2.08,'window'),(9.5,3.4,.05,2.19,'slide')]}
    if lod:
        openings={j:bays[::2] for j,bays in openings.items()}
    body.box(-11.5,-10.9,-1.55,-.94,5,6.46,'brick','#775446')
    body.box(-11.57,-10.83,-1.62,-.87,6.46,6.59,'concrete',TRIM)
    edge=list(plan.exterior.coords)
    for j,line in enumerate(zip(edge,edge[1:])):
        elevation(body,line,base,wall,openings.get(j,[]),lod)
    m.add(body,yaw=math.radians(angle))
