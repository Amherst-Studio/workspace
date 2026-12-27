"""Mid-century house with a dark compound roof and a north-west approach.
MEASURED: hips, short cross ridge and low western connector from lidar.
FOUND: https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
shows the north-west driveway and walk, charcoal shingles and east patio.
INFERRED: main access from the drive. MADE UP: siding, windows, steps and trim.
"""
from math import cos, sin, dist
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / 'engine')]
from cloud_west_condos_rows_common import bar, done, door, lamp, wall
from roofs import _Wing, _emit, _rect_poly
from mesh import Mesh

NAME = 'cloud_survey_35_ma_112730_902058'
IDS = ['ma-112730_902058']
ANGLE = -.87
C,S = cos(ANGLE),sin(ANGLE)
TRIM = '#d6cfbc'
COLORS = dict(wall='#a4ada9', trim=TRIM, sash='#c6c9bb', door='#52635c')


def world(u,v,z):
    return C*u-S*v,S*u+C*v,z


def wing(rect,planes):
    return _Wing(_rect_poly(rect,(.34,.34,.34,.34)),planes)


def build(record,lod,model,pieces):
    ring = record['ring']
    local = [(C*x+S*y,-S*x+C*y) for x,y in ring]
    wings = [
        wing((-2.64,7.03,-4.20,16.13),
             ((.52,0,4.86),(-.44,0,6.89),(0,-.45,10.88),(0,.38,6.12))),
        wing((-5.62,6.67,-7.62,7.30),
             ((.47,0,6.27),(-.46,0,6.98),(0,.56,7.79),(0,-.49,7.99))),
        wing((-10.38,-1.34,-16.82,-7.91),
             ((.42,0,7.91),(-.46,0,3.26),(0,.46,11.21),(0,-.39,.62))),
        wing((-5.62,-1.35,-8.27,7.31),
             ((.32,0,5.32),(-.31,0,3.28))),
        wing((6.33,10.24,-2.02,4.04),
             ((-.24,0,6.24),(0,.27,4.23),(0,-.27,4.87))),
    ]
    eave = 3.22
    _, _, fascia = _emit(model,wings,local,dict(z=eave),
          dict(to=world,slot='roof_asphalt',color='#505753',wslot='clapboard',
               wcol=COLORS['wall'],trim=TRIM,lod=lod))
    # The roof emitter adds reverse strips at exposed steps. The visible
    # fascia already covers them and the preview can show both at once.
    for board in reversed(fascia):
        first, end = board['faces']
        nx, ny = board['n']
        for index in range(end-1,first-1,-1):
            indices = model.f[index][0]
            a,b,c = (model.v[k] for k in indices[:3])
            ux,uy,uz = (v-u for u,v in zip(a,b))
            vx,vy,vz = (v-u for u,v in zip(a,c))
            if nx*(uy*vz-uz*vy)+ny*(uz*vx-ux*vz) < -1e-7:
                del model.f[index]
    for i,(a,b) in enumerate(zip(ring,ring[1:]+ring[:1])):
        length = dist(a,b)
        entry = i == 1
        patio = i == 9
        center = length*(.35 if entry else .5)
        z = .04 if entry else -.28
        opening = [(center-.54,center+.54,z,z+2.1)] if entry or patio else []
        rhythm = (.18,.41,.66,.84) if length>11 else (.30,.69) if length>6 else (.5,) if length>2.65 else ()
        windows = [(length*f-.53,length*f+.53,.83,2.15) for f in rhythm
                   if not opening or abs(length*f-center)>1.25]
        face = wall(model,a,b,-1.42,eave,COLORS,lod,wins=windows,holes=opening,k=i)
        if opening:
            door(face,center,z,COLORS,lod,w=1.08,storm=patio)
            if not lod:
                lamp(face,center+.79,z+2.18)
                for back,depth,height in ((.45,.68,-.33),(.25,.45,-.17),(0,.25,-.01)):
                    bar(face,center-.76,center+.76,z-.49,z+height,back,depth,
                        '#a19c8e','concrete','bd')
                if entry:
                    bar(face,center-.88,center+.88,z+2.32,z+2.46,0,.64,TRIM,'wood')
                    bar(face,center-.89,center+.89,z+2.46,z+2.52,0,.65,'#5a5a50','roof_asphalt')
        done(model,face)
    if not lod:
        for u,v,z in ((4.03,8.5,5.35),(-.38,1.3,5.95),(-6.35,-11.5,4.95)):
            stack = Mesh()
            stack.box(-.24,.24,-.24,.24,-.34,.46,'brick','#878174','d')
            stack.box(-.28,.28,-.29,.29,.46,.53,'stone','#a29d8e','d')
            model.add(stack,world(u,v,z),ANGLE)
