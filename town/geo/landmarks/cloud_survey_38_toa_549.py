"""Contemporary residence and offset low wing, survey 38.

MEASURED: one hipped main roof, low neck and intersecting wing gables.
FOUND: circular west drive, pale small west canopy and dark solar arrays
    on the low southern wing, visible in the 2025 MassGIS aerial.
INFERRED: doors meet the drive and the paths on its west and south.
MADE UP: walls below the eaves, opening details and exact canopy framing.
"""
import math
from pathlib import Path
import sys

from shapely.geometry import LineString, Point, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import split

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, opening, uv, wall

NAME = 'cloud_survey_38_toa_549'
IDS = ['toa-549']
TRIM, WALL, WING = '#ddd9cc', '#c0b9aa', '#a5a7a1'
HOUSE_ROOF, WING_ROOF, PANEL = '#827f76', '#656763', '#383f45'
NORTH_ANGLE, WING_ANGLE = 76.8, 50.8


def north(u, v, c):
    angle = math.radians(NORTH_ANGLE)
    return (u*math.cos(angle)-v*math.sin(angle),
            u*math.sin(angle)+v*math.cos(angle), c)


def south(u, v, c):
    angle = math.radians(WING_ANGLE)
    return (u*math.cos(angle)-v*math.sin(angle),
            u*math.sin(angle)+v*math.cos(angle), c)


HIP = [north(0,.258,7.64),north(0,-.262,7.53),
       north(.309,0,3.35),north(-.278,0,11.67)]
MIDDLE = [north(0,.27,5.27),north(0,-.24,4.99),north(.45,0,3.36)]
NORTH_SHED = [north(-.035,.025,4.26)]
NECK = [south(.143,0,4.69),south(-.118,0,2.03)]
GABLE = [south(.70,0,13.30),south(-.44,0,-.38)]
CROSS = [south(.112,.66,10.09),south(-.107,-.64,-2.25)]
GROUPS = (HIP, MIDDLE, NORTH_SHED, NECK, GABLE, CROSS)
LIMITS = [north(1,0,-7.64),north(1,0,-21.04),north(1,0,2.67),
          south(0,1,4.47),south(1,0,15.15)]


def z(p, x, y):
    a, b, c = p
    return a*x+b*y+c


def group(x, y):
    (u, v), (su, sv) = uv([(x,y)], NORTH_ANGLE)[0], uv([(x,y)], WING_ANGLE)[0]
    if u > 21.04:
        return NORTH_SHED
    if u > 7.64:
        return HIP
    if u > -2.67:
        return MIDDLE
    if sv > -4.47:
        return NECK
    if su < -15.15:
        return CROSS
    return GABLE


def divider(a, b, c):
    if abs(a) > abs(b):
        return LineString([((-c+50*b)/a,-50),((-c-50*b)/a,50)])
    return LineString([(-50,(-c+50*a)/b),(50,(-c-50*a)/b)])


def draw_roof(m, ring, lod):
    plan = Polygon(ring).buffer(.23, join_style='mitre')
    regions = [plan]
    for line in LIMITS:
        regions = [p for r in regions for p in split(r,divider(*line)).geoms if p.area>.00001]
    roof_faces = []
    for region in regions:
        center = region.representative_point()
        planes = group(center.x,center.y)
        cells = [region]
        for k, p in enumerate(planes):
            for other in planes[:k]:
                line = divider(*(u-v for u,v in zip(p,other)))
                cells = [part for cell in cells for part in split(cell,line).geoms if part.area>.00001]
        colour = HOUSE_ROOF if planes is HIP or planes is MIDDLE else WING_ROOF
        for cell in cells:
            cell = orient(cell.simplify(.00005))
            p = cell.representative_point()
            plane = min(planes,key=lambda g:z(g,p.x,p.y))
            roof_faces.append((cell,plane))
            xy = list(cell.exterior.coords)[:-1]
            roof = [(x,y,z(plane,x,y)) for x,y in xy]
            m.poly(roof,'roof_asphalt',colour)
            m.poly([(x,y,h-.13) for x,y,h in reversed(roof)],'paint',TRIM)
            for a,b in zip(roof,roof[1:]+roof[:1]):
                mid = Point((a[0]+b[0])*.5,(a[1]+b[1])*.5)
                if plan.boundary.distance(mid)<.001:
                    m.poly([(a[0],a[1],a[2]-.13),(b[0],b[1],b[2]-.13),b,a],'paint',TRIM)
    # Vertical cladding between volumes with unequal eaves.
    for cell, upper in roof_faces:
        for a,b in zip(cell.exterior.coords, list(cell.exterior.coords)[1:]):
            length = math.dist(a,b)
            if length < .04:
                continue
            dx,dy = (b[0]-a[0])/length,(b[1]-a[1])/length
            x,y = (a[0]+b[0])*.5+.015*dy,(a[1]+b[1])*.5-.015*dx
            if not plan.contains(Point(x,y)):
                continue
            lower = min(group(x,y),key=lambda p:z(p,x,y))
            if z(upper,x,y) < z(lower,x,y)+.09:
                continue
            h0,h1 = z(upper,*a)-.12,z(upper,*b)-.12
            l0,l1 = min(h0-.004,z(lower,*a)-.12),min(h1-.004,z(lower,*b)-.12)
            m.poly([(*a,l0),(*b,l1),(*b,h1),(*a,h0)],'clapboard',WALL)

    c,s = math.cos(math.radians(WING_ANGLE)),math.sin(math.radians(WING_ANGLE))
    for a,b,d,e in [(-12.64,-9.6,-13.43,-5.16),(-24.7,-15.63,-6.1,-4.3)]:
        count = max(1,round((e-d)/1.14)) if not lod else 1
        for i in range(count):
            low,high = d+(e-d)*i/count,d+(e-d)*(i+1)/count-.032
            points = [(u*c-v*s,u*s+v*c) for u,v in ((a,low),(b,low),(b,high),(a,high))]
            patch = Polygon(points)
            for surface, plane in roof_faces:
                if plane not in (GABLE[1], CROSS[1]):
                    continue
                visible = patch.intersection(surface.buffer(-.025)).intersection(plan.buffer(-.14))
                if visible.geom_type != 'Polygon' or visible.area < .035:
                    continue
                m.poly([(x,y,z(plane,x,y)+.045)
                        for x,y in list(orient(visible).exterior.coords)[:-1]], 'paint', PANEL)
    # Two roof fixtures resolved in both the scan and the aerial.
    c,s = math.cos(math.radians(NORTH_ANGLE)),math.sin(math.radians(NORTH_ANGLE))
    for u,v,w,h in ((15.2,-.1,.58,.60),(10.8,-2.55,.66,.46)):
        x,y = u*c-v*s,u*s+v*c
        floor = min(z(p,x,y) for p in HIP)
        m.box(x-w/2,x+w/2,y-.28,y+.28,floor-.18,floor+h,'metal_panel','#89857b','d')


def build(record, lod, m, pieces):
    ring = [tuple(x) for x in record['ring']]
    draw_roof(m,ring,lod)
    def window(x,w,z0=1.12):
        return W(x,w,z0,z0+1.28,bars=(int(w>1.3),1),head=None,depth=.15,frame=TRIM)
    for i,(a,b) in enumerate(zip(ring,ring[1:]+ring[:1])):
        def facade(f, length):
            dx,dy = (b[0]-a[0])/length,(b[1]-a[1])/length
            def top(t):
                x,y = a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])
                planes = group(x-.03*dy,y+.03*dx)
                return min(z(p,x,y) for p in planes)-.12
            count = max(1,math.ceil(length/(.9 if lod else .35)))
            ts = [(j/count,top(j/count)) for j in range(count+1)]
            cap = min(h for _,h in ts)-.01
            openings = {
                0: [window(3.7,1.63),window(9.2,1.28)],
                5: [window(2.2,1.35),window(6.05,1.45),window(9.2,1.12)],
                7: [window(1.6,1.7),window(4.7,1.43),window(4.7,1.28,3.92)],
                10: [window(2.85,1.5,.85)],
                12: [window(2.25,1.25),window(4.6,1.32)],
                13: [window(3.0,2.1),W(6.0,1.77,-.62,1.48,door=True,frame=TRIM,depth=.18),
                     window(9.9,1.52),window(11.9,1.17),window(6.0,1.65,3.91)],
                15: [window(3.2,1.51,.86),window(7.1,1.17,.92)],
                16: [W(4.12,2.78,.12,2.25,door=True,frame=TRIM,depth=.17)],
                17: [window(2.1,1.82,.98),window(5.4,1.36,.84)],
                19: [window(2.6,1.18,1.08)],
                20: [window(3.6,1.57,.95)],
                22: [window(2.8,1.24),window(8.1,1.56)],
            }.get(i,[])
            openings = [o for o in openings if o['z1']<cap]
            colour = WALL if i in range(2,16) else WING
            wall(f,length,-1.15,cap,colour,openings,lod,'clapboard')
            upper = ([window(x,w,3.65) for x,w in ((3.0,1.42),(6.0,1.5),(9.9,1.12))]
                     if i == 13 else [])
            upper = [o for o in upper if o['z0'] > cap and o['z1']+.12 <
                     min(top(o['x0']/length),top(o['x1']/length))]
            stops = sorted({t*length for t,_ in ts} |
                           {o[k] for o in upper for k in ('x0','x1')})
            for left,right in zip(stops,stops[1:]):
                h0,h1 = top(left/length),top(right/length)
                hole = next((o for o in upper if o['x0']-.001 <= left and right <= o['x1']+.001),None)
                low = cap
                if hole:
                    bx(f,left,right,-.004,0,cap,hole['z0'],colour,'clapboard','lrdu')
                    low = hole['z1']
                f.poly([(left,0,low),(right,0,low),(right,0,h1),(left,0,h0)],'clapboard',colour)
            for o in upper:
                if lod:
                    bx(f,o['x0'],o['x1'],0,.016,o['z0'],o['z1'],'#37464b','glass','bdulr')
                else:
                    opening(f,o,colour,'clapboard')
            if i in (0,5,7,12,15,20,22):
                bx(f,0,length,0,.018,-1.15,-.35,'#9a9388','concrete','bd')
            if i == 13:
                bx(f,4.84,7.16,0,1.3,-1.02,-.62,'#9f978a','concrete','bd')
                bx(f,4.57,7.47,0,1.54,2.0,2.17,TRIM,'paint')
                if not lod:
                    for x in (4.73,7.31):
                        bx(f,x-.049,x+.049,1.34,1.44,-.63,2.01,TRIM,'paint')
            if i == 16:
                bx(f,2.4,5.85,0,.67,-.14,.12,'#a5a19a','concrete','bd')
            if not lod and i in (5,13,16,17,22):
                x = length-.19
                bx(f,x-.039,x+.039,0,.08,-.36,top(x/length)-.10,TRIM,'paint')
                if i in (13,16):
                    x = 7.05 if i==13 else 5.76
                    bx(f,x-.105,x+.105,0,.15,1.62,1.83,'#4e504d','metal_panel')
        face(m,a,b,facade)
