"""West Street house with pale service wings, Hadley. LOOKS UNPROVEN.

MEASURED  Section and joins from the state scan.
FOUND     MassGIS 2025 shows two dark skylights on the tall east roof,
          white roofs on both western volumes and a lower south shed roof.
INFERRED  East entrance from the parcel approach and record front.
MADE UP   Trim, wall siding, window pattern and service doors.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_hadley_route9_middle_house import gable, wall
from mesh import Mesh
from old_campus_common import turned

from cloud_survey_24_common import shed_slab, siding_palette

NAME = "cloud_survey_24_ma_109535_900287"
IDS = ["ma-109535_900287"]
LIGHT = "#cecec4"
GREY = "#95978e"


def row(positions, height=.95, head=2.15, width=1.03):
    return tuple((x,width,height,head) for x in positions)


def pale_gable(mesh, *args, **kwargs):
    wing = Mesh()
    gable(wing,*args,**kwargs)
    wing.f = [(p,"roof_seam" if material=="roof_asphalt" else material,color,smooth)
              for p,material,color,smooth in wing.f]
    mesh.add(wing)


def shed(mesh, west, east, south, north, low, high, lod, color, doors=()):
    width = east-west
    depth = north-south
    wall(mesh,(west,south),(east,south),[(0,low),(width,low)],lod,doors=doors)
    wall(mesh,(east,south),(east,north),[(0,low),(depth,high)],lod)
    wall(mesh,(west,north),(west,south),[(0,high),(depth,low)],lod)
    shed_slab(mesh,[(west,south,low),(east,south,low),(east,north,high),
               (west,north,high)],color,lod)


def draw(mesh, record, lod, pieces):
    pale_gable(mesh,-16.14,-6.14,-7.51,1.21,-3.15,5.05,8.66,5.33,LIGHT,lod,
                W=dict(wins=row((2.2,5.8))),N=dict(wins=row((3.1,6.9),3.25,4.55)))
    shed(mesh,-16.05,-6.19,-11.69,-7.36,3.69,5.12,lod,GREY,((4.8,1.14),))
    pale_gable(mesh,-7.02,5.26,-1.59,6.43,2.00,4.18,5.83,3.72,LIGHT,lod,
                S=dict(wins=row((2.6,7.0,10.0))),N=dict(wins=row((3.5,8.6))))
    pale_gable(mesh,5.20,10.53,-1.62,4.54,1.43,4.26,5.63,4.13,LIGHT,lod,
                S=dict(doors=((2.6,.94),)))
    gable(mesh,10.39,19.28,-2.19,6.63,2.52,6.38,9.93,6.46,"#919480",lod,
          N=dict(wins=row((2.0,6.4))+row((2.0,6.4),3.52,4.84)),
          S=dict(wins=row((2.4,6.49),3.39,4.81)),
          E=dict(wins=row((1.7,6.75))+row((1.7,6.75),4.44,5.68),
                 doors=((4.20,1.0),)))
    for x in (12.66,16.62):
        lo, hi = 3.65, 4.38
        h = lambda v: 9.96-(v-2.52)*(9.93-6.46)/(6.63-2.52)+.05
        mesh.poly([(x-.31,lo,h(lo)),(x+.31,lo,h(lo)),(x+.31,hi,h(hi)),
                   (x-.31,hi,h(hi))],"glass","#515654")

    # East porch is under the short light edge visible in the aerial.
    shed_slab(mesh,[(19.17,-1.11,4.28),(20.76,-1.11,3.96),(20.76,6.50,3.96),
               (19.17,6.50,4.28)],GREY,lod)
    mesh.box(19.24,20.58,-.95,6.35,-.31,.07,"stone","#a0988c","d")
    for y in (-.80,1.25,4.36,6.16):
        mesh.box(20.43,20.57,y,y+.14,.07,3.90,"paint","#d5ccba","du")
    if not lod:
        mesh.box(20.56,20.89,1.54,4.10,-.17,.04,"stone","#9b9489","d")


draw.angle = 3.7
build = siding_palette(turned(draw), "#babcb5")
