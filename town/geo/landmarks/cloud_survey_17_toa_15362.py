"""Contemporary Amherst residence on a cross slope.

MEASURED: tall hip, its cross wings, garage ridge, grade, and wraparound deck.
FOUND: brown-gray shingle roof, northeastern driveway and outdoor circulation
visible in the 2023 MassGIS and Esri aerials. INFERRED: garage doors open into
the drive. MADE UP: siding color, glazing and façade details.
"""
import math
import sys
from pathlib import Path

from shapely.geometry import LineString, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import split

sys.path.insert(0,str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, q, turned, uv, wall

ID = 'toa-15362'
IDS = [ID]
NAME = 'cloud_survey_17_toa_15362'
SEAT = {ID: 0.0}
ANGLE = 43.2023

ROOF = '#81705e'
SIDING = '#b9ab93'
TRIM = '#d8ccb3'
DECK = '#998371'
BASE = '#838077'
FOOT = -1.44


def rect(x0,y0,x1,y1):
    return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]


def lower_plane(planes,x,y):
    return min(a*x+b*y+c for a,b,c in planes)


def hip(mesh, outline, planes, elevations, lod):
    """Intersect the lower envelope of the surveyed planes with the wall ring."""
    border=Polygon(outline)
    for plane in planes:
        a,b,c=plane
        patches=[border]
        for other in planes:
            if other == plane:
                continue
            x,y,z=(p-r for p,r in zip(plane,other))
            if abs(x)>abs(y) and abs(x)>1e-8:
                line=LineString([(-(y*t+z)/x,t) for t in (-50,50)])
            elif abs(y)>1e-8:
                line=LineString([(t,-(x*t+z)/y) for t in (-50,50)])
            else:
                continue
            patches=[p for patch in patches for p in split(patch,line).geoms
                     if p.area>1e-5 and lower_plane((plane,other),p.centroid.x,p.centroid.y)
                     >= a*p.centroid.x+b*p.centroid.y+c-1e-7]
        for patch in patches:
            pts=list(orient(patch.simplify(.0002)).exterior.coords)[:-1]
            mesh.poly([(x,y,a*x+b*y+c) for x,y in pts],'roof_asphalt',ROOF)

    for side,(p0,p1) in enumerate(zip(outline,outline[1:]+outline[:1])):
        edge=LineString([p0,p1])
        stations={0,edge.length}
        for i,(a,b,c) in enumerate(planes):
            for d,e,f in planes[:i]:
                at0=(a-d)*p0[0]+(b-e)*p0[1]+c-f
                at1=(a-d)*p1[0]+(b-e)*p1[1]+c-f
                if at0*at1<0:
                    stations.add(round(edge.length*at0/(at0-at1),5))
        samples=[]
        for x in sorted(stations):
            if not samples or x-samples[-1][0]>.002:
                samples.append((x,lower_plane(planes,*edge.interpolate(x).coords[0])))
        cap=min(h for _,h in samples)-.13

        def draw(f,length):
            ops=[op for op in elevations.get(side,()) if op['z1']<cap-.05]
            wall(f,length,FOOT,cap,SIDING,ops,lod,'clapboard')
            for (a,h),(b,k) in zip(samples,samples[1:]):
                if k>cap+.131:
                    f.poly([(a,0,cap),(b,0,cap),(b,0,k-.13)],'clapboard',SIDING)
                if h>cap+.131:
                    f.poly([(a,0,cap),(b,0,k-.13),(a,0,h-.13)],'clapboard',SIDING)
                f.poly([(a,0,h-.13),(b,0,k-.13),(b,0,k),(a,0,h)],'paint',TRIM)
            if not lod:
                for o in ops:
                    if o.get('door'):
                        bx(f,o['x0']-.16,o['x1']+.16,.012,.46,o['z0']-.17,o['z0'],BASE,'concrete')
                        bx(f,o['x1']+.18,o['x1']+.27,.015,.145,o['z0']+1.73,o['z0']+1.98,'#5a564d','metal')
        face(mesh,p0,p1,draw)


def window(x,z,w=1.20,h=1.32):
    return W(x,w,z,z+h,frame=TRIM,depth=.17,bars=(1,1),head=False)


def entry(x,z,width=1.12):
    return W(x,width,z,z+2.10,door=True,frame=TRIM,depth=.20,leaf='#635741',head=False)


def wrap_deck(m,b,lod):
    deck=list(orient(Polygon(uv(b['decks'][0],ANGLE))).exterior.coords)[:-1]
    m.poly([(x,y,1.39) for x,y in deck],'wood',DECK)
    for a,c in zip(deck,deck[1:]+deck[:1]):
        m.poly([(a[0],a[1],1.21),(c[0],c[1],1.21),(c[0],c[1],1.39),(a[0],a[1],1.39)],'wood',DECK)
        if lod or (a[0]+c[0])/2>-7.9:
            continue
        n=max(1,round(math.dist(a,c)/1.05))
        m.tube((*a,2.31),(*c,2.31),.052,.052,4,'wood',TRIM)
        for i in range(n):
            t=i/n
            x=a[0]+t*(c[0]-a[0])
            y=a[1]+t*(c[1]-a[1])
            m.box(x-.035,x+.035,y-.035,y+.035,1.34,2.31,'wood',TRIM,'du')
        m.box(a[0]-.08,a[0]+.08,a[1]-.08,a[1]+.08,FOOT,1.23,'wood',DECK,'du')


def draw(m,b,lod,pieces):
    hip(m,rect(-6.59,-9.44,6.65,11.59),
        ((.80,0,12.44),(-.80,0,12.41),(0,-.81,16.52),(0,.900,15.38)),
        {0:(window(2.1,1.2),window(8.8,1.4,2.1),window(9.8,4.28)),
         1:(window(8.0,1.60,1.58),entry(15.34,1.05),window(18.28,1.50,1.66),
            window(6.2,4.23),window(12.70,4.29),window(15.90,4.32)),
         2:(window(2.50,1.24,1.65),window(6.77,1.25),window(10.84,.55,1.82),
            window(2.50,3.88),window(6.78,3.88),window(10.84,3.88)),
         3:(window(1.7,1.80),window(4.6,1.80),entry(7.62,1.48,1.63),
            window(13.8,1.80),window(17.72,1.8,1.82),
            window(4.66,4.21),window(9.28,4.18),window(13.86,4.21))},lod)

    hip(m,rect(-8.81,-8.02,-2.65,-1.18),
        ((.80,0,14.12),(-.72,0,7.22),(0,-.81,6.08),(0,.815,16.33)),
        {0:(window(3.1,.89,1.57),),2:(window(4.18,1.45,1.85),),
         3:(window(2.45,.82,1.49),window(5.55,1.8),window(3.30,4.30))},lod)
    hip(m,rect(-7.60,-12.0,-1.31,-7.91),
        ((.84,0,13.78),(-.62,0,7.24),(0,.85,17.35)),
        {0:(window(1.44,.51),window(4.76,.83,1.68)),
         1:(window(2.19,1.20),),3:(window(2.25,.60),window(2.35,3.62))},lod)
    hip(m,rect(6.60,-9.38,11.76,-1.12),
        ((0,.855,12.08),(0,-.84,3.41)),
        {0:(window(2.63,1.26,1.55),),2:(window(2.50,1.45),)},lod)
    hip(m,[(-10.63,6.28),(-9.22,4.87),(-6.57,4.87),(-6.57,10.83),(-9.16,10.83),(-10.63,9.25)],
        ((.84,0,12.93),(0,.68,.70),(0,-.68,11.52)),
        {0:(window(1.0,1.24,.82),),3:(window(1.30,1.16),),
         4:(window(1.0,1.14,.82),),5:(window(1.45,.98,1.66),)},lod)
    hip(m,[(-7.82,.15),(-6.5,-1.08),(-6.5,3.62),(-7.82,2.28)],
        ((.42,0,10.72),(0,-.65,9.12)),
        {0:(window(.91,1.80,.75),),2:(window(.85,1.8,.72),),
         3:(window(1.0,1.80,1.10),window(1.0,4.30,.94))},lod)
    hip(m,[(6.55,-1.16),(7.29,-1.16),(8.06,.04),(8.06,1.36),(7.25,2.31),
           (7.23,3.78),(6.55,3.78)],
        ((-.71,0,16.38),(0,.74,9.00),(0,-.83,12.67)),
        {1:(window(.67,1.52,.75),),2:(window(.66,1.50,.82),),
         3:(window(.63,1.50,.64),),4:(window(.75,1.50,.77),)},lod)

    def garage(f,L):
        for x in (2.22,5.83):
            bx(f,x-1.42,x+1.42,.004,.058,.89,3.14,TRIM,'paint')
            q(f,x-1.32,x+1.32,.92,3.04,.071,'#aea598','paint')
            if not lod:
                for z in (1.38,1.82,2.26,2.70):
                    q(f,x-1.30,x+1.30,z,z+.027,.078,'#82796c','paint')
    face(m,(11.76,-9.38),(11.76,-1.12),garage)
    wrap_deck(m,b,lod)
    # The surveyed stair follows the outside of the deck on the downhill side.
    u0,u1=-11.56,-9.48
    north,south=-1.47,-5.18
    n=13
    for i in range(n):
        y=north+(south-north)*i/n
        next_y=north+(south-north)*(i+1)/n
        z=1.39+(FOOT-1.39)*(i+1)/n
        m.box(u0,u1,next_y,y,z-.095,z,'wood',DECK,'d')
    if not lod:
        for x in (u0+.07,u1-.07):
            m.tube((x,north,2.29),(x,south,FOOT+.90),.041,.041,5,'wood',TRIM)
            for i in (0,4,8,12):
                t=i/n
                y=north+(south-north)*t
                z=1.39+(FOOT-1.39)*t
                m.box(x-.045,x+.045,y-.045,y+.045,z-.14,z+.90,'wood',TRIM,'du')
    if not lod:
        m.box(-7.35,-7.02,-11.93,-11.70,.05,.62,'metal','#787973','b')
        m.tube((-7.18,-11.82,-.7),(-7.18,-11.82,.12),.028,.028,6,'metal','#777973')


draw.angle=ANGLE
build=turned(draw)
