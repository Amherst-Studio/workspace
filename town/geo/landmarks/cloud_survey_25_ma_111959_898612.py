"""Solar-roofed Moody Bridge Road residence, Hadley.

MEASURED: high east-west ridge with two pitches, three lower north roof
sections and a small south-facing wing. FOUND: 2023 and 2025 MassGIS
aerials show light roofs and distinct dark panel banks. INFERRED: siding,
openings and entry details. LOOKS UNPROVEN.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapely.geometry import Point

from cloud_survey_25_common import emit, height, projected_zone, solar

NAME = "cloud_survey_25_ma_111959_898612"
IDS = ["ma-111959_898612"]
AXIS = (.995,.0998)
FINISH = dict(wall="#929d9b", trim="#dcd9cd", sash="#d0d1c9", door="#505858")


def build(record,lod,mesh,pieces):
    # Domains are in axes parallel and perpendicular to the long wall.
    wings = (
        ((-21,12.7,21,23),((.6289,.1621,2.4033),(-.6454,-.1239,9.0223))),
        ((-21,2.80,21,12.7),((.6594,.0633,5.4421),(-.6151,-.0827,8.8334))),
        ((-4.20,-.49,21,2.80),((.6823,-.0233,5.1371),(-.2784,.0278,5.5284))),
        ((-21,-12.0,-4.58,-.49),((-.0886,.7675,14.9103),(.0759,-.8332,5.8612))),
        ((-4.58,-10.60,21,-.49),((.0366,-.2778,8.7132),(-.0261,.2409,12.1043))),
        ((2.31,-23,21,-10.45),((.655,.066,1.80),(-.658,-.066,8.84))),
        ((-21,-12.0,-4.58,-10.60),((-.0886,.7675,14.9103),(.0759,-.8332,5.8612))),
    )
    panels = emit(mesh,record,lod,[(projected_zone(area,AXIS),planes) for area,planes in wings],
                  FINISH,{
                      0:[(1.3,3.3,.85,2.37),(9.5,11.6,.84,2.42),(6.3,8,4.15,5.62)],
                      2:[(1.65,3.8,.88,2.31)], 5:[(2.6,4.5,.82,2.37)],
                      9:[(2.4,4.3,1.01,2.37),(6.1,7.9,1.0,2.38)],
                      12:[(1.25,2.42,1.02,2.36),(5.7,7,1.05,2.4)],
                      15:[(7.2,8.7,.8,2.42),(9.4,11.0,.8,2.42)],
                      17:[(1.6,3.72,.9,2.44),(5.9,7.4,4.25,5.62)]},
                  {15:(4.7,),3:(5.0,),0:(5.2,)}, "#c7cbc8","roof_seam","board_batten")
    solar(mesh,panels,AXIS,[(-9.56,-10.08,4,3),(-3.85,-10.05,5,3),(1.65,-9.85,3,2),
                            (-9.40,-5.25,4,2),(1.88,-5.30,3,2)],lod)
    x,y = 1.3,8.8
    z = max(height(p,(x,y)) for footprint,p in panels if footprint.buffer(.002).covers(Point(x,y)))
    mesh.box(x-.20,x+.20,y-.27,y+.27,z-.18,z+.38,"metal_panel","#676f6c","d")
