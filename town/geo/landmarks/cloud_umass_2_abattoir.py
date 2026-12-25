"""Grinnell Arena with the Abattoir built on to its west side, UMass Amherst, toa-10730 (the record is named after the small wing only).

READ (text only, campus history index): the arena was built in 1911 for showing and judging livestock; the Abattoir Slaughter House was added
 on its west side in 1929; the marching band uses the place now. No page tells of its removal, and none describes its outside.
MEASURED (2015 public laser scan): the arena's hip roof (slope .53, eaves 4.67 m, ridge 9.2 m), its four high hipped dormers (eaves 7.65 m,
 ridge 8.86 m), the low gable over both end doors (7.35 m) and the hoods below them (3.3 m); the abattoir's hip roof (slope .585, eaves 2.1 m,
 ridge 5.94 m); the platform north of it at .42 m; the ground, 1.9 m lower at the west end than at the east.
MEASURED (record): the outline and a deck or ramp before the south door.
INFERRED: walls .4 m inside the eaves; wide doors under both hoods, for animals and wagons; windows in the dormers to light the ring.
INVENTED: brick walls and stone sills, slate, windows and their bars, sliding doors, the hatch on the platform, louvres, brackets, steps, lamps,
 downspouts, vents, colours. No photograph was seen.
SEAT: the model keeps the heights of the scan; the ground file (raised 0) reads .04 m higher, so the seat is .04.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_2 import *

NAME='cloud_umass_2_abattoir';IDS=['toa-10730'];A=15.88;SEAT={'toa-10730':.04}
G={0:[-1.31,-0.97,-0.35,0.17,0.37,0.51],1:[0.51,0.29,0.33,0.39,0.55,0.67],2:[0.67,0.45],3:[0.45,-0.13,-0.58],4:[-0.58,-0.76,-0.96],5:[-0.96,-1.04,-1.31],6:[-1.31,-1.35,-1.31]}
BRICK='#94533f';BRICK2='#7d4536';STN='#c9c2b1';STN2='#aaa496';TRIM='#dfe3d8';GRN='#3d5546';SL='#63676b';SL2='#50545a';GL=('#33434a','#3b4f57','#2d3d45')
CU,CV,HU=3.365,1.825,8.565;EW,EE,ES,EN=CU-HU,CU+HU,-11.25,14.9;ZE,K=4.67,.53;ZR=ZE+K*HU;RS,RN=ES+HU,EN-HU
WW,WE,WS,WN=-4.8,11.53,-10.85,14.5
AW,AS,AN,AZ,AK=-16.1,-11.35,1.8,2.1,.585;AC=(AS+AN)/2;AH=(AN-AS)/2;AR=AZ+AK*AH

def draw(m,b,lod,pieces):
    g=slope(uv(b['ring'],A),G,.04);up=(0,0,1);R=lambda *p:tow(m,[*p],up,'roof_slate',SL)
    # ---- arena roof
    R((EW,ES,ZE),(EW,EN,ZE),(CU,RN,ZR),(CU,RS,ZR));R((EE,ES,ZE),(EE,EN,ZE),(CU,RN,ZR),(CU,RS,ZR));R((EW,EN,ZE),(EE,EN,ZE),(CU,RN,ZR));R((EW,ES,ZE),(EE,ES,ZE),(CU,RS,ZR))
    E=[(EW,ES),(EE,ES),(EE,EN),(EW,EN)]
    GH=7.35;gw=(GH-ZE)/.52
    def eave(f,L,z=ZE):
        bx(f,0,L,-.05,0,z-.22,z,TRIM,'wood','bulrd');lod or bx(f,.15,L-.15,0,.12,z-.15,z-.03,'#7c8784','metal','b')
    for i in (1,3):face(m,E[i],E[(i+1)%4],eave)
    for s,v0 in ((-1,ES),(1,EN)):
        for x0,x1 in ((EW,CU-gw),(CU+gw,EE)):
            a,c=((x0,v0),(x1,v0)) if s<0 else ((x1,v0),(x0,v0));face(m,a,c,lambda f,L:(bx(f,0,L,-.05,0,ZE-.22,ZE,TRIM,'wood','budlr'),lod or bx(f,.15,L-.05,0,.12,ZE-.15,ZE-.03,'#7c8784','metal','b')))
        F=v0+s*.12;inn=v0-s*(GH-ZE)/K
        for e in (1,-1):R((CU,F,GH),(CU+e*gw,F,ZE),(CU+e*gw,v0,ZE),(CU,inn,GH))
        a,c=((CU-gw,F),(CU+gw,F)) if s<0 else ((CU+gw,F),(CU-gw,F))
        def rake(f,L):
            for (x0,z0),(x1,z1) in (((0,ZE),(gw,GH)),((gw,GH),(2*gw,ZE))):
                f.poly([(x0,0,z0-.26),(x1,0,z1-.26),(x1,0,z1),(x0,0,z0)],'wood',TRIM);f.poly([(x1,0,z1-.26),(x0,0,z0-.26),(x0,.5,z0-.26),(x1,.5,z1-.26)],'wood',TRIM)
        face(m,a,c,rake)
    zs=ZE-.22;soff=lambda x0,x1,y0,y1,z:tow(m,[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],(0,0,-1),'wood',TRIM)
    soff(EW,WW,ES,EN,zs);soff(WE,EE,ES,EN,zs);soff(WW,CU-gw,ES,WS,zs);soff(CU+gw,WE,ES,WS,zs);soff(WW,CU-gw,WN,EN,zs);soff(CU+gw,WE,WN,EN,zs)
    if not lod:
        for a,c in (((CU,RS,ZR),(CU,RN,ZR)),((CU,RN,ZR),(EE,EN,ZE)),((CU,RN,ZR),(EW,EN,ZE)),((CU,RS,ZR),(EE,ES,ZE)),((CU,RS,ZR),(EW,ES,ZE))):caps(m,(a[0],a[1],a[2]+.03),(c[0],c[1],c[2]+.03),'#8a8d8c',.07,'metal')
        for v in (-1.2,1.8,4.65):
            m.tube((CU,v,ZR-.1),(CU,v,ZR+.35),.28,n=10,slot='metal',color=METAL);m.tube((CU,v,ZR+.35),(CU,v,ZR+.6),.42,.06,10,'metal',METAL)
    # ---- arena walls
    big=lambda x,w,z0,z1,k=0:W(x,w,z0,z1,bars=(3,3),head='flat',frame=GRN,glass=GL[k%3],depth=.2)
    def arena(p0,p1,s):
        L=math.dist(p0,p1);ga=along(g,p0,p1);o=[];ex=[];end=s in 'NS';c=abs(CU-p0[0]) if end else 0
        if end:
            zd=max(ga(c),.42)+.03;o.append(W(c,2.5,zd,3.02,door=True,head=None,frame=TRIM,leaf=GRN,depth=.25))
            for e in (-1,1):
                for t in (3.1,6.0):o.append(big(c+e*t,1.7,1.45,3.9,int(t)))
        else:
            X=bays(L,8,.7)
            for k,x in enumerate(X):
                v=p0[1]+(x if p1[1]>p0[1] else -x)
                if s=='W' and v<2.6:continue
                if s=='E' and k==2:zg=ga(x)+.05;o.append(W(x,1.15,zg,zg+2.3,door=True,head='flat',frame=TRIM,leaf=GRN));ex.append((x,zg));continue
                o.append(big(x,1.9,1.45,3.9,k))
        def fn(f,L):
            wall(f,L,-1.6,4.62,BRICK,o,lod)
            if end:
                zt=lambda x:ZE+.52*(gw-abs(x-c))-.03;x0,x1=max(0,c-gw+.1),min(L,c+gw-.1);f.poly([(x0,0,4.62),(x1,0,4.62),(x1,0,max(4.62,zt(x1))),(c,0,GH-.03),(x0,0,max(4.62,zt(x0)))],'brick',BRICK)
                flatwin(f,c,2.0,4.75,6.3,GL[0],TRIM,True,(3,1),lod)
                bx(f,c-1.6,c+1.6,0,.62,3.12,3.3,TRIM,'wood','b')
            if lod:return
            belt(f,L,o,.98,1.12,.06,STN,'stone')
            for x in ([.3,L-.3]+([] if end else [(X[i]+X[i+1])/2 for i in range(len(X)-1) if s=='E' or p0[1]-(X[i]+X[i+1])/2>2.2])):bx(f,x-.24,x+.24,0,.1,1.12,4.42,BRICK2,'brick','b')
            if end:
                for e in (-1,1):
                    f.tube((c+e*1.45,-.04,2.5),(c+e*1.45,-.55,3.12),.04,n=5,slot='wood',color=GRN,caps=False)
                    lamp(f,c+e*1.75,2.35);bx(f,c+e*2.05-.08,c+e*2.05+.08,.02,.16,zd-.3,zd+.75,IRON,'metal','b')
                bx(f,c-3.6,c+3.6,.02,.1,3.0,3.08,IRON,'metal','b')            # rail of the sliding doors
                dl=3.9 if s=='S' else 1.6;bx(f,c-1.4,c+1.4,0,dl,ga(c)-.5,zd-.02,STN2,'concrete','bd')
                spout(f,.62,ga(.62)+.1,4.4,'#7c8784')
            for x,zg in ex:lamp(f,x+.95,zg+1.8);bx(f,x-.9,x+.9,0,1.0,zg-.5,zg-.02,STN2,'concrete','bd')
            if s=='E':spout(f,L-.62,ga(L-.62)+.1,4.4,'#7c8784')
        face(m,p0,p1,fn)
    arena((WW,WS),(WE,WS),'S');arena((WE,WS),(WE,WN),'E');arena((WE,WN),(WW,WN),'N');arena((WW,WN),(WW,WS),'W')
    # ---- high dormers over the ring
    rf=lambda d:ZE+K*(HU-d);back=lambda z:HU-(z-ZE)/K
    for s in (-1,1):
        for v in (4.65,-1.2):
            def front(f,L):
                z0=rf(5.62)-.03;q(f,0,L,z0,7.63,0,TRIM,'wood')
                for k,x in enumerate(bays(L,4,.14)):
                    q(f,x-.44,x+.44,z0+.26,7.36,.04,GL[k%3],'glass')
                    if lod:continue
                    for t in (-.15,.15):q(f,x+t-.018,x+t+.018,z0+.26,7.36,.06,GRN,'wood')
                    q(f,x-.44,x+.44,6.86,6.9,.075,GRN,'wood')
            hipdormer(m,lambda t,d:(CU+s*d,v+t),2.17,5.62,7.65,8.86,.56,back,lod,front,'roof_slate',SL,SL2,.25,rf=rf)
    # ---- abattoir roof: hip at the west end, running into the arena's west slope
    v1=AC+AH-(ZE-AZ)/AK;v0=AC-AH+(ZE-AZ)/AK;uz=EW+(AR-ZE)/K;ap=(AW+AH,AC,AR)
    R((AW,AN,AZ),(WW,AN,AZ),(WW,v1,ZE),(EW,v1,ZE),(uz,AC,AR),ap);R((AW,AS,AZ),(WW,AS,AZ),(WW,v0,ZE),(EW,v0,ZE),(uz,AC,AR),ap)
    R((AW,AS,AZ),(AW,AN,AZ),ap)
    for a,c in (((AW,AS),(WW,AS)),((WW,AN),(AW,AN)),((AW,AN),(AW,AS))):face(m,a,c,lambda f,L:eave(f,L,AZ))
    aw,as_,an=-15.7,-10.95,1.4;za=AZ-.22;soff(AW,WW,AS,as_,za);soff(AW,WW,an,AN,za);soff(AW,aw,as_,an,za)
    if not lod:
        for y in (AN,AS):caps(m,(ap[0],ap[1],ap[2]+.03),(AW,y,AZ+.03),'#8a8d8c',.06,'metal')
        caps(m,(ap[0],AC,AR+.03),(uz,AC,AR+.03),'#8a8d8c',.06,'metal')
        for u in (-9.2,-6.6):
            m.box(u-.4,u+.4,AC-.4,AC+.4,AR-.35,AR+.45,'metal','#8e9694','d');m.box(u-.5,u+.5,AC-.5,AC+.5,AR+.45,AR+.53,'metal','#6f7674','')
            for a,c in (((u-.4,AC-.4),(u+.4,AC-.4)),((u+.4,AC+.4),(u-.4,AC+.4))):face(m,a,c,lambda f,L:louvre(f,L/2,.6,AR-.02,AR+.4))
    small=lambda x,z0,z1,k=0,w=1.15:W(x,w,z0,z1,bars=(2,2),head='flat' if z1<1.5 else None,frame=GRN,glass=GL[k%3],depth=.18)
    def wing(p0,p1,s):
        L=math.dist(p0,p1);ga=along(g,p0,p1);o=[];dr=[]
        if s=='W':
            x=L*.5;zg=ga(x)+.05;dr=[(x,zg)];o=[small(t,-.1,1.35,k) for k,t in enumerate((2.0,4.0,L-4.0,L-2.0))]+[W(x,1.2,zg,zg+2.3,door=True,head='flat',frame=TRIM,leaf=GRN)]
        elif s=='S':o=[small(x,max(-.1,ga(x)+.45),1.35,k) for k,x in enumerate(bays(L,5,.5)) if ga(x)<.35]
        else:o=[small(1.0,.65,1.65,0,.9),W(3.1,1.7,.45,1.8,door=True,head=None,frame=TRIM,leaf='#6d5a42',depth=.15)]+[small(x,-.1,1.35,k) for k,x in enumerate((7.0,9.2))]
        def fn(f,L):
            wall(f,L,-2.2,za,BRICK,o,lod)
            if lod:return
            for x in (.28,L-.28) if s!='N' else (L-.28,):bx(f,x-.24,x+.24,0,.08,-.75,za-.02,BRICK2,'brick','b')
            for x,zg in dr:lamp(f,x+1.0,zg+1.8);bx(f,x-1,x+1,0,1.1,zg-.5,zg-.02,STN2,'concrete','bd')
            if s=='S':spout(f,.8,ga(.8)+.1,za-.05,'#7c8784')
            if s=='N':lamp(f,4.4,1.25)
        face(m,p0,p1,fn)
    wing((aw,as_),(WW,as_),'S');wing((WW,an),(aw,an),'N');wing((aw,an),(aw,as_),'W')
    # ---- platform on the north side
    m.box(-10.5,WW,an,5.45,-1.6,.42,'concrete',STN2,'dr')
    if lod:return
    m.box(-10.56,WW,5.45,5.52,.2,.4,'wood','#5a4a38','r')
    for i in range(5):m.box(-10.5-(i+1)*.3,-10.5-i*.3,2.0,3.4,-1.6,.42-(i+1)*.18,'concrete',STN2 if i%2 else '#b6b0a2','dr')
    for u in (-9.6,-7.2):m.tube((u,5.35,.42),(u,5.35,1.45),.03,n=5,slot='metal',color=IRON)
    for h in (.95,1.42):m.tube((-9.6,5.35,h),(-7.2,5.35,h),.026,n=5,slot='metal',color=IRON,caps=False)
draw.angle=A
build=turned(draw)
