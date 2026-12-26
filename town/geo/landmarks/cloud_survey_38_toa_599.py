"""Courtyard house with a covered link to a southwest wing, survey 38.

MEASURED: the scan distinguishes the 10.3 m north roof from lower west
    and south gables, the low covered link, and the detached-looking end.
FOUND: 2023 and 2025 MassGIS images show the loop drive, gables, two west
    dormers and the end wing. The assessor's land-use text describes the parcel.
INFERRED: the entries face the paved courtyard, with secondary exits at the back.
MADE UP: opening layout, downpipes and colours below the eaves.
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

NAME = 'cloud_survey_38_toa_599'
IDS = ['toa-599']
ANGLE=-12
ROOF,LINK_ROOF='#858981','#777970'
SIDING,TRIM,BASE='#c4beb0','#e3ded1','#958b7e'
GROUND=[.17,.37,-.05,-.28,-.26,-.41,-1.07,-1.15,-1.68,-1.65,-1.93,-1.94,
        -1.98,-2.21,-2.50,-2.93,-3.07,-3.54,-3.49,-3.65,-3.18,-3.85,
        -3.26,-2.99,-2.92,-2.67,-2.32,-2.23,-2.24,-2.04,-1.91,-1.67,
        -.79,-.72,-.83,-.53,-.68,-.13]
WEST = [(0.04, 0.79, 7.176), (-0.027, -0.514, 10.004), (0.521, 0.013, 13.285), (-0.799, 0.078, 7.264)]
DORMER_A = [(0.865, 0.01, 15.472), (-0.744, -0.002, 1.381), (-0.012, 0.447, 8.504)]
DORMER_B = [(0.865, 0.005, 11.169), (-0.781, 0.005, 4.986), (-0.002, 0.429, 8.493)]
NORTH = [(0.791, 0.054, 4.506), (-0.844, 0.06, 16.501), (-0.19, 0.49, 9.127), (0.147, -0.575, 15.18)]
TOWER = [(0.568, -0.015, 5.964), (-0.59, 0, 9.77), (0.002, -0.661, 17.512), (0, 0.56, 0.91)]
SOUTH = [(0.052, 0.569, 6.625), (-0.01, -0.778, 12.134), (0.66, 0, 3.44), (-0.424, 0.003, 16.063)]
LINK = [(-0.198, 0.013, 2.214)]
PORCH = [(-0.018, 0.29, 5.79)]
GARAGE = [(-0.01, 0.566, 17.767), (0, -0.65, -6.364), (0.559, -0.118, 12.238), (-0.635, 0.148, 1.981)]
BOUNDARIES=[(0,1,16.11),(0,1,2.84),(0,1,-4.98),(1,0,11.78),
            (1,0,2.22),(1,0,-1.28),(0,1,-.35),(1,0,-10.3),(1,0,6.78),(0,1,-.1),(1,0,-3.1),
            (1,0,-11.75),(1,0,-2.56),(0,1,-6.16)]


def groups(x,y):
    if y<-16.11:
        return [GARAGE]
    if x<-11.78 and y<-2.84:
        return [LINK]
    if (x<-2.22 or (x<1.28 and y>.35)) and y<4.98:
        if y<.1:
            return [WEST,DORMER_A] if x<-6.78 else [WEST,DORMER_B]
        return [WEST]
    if y>6.16:
        return [NORTH,TOWER] if x<3.1 else [NORTH]
    if x>10.3:
        return [SOUTH]
    if x>2.56 and y<4.98:
        return [NORTH,SOUTH]
    if x>3.1:
        return [NORTH]
    return [PORCH]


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
                m.poly(corners,'roof_asphalt',LINK_ROOF if p in LINK or p in GARAGE else ROOF)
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
    for x,y,w,h in ((8.1,8.5,.76,.52),(-6.13,3.39,.64,.55),(11.7,3.21,.53,.40)):
        base=z(active(x,y),x,y)
        m.box(x-w/2,x+w/2,y-.28,y+.28,base-.29,base+h,'brick','#827872','d')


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
                1:[door(3.10,2.47,.16),door(6.26,2.42,.16)],
                2:[win(2.58,1.31),win(6.33,1.26)],
                4:[win(3.10,1.18),win(7.43,1.28),win(10.45,1.17)],
                5:[win(2.33,2.2,.47),win(5.98,1.73,.48),win(9.14,1.69,.30),win(3.08,1.33,3.16),win(7.30,1.32,3.16)],
                7:[door(1.52,1.45,-1.25)],
                9:[win(2.23,1.43,.29),door(4.72,1.42,-1.68),win(7.36,1.71,.25),win(2.23,1.40,2.76),win(4.87,1.52,2.91),win(7.36,1.41,2.78)],
                16:[win(1.6,1.22,-.68)],
                19:[win(1.72,1.37,-.63),win(3.24,.94,.95)],
                20:[win(2.14,1.31,-.59),win(6.65,1.62,-.71),win(9.1,1.40,.97)],
                21:[win(2.1,1.44,-.48),win(4.65,1.51,.89)],
                27:[win(1.73,1.19,-.54)],
                30:[win(2.08,1.82),win(5.37,1.44),win(8.87,1.44)],
                31:[win(2.08,1.82),win(5.37,1.44),win(8.87,1.44),
                    win(2.08,1.4,3.53),win(5.37,1.32,3.53),win(8.87,1.35,3.53)],
                35:[win(1.64,1.28)],
                36:[win(3.13,1.37),win(7.22,1.39),win(12.5,1.33)],
                37:[win(3.23,1.49)],
            }.get(i,[])
            ops=[o for o in ops if o['z1']<cap]
            foot=min(-.65,GROUND[i]-.36,GROUND[(i+1)%len(ring)]-.36)
            wall(f,L,foot,cap,SIDING,ops,lod,'clapboard')
            for (s0,h0),(s1,h1) in zip(seq,seq[1:]):
                f.poly([(s0*L,0,cap),(s1*L,0,cap),(s1*L,0,h1),(s0*L,0,h0)],'clapboard',SIDING)
            for o in ops:
                if o.get('door'):
                    x=(o['x0']+o['x1'])/2
                    bx(f,o['x0']-.23,o['x1']+.23,0,.81,o['z0']-.34,o['z0'],BASE,'concrete','bd')
                    if not lod:
                        bx(f,x-.10,x+.10,0,.12,o['z1']+.20,o['z1']+.40,'#4d4c46','metal_panel')
            if not lod and i in (4,5,9,20,30,36):
                x=L-.20
                bx(f,x-.037,x+.037,0,.08,-.36,top(x/L)-.11,TRIM,'paint')
        face(m,a,b,facade)


draw.angle=ANGLE
build=turned(draw)
