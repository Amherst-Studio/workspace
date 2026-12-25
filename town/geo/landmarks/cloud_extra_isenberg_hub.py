"""Isenberg Business Innovation Hub, UMass Amherst (opened 2019). It has no record; it is placed from the origin of toa-10618.

This is an extra: IDS is empty, so lib/landmark.py builds nothing from it. Run it by itself:
    ./run.sh py landmarks/cloud_extra_isenberg_hub.py
 It writes out/landmarks/extra-isenberg-hub.npz (metres from the origin of toa-10618, x east, y north) and checks size, triangles, faces and overlap.

READ (text only, pages of the architects, the university and the architecture press): by BIG with Goody Clancy; about 6,270 m2; three storeys; it goes
 on from the north end of the 1964 building, loops east and comes back to it; circulation joins on all levels; the loop frames a round
 court with a garden and stone benches; two paths lead to the court between the old building and the new one, a large copper-clad
 bridge crosses one and a small glazed bridge the other; upright copper-clad fins three storeys tall in front of a glass wall; copper modules
 two feet wide, glass three and a half feet; at the north-west corner the fins lean over like dominoes and open a triangle of glass, the main
 entrance; no curved panels; a reflecting roof.
MEASURED (the outline of the whole school in src/map.json, (c) OpenStreetMap contributors, ODbL 1.0): the straight west and north sides, the
 square north-west corner, the round side (one circle fits it within .13 m, radius 31.75 m), the 2.6 m and 6 to 7 m gaps. That map stands .66 m north
 and .17 m west of our records at the three buildings it shares with them; the outline here is moved back by that much.
INFERRED: floors at 0, 4 and 8 m as in the 1964 building; the roof at 12.5 m; the court has the same centre as the round side and a
 radius of 13.5 m (from the floor area); the large bridge is the eastern one, where the gap is wide.
INVENTED: how far the fins lean and over what length, fin depth, copper tones, parapet, court facade, mullions, doors, paving, bench places,
 roof units, skylights, lamps, the footing 1.8 m deep (the scan gives no ground heights under the loop).
"""
import os,sys,math,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','lib'))
from cloud_umass_south import *
from shapely.geometry import Polygon as Pg,Point,LineString

NAME='extra_isenberg_hub';IDS=[];ORIGIN_OF='toa-10618';FILE='extra-isenberg-hub'
MOVE=(.17,-.66);mv=lambda x,y:(x+MOVE[0],y+MOVE[1])
C=mv(12.39,47.98);RO=31.75;RI=13.5                              # centre of the loop, outer and inner radius
NW,WS,WE=mv(-27.73,69.5),mv(-17.73,38.5),mv(-7.03,41.9)       # north-west corner; the wall north of the narrow path
SE,SN,SR=mv(18.07,16.6),mv(17.07,20.0),mv(26.07,19.5)         # the end beside the wide path, and where the circle begins
FL=(0,4.0,8.0);ZR,ZT,ZB=12.5,13.35,-1.8;PITCH=(24+42)*.0254      # two feet of copper and three and a half of glass
COP=('#8a5638','#925c3c','#7f4e34','#9a6440');COPD='#5f3c2a';BRZ='#3d3631';GL=('#31444b','#3b515a','#2b3c43','#445c64');STO='#c4beb1'

def pol(a,r=RO):return (C[0]+r*math.cos(a),C[1]+r*math.sin(a))
def hit(p,q,r):
    """Where the line p->q, made longer, first meets the circle of radius r round C."""
    L=math.dist(p,q);d=((q[0]-p[0])/L,(q[1]-p[1])/L);w=(p[0]-C[0],p[1]-C[1]);b=w[0]*d[0]+w[1]*d[1];t=-b-math.sqrt(b*b-(w[0]**2+w[1]**2-r*r));return (p[0]+d[0]*t,p[1]+d[1]*t)
def tangent():
    """Point where a line from the north-west corner touches the round side."""
    dx,dy=NW[0]-C[0],NW[1]-C[1];return math.atan2(dy,dx)-math.acos(RO/math.hypot(dx,dy))
ang=lambda p:math.atan2(p[1]-C[1],p[0]-C[0])
AT,AS=tangent(),ang(SR);NA=round((AT-AS)*RO/PITCH)              # facets of the round side, one for each module
ARC=[pol(AS+(AT-AS)*i/NA) for i in range(NA+1)]                # counter-clockwise: from the south-east to the north
IW,IE=hit(WS,WE,RI),hit(SE,SN,RI);a0,a1=ang(IW),ang(IE)
if a1>a0:a1-=2*math.pi
NI=round((a0-a1+0)*RI/1.5);a1c=a1+2*math.pi if a1+2*math.pi-a0<0 else a1
IARC=[pol(a0+(a1-a0)*i/NI,RI) for i in range(NI+1)]            # the court wall, clockwise round the court from the west wing
FOOT=[SE,*ARC,NW,WS,*IARC]                                     # ground outline
OLD=None                                                        # outline of toa-10618, set by main()

def fin(f,xt,xb,w,d,k,z0=ZB,z1=ZT-.06,parts_=(4.0,8.0),lod=0):
    """One copper fin, top at xt and foot at xb, in three lengths of slightly different tone."""
    at=lambda z:xt+(xb-xt)*(z1-z)/(z1-max(z0,0)) if z>0 else xb
    Z=[z0,*([0] if abs(xt-xb)>.02 else []),*([p for p in parts_ if z0<p<z1] if not lod else []),z1]
    for i,(a,b) in enumerate(zip(Z,Z[1:])):
        l0,l1=at(a)-w/2,at(b)-w/2;r0,r1=l0+w,l1+w;c=COP[(k*5+i*3)%4]
        f.poly([(l0,-d,a),(r0,-d,a),(r1,-d,b),(l1,-d,b)],'metal_panel',c)
        if lod:continue
        s=shade(c,.86);f.poly([(l0,0,a),(l0,-d,a),(l1,-d,b),(l1,0,b)],'metal_panel',s);f.poly([(r0,-d,a),(r0,0,a),(r1,0,b),(r1,-d,b)],'metal_panel',s)
        if a>.1:q(f,l0,r0,a-.02,a+.02,d+.004,COPD,'metal')         # joint

def glass(f,L,n,lod,z0=ZB,skip=(),mull=(),seed=0):
    """Glass wall in n panes, with floor bands. skip: x ranges left open at the ground; mull: x range with full mullions."""
    if lod:
        q(f,0,L,z0,ZR,0,GL[seed%4],'glass')
        for z in FL[1:]:q(f,0,L,z-.45,z,.02,BRZ,'metal')
        return
    q(f,0,L,z0,.14,0,'#8f8b82','concrete')
    for j,z in enumerate(FL):
        t=FL[j+1]-.42 if j<2 else ZR-.35
        for i in range(n):
            a,c=L*i/n,L*(i+1)/n;q(f,a,c,z+(.14 if j==0 else .06),t,0,GL[(i*7+j*3+seed+(i//3)*2)%4],'glass')
        bx(f,0,L,0,.05,t,t+.48,BRZ,'metal','blr')
        q(f,0,L,z+1.02 if j else 2.75,z+1.07 if j else 2.81,.03,BRZ,'metal')
    q(f,0,L,ZR+.13,ZT-.1,0,COPD,'metal_panel')
    for i in range(n+1):
        x=L*i/n
        if any(a<=x<=b for a,b in mull):bx(f,max(0,x-.04),min(L,x+.04),0,.11,.14,ZR-.35,BRZ,'metal','bdu')

def doors(f,x,n,lod,z=.02,canopy=True):
    """n pairs of glass doors in a bronze portal."""
    w=n*1.9
    if lod:return
    bx(f,x-w/2-.16,x+w/2+.16,0,.42,z+2.42,z+2.62,BRZ,'metal','b')
    for s in (-1,1):bx(f,x+s*(w/2+.08)-.08,x+s*(w/2+.08)+.08,0,.42,z-.4,z+2.42,BRZ,'metal','bdu')
    for i in range(2*n):
        a=x-w/2+i*.95;q(f,a+.05,a+.9,z+.12,z+2.36,.2,GL[1],'glass')
        for p,r in ((a,a+.05),(a+.9,a+.95)):q(f,p,r,z,z+2.42,.215,BRZ,'metal')
        q(f,a+.05,a+.9,z,z+.12,.215,BRZ,'metal');q(f,a+.05,a+.9,z+2.36,z+2.42,.215,BRZ,'metal')
        h=a+(.8 if i%2==0 else .15);bx(f,h-.02,h+.02,.22,.29,z+.9,z+1.5,METAL,'metal','b')
    if canopy:
        bx(f,x-w/2-.7,x+w/2+.7,0,1.7,z+2.72,z+2.86,COPD,'metal_panel','b')
        for s in (-1,1):bx(f,x+s*(w/2+.45)-.08,x+s*(w/2+.45)+.08,.05,.17,z+1.7,z+2.05,'#eadfb4','lit_glass','b')

def leaning(f,L,s,D,T,lod,x0=0,x1=None):
    """Fins of a straight side whose north-west end is at x=0 (s=1) or x=L (s=-1): tops evenly spaced, feet pulled D away, less and less over T."""
    n=round(L/PITCH);p=L/n
    for i in range(n+(0 if s>0 else 1)):
        t=(i+.5)*p if s>0 else (i+.5)*p
        if t>L:continue
        d=max(0,D*(1-t/T));k=1+.45*d/D;xt,xb=t,t+d
        if xb+.4*k>L:continue
        X=(lambda v:v) if s>0 else (lambda v:L-v)
        fin(f,X(xt),X(xb),.61*k,.48,i,lod=lod)

DW,TW,DN,TN=10.5,23.5,12.5,27.0
def bridge_polys():
    """Copper bridge over the wide path and glazed bridge over the narrow one, cut to the two buildings."""
    u=(SN[0]-SE[0],SN[1]-SE[1]);l=math.hypot(*u);u=(u[0]/l,u[1]/l);n=(-u[1],u[0]);hub=Pg(FOOT)
    a=(SN[0]-.2*u[0],SN[1]-.2*u[1]);b=(a[0]+6.4*u[0],a[1]+6.4*u[1]);E=Pg([a,b,(b[0]+n[0]*12,b[1]+n[1]*12),(a[0]+n[0]*12,a[1]+n[1]*12)])
    e=(WE[0]-WS[0],WE[1]-WS[1]);l=math.hypot(*e);e=(e[0]/l,e[1]/l);n=(e[1],-e[0]);a=WE;b=(a[0]+3.6*e[0],a[1]+3.6*e[1]);W=Pg([a,b,(b[0]+n[0]*4,b[1]+n[1]*4),(a[0]+n[0]*4,a[1]+n[1]*4)])
    out=[]
    for p,near in ((E,SN),(W,WE)):
        g=p.difference(OLD.buffer(.03,join_style=2)).difference(hub.buffer(.02,join_style=2))
        out.append(S.geometry.polygon.orient(min(parts(g),key=lambda t:t.distance(Point(near))).simplify(.02)))
    return out

def draw(m,lod):
    F=Pg(FOOT);n=len(FOOT)
    # ---- west side, north side and the round side
    def west(f,L):
        glass(f,L,round(L/PITCH),lod,mull=((0,DW+1.0),));leaning(f,L,1,DW,TW,lod);doors(f,3.4,2,lod)
    def north(f,L):
        glass(f,L,round(L/PITCH),lod,mull=((L-DN-1.0,L),),seed=2);leaning(f,L,-1,DN,TN,lod);doors(f,L-4.2,2,lod)
    face(m,NW,WS,west);face(m,ARC[-1],NW,north)
    step=2 if lod else 1
    for i in range(0,NA,step):
        a,b=ARC[i],ARC[min(i+step,NA)];face(m,a,b,lambda f,L:(glass(f,L,1,lod,seed=i),fin(f,L/2,L/2,.61*step,.48,i,lod=lod)))
    if not lod:                                                 # a quiet door on the east, under the fins
        i=int(NA*.42);face(m,ARC[i],ARC[i+1],lambda f,L:None)
    def south(f,L):
        k=round(L/PITCH);glass(f,L,k,lod,seed=1);[fin(f,L*(i+.5)/k,L*(i+.5)/k,.61,.48,i,lod=lod) for i in range(k)]
    face(m,SE,ARC[0],south)
    # ---- the walls along the two paths: copper with narrow windows
    def path(f,L,seed):
        k=max(1,round(L/1.9))
        if lod:q(f,0,L,ZB,ZT-.1,0,COP[1],'metal_panel');return
        q(f,0,L,ZB,.14,0,'#8f8b82','concrete')
        for i in range(k):
            a,c=L*i/k,L*(i+1)/k
            for j,z in enumerate(FL):
                t=FL[j+1] if j<2 else ZT-.1;z0=max(z,.14);col=COP[(i*3+j+seed)%4]
                if (i+j)%2:q(f,a,c,z0,t,0,col,'metal_panel')
                else:
                    x=(a+c)/2;q(f,a,x-.35,z0,t,0,col,'metal_panel');q(f,x+.35,c,z0,t,0,col,'metal_panel');q(f,x-.35,x+.35,z0,z+.7,0,col,'metal_panel');q(f,x-.35,x+.35,z+3.2,t,0,col,'metal_panel')
                    f.poly([(x-.35,.14,z+.7),(x+.35,.14,z+.7),(x+.35,.14,z+3.2),(x-.35,.14,z+3.2)],'glass',GL[(i+j)%4])
                    for e,p in ((x-.35,1),(x+.35,-1)):
                        r=[(e,0,z+.7),(e,.14,z+.7),(e,.14,z+3.2),(e,0,z+3.2)];f.poly(r if p>0 else r[::-1],'metal',BRZ)
                    f.poly([(x-.35,0,z+.7),(x+.35,0,z+.7),(x+.35,.14,z+.7),(x-.35,.14,z+.7)],'metal',BRZ)
            if i:bx(f,a-.03,a+.03,0,.06,.14,ZT-.1,COPD,'metal','bdu')
    face(m,WS,IARC[0],lambda f,L:path(f,L,0));face(m,IARC[-1],SE,lambda f,L:path(f,L,2))
    # ---- court wall: glass between slim copper blades
    dk=(int(NI*.22),int(NI*.5),int(NI*.8))
    for i in range(0,NI,step):
        a,b=IARC[i],IARC[min(i+step,NI)]
        def court(f,L):
            glass(f,L,1,lod,seed=i+1)
            if lod:q(f,0,.35,ZB,ZT-.1,.05,COP[1],'metal_panel');return
            bx(f,-.05,.05,0,.3,.14,ZT-.1,COP[i%4],'metal_panel','bdu')
            if i in dk:
                q(f,.12,L-.12,.02,2.6,.03,BRZ,'metal');q(f,.2,L/2-.03,.12,2.4,.045,GL[3],'glass');q(f,L/2+.03,L-.2,.12,2.4,.045,GL[3],'glass')
                bx(f,0,L,0,1.0,2.85,2.97,COPD,'metal_panel','b')
        face(m,a,b,court)
    # ---- parapet and roof
    inn=F.buffer(-.4,join_style=2);flat(m,inn,ZR,'roof_membrane','#d6d5ce')
    ex=F.buffer(.5 if not lod else .3,join_style=2);ring_=[(FOOT[i],FOOT[(i+1)%n]) for i in range(n)]
    O_=off(FOOT,.5);I_=off(FOOT,-.4)
    for i in range(n):
        j=(i+1)%n;m.poly([(*O_[i],ZT),(*O_[j],ZT),(*I_[j],ZT),(*I_[i],ZT)],'metal_panel',COPD);m.poly([(*O_[i],ZT-.42),(*O_[j],ZT-.42),(*O_[j],ZT),(*O_[i],ZT)],'metal_panel',COPD)
        if not lod:m.poly([(*FOOT[i],ZT-.42),(*FOOT[j],ZT-.42),(*O_[j],ZT-.42),(*O_[i],ZT-.42)][::-1] if 0 else [(*O_[j],ZT-.42),(*O_[i],ZT-.42),(*FOOT[i],ZT-.42),(*FOOT[j],ZT-.42)],'metal_panel',COPD)
        m.poly([(*I_[j],ZR),(*I_[i],ZR),(*I_[i],ZT),(*I_[j],ZT)][::-1] if 0 else [(*I_[j],ZR),(*I_[i],ZR),(*I_[i],ZT),(*I_[j],ZT)],'metal_panel','#8d8a82')
    # ---- the two bridges
    for g,cop in zip(bridge_polys(),(True,False)):
        P_=list(g.exterior.coords)[:-1];z0,z1=(3.95,12.45) if cop else (4.0,11.9);mid=g.buffer(-.02)
        m.poly([(*p,z1) for p in P_],'roof_membrane','#d6d5ce');m.poly([(*p,z0) for p in P_[::-1]],'metal_panel',COP[1] if cop else '#b9b4a8')
        for i in range(len(P_)):
            a,b=P_[i],P_[(i+1)%len(P_)];L=math.dist(a,b);mx=((a[0]+b[0])/2,(a[1]+b[1])/2)
            if min(OLD.distance(Point(mx)),F.distance(Point(mx)))<.1:continue   # touches a building
            def span(f,L):
                if cop:
                    q(f,0,L,z0,z1,0,COPD,'metal_panel');k=max(1,round(L/.86))
                    for i in range(k):
                        x=L*(i+.5)/k;w=.61
                        if lod:q(f,x-w/2,x+w/2,z0,z1+.35,.1,COP[i%4],'metal_panel')
                        else:bx(f,x-w/2,x+w/2,0,.22,z0-.12,z1+.35,COP[(i*3)%4],'metal_panel','b')
                    if not lod:bx(f,0,L,-.3,.0,z1,z1+.3,COPD,'metal_panel','df')
                else:
                    q(f,0,L,z0,z1,0,GL[2],'glass')
                    for z in (4.0,7.75,z1-.25):bx(f,.03,L-.03,0,.06,z,z+.25,BRZ,'metal','b')
                    k=max(1,round(L/1.2))
                    if not lod:[bx(f,min(max(0,L*i/k-.04),L-.08),min(max(0,L*i/k-.04),L-.08)+.08,0,.1,z0,z1,BRZ,'metal','bdu') for i in range(k+1)]
            face(m,a,b,span)
    # ---- court: paved ring, paths, round bench walls
    old=OLD.buffer(.05,join_style=2);cen=Point(C)
    disc=cen.buffer(RI-.35,quad_segs=8 if not lod else 3);bed=cen.buffer(RI-3.1,quad_segs=8 if not lod else 3)
    cross=S.unary_union([LineString([pol(math.radians(a),RI-1),C]).buffer(1.1,cap_style=2) for a in (15,135,255)]).union(cen.buffer(3.0,quad_segs=6))
    pave=disc.difference(bed.difference(cross)).difference(old)
    for g in parts(pave):
        for k in halves(g):flat(m,k,.05,'concrete',STO)
        if not lod:                                             # solid edge of the paving
            o=S.geometry.polygon.orient(g)
            for r in (o.exterior,*o.interiors):
                P=list(r.coords)
                for a,b in zip(P,P[1:]):m.poly([(*a,-.4),(*b,-.4),(*b,.05),(*a,.05)],'concrete',shade(STO,.85))
    if lod:return
    def bench(r,t0,t1,k=7):
        A_=[math.radians(t0+(t1-t0)*i/k) for i in range(k+1)]
        for a,b in zip(A_,A_[1:]):
            o0,o1,i0,i1=pol(a,r+.25),pol(b,r+.25),pol(a,r-.25),pol(b,r-.25)
            m.poly([(*i0,.5),(*o0,.5),(*o1,.5),(*i1,.5)],'stone',STO);m.poly([(*o0,-.3),(*o1,-.3),(*o1,.5),(*o0,.5)],'stone',shade(STO,.93));m.poly([(*i1,-.3),(*i0,-.3),(*i0,.5),(*i1,.5)],'stone',shade(STO,.93))
        for a,s in ((A_[0],1),(A_[-1],-1)):
            e=[(*pol(a,r-.25),-.3),(*pol(a,r+.25),-.3),(*pol(a,r+.25),.5),(*pol(a,r-.25),.5)];m.poly(e if s>0 else e[::-1],'stone',shade(STO,.93))
    for r,t0,t1 in ((8.6,30,60),(8.6,85,118),(8.6,150,185),(8.6,275,310),(8.6,325,358),(5.4,40,105),(5.4,280,350)):bench(r,t0,t1)
    for t in (72,200,318):
        p=pol(math.radians(t),7.2);m.tube((*p,-.3),(*p,3.4),.05,n=6,slot='metal',color=DK,caps=False);m.tube((*p,3.4),(*p,3.65),.16,.12,n=8,slot='lit_glass',color='#eadfb4')
    # ---- roof: units behind a screen, skylight over the learning commons, vents
    at=lambda a,r:pol(math.radians(a),r)
    for a in (62,8,-30):
        x,y=at(a,22.7);k=Mesh();rtu(k,0,0,0,5.0,2.3,1.7,0);m.add(k,at=(x,y,ZR),yaw=math.radians(a+90))
        s=Mesh()
        for (x0,x1,y0,y1) in ((-3.4,3.4,-2.05,-1.95),(-3.4,3.4,1.95,2.05),(-3.45,-3.35,-1.95,1.95),(3.35,3.45,-1.95,1.95)):s.box(x0,x1,y0,y1,.25,2.05,'metal_panel','#a9a69d','')
        for px in (-3.4,0,3.4):
            for py in (-2,2):s.box(px-.03,px+.03,py-.03,py+.03,0,.25,'metal',DK,'du')
        m.add(s,at=(x,y,ZR),yaw=math.radians(a+90))
    e=((WE[0]-WS[0]),(WE[1]-WS[1]));yw=math.atan2(e[1],e[0]);k=Mesh()
    for i in range(3):
        k.box(-1.5+i*3.4,1.0+i*3.4,-1.8,1.8,0,.45,'metal','#8d8a82','d');k.box(-1.4+i*3.4,.9+i*3.4,-1.7,1.7,.45,.6,'glass',GL[3],'d')
    m.add(k,at=(-15.5,66.0,ZR),yaw=yw)
    for a,r in ((95,20),(80,26),(40,19),(25,27),(-10,18.5),(-48,24)):vent(m,*at(a,r),ZR,.16,.7)
    x,y=at(110,21);hatch(m,x,y,ZR)

def off(P,d):
    """Closed polygon moved out by d, corner by corner (same number of points)."""
    n=len(P);o=[]
    for i in range(n):
        a,b,c=P[i-1],P[i],P[(i+1)%n];u=(b[0]-a[0],b[1]-a[1]);v=(c[0]-b[0],c[1]-b[1]);lu,lv=math.hypot(*u),math.hypot(*v);p=(u[1]/lu,-u[0]/lu);w=(v[1]/lv,-v[0]/lv);k=d/max(.35,1+p[0]*w[0]+p[1]*w[1]);o.append((b[0]+(p[0]+w[0])*k,b[1]+(p[1]+w[1])*k))
    return o
def halves(g):
    """Pieces without holes."""
    if not g.interiors:return [g]
    x0,y0,x1,y1=g.bounds;c=g.interiors[0].centroid.x;return [h for b in ((x0-1,c),(c,x1+1)) for p in parts(g.intersection(box(b[0],y0-1,b[1],y1+1))) for h in halves(p)]

def main():
    global OLD
    from kit import G as ROOT
    from mesh import save,load
    import check,numpy as np
    R={r['id']:r for r in json.load(open(ROOT+'/records/buildings.json'))};o=R[ORIGIN_OF]['origin']
    ring=lambda r:Pg([(x+r['origin'][0]-o[0],y-r['origin'][1]+o[1]) for x,y in r['ring']])
    OLD=ring(R[ORIGIN_OF]);out=[]
    for lod in (0,1):m=Mesh(lod);draw(m,lod);out.append(m)
    f=f'{ROOT}/out/landmarks/{FILE}.npz';save(f,out,dict(name=FILE,kind='landmark',style=NAME,ground=0,id=FILE,origin=o,scheme=0,pieces=[],seat=-.85,ring=[[round(a,3) for a in p] for p in FOOT]))
    me,bad,warn,T=check.check(f);P=load(f)[1][0]['pos'];lo,hi=P.min(0),P.max(0)
    if T[0]>24000:bad.append('too many near triangles')
    if T[1]>2000:bad.append('too many far triangles')
    F=Pg(FOOT);B=bridge_polys();skin=Pg(off(FOOT,.5))
    print('ok  ' if not bad else 'FAIL',FILE,'triangles',T,*bad,*['| note: '+w for w in warn]);print('size',(hi-lo).round(2),'from',lo.round(2),'to',hi.round(2),'| outline valid',F.is_valid,'area',round(F.area),'m2 | bridges',[round(b.area,1) for b in B],'| three floors',round(3*F.area+2*sum(b.area for b in B)),'m2')
    # every triangle, seen from above, against every record outline near it
    t=P.reshape(-1,3,3)
    for i,r in R.items():
        if math.dist(r['origin'],o)>150 :continue
        q_=ring(r);hub=F.intersection(q_).area;sk=skin.intersection(q_).area;br=sum(b.intersection(q_).area for b in B);inside=[k for k in t if S.contains_xy(q_.buffer(-.02),*k.mean(0)[:2])]
        print(i,r.get('name'),'| outline overlap',round(hub,3),'m2 | with fins',round(sk,3),'| bridges',round(br,3),'| gap',round(skin.distance(q_),2),'m | triangle centres inside',len(inside))
    return bool(bad)
if __name__=='__main__':sys.exit(main())
