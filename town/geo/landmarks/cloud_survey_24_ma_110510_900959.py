"""Solar-roofed house near Rocky Hill Road, Hadley. LOOKS UNPROVEN.

MEASURED  West and east ridge levels and projecting south cross-gables.
FOUND     The MassGIS 2025 aerial shows warm shingles, paired north
          dormers and a line of solar modules on the south slope.
INFERRED  Access along the east side from the driveway.
MADE UP   Wall finish, opening rhythm, doors and rails.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cloud_hadley_route9_middle_house import gable, slab, wall
from mesh import Mesh
from old_campus_common import turned

from cloud_survey_24_common import siding_palette

NAME = "cloud_survey_24_ma_110510_900959"
IDS = ["ma-110510_900959"]
TAN = "#a08b72"
CASING = "#d8d4c4"


def row(centres, high=2.32, low=1.03, width=1.06):
    return tuple((x,width,low,high) for x in centres)


def cross(mesh, *args, **kwargs):
    wing = Mesh()
    gable(wing,*args,**kwargs)
    mesh.add(wing,yaw=math.pi/2)


def dormer(mesh, x, eave, peak, lod):
    a,b = x-.63,x+.63
    front,back = 7.12,3.72
    wall(mesh,(b,front),(a,front),[(0,eave),(.63,peak),(1.26,eave)],lod,
         wins=((.63,.58,eave-.48,eave+.11),))
    mesh.poly([(a,front,eave),(a,front,eave-2.0),(a,back,eave)],
              "clapboard",CASING)
    mesh.poly([(b,front,eave),(b,back,eave),(b,front,eave-2.0)],
              "clapboard",CASING)
    mesh.poly([(a,back,eave),(x,back,peak),(x,front,peak),(a,front,eave)],
              "roof_asphalt",TAN)
    mesh.poly([(x,back,peak),(b,back,eave),(b,front,eave),(x,front,peak)],
              "roof_asphalt",TAN)


def draw(mesh, record, lod, pieces):
    gable(mesh,-10.02,1.76,-5.72,7.38,1.40,3.94,9.71,4.87,TAN,lod,
          N=dict(wins=row((2.14,5.29,8.99))),W=dict(wins=row((2.1,6.7,11.1))),
          S=dict(wins=row((6.3,9.7)),doors=((8.0,1.05),)))
    gable(mesh,1.71,10.13,-5.65,7.29,1.04,3.95,9.17,4.22,TAN,lod,
          E=dict(wins=row((2.19,8.69,11.20)),doors=((6.35,1.1),)),
          N=dict(wins=row((2.05,5.85))))
    cross(mesh,-9.53,-4.38,6.13,10.22,8.07,3.88,5.63,4.08,TAN,lod,
          W=dict(wins=row((2.0,),width=.76)))
    cross(mesh,-10.15,-4.85,-10.12,-3.70,-7.18,3.86,6.55,4.07,TAN,lod,
          W=dict(wins=row((1.42,4.57))))
    for x,e,z in [(-7.19,6.68,7.72),(-4.55,6.68,7.72),(4.34,6.39,7.43),(6.93,6.39,7.43)]:
        dormer(mesh,x,e,z,lod)

    # Narrow roof strips along the approaches register below the main
    # eaves in the scan. The low south one bridges the projecting gables.
    for west,east,a,b,low,high in (
        (-9.78,1.67,7.28,8.75,3.63,4.75),
        (1.70,10.02,7.24,8.88,2.82,4.20),
        (-6.12,3.81,-8.68,-5.55,3.50,4.22),
    ):
        north = a > 0
        za,zb = (high,low) if north else (low,high)
        slab(mesh,[(west,a,za),(east,a,za),(east,b,zb),(west,b,zb)],
             "#afa294",lod)
        y = b-.13 if north else a+.13
        for x in (west+.23,(west+east)/2,east-.23):
            mesh.box(x-.059,x+.059,y-.059,y+.059,.01,low-.07,"paint",CASING,"du")
    # The roof steps at the centre, so neither row bridges that join.
    for x in [-9.04+i*1.70 for i in range(6)] + [1.93+i*1.75 for i in range(4)]:
        y0,y1 = (-1.76,.20) if x<1.7 else (-1.55,-.02)
        v0,ridge,base,peak = (-5.72,1.40,3.94,9.71) if x<1.7 else (-5.65,1.04,3.95,9.17)
        height = lambda y: base+(y-v0)*(peak-base)/(ridge-v0)+.106
        mesh.poly([(x,y0,height(y0)),(x+1.58,y0,height(y0)),
                   (x+1.58,y1,height(y1)),(x,y1,height(y1))],"glass","#485761")
    if not lod:
        mesh.box(10.1,10.61,.03,1.40,-.18,.02,"concrete","#a09b8b","d")
        mesh.box(10.1,10.42,.10,1.33,.02,.16,"concrete","#a09b8b","d")


draw.angle = 7.0
build = siding_palette(turned(draw), "#cbc1b3")
