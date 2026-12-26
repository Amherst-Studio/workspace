"""Amherst residence with a long south wing and angled west end, survey 38.

MEASURED: north and south gables have different pitches and ridges. A low
    link reaches the angled northwest wing.
FOUND: both MassGIS aerial vintages place the drive along the east elevation.
    The two main roofs are gray with pale edge trim.
INFERRED: the east paved approaches serve the recessed entrances.
MADE UP: the exact sash, doors and ground-level materials.
"""
import math
from pathlib import Path
import sys

from shapely.geometry import LineString, Point, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import split

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, turned, uv, wall

NAME = 'cloud_survey_38_toa_82'
IDS = ['toa-82']
ANGLE = -4.4
TRIM, SIDING, CONCRETE = '#dedbd0', '#bab7ad', '#9a9589'
ASH, LINK_ASH = '#8c896b', '#696957'
STEM = [(.252,0,4.33),(-.238,0,4.33)]
MID = [(.226,0,4.02),(-.23,0,4.02)]
MAIN = [(.72,0,2.17),(-.224,0,6.79)]
LINK = [(0,.29,1.83),(0,-.27,4.64)]
DIAGONAL = [(.34,.35,5.07),(-.34,-.35,1.84)]


def section(x,y):
    if y < -3.94:
        return STEM
    if y < 2.44:
        return MID
    if x > .53:
        if x < 8.65:
            return MAIN
        return [(-.121,0,4.31)]
    if x < -10.65:
        return DIAGONAL
    return LINK


def z(p,x,y):
    return p[0]*x+p[1]*y+p[2]


def blade(p):
    a,b,c = p
    if abs(a)>abs(b):
        return LineString([((-c+30*b)/a,-30),((-c-30*b)/a,30)])
    return LineString([(-30,(-c+30*a)/b),(30,(-c-30*a)/b)])


def split_at(cells, p):
    return [part for cell in cells for part in split(cell,blade(p)).geoms if part.area>.00003]


def roof(m,ring,lod):
    plan = Polygon(ring).buffer(.2,join_style='mitre')
    cells = [plan]
    for p in [(0,1,3.94),(0,1,-2.44),(1,0,-.53),(1,0,-8.65),(1,0,10.65)]:
        cells = split_at(cells,p)
    roofs = []
    for cell in cells:
        p = cell.representative_point()
        planes = section(p.x,p.y)
        parts = split_at([cell],[a-b for a,b in zip(*planes)]) if len(planes)==2 else [cell]
        for part in parts:
            part = orient(part.simplify(.0001))
            s = part.representative_point()
            plane = min(planes,key=lambda p:z(p,s.x,s.y))
            roofs.append((part,plane))
            xy = list(part.exterior.coords)[:-1]
            tops = [(x,y,z(plane,x,y)) for x,y in xy]
            m.poly(tops,'roof_asphalt',LINK_ASH if planes in (LINK,DIAGONAL) else ASH)
            m.poly([(x,y,h-.12) for x,y,h in reversed(tops)],'paint',TRIM)
            for a,b in zip(tops,tops[1:]+tops[:1]):
                center = Point((a[0]+b[0])*.5,(a[1]+b[1])*.5)
                if plan.boundary.distance(center)<.001:
                    m.poly([(a[0],a[1],a[2]-.12),(b[0],b[1],b[2]-.12),b,a],'paint',TRIM)
    for part,p in roofs:
        coords = list(part.exterior.coords)
        for a,b in zip(coords,coords[1:]):
            d = math.dist(a,b)
            if d<.03:
                continue
            mx=(a[0]+b[0])*.5+.025*(b[1]-a[1])/d
            my=(a[1]+b[1])*.5-.025*(b[0]-a[0])/d
            if not plan.contains(Point(mx,my)):
                continue
            q = min(section(mx,my),key=lambda r:z(r,mx,my))
            if z(p,mx,my)-z(q,mx,my)>.095:
                ha,hb=z(p,*a)-.11,z(p,*b)-.11
                m.poly([(*a,min(ha-.004,z(q,*a)-.13)),(*b,min(hb-.004,z(q,*b)-.13)),
                        (*b,hb),(*a,ha)],'clapboard',SIDING)
    # Two small roof fixtures visible on the main roofs.
    for x,y,plane,color in [(.7,-10.2,STEM[1],'#615e55'),(5.35,8.5,MAIN[1],TRIM)]:
        h=z(plane,x,y)
        m.box(x-.24,x+.24,y-.39,y+.39,h-.27,h+.32,'metal_panel',color,'d')


def draw(m,b,lod,pieces):
    ring=uv(b['ring'],ANGLE)
    roof(m,ring,lod)
    def window(x,width,bottom=1.11,height=1.20):
        return W(x,width,bottom,bottom+height,bars=(1,1),head=None,frame=TRIM,depth=.12)
    def entry(x,bottom):
        return W(x,1.08,bottom,bottom+2.10,door=True,frame=TRIM,depth=.16)
    for i,(a,b) in enumerate(zip(ring,ring[1:]+ring[:1])):
        def facade(f,length):
            dx,dy=(b[0]-a[0])/length,(b[1]-a[1])/length
            def top(t):
                x,y=a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t
                if i == 4:
                    return -.121*x+4.31-.11
                return min(z(p,x,y) for p in section(x-.028*dy,y+.028*dx))-.11
            n=max(1,math.ceil(length/(1 if lod else .36)))
            seq = [(j/n,top(j/n)) for j in range(n+1)]
            cap=min(h for _,h in seq)-.01
            openings = {
                0:[window(2.1,1.19),entry(6.2,.54),window(8.75,1.28),window(11.2,1.3)],
                2:[window(1.83,1.27,.88),entry(4.68,.40)],
                4:[window(1.84,1.22,.77),entry(5.0,.28),window(8.28,1.26,.84)],
                5:[window(2.37,1.29),window(5.26,1.55),window(8.65,1.28)],
                7:[window(2.44,1.52,.94)],
                9:[window(1.26,.93,.94)],
                10:[window(2.75,1.34,.91),window(5.14,1.18,.91)],
                11:[window(3.21,1.27,.83)],
                12:[window(2.7,1.21,.95),window(5.92,1.30,.95)],
                14:[window(2.5,.96,.91),window(5.48,1.31,.88)],
                19:[window(2.37,1.4,.86)],
                21:[window(2.71,1.36),window(6.52,1.26),window(10.6,1.37)],
                22:[window(2.4,1.16,1.13),window(7.5,1.23,1.13)],
            }.get(i,[])
            openings=[o for o in openings if o['z1']<cap]
            foot=-1.78 if i in (10,11,12) else -.59
            wall(f,length,foot,cap,SIDING,openings,lod,'clapboard')
            for (a0,h0),(a1,h1) in zip(seq,seq[1:]):
                f.poly([(a0*length,0,cap),(a1*length,0,cap),
                        (a1*length,0,h1),(a0*length,0,h0)],'clapboard',SIDING)
            for o in openings:
                if not o.get('door'):
                    continue
                x=(o['x0']+o['x1'])/2
                zb=o['z0']
                bx(f,x-.83,x+.83,0,.72,zb-.49,zb,CONCRETE,'concrete','bd')
                bx(f,x-.83,x+.83,.72,1.0,zb-.49,zb-.17,CONCRETE,'concrete','bd')
                if not lod:
                    bx(f,x+.64,x+.79,.01,.13,zb+1.83,zb+2.04,'#4c4a44','metal_panel')
            if not lod and length>7:
                x=length-.26
                bx(f,x-.039,x+.039,0,.079,-.1,top(x/length)-.09,TRIM,'paint')
        face(m,a,b,facade)


draw.angle = ANGLE
build = turned(draw)
