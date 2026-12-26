"""Separate north garage and high cross-gabled residence, survey 38.

MEASURED: the high main ridge and two storey envelope are separate from
    the lower garage gable joined by a small roof.
FOUND: the 2023 and 2025 MassGIS aerials show the drive reaching the garage,
    darker main pitches and a south patio beside the stepped perimeter.
INFERRED: the garage openings face the drive and an approach turns toward
    the north of the main residence.
MADE UP: exact elevations, openings and trim below the roof.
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

NAME = 'cloud_survey_38_toa_73'
IDS = ['toa-73']
ANGLE=36.4
ROOF,GARAGE_ROOF='#79736a','#827c72'
SIDING,TRIM,BASE='#ad9d8b','#d9d1c1','#8b8073'
MAIN = [(0.754, 0.098, 11.105), (-0.625, -0.19, 10.875), (-0.115, -0.611, 9.633), (-0.183, 0.676, 14.004)]
GARAGE = [(0.654, -0.411, 14.534), (-0.677, 0.404, 0.548)]
CONNECT = [(-0.19, 0, 5.203)]
WEST = [(-0.003, -0.384, 4.736), (-0.011, 0.547, 8.892)]
EAST_LOW = [(-0.037, -0.009, 4.499)]
PORCH = [(-0.018, -0.067, 3.653)]
BACK_GABLE = [(0.683, 0.016, 9.698), (-0.667, 0.038, 8.252), (-0.002, 0.63, 14.653)]
BOUNDARIES=[(0,1,-9.65),(0,1,-3.61),(1,0,-8.85),(1,0,6.49),
            (0,1,9.70),(1,0,-2.73)]


def groups(x,y):
    if y>9.65:
        return [GARAGE]
    if y>3.61:
        return [CONNECT]
    if x>8.85:
        return [EAST_LOW]
    if y<-9.70 and x>2.73:
        return [PORCH]
    if x<-6.49:
        return [WEST]
    return [MAIN,BACK_GABLE] if y<-9.70 else [MAIN]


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
                m.poly(corners,'roof_asphalt',GARAGE_ROOF if p in GARAGE else ROOF)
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
    for x,y,w,h in ((-.85,-4.5,.5,.80),(-2.81,-8.64,.55,.50)):
        base=z(active(x,y),x,y)
        m.box(x-w/2,x+w/2,y-.28,y+.28,base-.22,base+h,'brick','#776056','d')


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
                0:[win(2.14,1.61)],
                1:[win(2.11,1.48),win(2.05,1.38,3.79)],
                2:[win(1.08,1.17),door(3.38,1.50)],
                3:[win(2.02,1.42),win(4.71,1.21),win(2.65,1.22,3.33)],
                4:[win(2.44,1.40)],
                5:[door(1.98,2.92,.05),door(5.61,2.91,.05)],
                6:[win(3.12,1.43),win(6.55,1.54)],
                7:[win(3.0,1.17)],8:[win(1.31,1.04)],
                9:[win(1.51,1.44)],
                11:[win(.49,.54)],
                14:[win(.90,.87)],
                15:[win(1.52,1.25),win(4.61,1.64)],
                16:[win(2.25,1.48)],17:[win(1.67,1.22)],
                19:[win(2.72,1.36),door(6.22,1.87),win(9.72,1.31),win(12.24,1.19)],
                20:[win(2.88,1.31),win(5.73,1.88),win(8.83,1.30)],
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
            if not lod and i in (2,5,7,15,19,20):
                x=L-.20
                bx(f,x-.037,x+.037,0,.08,-.36,top(x/L)-.11,TRIM,'paint')
        face(m,a,b,facade)


draw.angle=ANGLE
build=turned(draw)
