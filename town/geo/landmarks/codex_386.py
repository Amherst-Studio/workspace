"""Yiddish Book Center.
MEASURED: the rotated plan, roof heights, clipped hips and skylight strips.
FOUND: brown siding, timber bridge, lanterns and shingle roof breaks
https://www.yiddishbookcenter.org/visit
https://commons.wikimedia.org/wiki/Category:Yiddish_Book_Center
INFERRED: tower construction and connecting walls under the eaves.
MADE UP: rear openings, low service wing details, sign panel and hardware.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import *

NAME = 'codex_book_center'
IDS = ['toa-386']
CEDAR = '#895b3f'
BEAM = '#70452d'
RAFTER = '#b98759'
EDGE = '#493327'
SHAKE = '#85796a'
CAP = '#484743'


def rect(a,b,c,d):
    return [(a,c),(b,c),(b,d),(a,d)]


def inset(r,s):
    a,b,c,d=r
    return a+s,b-s,c+s,d-s


def taper(m,r,t,z,h,color,slot='roof_asphalt'):
    p=rect(*r)
    q=rect(*t)
    for i in range(4):
        m.poly([(*p[i-1],z),(*p[i],z),(*q[i],h),(*q[i-1],h)],slot,color)


def cap(m,r,z,color):
    m.poly([(*p,z) for p in rect(*r)],'roof_membrane',color)


def hip(m,r,z,h,s,lod,tier=False):
    """Deep boxed eaves with an optional second skirt above the first."""
    top=inset(r,s)
    taper(m,r,r,z-.16,z,EDGE,'wood')
    m.poly([(*p,z-.16) for p in rect(*r)[::-1]],'wood',BEAM)
    if tier:
        mid=inset(r,s*.55)
        k=z+(h-z)*.55
        taper(m,r,mid,z,k,SHAKE)
        r=inset(mid,-.19)
        taper(m,r,r,k-.1,k+.06,EDGE,'wood')
        z=k+.06
    taper(m,r,top,z,h,'#8b7e70' if tier else SHAKE)
    cap(m,top,h,CAP)
    if not lod:
        for u,v in zip(rect(*r),rect(*top)):
            m.tube((*u,z),(*v,h),.052,n=5,slot='wood',color='#978671')


def room(m,r,h,lod,openings=None,tone=CEDAR):
    p=rect(*r)
    for i in range(4):
        def side(f,L):
            ops=(openings or {}).get(i,[])
            wall(f,L,-1.24,h,tone,ops,lod,'clapboard')
            if not lod:
                bx(f,0,L,0,.045,-1.21,.38,'#928675','concrete','bdu')
                bx(f,.02,.12,0,.06,.39,h,BEAM,'wood')
                bx(f,L-.12,L-.02,0,.06,.39,h,BEAM,'wood')
                bx(f,0,L,0,.04,.39,.5,EDGE,'wood','bdu')
        face(m,p[i],p[(i+1)%4],side)


def pane(x,w=1.35):
    return W(x,w,1.03,2.94,bars=(3,4),frame=RAFTER,head=None,sill=False,depth=.18)


def door(x,w=1.08):
    return W(x,w,.8,2.9,door=True,leaf=BEAM,depth=.28)


def bridge(m,lod):
    # The walkway is open under the ridge, with a half-height boarded rail.
    f=Mesh()
    f.box(-4.6,.1,-1.45,1.45,.58,.81,'wood',BEAM)
    for side in (-1,1):
        v=side*1.39
        f.box(-4.57,.05,v-.08,v+.08,.8,1.79,'wood',CEDAR)
        f.box(-4.61,.06,v-.12,v+.12,1.79,1.89,'wood',EDGE)
        f.box(-4.72,.12,v-.1,v+.1,3.35,3.55,'wood',RAFTER)
        for x in (-4.42,-2.27,-.12):
            f.box(x-.1,x+.1,v-.1,v+.1,.15,3.35,'wood',BEAM)
        if not lod and side==1:
            for j in range(9):
                x=-4.48+j*.5
                f.box(x,x+.1,-1.65,1.65,.47,.58,'wood',RAFTER)
    pitched(f,-4.9,2.3,-1.94,1.94,3.16,43,'u',False,.08,SHAKE,lod=lod)
    # Keep the exposed bridge trim dark like the photographed timber.
    f.f=[(idx,slot,EDGE if color in (FRAME,COPPER) else color,sm) for idx,slot,color,sm in f.f]
    if not lod:
        for j in range(1,22):
            x=-4.59+j*.205
            f.box(x,x+.009,-1.3,1.3,.811,.818,'wood',EDGE,'d')
        for v in (-1.22,1.22):
            f.box(-.31,-.08,v-.08,v+.08,2.21,2.54,'lit_glass','#f2c175')
    for x in (-4.86,-2.3):
        for v in (-1.94,1.94):
            f.tube((x,v,3.07),(x,0,4.88),.14,n=4,slot='wood',color=RAFTER)
            f.tube((x,v*.54,3.96),(x,0,3.37),.09,n=4,slot='wood',color=BEAM)
        f.box(x-.09,x+.09,-1.55,1.55,3.28,3.42,'wood',BEAM)
        f.box(x-.07,x+.07,-.07,.07,3.42,4.85,'wood',BEAM)
    if not lod:
        for v in (-1.88,1.88):
            f.tube((-5.2,v,-.32),(-5.2,v,1.65),.085,slot='metal',color=IRON)
            f.box(-5.32,-5.08,v-.12,v+.12,1.65,1.92,'lit_glass','#ffdf96')
            f.box(-5.37,-5.03,v-.17,v+.17,1.92,2,'metal',IRON)
        for v in (3.45,5.65):
            f.box(-5.62,-5.51,v-.06,v+.06,-.38,1.95,'wood',BEAM)
        f.box(-5.68,-5.62,3.4,5.7,.67,1.83,'wood',EDGE)
    m.add(f,at=(-28.55,-7.6,0))


def draw(m,b,lod,pieces):
    # Low central hall and two raised runs of roof glazing.
    spine=(-18.75,6.8,-20.45,26.8)
    room(m,spine,4.3,lod,{3:[pane(x,1.55) for x in (9.28,10.97,21.72,23.56,40,42)]})
    cap(m,spine,4.3,CAP)
    for a,b in [(-11.3,-4.6),(2.3,20)]:
        p=[(-5.03,a,5.46),(-1.55,a,4.31),(-1.55,b,4.31),(-5.03,b,5.46)]
        m.poly(p,'glass','#536467')
        m.box(-5.14,-5.03,a,b,4.29,5.47,'metal',FRAME)
        for y in (a,b):
            m.poly([(-5.03,y,4.3),(-1.55,y,4.3),(-5.03,y,5.46)][::1 if y==a else -1],'metal',FRAME)
        if not lod:
            for k in range(round(b-a)+1):
                y=a+k*(b-a)/round(b-a)
                m.tube((-5.04,y,5.47),(-1.55,y,4.32),.055,n=4,slot='metal',color=FRAME,caps=False)
            for x in (-4,-2.7):
                z=5.46-(x+5.03)*.33
                m.tube((x,a,z),(x,b,z),.04,n=4,slot='metal',color=FRAME,caps=False)

    # Covered entrance and pair of squat flanking towers.
    room(m,(-28.55,-18.55,-16.3,1.1),3.78,lod,
         {3:[door(8.7,2.46)],0:[pane(2.4)],2:[pane(7.3)]})
    hip(m,(-29.28,-19.75,-17.02,1.82),3.56,5.72,2.1,lod)
    hip(m,(-22.62,-10.62,-13.6,-1.6),4.18,9.6,5.33,lod)
    m.box(-17.34,-15.9,-8.32,-6.88,9.48,11.12,'glass','#9eaaa6','ud')
    m.box(-17.47,-15.77,-8.45,-6.75,11.12,11.36,'metal',EDGE)
    for x,y in rect(-17.34,-15.9,-8.32,-6.88):
        m.box(x-.08,x+.08,y-.08,y+.08,9.44,11.12,'wood',BEAM)
    bridge(m,lod)
    for y in (-17.55,2.35):
        r=(-21.4,-15.85,y-2.75,y+2.75)
        taper(m,r,inset(r,.45),-1.18,4.66,'#857362' if y>0 else CEDAR,
              'wall_shingle' if y>0 else 'clapboard')
        m.box(*inset(r,.46),4.65,5.42,'wood',BEAM)
        if not lod:
            for edge in (-1,1):
                v=y+edge*2.33
                m.box(-20.58,-16.6,v-.05,v+.05,4.78,5.28,'glass','#48605a')
                for j in range(8):
                    x=-20.4+j*.51
                    m.box(x,x+.046,v-.08,v+.08,4.73,5.32,'wood',BEAM)
            m.box(-21,-20.91,y-1.82,y+1.82,4.78,5.28,'glass','#48605a')
            for j in range(-3,4):
                m.box(-21.05,-21,y+j*.47-.03,y+j*.47+.03,4.73,5.32,'wood',BEAM)
        hip(m,inset(r,-.17),5.36,8.18,2.85,lod)

    # Pairs of small outward-facing pavilions, separated by recessed glazing.
    for y in (6.46,18.55,28.12,-30.87):
        r=(-24.97,-16.33,y,y+8.52)
        room(m,inset(r,.58),4.04,lod,{0:[pane(1.55)],2:[pane(6.35)]},'#875a40')
        hip(m,r,3.82,7.64,3.83,lod,True)
    # Roof over the short link at the north end.
    room(m,(-23.88,-18.48,26.21,29.72),3.85,lod,tone=BEAM)
    hip(m,(-24.94,-17.23,25.9,30.34),3.84,5.26,1.47,lod)
    room(m,(-18.52,2.75,26.77,32.65),2.96,lod,{2:[door(2.55),W(4.6,1.4,1.03,2.58,head=None,frame=RAFTER)]})
    cap(m,(-18.52,2.75,26.77,32.65),2.96,CAP)
    hip(m,(-14.38,-5.73,24.84,33.55),3.74,7.62,4.23,lod,True)
    room(m,(-13.8,-6.3,25.2,32.92),3.43,lod)

    # Larger clipped pyramids around the margins of the main hall.
    def hall(r,z,h,s,ops):
        room(m,inset(r,.64),z+.25,lod,ops,'#83583e')
        hip(m,r,z,h,s,lod)
    hall((8.05,25.8,-16.12,1.55),2.9,8.1,5.13,{1:[pane(5),pane(7),pane(9)]})
    # The east wall steps back at the two ends. The two hipped slopes
    # meet along short valleys before reaching the recessed roof deck.
    hall((17.55,35.95,4,27.94),3.18,8.44,5.23,{0:[pane(4),pane(6)]})
    hall((21.24,39.56,7.03,25.1),2.46,8.38,5.94,{1:[pane(x) for x in (3,5,12,14)]})
    hall((-21.13,-5.55,-43.08,-22),3.65,8,4.34,{0:[pane(2),pane(12)]})
    hall((-2.75,12.09,-30.21,-18.31),3.66,7.87,4.25,{1:[pane(7.9),pane(9.6)]})
    hall((3.75,11.98,-36.92,-24.92),3.76,7.82,3.97,{0:[pane(3)]})
    hall((-13.69,-5.47,-45.55,-30.8),3.87,7.85,4.02,{0:[pane(3.38)]})
    for r,z in [((6.7,9,-9.25,-5.44),2.87),((6.79,18.65,7.66,24.17),3.16),
                ((-17.9,8.4,-29.48,-18.5),5.48)]:
        room(m,r,z,lod)
        cap(m,r,z,CAP)
    if not lod:
        def service(f,L):
            lamp(f,1.55,2.23)
            louvre(f,6.8,1.1,1.37,2.24)
            downpipe(f,.4,2.55)
            bx(f,1.64,3.46,0,1.28,-.85,.8,STONE,'concrete')
            for j in range(1,10):
                bx(f,1.64,3.46,1.28+.32*(j-1),1.28+.32*j,-1.2,.8-.16*j,STONE,'concrete','bd')
            for x in (1.67,3.43):
                f.tube((x,-1.28,1.72),(x,-4.16,.28),.042,slot='metal',color=IRON)
                for j in (0,4,8):
                    v=-1.28-.32*j
                    f.tube((x,v,.6-.16*j),(x,v,1.72-.16*j),.038,slot='metal',color=IRON)
        face(m,(2.75,32.65),(-18.52,32.65),service)
        plant(m,15.5,15.5,3.16,2.48,3.1,1.48)
        for v in (9,11,13):
            m.tube((15,v,3.1),(15,v,4.45),.13,slot='metal',color=METAL)

draw.angle = 27
build = turned(draw)
