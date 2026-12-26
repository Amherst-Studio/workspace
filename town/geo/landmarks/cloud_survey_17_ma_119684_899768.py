"""Federal Colonial Amherst residence, exterior only.

MEASURED: parallel main ridges, low link, transverse garage ridge and nine
roof projections. FOUND: cool gray shingles; northwest drive, southwest
street-facing façade and continuous path in public aerials. INFERRED:
dormer glazing and garage orientation. MADE UP: walls, openings and hardware.
"""
import sys
from pathlib import Path

from shapely.geometry import LineString, MultiPoint, box
from shapely.geometry.polygon import orient
from shapely.ops import split

sys.path.insert(0,str(Path(__file__).resolve().parent))
from old_campus_common import W,bx,face,q,turned,wall

ID='ma-119684_899768'
IDS=[ID]
NAME='cloud_survey_17_ma_119684_899768'
SEAT={ID:0.0}
ROOF='#686f70'
WALL='#bcb9ab'
TRIM='#e0dacf'
FOUNDATION='#88847b'


def z_at(planes,u,v):
    return min(a*u+b*v+c for a,b,c in planes)


def roof_shell(mesh,bounds,planes,openings,lod,base=-.8):
    x0,y0,x1,y1=bounds
    shape=box(*bounds)
    for i,(a,b,c) in enumerate(planes):
        cell=[shape]
        for j,(p,q,r) in enumerate(planes):
            if i==j:
                continue
            u,v,w=a-p,b-q,c-r
            if abs(u)>=abs(v):
                line=LineString([(-(w+v*t)/u,t) for t in (-50,50)])
            else:
                line=LineString([(t,-(w+u*t)/v) for t in (-50,50)])
            cell=[piece for panel in cell for piece in split(panel,line).geoms
                  if piece.area>1e-5 and u*piece.centroid.x+v*piece.centroid.y+w<1e-7]
        for panel in cell:
            clean=MultiPoint([(round(x,5),round(y,5)) for x,y in panel.exterior.coords]).convex_hull.simplify(.0001)
            if clean.area>.0001:
                poly=list(orient(clean).exterior.coords)[:-1]
                mesh.poly([(x,y,a*x+b*y+c) for x,y in poly],'roof_asphalt',ROOF)

    ring=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    for index,(p,q_) in enumerate(zip(ring,ring[1:]+ring[:1])):
        edge=LineString([p,q_])
        cuts={0.,edge.length}
        for i,(a,b,c) in enumerate(planes):
            for d,e,f in planes[:i]:
                l=(a-d)*p[0]+(b-e)*p[1]+c-f
                r=(a-d)*q_[0]+(b-e)*q_[1]+c-f
                if l*r<0:
                    cuts.add(round(edge.length*l/(l-r),5))
        points=[]
        for x in sorted(cuts):
            if not points or x-points[-1][0]>.003:
                points.append((x,z_at(planes,*edge.interpolate(x).coords[0])))
        cap=min(h for _,h in points)-.125

        def side(f,length):
            ops=[o for o in openings.get(index,()) if base+.015<o['z0'] and o['z1']<cap-.045]
            wall(f,length,base,cap,WALL,ops,lod,'clapboard')
            for (l,h),(r,k) in zip(points,points[1:]):
                if k>cap+.126:
                    f.poly([(l,0,cap),(r,0,cap),(r,0,k-.125)],'clapboard',WALL)
                if h>cap+.126:
                    f.poly([(l,0,cap),(r,0,k-.125),(l,0,h-.125)],'clapboard',WALL)
                f.poly([(l,0,h-.125),(r,0,k-.125),(r,0,k),(l,0,h)],'paint',TRIM)
            if not lod:
                for o in ops:
                    if o.get('door'):
                        bx(f,o['x0']-.16,o['x1']+.16,.009,.52,-.08,o['z0'],FOUNDATION,'concrete')
                        bx(f,o['x1']+.17,o['x1']+.29,.012,.16,1.89,2.14,'#6c6c63','metal')
        face(mesh,p,q_,side)


def win(x,z,w=1.08,h=1.36,bars=(1,1)):
    return W(x,w,z,z+h,frame=TRIM,head=False,depth=.155,bars=bars)


def entry(x,z,width=1.12):
    return W(x,width,z,z+2.1,door=True,frame=TRIM,leaf='#5d6358',head=False,depth=.21)


def draw(m,b,lod,pieces):
    roof_shell(m,(-5.12,-14.45,6.92,-1.08),
               ((.62,0,9.63),(-.61,0,10.82),(0,-.46,8.42),(0,.56,15.83)),
               {0:(win(2.5,1.1),win(9.45,1.12),win(2.5,3.75),win(9.45,3.75)),
                1:(win(2.4,1.04),win(8.4,1.05,1.65),entry(11.77,.22),
                   win(2.4,3.67),win(6.3,3.68),win(10.9,3.68)),
                3:(win(1.8,1.0),win(4.2,1.0),entry(7.05,.22,1.29),
                   win(9.83,1.0),win(11.76,1.0),win(1.8,3.70),win(4.2,3.7),
                   win(7.1,3.7,1.18),win(9.8,3.7),win(11.76,3.7))},lod)
    roof_shell(m,(-3.57,-19.32,4.95,-13.83),
               ((.54,0,8.48),(-.62,0,9.45),(0,.93,25.41)),
               {0:(win(2.1,1.03),win(6.36,1.03),win(2.10,3.66),win(6.36,3.66)),
                1:(win(2.31,1.09,1.55),win(3.65,3.65)),
                3:(win(2.18,1.05,1.62),win(3.77,3.65))},lod)
    roof_shell(m,(-2.56,-2.0,6.52,4.67),
               ((.61,0,8.05),(-.60,0,10.29),(0,-.66,10.21)),
               {1:(win(1.18,1.04),win(4.9,1.07),win(2.9,3.6)),
                2:(win(2.16,1.02),win(7.2,1.03)),
                3:(win(1.67,1.03,1.38),win(4.93,1.04,1.38),win(2.2,3.61))},lod)
    roof_shell(m,(-1.55,4.59,6.54,9.30),
               ((.66,0,5.18),(-.57,0,7.55)),
               {1:(win(1.65,.94,1.46),),3:(win(2.25,.90,1.60),)},lod)
    roof_shell(m,(-3.13,8.43,8.28,15.57),
               ((0,1.00,-2.50),(0,-.75,17.24),(.59,0,9.17),(-.38,0,12.13)),
               {1:(win(1.45,.99,1.5),win(4.75,1.05,1.4)),
                2:(win(6.0,1.15,1.22),),
                3:(win(2.28,1.02,1.57),win(4.84,1.05))},lod)

    # Six gabled dormers flank the main ridge. Each foot is inside the
    # corresponding shingle slope so the dormer dies into the roof.
    for direction,centers in ((-1,(-10.15,-7.11,-4.28)),(1,(-10.08,-8.01,-5.06))):
        x0,x1=(-4.68,-1.60) if direction<0 else (3.48,6.51)
        for v in centers:
            y0,y1=v-.76,v+.76
            ridge=9.1 if direction>0 else 8.94
            side=3 if direction<0 else 1
            roof_shell(m,(x0,y0,x1,y1),
                       ((0,1.0,ridge-v),(0,-1.0,ridge+v)),
                       {side:(win(.76,ridge-1.42,.55,.48,(0,1)),)},lod,base=6.49)
    for u in (-1.60,2.53,6.13):
        roof_shell(m,(u-.65,11.65,u+.65,15.11),
                   ((.89,0,8.98-.89*u),(-.89,0,8.98+.89*u),(0,-.78,18.36)),
                   {2:(win(.65,7.23,.52,.65,(0,1)),)},lod,base=6.0)

    def garage(f,length):
        for x in (2.36,9.21):
            bx(f,x-1.50,x+1.50,.005,.079,.13,2.56,TRIM,'paint')
            q(f,x-1.40,x+1.40,.16,2.46,.090,'#a6a9a0','paint')
            if not lod:
                for z in (.60,1.04,1.48,1.92):
                    q(f,x-1.38,x+1.38,z,z+.023,.10,'#777d77','paint')
    face(m,(8.28,15.57),(-3.13,15.57),garage)

    if not lod:
        m.box(6.87,7.07,-12.93,-12.46,1.04,1.55,'metal','#747971','l')
        m.tube((7.01,-12.69,.15),(7.01,-12.69,1.05),.026,.026,6,'metal','#747971')


draw.angle=29.19276
build=turned(draw)
