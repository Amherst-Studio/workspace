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
from letters import sign

NAME = 'codex_book_center'
IDS = ['toa-386']
CEDAR = '#9e6c4b'
BEAM = '#70452d'
RAFTER = '#b98759'
EDGE = '#493327'
SHAKE = '#898672'
CAP = '#515948'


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
    taper(m,r,top,z,h,'#8a8571' if tier else SHAKE)
    cap(m,top,h,CAP)
    if not lod:
        for u,v in zip(rect(*r),rect(*top)):
            m.tube((*u,z),(*v,h),.052,n=5,slot='wood',color='#978671')


def joinery(f,o):
    a,b,z,h=(o[k] for k in ('x0','x1','z0','z1'))
    for x in (a-.056,b):
        bx(f,x,x+.056,0,.061,z,h,BEAM,'wood')
    bx(f,a-.068,b+.068,0,.085,h,h+.085,BEAM,'wood')
    if not o.get('door'):
        bx(f,a-.065,b+.065,0,.158,z-.084,z,RAFTER,'wood')
        bx(f,a-.045,b+.045,.07,.139,z-.116,z-.084,BEAM,'wood','u')
        nv,nh=o.get('bars',(1,2))
        # Proud muntins in the recessed frame, with a deeper meeting rail.
        for i in range(1,nv+1):
            x=a+(b-a)*i/(nv+1)
            bx(f,x-.021,x+.021,-.15,-.089,z+.05,h-.06,RAFTER,'wood')
        for i in range(1,nh+1):
            v=z+(h-z)*i/(nh+1)
            bx(f,a+.04,b-.04,-.139,-.104,v-.022,v+.022,RAFTER,'wood')
        return
    bx(f,a,b,-.265,.104,z+.014,z+.042,'#918470','metal','d')
    for u in bays(b-a,round((b-a)/1.1)):
        x=a+u
        bx(f,x-.406,x+.406,-.243,-.206,z+.078,z+.28,'#8a6948','metal')
        bx(f,x-.33,x+.33,-.242,-.15,h-.158,h-.053,IRON,'metal')
        bx(f,x-.028,x+.028,-.15,-.066,h-.129,h+.018,METAL,'metal')
        for dx in (-.33,.33):
            bx(f,x+dx-.025,x+dx+.025,-.244,-.198,z+.36,z+.78,RAFTER,'wood')
        if b-a>2:
            u=x+(.39 if x<(a+b)/2 else -.39)
            for v in (1.72,2.14):
                bx(f,u-.024,u+.024,-.24,-.11,v-.021,v+.021,IRON,'metal')
            f.tube((u,.11,1.68),(u,.11,2.18),.024,n=8,slot='metal',color='#d1a362')


def room(m,r,h,lod,openings=None,tone=CEDAR):
    p=rect(*r)
    for i in range(4):
        def side(f,L):
            ops=[dict(o,z1=min(o['z1'],h-.1)) for o in (openings or {}).get(i,[])]
            wall(f,L,-1.24,h,tone,ops,lod,'clapboard')
            if not lod:
                if any(o.get('door') and o['x1']-o['x0']>2 for o in ops):
                    f.f=[face for face in f.f if face[2] != '#b09a5e']
                for o in ops:
                    joinery(f,o)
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
            f.box(x-.1,x+.1,v-.1,v+.1,.15,3.35,'wood','#ba793d')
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
    if not lod:
        # Planed timber verge boards over the two rafter ends.
        for side in (-1,1):
            outer=side*1.96
            points=[(-5.035,0,4.995),(-5.035,outer,3.17),
                    (-5.035,outer,2.94),(-5.035,0,4.765)]
            f.poly(points[::side],'wood','#b9773b')
    # The pale steel tie plate where the bridge braces meet.
    if not lod:
        f.box(-5.006,-4.957,-.176,.176,3.26,3.52,"paint","#e7e7e5","r")
        for v in (-.23,.23):
            f.tube((-4.992,0,3.41),(-4.992,v,3.64),.052,n=4,slot="paint",color="#e7e7e5")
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
            # Metal mullions and skirt around each path lantern.
            for u in (-5.315,-5.085):
                for y in (v-.115,v+.115):
                    f.box(u-.013,u+.013,y-.013,y+.013,1.632,1.936,'metal',IRON)
            f.box(-5.35,-5.05,v-.15,v+.15,1.605,1.664,'metal',IRON)
            f.tube((-5.2,v,.16),(-5.2,v,.83),.126,n=8,slot='metal',color=IRON)
        for side in (-1,1):
            v=side*1.39
            for x in (-4.42,-2.27,-.12):
                f.box(x-.14,x+.14,v-.14,v+.14,1.89,2.02,'wood',EDGE)
                for z in (2.1,3.18):
                    f.tube((x-.12,v,z),(x-.092,v,z),.034,n=6,slot='metal',color=IRON)
                f.box(x-.119,x+.119,v-.124,v+.124,.34,.55,'metal',IRON)
            f.tube((-4.5,side*1.203,1.69),(-.09,side*1.203,1.69),.038,n=10,slot='wood',color=RAFTER)
            for j in range(14):
                x=-4.45+.32*j
                f.box(x,x+.022,v-.087,v+.087,.823,1.782,'wood',BEAM)
            for x in (-4.31,-2.26,-.36):
                f.tube((x,side*1.203,1.68),(x,side*1.35,1.58),.02,n=6,slot='metal',color=IRON)
        for v in (3.45,5.65):
            f.box(-5.62,-5.51,v-.06,v+.06,-.38,1.95,'wood',BEAM)
        f.box(-5.68,-5.62,3.4,5.7,.67,1.83,'wood',EDGE)
        sign(f,'YIDDISH',-5.68,4.55,1.31,.206,-math.pi/2,.012)
        sign(f,'BOOK CENTER',-5.68,4.55,.981,.17,-math.pi/2,.012)
        f.box(-5.72,-5.46,3.34,5.76,1.85,1.922,'wood',RAFTER)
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
        room(m,inset(r,.58),4.04,lod,{0:[pane(1.55)],2:[pane(6.35)]},'#9a6849')
        hip(m,r,3.82,7.64,3.83,lod,True)
    # Roof over the short link at the north end.
    room(m,(-23.88,-18.48,26.21,29.72),3.85,lod,tone=BEAM)
    hip(m,(-24.94,-17.23,25.9,30.34),3.84,5.26,1.47,lod)
    room(m,(-18.52,2.75,26.77,32.65),2.96,lod,{2:[door(2.55),W(4.6,1.4,1.03,2.58,sill=False,head=None,frame=RAFTER)]})
    cap(m,(-18.52,2.75,26.77,32.65),2.96,CAP)
    hip(m,(-14.38,-5.73,24.84,33.55),3.74,7.62,4.23,lod,True)
    room(m,(-13.8,-6.3,25.2,32.92),3.43,lod)

    # Larger clipped pyramids around the margins of the main hall.
    def hall(r,z,h,s,ops):
        room(m,inset(r,.64),z+.25,lod,ops,'#956546')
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
