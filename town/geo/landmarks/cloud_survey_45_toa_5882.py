"""Old Montague Road residence, Amherst.

MEASURED: tall east gable, lean western roof, west-facing wing and lower
south extension from the survey. Ground drops toward the far west end.
FOUND: the MassGIS aerials show the standing compound, the contrasting
roofs, two small vents, the east approach and a west terrace.
INFERRED: the main door is on the east elevation at the path.
MADE UP: exact wall materials, trim, sashes, doors and rails.
"""
from math import radians
from pathlib import Path
import sys

from mesh import Mesh

sys.path.insert(0, str(Path(__file__).resolve().parent))
from old_campus_common import W, bx, face, wall

NAME = 'cloud_survey_45_toa_5882'
IDS = ['toa-5882']
BODY = '#d4c3a1'
TRIM = '#e7e2d4'
DARK = '#575f5d'
WEATHERED = '#8d8c80'
METAL = '#999fa0'


def facade(mesh,a,b,top,lod,windows=(),doors=(),base=-.98):
    def draw(part,length):
        openings=[W(f*length,w,z,z+1.46,bars=(1,1),depth=.19,frame=TRIM,
                    head=None,sill=False) for f,w,z in windows]
        openings += [W(f*length,w,z,z+2.10,door=True,depth=.20,head=None,
                       frame=TRIM,leaf='#4e5049',sill=False) for f,w,z in doors]
        wall(part,length,base,top,BODY,openings,lod,'clapboard')
        if lod:
            return
        bx(part,.014,length-.014,0,.32,top-.20,top,TRIM,'wood')
        bx(part,.014,length-.014,0,.037,base,min(-.18,base+.63),'#969186','stone')
        for f,w,z in windows:
            x=f*length
            bx(part,x-w/2-.085,x+w/2+.085,0,.065,z-.057,z,TRIM,'wood')
            bx(part,x-w/2-.085,x+w/2+.085,0,.065,z+1.46,z+1.54,TRIM,'wood')
        for f,w,z in doors:
            x=f*length
            bx(part,x-w*.70,x+w*.70,0,.60,z-.28,z-.025,'#9b978a','stone')
            bx(part,x+w*.75,x+w*.86,0,.16,z+1.86,z+2.1,'#4c4a40','metal')
    face(mesh,a,b,draw)


def surface(mesh,h,outline,slot,color):
    mesh.poly([(x,y,h(x,y)) for x,y in outline],slot,color)


def build(record,lod,mesh,pieces):
    m=Mesh()
    west,ridge,east,south,north=-.93,5.08,11.07,-8.86,4.70
    ze,zr,zw=7.29,10.84,7.62
    m.poly([(west,south,zw),(ridge,south,zr),(ridge,north,zr),(west,north,zw)],
           'roof_asphalt','#929186')
    m.poly([(ridge,south,zr),(east,south,ze),(east,north,ze),(ridge,north,zr)],
           'roof_asphalt',WEATHERED)
    for y,reverse in ((south,False),(north,True)):
        outline=[(west,y,ze),(east,y,ze),(ridge,y,zr),(west,y,zw)]
        m.poly(outline[::-1] if reverse else outline,'clapboard',BODY)
    facade(m,(east,south),(east,north),ze,lod,
           [(f,1.04,z) for f in (.14,.30,.51,.70,.87) for z in (1.06,4.45)
            if not (f==.51 and z==1.06)],((.51,1.14,.21),))
    facade(m,(east,north),(west,north),ze,lod,
           [(f,1.02,z) for f in (.14,.35,.57,.79) for z in (.89,4.39)])
    facade(m,(west,south),(east,south),ze,lod,
           [(f,1.04,z) for f in (.17,.51,.79) for z in (1.02,4.44)
            if not (f==.17 and z==1.02)])

    # Shallow hood over the east landing, with a closed front edge.
    doorway=south+.51*(north-south)
    m.box(east,east+.64,doorway-.88,doorway+.88,2.70,2.84,'wood',TRIM,'b')
    m.poly([(east,doorway-.88,3.02),(east+.64,doorway-.88,2.84),
            (east+.64,doorway+.88,2.84),(east,doorway+.88,3.02)],'roof_asphalt',DARK)

    for y,reverse in ((doorway-.88,False),(doorway+.88,True)):
        cheek=[(east,y,2.84),(east+.64,y,2.84),(east,y,3.02)]
        m.poly(cheek[::-1] if reverse else cheek,'wood',TRIM)

    # The lower west roof meets the high block below its pale west slope.
    lx,ly,hy=-5.20,-7.92,4.70
    shed=lambda x,y:6.95+.156*(x-lx)
    belt=[(lx,ly),(west,ly),(west,hy),(-6.90,hy),(-6.90,.15),(lx,.15)]
    surface(m,shed,belt,'roof_asphalt',DARK)
    for a,b,windows in (
        (belt[0],belt[1],((.49,1.01,1.0),(.55,1.05,4.48))),
        (belt[3],belt[4],((.55,1.06,.95),)),
        (belt[4],belt[5],()),
        (belt[5],belt[0],((.19,.94,1.03),(.40,1.01,4.45),(.77,1.05,4.45))),
    ):
        top=min(shed(*a),shed(*b))
        facade(m,a,b,top,lod,windows)
        edge=[(*a,top),(*b,top),(*b,shed(*b)),(*a,shed(*a))]
        if len(set(edge))>2:
            m.poly(list(dict.fromkeys(edge)),'clapboard',BODY)
    # The transverse wing only reaches 6.1 m at this join.
    m.poly([(*belt[2],6.10),(*belt[3],6.10),
            (*belt[3],shed(*belt[3])),(*belt[2],shed(*belt[2]))],
           'clapboard',BODY)
    facade(m,(west,ly),(west,south),zw,lod)


    # Long north wing and the low connector visible behind its metal ridge.
    a,b,s,r,n=-15.0,-.91,2.78,6.05,9.77
    e0,e1,h=4.66,5.04,7.12
    m.poly([(a,s,e0),(b,s,e0),(b,r,h),(a,r,h)],'roof_seam',METAL)
    m.poly([(a,r,h),(b,r,h),(b,n,e1),(a,n,e1)],'roof_seam','#868e90')
    m.poly([(a,n,e0),(a,s,e0),(a,r,h),(a,n,e1)],'clapboard',BODY)
    m.poly([(b,s,e0),(b,n,e0),(b,n,e1),(b,r,h)],'clapboard',BODY)
    facade(m,(a,n),(a,s),e0,lod,((.27,.96,.61),(.73,.96,.61)),base=-1.45)
    facade(m,(a,s),(-6.90,s),e0,lod,((.20,.96,.52),(.75,.97,.70)),
           ((.48,1.05,-.29),),base=-1.45)
    facade(m,(b,n),(a,n),e1,lod,((.22,1.02,1.44),(.54,1.04,1.37),(.82,1.06,1.19)),base=-1.43)
    cap=[(b,north),(4.27,north),(5.03,9.77),(b,9.77)]
    surface(m,lambda x,y:5.22+.025*(y-north),cap,'roof_membrane','#827f74')
    for j in (1,2):
        facade(m,cap[j],cap[j+1],5.28,lod,((.54,1.03,1.43),))

    # Smaller south gable stands below the end of the main house.
    a,b,s,n,c=-.93,4.79,-14.46,-8.86,1.91
    e,h=4.16,5.76
    m.poly([(a,s,e),(c,s,h),(c,n,h),(a,n,e)],'roof_asphalt','#787c74')
    m.poly([(c,s,h),(b,s,e),(b,n,e),(c,n,h)],'roof_asphalt','#898a80')
    m.poly([(a,s,e),(b,s,e),(c,s,h)],'clapboard',BODY)
    facade(m,(a,s),(b,s),e,lod,((.30,1.02,.89),(.70,1.04,.89)))
    facade(m,(b,s),(b,n),e,lod,((.69,1.07,.96),),((.30,.97,.23),))
    facade(m,(a,n),(a,s),e,lod,((.44,1.07,.95),))

    # The large stack straddles the western roof seam in both aerials.
    m.box(-1.62,-.85,-2.18,-1.39,7.31,8.65,'brick','#8a7462')
    for x,y,z in ((8.14,-6.35,9.00),(1.06,-7.16,8.68),(-4.5,7.72,6.22),(-8.7,7.24,6.48)):
        m.box(x-.19,x+.19,y-.21,y+.21,z-.28,z+.23,'metal','#686c67','d')
    if not lod:
        m.box(-1.70,-.77,-2.25,-1.34,8.65,8.78,'stone','#afa698','d')
        m.box(-12.5,-6.96,.33,2.78,-1.03,-.10,'wood','#9b9383','d')
        for x in (-12.44,-10.22,-8.62,-7.05):
            m.box(x-.045,x+.045,.36,.44,-.10,.77,'wood',TRIM)
        m.box(-12.44,-7.05,.36,.44,.77,.87,'wood',TRIM)
    mesh.add(m,yaw=radians(11.10))
