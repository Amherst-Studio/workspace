"""Expanded raised ranch near Chmura Road, Hadley.

MEASURED: the original roof in the batch scan and the standing roof planes
          in 2024 USGS 3DEP tile 18TYM700687. The record footprint aligns
          to classified roof returns after a 1.41 m east, 4.53 m south shift.
FOUND: MassGIS 2023 and 2025 aerials show the same four connected masses,
       groups of solar modules, a north terrace and curved south approach.
       https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
INFERRED: pedestrian entrance on the south, service access at the west,
          panel frame subdivisions and the smaller roof transitions.
MADE UP: siding and trim, windows and doors, steps and service fittings.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "engine"))
from cloud_west_condos_rows_common import bar, beam, done, door, lamp, quad, wall
from roofs import _Wing, _emit, _envelope, _rect_poly, _side

NAME = "cloud_survey_21_ma_112270_896667"
IDS = ["ma-112270_896667"]
ANGLE = -.197
EAST, NORTH = 1.41, -4.53
DATUM = .62
EAVE = 3.27
C, S = math.cos(ANGLE), math.sin(ANGLE)
COLOURS = dict(wall="#9faaa4", trim="#ded9c8", sash="#e2ddcf", door="#505d54")
ROOF = "#7c8280"

WEST = ((.0172, .3900, 3.1933), (.0233, -.5007, 8.3029))
ORIGINAL = ((.0160, -.4196, 4.9162), (-.0117, .4020, 7.1837))
CROSS = ((.7236, .0278, 5.1768), (-.6679, -.0256, 13.3953))
EAST_WING = ((-.1000, -.3411, 8.7907), (-.2448, .3926, 12.3550))


def world(u, v, z):
    return C*u-S*v+EAST, S*u+C*v+NORTH, z


def local(x, y):
    return C*x+S*y, -S*x+C*y


def measured(foot, planes):
    return _Wing(foot, [(a, b, c+DATUM) for a,b,c in planes])


def box_wing(bounds, planes):
    return measured(_rect_poly(bounds), planes)


def roof_wings():
    return [
        box_wing((-23.06,-11.46,.84,9.83), WEST),
        box_wing((-14.10,-11.65,.24,2.32), ((.04,.44,4.01),)),
        box_wing((-14.06,.89,-6.88,2.45), ORIGINAL),
        box_wing((.17,10.87,-4.15,7.17), CROSS),
        box_wing((.12,11.14,-6.89,-3.64), ((.006,.60,6.81),)),
        measured([(10.47,-5.97),(21.45,-7.81),(23.02,.82),(10.42,3.55)],
                 EAST_WING+((.032,.69,7.27),)),
        box_wing((10.35,16.08,-6.04,-2.70), ((0,.70,7.13),)),
        measured([(15.18,-6.85),(21.45,-7.84),(22.21,-4.01),(15.52,-2.71)],
                 ((.86,0,-8.20),(-.83,0,21.48),(-.10,.79,12.25),(0,-.68,4.30))),
    ]


def solar(m, wings, bounds, columns, rows, lod):
    u0, u1, v0, v1 = bounds
    nu, nv = (1,1) if lod else (columns,rows)
    du, dv = (u1-u0)/nu,(v1-v0)/nv
    for i in range(nu):
        for j in range(nv):
            a,b = u0+i*du,v0+j*dv
            corners = [(a+.022,b+.022),(a+du-.022,b+.022),
                       (a+du-.022,b+dv-.022),(a+.022,b+dv-.022)]
            heights = [_envelope(wings,*p) for p in corners]
            if any(h is None for h in heights):
                continue
            tops = [world(*p,h+.17) for p,h in zip(corners,heights)]
            m.poly(tops,"metal_panel","#394b53" if (i+j)%3 else "#36464f")
            if not lod:
                for p,q in zip(tops,tops[1:]+tops[:1]):
                    beam(m,p,q,.023,.025,"#57666b","metal")


def terrace(m, lod):
    points = [(-8.0,2.1),(0.35,2.1),(0.35,4.36),(-8.0,4.36)]
    m.poly([world(*p,2.42) for p in points],"wood","#ada797")
    if lod:
        return
    for a,b in zip(points[1:],points[2:]+points[:1]):
        beam(m,world(*a,3.36),world(*b,3.36),.083,.082,COLOURS["trim"],"wood")
        length = math.dist(a,b)
        count = max(2, round(length/1.45))
        for i in range(count):
            f = (i+.12)/(count-.76)
            u,v = tuple(x+(y-x)*f for x,y in zip(a,b))
            beam(m,world(u,v,2.42),world(u,v,3.36),.063,.063,COLOURS["trim"],"wood")
    for u in (-7.82,-4.25,-.04):
        for v in (2.23,4.19):
            beam(m,world(u,v,.20),world(u,v,2.45),.12,.12,"#878477","wood")


def double_hung(frame, opening, lod):
    left, right, low, high = opening
    if lod:
        quad(frame,left,right,low,high,.008,"#405052","glass")
        return
    quad(frame,left,right,low,high,-.085,"#415052","glass")
    for a,b in (((left,low),(left,high)),((right,high),(right,low)),
                ((left,high),(right,high)),((right,low),(left,low))):
        frame.poly([(a[0],0,a[1]),(a[0],.085,a[1]),
                    (b[0],.085,b[1]),(b[0],0,b[1])],"wood",COLOURS["trim"])
    for a,b in ((left-.096,left+.042),(right-.042,right+.096)):
        bar(frame,a,b,low,high,-.041,.037,COLOURS["trim"],"wood")
    bar(frame,left-.11,right+.11,low-.07,low,-.02,.092,COLOURS["trim"],"wood")
    bar(frame,left-.096,right+.096,high,high+.086,0,.050,COLOURS["trim"],"wood")
    middle = (high+low)*.50
    bar(frame,left+.042,right-.042,middle-.042,middle+.042,-.083,-.033,
        COLOURS["sash"],"wood")


def build(record,lod,m,pieces):
    ring = record["ring"]
    edges = [local(*p) for p in ring]
    wings = roof_wings()
    _emit(m,wings,edges,dict(z=EAVE),
          dict(to=world,slot="roof_asphalt",color=ROOF,wslot="clapboard",
               wcol=COLOURS["wall"],trim=COLOURS["trim"],lod=lod))
    for i,(a,b) in enumerate(zip(edges,edges[1:]+edges[:1])):
        aa,bb = world(*a,0)[:2],world(*b,0)[:2]
        length = math.dist(a,b)
        entry = length*.83 if i == 2 else length*.54
        z = .71 if i in (2,4) else .53
        opening = i in (2,4,13)
        holes = [(entry-.48,entry+.48,z,z+2.1)] if opening else []
        if i == 2:
            locations = (2.15,5.0,8.4,12.6,16.05,23.05)
        elif length > 5.5:
            locations = (length*.23,length*.71)
        elif length > 2.75 and not opening:
            locations = (length*.55,)
        else:
            locations = ()
        lights = [(x-.61,x+.61,1.50,2.77) for x in locations if abs(x-entry)>1.4 or not opening]
        palette = COLOURS if i not in (0,1,5,6,11,12,13) else dict(COLOURS,wall="#a9a594")
        F = wall(m,aa,bb,-1.15,EAVE,palette,lod,holes=holes+lights,k=i)
        for window in lights:
            double_hung(F,window,lod)
        if opening:
            door(F,entry,z,COLOURS,lod,w=.96)
            if not lod:
                lamp(F,entry+.76,z+2.21)
                stair = [(-.90,-.28),(-.012,-.28),(-.012,z-.045),(-.40,z-.045),
                         (-.40,z-.21),(-.64,z-.21),(-.64,z-.37),(-.90,z-.37)]
                F.extrude(stair,entry-.84,entry+.84,"concrete","#a9a394")
                if i == 2:
                    for x in (entry-.83,entry+.83):
                        bar(F,x-.062,x+.062,z-.05,z+2.44,.31,.44,
                            COLOURS["trim"],"wood","")
                    bar(F,entry-1.01,entry+1.01,z+2.39,z+2.53,0,.58,
                        COLOURS["trim"],"wood","")
        if not lod and i in (0,2,8,12):
            bar(F,length-.23,length-.15,.30,EAVE-.04,0,.105,COLOURS["trim"],"metal")
        if not lod and i==10:
            bar(F,.5,.83,1.31,1.72,0,.13,"#7e8176","metal","")
        done(m,F)
    for bounds,cols,rows in (
        ((-8.55,-1.95,-5.98,-4.19),7,2),
        ((1.30,4.23,-2.86,4.69),3,8),
        ((6.31,9.46,-3.31,5.12),3,9),
    ):
        solar(m,wings,bounds,cols,rows,lod)
    terrace(m,lod)
