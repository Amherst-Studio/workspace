"""Interlocking gables near Chmura Road, Hadley.

MEASURED: laser planes for the west hall, north cross-gable and south block.
FOUND: 2025 MassGIS imagery shows three south gable forms, paved south
       approach, roof lights, and low rear additions separated by a court.
       https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
INFERRED: an entry at the broad south block and west secondary access.
MADE UP: siding, exact openings, trim and entrance furniture.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "engine"))
from cloud_west_condos_rows_common import bar, done, door, lamp, quad, wall
from mesh import Mesh
from roofs import _Wing, _emit, _envelope, _rect_poly, _side

NAME = "cloud_survey_21_ma_111861_896404"
IDS = ["ma-111861_896404"]
ANGLE = .247
C, S = math.cos(ANGLE), math.sin(ANGLE)
EAVE = 3.11
COLOURS = dict(wall="#bdb5a4", trim="#d1cbbc", sash="#d8d2c6", door="#64685a")
ROOF = "#8c8c83"

WEST = ((.7809,.0195,20.8815),(-1.0075,-.0088,-2.9733))
NORTH = ((1.0826,.0086,11.8666),(-.6987,.035,7.8981))
SOUTH = ((.0067,.9468,15.105),(-.0038,-1.003,7.938))


def world(u, v, z):
    return C*u-S*v, S*u+C*v, z


def gable(rect, planes):
    return _Wing(_rect_poly(rect, (.10,.10,.10,.10)), planes)


def small_hip(rect, z, pitch):
    return gable(rect, [_side(rect,k,z,pitch) for k in range(4)])


def measured_wings():
    return [
        gable((-16.06,-7.60,-10.04,9.25), WEST),
        gable((-14.55,-9.95,-11.09,-8.92), WEST+((0,1.23,20.55),)),
        gable((-9.27,3.44,-.65,13.28), NORTH),
        gable((-3.98,3.38,-4.40,1.86), NORTH),
        gable((-.96,17.65,-10.23,2.65), SOUTH),
        small_hip((-9.28,-3.57,8.92,11.48),3.15,.56),
        small_hip((3.05,4.95,8.08,11.36),3.12,.59),
        small_hip((12.76,17.65,2.39,6.76),3.28,.46),
        gable((.10,4.39,-10.26,-4.83),((1.24,0,6.52),(-1.13,0,11.79), (0,-.73,3.46))),
        gable((3.84,9.62,-10.27,-4.52),((1.14,0,2.97),(-1.11,0,18.72), (0,-.82,3.17))),
        gable((10.2,14.40,-10.27,-5.54),((1.11,0,-4.72),(-1.02,0,21.03),(0,-.73,3.14))),
        small_hip((7.1,11.2,-.1,2.69),6.38,1.12),
        small_hip((12.24,16.62,-.90,2.74),7.16,1.09),
    ]


def upper_windows(m, start, end, positions, lod):
    F = Mesh()
    F.place = (start, math.atan2(end[1]-start[1],end[0]-start[0]))
    for x, base in positions:
        bar(F,x-.45,x+.45,base,base+1.24,0,.028,COLOURS["sash"],"paint")
        quad(F,x-.38,x+.38,base+.065,base+1.17,.032,"#3b4548","glass")
        if not lod:
            bar(F,x-.022,x+.022,base+.06,base+1.18,.029,.059,COLOURS["trim"])
            bar(F,x-.39,x+.39,base+.57,base+.62,.029,.059,COLOURS["trim"])
            bar(F,x-.51,x+.51,base-.067,base+.01,.017,.093,COLOURS["trim"])
    done(m,F)


def local_point(a):
    return C*a[0]+S*a[1], -S*a[0]+C*a[1]


def build(record,lod,m,pieces):
    ring = record["ring"]
    local = [local_point(p) for p in ring]
    wings = measured_wings()
    _emit(m,wings,local,dict(z=EAVE),
          dict(to=world,slot="roof_asphalt",color=ROOF,wslot="clapboard",
               wcol=COLOURS["wall"],trim=COLOURS["trim"],lod=lod))
    for i,(a,b) in enumerate(zip(ring,ring[1:]+ring[:1])):
        length = math.dist(a,b)
        entry = length*.59 if i == 15 else length*.52
        is_door = i in (10,15,17,20)
        z = .18 if i == 15 else .08
        holes = [(entry-.55,entry+.55,z,z+2.10)] if is_door and length>2.6 else []
        positions = (length*.18,length*.40,length*.75,length*.89) if length>14 else (
            (length*.25,length*.73) if length>6 else (length*.5,) if length>2.7 else ())
        lights = [(x-.49,x+.49,1.05,2.38) for x in positions
                  if not holes or abs(x-entry)>1.27]
        F = wall(m,a,b,-1.10,EAVE,COLOURS,lod,wins=lights,holes=holes,k=i)
        if holes:
            door(F,entry,z,COLOURS,lod,w=1.10,storm=i!=15)
            if not lod:
                lamp(F,entry+.79,z+2.32)
                bar(F,entry-.81,entry+.81,z-.34,z-.048,0,.50,"#a49b8e","concrete","")
                if i == 15:
                    for side in (-1,1):
                        x = entry+side*.80
                        bar(F,x-.08,x+.08,z-.04,z+2.5,.36,.48,COLOURS["trim"],"wood","")
                    bar(F,entry-.96,entry+.96,z+2.46,z+2.60,-.015,.57,COLOURS["trim"],"wood","")
                    for side in (-1,1):
                        x = entry+side*.64
                        bar(F,x-.065,x+.065,z-.34,z-.045,.50,.66,"#a49b8e","concrete","")
        if not lod and i in (4,16,19):
            bar(F,length-.20,length-.14,.08,EAVE,0,.105,COLOURS["trim"],"metal")
        done(m,F)
        if i in (4,15,16,19,25):
            windows = []
            for x in positions:
                u,v = local_point(tuple(p+(q-p)*x/length for p,q in zip(a,b)))
                h = _envelope(wings,u,v)
                if h and h > 5.28:
                    windows.append((x,3.66))
            upper_windows(m,a,b,windows,lod)
    if not lod:
        for u,v in ((-13,5.2),(-13,1.3),(-13,-4.11),(-10.16,-2.6),(-10,3.1)):
            outline = [(u-.36,v-.44),(u+.36,v-.44),(u+.36,v+.44),(u-.36,v+.44)]
            heights = [_envelope(wings,x,y) for x,y in outline]
            if all(h is not None for h in heights):
                m.poly([world(*q,h+.142) for q,h in zip(outline,heights)],"glass","#434e52")
