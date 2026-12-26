"""Teaberry Lane contemporary house (toa-15650), 1986.

MEASURED: low hip, cross roof, lean-to edges and a central open light court.
FOUND: 2023/2025 MassGIS show the same brown roof, square opening, and
lower eastern roof area and two pale roof caps. The northwest approach is consistent with the record.
INFERRED: cedar siding, pale casing and northwest entry bay.
INVENTED: door and window arrangement, steps, light court finishes and trim.
"""
import math
import os
import sys

from shapely import constrained_delaunay_triangles
from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import W, bx, face, lamp, wall
from mesh import Mesh

NAME = 'cloud_survey_37_toa_15650'
IDS = ['toa-15650']
WALL = '#9b7456'
TRIM = '#ded8c4'
FOUNDATION = '#918575'
ROOF = '#bfa99a'
CROSS_ROOF = '#816f64'
LEAN_ROOF = '#9c9b88'
COURT = box(1.55,1.47,3.53,4.20)


def glazing(x,z=.94,w=1.06,h=1.41):
    return W(x,w,z,z+h,bars=(0,1),depth=.12,frame=TRIM,head=None,sill=False)


def door(x,z=.15,w=1.03):
    return W(x,w,z,z+2.10,door=True,leaf='#6d4d3e',frame=TRIM,head=None,depth=.18)


def side(m,a,b,z,lod,op=(),foot=-.57):
    def draw(f,L):
        wall(f,L,foot,z,WALL,op,lod,slot='clapboard')
        bx(f,.02,L-.02,-.015,.021,foot-.02,.08,FOUNDATION,'concrete')
        if not lod:
            for x in (.025,L-.115):
                bx(f,x,x+.09,-.015,.025,.08,z,TRIM,'wood')
            for opening in op:
                l,r,z0,z1=(opening[key] for key in ('x0','x1','z0','z1'))
                for x0,x1,t0,t1 in ((l-.06,l,z0,z1),(r,r+.06,z0,z1),
                                     (l-.06,r+.06,z1,z1+.06)):
                    bx(f,x0,x1,-.01,.033,t0,t1,TRIM,'wood')
    face(m,a,b,draw)


def patch(m,vertices,h,cut=None,colour=ROOF):
    p=Polygon(vertices)
    if cut is not None:
        p=p.difference(cut)
    tris=constrained_delaunay_triangles(p)
    for tri in tris.geoms:
        coords=orient(tri,sign=1).exterior.coords[:-1]
        m.poly([(x,y,h(x,y)) for x,y in coords],'roof_asphalt',colour)


def hip(m,lod):
    x0,x1,y0,y1=-10.48,8.65,-3.83,9.48
    eave,pitch,over=2.77,.482,.32
    c=(y0+y1)/2
    r0,r1=x0+(y1-y0)/2,x1-(y1-y0)/2
    a,b,d,e=x0-over,x1+over,y0-over,y1+over
    for points,h in (
        ([(a,d),(b,d),(r1,c),(r0,c)],lambda x,y:eave+pitch*(y-y0)),
        ([(a,e),(b,e),(r1,c),(r0,c)],lambda x,y:eave+pitch*(y1-y)),
        ([(a,d),(a,e),(r0,c)],lambda x,y:eave+pitch*(x-x0)),
        ([(b,d),(b,e),(r1,c)],lambda x,y:eave+pitch*(x1-x)),
    ):
        patch(m,points,h,COURT)
    if not lod:
        edge=eave-pitch*over
        for x in (a,b):
            m.box(x-.022,x+.022,d+.024,e-.024,edge-.155,edge-.002,'wood',TRIM)
        for y in (d,e):
            m.box(a+.025,b-.025,y-.022,y+.022,edge-.155,edge-.002,'wood',TRIM)
    c0,d0,c1,d1=COURT.bounds
    ring=[(c0,d0),(c0,d1),(c1,d1),(c1,d0)]
    for i,(x,y) in enumerate(ring):
        u,v=ring[(i+1)%4]
        def top(xx,yy):
            return 2.77+pitch*min(xx-x0,x1-xx,yy-y0,y1-yy)
        path=[(x,y),(u,v)]
        if min(y,v)<c<max(y,v):
            path.insert(1,(x,c))
        for (xx,yy),(uu,vv) in zip(path,path[1:]):
            m.poly([(xx,yy,.28),(uu,vv,.28),(uu,vv,top(uu,vv)+.045),
                    (xx,yy,top(xx,yy)+.045)],'clapboard',WALL)
    m.box(c0,c1,d0,d1,.15,.28,'concrete','#a09987','lrfbd')


def lean(m,lod,x0,x1,y0,y1,high_south,eave=2.72,pitch=.45):
    outer=y1 if high_south else y0
    inner=y0 if high_south else y1
    def h(y):
        return eave+pitch*abs(y-outer)
    over=.30
    far=outer+math.copysign(over,outer-inner)
    near=inner-math.copysign(.13,outer-inner)
    a,b=sorted((far,near))
    z=lambda y:eave+pitch*(y-outer)*math.copysign(1,inner-outer)
    patch(m,[(x0-over,a),(x1+over,a),(x1+over,b),(x0-over,b)],lambda x,y:z(y),colour=LEAN_ROOF)
    p,q=((x1,outer),(x0,outer)) if high_south else ((x0,outer),(x1,outer))
    side(m,p,q,eave,lod,(glazing((x1-x0)*.37,.94,1.36,1.25),))
    for x,sign in ((x0,-1),(x1,1)):
        p=[(x,y0,-.52),(x,y1,-.52),(x,y1,h(y1)),(x,y0,h(y0))]
        m.poly(p if sign>0 else p[::-1],'clapboard',WALL)
    join=[(x0,inner,2.74),(x1,inner,2.74),
          (x1,inner,h(inner)),(x0,inner,h(inner))]
    m.poly(join if high_south else join[::-1],'clapboard',WALL)
    if not lod:
        m.box(x0-over,x1+over,far-.025,far+.025,z(far)-.14,z(far)-.008,'wood',TRIM)


def build(b,lod,m,pieces):
    r=Mesh()
    hip(r,lod)
    side(r,(-10.48,-3.83),(8.65,-3.83),2.77,lod,(glazing(8.1,.88,1.90),))
    side(r,(8.65,9.48),(-10.48,9.48),2.77,lod,
         (glazing(2.0,.83,1.44),door(5.48),glazing(7.44,.86,1.08)))
    side(r,(-10.48,9.48),(-10.48,-3.83),2.77,lod,
         (glazing(4.2,.83,1.58),glazing(9.1,.91,1.34)))
    side(r,(8.65,-3.83),(8.65,9.48),2.77,lod,
         (glazing(3.2,.96,1.48),glazing(8.4,.83,1.53)))
    x0,x1=-.39,8.65
    ridge=4.13
    eave=2.75
    def g(x):
        return 4.96-.491*abs(x-ridge)
    for a,c in ((x0-.32,ridge),(ridge,x1+.32)):
        patch(r,[(a,-10.83),(c,-10.83),(c,1.05),(a,1.05)],lambda x,y:g(x),colour=CROSS_ROOF)
    side(r,(x1,-10.66),(x1,-3.80),eave,lod,
         (glazing(2.15,.82,1.29),glazing(4.43,.84,1.40)))
    side(r,(x0,-3.83),(x0,-10.66),eave,lod,(glazing(3.38,.80,1.58),))
    side(r,(x0,-10.66),(x1,-10.66),eave,lod)
    r.poly([(x0,-10.66,g(x0)),(x1,-10.66,g(x1)),(ridge,-10.66,4.96)],
           'clapboard',WALL)
    for a,c in ((x0-.31,ridge),(ridge,x1+.31)):
        patch(r,[(a,-14.01),(c,-14.01),(c,-10.66),(a,-10.66)],
              lambda x,y: min(g(x),2.77+.465*(y+14.01)),colour=LEAN_ROOF)
    side(r,(x0,-14.01),(x1,-14.01),2.77,lod,
         (glazing(2.2,.79,1.39),glazing(5.0,.80,1.63)))
    side(r,(x1,-14.01),(x1,-10.66),2.77,lod)
    side(r,(x0,-10.66),(x0,-14.01),2.77,lod)
    lean(r,lod,-10.48,-.68,9.48,10.96,True)
    lean(r,lod,-10.48,-3.26,-5.19,-3.83,False)
    if not lod:
        for x,y,z in ((-2.60,4.14,5.34),(4.33,-1.62,4.86)):
            r.tube((x,y,z-.14),(x,y,z+.16),.12,n=10,slot='metal',color='#d3c9b7')
            r.tube((x,y,z+.15),(x,y,z+.22),.22,n=12,slot='paint',color='#e8e3d7')
        r.box(2.45,3.91,9.47,10.02,-.01,.15,'concrete',FOUNDATION)
        r.box(2.36,4.0,9.98,10.31,-.13,.025,'concrete',FOUNDATION)
        r.box(2.39,4.01,9.48,10.38,2.45,2.53,'wood',TRIM)
        face(r,(8.65,9.48),(-10.48,9.48),lambda f,L:lamp(f,6.21,1.99))
    m.add(r,yaw=math.radians(53.83))
