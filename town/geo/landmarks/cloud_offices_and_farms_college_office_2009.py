"""Timber-framed solar office on Research Drive, off Old Belchertown Road, Amherst (ma-119458_900622). Built in 2009 as the headquarters of
New England Environmental, one of the first LEED Platinum buildings in western Massachusetts; since 2016 the Amherst office of SWCA.

FOUND (links in out/research/ma-119458_900622.md): the listing photos show the north front (one low storey under a long taupe shingle roof with
 five skylights, sage board-and-batten, cream trim, a small entrance gable on square posts with the street sign and a black goose-neck lamp, a
 wooden ramp with black rails running west) and, from a drone, the south and east sides (two storeys of paired windows, the south slope covered by
 solar panels, a lower east wing full of windows, decks, outdoor units). State aerials of 2021 and 2023 agree. Architect: Kuhn Riddle.
MEASURED (public laser scan): main gable with the ridge 10.84 m high, 33.6 degrees, eaves 7.1 m south and 3.0 m north; the east wing's south
 slope from 3.1 m to 8.45 m; the entrance gable 5.05 m; the notch at the north-west; the five skylights (no laser returns). The roof edges lie
 1.5 degrees off the record's outline, so the model is turned to the scan.
INFERRED: the floor heights, the window positions read from the photos, the number of panels.
MADE UP: the whole west wall, the doors on the south side, vent pipes, deck furniture. The sign leaves out the number that the real one has.
"""
import math,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import *
from letters import sign as letters

NAME='cloud_offices_and_farms_college_office_2009';IDS=['ma-119458_900622']
SID='#d0d2c7';SID2='#cccec3';BAT='#dcded3';TRIM='#e6e5dd';ROOF='#938574';ROOF2='#978a79';CONC='#a5a198';PV='#27344c';PVL='#8f969c'
DECK='#96928a';BLK='#26282a';GL='#33444c';WOOD='#8a6a48';DW='#3b2c22';UNIT='#d5d6d1';SKY='#41535c'
T=0.6594
zN=lambda v:8.659-T*v                    # north slope of both roofs
zS=lambda v:13.027+0.6639*v              # south slope of the main roof
zE=lambda v:8.471-0.6529*(0.285-v)       # south slope of the east wing
RV=-3.30;EV=0.285                        # ridges of the main roof and of the wing
zM=lambda v:min(zS(v),zN(v))
W0,W1,E1=-20.6,13.15,20.45;NW=-16.4;VS,VW,VN,VJ=-8.5,-7.5,8.2,3.4
GC,GH,GR=-0.3,2.9,5.07                   # entrance gable: centre, half width, ridge
FOOT=-1.2

def win(x,w,z0,z1,n=2,**k):
    return W(x,w,z0,z1,bars=(n-1,0),sill=False,head=None,frame=TRIM,glass=GL,depth=.14,**k)
def dr(x,w=1.05,z1=2.15,leaf='#6e6a58'):
    return W(x,w,0.02,z1,door=True,frame=TRIM,leaf=leaf,glass=GL,depth=.16,sill=False,head=None)

def casing(f,o):
    """Flat cream boards round an opening, with a sill that stands out."""
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1']
    for a,b in ((x0-.11,x0),(x1,x1+.11)):bx(f,a,b,0,.045,z0,z1,TRIM,'paint')
    bx(f,x0-.14,x1+.14,0,.06,z1,z1+.14,TRIM,'paint')
    if o.get('door'):
        h=x1-.2;bx(f,h-.03,h+.03,-.14,-.06,.98,1.1,'#b9bcbf','metal')
    else:bx(f,x0-.14,x1+.14,0,.09,z0-.11,z0,TRIM,'paint')

def battens(f,L,ops,z0,top,step=.62,skip=()):
    x=step*.6
    while x<L-.2:
        spans=[(z0,top(x)-.04)]
        for o in ops:
            if o['x0']-.2<x<o['x1']+.2:
                spans=[s for a,b in spans for s in ((a,min(b,o['z0']-.12)),(max(a,o['z1']+.15),b)) if s[1]-s[0]>.12]
        for a,b in spans:
            if b-a>.12 and not any(p<x<q_ for p,q_ in skip):bx(f,x-.03,x+.03,0,.03,a,b,BAT,'paint','bdu')
        x+=step

def side_wall(m,p0,p1,lod,h,ops=(),prof=(),upper=None,extra=None,bat=True,split=None,avoid=(),corners=True,foot=.226):
    """Wall from the foot to height h with its openings; prof: points (x, z) of the roof line above h, from x=0 to x=L."""
    def fn(f,L):
        ft=split or h
        wall(f,L,FOOT,ft,SID,[o for o in ops if o['z0']<ft],lod,'board_batten')
        if split:
            up=[o for o in ops if o['z0']>=ft]
            wall(f,L,ft,h,upper or SID2,up,lod,'clapboard')
        P=[(x,z) for x,z in prof if z>h+.001]
        if P:
            pts=[(0,h),(L,h)]+P[::-1]
            f.poly([(x,0,z) for x,z in pts],'clapboard' if split else 'board_batten',SID2 if split else SID)
        if lod:return
        Q=list(prof) or [(0,h),(L,h)]
        def top(x):
            for (a,za),(b,zb) in zip(Q,Q[1:]):
                if a<=x<=b:return max(h,za+(zb-za)*(x-a)/max(b-a,1e-6))
            return h
        bx(f,0,L,0,.04,FOOT,.22,CONC,'concrete','bd') if not any(o.get('door') for o in ops) else None
        if any(o.get('door') for o in ops):
            x=0
            for o in sorted((o for o in ops if o.get('door')),key=lambda o:o['x0'])+[dict(x0=L,x1=L)]:
                if o['x0']-x>.05:bx(f,x,o['x0'],0,.04,FOOT,.22,CONC,'concrete','bd')
                x=o['x1']
            for o in ops:
                if o.get('door'):bx(f,o['x0'],o['x1'],0,.12,FOOT,.02,CONC,'concrete','bd')
        for o in ops:casing(f,o)
        if bat:battens(f,L,list(ops)+list(avoid),.24,(lambda x:(split or top(x))) )
        if split:
            bx(f,0,L,0,.05,split-.12,split+.08,TRIM,'paint')
        for x in ((.078,L-.078) if corners else ()):bx(f,x-.07,x+.07,0,.058,foot,top(x)-.02,TRIM,'paint')
        if extra:extra(f,L)
    face(m,p0,p1,fn)

def plane(m,pts,z,color,lod,slot='roof_asphalt'):
    """A roof slab over a plan polygon (counter-clockwise), with its soffit."""
    m.poly([(u,v,z(v)) for u,v in pts],slot,color)
    if not lod:m.poly([(u,v,z(v)-.1) for u,v in pts[::-1]],'paint',TRIM)

def edge(m,a,b,d=.26,color=TRIM,out=None):
    """Fascia board hanging under a roof edge from a to b (3D points, the roof's inside on the left)."""
    m.poly([(a[0],a[1],a[2]-d),(b[0],b[1],b[2]-d),b,a],'wood',color)

def skylight(m,u,v):
    w,l=1.15,.95;c=.8347;a,b=v+l*c/2,v-l*c/2
    P=[(u-w/2,a,zN(a)+.11),(u-w/2,b,zN(b)+.11),(u+w/2,b,zN(b)+.11),(u+w/2,a,zN(a)+.11)][::-1]
    m.poly(P,'metal','#4a4d4f')
    a,b=a-.09,b+.09
    m.poly([(u-w/2+.09,b,zN(b)+.125),(u+w/2-.09,b,zN(b)+.125),(u+w/2-.09,a,zN(a)+.125),(u-w/2+.09,a,zN(a)+.125)],'glass',SKY)
    for i in range(4):
        p,q_=P[i],P[(i+1)%4];m.poly([(p[0],p[1],p[2]-.13),(q_[0],q_[1],q_[2]-.13),q_,p],'metal','#4a4d4f')

def solar(m,lod):
    u0,u1=W0+.1,W1-.05;c=.8327
    def q_(a,b,t0,t1,lift,slot,color):   # t: distance down the slope from the ridge
        v0,v1=RV-t0*c,RV-t1*c
        m.poly([(a,v1,zS(v1)+lift),(b,v1,zS(v1)+lift),(b,v0,zS(v0)+lift),(a,v0,zS(v0)+lift)],slot,color)
    if lod:q_(u0,u1,.22,6.42,.1,'metal',PV);return
    n=33;w=(u1-u0)/n
    for r in range(4):
        t0=.22+r*1.56;q_(u0,u1,t0,t0+1.5,.1,'metal',PV)
        for i in range(n+1):
            x=u0+i*w;q_(x-.018,x+.018,t0,t0+1.5,.108,'metal','#5b6675')
        for t in (t0+.02,t0+1.46):q_(u0,u1,t,t+.035,.112,'metal',PVL)
    for u in (u0,u1):
        a,b=RV-.22*c,RV-6.4*c
        P=[(u,b,zS(b)),(u,b,zS(b)+.1),(u,a,zS(a)+.1),(u,a,zS(a))]
        m.poly(P if u==u0 else P[::-1],'metal',PV);m.poly(P[::-1] if u==u0 else P,'metal',PV)

def roofs(m,lod):
    u0,u1,u2=W0-.3,W1+.3,E1+.3;nw=NW-.3;s,n,se=-8.9,8.6,-7.9;j=VJ+.25
    plane(m,[(u0,s),(u1,s),(u1,RV),(u0,RV)],zS,ROOF,lod)
    plane(m,[(u0,RV),(u1,RV),(u1,EV),(u2,EV),(u2,n),(nw,n),(nw,j),(u0,j)],zN,ROOF,lod)
    plane(m,[(W1,se),(u2,se),(u2,EV),(W1,EV)],zE,ROOF2,lod)
    solar(m,lod)
    P=lambda u,v,z:(u,v,z(v))
    # eaves and rakes
    for a,b in ((P(u0,s,zS),P(u1,s,zS)),(P(u1,s,zS),P(u1,RV,zS)),(P(u1,RV,zN),P(u1,EV,zN)),(P(W1,se,zE),P(u2,se,zE)),
                (P(u2,se,zE),P(u2,EV,zE)),(P(u2,EV,zN),P(u2,n,zN)),(P(u2,n,zN),P(nw,n,zN)),(P(nw,n,zN),P(nw,j,zN)),
                (P(nw,j,zN),P(u0,j,zN)),(P(u0,j,zN),P(u0,RV,zN)),(P(u0,RV,zS),P(u0,s,zS))):edge(m,a,b,.26 if not lod else .3)

def entrance(m,lod):
    u0,u1=GC-GH,GC+GH;front=9.3;fz=GR-.52*GH
    vv=lambda z:(8.659-z)/T
    R0,R1=(GC,vv(GR),GR),(GC,front,GR)
    m.poly([(u1,vv(fz),fz),R0,R1,(u1,front,fz)],'roof_asphalt',ROOF)
    m.poly([R0,(u0,vv(fz),fz),(u0,front,fz),R1],'roof_asphalt',ROOF)
    if not lod:
        m.poly([(u1,front,fz-.1),(GC,front,GR-.1),(GC,VN,GR-.1),(u1,VN,fz-.1)],'paint',TRIM)
        m.poly([(GC,front,GR-.1),(u0,front,fz-.1),(u0,VN,fz-.1),(GC,VN,GR-.1)],'paint',TRIM)
    for a,b in (((u1,front,fz),R1),(R1,(u0,front,fz)),((u0,front,fz),(u0,vv(fz),fz)),((u1,vv(fz),fz),(u1,front,fz))):edge(m,a,b,.22)
    g=front-.25;hw=GH-.25;zb=3.0;za=GR-.2;ze=za-.52*hw
    m.poly([(GC+hw,g,zb),(GC-hw,g,zb),(GC-hw,g,ze),(GC,g,za),(GC+hw,g,ze)],'board_batten',SID)
    if lod:
        m.poly([(GC+1.4,g+.04,3.3),(GC-1.4,g+.04,3.3),(GC-1.4,g+.04,3.9),(GC+1.4,g+.04,3.9)],'paint',TRIM)
        for s in (-1,1):m.box(GC+s*2.3-.11,GC+s*2.3+.11,g-.22,g,0,3.0,'paint',TRIM,'du')
        return
    m.box(GC-hw,GC+hw,g-.22,g+.05,zb-.22,zb+.04,'paint',TRIM,'')                       # front beam
    for s in (-1,1):m.box(GC+s*hw-.1,GC+s*hw+.1,VN,g-.2,zb-.2,zb,'paint',TRIM,'')      # side beams back to the wall
    for x in (GC-2.35,GC-1.7,GC+2.35):
        m.box(x-.1,x+.1,g-.2,g,.03,zb-.2,'paint',TRIM,'du');m.box(x-.14,x+.14,g-.24,g+.04,.03,.25,'paint',TRIM,'d')
    for x in (-1.9,-1.25,-.62,0,.62,1.25,1.9):
        t=za-.52*abs(x)-.05
        if t>4.15 or abs(x)>1.6:m.box(GC+x-.03,GC+x+.03,g,g+.03,4.1 if abs(x)<1.6 else zb,t,'paint',BAT,'d')
    # the sign: cream board in a dark frame, under a goose-neck lamp
    m.box(GC-1.55,GC+1.55,g,g+.06,3.2,3.98,'wood',DW,'')
    m.box(GC-1.38,GC+1.38,g+.06,g+.08,3.32,3.86,'paint',TRIM,'')
    letters(m,'RESEARCH DRIVE',GC,g+.08,3.48,.23,yaw=math.pi,depth=.02,color=DW,style='serif')
    m.tube((GC,g,4.45),(GC,g+.3,4.55),.03,n=5,slot='metal',color=BLK)
    m.tube((GC,g+.3,4.55),(GC,g+.42,4.34),.03,n=5,slot='metal',color=BLK)
    m.tube((GC,g+.42,4.36),(GC,g+.42,4.12),.07,.2,n=8,slot='metal',color=BLK)
    # porch floor, a step on the east, the ramp running west with its black rails
    m.box(GC-2.65,GC+2.65,VN,g+.35,-.6,.03,'wood',DECK,'d')
    for i in range(2):m.box(GC+2.65+i*.32,GC+2.65+(i+1)*.32,VN+.1,g+.35,-.6,-.06-i*.11,'concrete',CONC,'d')
    a,b=GC-2.65,GC-9.2;v0,v1=8.75,10.25
    m.poly([(b,v0,-.24),(a,v0,.03),(a,v1,.03),(b,v1,-.24)],'wood','#a29c8e')
    for v,s in ((v0,1),(v1,-1)):
        q4=[(b,v,-.6),(a,v,-.6),(a,v,.03),(b,v,-.24)];m.poly(q4 if s>0 else q4[::-1],'wood',WOOD)
        for k in range(6):
            x=a+(b-a)*k/5;z=.03-.27*k/5;m.box(x-.035,x+.035,v-.035+s*.05,v+.035+s*.05,z-.05,z+.95,'metal',BLK,'d')
        for dz in (.93,.55):m.tube((a,v+s*.05,.03+dz),(b,v+s*.05,-.24+dz),.028,n=5,slot='metal',color=BLK)
    for x in (GC+2.55,GC+.9):
        m.box(x-.03,x+.03,g+.27,g+.33,0,.98,'metal',BLK,'d')
    m.tube((GC+2.55,g+.3,.95),(GC+.9,g+.3,.95),.028,n=5,slot='metal',color=BLK)

def outdoor_unit(m,u,v,w,d,h,lod=0):
    m.box(u-w/2,u+w/2,v-d/2,v+d/2,.02,h,'metal',UNIT,'d')
    if lod:return
    m.box(u-w/2-.08,u+w/2+.08,v-d/2-.08,v+d/2+.08,-.4,.02,'concrete',CONC,'d')
    for i in range(4):m.box(u-w/2+.08,u+w/2-.08,v-d/2-.015,v-d/2,.2+i*.14,.27+i*.14,'metal','#7d8284','bdu')

def goose(f,x,z):
    f.tube((x,0,z+.3),(x,-.25,z+.34),.022,n=5,slot='metal',color=BLK)
    f.tube((x,-.25,z+.34),(x,-.3,z+.12),.05,.17,n=8,slot='metal',color=BLK)

def decks(m):
    for a,b,v0 in ((8.4,12.9,-11.4),(-19.2,-13.2,-11.8)):
        m.box(a,b,v0,VS,-.6,.05,'wood',DECK,'d')
        for i in range(1,int((b-a)/.3)):m.box(a+i*.3-.006,a+i*.3+.006,v0+.02,VS-.02,.05,.056,'wood','#7c7971','dlrfb')
    # table, chairs and a closed red umbrella on the east deck
    m.box(9.8,11.6,-10.6,-9.6,.7,.76,'metal',BLK,'');m.tube((10.7,-10.1,.02),(10.7,-10.1,2.36),.025,n=5,slot='metal',color=METAL)
    m.tube((10.7,-10.1,1.15),(10.7,-10.1,2.3),.17,.03,n=8,slot='paint',color='#9c3038')
    for x in (9.9,10.7,11.5):
        for v in (-9.2,-11.0):
            m.box(x-.22,x+.22,v-.22,v+.22,.42,.47,'metal',BLK,'');m.box(x-.22,x+.22,v+(.18 if v>-10 else -.22),v+(.22 if v>-10 else -.18),.47,.92,'metal',BLK,'d')
            for dx in (-.18,.18):m.box(x+dx-.02,x+dx+.02,v-.02,v+.02,.02,.42,'metal',BLK,'du')
    for u in (-17.6,-15.0):                                                  # two picnic tables on the west deck
        m.box(u-.45,u+.45,-11.2,-9.4,.72,.78,'wood',WOOD,'')
        for s in (-.72,.72):m.box(u+s-.14,u+s+.14,-11.2,-9.4,.42,.47,'wood',WOOD,'')
        for v in (-10.9,-9.7):m.box(u-.8,u+.8,v-.04,v+.04,.02,.42,'wood',WOOD,'du');m.box(u-.04,u+.04,v-.04,v+.04,.42,.72,'metal',BLK,'du')

def draw(m,b,lod,pieces):
    # north front: one low storey (x runs from the east end westward)
    L=E1-NW;X=lambda u:E1-u;h=8.659-T*VN
    ops=[win(X(18.4),2.5,.9,2.5,3),win(X(15.6),1.8,.9,2.5),win(X(12.7),.8,1.55,2.4,1),win(X(9.9),1.8,.9,2.5),win(X(6.6),1.8,.9,2.5),
         win(X(3.4),1.8,.9,2.5),dr(X(-.55),1.05,2.3,leaf='#8a7458'),win(X(.75),.7,.35,2.3,1),win(X(-5.8),1.8,.9,2.5),win(X(-9.1),1.8,.9,2.5),win(X(-13.8),2.5,.9,2.5,3)]
    def front(f,L):
        x=X(-3.75);q(f,x-.3,x+.3,1.15,2.0,.04,UNIT,'metal')                      # wall vent beside the entrance
        for i in range(6):bx(f,x-.26,x+.26,.04,.07,1.22+i*.12,1.27+i*.12,'#9b9e9a','metal')
        lamp(f,X(1.45),1.75)
    side_wall(m,(E1,VN),(NW,VN),lod,h,ops,extra=front)
    # west return of the notch, the notch's north wall and the west gable (not photographed)
    L=VN-VJ;side_wall(m,(NW,VN),(NW,VJ),lod,h,[win(2.4,1.6,.9,2.4)],foot=.234,prof=[(0,h),(L,zN(VJ))])
    hn=zN(VJ);L=NW-W0
    side_wall(m,(NW,VJ),(W0,VJ),lod,hn,[win(2.1,1.6,4.6,6.0),dr(1.0),win(2.8,1.4,.95,2.35)],split=3.45)
    L=VJ-VS
    side_wall(m,(W0,VJ),(W0,VS),lod,hn,[win(x,1.7,4.6,6.0) for x in (2.2,5.9,9.6)]+[win(x,1.7,.95,2.45) for x in (2.2,5.9)]+[dr(9.4)],
              prof=[(0,hn),(VJ-RV,zN(RV)),(L,zS(VS))],split=3.45)
    # south side: two storeys of paired windows
    L=W1-W0;n=11;hs=zS(VS);ops=[]
    for i in range(n):
        x=(i+.5)*L/n;ops.append(win(x,1.6,4.55,6.05))
        if i==1:ops+=[dr(x-.66),dr(x+.66)]
        elif i==n-1:ops.append(dr(x-.2))
        else:ops.append(win(x,1.7,.8,2.5))
    def south(f,L):
        for u in (-14.4,11.3):goose(f,u-W0,2.45)
    side_wall(m,(W0,VS),(W1,VS),lod,hs,ops,split=3.45,extra=south)
    # the step of one metre at the wing, and the main roof's east gable above the wing roof
    side_wall(m,(W1,VS),(W1,VW),lod,zS(VS),[],prof=[(0,zS(VS)),(VW-VS,zS(VW))],bat=False,corners=False)
    vx=(8.659-8.471+0.6529*EV)/(0.6529+T)
    def upper(f,L):
        v=[VW,RV,vx];low=lambda v:zE(v)-.06
        pts=[(VW,low(VW)),(vx,low(vx)),(RV,zS(RV)),(VW,zS(VW))]
        f.poly([(v_-VW,0,z) for v_,z in pts],'clapboard',SID2)
        if lod:return
        o=win(1.5,.85,4.9,5.75,1);q(f,o['x0'],o['x1'],o['z0'],o['z1'],.02,GL,'glass');casing(f,o)
        q(f,1.48,1.52,o['z0'],o['z1'],.03,TRIM,'paint')
    face(m,(W1,VW),(W1,vx),upper)
    # east wing: a row of windows on the south, windows, a door and a small gable window on the east
    L=E1-W1;he=zE(VW)
    side_wall(m,(W1,VW),(E1,VW),lod,he,[dr(.95,1.0)]+[win(2.5+i*1.06,.76,.75,2.5,1) for i in range(5)],bat=False)
    X=lambda v:v-VW;L=VN-VW;h=8.659-T*VN
    ops=[win(X(-6.45+i*1.1),.8,.75,2.5,1) for i in range(4)]+[dr(X(-1.0),1.05)]+[win(X(1.6),1.7,.9,2.5),win(X(4.9),.8,.75,2.5,1),win(X(6.0),.8,.75,2.5,1)]
    def east(f,L):
        x=X(-1.0)
        f.poly([(x-.85,-.75,2.42),(x+.85,-.75,2.42),(x+.85,-.02,2.85),(x-.85,-.02,2.85)],'roof_asphalt',ROOF2)         # hood over the door
        f.poly([(x-.85,-.02,2.75),(x+.85,-.02,2.75),(x+.85,-.75,2.34),(x-.85,-.75,2.34)],'paint',TRIM)
        bx(f,x-.85,x+.85,.72,.75,2.34,2.44,TRIM,'paint','')
        for s in (-.75,.75):f.tube((x+s,0,2.05),(x+s,-.6,2.44),.035,n=4,slot='wood',color=TRIM)
        o=gw;q(f,o['x0'],o['x1'],o['z0'],o['z1'],.02,GL,'glass');casing(f,o)
        q(f,X(EV)-.02,X(EV)+.02,o['z0'],o['z1'],.03,TRIM,'paint')
    gw=win(X(EV),.95,4.45,5.4,1)
    side_wall(m,(E1,VW),(E1,VN),lod,h,ops,avoid=[gw],prof=[(0,zE(VW)),(X(EV),zE(EV)),(L,h)],extra=east)
    roofs(m,lod);entrance(m,lod)
    for u,v,w,d,hh in ((13.55,-7.95,.5,.8,1.55),(20.9,4.9,.45,.95,1.05),(-19.6,4.1,.95,.45,1.0),(-18.2,4.1,.95,.45,1.0)):outdoor_unit(m,u,v,w,d,hh,lod)
    if lod:return
    decks(m)
    for u in (11.6,5.5,-.5,-6.75,-12.75):skylight(m,u,3.6)
    for u,v in ((16.6,3.4),(8.4,1.1),(-3.6,5.2),(-15.2,.4)):m.tube((u,v,zN(v)-.05),(u,v,zN(v)+.42),.055,n=6,slot='metal',color=BLK)
draw.angle=6.15
build=turned(draw)
