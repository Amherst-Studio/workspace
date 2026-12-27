"""Cross Path angled barn. MEASURED twin 5.19 m ridges, low aisle and rounded elbow.
FOUND brown roof on Esri World Imagery. INFERRED stalls from long parallel eaves
and grounds. MADE UP board colours, door and stall positions.
"""
import os
import sys
import math
sys.path.insert(0, os.path.dirname(__file__))
from old_campus_common import (uv, turned, face, wall, W, bays, bx, q, shade, flat_roof, plant)

NAME = 'street_boxes_08_ma_107821_897733'
IDS = ['ma-107821_897733']

from shapely.geometry import Polygon
from shapely.geometry.polygon import orient


def half(a,b,c):
    # Half-plane a*x+b*y <= c in the working area
    k = c/(a*a+b*b)
    return Polygon([(a*t-b*s,b*t+a*s) for t,s in
                    [(-200,-200),(k,-200),(k,200),(-200,200)]])


def draw(m, b, lod, pieces):
    ring = uv(b['ring'], draw.angle)
    plan = Polygon(ring)
    # Mitre the intersecting ridges on their angle bisector.
    west = half(.87,.508,1.6)
    end = half(.492,.87,28.44)
    trim = '#d6c7a7'
    color = '#884133'

    def pitch(region, a, b, profile):
        for (u,h),(v,k) in zip(profile,profile[1:]):
            slab = region.intersection(half(a,b,v)).intersection(half(-a,-b,-u))
            def z(x,y):
                return h+(k-h)*(a*x+b*y-u)/(v-u)
            tile = plan.buffer(.36,join_style=2).intersection(slab)
            if tile.is_empty:
                continue
            top = [(x,y,z(x,y)) for x,y in orient(tile).exterior.coords]
            m.poly(top[:-1],'roof_asphalt','#735744')
            m.poly([(x,y,t-.12) for x,y,t in reversed(top[:-1])],'wood',trim)
            for p,q0 in zip(top,top[1:]):
                m.poly([(*p[:2],p[2]-.12),(*q0[:2],q0[2]-.12),q0,p],'wood',trim)
            edge = plan.boundary.intersection(slab)
            for line in getattr(edge,'geoms',[edge]):
                xy = list(line.coords)
                for p,q0 in zip(xy,xy[1:]):
                    m.poly([(*p,2.42),(*q0,2.42),(*q0,z(*q0)-.12),(*p,z(*p)-.12)],
                           'board_batten',color)

    pitch(west,0,1,[(-24,2.94),(-18,2.99),(-12.75,5.19),(-7.35,2.92),(-3,2.68)])
    east = end.difference(west)
    pitch(east,.87,-.492,[(4,2.85),(8.95,2.92),(14.35,5.19),(19.6,3),(24,2.92)])
    pitch(half(-.492,-.87,-28.44),.87,-.492,[(8,2.58),(12.6,4.24),(17,2.81)])
    # End wall of taller aisle behind the smaller shed.
    def at(u,z):
        return ((.87*u+.492*28.39)/0.998964,(.87*28.39-.492*u)/0.998964,z)
    for u,v,h,k in [(9.2,14.35,3.04,5.19),(14.35,16,5.19,4.5)]:
        m.poly([at(v,2.42),at(u,2.42),at(u,h-.12),at(v,k-.12)],'board_batten',color)
    for i,p in enumerate(ring):
        def side(f,L):
            ops = []
            count = {1:2,2:2,3:10,4:12,5:4,6:11,24:1,26:9}.get(i,0)
            for j,x in enumerate(bays(L,count,.1) if count else []):
                door = (i,j) in [(4,1),(4,10),(5,1),(3,6),(6,4),(26,3)]
                if door:
                    ops.append(W(x,1.24,.08,2.18,door=True,leaf='#455743'))
                    if not lod:
                        for z in (.24,.69):
                            bx(f,x-.38,x+.38,-.34,-.31,z,z+.07,trim,"wood")
                        bx(f,x-.51,x+.51,-.33,-.26,2,2.07,trim,"metal")
                    bx(f,x-.8,x+.8,0,.42,-.25,.08,'#a4957c','concrete','')
                else:
                    ops.append(W(x,1.26,1.25,2.08,head=None,bars=(2,0),frame=trim))
                    if not lod and i in (3,4):
                        q(f,x-.63,x+.63,.18,1.08,.014,'#604334','wood')
                        for z in (.23,.98):
                            bx(f,x-.61,x+.61,.02,.05,z,z+.07,trim,'wood')
            wall(f,L,-1.2,2.42,shade(color,.96 if i==4 else 1),ops,lod,'board_batten')
        face(m,p,ring[(i+1)%len(ring)],side)


draw.angle = -8.92
build = turned(draw)
