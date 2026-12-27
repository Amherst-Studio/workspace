"""Pleasant Street wedge. MEASURED two pitches and recessed low return, 2024.
FOUND https://www.openstreetmap.org/node/14178095702 bar in south bay.
INFERRED three floors. MADE UP brick, sign design, windows and west service canopy.
"""
import os
import sys
import math
sys.path.insert(0, os.path.dirname(__file__))
from old_campus_common import (uv, turned, face, wall, W, bays, bx, q, shade, flat_roof, plant)

NAME = 'street_boxes_08_ma_107160_896856'
IDS = ['ma-107160_896856']

from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient


def plane(m, polygon, height, base, material, color, edge, trim):
    """Clip each real roof plane to its plan and close the walls to its underside."""
    points = list(orient(polygon).exterior.coords)
    top = [(x,y,height(x,y)) for x,y in points]
    m.poly(top[:-1],material,color)
    for a,b in zip(top,top[1:]):
        if abs(a[1]-4.04)<.001 and abs(b[1]-4.04)<.001 and a[2]<5:
            continue
        if abs(a[0]+2)<.001 and abs(b[0]+2)<.001 and a[2]<5:
            continue
        if abs(a[1]-2.48)<.001 and abs(b[1]-2.48)<.001 and b[0]>a[0]:
            if a[2]<5:
                continue
            floor = lambda x: 9.49+.084*x
            m.poly([(*a[:2],floor(a[0])),(*b[:2],floor(b[0])),b,a],edge[0],edge[1])
            continue
        lo = (*a[:2],a[2]-.14)
        hi = (*b[:2],b[2]-.14)
        m.poly([lo,hi,b,a],'metal',trim)
        m.poly([(*a[:2],base),(*b[:2],base),hi,lo],edge[0],edge[1])

from letters import signband


def draw(m,b,lod,pieces):
    ring = uv(b['ring'], draw.angle)
    footprint = Polygon(ring)
    # Trees obscure the western tip. Leave it open underneath.
    plan = footprint.intersection(box(-10.4,-25,20,25))
    west = footprint.intersection(box(-20,-25,-10.4,25))
    for shape, height in [
        (plan.intersection(box(-20,-24,20,2.48)),lambda x,y:9.49+.084*x),
        (plan.intersection(box(-20,2.48,20,20)).difference(box(-20,2,-2,4.04)),
         lambda x,y:10.54+.054*x),
        (plan.intersection(box(-20,2.48,-2,4.04)),lambda x,y:4.05)]:
        plane(m,shape,height,3.72,'roof_membrane','#37393b',('brick','#844839'),'#413f3e')
    # Raised dividing curb visible between the two membrane runs.
    m.box(-5.7,8.6,2.23,2.67,9.2,10.66,"metal","#514945")
    for x,y in [(-14.85,5.78),(-12.84,1.08)]:
        m.box(x-.1,x+.1,y-.1,y+.1,-1.2,3.72,"metal","#464440")
        m.box(x-.17,x+.17,y-.17,y+.17,-.4,.31,"concrete","#938978")
    pts = list(orient(west).exterior.coords)
    m.poly([(*p,3.91) for p in pts[:-1]],'roof_membrane','#424240')
    m.poly([(*p,3.72) for p in reversed(pts[:-1])],'wood','#8b7b67')
    for p,r in zip(pts,pts[1:]):
        m.poly([(*p,3.72),(*r,3.72),(*r,3.91),(*p,3.91)],'metal','#534a41')

    points = list(orient(plan).exterior.coords)
    for a,c in zip(points,points[1:]):
        def facade(f,L):
            street = a[0]>10 and c[0]>10
            south = a[1]<-18 and c[1]<-18
            n = max(1,round(L/3.25))
            ops = []
            for j,x in enumerate(bays(L,n,.22)):
                u = a[0]+x/L*(c[0]-a[0])
                v = a[1]+x/L*(c[1]-a[1])
                if L<2.3:
                    continue
                if street and j in (2,8) or south and j==1 or a[0]<-8 and L>15 and j==2:
                    ops.append(W(x,1.36,.09,2.64,door=True,leaf='#513729'))
                    bx(f,x-.94,x+.94,0,.58,-.26,.09,'#a09b8e','concrete','')
                    bx(f,x-1.14,x+1.14,0,.96,2.7,2.84,'#25463a','metal','')
                elif street or south:
                    ops.append(W(x,2.15,.64,2.65,bars=(2,1),frame='#343d33',head=None))
                elif j%2:
                    ops.append(W(x,1.15,1.16,2.59,bars=(1,1)))
                if v<2 or v>5.5 or u>1:
                    for z in (4.24,6.94):
                        if z>6 and u<-4:
                            continue
                        w = 1.17
                        q(f,x-w/2-.1,x+w/2+.1,z-.11,z+1.64,.01,'#bca88e','wood')
                        q(f,x-w/2,x+w/2,z,z+1.56,.021,'#2a3942','glass')
                        if not lod:
                            q(f,x-.026,x+.026,z,z+1.56,.03,'#ccb998','wood')
                            q(f,x-w/2,x+w/2,z+.74,z+.8,.04,'#ccb998','wood')
                            bx(f,x-.74,x+.74,0,.14,z-.14,z,'#bfb398')
            wall(f,L,-1.2,3.72,'#804332',ops,lod)
            if street:
                signband(f,"YE OL' WATERING HOLE",2,13,0,2.96,3.82,band='#1c392d',
                         color='#f2d99b',lod=lod)
        face(m,a,c,facade)
    plant(m,-5,6.45,10.08,1.52,1.19,.9,lod)
    plant(m,2,-8,9.53,1.3,1.32,.53,lod)


draw.angle = 22.3
build = turned(draw)
