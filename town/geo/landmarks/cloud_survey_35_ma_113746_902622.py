"""Early 2010s house with an offset ridge and a south solar array.

MEASURED: stepped and crossing gables from the lidar sections.
FOUND: https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
shows grey shingles, dark solar rows, the west drive and the south walk.
INFERRED: the walk reaches the south entry. MADE UP: wall colour below eave,
windows and door details. LOOKS UNPROVEN.
"""
from math import cos, sin, dist
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / 'engine')]
from cloud_west_condos_rows_common import bar, done, door, lamp, wall
from roofs import _Wing, _emit, _envelope, _rect_poly

NAME = 'cloud_survey_35_ma_113746_902622'
IDS = ['ma-113746_902622']
YAW = -.196
C, S = cos(YAW), sin(YAW)
COLORS = dict(wall='#adb1a4', trim='#d4d1c3', sash='#d0cdc1', door='#5b665e')


def world(u, v, z):
    return C*u-S*v, S*u+C*v, z


def gable(rect, planes):
    return _Wing(_rect_poly(rect, (.34,.34,.34,.34)), planes)


def build(record,lod,m,pieces):
    ring = record['ring']
    local = [(C*x+S*y,-S*x+C*y) for x,y in ring]
    wings = [
        gable((-12.58,-3.38,-8.99,6.0),((0,.576,7.407),(0,-.647,10.561))),
        gable((-4.10,6.65,-6.20,5.98),((0,.945,9.706),(0,-.626,10.634))),
        gable((6.64,13.9,-6.20,5.94),((0,.542,6.864),(0,-.651,7.482))),
        gable((-12.55,-3.45,-9.00,-.55),((.853,0,15.327),(-.814,0,.256))),
        gable((-2.72,3.96,5.22,10.28),((.492,0,5.398),(-.465,0,4.854))),
        gable((-1.6,2.53,-6.25,-2.07),((1.36,0,6.56),(-1.42,0,7.52))),
    ]
    eave = 3.43
    _, _, fascia = _emit(m,wings,local,dict(z=eave),
          dict(to=world,slot='roof_asphalt',color='#686965',wslot='clapboard',
               wcol=COLORS['wall'],trim=COLORS['trim'],lod=lod))
    # The roof emitter adds reverse strips at exposed steps. The visible
    # fascia already covers them and the preview can show both at once.
    for board in reversed(fascia):
        first, end = board['faces']
        nx, ny = board['n']
        for index in range(end-1,first-1,-1):
            indices = m.f[index][0]
            a,b,c = (m.v[k] for k in indices[:3])
            ux,uy,uz = (v-u for u,v in zip(a,b))
            vx,vy,vz = (v-u for u,v in zip(a,c))
            if nx*(uy*vz-uz*vy)+ny*(uz*vx-ux*vz) < -1e-7:
                del m.f[index]
    for i,(a,b) in enumerate(zip(ring,ring[1:]+ring[:1])):
        length = dist(a,b)
        entry = i == 1
        service = i in (5,8)
        x = length*.28 if entry else length*.53
        floor = .29 if i in (1,5,8) else .06
        opening = [(x-.55,x+.55,floor,floor+2.1)] if entry or service else []
        rhythm = (.15,.38,.64,.85) if length>10 else (.24,.72) if length>5.6 else (.5,) if length>2.8 else ()
        windows = [(length*f-.53,length*f+.53,1.02,2.45) for f in rhythm
                   if not opening or abs(length*f-x)>1.25]
        f = wall(m,a,b,-1.40,eave,COLORS,lod,wins=windows,holes=opening,k=i)
        if opening:
            door(f,x,floor,COLORS,lod,w=1.1,storm=service)
            if not lod:
                lamp(f,x+.82,floor+2.45)
                bar(f,x-.77,x+.77,floor-.34,floor-.15,.29,.57,'#a49e8e','concrete','bd')
                bar(f,x-.69,x+.69,floor-.17,floor-.025,0,.31,'#ada597','concrete','bd')
        if not lod and length>6.2:
            bar(f,length-.20,length-.135,.18,eave,0,.085,COLORS['trim'],'metal')
        if i in (1,7,8,9):
            for u in (length*.22,length*.50,length*.78):
                t = u/length
                p = tuple(x0+(x1-x0)*t for x0,x1 in zip(local[i],local[(i+1)%len(local)]))
                h = _envelope(wings,*p)
                if h and h>5.35:
                    bar(f,u-.47,u+.47,3.73,5.04,0,.035,COLORS['sash'])
                    bar(f,u-.39,u+.39,3.81,4.96,.034,.04,'#465558','glass')
                    if not lod:
                        bar(f,u-.023,u+.023,3.8,4.97,.04,.07,COLORS['sash'])
        done(m,f)
    # Two groups with shorter lower rows follow the gaps visible in the ortho.
    for v, runs in ((1.23,((-11.45,-4.4),)),
                    (.15,((-10.45,-5.4),(-3.80,4.65))),
                    (-.92,((-3.80,3.62),)),
                    (-1.99,((2.62,4.64),(10.65,12.75)))):
        for start,end in runs:
            cols = max(1,round(end-start)) if not lod else 1
            width = (end-start)/cols
            for j in range(cols):
                u = start+j*width
                quad = [(u,v),(u+width-.045,v),(u+width-.045,v+.92),(u,v+.92)]
                heights = [_envelope(wings,x,y) for x,y in quad]
                if all(h is not None for h in heights) and abs(heights[0]+heights[2]-heights[1]-heights[3]) < .012:
                    m.poly([world(*p,h+.16) for p,h in zip(quad,heights)],'glass','#3c4850')
