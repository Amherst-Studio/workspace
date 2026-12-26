"""Hipped contemporary residence around a southeast terrace, survey 38.

MEASURED: the roofs are under 8.4 m inside the footprint aside from local
    treetop returns. The long west roof meets the northeast and southeast hips.
FOUND: MassGIS aerials show the north drive, V-shaped roof junction
    and the lower walls facing the southeast terrace.
INFERRED: north is the entrance approach and the terrace faces south and east.
MADE UP: exact sash and door positions, siding and small trim details.
"""
import math
from pathlib import Path
import sys

from shapely import constrained_delaunay_triangles
from shapely.geometry import LineString, Point, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import split

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, turned, uv, wall

NAME = 'cloud_survey_38_toa_15569'
IDS = ['toa-15569']
ANGLE = 6.4
ROOF, WING = '#6e7773', '#8b9186'
SIDING, TRIM, BASE = '#bcb5a5', '#e0ddd0', '#908a80'


def east(u,v,c):
    angle=math.radians(-49.7)
    return u*math.cos(angle)-v*math.sin(angle),u*math.sin(angle)+v*math.cos(angle),c


WEST = [(0.554, -0.187, 14.06), (0.075, 0.611, 6.871), (-0.032, -0.837, 8.477)]
CENTER = [(0.058, 0.717, 8.052), (-0.066, -0.958, 8.751), (0.48, 0.002, 11.278)]
DORMER = [(0.762, -0.004, 12.017), (-0.839, -0.015, 2.034), (-0.015, -0.412, 8.434)]
NORTH = [(0.637, -0.739, 3.554), (-0.355, 0.399, 9.927), (-0.784, -0.632, 18.244), (0.343, 0.286, 4.388)]

SOUTH = [(0.402, -0.296, 4.865), (-0.481, 0.592, 13.762), (0.573, 0.457, 6.634), (-0.655, -0.263, 10.4)]

BAY = [(0.836, -0.009, 8.449), (-0.816, -0.002, 7.24), (-0.003, 0.508, 9.209)]
BOUNDARIES=[(1,0,8.88),(1,0,3.6),(1,0,-1.12),
            (0,1,-2.12),(0,1,2.4),(1,0,3.27),east(0,1,-6.12),east(1,0,-3.44)]


def groups(x,y):
    ue,ve=uv([(x,y)],-49.7)[0]
    if ue>3.44 and ve>6.12:
        return [NORTH]
    if ue>3.44 and x>1.12 and ve<6.12:
        return [SOUTH]
    if x<-8.88:
        return [WEST]
    if -8.88<x<-3.6 and y>2.12:
        return [CENTER,DORMER]
    if -3.27 < x < 1.12 and y < -2.4:
        return [CENTER,BAY]
    if ue<3.44 and x>1.12:
        return [CENTER,NORTH]
    return [CENTER]


def z(p,x,y):
    return p[0]*x+p[1]*y+p[2]


def active(x,y):
    return max((min(pp,key=lambda p:z(p,x,y)) for pp in groups(x,y)),key=lambda p:z(p,x,y))


def cut(p):
    a,b,c=p
    if abs(a)>abs(b):
        return LineString([((-c+40*b)/a,-40),((-c-40*b)/a,40)])
    return LineString([(-40,(-c+40*a)/b),(40,(-c-40*a)/b)])


def roof(m, ring, lod):
    plan = Polygon(ring).buffer(.23,join_style='mitre')
    cells = [plan]
    def apply(cells,p):
        return [part for cell in cells for part in split(cell,cut(p)).geoms if part.area>.00055]
    for p in BOUNDARIES:
        cells = apply(cells,p)
    roofs=[]
    for cell in cells:
        t=cell.representative_point()
        variants=[p for g in groups(t.x,t.y) for p in g]
        parts=[cell]
        for j,p in enumerate(variants):
            for q in variants[:j]:
                eq=[a-b for a,b in zip(p,q)]
                if abs(eq[0])+abs(eq[1])>1e-8:
                    parts=apply(parts,eq)
        for part in parts:
            part=orient(part.simplify(.001))
            pt=part.representative_point()
            p=active(pt.x,pt.y)
            roofs.append((part,p))
            xy=[]
            for point in list(part.exterior.coords)[:-1]:
                if not xy or math.dist(xy[-1],point)>.001:
                    xy.append(point)
            if len(xy)>2 and math.dist(xy[0],xy[-1])<.001:
                xy.pop()
            if len(xy)<3:
                continue
            P=[(x,y,z(p,x,y)) for x,y in xy]
            for tri in constrained_delaunay_triangles(Polygon(xy)).geoms:
                if tri.area < .00001:
                    continue
                corners = [(x,y,z(p,x,y)) for x,y in list(orient(tri).exterior.coords)[:3]]
                m.poly(corners,'roof_asphalt',WING if p in NORTH or p in SOUTH else ROOF)
                m.poly([(x,y,h-.13) for x,y,h in reversed(corners)],'paint',TRIM)
            for a,b in zip(P,P[1:]+P[:1]):
                mid=Point((a[0]+b[0])*.5,(a[1]+b[1])*.5)
                if plan.boundary.distance(mid)<.001:
                    m.poly([(a[0],a[1],a[2]-.13),(b[0],b[1],b[2]-.13),b,a],'paint',TRIM)
    for cell,p in roofs:
        pts=list(cell.exterior.coords)
        for a,b in zip(pts,pts[1:]):
            L=math.dist(a,b)
            if L<.04:
                continue
            x=(a[0]+b[0])*.5+.02*(b[1]-a[1])/L
            y=(a[1]+b[1])*.5-.02*(b[0]-a[0])/L
            if not plan.contains(Point(x,y)):
                continue
            q=active(x,y)
            if z(p,x,y)-z(q,x,y)>.14:
                h0,h1=z(p,*a)-.115,z(p,*b)-.115
                m.poly([(*a,min(h0-.004,z(q,*a)-.125)),(*b,min(h1-.004,z(q,*b)-.125)),
                        (*b,h1),(*a,h0)],'clapboard',SIDING)
    for x,y,w,h in [(-11.7,1.5,.52,.28),(-4.9,-1.5,.63,.42),(7.92,1.61,.42,.19)]:
        base=z(active(x,y),x,y)
        m.box(x-w/2,x+w/2,y-.26,y+.26,base-.25,base+h,'metal_panel','#6b6960','d')


def draw(m,record,lod,pieces):
    ring=uv(record['ring'],ANGLE)
    roof(m,ring,lod)
    def win(x,width,bottom=1.17):
        return W(x,width,bottom,bottom+1.34,bars=(int(width>1.4),1),head=None,frame=TRIM,depth=.17)
    def door(x,w,bottom=.18):
        return W(x,w,bottom,bottom+2.10,door=True,depth=.20,frame=TRIM)
    for i,(a,b) in enumerate(zip(ring,ring[1:]+ring[:1])):
        def facade(f,L):
            dx,dy=(b[0]-a[0])/L,(b[1]-a[1])/L
            def top(t):
                x,y=a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])
                return z(active(x-.03*dy,y+.03*dx),x,y)-.12
            n=max(1,math.ceil(L/(.92 if lod else .34)))
            seq=[(j/n,top(j/n)) for j in range(n+1)]
            cap=min(h for _,h in seq)-.012
            ops={
                0:[win(2.4,1.3),win(6.73,1.52),door(10.06,1.65),
                   win(13.45,2.4),win(18.16,1.42),win(20.5,1.27)],
                2:[win(1.31,1.13)],3:[win(2.1,1.06)],
                4:[win(2.2,1.65),win(4.7,1.51)],
                6:[win(2.05,1.38),door(5.54,1.95),win(7.2,1.22)],
                8:[win(1.05,1.03)],
                10:[win(2.0,1.34),win(4.68,1.68),win(6.35,1.22)],
                11:[win(2.21,1.36),door(5.63,1.93)],
                12:[win(2.13,1.37)],13:[door(3.31,2.0),win(5.85,1.63)],
                14:[win(2.5,1.31),win(5.9,1.29)],15:[win(3.34,1.46)],
            }.get(i,[])
            ops=[o for o in ops if o['z1']<cap]
            wall(f,L,-.68,cap,SIDING,ops,lod,'clapboard')
            for (s0,h0),(s1,h1) in zip(seq,seq[1:]):
                f.poly([(s0*L,0,cap),(s1*L,0,cap),(s1*L,0,h1),(s0*L,0,h0)],'clapboard',SIDING)
            for o in ops:
                if o.get('door'):
                    x=(o['x0']+o['x1'])/2
                    bx(f,o['x0']-.23,o['x1']+.23,0,.81,-.46,o['z0'],BASE,'concrete','bd')
                    if not lod:
                        bx(f,x-.10,x+.10,0,.12,o['z1']+.20,o['z1']+.40,'#4d4c46','metal_panel')
            if not lod and i in (0,3,6,10,13,15):
                x=L-.20
                bx(f,x-.037,x+.037,0,.08,-.36,top(x/L)-.11,TRIM,'paint')
        face(m,a,b,facade)


draw.angle=ANGLE
build=turned(draw)
