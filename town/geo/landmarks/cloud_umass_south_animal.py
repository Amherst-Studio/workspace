"""Animal Care Facility, UMass Amherst, toa-10671.

READ: no public page was found that describes this building; only its name in the record.
MEASURED (2015 public laser scan): one large roof plane over the west part that climbs from 3.1 m at its west edge to 5.95 m and ends in a
 1.25 m step; it reaches 5.1 m past the outline on the west and .9 m on the north and south; the flat roof of the east part at 4.65 m; the
 plant house on it (7.6 m) and the small roof units; the ground, 4.6 m under the zero on the north-west and 2.5 m over it on the east.
MEASURED (record): the outline, the yard (at 0 m), the north walk (at .6 m), the flight of steps on the south.
INFERRED: two storeys on the west and one on the east, dug into the hill; the roof past the west wall stands on posts over a yard
 (the scan cannot see under it).
INVENTED: block base, metal siding, windows, clerestory in the roof step, doors, louvres, ducts, posts, low yard walls, rails, lamps, colours.
SEAT: the model keeps the heights of the scan; the ground file (raised 0) reads 3.21 m higher, so the seat is 3.21.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_south import *

NAME='cloud_umass_south_animal';IDS=['toa-10671'];A=17.7;SEAT={'toa-10671':3.21}
G={0:[5.19,5.56,5.79,5.74,5.32,4.48],1:[4.48,3.74,3.57,2.06,0.46,-0.72,-1.35],2:[-1.35,-1.02,-0.76,-0.52,-0.25,-0.35],3:[-0.35,-0.25,-0.32,-0.11,0.99,3.05,5.19]}
BLK='#aba394';BLK2='#978f80';SID='#bdb7a4';SID2='#a59f8c';BRZ='#5b4d40';FR='#6a5c4e';DOOR='#4f5b57'
T=.24;P=lambda u,v:5.415+.0936*u-T;UE=5.62;F0,F1=-3.55,.05

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(uv(b['ring'],A),G,3.21);x0,x1=min(x for x,_ in R),max(x for x,_ in R);y0,y1=min(y for _,y in R),max(y for _,y in R)
    fl=dict(top=.13,cope=(BRZ,.07,.28));ph=dict(top=.06,cope=(BRZ,.08,.2))
    Z=zones(R,[('plant',(8.25,11.15,-2.85,3.2),7.55,ph),('west',(-40,UE,-40,40),P,dict(top=0,roofslot='roof_seam',roofc=ZINC))],('main',4.63,fl))
    def look(z,nb,L,s,p0,p1,low):
        n=z['name'];out=nb is None;ga=along(g,p0,p1);tp=min(ztop(z,p0),ztop(z,p1));o=[];ex=[];ux,uy=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L
        if n=='plant':
            o=[O(L/2+t*L*.24,min(1.7,L*.4),low+.7,tp-.45,'louv') for t in (-1,1)] if s!='S' else [O(L*.3,.95,low+.1,low+2.1,'door'),O(L*.72,.9,low+1.1,tp-.5,'louv')]
            return dict(layers=[(99,'#8f9490','metal_panel')],ops=o,extra=lambda f,L:[bx(f,x,x+.05,0,.05,low+.05,tp-.2,'#7d827e','metal','bd') for x in [.03+(L-.1)*i/max(2,int(L/.7)) for i in range(max(2,int(L/.7))+1)] if not any(k['x0']-.06<x<k['x1']+.02 for k in o)] if not lod else None)
        if not out:                                             # the roof step: clerestory
            if n=='west' and L>.5:
                k=max(1,round(L/2.4));o=[O(x,L/k-.3,low+.42,tp-.12,'win',nv=1,frame=FR,sill=False,blind=False) for x in bays(L,k,0)] if L>1 else []
            return dict(layers=[(99,SID,'metal_panel')],ops=o)
        ds=[]
        for x,w,k in doors_on([(c,w,(k,zd)) for c,w,k,zd in DOORS],p0,p1,L):
            k,zd=k;h=3.0 if k=='dock' else 2.25;ds.append((x,w,k,zd,h));o.append(O(x,w,zd,zd+h,k,leaf=DOOR))
        N=max(1,round((L-.8)/3.45));X=bays(L,N,.4)
        for f,(a,c) in ((F0,(1.55,2.75)),(F1,(1.35,2.6)))+(((F1,(3.15,3.95)),) if s=='E' else ()):      # the hill hides all but the top of the east wall
            for i,x in enumerate(X):
                z0,z1=f+a,f+c
                if z1>tp-.35 or z0<low+.3:continue
                if any(x-1.25<d+w/2+.2 and x+1.25>d-w/2-.2 and z0<zd+h+.35 and z1>zd-.2 for d,w,_,zd,h in ds):continue
                kd='louv' if (i+(f>0)*2)%5==3 else 'win'
                o.append(O(x,1.5 if kd=='louv' else 2.1,z0,z1,kd,**({} if kd=='louv' else dict(nv=2,frame=FR,blind=(i%2==0),sill=True))))
        o=clear(o,p0,p1,g,.25)
        def trim(f,L):
            th=lambda x:ztop(z,(p0[0]+ux*x,p0[1]+uy*x))
            belt(f,L,o,F1-.18,F1+.02,.09,BLK2,'concrete')
            t=F1+.5                                             # laps of the metal siding
            while t<max(th(0),th(L))-.15:
                a,e=.02,L-.02
                if t>tp-.15 and abs(th(L)-th(0))>.1:
                    d=(t+.12-th(0))/(th(L)-th(0))*L;a,e=(max(a,d),e) if th(L)>th(0) else (a,min(e,d))
                laps(f,o,a,e,t,t+.01,.01,SID2,'metal_panel',t=.035) if e-a>.2 else None;t+=.45
            for i in range(N+1):                                # block piers on the lower storey, joints above
                x=min(max(.4+(L-.8)*i/N,.2),L-.2);z0=max(ga(x)-.5,-5.4)
                if z0<F1-.6 and not any(k['x0']<x+.24 and k['x1']>x-.24 and k['z0']<F1-.2 for k in o):bx(f,x-.2,x+.2,0,.12,z0,F1-.18,BLK2,'concrete','bdu')
            for x,w,k,zd,h in ds:
                if k=='dock':bx(f,x-w/2-.2,x+w/2+.2,0,1.0,zd+h+.15,zd+h+.3,BRZ,'metal_panel','');lamp(f,x+w/2+.4,zd+2.4)
                else:entry(f,x,w,zd,ga(x),lod,1.6,2.45,BRZ,False,'metal_panel')
            if s in'NS':                                        # exhaust stacks up the wall
                for xx in sorted({min(X,key=lambda t:abs(t-x))+1.72 for x in (L*.4,L*.62)}):
                    if not any(k['x0']-.25<xx<k['x1']+.25 for k in o) and not any(abs(xx-d)<w/2+1.05 for d,w,*_ in ds):
                        zt=th(xx)-.05 if (p0[0]+ux*xx)<UE else th(xx)+.8
                        f.tube((xx,-.3,max(ga(xx)+.5,F0+1.2)),(xx,-.3,zt),.16,n=7,slot='metal',color=METAL);bx(f,xx-.22,xx+.22,0,.42,max(ga(xx)+.3,F0+1.0),max(ga(xx)+.8,F0+1.5),METAL,'metal','b')
            if s=='E' or n=='main':
                for x in (.35,L-.35):spout(f,x,ga(x)-.1,tp-.35,BRZ)
        if not lod:ex.append(trim)
        return dict(layers=[(F1-.1,BLK,'concrete'),(99,SID,'metal_panel')],ops=o,extra=lambda f,L:[e(f,L) for e in ex])
    shell(m,Z,lod,-5.6,look,cope=BRZ,copeslot='metal')
    # ---- the big roof plane: seams, fascia, soffit
    U0,U1,V0,V1=-22.6,UE+.32,y0-.9,y1+.9;C=[(U0,V0),(U1,V0),(U1,V1),(U0,V1)];zt=lambda p:P(*p)+T+.005
    m.poly([(*p,zt(p)) for p in C],'roof_seam','#8d9491')
    for i in range(4):
        a,c=C[i],C[(i+1)%4];m.poly([(*a,zt(a)-.42),(*c,zt(c)-.42),(*c,zt(c)),(*a,zt(a))],'metal_panel',BRZ)
    S_=[[(U0,V0),(U1,V0),(U1,y0),(U0,y0)],[(U0,y1),(U1,y1),(U1,V1),(U0,V1)],[(U0,y0),(x0,y0),(x0,y1),(U0,y1)],[(UE,y0),(U1,y0),(U1,y1),(UE,y1)]]
    for q_ in S_:m.poly([(*p,zt(p)-.42) for p in q_[::-1]],'metal_panel','#cfcabb')
    if not lod:
        n=22
        for i in range(1,n):
            v=V0+(V1-V0)*i/n;m.poly([(U0+.05,v-.02,zt((U0+.05,v))+.05),(U1-.05,v-.02,zt((U1-.05,v))+.05),(U1-.05,v+.02,zt((U1-.05,v))+.05),(U0+.05,v+.02,zt((U0+.05,v))+.05)],'metal','#a4aba8')
            m.poly([(U0+.05,v-.02,zt((U0,v))),(U1-.05,v-.02,zt((U1,v))),(U1-.05,v-.02,zt((U1,v))+.05),(U0+.05,v-.02,zt((U0,v))+.05)],'metal','#a4aba8')
        face(m,(U0,V1),(U0,V0),lambda f,L:(bx(f,.05,L-.05,0,.16,zt((U0,0))-.2,zt((U0,0))-.04,BRZ,'metal','b')))
    # ---- posts, beam and low walls of the covered yard
    V=[y0+.15+(y1-y0-.3)*i/6 for i in range(7)];up=U0+.55;zb=zt((up,0))-.42
    if not lod:m.box(up-.12,up+.12,V[0]-.2,V[-1]+.2,zb-.3,zb+.02,'metal',BRZ,'u')
    for i,v in enumerate(V):
        gz=g(up,v);m.box(up-.1,up+.1,v-.1,v+.1,gz-.6,zb-.25,'metal',BRZ,'du')
        if i and i!=4:
            a,c=V[i-1]+.1,v-.1;zz=max(g(up,a),g(up,c))+.95;m.box(up-.1,up+.1,a,c,min(g(up,a),g(up,c))-.6,zz,'concrete',BLK,'dfb')
            if not lod:
                for t in (.35,.7,1.05):m.tube((up,a,zz+t),(up,c,zz+t),.025,n=4,slot='metal',color=METAL,caps=False)
    if not lod:                                                 # pens between the yard wall and the building
        for v in V[1:-1]:
            zz=max(g(up,v),g(x0,v))
            for t in (.15,.65,1.15,1.65):m.tube((up+.1,v,zz+t),(x0,v,zz+t),.022,n=4,slot='metal',color=METAL,caps=False)
            for u in (up+1.7,up+3.4):m.tube((u,v,zz-.8),(u,v,zz+1.7),.035,n=5,slot='metal',color=METAL,caps=False)
    # ---- yard, steps down to the lower storey, north walk
    m.box(8.5,16.6,y0-4.6,y0,-1.6,.03,'concrete',CONC,'d')
    n=16 if not lod else 1
    if not lod:
        for i in range(n):
            u=8.5-6.0*(i+1)/n;z=.03-(3.6)*(i+1)/(n+1);m.box(u,u+6.0/n,y0-3.6,y0-.25,-3.9,z,'concrete',CONC,'d')
        for v in (y0-3.5,y0-.4):
            m.tube((8.5,v,.95),(2.6,v,-2.6),.03,n=5,slot='metal',color=DK,caps=False)
            for t in (.02,.35,.68,1):m.tube((8.5-5.9*t,v,.02-3.55*t),(8.5-5.9*t,v,.95-3.55*t),.025,n=4,slot='metal',color=DK,caps=False)
    else:m.poly([(2.5,y0-3.6,-3.6),(8.5,y0-3.6,.03),(8.5,y0-.25,.03),(2.5,y0-.25,-3.6)],'concrete',CONC)
    m.box(6.05,7.85,y1,y1+5.4,.3,.62,'concrete',CONC,'')
    if not lod:
        for v in (y1+2.4,y1+5.1):
            for u in (6.25,7.65):m.box(u-.12,u+.12,v-.12,v+.12,-3.2,.3,'concrete',CONC,'du')
        for u in (6.1,7.8):
            for t in (.5,1.05):m.tube((u,y1+.05,.62+t),(u,y1+5.35,.62+t),.025,n=4,slot='metal',color=DK,caps=False)
            for i in range(5):m.tube((u,y1+.1+1.3*i,.62),(u,y1+.1+1.3*i,1.67),.025,n=4,slot='metal',color=DK,caps=False)
    # ---- roof units, as in the scan
    m.box(5.9,8.25,-1.15,-.2,4.9,5.55,'metal_panel','#a4a9a8','d')
    for u,v,w,d,h in ((9.3,9.2,1.1,1.0,1.2),(9.0,-4.9,1.4,.8,.85),(13.7,-4.9,1.3,1.1,.75),(13.6,.6,1.2,.9,.8),(16.0,.4,1.2,.8,.75)):rtu(m,u,v,4.63,w,d,h,lod)
    if not lod:
        m.tube((11.8,4.9,4.6),(11.8,4.9,7.0),.3,n=9,slot='metal',color=METAL);m.tube((4.4,1.1,5.7),(4.4,1.1,6.9),.24,n=8,slot='metal',color=METAL)
        for u,v in ((12.3,-9.6),(14.6,-11),(7.4,-11.4),(14.5,9.5),(8,12)):vent(m,u,v,4.63,.18,.8)
        for u,v in ((-3,-7),(-3,6),(-12,-2),(-12,9)):vent(m,u,v,P(u,v)+T,.14,.55)
        hatch(m,15,6,4.63)
DOORS=[((-13.8,-13.1),3.0,'dock',-3.5),((-1.2,-13.1),1.9,'door',-3.5),((10.6,-13.1),3.0,'dock',.08),((14.9,-13.1),1.0,'door',.08),((6.95,13.1),1.0,'door',.63),((-15.2,13.1),1.0,'door',-4.45),((-17.5,9.0),1.0,'door',-4.1),((-17.5,0),1.9,'door',-3.75),((-17.5,-8.5),1.0,'door',-3.5)]
draw.angle=A
build=turned(draw)
