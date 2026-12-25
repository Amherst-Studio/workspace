"""Wilder Hall, UMass Amherst, toa-10757.

READ (text only, campus history pages and the student paper): built 1905 or 1906, architect Walter R. B. Willcox of Burlington, Vermont, for
 the teaching of landscape gardening; Prairie, Mission Revival and Arts and Crafts in manner; cinnamon-coloured brick framed in terracotta;
 roof tile for its repair had to be sought as far as Indonesia. Still standing and listed under this name.
MEASURED (2015 public laser scan): the hip roof (ridge 12.2 m, eaves 8.5 m, slope .416) with eaves 1.3 m deep; the parapet gable in the middle
 of both long sides with its curved outline (shoulders 10.1 m, top 11.45 m) and the low gable roofs behind (10.95 m); the low hipped
 dormer at each end (ridge 11.1 m, eaves 9.74 m); four chimneys (13.5 m); the ground: 1.2 m below zero on the west side, 2.2 m above it at
 the middle of the east side.
INFERRED: walls 1.3 m inside the eaves (the outline in the record is about 1.5 m too large on every side, so the scan is used); a clay tile
 roof, from the hunt for tile; two floors over a cellar that is open to the west; the main door in the east gable, where the ground
 rises to the first floor, and a cellar door in the west gable.
INVENTED: window sizes, places and bars, the arches, terracotta frames and bands in detail, the entrance steps, rafter ends, lamps, downspouts,
 chimney caps, colours in detail. No photograph was seen.
SEAT: the model keeps the heights of the scan; the ground file agrees with it (.03 m), so the seat is -.03.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_2 import *

NAME='cloud_umass_2_wilder';IDS=['toa-10757'];A=1.55;SEAT={'toa-10757':-.03}
G={0:[-1.22,-1.23,-1.31,-1.3,-1.24,-1.16],1:[-1.16,-0.62,0.01,0.81,1.1],2:[1.1,1.32,1.73,1.85,1.39,1.25],3:[1.25,0.67,0.07,-0.64,-1.22]}
BRICK='#a0683f';BRICK2='#8a5735';TERRA='#c38a5f';TERRA2='#ad744c';TILE='#9c5236';TILE2='#8a472f';FR='#4f5a48';GL=('#2f3f47','#374a53','#2a3840');LEAF='#4d3826';WOOD='#5b4a38'
EU,VS,VN,ZE=8.95,-12.4,12.55,8.5;K=.4156;ZR=ZE+K*EU;RS,RN=VS+EU,VN-EU
WU,WS,WN=7.6,-11.2,11.25;GF=7.75;GB=7.3;GV=3.95;ZT=8.24
PROF=[(-GV,10.1),(-2.95,10.13),(-2.35,10.36),(-1.85,10.78),(-1.2,10.93),(-.6,11.14),(0,11.45),(.6,11.14),(1.2,10.93),(1.85,10.78),(2.35,10.36),(2.95,10.13),(GV,10.1)]
OPS=lambda x,w,z0,z1,k=0,n=1,**o:W(x,w,z0,z1,bars=(n,1),head=None,sill=False,frame=FR,glass=GL[k%3],**o)

def low(x,w,k,n,zg):
    "Cellar window: as tall as the ground in front of it allows."
    z0=max(.1,zg+.25);return [OPS(x,w,z0,1.9,k,n)] if z0<1.45 else []

def draw(m,b,lod,pieces):
    ring=[(-WU,WS),(WU,WS),(WU,WN),(-WU,WN)];g_=slope(uv(b['ring'],A),G,-.03);g=lambda u,v:max(g_(u,v),2.2-max(0,abs(v)-4.4)*.35) if u>6 else g_(u,v)
    ew=lambda s:(lambda x,y:ZE+K*(EU-s*x));n_=lambda x,y:ZE+K*(VN-y);s_=lambda x,y:ZE+K*(y-VS)
    # ---- main roof; the long sides stop at the parapet gables
    for s in (1,-1):
        P=[(s*EU,VS),(s*EU,-GV),(s*(GF-.2),-GV),(s*(GF-.2),GV),(s*EU,GV),(s*EU,VN),(0,RN),(0,RS)];P=P if s>0 else P[::-1];zf=ew(s)
        m.poly([(*p,zf(*p)) for p in P],'roof_slate',TILE)
        if not lod:tileribs(m,P,zf,'u',TILE2)
    m.poly([(EU,VN,ZE),(-EU,VN,ZE),(0,RN,ZR)],'roof_slate',TILE);m.poly([(-EU,VS,ZE),(EU,VS,ZE),(0,RS,ZR)],'roof_slate',TILE)
    if not lod:
        tileribs(m,[(EU,VN),(-EU,VN),(0,RN)],n_,'v',TILE2);tileribs(m,[(-EU,VS),(EU,VS),(0,RS)],s_,'v',TILE2)
        for a,c in (((0,RS,ZR),(0,RN,ZR)),((0,RN,ZR),(EU,VN,ZE)),((0,RN,ZR),(-EU,VN,ZE)),((0,RS,ZR),(EU,VS,ZE)),((0,RS,ZR),(-EU,VS,ZE))):caps(m,(a[0],a[1],a[2]+.03),(c[0],c[1],c[2]+.03),TILE2)
    # eaves: edge board, soffit, rafter ends
    E_=[(-EU,VS),(EU,VS),(EU,-GV),(EU,GV),(EU,VN),(-EU,VN),(-EU,GV),(-EU,-GV)]
    for i in range(8):
        if i in (2,6):continue
        a,c=E_[i],E_[(i+1)%8]
        def fn(f,L):
            bx(f,0,L,-.05,0,ZE-.22,ZE,WOOD,'wood','bulr')
            if not lod:bx(f,.14,L-.14,0,.13,ZE-.17,ZE-.03,'#6f6a5c','metal','b')
        face(m,a,c,fn)
    for x0,x1,y0,y1 in ((-EU,EU,VS,WS),(-EU,EU,WN,VN),(-EU,-WU,WS,-GV),(-EU,-WU,GV,WN),(WU,EU,WS,-GV),(WU,EU,GV,WN)):m.poly([(x0,y1,ZT),(x1,y1,ZT),(x1,y0,ZT),(x0,y0,ZT)],'wood','#c9b48f')
    for s in (1,-1):
        for v in (-GV,GV):                                     # end of the eave box beside the gable
            P=[(s*EU,v,ZT),(s*WU,v,ZT),(s*WU,v,ew(s)(s*WU,0)),(s*EU,v,ZE)];o=(v>0)==(s>0);m.poly(P if o else P[::-1],'wood',WOOD)
    if not lod:
        for a,c in ((ring[0],ring[1]),(ring[1],(WU,-GV)),((WU,GV),ring[2]),(ring[2],ring[3]),(ring[3],(-WU,GV)),((-WU,-GV),ring[0])):
            face(m,a,c,lambda f,L:[bx(f,x-.055,x+.055,0,1.22,ZT-.17,ZT,WOOD,'wood','bu') for x in bays(L,max(1,round(L/.78)))])
    # ---- walls
    def frame(f,o):
        for w in o:
            if w.get('arch') or w['z1']-w['z0']<.6:continue
            casing(f,w,TERRA,.15,.07,'stone',not w.get('door'))
    def plain(p0,p1,ops,extra=None):
        def fn(f,L):
            wall(f,L,-1.9,ZT,BRICK,ops,lod)
            if lod:return
            belt(f,L,ops,5.72,5.9,.09,TERRA,'stone');belt(f,L,ops,2.3,2.5,.09,TERRA,'stone');belt(f,L,ops,8.0,8.14,.06,TERRA2,'stone')
            frame(f,ops);extra and extra(f,L)
        face(m,p0,p1,fn)
    def bay(o,x,w,k,p0,p1,lowk=1):
        n=2 if w>1.6 else 1
        o+=[OPS(x,w,6.05,7.75,k,n),OPS(x,w,3.1,5.35,k+1,n)]+low(x,w*.86,k+2,n,along(g,p0,p1)(x))
    for s in (1,-1):
        for a,c in (((s*WU,-s*-WS if s<0 else WS),(s*WU,-GV)),((s*WU,GV),(s*WU,WN))) if s>0 else (((-WU,WN),(-WU,GV)),((-WU,-GV),(-WU,WS))):
            L=math.dist(a,c);o=[]
            for k,x in enumerate((L*.27,L*.74)):bay(o,x,2.1,k+(s>0),a,c)
            ga=along(g,a,c);lead=a[1]<c[1] and a[1]<0 or a[1]>c[1] and a[1]>0
            x_=.35 if lead else L-.35
            plain(a,c,o,lambda f,L,x_=x_,ga=ga:spout(f,x_,max(ga(x_)-.1,-1.4),ZT-.2,'#6f6a5c'))
    for a,c,e in ((ring[0],ring[1],0),(ring[2],ring[3],1)):
        L=2*WU;o=[]
        for k,x in enumerate((1.75,5.55,L-5.55,L-1.75)):bay(o,x,2.1 if k in (1,2) else 1.35,k+e,a,c)
        plain(a,c,o,lambda f,L:[bx(f,L/2-.42,L/2+.42,0,.12,z0,z1,TERRA2,'stone','b') or bx(f,L/2-.3,L/2+.3,.12,.15,z0+.12,z1-.12,TERRA,'stone','b') for z0,z1 in ((3.5,4.9),(6.3,7.5))])
    # ---- the parapet gables
    for s in (1,-1):
        p0,p1=((s*GF,-s*GV),(s*GF,s*GV));L=2*GV;c=GV;east=s>0;ga=along(g,p0,p1)
        o=[W(c,1.7,8.45,9.95,arch=True,stonearch=False,head=None,bars=(2,1),frame=FR,glass=GL[0],sill=False)]
        o+=[OPS(c+t,.95 if t else 1.5,6.05,7.75,1,1 if t else 2) for t in (-1.55,0,1.55)]
        zd=2.36 if east else -1.0
        o.append(W(c,2.1,zd,zd+2.95,arch=True,door=True,head=None,depth=.75,frame=FR,leaf=LEAF))
        if east:o+=[OPS(c+t,.85,3.1,5.0,2) for t in (-2.65,2.65)]
        else:o+=[OPS(c+t,.95,3.1,5.35,2) for t in (-1.55,0,1.55)]+[OPS(c+t,.85,.1,1.75,2) for t in (-2.65,2.65)]
        def fn(f,L):
            wall(f,L,-1.9,10.1,BRICK,o,lod);f.poly([(0,0,10.1),(L,0,10.1)]+[(c+x,0,z) for x,z in reversed(PROF[1:-1])],'brick',BRICK)
            d=GF-GB;f.poly([(L,d,8.9),(0,d,8.9),(0,d,10.1)]+[(c+x,d,z) for x,z in PROF[1:-1]]+[(L,d,10.1)],'brick',BRICK2)
            for x,q_ in ((0,1),(L,0)):
                for za,zb,dd in ((-1.9,8.25,GF-WU),(8.25,10.1,d)):
                    P=[(x,dd,za),(x,0,za),(x,0,zb),(x,dd,zb)];f.poly(P if q_ else P[::-1],'brick',BRICK)
            P=[(c+x,z) for x,z in PROF];P[0]=(P[0][0]-.1,P[0][1]);P[-1]=(P[-1][0]+.1,P[-1][1]);t=.16;y0,y1=-.12,d+.1           # coping
            for (x0,z0),(x1,z1) in zip(P,P[1:]):
                f.poly([(x0,y0,z0+t),(x1,y0,z1+t),(x1,y1,z1+t),(x0,y1,z0+t)],'stone',TERRA)
                f.poly([(x0,y0,z0),(x1,y0,z1),(x1,y0,z1+t),(x0,y0,z0+t)],'stone',TERRA);f.poly([(x1,y1,z1),(x0,y1,z0),(x0,y1,z0+t),(x1,y1,z1+t)],'stone',TERRA)
                if not lod:f.poly([(x1,y0,z1),(x0,y0,z0),(x0,y1,z0),(x1,y1,z1)],'stone',TERRA2)
            for x,q_ in ((P[0],0),(P[-1],1)):
                R_=[(x[0],y0,x[1]),(x[0],y1,x[1]),(x[0],y1,x[1]+t),(x[0],y0,x[1]+t)];f.poly(R_ if q_ else R_[::-1],'stone',TERRA)
            if lod:return
            belt(f,L,o,5.72,5.9,.09,TERRA,'stone');belt(f,L,o,8.0,8.18,.09,TERRA,'stone');frame(f,o)
            if not east:belt(f,L,o,2.3,2.5,.09,TERRA,'stone')
            for x in (.32,L-.32):bx(f,x-.32,x+.32,0,.08,8.18,9.9,BRICK2,'brick','b') if 0 else None
            for w,gr in ((o[0],.2),(next(w for w in o if w.get('door')),.3)):        # terracotta ring over the round arches
                a0,a1=arc(w,12,.02),arc(w,12,gr)
                for p,q2,r2,t2 in zip(a0,a0[1:],a1[1:],a1):f.poly([(t2[0],-.075,t2[1]),(p[0],-.075,p[1]),(q2[0],-.075,q2[1]),(r2[0],-.075,r2[1])],'stone',TERRA)
            for w in o:                                          # terracotta keystones
                if w.get('arch'):x=(w['x0']+w['x1'])/2;bx(f,x-.19,x+.19,0,.13,w['z1']-.1,w['z1']+.42,TERRA,'stone','b')
            zg=ga(c)
            if east:
                landing(f,c,3.2,zd-.03,1.95,1.5,TERRA2);bx(f,c-1.6,c+1.6,0,1.5,.8,1.5,TERRA2,'concrete','bdu')
                for t in (-1,1):bx(f,c+t*1.8-.2,c+t*1.8+.2,0,2.1,.8,zd+.55,BRICK2,'brick','bd');bx(f,c+t*1.8-.26,c+t*1.8+.26,0,2.16,zd+.55,zd+.67,TERRA,'stone','b')
            else:landing(f,c,2.9,zd-.03,zg,1.0,TERRA2)
            for t in (-1,1):lamp(f,c+t*1.62,zd+1.75)
        face(m,p0,p1,fn)
        # low gable roof behind the parapet, running into the main roof
        zr=10.95;kv=.47;um=s*(EU-(zr-ZE)/K);vf=(zr-ew(s)(s*GB,0))/kv
        for e in (1,-1):
            P=[(s*GB,0,zr),(um,0,zr),(s*GB,e*vf,zr-kv*vf)];N=(P[1][0]-P[0][0])*(P[2][1]-P[0][1])-(P[1][1]-P[0][1])*(P[2][0]-P[0][0]);m.poly(P if N>0 else P[::-1],'roof_slate',TILE)
            if not lod:tileribs(m,[p[:2] for p in P],lambda x,y,e=e:zr-kv*abs(y),'v',TILE2)
        if not lod:caps(m,(s*GB,0,zr+.02),(um,0,zr+.02),TILE2)
    # ---- low hipped dormers at both ends
    DZ,DU,DV,DR=9.74,3.35,11.95,11.1;kd=(DR-DZ)/DU
    for s,zf in ((1,n_),(-1,s_)):
        V_=VN if s>0 else -VS;back=lambda z:s*(V_-(z-ZE)/K);kv=.42;tip=s*(DV-(DR-DZ)/kv)
        def tri(P,ax,fz):
            N=sum(P[i][0]*P[(i+1)%len(P)][1]-P[(i+1)%len(P)][0]*P[i][1] for i in range(len(P)));Q=P if N>0 else P[::-1];m.poly([(*p,fz(*p)) for p in Q],'roof_slate',TILE)
            if not lod:tileribs(m,Q,fz,ax,TILE2)
        for e in (1,-1):tri([(e*DU,s*DV),(e*DU,back(DZ)),(0,back(DR)),(0,tip)],'u',lambda x,y:DR-kd*abs(x))
        tri([(-DU,s*DV),(DU,s*DV),(0,tip)],'v',lambda x,y:DZ+kv*(DV-s*y))
        a,c=((DU,s*DV),(-DU,s*DV)) if s>0 else ((-DU,s*DV),(DU,s*DV));face(m,a,c,lambda f,L:bx(f,0,L,-.05,0,DZ-.16,DZ,WOOD,'wood','bulr'))
        if not lod:
            caps(m,(0,tip,DR+.02),(0,back(DR),DR+.02),TILE2)
            for e in (1,-1):caps(m,(0,tip,DR+.02),(e*DU,s*DV,DZ+.02),TILE2,.1)
        w=DU-.55;v=s*(DV-.6);z0=zf(0,v)-.05                       # front with a row of low windows
        for e in (1,-1):
            a,c=(e*DU,s*DV),(e*DU,back(DZ));a,c=(a,c) if (e>0)==(s>0) else (c,a);a,c=(c,a) if s>0 and e>0 or s<0 and e<0 else (a,c)
            P=[(e*w,v,z0),(e*w,back(DZ),DZ-.1),(e*w,v,DZ-.1)];sg=(e>0)!=(s>0);m.poly(P[::-1] if not sg else P,'wood',WOOD)
            P=[(e*DU,s*DV,DZ-.16),(e*DU,back(DZ-.16),DZ-.16),(e*DU,back(DZ),DZ),(e*DU,s*DV,DZ)];m.poly(P if (e>0)==(s<0) else P[::-1],'wood',WOOD)
        X0,X1=sorted((back(DZ-.16),s*DV));m.poly([(-DU,X1,DZ-.16),(DU,X1,DZ-.16),(DU,X0,DZ-.16),(-DU,X0,DZ-.16)],'wood','#c9b48f') if not lod else None
        a,c=((w,v),(-w,v)) if s>0 else ((-w,v),(w,v))
        def front(f,L):
            q(f,0,L,z0,DZ-.16,0,WOOD,'wood')
            for k,x in enumerate(bays(L,6,.15)):q(f,x-.36,x+.36,z0+.1,DZ-.24,.05,GL[k%3],'glass');lod or q(f,x-.015,x+.015,z0+.1,DZ-.24,.075,FR,'wood')
        face(m,a,c,front)
    # ---- chimneys
    for u0,u1,v0,v1 in ((-5.55,-3.35,3.45,4.95),(1.95,3.4,3.15,4.95),(-5.45,-3.35,-4.75,-3.4),(2.2,3.4,-4.75,-2.95)):
        m.box(u0,u1,v0,v1,9.6,13.2,'brick',BRICK2,'du' if not lod else 'd')
        m.box(u0-.12,u1+.12,v0-.12,v1+.12,13.2,13.5,'stone',TERRA,'')
        if not lod:
            m.box(u0-.06,u1+.06,v0-.06,v1+.06,12.75,12.88,'stone',TERRA2,'')
            for t in (.25,.75):x,y=(u0+(u1-u0)*t,(v0+v1)/2) if u1-u0>v1-v0 else ((u0+u1)/2,v0+(v1-v0)*t);m.tube((x,y,13.5),(x,y,13.72),.16,n=8,slot='brick',color='#a8674f')
draw.angle=A
build=turned(draw)
