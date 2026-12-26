"""1940s house with an angled south wing and the long north roof.
MEASURED: both roof axes and west-east pitch change from lidar.
FOUND: https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
shows the grey compound roof, south drive and sheltered east patio.
INFERRED: south entry and a service access by the patio.
MADE UP: siding and openings below the eaves. LOOKS UNPROVEN.
"""
from math import cos, sin, dist
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / 'engine')]
from cloud_west_condos_rows_common import bar, done, door, lamp, wall
from roofs import _Wing, _emit, _rect_poly
from mesh import Mesh

NAME = 'cloud_survey_35_ma_111511_901686'
IDS = ['ma-111511_901686']
ANGLE = .52
C,S = cos(ANGLE),sin(ANGLE)
TRIM = '#d2c9b3'
COLORS = dict(wall='#b7ae9d', trim=TRIM, sash='#c9c0aa', door='#65524b')


def world(u,v,z):
    return C*u-S*v,S*u+C*v,z


def wing(rect,planes,angle=0):
    c,s = cos(angle),sin(angle)
    outline = [(c*u-s*v,s*u+c*v) for u,v in _rect_poly(rect,(.34,.34,.34,.34))]
    return _Wing(outline,[(c*a-s*b,s*a+c*b,z) for a,b,z in planes])


def build(record,lod,model,pieces):
    ring = record['ring']
    local = [(C*x+S*y,-S*x+C*y) for x,y in ring]
    wings = [
        wing((-4.76,2.83,-6.22,18.62),
             ((.65,0,6.80),(-.68,0,4.25))),
        wing((.8,7.15,5.55,15.74),
             ((-.29,0,5.85),(0,.51,1.22),(0,-.51,11.80))),
        wing((-3.01,15.19,-12.89,-2.28),
             ((0,.55,10.10),(0,-.55,1.87),(-.60,0,12.42)), angle=-.74),
        wing((-1.05,3.15,-13.67,-11.48),
             ((.53,0,4.15),(-.48,0,4.62)), angle=-.74),
    ]
    eave = 3.0
    _, _, fascia = _emit(model,wings,local,dict(z=eave),
          dict(to=world,slot='roof_asphalt',color='#838982',wslot='clapboard',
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
        entry = i == 4
        patio = i == 9
        center = length*(.48 if entry else .62)
        openings = [(center-.54,center+.54,.03,2.13)] if entry or patio else []
        rhythm = (.15,.36,.61,.84) if length>12 else (.25,.71) if length>5.5 else (.5,) if length>2.7 else ()
        windows = [(length*f-.51,length*f+.51,.81,2.20) for f in rhythm
                   if not openings or abs(length*f-center)>1.24]
        face = wall(model,a,b,-.49,eave,COLORS,lod,wins=windows,holes=openings,k=i)
        if openings:
            door(face,center,.03,COLORS,lod,w=1.08,storm=patio)
            if not lod:
                lamp(face,center+.81,2.2)
                bar(face,center-.78,center+.78,-.42,-.22,.31,.57,'#9d9584','concrete','bd')
                bar(face,center-.76,center+.76,-.42,-.025,0,.31,'#9d9584','concrete','bd')
                if entry:
                    bar(face,center-.86,center+.86,2.33,2.47,0,.54,TRIM,'wood')
                    bar(face,center-.87,center+.87,2.47,2.52,0,.55,'#62635d','roof_asphalt')
        if not lod and length>8:
            bar(face,length-.19,length-.13,.05,eave,0,.08,TRIM,'metal')
        done(model,face)
    if not lod:
        chimney = Mesh()
        chimney.box(-.26,.26,-.31,.31,-.28,.58,'brick','#8a7e72','d')
        chimney.box(-.30,.30,-.35,.35,.58,.64,'stone','#aba197','d')
        model.add(chimney,world(-1.67,13.8,5.06),ANGLE)
