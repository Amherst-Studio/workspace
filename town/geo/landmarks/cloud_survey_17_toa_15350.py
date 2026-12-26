"""Contemporary Amherst residence with angled garage and rear pavilion.

MEASURED: offset left and center ridges, skewed garage, low connectors and
deck. FOUND: roof footprint, northeast driveway and rear deck in public
aerials. INFERRED: entrance positions along the front and deck.
MADE UP: façade finishes, exact openings, guard design and service fittings.
"""
import math
import sys
from pathlib import Path

from shapely.geometry import LineString, MultiPoint, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import split

sys.path.insert(0,str(Path(__file__).resolve().parent))
from old_campus_common import Mesh,W,bx,face,q,turned,uv,wall

ID='toa-15350'
IDS=[ID]
NAME='cloud_survey_17_toa_15350'
SEAT={ID:0.0}
ANGLE=-14.98
ROOF='#777e74'
SIDING='#a7aa9e'
TRIM='#dedacd'
STONE='#8e9285'
DECK='#9b8971'
FOOT=-1.44


def rect(x0,y0,x1,y1):
    return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]


def roof(mesh,footprint,planes,elevations,lod):
    shape=Polygon(footprint)
    dividers=[]
    for i,(a,b,c) in enumerate(planes):
        for d,e,f in planes[:i]:
            x,y,z=a-d,b-e,c-f
            if abs(x)+abs(y)<1e-9:
                continue
            if abs(x)>abs(y):
                dividers.append(LineString([(-(y*t+z)/x,t) for t in (-45,45)]))
            else:
                dividers.append(LineString([(t,-(x*t+z)/y) for t in (-45,45)]))

    def h(x,y):
        return min(a*x+b*y+c for a,b,c in planes)

    panels=[shape]
    for line in dividers:
        panels=[face_ for parent in panels for face_ in split(parent,line).geoms
                if face_.area>1e-4]
    for panel in panels:
        outline=panel.simplify(.00015)
        if outline.equals(outline.convex_hull):
            outline=MultiPoint([(round(x,5),round(y,5)) for x,y in outline.exterior.coords]).convex_hull.simplify(.0001)
        if outline.area>.0001:
            mesh.poly([(x,y,h(x,y)) for x,y in list(orient(outline).exterior.coords)[:-1]],
                      'roof_asphalt',ROOF)

    for i,(a,b) in enumerate(zip(footprint,footprint[1:]+footprint[:1])):
        edge=LineString([a,b])
        cuts={0.,edge.length}
        for line in dividers:
            hit=edge.intersection(line)
            if hit.geom_type=='Point' and not hit.is_empty:
                cuts.add(round(edge.project(hit),5))
        profile=[]
        for x in sorted(cuts):
            if not profile or x-profile[-1][0]>.004:
                profile.append((x,h(*edge.interpolate(x).coords[0])))
        cap=min(z for _,z in profile)-.12

        def side(f,length):
            ops=[o for o in elevations.get(i,()) if o['z1']<cap-.065]
            wall(f,length,FOOT,cap,SIDING,ops,lod,'clapboard')
            for (x,z),(y,t) in zip(profile,profile[1:]):
                if t>cap+.122:
                    f.poly([(x,0,cap),(y,0,cap),(y,0,t-.12)],'clapboard',SIDING)
                if z>cap+.122:
                    f.poly([(x,0,cap),(y,0,t-.12),(x,0,z-.12)],'clapboard',SIDING)
                f.poly([(x,0,z-.12),(y,0,t-.12),(y,0,t),(x,0,z)],'paint',TRIM)
            if not lod:
                for op in ops:
                    if op.get('door'):
                        x,y,z=op['x0'],op['x1'],op['z0']
                        bx(f,x-.12,y+.12,.008,.46,z-.19,z,STONE,'concrete')
                        bx(f,y+.18,y+.28,.01,.16,z+1.69,z+1.97,'#5f655b','metal')
        face(mesh,a,b,side)


def window(x,z,w=1.10,h=1.29,bars=(1,1)):
    return W(x,w,z,z+h,frame=TRIM,bars=bars,head=False,depth=.155)


def entry(x,z,w=1.15):
    return W(x,w,z,z+2.1,door=True,frame=TRIM,leaf='#555d4e',head=False,depth=.20)


def deck(mesh,b,lod):
    plan=list(orient(Polygon(uv(b['decks'][0],ANGLE))).exterior.coords)[:-1]
    mesh.poly([(x,y,.91) for x,y in plan],'wood',DECK)
    for a,c in zip(plan,plan[1:]+plan[:1]):
        mesh.poly([(*a,.74),(*c,.74),(*c,.91),(*a,.91)],'wood',DECK)
        if lod or (a[1]+c[1])/2>-8.20 or (a[0]+c[0])/2>4.50:
            continue
        mesh.tube((*a,1.84),(*c,1.84),.045,.045,4,'wood',TRIM)
        n=max(1,round(math.dist(a,c)/.95))
        for i in range(n):
            t=i/n
            x=a[0]+t*(c[0]-a[0])
            y=a[1]+t*(c[1]-a[1])
            mesh.box(x-.035,x+.035,y-.035,y+.035,.84,1.85,'wood',TRIM,'du')
        mesh.box(a[0]-.085,a[0]+.085,a[1]-.085,a[1]+.085,-.44,.75,'wood',DECK,'du')

    steps=uv(b['stairs'][0],ANGLE)
    a,c=steps[0],steps[-1]
    d,e=steps[1],steps[2]
    for index in range(4):
        t,k=index/4,(index+1)/4
        p=(a[0]+t*(d[0]-a[0]),a[1]+t*(d[1]-a[1]))
        q_=(c[0]+t*(e[0]-c[0]),c[1]+t*(e[1]-c[1]))
        r=(c[0]+k*(e[0]-c[0]),c[1]+k*(e[1]-c[1]))
        s=(a[0]+k*(d[0]-a[0]),a[1]+k*(d[1]-a[1]))
        top=.91-.17*(index+1)
        polygon=list(orient(Polygon([p,q_,r,s])).exterior.coords)[:-1]
        mesh.poly([(*pt,top) for pt in polygon],'wood',DECK)
        for x,y in zip(polygon,polygon[1:]+polygon[:1]):
            mesh.poly([(*x,top-.11),(*y,top-.11),(*y,top),(*x,top)],'wood',DECK)


def draw(mesh,b,lod,pieces):
    west=[(-15.54,-3.74),(-9.56,-3.74),(-9.56,8.29),(-15.56,8.29),
          (-15.56,6.33),(-17.61,6.33),(-17.61,-2.08),(-15.54,-2.08)]
    roof(mesh,west,((.57,0,16.44),(-1.06,0,-4.36)),
         {0:(window(1.97,.17,1.31),window(4.20,1.14),window(2.98,3.82,1.48)),
          1:(window(2.20,1.02),window(8.15,3.87,1.60)),
          2:(window(1.75,1.11,1.53),window(4.38,1.09),window(2.98,3.93,1.38)),
          4:(window(1.07,1.11,.92),),5:(window(1.66,1.09),window(6.21,1.11,1.48),
           window(2.23,3.56),window(5.78,3.61))},lod)
    roof(mesh,[(-10.74,-6.57),(-4.23,-6.18),(-1.83,-5.80),(-1.83,4.31),(-10.74,4.32)],
         ((0,.61,8.54),(0,-.52,7.78)),
         {0:(window(1.82,-.39,1.55),window(4.68,.45,1.67)),
          1:(window(.88,1.08,1.10),),
          3:(window(6.87,1.11),window(6.71,3.5)),
          4:(window(1.74,1.03,1.32),window(6.83,1.1))},lod)
    roof(mesh,rect(-4.18,-5.72,4.28,4.44),
         ((.87,0,9.98),(-1.10,0,8.15)),
         {0:(window(1.58,.95),window(6.17,1.13,1.66),window(3.19,3.39)),
          1:(window(2.22,1.12,1.48),window(7.88,1.11),),
          2:(window(1.53,1.11),window(3.94,1.11),window(3.94,3.28,1.54))},lod)
    roof(mesh,rect(-6.75,4.16,-1.90,7.03),
         ((.24,0,5.52),(-.26,0,3.07)),
         {1:(window(1.42,1.12,1.28),),
          2:(window(1.13,1.08,.85),entry(2.98,.31,1.32)),
          3:(window(1.49,1.09,1.37),)},lod)

    # The low link turns toward the distinct garage ridge.
    roof(mesh,[(3.75,-4.67),(6.72,-4.48),(10.42,-2.78),(12.03,2.65),(10.06,3.93),
               (6.78,1.98),(4.17,1.05)],
         ((0,.61,7.42),(0,-.53,6.48),(-.31,0,9.11)),
         {0:(window(1.73,1.1),),3:(window(.98,1.09),),
          4:(window(2.25,1.10,1.66),),5:(entry(1.65,.39,1.20),)},lod)
    # Faceted rear pavilion. Its lower hip is visible from the yard.
    roof(mesh,[(4.17,-7.12),(6.03,-9.55),(8.43,-9.97),(10.50,-8.54),(10.86,-6.14),
               (8.60,-3.12),(4.44,-4.61)],
         ((.39,0,2.01),(-.45,0,9.07),(0,.36,7.51),(0,-.59,1.86)),
         {0:(entry(1.50,.95,1.43),),
          1:(window(1.19,1.20,1.53),),2:(window(1.23,1.13,1.55),),
          3:(window(1.18,1.18,1.48),),4:(entry(1.58,.85,1.27),),
          6:(window(1.0,1.25,1.43),)},lod)

    garage=Mesh()
    garage_outline=[(-4.10,-5.39),(4.14,-5.39),(4.14,2.96),(2.98,2.96),
                    (2.98,5.74),(-4.10,5.74)]
    roof(garage,garage_outline,((.955,0,7.38),(-1.00,0,7.83),(0,-.41,8.92)),
         {0:(window(1.30,1.06),window(6.21,1.10,1.52)),
          1:(window(7.51,1.06,1.02),),
          3:(window(1.57,1.11,1.52),),4:(window(2.03,1.10),),
          5:(window(1.96,1.09,1.32),window(8.66,1.04,1.39))},lod)

    def garage_doors(f,length):
        for x in (2.22,5.40):
            bx(f,x-1.44,x+1.44,.008,.065,.24,2.69,TRIM,'paint')
            q(f,x-1.32,x+1.32,.267,2.58,.075,'#a1a99c','paint')
            if not lod:
                for z in (.72,1.19,1.66,2.13):
                    q(f,x-1.31,x+1.31,z,z+.024,.084,'#798476','paint')
    face(garage,(4.14,-5.39),(4.14,2.96),garage_doors)
    mesh.add(garage,at=(13.50,1.40,0),yaw=math.radians(36.0))
    deck(mesh,b,lod)
    mesh.box(-10.35,-9.75,-.27,.29,7.70,9.93,'stone','#a8a396','d')
    if not lod:
        mesh.box(-14.68,-14.22,-3.83,-3.71,.68,1.25,'metal','#777d71','b')
        mesh.tube((-14.45,-3.76,-.08),(-14.45,-3.76,.72),.027,.027,6,'metal','#777d71')


draw.angle=ANGLE
build=turned(draw)
