"""Late-1990s Grand Oak Farm Road residence.

MEASURED: longitudinal hips, cross-gables, a lower wrap at the east.
FOUND: MassGIS 2023 and 2025 show the interlocking roof shapes, west-side
approach and the breaks between the east bays.
INFERRED: sage clapboard, garage, entrance and windows. LOOKS UNPROVEN.
"""
import os
import sys

from shapely.geometry import Point

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_survey_25_common import emit, height, projected_zone

NAME = "cloud_survey_25_ma_111760_898391"
IDS = ["ma-111760_898391"]
AXIS = (.9973,.0734)
FINISH = dict(wall="#9cae93", trim="#e6dfcb", sash="#ddd8c9", door="#626e5e")


def build(record,lod,mesh,pieces):
    # The southwest and northwest wings overlap the spine at their valleys.
    # Lower hips pick up the stepped outline on the east.
    wings = (
        ((-5.20,-13,6.25,13),((.9816,.0276,8.6816),(-.8581,-.0866,7.8618),
                              (-.069,.946,14.51),(.073,-.988,16.22))),
        ((-12,1.89,-.35,10.20),((-.068,.989,2.08),(.0368,-.9915,12.4443))),
        ((-10,-7.65,-.24,-.68),((-.067,.958,11.19),(.050,-.703,2.15))),
        ((-.25,-7.55,10.5,-1.70),((-.066,.92,11.17),(.065,-.90,3.02),(-.858,-.075,11.15))),
        ((.23,-2.70,10.8,2.68),((-.06,.76,6.66),(.05,-.77,6.72),(-.742,-.059,9.91))),
        ((-.56,2.13,8.2,4.7),((-.07,.83,2.28),(.062,-.842,7.88),(-.76,-.06,8.33))),
        ((-4.3,-14,12.5,-7.35),((-.055,.752,12.73),(.063,-.828,-2.08),
                                (-.76,-.056,10.36),(.88,.065,8.41))),
    )
    panels = emit(mesh,record,lod,[(projected_zone(area,AXIS),planes) for area,planes in wings],
                  FINISH,{
                      2:[(1.15,2.3,1.12,2.52),(5.46,6.54,1.10,2.52)],
                      3:[(2.02,3.13,1.10,2.50)],6:[(1.5,2.56,.94,2.40),(4.2,5.26,.95,2.41)],
                      9:[(1.40,2.56,.91,2.37),(9.25,10.41,.97,2.39),(11.0,12.09,.97,2.39)],
                      12:[(1.5,2.57,1.08,2.48)],14:[(.72,1.88,1.01,2.42),(2.45,3.47,1.01,2.42)],
                      18:[(1.5,2.62,1.0,2.41),(5.1,6.23,1.0,2.41)],
                      19:[(1.2,2.35,1.04,2.44),(6.2,7.35,1.04,2.44)]},
                  {2:(3.77,),14:(2.15,),19:(4.6,)}, "#939793",garage=(9,4.82,8.1))
    x,y = -1.35,-7.6
    z=max(height(p,(x,y)) for area,p in panels if area.buffer(.002).covers(Point(x,y)))
    mesh.box(x-.27,x+.27,y-.22,y+.22,z-.27,z+.58,"brick","#8c7464","d")
    mesh.box(x-.32,x+.32,y-.27,y+.27,z+.58,z+.68,"concrete","#bdb6a8","d")
