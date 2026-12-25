"""Flint Laboratory, UMass Amherst, toa-10780. The model shows the building as the 2015 scan has it, before its present enlargement.

CHANGED AFTER 2015: the university is rebuilding Flint as a student success centre (due spring 2027): a new entry pavilion, outside ramps, a new
 roof with skylights and aluminium windows. No page gives the size or shape of the pavilion, so none of that is modelled.
READ (text only): built 1911 to 1912 as the dairy laboratory, architect James H. Ritchie; Georgian Revival; two storeys of brick on a raised
 basement; slate hip roof with hip-roofed dormers, two of them on the south side; three bays wide and nine deep; stone trim; 10-over-10
 windows; two window openings of the south side bricked up; an entry portico, half a storey above the ground at the east end; a cow's head
 over the door.
MEASURED (2015 public laser scan): eaves 10.85 m, roof slope .558, the flat top at 14.05 m; dormers: two south, one north, one west (eaves
 12.87 m, ridge 13.65 m); two raised lights on the flat top (14.75 m); the portico 5 m wide and 6.85 m high; the landing at 1.85 m; the ground,
 2 m lower at the west end.
INFERRED: walls .9 m inside the eaves; nine and three even bays; the storey heights from the landing and the eaves.
INVENTED: window sizes in detail, stone keys and belts, dormer windows, eaves brackets, the column pairs, the steps, lamps, downspouts, basement
 windows, a west service door, colours. Something 1.8 m high along the west wall (planting or a low platform) is left out.
SEAT: the model keeps the heights of the scan; the ground file reads .08 m lower, so the seat is -.08.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_2 import *

NAME='cloud_umass_2_flint';IDS=['toa-10780'];A=13.78;SEAT={'toa-10780':-.08}
G={0:[0.66,0.59,0.43,0.25,0.09,-0.19,-0.83,-1.35],1:[-1.35,-1.37,-1.32,-1.25,-1.08],2:[-1.08,-0.66,-0.24,0.04,0.19,0.24,0.32,0.23],3:[0.23,0.69,0.72,0.77,0.66]}
BRICK='#8f4f3d';BRICK2='#7b4334';STN='#cfc8b6';STN2='#bdb5a2';TRIM='#e8e3d5';SL='#5c6166';SL2='#4c5156';GL=('#2f3f47','#374a53','#2a3840');LEAF='#2f4a3c'
EU,EV,ZE,K,ZF=19.08,10.18,10.85,.5575,14.05;WU,WV=18.2,9.4;ZS=10.35;FU,FV=EU-(ZF-ZE)/K,EV-(ZF-ZE)/K
sash=lambda x,w,z0,z1,k=0,**o:W(x,w,z0,z1,bars=(2,3),head='key',frame=TRIM,glass=GL[k%3],**o)

def draw(m,b,lod,pieces):
    g=slope(uv(b['ring'],A),G,-.08);R=[(-WU,-WV),(WU,-WV),(WU,WV),(-WU,WV)];E=[(-EU,-EV),(EU,-EV),(EU,EV),(-EU,EV)];F=[(-FU,-FV),(FU,-FV),(FU,FV),(-FU,FV)]
    for i in range(4):
        j=(i+1)%4;m.poly([(*E[i],ZE),(*E[j],ZE),(*F[j],ZF),(*F[i],ZF)],'roof_slate',SL)
        if not lod:caps(m,(E[i][0],E[i][1],ZE+.03),(F[i][0],F[i][1],ZF+.03),'#8a8d8c',.07,'metal')
    m.poly([(*p,ZF) for p in F],'roof_membrane','#8b8b86')
    m.poly([(x,-y,ZS) for x,y in E],'wood',TRIM)
    for i in range(4):
        def eave(f,L):
            bx(f,0,L,-.05,0,ZS,ZE,TRIM,'wood','bulrd')
            if not lod:bx(f,.15,L-.15,0,.14,ZE-.16,ZE-.02,'#7c8784','metal','b')
        face(m,E[i],E[(i+1)%4],eave)
    if not lod:
        cornice(m,R,ZS-.5,ZS-.36,.1,TRIM,'wood');modillions(m,R,ZS-.24,ZS-.01,.62,TRIM,.95,.16,'wood');cornice(m,F,ZF-.02,ZF+.12,.12,'#8a8d8c','metal')
    # ---- walls
    def side(p0,p1,s):
        L=math.dist(p0,p1);ga=along(g,p0,p1);n=9 if L>30 else 3;X=bays(L,n,1.1 if n==9 else 1.6);o=[];blind=[];ex=[]
        ww=1.55 if n==9 else 1.7
        for k,x in enumerate(X):
            door=s=='E' and k==1
            up=sash(x,ww,6.45,8.95,k)
            lo=sash(x,ww,2.75,5.35,k+1)
            if s=='S' and k in (1,2):                             # the two bricked-up openings
                blind.append(lo if k==1 else up);o.append(up if k==1 else lo)
            else:
                o.append(up);o+=[] if door else [lo]
            zg=ga(x)
            if door:continue
            if s=='W' and k==1:o.append(W(x,1.6,zg+.05,zg+2.45,door=True,head='flat',frame=TRIM,leaf=LEAF));ex.append(lambda f,L,x=x,zg=zg:(lamp(f,x-1.15,zg+1.9),bx(f,x-1.1,x+1.1,0,1.2,zg-.4,zg+.02,STN2,'concrete','bd')));continue
            z0=max(zg+.3,-.55)
            if z0<1.05:o.append(W(x,1.3,z0,1.45,bars=(2,1),head='flat',frame=TRIM,glass=GL[k%3]))
        if s=='E':o.append(W(X[1],1.7,1.88,5.0,door=True,head=None,frame=TRIM,leaf=LEAF,depth=.35))
        def fn(f,L):
            wall(f,L,-1.9,ZS,BRICK,o,lod)
            if lod:
                if s=='E':portal(f,X[1],ga)
                return
            belt(f,L,o,1.62,1.86,.09,STN,'stone');belt(f,L,o,5.85,6.05,.07,STN,'stone')
            for w in blind:
                x0,x1=w['x0'],w['x1'];q(f,x0,x1,w['z0'],w['z1'],.012,'#a0604a','brick');bx(f,x0-.12,x1+.12,0,.09,w['z0']-.14,w['z0'],STN,'stone','b')
                bx(f,x0-.14,x1+.14,0,.05,w['z1'],w['z1']+.3,STN,'stone','b')
            for x in (.55,L-.55):                                 # quoin piers
                for i in range(12):bx(f,x-.45,x+.45,0,.05,1.95+i*.67,1.95+i*.67+.52,BRICK2,'brick','b')
            if n==9:
                for x in ((X[2]+X[3])/2,(X[5]+X[6])/2):spout(f,x,ga(x)+.1,ZS-.15,'#7c8784')
            if s=='E':portal(f,X[1],ga)
            for k in ex:k(f,L)
        face(m,p0,p1,fn)
    def portal(f,x,ga):
        zg=ga(x);z=1.86
        if lod:bx(f,x-2.5,x+2.5,0,1.1,6.0,6.85,STN,'stone','b');bx(f,x-1.9,x+1.9,0,1.9,zg-.6,z,STN2,'concrete','bd');[f.tube((x+t,-.75,z),(x+t,-.75,6.0),.22,n=6,slot='stone',color=STN,caps=False) for t in (-2.05,2.05)];return
        landing(f,x,3.6,z,zg,1.95,STN2,False)
        for e in (-1,1):
            bx(f,x+e*2.05-.32,x+e*2.05+.32,0,1.12,zg-.6,z,STN2,'stone','bd');ionic(f,x+e*2.05,.75,z,6.0,.23,STN);bx(f,x+e*2.05-.24,x+e*2.05+.24,0,.14,z,6.0,STN,'stone','b')
            for h in (.55,.95):f.tube((x+e*1.68,-2.0,z+h),(x+e*1.68,-3.5,zg+h),.028,n=5,slot='metal',color=IRON,caps=False);f.tube((x+e*1.68,-.4,z+h),(x+e*1.68,-2.0,z+h),.028,n=5,slot='metal',color=IRON,caps=False)
            f.tube((x+e*1.68,-2.0,z),(x+e*1.68,-2.0,z+.97),.03,n=5,slot='metal',color=IRON);f.tube((x+e*1.68,-3.5,zg-.2),(x+e*1.68,-3.5,zg+.97),.03,n=5,slot='metal',color=IRON);lamp(f,x+e*1.3,z+1.7)
        bx(f,x-2.4,x+2.4,0,1.06,6.0,6.5,STN,'stone','b');bx(f,x-2.55,x+2.55,0,1.24,6.5,6.68,STN,'stone','b');bx(f,x-2.4,x+2.4,0,1.06,6.68,6.85,STN2,'stone','bd')
        for t in bays(4.6,16):bx(f,x-2.3+t-.06,x-2.3+t+.06,1.06,1.16,6.38,6.5,STN,'stone','bu')
        for e in (-1,1):bx(f,x+e*1.02-.14,x+e*1.02+.14,0,.12,z,5.0,STN,'stone','b')
        bx(f,x-1.2,x+1.2,0,.14,5.0,5.25,STN,'stone','b')          # door frame, with the carved cow's head above it
        c=5.62;bx(f,x-.42,x+.42,0,.05,5.27,5.96,STN2,'stone','b');f.tube((x,-.05,c),(x,-.33,c-.1),.17,.1,8,'stone',STN);f.tube((x,-.33,c-.1),(x,-.42,c-.13),.115,.1,8,'stone',STN)
        for e in (-1,1):f.tube((x+e*.12,-.12,c+.12),(x+e*.3,-.16,c+.17),.035,.03,5,'stone',STN);f.tube((x+e*.3,-.16,c+.17),(x+e*.33,-.17,c+.3),.03,.008,5,'stone',STN);f.tube((x+e*.15,-.1,c+.02),(x+e*.31,-.12,c-.03),.05,.015,5,'stone',STN)
    side(R[0],R[1],'S');side(R[1],R[2],'E');side(R[2],R[3],'N');side(R[3],R[0],'W')
    # ---- dormers
    def dormer(P,half):
        rf=lambda d:ZE+K*(half-d);back=lambda z:half-(z-ZE)/K;df=half-.65
        def front(f,L):
            z0=rf(df)-.03;q(f,0,L,z0,12.85,0,TRIM,'wood')
            for k,x in enumerate(bays(L,3,.12)):
                q(f,x-.53,x+.53,z0+.24,12.55,.05,GL[k],'glass')
                if lod:continue
                for t in (-.53,-.177,.177,.53):q(f,x+t-.022,x+t+.022,z0+.24,12.55,.075,TRIM,'wood')
                bx(f,x-.53,x+.53,.05,.085,(z0+12.79)/2-.03,(z0+12.79)/2+.03,TRIM,'wood','b')
            if not lod:bx(f,-.05,L+.05,0,.12,z0+.1,z0+.22,TRIM,'wood','b')
        hipdormer(m,P,2.02,df,12.87,13.65,.34,back,lod,front,'roof_slate',SL,SL2,.24,rf=rf)
    dormer(lambda t,d:(-7.5+t,-d),EV);dormer(lambda t,d:(7.5+t,-d),EV);dormer(lambda t,d:(-.05+t,d),EV);dormer(lambda t,d:(-d,-.15+t),EU)
    # ---- raised lights on the flat top
    for u0,u1 in ((-9.9,-5.8),(7.2,9.8)):
        m.box(u0,u1,-1.35,1.5,ZF,14.4,'metal','#a3a8a3','d')
        c=.075;m.poly([(u0,-1.35,14.4),(u1,-1.35,14.4),(u1,c,14.85),(u0,c,14.85)],'glass','#8fa5a8');m.poly([(u1,1.5,14.4),(u0,1.5,14.4),(u0,c,14.85),(u1,c,14.85)],'glass','#8fa5a8')
        m.poly([(u1,-1.35,14.4),(u1,1.5,14.4),(u1,c,14.85)],'metal','#a3a8a3');m.poly([(u0,1.5,14.4),(u0,-1.35,14.4),(u0,c,14.85)],'metal','#a3a8a3')
        if not lod:
            for x in bays(u1-u0,4,-.2):
                x+=u0
                for s,y in ((-1,-1.35),(1,1.5)):m.tube((x,y,14.43),(x,c,14.88),.03,n=4,slot='metal',color='#d8dad4',caps=False)
    if lod:return
    for u,v in ((-2,-3),(3,2.6),(12,-2),(-12.4,2.5)):m.tube((u,v,ZF),(u,v,ZF+.6),.1,n=7,slot='metal',color=METAL)
draw.angle=A
build=turned(draw)
