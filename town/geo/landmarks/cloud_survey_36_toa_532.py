"""1978 residence with a south roof solar array. LOOKS UNPROVEN.

2025 aerial: west drive, long south roof, charcoal solar panels and
separate north and east roof wings. Lidar cross-sections set the planes.
Tree returns over the central roof were excluded from plane fitting.
"""
from pathlib import Path
import sys

from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE),str(HERE.parent/'engine')]
from cloud_survey_36_common import entry_canopy, residential_wall
from old_campus_common import W, face, turned, uv
from roofs import TH, _Wing, _convex_parts, _emit

NAME = 'cloud_survey_36_toa_532'
IDS = ['toa-532']
ANGLE = .50
WALL = '#b77860'
FOUNDATION = '#9d9184'
CASING = '#fae9ce'
ROOF = '#9a897d'
TOP = 2.22
SOUTH_PITCH = .742
SOUTH_Z = 9.397


def make_roof(mesh,ring,lod):
    outline = Polygon(ring).buffer(.34,join_style=2)
    measured = (
        ((-7.67,-9.49,3.9,.32),((0,SOUTH_PITCH,SOUTH_Z),
          (0,-.72,3.99),(.59,0,10.136))),
        ((3.18,-9.49,12.72,.36),((0,SOUTH_PITCH,SOUTH_Z),(0,-.584,2.66))),
        ((-10.40,-7.11,-3.42,7.68),((.66,0,9.69),(-.59,0,.80),(0,.92,9.47))),
        ((-6.59,4.50,1.97,14.78),((.69,0,7.40),(-.72,0,4.57))),
        ((4.55,-5.58,12.72,3.42),((.52,0,.33),(-.52,0,9.33),
          (0,1.31,10.03),(0,-1.298,7.17))),
        ((-3.58,-6.06,3.00,2.02),((.91,0,7.02),(-.96,0,6.65),
          (0,1.13,12.25),(0,-1.18,5.46))),
    )
    wings = []
    for (a,b,c,d),planes in measured:
        clipped = outline.intersection(box(a-.34,b-.34,c+.34,d+.34))
        parts = [clipped] if clipped.geom_type == 'Polygon' else clipped.geoms
        for p in parts:
            if p.geom_type == 'Polygon' and p.area > .024:
                wings.extend(_Wing(q,[(x,y,z-TH) for x,y,z in planes])
                             for q in _convex_parts(list(orient(p).exterior.coords)[:-1]))
    _emit(mesh,wings,ring,{'z':TOP},dict(to=lambda x,y,z:(x,y,z),slot='roof_asphalt',
          color=ROOF,wslot='clapboard',wcol=WALL,trim=CASING,lod=lod))


def solar(mesh,lod):
    """South-facing flush array with a short western return."""
    strips = ((-6.91,3.57,-9.21,-6.42,9,3),(-6.91,-4.49,-6.42,-5.56,2,1))
    for x0,x1,y0,y1,nx,ny in strips:
        dx,dy = (x1-x0)/nx,(y1-y0)/ny
        for j in range(ny if lod == 0 else 1):
            for i in range(nx if lod == 0 else 1):
                a,b = x0+i*dx,y0+j*dy
                c,d = (a+dx-.025,b+dy-.024) if lod == 0 else (x1,y1)
                xy = [(a,b),(c,b),(c,d),(a,d)]
                at = [(x,y,SOUTH_Z+SOUTH_PITCH*y+.093) for x,y in xy]
                mesh.poly(at,'metal_panel','#2d3943' if i%2==0 else '#34414a')
                if lod == 0:
                    for p,q in zip(at,at[1:]+at[:1]):
                        mesh.poly([(*p[:2],p[2]-.042),(*q[:2],q[2]-.042),q,p],
                                  'metal','#555e62')


def draw(mesh,record,lod,pieces):
    ring = uv(record['ring'],ANGLE)
    make_roof(mesh,ring,lod)
    solar(mesh,lod)
    for i,(a,b) in enumerate(zip(ring,ring[1:]+ring[:1])):
        def facade(f,L):
            windows = {0:(.51,),2:(.27,.68),6:(.26,.72),7:(.50,),9:(.28,.70),
                       10:(.25,.72),11:(.35,.72),13:(.13,.28,.43,.82,.93),
                       16:(.13,.30,.69,.83,.94),17:(.17,.38,.60,.83)}
            ops = []
            for t in windows.get(i,()):
                if min(t,1-t)*L<.69:
                    continue
                ops.append(W(t*L,1.14,.44,2.01,bars=(1,1),frame=CASING,
                             head=None,sill=False,depth=.17,glass='#4a4943'))
            door = {13:.63,16:.53}.get(i)
            if door is not None:
                x=L*door
                low = .105 if i == 13 else -.04
                ops.append(W(x,1.15,low,low+2.10,door=True,
                             frame=CASING,head=None,depth=.21,leaf='#58493b'))
            residential_wall(f,L,-1.24,TOP,WALL,CASING,FOUNDATION,ops,lod)
            if door is not None:
                entry_canopy(f,x,low,width=2.0,depth=1.13 if i == 13 else .52,
                             trim=CASING,roof=ROOF,foundation=FOUNDATION,
                             style='shed',posts=i == 13,lod=lod)
        face(mesh,a,b,facade)


draw.angle = ANGLE
build = turned(draw)
