"""Cross-gabled residence and northeast solar wing, survey 38.

MEASURED: the scan shows the main cross ridge, rear gable and lower wing.
FOUND: MassGIS aerial shows the curved drive, northeast solar slopes,
    front approach on the southeast, and rear hardstanding.
INFERRED: the northeast wing serves the drive and the low front bay the walk.
MADE UP: fills and colours below the eaves, opening and entrance details.
"""
import math
from pathlib import Path
import sys

from shapely.geometry import LineString, Point, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import split

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, turned, uv, wall

NAME = 'cloud_survey_38_toa_15227'
IDS = ['toa-15227']
ANGLE = 54
ROOF, WING, PANEL = '#817a6f', '#777970', '#333c41'
SIDING, TRIM, BASE = '#bcb0a1', '#e0dacb', '#928578'
HALL = [(.71,0,10.89),(-.69,0,7.72),(0,.55,10.54),(0,-.34,9.59)]
WEST = [(0,.64,5.20),(0,-.62,9.55)]
WEST_JOINT = [(0,.61,7.36),(0,-.68,9.50),(.42,0,10.93),(-.6,0,5.1)]
REAR = [(.67,0,8.76),(-.73,0,3.3)]
ENTRY = [(.76,0,8.82),(-.65,0,4.45),(0,.66,10.91)]
GARAGE = [(0,.46,6.02),(0,-.44,4.18)]


def groups(x,y):
    if x > 2.48:
        return [GARAGE]
    if y > 6.79:
        return [REAR]
    if x < -7.84:
        return [WEST]
    if y < -7.63:
        return [ENTRY]
    if -.45 < y < 5.50 and x < -5.2:
        return [HALL,WEST_JOINT]
    return [HALL]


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
    for p in [(1,0,-2.48),(0,1,-6.79),(1,0,7.84),(0,1,7.63),
              (0,1,.45),(0,1,-5.5),(1,0,5.2)]:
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
            m.poly(P,'roof_asphalt',WING if p in GARAGE else ROOF)
            m.poly([(x,y,h-.13) for x,y,h in reversed(P)],'paint',TRIM)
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
    for v0,v1,p in [(-5.3,-1.73,GARAGE[0]),(-1.44,1.55,GARAGE[1])]:
        n=8 if not lod else 1
        for k in range(n):
            a,b=6.0+9.25*k/n,6.0+9.25*(k+1)/n-.05
            m.poly([(x,y,z(p,x,y)+.05) for x,y in [(a,v0),(b,v0),(b,v1),(a,v1)]],'paint',PANEL)
    x,y=-5.51,3.55
    h=z(active(x,y),x,y)
    m.box(x-.34,x+.34,y-.26,y+.26,h-.27,h+.72,'brick','#837064','d')


def draw(m,record,lod,pieces):
    ring=uv(record['ring'],ANGLE)
    roof(m,ring,lod)
    def win(x,w,bottom=1.13):
        return W(x,w,bottom,bottom+1.33,bars=(int(w>1.45),1),frame=TRIM,head=None,depth=.17)
    for i,(a,b) in enumerate(zip(ring,ring[1:]+ring[:1])):
        def facade(f,L):
            dx,dy=(b[0]-a[0])/L,(b[1]-a[1])/L
            def top(t):
                x,y=a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])
                return z(active(x-.028*dy,y+.028*dx),x,y)-.118
            n=max(1,math.ceil(L/(1 if lod else .35)))
            ts=[(j/n,top(j/n)) for j in range(n+1)]
            cap=min(h for _,h in ts)-.012
            ops={
                0:[win(2.15,1.28),win(2.15,1.23,3.79)],
                1:[win(1.45,1.17),win(4.45,1.19),win(2.85,1.17,3.76)],
                3:[win(1.56,1.53)],
                5:[win(1.3,1.18)],
                7:[win(2.1,1.6),win(3.96,1.22,3.71)],
                8:[win(1.3,1.24),W(3.41,1.37,.1,2.2,door=True,depth=.22,frame=TRIM),win(5.4,1.20)],
                10:[win(1.02,.95)],
                12:[win(4.0,.92,1.34),win(8.8,.92,1.34)],
                13:[W(1.9,2.61,.03,2.22,door=True,depth=.16,frame=TRIM),
                    W(5.57,2.59,.03,2.22,door=True,depth=.16,frame=TRIM)],
                14:[win(4.1,1.17),win(8.35,1.16)],
                16:[win(1.2,.94)],
                17:[win(2.1,1.62),win(5.1,1.17)],
                18:[win(2.23,1.3),win(5.78,1.78)],
                19:[win(1.83,1.37)],
            }.get(i,[])
            ops=[o for o in ops if o['z1']<cap]
            wall(f,L,-.55,cap,SIDING,ops,lod,'clapboard')
            for (s0,h0),(s1,h1) in zip(ts,ts[1:]):
                f.poly([(s0*L,0,cap),(s1*L,0,cap),(s1*L,0,h1),(s0*L,0,h0)],'clapboard',SIDING)
            if i not in (8, 13):
                bx(f,0,L,0,.018,-.55,-.08,BASE,'concrete','bd')
            if i==8:
                bx(f,2.24,4.59,0,.88,-.23,.10,BASE,'concrete','bd')
                if not lod:
                    for x in (2.46,4.32):
                        bx(f,x-.045,x+.045,.66,.75,.10,2.44,TRIM,'wood')
                    bx(f,2.28,4.49,0,.89,2.44,2.55,TRIM,'wood')
            if not lod and i in (1,8,12,14,18):
                x=L-.19
                bx(f,x-.034,x+.034,0,.07,-.14,top(x/L)-.09,TRIM,'paint')
        face(m,a,b,facade)


draw.angle=ANGLE
build=turned(draw)
