"""Gabled house and linked wings near Middle Street, Hadley. LOOKS UNPROVEN.

MEASURED  Four main gables, a low link, and footprint from the scan.
FOUND     MassGIS 2025: charcoal roof, pale edges, stepped rear wings.
INFERRED  Main entrance near the east end from the record and approach.
MADE UP   Openings, window trim, wall finish and entry hardware.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_hadley_route9_middle_house import gable
from mesh import Mesh
from old_campus_common import bx, face

from cloud_survey_24_common import siding_palette

NAME = "cloud_survey_24_ma_110103_900545"
IDS = ["ma-110103_900545"]
CHARCOAL = "#6a6b68"
MID = "#777673"


def windows(centers, z0=.88, z1=2.14, width=.94):
    return tuple((x,width,z0,z1) for x in centers)


def build(record, lod, mesh, pieces):
    gable(mesh,-17.46,-6.99,-9.04,1.99,-4.19,5.62,8.49,5.14,CHARCOAL,lod,
          S=dict(wins=windows((2.1,7.9),3.43,4.65)),
          N=dict(wins=windows((2.0,5.4,8.3))+windows((2.0,5.4,8.3),3.40,4.65)),
          W=dict(wins=windows((2.3,8.0))+windows((2.3,8.0),3.4,4.68)))
    gable(mesh,-7.02,2.95,-1.63,4.62,1.14,4.34,5.73,3.28,CHARCOAL,lod,
          N=dict(wins=windows((2.5,6.7))),
          S=dict(wins=windows((2.3,7.5)),doors=((4.9,.92),)))
    gable(mesh,2.94,9.33,-3.65,3.13,-.07,3.42,4.97,3.63,MID,lod,
          S=dict(wins=windows((1.7,4.6),.78,1.99)))
    wing = Mesh()
    gable(wing,3.14,10.65,-9.32,-1.48,-5.98,4.02,5.55,3.57,CHARCOAL,lod,
          N=dict(wins=windows((1.7,5.0))),S=dict(wins=windows((2.8,5.4))),
          E=dict(wins=windows((2.3,5.7)),doors=((4.1,.95),)))
    mesh.add(wing,yaw=math.pi/2)
    gable(mesh,8.93,18.04,-4.76,3.17,-.96,5.23,7.25,5.16,CHARCOAL,lod,
          N=dict(wins=windows((2.1,6.9))+windows((2.1,6.9),3.29,4.46)),
          S=dict(wins=windows((2.1,6.9))+windows((3.3,6.9),3.29,4.46)),
          E=dict(wins=windows((1.62,6.35))+windows((2.1,5.8),3.18,4.49),
                 doors=((3.73,1.04),)))
    if not lod:
        def front(frame,length):
            bx(frame,2.99,4.47,0,.42,-.23,.04,"#91877e","stone","d")
            bx(frame,3.08,4.38,0,.27,.04,.19,"#9c9184","stone","d")
            bx(frame,4.39,4.55,0,.16,1.75,1.99,"#5c5243","metal","")
        face(mesh,(18.04,-4.76),(18.04,3.17),front)


build = siding_palette(build, "#cdc1a9")
