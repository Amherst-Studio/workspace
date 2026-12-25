"""Lewis House, UMass Amherst, toa-3550: a residence hall of the Northeast group.

READ (text only, campus building history): built 1940, architect Louis Warren Ross; brick, neo-Georgian; slate gambrel roof with a pediment in the
 middle of both long sides; 19 bays by 3; hip-roofed attic dormers; pairs of brick chimneys inside both ends; a wooden cupola of three
 stages, louvred at the top, with a lead-coloured metal dome; 3 1/2 storeys, 4 1/2 in the north wing, where the basement stands free. A
 contractor's page tells of new roof shingles and windows since; the shape is unchanged.
MEASURED (2015 public laser scan): ridge 15.4 m, break 14.6 m, eaves 10.85 m; both pediment roofs (ridge 14.75 m, 13.7 m wide); 13 dormers on
 the west side and 10 on the east with their places; four end chimneys (17.42 m) and two small ones (17.35 m); the cupola's stages (17.7, 19.5,
 22.4 m), dome 23.9 m and tip 24.9 m; both landings at 2.1 m; the ground, 1.7 m lower at the north wing.
INFERRED: walls .55 m inside the eaves; the storey heights from the landings and the eaves; doors at the recorded steps.
INVENTED: window sizes and bars, door surrounds, the round window in the pediments, trim, end windows, fire doors, dormer windows, the cupola's
 openings, rails, lamps, downspouts, colours. No photograph was seen.
SEAT: the model keeps the heights of the scan; the ground file (raised .37) reads .70 m lower, so the seat is -.33.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_2 import *

NAME='cloud_umass_2_lewis';IDS=['toa-3550'];A=25.33;SEAT={'toa-3550':-.33}
G={0:[-1.06,-0.15,-0.18],1:[-0.18,-0.15],2:[-0.15,-0.12,-0.13,-0.1,-0.12],3:[-0.12,-0.1,-0.06],4:[-0.06,0.02,0.01,0.01,-0.01],5:[-0.01,-0.02],6:[-0.02,0.04,-0.88],7:[-0.88,-0.86],8:[-0.86,-1.5,-1.53,-1.51,-1.46],9:[-1.46,-1.5,-1.65],10:[-1.65,-1.69,-1.72,-1.68,-1.11],11:[-1.11,-1.06]}
BRICK='#93523f';BRICK2='#7f4536';TRIM='#ebe7da';STN='#cdc6b5';SL='#5a5f66';SL2='#4a4f56';LEAD='#8d9698';GL=('#2f3f47','#374a53','#2a3840');LEAF='#2b3a46'
VS,VN=-27.2,27.5;UE,UK,ZE,ZK,ZR=6.58,3.2,10.85,14.6,15.4;KL,KU=(ZK-ZE)/(UE-UK),(ZR-ZK)/UK;WU=6.03;ZS=10.45
VC,PH,ZP=.1,6.85,14.75;KP=(ZP-ZE)/PH;PW={1:7.25,-1:7.8};PO=.52                       # middle pavilion
VW=[10.3,13.0,15.65,18.3,20.95,23.6,26.0];VX=[-9.8,-12.5,-15.1,-17.75,-20.45,-23.2,-25.7]
zroof=lambda d:ZE+KL*(UE-d) if d>UK else ZR-KU*d
back=lambda z:UE-(z-ZE)/KL if z<ZK else (ZR-z)/KU
sash=lambda x,w,z0,z1,k=0,**o:W(x,w,z0,z1,bars=(2,3) if w>.95 else (1,3),frame=TRIM,glass=GL[k%3],**{'head':'flat',**o})

def draw(m,b,lod,pieces):
    g=slope(uv(b['ring'],A),G,-.7);up=(0,0,1);V0,V1=VS-.12,VN+.12
    # ---- gambrel roof
    for s in (1,-1):
        for x0,z0,x1,z1 in ((UE,ZE,UK,ZK),(UK,ZK,0,ZR)):tow(m,[(s*x0,V0,z0),(s*x0,V1,z0),(s*x1,V1,z1),(s*x1,V0,z1)],up,'roof_slate',SL)
        for a,c in ((VS,VC-PH-.012),(VC+PH+.012,VN)):
            p,q_=((s*UE,a),(s*UE,c)) if s>0 else ((s*UE,c),(s*UE,a))
            face(m,p,q_,lambda f,L:(bx(f,0,L,-(UE-WU)+.012,0,ZS,ZE,TRIM,'wood','u'),None if lod else bx(f,.05,L-.05,0,.13,ZE-.17,ZE-.03,'#7c8784','metal','b')))
        if not lod:m.tube((s*UK,V0+.06,ZK+.01),(s*UK,V1-.06,ZK+.01),.05,n=5,slot='metal',color=LEAD)
        # pediment roof
        F=s*(PW[s]+PO);xm=UK;ym=(ZP-ZK)/KP
        for e in (1,-1):tow(m,[(F,VC,ZP),(F,VC+e*PH,ZE),(s*back(ZE),VC+e*PH,ZE),(s*UK,VC+e*ym,ZK),(s*back(ZP),VC,ZP)],up,'roof_slate',SL)
    if not lod:m.tube((0,V0+.06,ZR+.02),(0,V1-.06,ZR+.02),.07,n=6,slot='metal',color=LEAD)
    # ---- walls of the wings
    def wing(p0,p1,Vs,s,n):
        L=math.dist(p0,p1);ga=along(g,p0,p1);X=[abs(v-p0[1]) for v in Vs];o=[]
        for k,x in enumerate(X):o+=[sash(x,1.12,2.95,4.7,k),sash(x,1.12,5.85,7.55,k+1),sash(x,1.12,8.7,10.1,k+2)]
        baserow(o,X,ga,1.5,1.12,1.4 if n else .72,TRIM)
        def fn(f,L):
            wall(f,L,-2.0,ZS,BRICK,o,lod)
            if lod:return
            belt(f,L,o,1.95,2.12,.07,STN,'stone');belt(f,L,[],10.22,ZS,.1,TRIM,'wood')
            for x in bays(L,max(1,round(L/.6))):bx(f,x-.09,x+.09,.1,.3,ZS-.13,ZS-.005,TRIM,'wood','bu')
            x=1.35 if abs(p0[1])<10 else L-1.35;spout(f,x,ga(x)+.1,ZS-.1,'#7c8784')
        face(m,p0,p1,fn)
    a,c=VC-PH+.45,VC+PH-.45
    wing((WU,VS),(WU,a),VX,1,0);wing((WU,c),(WU,VN),VW,1,1);wing((-WU,VN),(-WU,c),VW,-1,1);wing((-WU,a),(-WU,VS),VX,-1,0)
    # ---- ends with the gambrel outline
    for s,p0,p1 in ((-1,(-WU,VS),(WU,VS)),(1,(WU,VN),(-WU,VN))):
        ga=along(g,p0,p1);L=2*WU;X=(2.0,WU,L-2.0);o=[]
        for k,x in enumerate(X):o+=[sash(x,1.12,2.95,4.7,k),sash(x,1.12,5.85,7.55,k+1),sash(x,1.12,8.7,10.1,k+2)]
        if s>0:zd=ga(WU)+.06;o.append(W(WU,1.15,zd,zd+2.25,door=True,head='flat',frame=TRIM,leaf=LEAF));baserow(o,(X[0],X[2]),ga,1.5,1.12,1.4,TRIM)
        else:baserow(o,X,ga,1.5,1.12,.72,TRIM)
        def fn(f,L):
            wall(f,L,-2.0,ZE,BRICK,o,lod);c_=WU;zw=zroof(WU)-.03;P=[(L,ZE),(L,zw),(c_+UK,ZK-.03),(c_,ZR-.03),(c_-UK,ZK-.03),(0,zw)]
            f.poly([(x,0,z) for x,z in [(0,ZE)]+P],'brick',BRICK)
            flatwin(f,c_,1.3,11.7,13.9,GL[0],TRIM,True,(2,3),lod)
            for e in (-1,1):flatwin(f,c_+e*3.0,.85,11.6,12.9,GL[1],TRIM,False,(1,3),lod)
            # white edge under the slates
            Q=[(c_-UE,ZE-.02),(c_-UK,ZK),(c_,ZR),(c_+UK,ZK),(c_+UE,ZE-.02)]
            for (x0,z0),(x1,z1) in zip(Q,Q[1:]):
                f.poly([(x0,-.12,z0-.28),(x1,-.12,z1-.28),(x1,-.12,z1),(x0,-.12,z0)],'wood',TRIM)
                if not lod:f.poly([(x1,-.12,z1-.28),(x0,-.12,z0-.28),(x0,0,z0-.28),(x1,0,z1-.28)],'wood',TRIM)
            if lod:return
            for e,x in ((-1,0),(1,L)):bx(f,min(x,x+e*(UE-WU)),max(x,x+e*(UE-WU)),0,.12,ZS,ZE-.3,TRIM,'wood','b')
            belt(f,L,o,1.95,2.12,.07,STN,'stone');belt(f,L,[],10.35,10.6,.1,STN,'stone')
            if s>0:lamp(f,WU+.95,zd+1.7);bx(f,WU-1.2,WU+1.2,0,1.0,zd+2.55,zd+2.68,TRIM,'wood','b')
        face(m,p0,p1,fn)
    # ---- middle pavilion
    for s in (1,-1):
        F=s*PW[s];h=PH-.4;p0,p1=((F,VC-h),(F,VC+h)) if s>0 else ((F,VC+h),(F,VC-h));L=2*h;ga=along(g,p0,p1);X=[h+t for t in (-5.0,-2.6,0,2.6,5.0)];o=[]
        for k,x in enumerate(X):
            mid=k==2;o+=[sash(x,1.12 if not mid else 1.3,5.85,7.55,k),sash(x,1.12,8.7,10.1,k+1)]
            if not mid:o.append(sash(x,1.12,2.95,4.7,k+2))
        baserow(o,(X[0],X[4]),ga,1.5,1.12,.75,TRIM);z=2.12;o.append(W(h,1.75,z,4.95,door=True,arch=True,head=None,frame=TRIM,leaf=LEAF,depth=.35))
        def fn(f,L):
            wall(f,L,-2.0,ZE,BRICK,o,lod);zt=lambda x:ZE+(h+.0-abs(x-h))*KP+(PH-h)*KP
            f.poly([(0,0,ZE),(L,0,ZE),(L,0,zt(L)-.03),(h,0,ZP-.03),(0,0,zt(0)-.03)],'brick',BRICK)
            for e in (-1,1):                                    # raking cornice
                a_,b_=(h+e*PH,ZE),(h,ZP);a_,b_=(a_,b_) if e<0 else (b_,a_)
                f.poly([(a_[0],-PO,a_[1]-.32),(b_[0],-PO,b_[1]-.32),(b_[0],-PO,b_[1]),(a_[0],-PO,a_[1])],'wood',TRIM);f.poly([(b_[0],-PO,b_[1]-.32),(a_[0],-PO,a_[1]-.32),(a_[0],0,a_[1]-.32),(b_[0],0,b_[1]-.32)],'wood',TRIM)
            bx(f,h-PH,h+PH,0,PO-.02,ZS,ZE-.02,TRIM,'wood','')
            zg=ga(h)
            if lod:bx(f,h-1.7,h+1.7,0,2.3,zg-.5,z,STN,'concrete','bd');bx(f,h-1.6,h+1.6,0,.5,5.0,5.55,TRIM,'wood','b');flatwin(f,h,1.5,11.7,13.2,GL[0],TRIM,True,lod=1);return
            belt(f,L,o,1.95,2.12,.07,STN,'stone');belt(f,L,[],10.15,ZS,.12,TRIM,'wood')
            for x in bays(L,round(L/.6)):bx(f,x-.09,x+.09,.12,.36,ZS-.13,ZS-.005,TRIM,'wood','bu')
            for x in (.42,L-.42):bx(f,x-.42,x+.42,0,.07,2.12,10.15,BRICK2,'brick','b')
            R=[(h+.72*math.cos(math.pi*i/8),12.5+.72*math.sin(math.pi*i/8)) for i in range(16)];f.poly([(x,-.03,y) for x,y in R],'glass',GL[0])   # round window
            for i in range(16):
                a_,b_=R[i],R[(i+1)%16];k=1.22;a2,b2=[(h+(p[0]-h)*k,12.5+(p[1]-12.5)*k) for p in (a_,b_)];f.poly([(a2[0],-.08,a2[1]),(a_[0],-.08,a_[1]),(b_[0],-.08,b_[1]),(b2[0],-.08,b2[1])],'wood',TRIM);f.poly([(b2[0],0,b2[1]),(a2[0],0,a2[1]),(a2[0],-.08,a2[1]),(b2[0],-.08,b2[1])],'wood',TRIM)
            q(f,h-.72,h+.72,12.48,12.52,.05,TRIM,'wood');q(f,h-.02,h+.02,11.78,13.22,.06,TRIM,'wood')
            # door surround
            for e in (-1,1):bx(f,h+e*1.32-.2,h+e*1.32+.2,0,.2,z+.22,4.98,TRIM,'wood','bud');bx(f,h+e*1.32-.26,h+e*1.32+.26,0,.26,z,z+.22,TRIM,'wood','bd');bx(f,h+e*1.32-.26,h+e*1.32+.26,0,.26,4.98,5.1,TRIM,'wood','bu')
            bx(f,h-1.6,h+1.6,0,.24,5.1,5.42,TRIM,'wood','bu');bx(f,h-1.78,h+1.78,0,.42,5.42,5.55,TRIM,'wood','b');lamp(f,h-1.85,z+2.0);lamp(f,h+1.85,z+2.0)
            dp=2.2 if s>0 else 2.7;landing(f,h,3.4,z,zg,dp,STN,True)
        face(m,p0,p1,fn)
        for e in (1,-1):                                         # short sides
            p=(s*WU,VC+e*h);q_=(F,VC+e*h);p,q_=(q_,p) if (s>0)==(e>0) else (p,q_);L=math.dist(p,q_);o1=[] if L<1.3 else [sash(L/2,.7,z0,z1,1) for z0,z1 in ((2.95,4.7),(5.85,7.55),(8.7,10.1))]
            face(m,p,q_,lambda f,L:(wall(f,L,-2.0,ZE,BRICK,o1,lod),lod or (belt(f,L,o1,1.95,2.12,.07,STN,'stone'),belt(f,L,[],10.15,ZS,.1,TRIM,'wood'))))
            y0,y1=sorted((VC+e*h,VC+e*PH));x0,x1=sorted((s*WU,F-s*.003))
            m.box(x0,x1,y0,y1,ZS,ZE-.04,'wood',TRIM,'ulr')
    # ---- dormers
    def dormer(s,v,hw):
        df=5.8
        def front(f,L):
            z0=zroof(df)-.03;q(f,0,L,z0,13.08,0,TRIM,'wood');n=2 if L>1.8 else 1
            for k in range(n):
                x=L*(k+.5)/n;w=min(.42,L/n/2-.14);q(f,x-w,x+w,z0+.14,12.86,.04,GL[k],'glass')
                if lod:continue
                q(f,x-.02,x+.02,z0+.14,12.86,.06,TRIM,'wood')
                for t in (.25,.5,.75):q(f,x-w,x+w,z0+.14+(12.72-z0)*t-.02,z0+.14+(12.72-z0)*t+.02,.075,TRIM,'wood')
        hipdormer(m,lambda t,d:(s*d,v+t),hw,df,13.08,13.5,.55,back,lod,front,'roof_slate',SL,SL2,.16,rf=zroof)
    for v in (7.95,10.3,13.0,15.7,18.3,20.95,23.6,-7.7,-9.95,-12.5,-15.05,-17.75,-20.45,-23.2):dormer(-1,v,.72)
    for v,w in ((8.75,1.0),(12.9,.85),(17.7,1.0),(21.2,.75),(23.6,.75)):dormer(1,v,w);dormer(1,-v,w)
    # ---- chimneys
    def stack(u0,u1,v0,v1,z,zb,n):
        m.box(u0,u1,v0,v1,zb,z-.28,'brick',BRICK,'du' if not lod else 'd');m.box(u0-.08,u1+.08,v0-.08,v1+.08,z-.28,z-.1,'stone',STN,'')
        if not lod:
            for i in range(n):t=(i+.5)/n;x,y=(u0+(u1-u0)*t,(v0+v1)/2);m.tube((x,y,z-.1),(x,y,z+.12),.14,n=8,slot='brick',color='#a8674f')
    for u0,u1 in ((-3.4,-1.75),(1.75,3.35)):stack(u0,u1,26.15,27.3,17.45,13.9,3);stack(u0,u1,-27.0,-25.8,17.45,13.9,3)
    stack(-2.1,-1.0,5.25,6.5,17.35,14.5,2);stack(-2.15,-1.05,-5.8,-4.98,17.35,14.5,2)
    # ---- cupola
    cu,cv=-.03,.2
    def sq(h,z0,z1,skip='d',c=TRIM):m.box(cu-h,cu+h,cv-h,cv+h,z0,z1,'wood',c,skip)
    sq(2.1,14.75,17.45);sq(2.38,17.45,17.68,'');sq(1.5,17.68,19.3);sq(1.72,19.3,19.5,'')
    O=lambda r,z,n=8:[(cu+r*math.cos(math.pi*(2*i+1)/n),cv+r*math.sin(math.pi*(2*i+1)/n),z) for i in range(n)]
    oc=O(1.42,0)
    for i in range(8):
        def side(f,L):
            q(f,0,L,19.5,22.2,0,TRIM,'wood')
            if lod:q(f,.22,L-.22,19.95,21.8,.02,DARK,'metal')
            else:
                louvre(f,L/2,L-.42,19.95,21.75);[bx(f,x-.07,x+.07,0,.07,19.55,22.15,TRIM,'wood','b') for x in (.09,L-.09)]
        face(m,oc[i][:2],oc[(i+1)%8][:2],side)
    m.tube((cu,cv,22.2),(cu,cv,22.45),1.72,n=16 if not lod else 8,slot='wood',color=TRIM)
    prof=[(1.5,22.45),(1.44,22.85),(1.2,23.3),(.8,23.65),(.3,23.88),(.12,24.0)]
    for (r0,z0),(r1,z1) in zip(prof,prof[1:]):m.tube((cu,cv,z0),(cu,cv,z1),r0,r1,12 if not lod else 8,'metal',LEAD,caps=False)
    m.tube((cu,cv,23.95),(cu,cv,24.9),.05,.015,6,'metal',LEAD)
    if lod:return
    m.tube((cu,cv,24.3),(cu,cv,24.42),.13,n=8,slot='metal',color=LEAD)
    Q=[(cu-2.2,cv-2.2),(cu+2.2,cv-2.2),(cu+2.2,cv+2.2),(cu-2.2,cv+2.2)]
    for i in range(4):
        def rail(f,L):
            bx(f,.08,L-.08,-.12,-.04,17.75,17.82,TRIM,'wood','');bx(f,.08,L-.08,-.13,-.03,18.36,18.44,TRIM,'wood','')
            for x in bays(L-.3,18):bx(f,x+.15-.025,x+.15+.025,-.105,-.055,17.82,18.36,TRIM,'wood','ud')
            bx(f,-.1,.12,-.2,.02,17.68,18.6,TRIM,'wood','d')
        face(m,Q[i],Q[(i+1)%4],rail)
        def base(f,L):
            for x in (L*.27,L*.73):bx(f,x-.62,x+.62,0,.04,15.75,17.15,'#dcd7c8','wood','b')
        h=2.1;C=[(cu-h,cv-h),(cu+h,cv-h),(cu+h,cv+h),(cu-h,cv+h)];face(m,C[i],C[(i+1)%4],base)
        h=1.5;C=[(cu-h,cv-h),(cu+h,cv-h),(cu+h,cv+h),(cu-h,cv+h)];face(m,C[i],C[(i+1)%4],lambda f,L:flatwin(f,L/2,.9,17.95,18.95,GL[0],TRIM,True,(1,1)))
draw.angle=A
build=turned(draw)
