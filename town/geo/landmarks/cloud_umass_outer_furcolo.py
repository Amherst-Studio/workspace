"""Furcolo Hall (College of Education; the former Marks Meadow school is one wing of it), UMass Amherst, toa-3637.

READ: built 1961/62, renovated in 2016 when the school building was joined to the college; an auditorium. No page read describes the
 outside, so the materials are not certain.
MEASURED (2015 public laser scan): two classroom wings with low gable roofs (ridge 6.75 m, eaves 4.42 m, a flat strip 2.4 m wide along both
 eaves, two flat-topped housings across each ridge); two many-sided halls at 7.35 m; flat link at 4.42 m; the long block at 6.6 m;
 west wing at 5.7 m with a 3.7 m block at its south end; the canopies at 3.45 m; the roof units. North of the long block the ground is
 3.7 m lower than at the entrance side, so a lower floor is open there.
MEASURED (record): the outline and the two canopies. INFERRED: one storey in the classroom wings, two over a basement in the long block.
INVENTED: brick and all colours, every window and door, bands, posts, lamps. No photograph was used.
SEAT: the model keeps the heights of the scan; the ground file (raised 0) reads 2.12 m higher, so the seat is 2.12.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_outer import *

NAME='cloud_umass_outer_furcolo';IDS=['toa-3637'];A=0
SEAT={'toa-3637':2.12}
BRICK='#a06750';BRICK2='#8d5946';TAN='#b9a78d';WHITE='#dcdcd4';CONC='#c4bfb3';FR='#4b5356';ROOF='#74787a';GL=('#33474f','#3c515a','#2d4048');FOOT=-3.95
G={0:[2.49,2.51],1:[2.51,2.17],2:[2.17,2.22,2.26,2.32,2.37,2.42,2.46,2.57,2.71,2.68,2.83,2.86],3:[2.86,2.67],4:[2.67,2.77],5:[2.77,2.76,2.68],6:[2.68,2.69,1.85],7:[1.85,2.54],8:[2.54,1.72,-0.84,-0.73],
   9:[-0.73,-0.94],10:[-0.94,-0.86,-0.86,-0.83,-0.91],11:[-0.91,-0.63],12:[-0.63,-0.77,-0.67],13:[-0.67,-0.89,-1.18,-1.43,-1.26,-1.27,-1.39,0.01],14:[0.01,-0.09,-0],15:[-0,0.2,0.4,0.71,0.58,0.81,1.05,1,1.18],
   16:[1.18,1.16],17:[1.16,1.35],18:[1.35,1.2],19:[1.2,1.46,1.49,1.41],20:[1.41,1.35],21:[1.35,1.41],22:[1.41,1.39,1.45,1.37,1.48,1.63,1.67,1.88,2.37,2.44],23:[2.44,2.53],24:[2.53,2.11,2.12,2.33,2.4,2.62],
   25:[2.62,2.67],26:[2.67,2.64],27:[2.64,2.59],28:[2.59,2.61],29:[2.61,2.54,2.44,2.44,2.5,2.55,2.53,2.56,2.61],30:[2.61,2.66],31:[2.66,2.59],32:[2.59,2.69,2.7,2.57],33:[2.57,2.6,2.63,2.61,2.63,2.63,2.63,2.63,2.65,2.65,2.7],
   34:[2.7,2.7],35:[2.7,2.74],36:[2.74,2.68],37:[2.68,2.63],38:[2.63,2.63,2.6,2.62,2.65,2.65,2.62,2.61,2.63,2.61],39:[2.61,2.6],40:[2.6,2.58],41:[2.58,2.61,2.49]}
EAVE,RZ,HALF=4.42,6.75,10.7;SL=(RZ-EAVE)/HALF
def R(a,pts):
    c,s=math.cos(math.radians(a)),math.sin(math.radians(a));return [(x*c-y*s,x*s+y*c) for x,y in pts]
def inv(a,u,v):
    c,s=math.cos(math.radians(a)),math.sin(math.radians(a));return u*c+v*s,-u*s+v*c
AN,AE,AB=2.35,-43.8,23.                                            # north wing, east wing, long block
dn=lambda u,v:inv(AN,u,v)[0]-13.2                                 # distance from the ridge line
de=lambda u,v:inv(AE,u,v)[1]-12.7
NW=[(-4.41,9.02),(-4.6,13.81),(-16.91,13.39),(-25.36,4.47),(-18.57,-1.99),(-13.9,-6.6),(-4.3,-2.45)]
NE=[(10,12.35),(10,4.9),(16.35,-2.6),(32.17,4.92),(39.51,8.03),(39.15,16.71),(33.03,22.79),(25.53,19.61)]
SPEC=[('hallw',NW,7.35,dict(top=7.47)),('halle',NE,7.33,dict(top=7.45)),
      ('north',[(-6,21),(10,21),(10,8),(30,8),(30,72),(-6,72)],EAVE,dict(top=0,roof=False)),
      ('east',[(16.35,-2.6)]+R(AE,[(21.5,9.4),(21.5,-.5)])+[(17.76,-17.69)]+R(AE,[(25.2,-6),(74,-6),(74,28),(13.6,28)]),EAVE,dict(top=0,roof=False)),
      ('low',[(-68.21,-32.63)]+R(AB,[(-67.66,-3.38),(-67.66,-13.56)])+[(-55.91,-38.46)]+R(AB,[(-60,-22),(-80,-22),(-80,-5)]),3.6,dict(top=3.72)),
      ('west',[(-68.21,-32.63)]+R(AB,[(-67.66,-3.38)])+[(-64.1,-22.15)]+R(AB,[(-60,5.5),(-60,44),(-82,44),(-82,-3.0)]),5.65,dict(top=5.77)),
      ('bar',R(AB,[(-72,-16),(-24.6,-16),(-24.6,9),(-72,9)]),6.55,dict(top=6.67))]
CAN=[[(-.75,18.3),(-28.6,17.25),(-28.5,13.95),(-.62,14.75)],[(52.8,-41.75),(44.9,-49.9),(48.73,-53.53),(56.4,-45.35)]]

def prism(m,P,z0,z1,slot,color):
    for a,c in zip(P,P[1:]+P[:1]):m.poly([(*a,z0),(*c,z0),(*c,z1),(*a,z1)],slot,color)
    m.poly([(*p,z1) for p in P],slot,color)

def draw(m,b,lod,pieces):
    ring=uv(b['ring'],A);g=slope(ring,G,2.12)
    Z=tile(ring,[(n,p,d,dict(o,top=o['top']-d) if o['top'] else dict(o)) for n,p,d,o in SPEC],('mid',EAVE,dict(top=0)))
    for z in Z:z['poly']=S.geometry.polygon.orient(max(parts(z['poly'].buffer(-.01,join_style=2).buffer(.01,join_style=2)),key=lambda p:p.area).simplify(.004))   # no hair-thin spikes
    hall_=S.union_all([z['poly'] for z in Z if z['name'].startswith('hall')]).buffer(.05)
    w3=lambda x,w,z0,z1,k=0,n=2,r=1,**o:W(x,w,z0,z1,head=None,frame=FR,glass=GL[k%3],bars=(n,r),**o)
    cans=[Polygon(p) for p in CAN]
    def look(z,nb,L,s,p0,p1,low):
        n=z['name'];o=[];ex=[];mid=((p0[0]+p1[0])/2,(p0[1]+p1[1])/2);gm=g(*mid);out=nb is None;ux,uy=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L
        at=lambda x:g(p0[0]+ux*x,p0[1]+uy*x)
        def band(f,z0,z1,d,c,slot='concrete',top=False):
            a,e=f.ends
            for x0,x1 in sorted((w['x0'],w['x1']) for w in o if w['z0']<z1 and w['z1']>z0)+[(e,e)]:
                if x0-a>.05:bx(f,a,x0,0,d,z0,z1,c,slot,'b')
                a=max(a,x1)
        def door(x,w=2.0,h=2.45,glass=True):
            zg=at(x)+.1;o[:]=[k for k in o if k['x1']<x-w/2-.12 or k['x0']>x+w/2+.12 or k['z0']>zg+h+.4]
            o.append(W(x,w,zg,zg+h,door=True,head=None,frame=FR,leaf='#3d484c',depth=.28))
            if not lod:ex.append(lambda f,L:(lamp(f,x+w/2+.4,zg+1.95),bx(f,x-w/2-.3,x+w/2+.3,0,1.5,zg-.5,zg-.02,CONC,'concrete','bd')))
        if n in('north','east','mid'):
            if not out:return None
            under=any(c.buffer(1.2).contains(Point(mid)) for c in cans) or (L<4.6 and n=='mid' and mid[1]>8)
            k_=int((L-.4)/3.1)
            if L>5.5:o=[w3(x,2.45,1.35,3.72,k,2,1) for k,x in enumerate(bays(L,k_))]
            elif L>2.4:o=[w3(L/2,min(L-1.2,1.8),1.35,3.72,1,1,1)]
            if under and L<8:o=[];door(L/2,3.2 if L>4.5 else 2.4)
            elif L>30:
                X=bays(L,k_);door(X[k_//3],1.9);door(X[-2],1.9)
            elif L>16:door(bays(L,k_)[k_//2],1.9)
            ex.append(lambda f,L:band(f,3.92,EAVE,.14,WHITE,'metal_panel'));ex.append(lambda f,L:band(f,1.1,1.24,.05,CONC))
        elif n in('hallw','halle'):
            k_=max(1,int(L/3.3))
            if L>2.2:o=[w3(x,min(2.3,L-.9),5.35,6.75,k,2,0) for k,x in enumerate(bays(L,k_))]
            if out and L>2.2:
                o+=[w3(x,min(2.3,L-.9),1.35,3.72,k+1,2,1) for k,x in enumerate(bays(L,k_))]
                if any(c.buffer(2).contains(Point(mid)) for c in cans) or (n=='halle' and s=='E' and L>8):door(bays(L,k_)[k_//2],2.2)
            def piers(f,L):
                for i in range(k_+1):
                    x=L*i/k_;x0,x1=max(f.ends[0],x-.2),min(f.ends[1],x+.2)
                    if x1-x0>.15:bx(f,x0,x1,0,.16,low,7.02,BRICK2,'brick','bdu' if lod else 'bd')
            if L>2.2:ex.append(piers)
            ex.append(lambda f,L:bx(f,f.ends[0],f.ends[1],0,.2,7.02,7.27,WHITE,'metal_panel','b'))
        elif n=='bar':
            k_=max(1,int(L/3.1));rows=((-2.25,-.45),(.95,2.75),(4.2,5.95)) if out else ((max(4.2,low+.5),5.95),)
            if not out and 5.95-rows[0][0]<1:rows=()
            if L>2.2:o=[w3(x,2.2,a,c,k+i,2,0) for k,x in enumerate(bays(L,k_)) for i,(a,c) in enumerate(rows)]
            if out and L>30:X=bays(L,k_);door(X[3],2.0);door(X[-3],2.0)
            elif out and L>14:door(bays(L,k_)[1],2.0)
            if out:ex.append(lambda f,L:(band(f,3.3,3.5,.06,CONC),band(f,.02,.22,.06,CONC) if gm<-1.5 else None))
        elif n=='west':
            k_=max(1,int(L/3.1));rows=((-2.25,-.45),(1.1,3.7)) if out else ()
            if L>2.2:o=[w3(x,2.2,a,c,k+i,2,1 if a>0 else 0) for k,x in enumerate(bays(L,k_)) for i,(a,c) in enumerate(rows)]
            if out and L>30:door(bays(L,k_)[k_//2],2.0)
            if out:ex.append(lambda f,L:(band(f,.02,.22,.06,CONC) if gm<-1.2 else None,band(f,4.6,4.8,.06,CONC)))
        elif n=='low':
            if out and L>5:
                k_=int(L/3.1);o=[w3(x,1.8,.9,2.6,k,1,0) for k,x in enumerate(bays(L,k_))]
                if L>12:
                    x=bays(L,k_)[1];zg=at(x)+.05;o=[w for w in o if abs((w['x0']+w['x1'])/2-x)>2.4]
                    ex.append(lambda f,L:rollup(f,x,2.9,zg,zg+2.8) if not lod else q(f,x-1.45,x+1.45,zg,zg+2.8,.03,'#8d9496','metal_panel'))
                elif s in 'SW':door(bays(L,k_)[0],1.1,2.2)
        if out:o[:]=clear(o,p0,p1,g,.15)
        return dict(color=BRICK if n!='low' else BRICK2,ops=o,extra=lambda f,L:[e(f,L) for e in ex] if not lod else None)
    mass(m,Z,lod,FOOT,look,deckcol='#8b8f90',cope=CONC,back=BRICK2)
    # ---- the two low gable roofs
    for name,d_,a_ in (('north',dn,AN),('east',de,AE)):
        z_=lambda u,v:RZ-SL*min(HALF,abs(d_(u,v)))
        band_=lambda lo,hi:Polygon(R(a_,[(13.2+lo,-20),(13.2+hi,-20),(13.2+hi,90),(13.2+lo,90)] if name=='north' else [(0,12.7+lo),(90,12.7+lo),(90,12.7+hi),(0,12.7+hi)]))
        for z in Z:
            if z['name']!=name:continue
            P=z['poly']
            for lo,hi in ((-HALF,0),(0,HALF)):
                flat(m,P.intersection(band_(lo,hi)),lambda u,v,s=(-1 if hi==0 else 1):RZ-SL*s*d_(u,v),'roof_asphalt',ROOF)
            for lo,hi in ((-30,-HALF),(HALF,30)):flat(m,P.intersection(band_(lo,hi)),EAVE,'roof_membrane','#8b8f90')
            C=list(S.geometry.polygon.orient(P.simplify(.02)).exterior.coords)
            for p,q_ in zip(C,C[1:]):
                L=math.dist(p,q_);ux,uy=(q_[0]-p[0])/L,(q_[1]-p[1])/L;x,y=(p[0]+q_[0])/2+uy*.15,(p[1]+q_[1])/2-ux*.15
                if hall_.contains(Point(x,y)):continue
                a,c=d_(*p),d_(*q_)
                if abs(c-a)<1e-6:T=[0,L] if abs(a)<HALF-.05 else []
                else:
                    T=sorted({0.,L}|{t for t in (L*(k-a)/(c-a) for k in (-HALF,0,HALF)) if 0<t<L});T=[t for t in T if abs(a+(c-a)*t/L)<=HALF+1e-6]
                if len(T)<2:continue
                H=[z_(p[0]+ux*t,p[1]+uy*t) for t in T];pt=lambda t,h,o_=0:(p[0]+ux*t+uy*o_,p[1]+uy*t-ux*o_,h)
                bot=[(T[0],EAVE),(T[-1],EAVE)];top=[(t,h) for t,h in zip(T,H)][::-1]
                prof=[];[prof.append(x) for x in bot+top if not prof or math.dist(prof[-1],x)>.02]
                if math.dist(prof[0],prof[-1])<.02:prof.pop()
                if len(prof)>2:m.poly([pt(*x) for x in prof],'brick',BRICK)
                if lod:continue
                for (t0,h0),(t1,h1) in zip(zip(T,H),zip(T[1:],H[1:])):
                    lo0,lo1=max(EAVE,h0-.28),max(EAVE,h1-.28)
                    if h0-lo0<.02:m.poly([pt(t0,h0,.05),pt(t1,lo1,.05),pt(t1,h1,.05)],'metal_panel',WHITE)
                    elif h1-lo1<.02:m.poly([pt(t0,lo0,.05),pt(t1,h1,.05),pt(t0,h0,.05)],'metal_panel',WHITE)
                    else:m.poly([pt(t0,lo0,.05),pt(t1,lo1,.05),pt(t1,h1,.05),pt(t0,h0,.05)],'metal_panel',WHITE)
                    m.poly([pt(t0,h0),pt(t0,h0,.05),pt(t1,h1,.05),pt(t1,h1)],'metal_panel',WHITE)
    # ---- housings across the ridges, roof units, ducts
    P_=lambda a,x0,x1,y0,y1:R(a,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)])
    for a,x0,x1,y0,y1,out in ((AN,8.1,17.4,31.0,33.6,0),(AN,8.1,17.4,53.0,55.6,0),(AE,33.0,36.6,8.0,17.0,1),(AE,58.4,61.6,8.0,17.0,1)):
        P=P_(a,x0,x1,y0,y1);prism(m,P,5.3,6.93,'metal_panel','#a7aba9')
        if lod:continue
        for i in range(4):
            p,q_=P[i],P[(i+1)%4];L=math.dist(p,q_)
            if L>5:face(m,p,q_,lambda f,L:[louvre(f,L/2+t,1.5,6.42 if abs(t)<2 else 6.1,6.82) for t in (-3.2,0,3.2)])
    U='#9fa4a4'
    for u0,u1,v0,v1,z0,z1 in ((-2.2,2.9,3.6,5.95,4.4,6.96),(8.55,9.95,6.0,8.9,4.4,6.8),(0,8.5,7.35,8.6,4.7,5.45),(3.4,4.75,2.1,6.75,4.7,5.42),(4.8,8.5,6.05,6.7,4.7,5.4),(.8,3.35,2.1,2.75,4.7,5.44)):
        prism(m,[(u0,v0),(u1,v0),(u1,v1),(u0,v1)],z0,z1,'metal_panel',U)
    if not lod:
        face(m,(-2.2,3.6),(2.9,3.6),lambda f,L:(louvre(f,1.3,1.6,5.0,6.4),louvre(f,3.6,1.6,5.0,6.4)))
        for (u,v,z) in ((-12,3,7.35),(-10,8,7.35),(28,12,7.33),(-10,-12,4.42),(4,-6,4.42)):m.tube((u,v,z),(u,v,z+.6),.16,n=8,slot='metal',color=METAL)
        for t,n_ in ((-60,-6),(-48,0),(-36,-8)):u,v=R(AB,[(t,n_)])[0];m.tube((u,v,6.55),(u,v,7.2),.3,n=10,slot='metal',color=METAL);m.tube((u,v,7.2),(u,v,7.3),.42,n=10,slot='metal',color=METAL)
    for D in ([(15.9,14.0),(18.3,8.0),(20.0,8.8),(17.7,14.2)],[(18.3,8.0),(20.6,1.9),(22.2,2.5),(20.0,8.8)]):prism(m,[D[0],D[1],D[2],D[3]],7.3,8.05,'metal_panel',U)
    # ---- canopies
    for P in CAN:
        prism(m,P,3.2,3.45,'metal_panel',WHITE)
        if lod:continue
        m.poly([(*p,3.2) for p in P[::-1]],'metal_panel','#c9c9c2')
        L=math.dist(P[0],P[1]);k=max(2,round(L/4.6))
        for (a,c),e in (((P[1],P[0]),1),((P[2],P[3]),-1)):
            for i in range(k):
                t=(i+.12)/k;u,v=a[0]+(c[0]-a[0])*t,a[1]+(c[1]-a[1])*t;w=P[3] if e>0 else P[0];ww=P[2] if e>0 else P[1]
                n_=math.dist(a,ww);u+=(ww[0]-a[0])/n_*.35;v+=(ww[1]-a[1])/n_*.35
                m.tube((u,v,g(u,v)-.4),(u,v,3.2),.075,n=8,slot='metal',color=FR,caps=False)
        flat(m,Polygon(P).buffer(-.05),lambda u,v:g(*Polygon(P).centroid.coords[0])+.05,'concrete','#b5b0a5')
    if not lod:
        for u,v,r in ((-9.5,18.9,180),(-15.5,18.7,180)):face(m,(u+1,v),(u,v),lambda f,L:bench(f,.5,.4,g(u,v)))
draw.angle=A
build=turned(draw)
