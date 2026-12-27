"""Cross-gabled East Street house, Hadley. LOOKS UNPROVEN.

MEASURED  Main cross-gable, two links and the south wing in the scan.
FOUND     MassGIS 2025 shows the light trim, muted grey roofs, a solar
          array on the west roof and an approach from East Street.
INFERRED  South/east access from the visible drive.
MADE UP   Siding details, openings, trims and porch hardware.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_hadley_route9_middle_house import gable, wall
from mesh import Mesh
from old_campus_common import turned

from cloud_survey_24_common import shed_slab, siding_palette

NAME = "cloud_survey_24_ma_110777_900969"
IDS = ["ma-110777_900969"]
LIGHT = "#96978d"
DARK = "#7f817a"


def row(positions, low=.89, high=2.16, width=1.01):
    return tuple((x,width,low,high) for x in positions)


def cross(mesh, *args, **kwargs):
    wing = Mesh()
    gable(wing,*args,**kwargs)
    mesh.add(wing,yaw=math.pi/2)


def draw(mesh, record, lod, pieces):
    gable(mesh,-13.84,-4.64,-1.03,6.27,2.04,3.85,6.04,3.43,DARK,lod,
          N=dict(wins=row((2.0,6.3))),S=dict(wins=row((2.8,6.6))),
          W=dict(wins=row((2.2,5.0))))
    gable(mesh,-4.72,5.40,.11,6.38,2.93,4.02,5.91,3.84,LIGHT,lod,
          S=dict(wins=row((2.2,7.6)),doors=((4.81,.90),)),
          N=dict(wins=row((1.75,4.68,8.17))))
    gable(mesh,5.33,15.49,.27,8.08,3.29,6.20,9.08,6.15,DARK,lod,
          N=dict(wins=row((2.1,7.75))+row((2.1,7.75),3.48,4.71)),
          E=dict(wins=row((1.85,6.1))+row((1.85,6.1),3.45,4.76)),
          S=dict(wins=row((7.1,8.95),4.67,5.79)))
    cross(mesh,-1.22,3.67,-11.28,-5.20,-8.65,6.08,8.69,6.22,LIGHT,lod,
          W=dict(wins=row((1.4,4.6),3.38,4.68),doors=((3.06,1.04),)),
          S=dict(wins=row((2.2,5.4))))
    cross(mesh,-13.15,-.80,.57,8.67,4.00,3.38,5.31,3.21,LIGHT,lod,
          W=dict(wins=row((1.5,6.6),1.07,2.15),doors=((4.7,1.0),)),
          S=dict(wins=row((2.8,8.4))))
    wall(mesh,(11.23,-1.09),(15.66,-1.09),[(0,3.81),(4.43,3.81)],lod,
         wins=row((1.16,)),doors=((3.1,1.02),))
    wall(mesh,(15.66,-1.09),(15.66,.38),[(0,3.81),(1.47,4.53)],lod)
    shed_slab(mesh,[(11.23,-1.09,3.84),(15.66,-1.09,3.84),(15.66,.43,4.55),
               (11.23,.43,4.55)],LIGHT,lod)
    for col in range(5):
        x = -12.50+col*1.12
        a,b = -.53,1.04
        h = lambda v: 3.88+(v+1.03)*(6.04-3.85)/(2.04+1.03)+.06
        mesh.poly([(x,a,h(a)),(x+1.08,a,h(a)),(x+1.08,b,h(b)),(x,b,h(b))],
                  "glass","#354148")
    if not lod:
        mesh.box(13.69,14.91,-1.60,-1.08,-.26,.06,"stone","#9b9386","d")


draw.angle = 3.2
build = siding_palette(turned(draw), "#a9b6ba")
