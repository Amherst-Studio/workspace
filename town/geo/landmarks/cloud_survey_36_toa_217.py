"""Bent condominium block. LOOKS UNPROVEN.

Lidar measures the central ridge, flanking transverse roofs and short
end wings. MassGIS shows the north drive and garden-facing south walls.
Doors, divided windows and muted clapboards are inferred.
"""
from math import cos, radians, sin
from pathlib import Path
import sys

from shapely.geometry import Polygon
from shapely.geometry.polygon import orient

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE),str(HERE.parent/'engine')]
from old_campus_common import W, bx, face, wall
from roofs import _Wing, _convex_parts, _emit

NAME = 'cloud_survey_36_toa_217'
IDS = ['toa-217']
WALL = '#b2a38b'
TRIM = '#ddd4bc'
TOP = 2.41


def wing(outline, deg, bounds, slopes):
    """Use the intersection with the surveyed overhang, in each roof frame."""
    a = radians(deg)
    c,s = cos(a),sin(a)
    u0,v0,u1,v1 = bounds
    points = [(c*u-s*v,s*u+c*v) for u,v in ((u0,v0),(u1,v0),(u1,v1),(u0,v1))]
    patch = Polygon(points).intersection(outline)
    polys = [patch] if patch.geom_type == 'Polygon' else patch.geoms
    planes = [(x*c-y*s,x*s+y*c,z) for x,y,z in slopes]
    return [_Wing(q,planes) for p in polys if p.geom_type == 'Polygon' and p.area > .03
            for q in _convex_parts(list(orient(p).exterior.coords)[:-1])]


def draw_roof(mesh, ring, lod):
    outer = Polygon(ring).buffer(.35,join_style=2)
    wings = []
    # Ridge heights refer to the underside. Roof boards add 12 cm.
    wings += wing(outer,-33,(-19.4,-8.6,-1.3,1.1),
                  ((0,.435,6.36),(0,-.505,2.89),(.43,0,11.23)))
    wings += wing(outer,11,(-6.0,-8.8,11.2,3.6),
                  ((0,.68,8.43),(0,-.68,4.91),(1.20,0,10.45),(-1.35,0,18.55)))
    wings += wing(outer,57,(-11.7,-5.15,-4.6,4.85),
                  ((0,.51,4.57),(0,-.42,4.66)))
    wings += wing(outer,57,(-1.65,-15.1,8.02,-6.2),
                  ((.45,0,3.19),(-.46,0,6.31)))
    wings += wing(outer,57,(3.85,-13.1,14.84,-2.3),
                  ((0,.46,8.57),(0,-.48,1.38)))
    _emit(mesh,wings,ring,{'z':TOP},dict(to=lambda x,y,z:(x,y,z),
          slot='roof_asphalt',color='#a3a8a3',wslot='clapboard',wcol=WALL,
          trim=TRIM,lod=lod))


def sash(x,width=.93):
    return W(x,width,.55,1.94,head=None,sill=False,frame=TRIM,
             bars=(0,1),glass='#3d4b49',depth=.14)


def build(record,lod,mesh,pieces):
    ring = [tuple(p) for p in record['ring']]
    draw_roof(mesh,ring,lod)
    for i,(a,b) in enumerate(zip(ring,ring[1:] + ring[:1])):
        def facade(f,L):
            door_at = {11:.59,13:.45,14:.65,4:.28}.get(i)
            windows = {0:(.18,.4,.68,.85),2:(.28,.75),4:(.61,.84),
                       5:(.45,),6:(.35,.69),11:(.24,.8),12:(.27,.7),
                       13:(.16,.75),14:(.17,.38,.83),15:(.3,.69)}
            opening = [sash(L*t) for t in windows.get(i,())
                       if door_at is None or L*abs(t-door_at)>1.08]
            if door_at is not None:
                x = L*door_at
                opening.append(W(x,1.04,-.05,2.04,door=True,frame=TRIM,
                                 head=None,depth=.19))
            wall(f,L,-.71,TOP,WALL,opening,lod,'clapboard')
            if lod == 0 and door_at is not None:
                bx(f,x-.64,x+.64,0,.59,-.29,-.05,'#a49b88','concrete','bd')
                bx(f,x-.66,x+.66,0,.47,2.17,2.30,TRIM,'wood','b')
                bx(f,x-.71,x+.71,0,.51,2.30,2.39,'#72746d','roof_asphalt','b')
        face(mesh,a,b,facade)
