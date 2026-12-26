"""Modern Amherst residence with a diagonal driveway wing.

MEASURED: slanted main ridge, intersecting west and east gables, low south
roof and the skewed northern roof. FOUND: cool gray roofing and the northwest
driveway in public aerials. INFERRED: west approach and east patio doors.
MADE UP: façade finishes, window counts and service fittings.
"""
import sys
from pathlib import Path

from shapely.geometry import LineString, MultiPoint, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import split

sys.path.insert(0,str(Path(__file__).resolve().parent))
from old_campus_common import W,bx,face,q,turned,wall

ID='ma-119669_899918'
IDS=[ID]
NAME='cloud_survey_17_ma_119669_899918'
SEAT={ID:0.0}
ROOF='#737c7a'
SIDING='#a6aea5'
TRIM='#d5d6ca'
STONE='#99998b'
FOOT=-.82


def rectangle(x0,y0,x1,y1):
    return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]


def intersected_roof(mesh,outline,planes,elevations,lod):
    """Emit each roof plane clipped by its neighbours and the measured eave."""
    area=Polygon(outline)
    for a,b,c in planes:
        patches=[area]
        for g,h,k in planes:
            l,m,n=a-g,b-h,c-k
            if abs(l)+abs(m)<1e-10:
                continue
            if abs(l)>abs(m):
                line=LineString([(-(m*t+n)/l,t) for t in (-50,50)])
            else:
                line=LineString([(t,-(l*t+n)/m) for t in (-50,50)])
            patches=[child for patch in patches for child in split(patch,line).geoms
                     if child.area>1e-5 and l*child.centroid.x+m*child.centroid.y+n <1e-7]
        for patch in patches:
            hull=MultiPoint([(round(x,6),round(y,6)) for x,y in patch.exterior.coords]).convex_hull.simplify(.0001)
            if hull.area>.0001:
                mesh.poly([(x,y,a*x+b*y+c) for x,y in list(orient(hull).exterior.coords)[:-1]],
                          'roof_asphalt',ROOF)

    for i,(p0,p1) in enumerate(zip(outline,outline[1:]+outline[:1])):
        edge=LineString([p0,p1])
        dists=[0.,edge.length]
        for j,(a,b,c) in enumerate(planes):
            for g,h,k in planes[:j]:
                d0=(a-g)*p0[0]+(b-h)*p0[1]+c-k
                d1=(a-g)*p1[0]+(b-h)*p1[1]+c-k
                if d0*d1<0:
                    dists.append(edge.length*d0/(d0-d1))
        profile=[]
        for d in sorted(dists):
            if profile and d-profile[-1][0]<.003:
                continue
            x,y=edge.interpolate(d).coords[0]
            profile.append((d,min(a*x+b*y+c for a,b,c in planes)))
        eave=min(z for _,z in profile)-.13

        def side(f,length):
            openings=[o for o in elevations.get(i,()) if o['z1']<eave-.08]
            wall(f,length,FOOT,eave,SIDING,openings,lod,'clapboard')
            for (a,h),(b,k) in zip(profile,profile[1:]):
                if k>eave+.131:
                    f.poly([(a,0,eave),(b,0,eave),(b,0,k-.13)],'clapboard',SIDING)
                if h>eave+.131:
                    f.poly([(a,0,eave),(b,0,k-.13),(a,0,h-.13)],'clapboard',SIDING)
                f.poly([(a,0,h-.13),(b,0,k-.13),(b,0,k),(a,0,h)],'paint',TRIM)
            if not lod:
                for o in openings:
                    if not o.get('door'):
                        continue
                    x,y,z=o['x0'],o['x1'],o['z0']
                    bx(f,x-.14,y+.14,.012,.56,-.11,z,STONE,'concrete')
                    bx(f,y+.17,y+.30,.012,.15,z+1.64,z+1.92,'#59635c','metal')
        face(mesh,p0,p1,side)


def window(x,z,w=1.10,h=1.28,bars=(1,1)):
    return W(x,w,z,z+h,depth=.16,frame=TRIM,bars=bars,head=False)


def door(x,z,w=1.10):
    return W(x,w,z,z+2.10,door=True,depth=.21,frame=TRIM,leaf='#495951',head=False)


def draw(mesh,b,lod,pieces):
    intersected_roof(mesh,[(-3.12,-10.92),(2.67,-10.92),(2.67,-11.48),(5.78,-11.48),
                       (6.50,-10.92),(6.50,3.31),(-1.75,3.31),(-3.12,1.81)],
                     ((.86,-.139,7.52),(-.83,.15,13.08),(0,-1.82,14.24)),
                     {0:(window(2.36,.93,1.5),window(6.63,1.05),window(6.63,3.66)),
                      4:(window(1.44,1.07),window(4.1,1.04),window(9.75,3.55),window(12.18,3.63)),
                      5:(window(1.68,1.06),window(6.65,1.06),window(3.64,3.42)),
                      7:(window(1.23,1.02),window(5.21,1.11))},lod)
    intersected_roof(mesh,rectangle(-5.17,-9.62,.38,-5.66),
                     ((0,.78,14.75),(0,-.80,2.54)),
                     {0:(window(2.25,1.09,1.7),),2:(window(2.57,1.12,1.19),),
                      3:(window(1.93,1.06,1.84),window(1.93,3.69,1.38))},lod)
    intersected_roof(mesh,rectangle(-3.42,-3.28,2.88,1.75),
                     ((0,.84,9.86),(0,-.84,8.46)),
                     {0:(window(1.95,1.02,1.17),),2:(window(4.62,1.03,1.50),),
                      3:(window(1.15,1.10),door(3.04,.22,1.35),window(4.35,1.08,.86),
                         window(3.04,3.72,1.50))},lod)
    intersected_roof(mesh,rectangle(5.65,-5.43,10.33,.34),
                     ((0,.80,11.23),(0,-.80,6.63)),
                     {0:(window(2.52,1.02,1.31),),
                      1:(door(2.85,.22,1.96),window(1.08,1.09,.96),window(4.30,1.09,.96),
                         window(2.85,3.81,1.47)),
                      2:(window(2.33,1.07,1.42),)},lod)
    intersected_roof(mesh,rectangle(-5.25,-15.06,5.35,-10.80),
                     ((.51,0,6.90),(-.57,0,6.96)),
                     {0:(window(2.1,1.08,1.43),window(5.35,1.06,1.56),window(8.3,1.12,1.42)),
                      1:(window(2.04,1.12,1.7),),2:(window(8.78,1.05),),3:(window(2.20,.99,1.52),)},lod)
    intersected_roof(mesh,rectangle(-5.51,-5.80,-1.73,-3.18),
                     ((.18,.13,5.93),),
                     {0:(window(1.02,1.04,.95),),3:(window(.91,1.02,1.13),)},lod)
    intersected_roof(mesh,rectangle(-4.05,-16.18,.60,-14.92),
                     ((.32,.31,10.40),),
                     {0:(window(2.37,1.02,1.42),),3:(window(.59,1.1,.69),)},lod)

    # The driveway wing is skewed relative to the long main ridge.
    garage=[(-3.78,3.46),(8.27,3.60),(8.94,6.65),(2.68,13.65),(-5.57,5.74)]
    intersected_roof(mesh,garage,((.47,.36,4.43),(-.49,-.34,10.44)),
                     {0:(window(2.43,.98),window(9.50,1.08),),
                      1:(window(1.96,1.03,1.42),),
                      2:(window(5.6,1.06,1.35),),
                      4:(window(1.63,1.04),)},lod)

    def garage_doors(f,length):
        for x in (2.82,7.84):
            bx(f,x-1.45,x+1.45,.008,.07,.12,2.52,TRIM,'paint')
            q(f,x-1.34,x+1.34,.152,2.44,.079,'#a8ada4','paint')
            if not lod:
                for z in (.56,1.0,1.44,1.88):
                    q(f,x-1.33,x+1.33,z,z+.025,.086,'#79817a','paint')
    face(mesh,(2.68,13.65),(-5.57,5.74),garage_doors)
    intersected_roof(mesh,rectangle(6.33,.24,8.59,3.64),
                     ((-.70,0,9.82),),
                     {1:(window(1.62,1.07,1.44),)},lod)

    # Low patio and rear service fittings.
    mesh.box(10.30,11.61,-4.55,-.93,-.12,.21,'concrete',STONE,'l')
    mesh.box(.72,1.49,-10.08,-9.36,9.16,11.37,'brick','#a3a092','d')
    if not lod:
        mesh.box(9.12,9.56,-5.52,-5.41,.88,1.48,'metal','#747e74','b')
        mesh.tube((9.32,-5.47,.13),(9.32,-5.47,.91),.03,.03,6,'metal','#718076')


draw.angle=7.23
build=turned(draw)
