"""Long barn off South Maple Street, Hadley (ma-113322_900588): 70 m under a double-pitched roof, with a cross wing.

READ (text only): the record says mixed use, mostly farming; the newer map shows the same outline. Nothing else was found, and no farm name is used.
MEASURED (2015 public laser scan): the long roof, ridge 11.1 m, upper slopes .62 and .59, lower slopes 1.69 and 1.64 with breaks at 9.2 and 9.3 m, eaves 5.0 and 4.0 m;
 three small gables on each side, 8.6 to 8.8 m, 23 m apart; four ventilators on the ridge, 12.9 m, 17.5 m apart; the cross wing, 5.6 m, and the lower link to it, 4.5 m;
 the small lean-to on the west, 2.6 to 2.9 m.
MEASURED (record): the outline.
INFERRED: cattle or horses below and hay above; the wing is the milk house or stable office.
INVENTED: board walls, colours, small-paned windows, sliding doors, hay doors with their beams, metal roof, a blockwork base, lamps, spouts, a rail fence. No sign.
SEAT: the model keeps the heights of the scan; the game ground is .35 m lower.
"""
import os,sys
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_gateways import *

NAME='cloud_gateways_maple_barn';IDS=['ma-113322_900588'];A=-5.0;SEAT={'ma-113322_900588':-.35}
WHT='#e2ddcf';GRN='#3f5a4a';TR='#f0ece1';RF='#6b7a72';FND='#a39e93';RAW='#8d7f6b'
DV=(-22.45,.45,22.75);CV=(-26.0,-8.9,9.1,26.2)

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=ground(IDS[0],R,-.35);H=dict(slot='roof_seam',color=RF,trim=TR,thick=.16)
    gam=[(1.687,0,17.16),(.624,0,12.13),(-.591,0,10.13),(-1.637,0,11.56)];long=Body((-7.5,4.72,-35.55,35.45),gam,**H)
    Z=[];dm=[]
    for i,v in enumerate(DV):
        for k,(u0,u1,w0,w1) in enumerate(((-6.75,-3.4,-6.45,-3.7),(.4,3.95,.7,3.65))):
            d=Body((u0,u1,v-1.55,v+1.55),[(0,.6,8.75-.6*v),(0,-.6,8.75+.6*v)],**H);Z.append((f'd{"we"[k]}{i}',(w0,w1,v-1.25,v+1.25),0,dict(bodies=[d])));dm.append(d)
    wing=Body((7.35,17.2,-4.6,4.8),[(0,-.729,6.7),(0,.69,6.06),(0,-.2,5.78),(0,.2,5.58)],**H);link=Body((4.0,7.35,-1.9,4.75),[(0,-.568,5.01),(0,.75,3.75)],**H)
    Z+=[('long',(-7.24,4.51,-35.25,35.12),0,dict(bodies=[long])),('wing',(7.28,16.88,-4.27,4.43),0,dict(bodies=[wing])),('link',(4.51,7.28,-1.52,4.43),0,dict(bodies=[link]))]
    Z=tile(R,Z,('eave',0,dict(open=True,bodies=[long,wing,link])))
    sash=lambda x,z=1.3,w=1.1,h=1.05,**k:W(x,w,z,z+h,**{**dict(bars=(2,1),frame=TR,case=GRN,sill=False,head=None,depth=.1),**k})
    SV=np.arange(-33.4,34.5,3.35)
    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);n=z['name'];nn=nb['name'] if nb else None;o=[];lo=min(p0[1],p1[1]) if s in 'EW' else min(p0[0],p1[0]);hi=lo+L;bd=[];ha=[];out=nn in(None,'eave')
        if n[0]=='d':o=[sash(L/2,7.05,1.0,.85)] if s==('W' if n[1]=='w' else 'E') else []
        elif n=='long' and s in 'EW' and L>3:
            D=[-19.5,16.2] if s=='W' else [-26.7,17.6];bd=[(X(v),3.4,3.1) for v in D if lo+2<v<hi-2]
            for i,v in enumerate(SV):
                if lo+.8<v<hi-.8 and not(s=='W' and -3.3<v<2.3):
                    o.append(sash(X(v)))
                    if s=='W' and i%4==2:ha.append((X(v),1.1,3.35,1.1))
        elif n=='long' and s in 'NS' and L>9:
            um=-1.4;bd=[(X(um),3.8,3.3)];o=[sash(X(u)) for u in (-5.6,2.9)]+[sash(X(u),4.9) for u in (-4.5,1.7)]+[sash(X(um),8.6,1.0,1.0)];ha=[(X(um),1.9,4.9,2.1)]
        elif n=='wing':
            if s=='E':bd=[(X(.4),2.6,2.5)];o=[sash(X(v)) for v in (-3.0,3.3)]+[sash(X(.4),3.7,.9,.9)]
            elif s=='S':o=[sash(X(u)) for u in (8.9,13.2,15.5)]+[door(X(11.2),.42,1.1,2.1,GRN,TR,True)]
            elif s=='N':o=[sash(X(u),1.35,1.1,.95) for u in (8.9,11.2,13.5,15.7)]
            elif s=='W' and out and L>1.6:o=[sash(L/2)]
        elif n=='link' and L>1.5:o=[door(L/2,.42,1.1,2.1,GRN,TR,True)] if s=='S' else [sash(L/2,1.4,1.2,.9)]
        o=[w for w in o if w['x0']>.12 and w['x1']<L-.12 and not any(abs((w['x0']+w['x1'])/2-x)<(w['x1']-w['x0'])/2+bw/2+.15 and w['z0']<bh+.7 for x,bw,bh in bd)]
        def dress(f,L,o):
            if lod:return
            for x,w,h in bd:z0=max(f.g(x)+.05,.1);barn_door(f,x,w,z0,h,GRN,TR,track=w*.42);lamp(f,x,z0+h+.45)
            for x,w,z0,h in ha:
                barn_door(f,x,w,z0,h,GRN,TR)
                if s in 'NS':bx(f,x-.08,x+.08,0,.8,z0+h+.3,z0+h+.48,RAW,'wood','b')
            if n=='long' and s in 'EW' and L>8:
                for v in np.arange(-35,36,17.45):
                    if lo+.2<v<hi-.2 or abs(v)==35 and lo<v<hi:spout(f,min(max(X(v),.3),L-.3),4.45 if s=='W' else 3.75,TR)
                for w in o[1::5]:hood(f,w['x1']+.6,2.75)
            if n=='wing' and s=='S':lamp(f,X(11.2)+.85,2.4);meter(f,X(16.4),n=1)
            if n=='wing' and s=='N':condenser(f,X(12.3))
            if n in('wing','link') and L>1.2:
                t=min(at(f.top,.1),at(f.top,L-.1,False));lw=at(f.low,L/2)
                if t>2.6 and lw<2 and s in 'NS':band(f,o,t-.24,t-.06,TR,.04,'wood')
        return dict(color=WHT,slot='board_batten' if n[0]!='d' else 'clapboard',ops=o,base=(.95,'block',FND) if out else None,extra=dress)
    B=stand(m,Z,lod,-1.2,look,cope=TR,g=g)
    for v in CV:cupola(m,-1.65,v,10.7,12.3,1.25,TR,RF,lod,.6)
    # ---- lean-to on the west
    u0,u1,v0,v1=-9.0,-7.24,-2.35,1.4;zz=lambda u:.28*u+5.06
    for p,q_,h0,h1 in (((u0,v1),(u0,v0),zz(u0),zz(u0)),((u0,v0),(u1,v0),zz(u0),zz(u1)),((u1,v1),(u0,v1),zz(u1),zz(u0))):
        def side_(f,L,h0=h0,h1=h1):
            t=[[(0,h0-.1),(L,h1-.1)]];ops=[sash(L/2,1.2,1.4,1.0)] if L>3 else [door(L/2,.35,1.0,1.95,GRN,TR)] if h0<h1 else []
            f.g=lambda x,d=.3:g(-9.3,-2.6);upwall(f,[[(0,-1.2),(L,-1.2)]],t,WHT,ops,lod,'board_batten',(.95,'block',FND))
            if not lod and h0<h1:stoop(f,ops[0],rail=False)
            if not lod and not ops:gas(f,L/2)
        face(m,p,q_,side_)
    a,b_,c,d=(u0-.25,v0-.2),(u1,v0-.2),(u1,v1+.2),(u0-.25,v1+.2);T=[(*p,zz(p[0])) for p in (a,b_,c,d)];U=[(x,y,z-.14) for x,y,z in T]
    m.poly(T,'roof_seam',RF);m.poly(U[::-1],'wood',shade(TR,.9))
    for i,j in ((0,1),(2,3),(3,0)):m.poly([U[i],U[j],T[j],T[i]],'wood',TR)
    if lod:return
    # ---- rail fence of a small yard south of the wing
    P=[(4.75+k*2.5,-13.6) for k in range(5)]+[(14.75,-13.6+k*2.45) for k in range(1,4)]
    for i,(u,v) in enumerate(P):
        z=min(g(u,v),.6);m.box(u-.07,u+.07,v-.07,v+.07,z-.5,z+1.3,'wood',RAW,'d')
        if i:
            (x,y)=P[i-1];face(m,(x,y),(u,v),lambda f,L:[bx(f,.07,L-.07,-.03,.03,z+h,z+h+.13,'#998a73','wood','') for h in (.35,.75,1.12)])
draw.angle=A
build=turned(draw)
