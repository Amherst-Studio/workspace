"""Early 2010s house with two intersecting ridges and a long entry walk.
MEASURED: lidar ridge and eave heights and the lower west wing.
FOUND: https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
shows dark shingles, a light fascia, south-facing solar banks, a walk on the south and drive at the east.
INFERRED: light siding and primary entry at the walk.
MADE UP: window divisions and entrance hardware. LOOKS UNPROVEN.
"""
from math import cos, sin, dist
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / 'engine')]
from cloud_west_condos_rows_common import bar, done, door, lamp, wall
from roofs import _Wing, _emit, _envelope, _rect_poly
from mesh import Mesh

NAME = 'cloud_survey_35_ma_113677_902587'
IDS = ['ma-113677_902587']
YAW = .208
C, S = cos(YAW), sin(YAW)
COLORS = dict(wall='#c6c4b8', trim='#d7d4c8', sash='#cccac1', door='#566967')


def world(u, v, z):
    return C*u-S*v, S*u+C*v, z


def roof(rect, planes):
    return _Wing(_rect_poly(rect, (.34,.34,.34,.34)), planes)


def build(record, lod, model, pieces):
    ring = record['ring']
    local = [(C*x+S*y,-S*x+C*y) for x,y in ring]
    wings = [
        roof((-13.58,4.68,-6.48,2.14),
             ((0,.78,9.42),(0,-.70,4.82))),
        roof((-.02,13.55,-4.68,3.78),
             ((0,.76,7.96),(0,-.77,6.22))),
        roof((4.70,13.6,-4.61,10.38),
             ((.32,0,4.28),(-.73,0,14.26))),
        roof((-17.7,-11.5,-3.55,2.69),
             ((0,.70,6.68),(0,-.69,5.57),(.99,0,22.20))),
        roof((-13.62,-8.59,-9.09,-3.40),
             ((.82,0,15.27),(-.80,0,-2.70),(0,.63,9.83))),
    ]
    _, _, fascia = _emit(model,wings,local,dict(z=3.25),
          dict(to=world,slot='roof_asphalt',color='#525656',wslot='clapboard',
               wcol=COLORS['wall'],trim=COLORS['trim'],lod=lod))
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
        center = length*.57
        entry = i == 12
        service = i == 1
        holes = [(center-.54,center+.54,.05,2.15)] if entry or service else []
        rhythm = (.18,.37,.76,.91) if length>9 else (.25,.73) if length>5 else (.5,) if length>2.4 else ()
        windows = [(f*length-.47,f*length+.47,.86,2.26) for f in rhythm
                   if not holes or abs(f*length-center)>1.22]
        face = wall(model,a,b,-.36,3.25,COLORS,lod,wins=windows,holes=holes,k=i)
        if holes:
            door(face,center,.05,COLORS,lod,w=1.08,storm=service)
            if not lod:
                lamp(face,center+.79,2.16)
                bar(face,center-.81,center+.81,-.29,-.04,0,.54,'#a69e8d','concrete','bd')
                if entry:
                    bar(face,center-.97,center+.97,2.38,2.49,0,.56,COLORS['trim'],'wood')
                    bar(face,center-.96,center+.96,2.49,2.54,0,.55,'#5b605b','roof_asphalt')
                bar(face,center-.73,center+.73,-.10,.04,0,.29,'#b3aa9a','concrete','bd')
        if not lod and length > 7:
            bar(face,length-.19,length-.13,.06,3.20,0,.08,COLORS['trim'],'metal')
        done(model,face)
    if not lod:
        flue = Mesh()
        flue.box(-.27,.27,-.32,.32,-.25,.62,'metal_panel','#9d9d91','d')
        flue.box(-.32,.32,-.36,.36,.62,.70,'metal','#a0a091')
        model.add(flue,world(-8.3,-2.65,6.58),YAW)

    # Repeat the two long solar banks and the shorter array on the west wing.
    for u0,u1,v0,v1,ncol in ((-8.7,-.65,-5.2,-3.15,8),
                            (5.65,12.30,-4.35,-2.55,7),
                            (-13.0,-9.1,-7.40,-5.47,4)):
        rows = 1 if lod else 2
        cols = 1 if lod else ncol
        for row in range(rows):
            for col in range(cols):
                x = u0+(u1-u0)*col/cols
                y = v0+(v1-v0)*row/rows
                dx = (u1-u0)/cols-.042
                dy = (v1-v0)/rows-.042
                panel = [(x,y),(x+dx,y),(x+dx,y+dy),(x,y+dy)]
                z = [_envelope(wings,*corner) for corner in panel]
                if all(h is not None for h in z) and abs(z[0]+z[2]-z[1]-z[3]) < .012:
                    model.poly([world(*corner,h+.15) for corner,h in zip(panel,z)],
                               'glass','#38464e')
