"""Two gabled volumes at the Rocky Hill Road corner, Hadley. LOOKS UNPROVEN.

MEASURED  Low west range, connector and higher east ridge from the scan.
FOUND     MassGIS 2025 shows the grey roofs, pale central connector, two
          small west roof projections and south-side paving.
INFERRED  Approach from the south yard. The record does not identify a use.
MADE UP   Door locations, trim, wall cladding and window arrangement.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_hadley_route9_middle_house import gable, wall
from old_campus_common import turned

from cloud_survey_24_common import shed_slab, siding_palette

NAME = "cloud_survey_24_ma_110773_901093"
IDS = ["ma-110773_901093"]
GREY = "#898a80"
PALE = "#c5c5b9"


def row(centers, low=.94, high=2.14, width=1.03):
    return tuple((x,width,low,high) for x in centers)


def draw(mesh, record, lod, pieces):
    gable(mesh,-17.59,-3.29,-3.30,4.83,.79,3.48,5.88,3.52,GREY,lod,
          S=dict(wins=row((2.4,5.8,10.1)),doors=((12.75,.99),)),
          N=dict(wins=row((2.3,6.8,10.3))),
          W=dict(wins=row((1.9,6.45))))
    gable(mesh,-3.33,5.25,-3.74,4.42,.90,3.77,5.89,3.38,PALE,lod,
          N=dict(wins=row((2.4,6.7))),
          S=dict(wins=row((2.2,6.2)),doors=((4.1,1.03),)))
    gable(mesh,4.31,14.18,-5.46,4.91,-.69,6.38,9.81,6.56,"#a7a78a",lod,
          N=dict(wins=row((2.08,5.26,7.93))+row((2.08,5.26,7.93),3.54,4.82)),
          E=dict(wins=row((2.46,7.3))+row((2.46,7.3),4.36,5.55)),
          S=dict(wins=row((2.1,7.8))+row((2.1,7.8),4.46,5.66),
                 doors=((5.00,1.04),)))
    # Pale low roof at the edge of the south yard.
    west,east,a,b=3.71,14.88,-7.24,-5.40
    shed_slab(mesh,[(west,a,3.71),(east,a,3.71),(east,b,4.18),(west,b,4.18)],PALE,lod)
    wall(mesh,(west,a),(west,b),[(0,3.71),(b-a,4.18)],lod)
    mesh.box(west+.07,east-.06,a+.05,b,-.29,.13,"concrete","#9e9789","d")
    for x in (4.2,7.0,10.2,14.59):
        mesh.box(x,x+.13,a+.12,a+.27,.13,3.69,"paint","#d2ccbd","du")
    if not lod:
        mesh.box(9.43,11.2,a-.40,a+.06,-.12,.04,"stone","#9d9585","d")

    shed_slab(mesh,[(14.14,-5.78,4.15),(15.12,-5.78,3.78),
               (15.12,.08,3.78),(14.14,.08,4.15)],PALE,lod)
    wall(mesh,(15.12,-5.78),(15.12,.08),[(0,3.76),(5.86,3.76)],lod)
    wall(mesh,(14.14,-5.78),(15.12,-5.78),[(0,4.15),(.98,3.78)],lod)
    wall(mesh,(15.12,.08),(14.14,.08),[(0,3.78),(.98,4.15)],lod)

    # Two small south-facing dormers identified in the aerial.
    for x in (-12.8,-7.0):
        y,back,z,ridge=-2.18,-.19,4.80,5.68
        wall(mesh,(x-.68,y),(x+.68,y),[(0,z),(.68,ridge),(1.36,z)],lod,
             wins=((.68,.56,4.31,4.94),))
        a,b=x-.68,x+.68
        mesh.poly([(a,y,4.02),(a,y,z),(a,back,z)],"clapboard",PALE)
        mesh.poly([(b,y,4.02),(b,back,z),(b,y,z)],"clapboard",PALE)
        mesh.poly([(a-.035,y-.06,z),(x,y-.06,ridge),(x,back,ridge),
                   (a-.035,back,z)],"roof_asphalt",GREY)
        mesh.poly([(x,y-.06,ridge),(b+.035,y-.06,z),(b+.035,back,z),
                   (x,back,ridge)],"roof_asphalt",GREY)


draw.angle = 9.6
build = siding_palette(turned(draw), "#cec8b5")
