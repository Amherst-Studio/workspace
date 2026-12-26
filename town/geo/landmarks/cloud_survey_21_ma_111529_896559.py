"""Hipped ranch near Laurel Drive, Hadley.

MEASURED: stepped record outline and scan profiles of the main hip and wings.
FOUND: 2025 MassGIS aerial confirms the south parking apron, adjoining curved
       walk, intersecting hips, east projection and rear terrace.
       https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
INFERRED: vehicle door at the south projection and pedestrian entry inboard.
MADE UP: siding and trim, window arrangement, exact steps and exterior lamps.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "engine"))
from cloud_west_condos_rows_common import bar, done, door, lamp, wall
from roofs import _Wing, _emit, _rect_poly, _side

NAME = "cloud_survey_21_ma_111529_896559"
IDS = ["ma-111529_896559"]
ANGLE = .062
C, S = math.cos(ANGLE), math.sin(ANGLE)
PALETTE = dict(wall="#bab1a0", trim="#d0c9ba", sash="#dad4c9", door="#61574e")
EAVE = 2.96
ROOF = "#a19d8d"

# Bounds are in the building's frame. Eaves and pitches are separate because
# the drive, central volume, east room and rear bays meet at different levels.
HIPS = (
    ((-11.06, 7.98, -5.25, 8.42), 3.39, (.657, .573, .986, .464)),
    ((-9.5, -.67, -11.57, 2.0), 3.754, (.813, .565, .707, .693)),
    ((1.95, 12.88, -5.24, 6.14), 3.036, (1.13, .740, 1.085, .381)),
    ((2.26, 7.98, -7.54, .18), 3.748, (.687, .487, .680, .620)),
    ((-.11, 6.61, 6.07, 10.38), 3.189, (.656, .633, .640, .240)),
    ((-9.27, -.06, 5.23, 9.24), 3.461, (.256, 1.13, 1.13, .461)),
    ((-10.26, -6.66, 4.60, 8.38), 3.06, (.53, .53, .50, .52)),
)


def world(u, v, z):
    return C*u-S*v, S*u+C*v, z


def draw_openings(frame, x, threshold, lod):
    a, b = x-2.35, x+2.35
    bar(frame,a,b,threshold,threshold+2.28,-.16,-.10 if not lod else .018,
        "#8d8071","wood","")
    if lod:
        return
    for h in (.45,.89,1.33,1.77):
        bar(frame,a+.08,b-.08,threshold+h,threshold+h+.022,-.10,-.083,
            "#756b60","wood")
    for p in (a,b):
        bar(frame,p-.07,p+.07,threshold,threshold+2.29,-.10,.035,PALETTE["trim"])
    bar(frame,a-.08,b+.08,threshold+2.28,threshold+2.38,-.10,.045,PALETTE["trim"])
    lamp(frame,x+2.62,threshold+2.05)


def build(record,lod,m,pieces):
    ring = record["ring"]
    local = [(C*x+S*y,-S*x+C*y) for x,y in ring]
    wings = [_Wing(_rect_poly(r,(.11,.11,.11,.11)),
                   [_side(r,j,z,k) for j,k in enumerate(slopes)]) for r,z,slopes in HIPS]
    # Continue the roof over the shallow recess beside the garage.
    wings.append(_Wing(_rect_poly((-.76,2.35,-5.85,-4.72)),
                       [(0., .70, 7.205)]))
    _emit(m,wings,local,dict(z=EAVE),
          dict(to=world,slot="roof_asphalt",color=ROOF,wslot="clapboard",
               wcol=PALETTE["wall"],trim=PALETTE["trim"],lod=lod))
    for i,(a,b) in enumerate(zip(ring,ring[1:]+ring[:1])):
        length = math.dist(a,b)
        vehicle = i == 11
        main = i == 13
        patio = i == 25
        x = length / 2
        z = .18 if i in (11,13) else .10
        holes = []
        if vehicle:
            holes.append((x-2.35,x+2.35,z,z+2.28))
        if main or patio:
            holes.append((x-.46,x+.46,z,z+2.10))
        if i in (8,10,17,18,20,25) and length > 3.35:
            positions = (.28*length,.72*length)
        elif length > 2.60 and not holes:
            positions = (x,)
        else:
            positions = ()
        lights = []
        for u in positions:
            if any(a1-.75 < u < b1+.75 for a1,b1,*_ in holes):
                continue
            width = .66 if i in (8,18,25) else .48
            lights.append((u-width,u+width,1.02,2.25))
        F = wall(m,a,b,-1.12,EAVE,PALETTE,lod,wins=lights,holes=holes,k=i)
        if vehicle:
            draw_openings(F,x,z,lod)
        if main or patio:
            door(F,x,z,PALETTE,lod)
            if not lod:
                lamp(F,x+.75,z+2.24)
                if main:
                    for post in (x-.66,x+.66):
                        bar(F,post-.045,post+.045,z-.03,z+.68,
                            .43,.52,PALETTE["trim"],"wood","")
                bar(F,x-.65,x+.65,z-.3,z-.04,0,.55,"#a09683","concrete","")
        if not lod and i in (8,18,25):
            bar(F,length-.22,length-.15,.02,EAVE-.06,0,.09,PALETTE["trim"],"metal")
        if not lod and i == 20:
            bar(F,.35,.63,.76,1.14,0,.11,"#807f75","metal","")
        done(m,F)
    if not lod:
        x,y,_ = world(5.15,2.96,0)
        m.box(x-.22,x+.22,y-.22,y+.22,5.61,7.10,"brick","#8f8170","d")
        m.box(x-.27,x+.27,y-.27,y+.27,7.10,7.21,"concrete","#aaa196")
