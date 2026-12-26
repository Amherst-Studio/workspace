"""The Hartsbrook School, Bay Road, Hadley: the house with three barrel roofs and the bell tower (ma-112280_898105).

FOUND: the school's own map labels the arched house as the high school; aerials and photographs on hartsbrook.org show it from the
 north, west and south-west; an architect's campus plan of 2009 marks it.
MEASURED (2024 public laser scan, frame turned 34.5 degrees): three barrel roofs on one axis, each a circular arc of radius 5.3 to 5.55 m
 (middle one crown 12.26 m, the two ends 8.69 m); the flat south wing at 3.35 m behind its curved parapet (4.45 m); the flat box at 5.85 m;
 the south-east wing at about 3.5 m over ground that falls 2 m; the porch roof on the north (4.8 to 3.25 m); the turned square tower with one
 sloping roof (13.4 to 15 m); the low bay at the west end (4.7 m).
SEEN: pale vertical boards, silver standing-seam roofs with grey-green verges, the big arched window with red blinds on the north, the rows of
 small windows, five tall windows in the west bay, slit windows, the open top of the tower with its bell and boarded soffit, the metal shed
 roof over the tower door, blue porch posts with braces, the tapered chimney, the rail on the flat roof.
INFERRED: exact places and sizes of openings (from photographs in perspective), floor heights.
MADE UP: every opening of the south side and of the south-east wing's far walls, the door leaves, lamps, meters, downpipe places, vents.
SEAT: 0.69, as the ground file says; its heights then agree with the scan, which the model keeps.
"""
import os,sys,math,random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_hadley_center_common import *

NAME='cloud_public_and_shops_hartsbrook_barrel';IDS=['ma-112280_898105'];A=34.5;SEAT={'ma-112280_898105':.69}
SID='#c3cfd2';TRIM='#d8ddda';FR='#dfe0da';ROOF='#aab1b4';RIB='#c0c6c7';VERGE='#93aa9f';SOFT='#8f969a';CONC='#96938a'
BLUE='#31487a';RED='#94503c';METAL='#9aa6ac';WOOD='#8a6238';FLAT='#c9cbc6';RAIL='#6d6a66'
GL=('#263239','#33424a','#2b373d','#1f2a30','#3e4d52')

#          v0    z0    R    half width
VW=(2.28,3.37,5.32,4.70)
VM=(1.36,6.72,5.55,5.29)
VE=(.57,3.35,5.34,4.50)
def arcz(V,v,off=0.):
    v0,z0,R,h=V;d=min(abs(v-v0),R+off-.01);return z0+math.sqrt((R+off)**2-d*d)
def span(V):return V[0]-V[3],V[0]+V[3]
UW0,UW1,UM1=-18.2,-6.75,7.75
WS,WN=span(VW);MS,MN=span(VM);ES,EN=span(VE)
BOX=(6.4,13.4,-7.9,5.85)                        # flat box behind the east vault: u0, u1, south edge, roof
LOW=3.35;PAR=4.45
CURVE=[(-14.0,-7.5),(-9.0,-7.25),(-3.0,-6.7),(0.0,-6.7),(2.5,-7.1),(4.5,-8.2),(6.0,-9.2),(7.0,-10.0)]
SE=[(7.0,-10.0),(11.0,-18.4),(17.9,-15.2),(14.4,-7.9)]
def zse(u):return 3.35+.05*max(0,u-7.)
TOW=[(-15.4,-2.9),(-17.5,-5.0),(-15.8,-7.9),(-13.4,-5.1)]          # counter-clockwise: north, west, south, east corners
def ztow(u,v):return 7.9-.3*u-.3*v

def ground_(id_,ring,seat):
    p=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'scan','ground-public-and-shops.txt');s=open(p).read().split(f'## {id_}\n')[1].split('## ')[0]
    up=float(s.split('raised ')[1].split()[0])
    return slope(ring,{int(l.split()[1]):(lambda h:h if len(h)>1 else h*2)([float(x)+up-seat for x in l.split(': ')[1].split()]) for l in s.splitlines() if l.startswith('edge ')})

# ------------------------------------------------------------ walls
def wall(m,g,p0,p1,lod,top,low=None,ops=(),cuts=(),boards=True,extra=None,color=SID,seed=1,foot=True):
    """top(x), low(x): heights along the wall (low None: the ground). cuts: x where a height bends or jumps."""
    L=math.dist(p0,p1);ux,uy=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L
    gx=lambda x,d=.3:g(p0[0]+ux*x+uy*d,p0[1]+uy*x-ux*d)
    on_ground=low is None
    lo=(lambda x:gx(x,.15)-.35) if on_ground else low
    X={0.,L}|{c for c in cuts if .02<c<L-.02}
    if on_ground:X|={L*i/max(1,round(L/2.5)) for i in range(1,max(1,round(L/2.5)))}
    X=sorted(X)
    prof=lambda h:[[(a,h(a+.003)),(b,h(b-.003))] for a,b in zip(X,X[1:]) if b-a>.01]
    T,B=prof(top),prof(lo)
    def fn(f,L):
        f.ends=(0,L);f.top=T;f.low=B;f.g=gx;f.seam=(False,False)
        o=upwall(f,B,T,color,list(ops),lod,'paint')
        if lod:return
        for w in o:
            if not w.get('door'):casing(f,w,FR,.07,.03)
            else:casing(f,w,FR,.09,.035)
        if boards:                                                 # upright boards: thin battens in uneven tones
            r=random.Random(seed);x=.2+r.random()*.1
            while x<L-.1:
                z=max(lo(x),gx(x,.05)+(.0 if on_ground else -9))+.02;z1=top(x)-.03
                col=shade(color,r.choice((.88,.91,.94,1.05)))
                for a,b in sorted((w['z0']-.12,w['z1']+.18) for w in o if w['x0']-.13<x<w['x1']+.13)+[(z1,z1)]:
                    if min(a,z1)-z>.12:q(f,x-.016,x+.016,z,min(a,z1),.012,col,'paint')
                    z=max(z,b)
                x+=.42
        if on_ground and foot:                                     # weathered foot and concrete footing
            n=max(1,round(L/1.6))
            for i in range(n):
                a,b=L*i/n+.004,L*(i+1)/n-.004
                if any(w['x0']<b and w['x1']>a and w['z0']<max(gx(a),gx(b))+.6 for w in o):continue
                za,zb=gx(a,.05),gx(b,.05)
                f.poly([(a,-.035,za-.35),(b,-.035,zb-.35),(b,-.035,zb+.22),(a,-.035,za+.22)],'concrete',CONC)
                f.poly([(a,-.035,za+.22),(b,-.035,zb+.22),(b,0,zb+.22),(a,0,za+.22)],'concrete',CONC)
                f.poly([(a,-.018,za+.22),(b,-.018,zb+.22),(b,-.018,zb+.4+.1*math.sin(i*2.3+seed)),(a,-.018,za+.4+.1*math.sin((i-1)*2.3+seed))],'paint',shade(color,.86))
        if extra:extra(f,L,o)
    face(m,p0,p1,fn)

def win(x,w,z0,z1,k=0,v=0,h=0):return shop(x,w,z0,z1,v,h,FR,glass=GL[k%5],depth=.12)
def dr(x,z0,w=1.0,h=2.2,leaf=WOOD,glass=False):return dict(door(x,z0,w,h,leaf,FR,glass),glass=GL[1])

# ------------------------------------------------------------ barrel roofs
def vault(m,V,u0,u1,lod,free=(True,True),end1=None,seed=1,ribstep=.62):
    """u0,u1: the gable walls. free: whether each end has a verge. end1(v): the east end when it is not straight."""
    v0,z0,R,h=V;n=16 if not lod else 7;th=math.asin(min(.999,(h+.24)/R))
    T=[-th+2*th*i/n for i in range(n+1)]
    P=[(v0+R*math.sin(t),z0+R*math.cos(t),math.sin(t),math.cos(t)) for t in T]
    O=.24
    a=lambda v:u0-(O if free[0] else 0)
    b=lambda v:(end1(v) if end1 else u1)+(O if free[1] else 0)
    pt=lambda u,p,off=0.:(u,p[0]+p[2]*off,p[1]+p[3]*off)
    r=random.Random(seed)
    for i,(p,s) in enumerate(zip(P,P[1:])):
        col=shade(ROOF,(.98,1.0,1.02,.99)[i%4])
        m.poly([pt(a(p[0]),p),pt(b(p[0]),p),pt(b(s[0]),s),pt(a(s[0]),s)],'metal',col,True)
    # thickness: eaves, curved verges and the soffit under the overhangs
    for p,sg in ((P[0],-1),(P[-1],1)):
        Q=[pt(a(p[0]),p),pt(b(p[0]),p),pt(b(p[0]),p,-.16),pt(a(p[0]),p,-.16)]
        m.poly(Q if sg>0 else Q[::-1],'metal',VERGE)
    for f_,fn,sg in ((free[0],a,-1),(free[1],b,1)):
        if not f_:continue
        for p,s in zip(P,P[1:]):
            Q=[pt(fn(p[0]),p,.035),pt(fn(s[0]),s,.035),pt(fn(s[0]),s,-.19),pt(fn(p[0]),p,-.19)]
            m.poly(Q if sg<0 else Q[::-1],'metal',VERGE,True)
            if lod:continue
            in_=lambda x:fn(x)-sg*.09
            for off,rev in ((.035,False),(-.19,True)):
                Q=[pt(in_(p[0]),p,off),pt(fn(p[0]),p,off),pt(fn(s[0]),s,off),pt(in_(s[0]),s,off)]
                if sg<0:Q=Q[::-1]
                m.poly(Q[::-1] if rev else Q,'metal',VERGE if off>0 else shade(VERGE,.85),True)
    under=lambda x0,x1:[m.poly([pt(x0(p[0]),p,-.16),pt(x1(p[0]),p,-.16),pt(x1(s[0]),s,-.16),pt(x0(s[0]),s,-.16)][::-1],'paint',SOFT,True) for p,s in zip(P,P[1:])]
    if not lod:
        if free[0]:under(a,lambda v:u0+.02)
        if free[1]:under(lambda v:(end1(v) if end1 else u1)-.02,b)
    # eaves past the long walls
    if not lod:
        for p,q_ in ((P[0],P[1]),(P[-1],P[-2])):
            Q=[pt(u0+.02,p,-.16),pt((end1(p[0]) if end1 else u1)-.02,p,-.16),pt((end1(q_[0]) if end1 else u1)-.02,q_,-.16),pt(u0+.02,q_,-.16)]
            m.poly(Q[::-1] if p is P[0] else Q,'paint',SOFT)
        k=int((min(b(v0),b(v0-h),b(v0+h))-a(v0))/ribstep)
        for j in range(1,k+1):                                      # standing seams
            u=a(v0)+j*ribstep
            if u>min(b(P[0][0]),b(P[-1][0]))-.12:break
            col=r.choice((RIB,RIB,shade(RIB,.93),shade(RIB,.97)))
            for p,s in zip(P,P[1:]):
                m.poly([pt(u-.022,p,.045),pt(u-.022,s,.045),pt(u+.022,s,.045),pt(u+.022,p,.045)][::-1],'metal',col,True)
                m.poly([pt(u-.022,p),pt(u-.022,s),pt(u-.022,s,.045),pt(u-.022,p,.045)][::-1],'metal',shade(col,.86))
                m.poly([pt(u+.022,p,.045),pt(u+.022,s,.045),pt(u+.022,s),pt(u+.022,p)][::-1],'metal',shade(col,.9))

def tri(m,pts,z,slot,color,up=True):
    for t in SH_.constrained_delaunay_triangles(Polygon(pts)).geoms:
        C=list(SH_.geometry.polygon.orient(t).exterior.coords)[:-1]
        m.poly([(u,v,z(u,v)) for u,v in (C if up else C[::-1])],slot,color)
import shapely as SH_

def eastu(v):                                                      # the east end of the low vault is bent, as the scan shows
    return 13.9+(15.2-13.9)*(v-ES)/(.4-ES) if v<.4 else 15.2+(14.4-15.2)*min(1,(v-.4)/(EN-.4))

def arcwall(m,g,V,u,va,vb,lod,low=None,ops=(),seed=1,extra=None,hcut=()):
    """Gable wall at u from v=va to v=vb under the vault V (va>vb: faces west)."""
    L=abs(vb-va);s=1 if vb>va else -1;v=lambda x:va+s*x
    cuts=[L*i/16 for i in range(1,16)]+[abs(c-va) for c in hcut]
    wall(m,g,(u,va),(u,vb),lod,lambda x:arcz(V,v(x),-.07),None if low is None else (lambda x:low(v(x))),ops,cuts,extra=extra,seed=seed)

def draw(m,b,lod,pieces):
    R=uv(b['ring'],A);g=ground_(IDS[0],R,SEAT[IDS[0]])
    eave=lambda V:V[1]+math.sqrt((V[2]-.08)**2-V[3]**2)
    ew,em,ee=eave(VW),eave(VM),eave(VE)
    c=lambda z:(lambda x:z)
    Xu=lambda p0,u:abs(u-p0[0])
    vault(m,VW,UW0,UW1,lod,(True,False),seed=3)
    vault(m,VM,UW1,UM1,lod,(True,True),seed=5)
    vault(m,VE,UM1,15.2,lod,(False,True),end1=eastu,seed=7)

    # ---- north: porch side of the west vault
    p=(UW1,WN);X=lambda u:Xu(p,u)
    ops=[win(X(-7.55),.8,.9,2.35,0),dr(X(-9.0),.06,1.0,2.25),win(X(-10.45),.95,.9,2.35,1),dr(X(-11.75),.06,.9,2.3,'#c8ccc6',True),dr(X(-12.85),.06,.9,2.3,'#c8ccc6',True),
         win(X(-14.55),1.0,.9,2.35,2,1),win(X(-17.0),.95,1.0,2.4,3)]
    ops+=[win(X(-10.2-.62*i),.34,4.98,5.38,i) for i in range(6)]+[win(X(u),.55,4.2,5.3,2) for u in (-17.0,-17.75)]
    def porchwall(f,L,o):
        for u in (-8.2,-13.6):lamp_(f,X(u),2.25)
        meter(f,X(-15.9),n=1);spout(f,X(-16.35),ew-.1,METAL);spout(f,.12,ew-.1,METAL)
    wall(m,g,p,(UW0,WN),lod,c(ew),ops=ops,extra=porchwall,seed=11)
    # ---- north: the middle
    p=(UM1,MN);X=lambda u:Xu(p,u)
    ops=[win(X(u),.95,.95,2.35,i) for i,u in enumerate((6.6,4.4,2.15,-.25,-2.5,-4.8))]
    def midwall(f,L,o):
        splitunit(f,X(.95),.35);spout(f,X(7.45),em-.15,METAL,.1);spout(f,X(-6.3),em-.15,METAL,.1)
    wall(m,g,p,(UW1,MN),lod,c(em),ops=ops,extra=midwall,seed=12)
    bay(m,g,lod,em)
    # the short return where the west vault stands a little further north
    wall(m,g,(UW1,MN),(UW1,WN),lod,lambda x:arcz(VW,MN+x,-.07),seed=13)
    # ---- north: the east vault
    p=(eastu(EN),EN);X=lambda u:Xu(p,u)
    ops=[win(X(u),.95,.95,2.35,i+2) for i,u in enumerate((13.2,11.0,8.8))]+[win(X(u),.95,3.75,5.15,i) for i,u in enumerate((13.2,10.9))]
    ops+=[win(X(u),.36,5.3,5.7,u>9) for u in (9.0,8.4)]
    wall(m,g,p,(UM1,EN),lod,c(ee),ops=ops,extra=lambda f,L,o:(spout(f,.16,ee-.15,METAL),streaks(f,X(11.5),X(10.3),3.66,SID,'paint',4,2,.024)),seed=14)

    # ---- east gable of the low vault (two faces), and the gables of the middle vault
    for (va,vb),sd in (((ES,.4),21),((.4,EN),22)):
        P0,P1=(eastu(va),va),(eastu(vb),vb);L=math.dist(P0,P1);v=lambda x,va=va,vb=vb,L=L:va+(vb-va)*x/L
        ops=[win(L*t,.95,z,z+1.35,i+int(z)) for i,t in enumerate((.3,.72)) for z in (.95,3.6)]+[win(L*(.62 if va<0 else .25),.5,6.4,7.1,1)]
        wall(m,g,P0,P1,lod,lambda x,v=v:arcz(VE,v(x),-.07),ops=ops,cuts=[L*i/9 for i in range(1,9)],seed=sd,
             extra=(lambda f,L,o:lamp_(f,L*.5,2.5)) if va<0 else None)
    # middle vault, east gable: over the low vault, and down to the ground north of it
    low=lambda v:arcz(VE,v,-.07) if v<=EN+.001 else g(UM1+.2,v)-.35
    wall(m,g,(UM1,MS),(UM1,MN),lod,lambda x:arcz(VM,MS+x,-.07),lambda x:low(MS+x),
         [win(.57-MS,.42,9.6,10.6,1)],[MN-MS-(MN-MS)*i/16 for i in range(1,16)]+[EN-MS-.002,EN-MS+.002]+[EN-MS-(EN-ES)*i/10 for i in range(1,10)],seed=23)
    # middle vault, west gable (seen over the west vault): the slit window
    low=lambda v:(arcz(VW,v,-.07) if v>=WS else LOW)
    arcwall(m,g,VM,UW1,MN,MS,lod,low,[win(MN-1.9,.4,9.55,10.75,0)],24,hcut=[WS-.002,WS+.002]+[WS+(MN-WS)*i/10 for i in range(1,10)])
    # ---- west gable and the low bay with tall windows
    arcwall(m,g,VW,UW0,WN,WS,lod,None,[win(WN-2.3,.34,6.3,7.2,2),win(WN+1.95,.8,1.0,2.4,1)],25)
    bayw=[(-18.2,7.0),(-19.05,6.1),(-19.05,-.1),(-18.2,-1.45)];BT=4.7;rim=mitre(bayw,-.14)
    for i,(P0,P1) in enumerate(zip(bayw,bayw[1:])):
        L=math.dist(P0,P1);X=lambda v:abs(v-P0[1])
        ops=[win(X(4.7-.82*k),.52,1.0,3.35,k,0,0) for k in range(5)] if i==1 else [win(L*t,.42,1.0,3.35,k+2) for k,t in enumerate((.32,.68))] if i==2 else []
        wall(m,g,P0,P1,lod,c(BT),ops=ops,seed=31+i,extra=(lambda f,L,o:(hood_(f,L-.55,3.75),spout(f,.2,BT-.1,METAL))) if i==1 else None)
        if lod and i==1:m.poly([(-19.08,v_,z_) for v_,z_ in ((4.96,1.0),(1.16,1.0),(1.16,3.35),(4.96,3.35))],'glass',GL[1])
        a_,b_=rim[i],rim[i+1]
        m.poly([(*a_,BT-.12),(*b_,BT-.12),(*b_,BT+.06),(*a_,BT+.06)],'metal',METAL)
        m.poly([(*a_,BT+.06),(*b_,BT+.06),(*P1,BT+.14),(*P0,BT+.14)],'metal',RIB)
        m.poly([(*P0,BT-.12),(*P1,BT-.12),(*b_,BT-.12),(*a_,BT-.12)],'metal',shade(METAL,.8))
    tri(m,bayw,lambda u,v:BT+.14,'roof_membrane',FLAT)

    # ---- south: the upper walls over the flat roofs
    def small(us,p,z0,z1,w=.7):return [win(abs(u-p[0]),w,z0,z1,i) for i,u in enumerate(us)]
    wall(m,g,(UW0,WS),(-14.0,WS),lod,c(ew),ops=[win(1.2,.7,3.9,5.1,2)],seed=41)
    wall(m,g,(-14.0,WS),(UW1,WS),lod,c(ew),c(LOW),small((-12.6,-10.9,-9.2,-7.8),(-14.0,WS),4.15,5.2),seed=42)
    wall(m,g,(UW1,MS),(UM1,MS),lod,c(em),c(LOW),small((-4.9,-2.6,-.3,2.0,4.3,6.0),(UW1,MS),4.3,5.7,.9)+small((-2.6,2.0),(UW1,MS),6.7,7.7),seed=43)
    wall(m,g,(UM1,ES),(BOX[1],ES),lod,c(ee),c(BOX[3]),[],seed=44)
    wall(m,g,(BOX[1],ES),(eastu(ES),ES),lod,c(ee),seed=45)
    # ---- the box behind the east vault
    u0,u1,vs,bz=BOX
    wall(m,g,(u0,ES),(u0,vs),lod,c(bz),c(LOW),[win(1.6,.8,4.0,5.2,1)],seed=46)
    wall(m,g,(u0,vs),(u1,vs),lod,c(bz),lambda x:zse(u0+x),small((8.0,10.2,12.2),(u0,vs),4.2,5.3,.8),seed=47)
    wall(m,g,(u1,vs),(u1,ES),lod,c(bz),ops=[win(1.3,.8,.9,2.3,0),win(1.3,.8,3.6,4.8,2)],seed=48)
    tri(m,[(u0,vs),(u1,vs),(u1,ES),(UM1,ES),(u0,ES)],lambda u,v:bz-.04,'roof_membrane',FLAT)
    for P0,P1 in (((u0,ES),(u0,vs)),((u0,vs),(u1,vs)),((u1,vs),(u1,ES))):coping(m,P0,P1,bz)
    # ---- the low south wing behind its curved parapet
    pts=[(-14.0,WS)]+CURVE;back=mitre(pts,.3)
    for i,(P0,P1) in enumerate(zip(pts,pts[1:])):
        L=math.dist(P0,P1);ops=[]
        if i==0:ops=[win(L*.55,1.0,.95,2.3,1)]
        elif i in(1,2):ops=[win(L*t,.9,.95,2.35,k+i) for k,t in enumerate((.17,.5,.83))]
        elif i==3:ops=[dr(1.5,.3,1.0,2.2,'#4f7a86')]
        elif i in(4,5):ops=[win(L*.5,1.1,.95,2.35,i,1)]
        def ex(f,L,o,i=i):
            bx(f,0,L,0,.045,3.28,3.42,TRIM,'metal','b')                  # the flashing at roof level
            if i==3:
                lamp_(f,2.45,2.35)
                bx(f,.8,2.2,0,.75,2.66,2.74,METAL,'metal','b')                # a small hood over the door
                for x in (.9,2.06):f.tube((x,-.03,2.35),(x,-.6,2.66),.025,n=4,slot='metal',color='#4a4f52',caps=False)
            if i==1:meter(f,L*.335,n=1)
            if i in(0,2,4):spout(f,L-.25,3.3,METAL)
            if i==5:grille_(f,L*.5,2.75)
        wall(m,g,P0,P1,lod,c(PAR),ops=ops,seed=51+i,extra=ex)
        a_,b_=back[i],back[i+1]                                     # parapet: cap and inner face
        m.poly([(*P0,PAR),(*P1,PAR),(*b_,PAR),(*a_,PAR)],'metal',METAL)
        m.poly([(*b_,LOW),(*a_,LOW),(*a_,PAR),(*b_,PAR)],'paint',shade(SID,.9))
    tri(m,pts+[(6.4,-7.9),(6.4,MS),(UW1,MS),(UW1,WS)],lambda u,v:LOW,'roof_membrane',FLAT)
    # ---- the south-east wing: two floors where the ground falls, rail on the roof
    seq=SE
    for i,(P0,P1) in enumerate(zip(seq,seq[1:])):
        L=math.dist(P0,P1);ops=[]
        zt=lambda x,P0=P0,P1=P1,L=L:zse(P0[0]+(P1[0]-P0[0])*x/L)
        def gf(t,P0=P0,P1=P1,L=L):return g(P0[0]+(P1[0]-P0[0])*t,P0[1]+(P1[1]-P0[1])*t)
        ts=(.16,.38,.62,.84) if i<2 else (.2,.5,.8)
        for k,t in enumerate(ts):
            zg=gf(t)
            ops.append(win(L*t,.85,1.05,2.4,k+i,1 if k%2 else 0))
            if zg<-.9 and not(i==1 and k==2):ops.append(win(L*t,.7,max(zg+.55,-1.35),-.2,k))
        if i==1:ops.append(dr(L*.62,gf(.62)+.08,1.0,2.15,'#d0d2cc'))
        def ex(f,L,o,i=i,P0=P0,P1=P1):
            if i==1:lamp_(f,L*.62+.95,f.g(L*.62)+2.2);spout(f,L-.2,None,METAL)
            if i==0:spout(f,.3,None,METAL);hood_(f,L*.5,.2)
        wall(m,g,P0,P1,lod,zt,ops=ops,seed=61+i,extra=ex)
        coping(m,P0,P1,zt(0),zt(L))
        if not lod:rail(m,inset(P0,P1,.12)[0],inset(P0,P1,.12)[1],max(zt(0),zt(L)),1.05,RAIL,.55,1.8,(1,1),'metal')
    wall(m,g,(14.4,-7.9),(BOX[1],-7.9),lod,c(zse(14.)),seed=64)
    wall(m,g,(6.4,-7.9),(7.0,-10.0),lod,c(zse(7.)+.02),c(LOW),boards=False,seed=65)
    tri(m,SE+[(13.4,-7.9),(6.4,-7.9)],lambda u,v:zse(u),'roof_membrane',FLAT)

    tower(m,g,lod)
    porch(m,g,lod)
    # ---- tapered metal chimney at the corner of the box
    cu,cv=13.95,-5.9;zg=g(cu+.5,cv)-.4
    frust(m,cu,cv,zg,5.9,.52,.5,'#9ca7ac');frust(m,cu,cv,5.9,7.75,.5,.3,'#9ca7ac')
    m.box(cu-.4,cu+.4,cv-.4,cv+.4,7.75,7.83,'metal','#7d8589','');m.tube((cu,cv,7.83),(cu,cv,8.1),.16,.16,8 if not lod else 5,'metal','#6b7276')
    if lod:return
    for k in range(1,6):                                            # seams of the chimney
        z=zg+k*1.15
        if z<5.8:frust(m,cu,cv,z,z+.04,.54,.54,'#838d92')
    # ---- small things on the flat roofs
    for u,v,z in ((-9.0,-4.6,LOW),(-1.0,-5.2,LOW),(9.6,-5.6,BOX[3]-.04),(12.0,-11.5,zse(12.0))):
        m.tube((u,v,z-.05),(u,v,z+.35),.07,.07,7,'metal','#777d80');m.tube((u,v,z+.34),(u,v,z+.42),.12,.02,7,'metal','#777d80')
    m.box(2.6,3.4,-5.4,-4.6,LOW,LOW+.35,'metal_panel','#c3c6c4','d')

def mitre(P,d):
    """Polyline moved d to its left, corners mitred."""
    N=[];out=[]
    for a,b in zip(P,P[1:]):L=math.dist(a,b);N.append((-(b[1]-a[1])/L,(b[0]-a[0])/L))
    for i,p in enumerate(P):
        a,b=N[max(0,i-1)],N[min(i,len(N)-1)];k=d/(1+a[0]*b[0]+a[1]*b[1]);out.append((p[0]+(a[0]+b[0])*k,p[1]+(a[1]+b[1])*k))
    return out

def inset(P0,P1,d):
    L=math.dist(P0,P1);nx,ny=-(P1[1]-P0[1])/L,(P1[0]-P0[0])/L
    return (P0[0]+nx*d,P0[1]+ny*d),(P1[0]+nx*d,P1[1]+ny*d)

def coping(m,P0,P1,z0,z1=None):
    z1=z0 if z1 is None else z1;L=math.dist(P0,P1);t=.013/L
    P0,P1=(P0[0]+(P1[0]-P0[0])*t,P0[1]+(P1[1]-P0[1])*t),(P1[0]-(P1[0]-P0[0])*t,P1[1]-(P1[1]-P0[1])*t);a,b=inset(P0,P1,-.07);c_,d=inset(P0,P1,.14)
    m.poly([(*a,z0+.05),(*b,z1+.05),(*d,z1+.05),(*c_,z0+.05)],'metal',METAL)
    m.poly([(*a,z0-.13),(*b,z1-.13),(*b,z1+.05),(*a,z0+.05)],'metal',METAL)
    m.poly([(*c_,z0-.04),(*a,z0-.13),(*a,z0+.05),(*c_,z0+.05)],'metal',shade(METAL,.9))
    m.poly([(*b,z1-.13),(*d,z1-.04),(*d,z1+.05),(*b,z1+.05)],'metal',shade(METAL,.9))
    m.poly([(*a,z0-.13),(*c_,z0-.04),(*d,z1-.04),(*b,z1-.13)],'metal',shade(METAL,.75))

def bay(m,g,lod,em):
    """The bay of the big arched window on the north side of the middle vault."""
    u0,u1,vf,zb=-2.95,3.55,7.12,3.15;c=(u0+u1)/2;hw=(u1-u0)/2
    top=lambda u:8.75+.95*math.sqrt(max(0,1-((u-c)/hw)**2*.8))-.0
    n=14 if not lod else 6;U=[u0+(u1-u0)*i/n for i in range(n+1)]
    wx0,wx1=c-2.75,c+2.75;sill=5.75;head=lambda u:top(u)-.32
    def quadf(a,b,za,zb_,za1,zb1,col,slot='paint',v=vf):m.poly([(b,v,zb_),(a,v,za),(a,v,za1),(b,v,zb1)],slot,col)
    for a,b in zip(U,U[1:]):
        quadf(a,b,zb,zb,sill,sill,SID)
        quadf(a,b,head(a),head(b),top(a),top(b),SID)
    for a,b in ((u0,wx0),(wx1,u1)):
        k=[a]+[u for u in U if a<u<b]+[b]
        for p,q_ in zip(k,k[1:]):quadf(p,q_,sill,sill,head(p),head(q_),SID)
    # sides, soffit
    m.poly([(u0,MN,zb),(u0,vf,zb),(u0,vf,top(u0)),(u0,MN,top(u0))][::-1],'paint',shade(SID,.95))
    m.poly([(u1,vf,zb),(u1,MN,zb),(u1,MN,top(u1)),(u1,vf,top(u1))][::-1],'paint',shade(SID,.95))
    m.poly([(u0,MN,zb),(u1,MN,zb),(u1,vf,zb),(u0,vf,zb)],'paint',shade(SID,.8))
    # the little curved roof back to the vault
    back=lambda z:VM[0]+math.sqrt(max(0,VM[2]**2-(min(z,VM[1]+VM[2])-VM[1])**2))-.05
    for a,b in zip(U,U[1:]):
        za,zb_=top(a),top(b);v2=vf+.18
        m.poly([(a,v2,za+.06),(a,back(za+.06),za+.06),(b,back(zb_+.06),zb_+.06),(b,v2,zb_+.06)],'metal',ROOF,True)
        m.poly([(b,v2,zb_-.1),(a,v2,za-.1),(a,v2,za+.06),(b,v2,zb_+.06)],'metal',VERGE)
        m.poly([(a,v2,za-.1),(b,v2,zb_-.1),(b,vf,zb_-.1),(a,vf,za-.1)],'metal',shade(VERGE,.8))
    for u,s in ((u0,-1),(u1,1)):
        u+=s*.012
        P=[(u,MN-.02,top(u)-.1),(u,vf+.18,top(u)-.1),(u,vf+.18,top(u)+.06),(u,back(top(u)+.06),top(u)+.06)]
        m.poly(P if s>0 else P[::-1],'metal',VERGE)
    # glass, blinds, reveals
    vg=vf-.14
    W_=[wx0]+[u for u in U if wx0<u<wx1]+[wx1]
    for a,b in zip(W_,W_[1:]):
        quadf(a,b,sill,sill,head(a),head(b),GL[1],'glass',vg)
        m.poly([(a,vg,head(a)),(b,vg,head(b)),(b,vf,head(b)),(a,vf,head(a))][::-1],'paint',FR)
    m.poly([(wx0,vg,sill),(wx0,vf,sill),(wx1,vf,sill),(wx1,vg,sill)][::-1],'paint',FR)
    for u,s in ((wx0,1),(wx1,-1)):
        P=[(u,vg,sill),(u,vf,sill),(u,vf,head(u)),(u,vg,head(u))];m.poly(P if s>0 else P[::-1],'paint',FR)
    if lod:return
    k=9
    for i in range(k):
        a=wx0+(wx1-wx0)*i/k;b=wx0+(wx1-wx0)*(i+1)/k
        if i!=4:quadf(a+.14,b-.1,6.72,6.72,head(a+.14)-.08,head(b-.1)-.08,shade(RED,(1,.9,1.1,.95)[i%4]),'paint',vg+.012)
        if i:m.box(a-.038,a+.038,vg,vg+.09,sill,head(a)-.005,'paint',FR,'f')
    m.box(wx0+.012,wx1-.012,vg,vg+.075,6.55,6.66,'paint',FR,'f')
    for a,b in zip(W_,W_[1:]):m.poly([(b,vf+.04,head(b)),(a,vf+.04,head(a)),(a,vf+.04,head(a)+.1),(b,vf+.04,head(b)+.1)],'wood',FR)
    for a,b in zip(W_,W_[1:]):
        m.poly([(a,vf,head(a)+.1),(a,vf+.04,head(a)+.1),(b,vf+.04,head(b)+.1),(b,vf,head(b)+.1)][::-1],'wood',FR)
    m.box(wx0-.1,wx1+.1,vf,vf+.09,sill-.1,sill,'wood',FR,'f')
    for u in [u0+.3+.42*i for i in range(16)]:                      # battens under the window
        if u<u1-.1:m.poly([(u+.016,vf+.012,zb+.04),(u-.016,vf+.012,zb+.04),(u-.016,vf+.012,sill-.14),(u+.016,vf+.012,sill-.14)],'paint',shade(SID,.91))

def tower(m,g,lod):
    ZW=11.55
    for i in range(4):
        P0,P1=TOW[i],TOW[(i+1)%4];L=math.dist(P0,P1);zt=lambda x,P0=P0,P1=P1,L=L:ztow(P0[0]+(P1[0]-P0[0])*x/L,P0[1]+(P1[1]-P0[1])*x/L)
        ops=[]
        if i==1:ops=[dr(L*.55,g(-16.9,-6.6)+.06,1.05,2.25,'#b98b45'),win(L*.62,.3,8.3,9.5,1),win(L*.16,.28,4.6,5.6,2)]
        if i==2:ops=[win(L*.5,.34,6.7,7.8,3),win(L*.5,.34,9.3,10.2,0)]
        def ex(f,L,o,i=i):
            if lod:return
            for k in range(1,int(L/.45)):                            # ribbed sheet cladding
                x=k*.45
                if i in(1,2) and not any(w['x0']-.14<x<w['x1']+.14 for w in o):bx(f,x-.018,x+.018,0,.03,5.75,ZW-.12,shade(SID,.9),'metal','bdu')
            bx(f,-.03,L+.03,0,.06,ZW-.1,ZW+.05,TRIM,'metal','b')
            if i==1:
                lamp_(f,L*.55+.92,f.g(L*.55)+2.25)
        wall(m,g,P0,P1,lod,lambda x:ZW,ops=ops,extra=ex,seed=71+i,boards=i not in(1,2),foot=True)
    # deck of the lantern and its core
    tri(m,TOW,lambda u,v:ZW-.02,'roof_membrane',shade(FLAT,.8))
    cu=sum(p[0] for p in TOW)/4;cv=sum(p[1] for p in TOW)/4
    C=[(cu+(p[0]-cu)*.45,cv+(p[1]-cv)*.45) for p in TOW]
    for i in range(4):
        P0,P1=C[i],C[(i+1)%4]
        m.poly([(*P0,ZW-.05),(*P1,ZW-.05),(*P1,ztow(*P1)-.1),(*P0,ztow(*P0)-.1)],'paint',shade(SID,.95))
    for i,p in enumerate(TOW):                                       # corner posts, open top
        x=cu+(p[0]-cu)*.93;y=cv+(p[1]-cv)*.93
        m.tube((x,y,ZW-.05),(x,y,ztow(x,y)-.08),.1,.1,6 if not lod else 4,'paint',TRIM,caps=False)
    E=[(cu+(p[0]-cu)*1.2,cv+(p[1]-cv)*1.2) for p in TOW]
    m.poly([(*p,ztow(*p)+.14) for p in E],'metal',RIB)
    m.poly([(*p,ztow(*p)-.1) for p in E[::-1]],'wood',WOOD)
    for i in range(4):
        P0,P1=E[i],E[(i+1)%4]
        m.poly([(*P0,ztow(*P0)-.1),(*P1,ztow(*P1)-.1),(*P1,ztow(*P1)+.14),(*P0,ztow(*P0)+.14)],'metal',TRIM)
    if not lod:
        bu,bv=E[2][0]*.93+cu*.07,E[2][1]*.93+cv*.07;z=ztow(bu,bv)-.12          # the bell under the high corner
        m.tube((bu,bv,z),(bu,bv,z-.22),.025,.025,5,'metal','#3a3a36')
        m.lathe([(.22,z-.62),(.17,z-.52),(.13,z-.34),(.1,z-.24),(.02,z-.2)],10,(bu,bv),'metal','#6f5a2e')
    # the metal shed roof over the door on the west face
    P0,P1=TOW[1],TOW[2];L=math.dist(P0,P1)
    def sh(f,L_):
        a,b=.05,L_-.05;za,zb,d=5.75,3.05,1.35
        f.poly([(a,-d,zb),(b,-d,zb),(b,-.03,za),(a,-.03,za)],'metal',RIB)
        f.poly([(a,-.03,za-.14),(b,-.03,za-.14),(b,-d,zb-.14),(a,-d,zb-.14)],'wood',WOOD)
        f.poly([(a,-d,zb-.14),(b,-d,zb-.14),(b,-d,zb),(a,-d,zb)],'metal',TRIM)
        f.poly([(a,-.03,za-.14),(a,-d,zb-.14),(a,-d,zb),(a,-.03,za)],'metal',TRIM);f.poly([(b,-d,zb-.14),(b,-.03,za-.14),(b,-.03,za),(b,-d,zb)],'metal',TRIM)
        if lod:return
        x=a+.1
        while x<b:
            f.poly([(x-.02,-d,zb+.035),(x+.02,-d,zb+.035),(x+.02,-.04,za+.035),(x-.02,-.04,za+.035)],'metal',shade(RIB,1.06));x+=.45
        for x in (a+.12,b-.12):f.tube((x,-.04,zb-1.0),(x,-d+.2,zb-.05),.045,.045,5,'metal','#4a4f52',caps=False)
    face(m,P0,P1,sh)

def porch(m,g,lod):
    u0,u1,va,vb,za,zb=-15.65,-7.55,WN,9.85,4.78,3.25
    z=lambda v:za+(zb-za)*(v-va)/(vb-va);t=.14
    m.poly([(u0,va,za),(u0,vb,zb),(u1,vb,zb),(u1,va,za)][::-1],'metal',ROOF)
    m.poly([(u0,va,za-t),(u0,vb,zb-t),(u1,vb,zb-t),(u1,va,za-t)],'wood',shade(TRIM,.8))
    m.poly([(u0,vb,zb-t),(u0,vb,zb),(u1,vb,zb),(u1,vb,zb-t)],'metal',VERGE)
    for u,s in ((u0,-1),(u1,1)):
        P=[(u,va,za-t),(u,vb,zb-t),(u,vb,zb),(u,va,za)];m.poly(P if s>0 else P[::-1],'metal',VERGE)
    vp=vb-.4
    for u in (-15.35,-13.35,-10.0,-7.85):
        zg=g(u,vp);top=z(vp)-t
        m.box(u-.075,u+.075,vp-.075,vp+.075,zg-.1,top,'paint',BLUE,'du')
        if lod:continue
        m.box(u-.14,u+.14,vp-.14,vp+.14,zg-.35,zg+.08,'concrete',CONC,'d')
        for s in (-1,1):
            if u0+.1<u+s*.7<u1-.1:m.tube((u,vp,top-.9),(u+s*.68,vp,top-.03),.05,.05,4,'paint',BLUE,caps=False)
    m.box(u0+.05,u1-.05,vp-.06,vp+.06,z(vp)-t-.16,z(vp)-t,'paint',BLUE,'lr' if lod else '')
    if lod:return
    x=u0+.3
    while x<u1-.1:
        m.poly([(x-.022,va+.03,z(va+.03)+.035),(x-.022,vb,zb+.035),(x+.022,vb,zb+.035),(x+.022,va+.03,z(va+.03)+.035)][::-1],'metal',RIB);x+=.55
    # a plank walk under the porch
    zg=max(g(-11.5,8.5),g(-11.5,9.8))
    m.box(-13.4,-8.2,va,9.2,zg-.35,max(.04,zg+.04),'wood','#8b7f6c','d')

def frust(m,u,v,z0,z1,a,b,col):
    A_=[(u-a,v-a),(u+a,v-a),(u+a,v+a),(u-a,v+a)];B_=[(u-b,v-b),(u+b,v-b),(u+b,v+b),(u-b,v+b)]
    for i in range(4):
        j=(i+1)%4;m.poly([(*A_[i],z0),(*A_[j],z0),(*B_[j],z1),(*B_[i],z1)],'metal',col)

def lamp_(f,x,z):
    bx(f,x-.08,x+.08,0,.11,z-.14,z+.12,'#4f5557','metal','b');bx(f,x-.055,x+.055,.02,.095,z-.2,z-.142,'#e9dfbb','glass','u')
def grille_(f,x,z):
    bx(f,x-.22,x+.22,0,.04,z,z+.3,'#6d7375','metal','b')
def hood_(f,x,z):bx(f,x-.18,x+.18,0,.16,z,z+.25,'#aeb4b4','metal','b')
def splitunit(f,x,z):
    bx(f,x-.42,x+.42,.05,.4,z,z+.62,'#d4d5cf','metal_panel','');f.tube((x-.1,-.405,z+.31),(x-.1,-.42,z+.31),.22,n=10,slot='metal',color='#6a6f70')
    for a in (x-.3,x+.26):bx(f,a,a+.05,0,.38,z-.06,z-.002,'#777b7a','metal','b')
    bx(f,x+.3,x+.36,0,.06,z+.6,z+1.7,'#d4d5cf','metal','b')

draw.angle=A
build=turned(draw)
