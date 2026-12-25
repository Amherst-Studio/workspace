"""Comfort Inn & Suites, Russell Street, Hadley (ma-113850_901746): a three-storey hotel of 2000 with cross gables and a low pool house.

READ (text only): the newer map gives the name; the record says three storeys, 2000. Booking pages mention an indoor pool, a fitness room, a laundry and a
 terrace. Nothing found describes the outside.
MEASURED (2015 public laser scan): long block with its ridge at 12.66 m, slope .33, eaves 9.4 m; four cross gables on the east and two on the west, 12.1 to
 12.6 m; the raised crossing at 13.6 m; the west wing, ridge 12.6 m, with its cross gable at 12.05 m; the pool house, 3.8 to 6.4 m under a sloping roof
 with hipped ends; the canopy at the south door, 10 m by 12 m, ridge 6.46 m, slope .34; the narrow roof 3.3 to 3.6 m up which goes round the ground floor.
MEASURED (record): the outline; its east side follows the cross gables, the walls between them stand 1.8 m further in, as the scan shows.
INFERRED: three floors at .4, 3.3 and 6.25 m; one window for each room, 3.9 m apart, with the heating and cooling unit under it; main door under the canopy;
 pool in the low house, whose windows are therefore large.
INVENTED: stone-coloured base, boards above, all colours, window and door shapes, round vents in the gables, lamps, posts and stone feet of the canopy,
 end doors and their steps, planters, machines, vents. The sign board is blank.
SEAT: the model keeps the heights of the scan; the game ground is .30 m lower.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_gateways import *

NAME='cloud_gateways_comfort';IDS=['ma-113850_901746'];A=-4.0;SEAT={'ma-113850_901746':-.30}
BAS='#a4937c';WAL='#d9cba9';UPP='#c5b28a';GAB='#e6dfcb';TR='#f0ece0';RF='#66615c';FR='#e9e6dc';LF='#4d5b57';GRN='#486257'
GL=('#33434a','#8d938f','#3b4f57','#2d3d45','#a39b86');F=(.42,3.3,6.25);EV=9.35
S_=.333;UW,UE,VS,VN=-5.4,12.6,-30.48,45.95;EB=13.95
XE=[(42.65,12.1,.6,3.33),(20.5,12.6,.67,3.55),(5.15,12.55,.67,3.45)];XW=[(32.3,12.5,.67,-6.54,4.5),(9.0,12.55,.67,-6.72,4.5)]
BSE=(-24.55,-13.35)

def brow(m,p0,p1,z=3.62,d=1.25,fall=.3,lod=0,ends=(1,1)):
    """Narrow roof along a wall from p0 to p1 (outside on the right), on small brackets."""
    def go(f,L):
        a,b_=(0-d*0,L+d*0);za,zb=z+.1,z-fall
        f.poly([(a,-d,zb),(b_,-d,zb),(b_,-.01,za),(a,-.01,za)],'roof_asphalt',RF)
        f.poly([(a,-d,zb-.18),(b_,-d,zb-.18),(b_,-d,zb),(a,-d,zb)],'wood',TR)
        f.poly([(b_,-d,zb-.18),(a,-d,zb-.18),(a,-.01,zb-.18),(b_,-.01,zb-.18)],'wood',shade(TR,.93))
        if ends[0]:f.poly([(a,-.01,zb-.18),(a,-d,zb-.18),(a,-d,zb),(a,-.01,za)],'wood',TR)
        if ends[1]:f.poly([(b_,-d,zb-.18),(b_,-.01,zb-.18),(b_,-.01,za),(b_,-d,zb)],'wood',TR)
    face(m,p0,p1,go)

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=ground(IDS[0],R,-.30);H=dict(slot='roof_asphalt',color=RF,trim=TR,thick=.24)
    P1=lambda *p:[*p]
    main=Body((-6.1,13.05,-30.85,46.35),[(S_,0,11.53),(-S_,0,13.79)],**H)
    bod=[main]
    for v,z,s,h in XE:bod.append(Body((4,14.4,v-h-.35,v+h+.35),[S_ and (0,s,z-s*v),(0,-s,z+s*v)],**H))
    for v,z,s,u,h in XW:bod.append(Body((u-.45,4,v-h-.35,v+h+.35),[(0,s,z-s*v),(0,-s,z+s*v)],**H))
    se=Body((-.5,14.4,-26.2,-12.4),[(0,-.45,11.1-.45*14),(0,.5,11.0+.5*24.4),(-S_,0,15.6),(.5,0,11.55)],**H)
    r1=Body((-.5,9,-28.5,-13),[(.5,0,11.55),(-.5,0,15.65),(0,.4,13.6+.4*24.5),(0,-.5,13.6-.5*18.5)],**H)
    r2=Body((4,14.4,-24.0,-14.6),[(0,.67,13.55+.67*19.3),(0,-.67,13.55-.67*19.3),(-S_,0,13.55+S_*9.2)],**H)
    bod+=[se,r1,r2]
    wing=Body((-18.95,4,-28.7,-9.45),[(0,-.331,6.28),(0,.331,18.92)],**H)
    wg=Body((-19.4,-12.9,-30.4,-19.1),[(.68,0,12.05+.68*16.6),(-.68,0,12.05-.68*16.6)],**H)
    bk=[(0,.22,10.55+.22*31.2),(0,-.4,10.9-.4*29.6)];s1=Body((-3.9,.4,-31.4,-27.6),bk,**H);s2=Body((5.6,8.95,-31.4,-27.6),bk,**H)
    s3=Body((-7.5,-3.0,-30.1,-26.6),[(0,.14,9.55+.14*29.7)],**H)
    bod+=[wing,wg,s1,s2,s3]
    pool=Body((-27.45,-18.5,-28.75,-8.6),[(S_,0,12.83),(0,.37,3.75+.37*28.2)],**H);pn=Body((-27.45,-14.4,-12.6,-7.7),[(S_,0,12.83),(-S_,0,-2.2)],**H)
    por=Body((-1.95,8.95,-43.5,-30.6),[(.337,0,5.35),(-.337,0,7.56)],**H)
    low=[pool,pn]
    Z=[]
    Z.append(('main',(UW,UE,VS,VN),0,dict(bodies=bod)))
    for i,(v,z,s,h) in enumerate(XE):Z.append((f'e{i}',(UE,EB,v-h,v+h),0,dict(bodies=bod)))
    Z.append(('e3',(UE,EB,*BSE),0,dict(bodies=bod)))
    for i,(v,z,s,u,h) in enumerate(XW):Z.append((f'w{i}',(u,UW,(27.78,4.7)[i],(36.83,13.73)[i]),0,dict(bodies=bod)))
    Z+=[('wing',(-18.5,UW,-28.3,-9.6),0,dict(bodies=bod)),('wg',(-18.95,-12.33,-29.99,-28.3),0,dict(bodies=bod)),('sb',(-7.14,-3.46,-29.66,-28.3),0,dict(bodies=bod)),
        ('sb2',(-3.46,.05,-30.98,-29.6),0,dict(bodies=bod)),('sb3',(6.0,8.5,-30.98,VS),0,dict(bodies=bod)),('sb4',(-5.4,-3.46,-30.48,-29.66),0,dict(bodies=bod)),
        ('box',(-20.2,-18.5,-22.6,-19.6),9.95,dict(par=.16)),('pool',(-27.04,-18.5,-28.37,-8.08),0,dict(bodies=low)),('low',(-18.5,-14.3,-9.6,-8.08),0,dict(bodies=low)),
        ('porch',(-1.5,8.5,-43.11,-30.98),0,dict(open=True,bodies=[por]))]
    # the outline between the cross gables on the east is wider than the walls: take the strip out
    keep=[]
    cuts=[VS]+sorted([v-h for v,_,_,h in XE]+[v+h for v,_,_,h in XE]+list(BSE))+[VN]
    for a,b_ in zip(cuts[::2],cuts[1::2]):keep.append((f'gap{a:.0f}',(UE,14.6,a,b_),0,dict(open=True,bodies=[main])))
    for i,(v,z,s,h) in enumerate(XE):keep.append((f'lip{i}',(EB,14.6,v-h,v+h),0,dict(open=True,bodies=bod)))
    keep.append(('lip3',(EB,14.6,*BSE),0,dict(open=True,bodies=bod)));keep.append(('nstrip',(-5.4,14.6,VN,47.6),0,dict(open=True,bodies=bod)))
    ZZ=tile(R,Z[:12]+Z[12:]+keep,('eave',0,dict(open=True,bodies=bod+[pool,pn])))
    def rooms(X,cs,L,w=1.75,h=1.5,fl=(0,1,2),ac=True,seed=0):
        return [shop(X(c),w,F[k]+.78,F[k]+.78+h,1,0,FR,glass=GL[(i*2+k*3+seed)%5],ac=ac,sill=False,depth=.13) for i,c in enumerate(cs) for k in fl if .2+w/2<X(c)<L-.2-w/2]
    dr=lambda x,w=1.0,glass=True,**k:door(x,F[0],w,2.15,LF,FR,glass,**k)
    CS=[VS+2.2+3.9*i for i in range(20)]
    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);n=z['name'];nn=nb['name'] if nb else None;o=[];mid=L/2;ext={}
        lowz=n in('pool','low');lo=min(p0[1],p1[1]) if s in 'EW' else min(p0[0],p1[0]);hi=lo+L
        def cs(step=3.9):
            k=max(1,round((L-.5)/step));return [lo+L*(i+.5)/k for i in range(k)]
        if n=='main' and L>1.2:
            if s in 'EW':o=rooms(X,cs(),L,fl=(0,1,2))
            elif s=='N':
                o=rooms(X,[lo+2.6,lo+L-2.6,(lo+hi)/2-2.2],L,seed=1)+[dr(X((lo+hi)/2+.9))]+[shop(X((lo+hi)/2+.9),1.2,F[k]+.5,F[k]+2.3,0,1,FR,sill=False) for k in (1,2)]
            elif s=='S':
                if lo<1.5 and hi>5:
                    o=[W(X(3.05),2.0,F[0],F[0]+2.35,door=True,frame=FR,leaf=LF,depth=.2,sill=False,head=None)]+[shop(X(3.05)+t,1.3,F[0]+.1,F[0]+2.35,0,1,FR,sill=False) for t in (-1.85,1.85)]
                    o+=[shop(X(3.05),2.6,7.0,8.7,2,0,FR,sill=False)]
                elif L>1.3:o=rooms(X,[(lo+hi)/2],L,w=min(1.75,L-.7))
        elif n in('e0','e1','e2','e3'):
            if s=='E':
                q=[lo+L*.27,lo+L*.73] if n!='e3' else [lo+L*(i+.5)/3 for i in range(3)]
                o=rooms(X,q,L,seed=int(lo)%5)
            else:o=[shop(mid,.7,F[k]+.9,F[k]+2.2,0,0,FR,sill=False,glass=GL[k]) for k in (1,2)]
        elif n in('w0','w1') and s=='W':o=rooms(X,[lo+L*(i+.5)/2 for i in range(2)],L,seed=int(lo)%5)+[shop(mid,.9,F[k]+.5,F[k]+2.3,0,1,FR,sill=False) for k in (1,2)]+[dr(mid)]
        elif n=='wing':
            if s in 'NS' and L>2:o=rooms(X,cs(),L)
            elif s=='W' and L>1.5:
                o=[shop(X(c),1.6,F[2]+.95,F[2]+2.3,1,0,FR,sill=False,glass=GL[1]) for c in cs(3.4)]
        elif n=='wg':o=rooms(X,[lo+1.75,hi-1.75],L,seed=2) if s=='S' else []
        elif n in('sb','sb2','sb3') and s=='S':o=rooms(X,[(lo+hi)/2],L,w=min(1.6,L-.6),seed=1) if L>1.2 else []
        elif n=='box' and s=='W':o=[shop(mid,1.5,F[2]+.95,F[2]+2.3,1,0,FR,sill=False,glass=GL[3])]
        elif n=='pool':
            if s=='W':o=[shop(X(c),2.5,F[0]+.45,F[0]+2.65,2,1,FR,sill=False,glass=GL[0]) for c in cs(3.4)]
            elif s=='S':o=[shop(X(c),2.4,F[0]+.45,F[0]+2.5,2,1,FR,sill=False,glass=GL[2]) for c in cs(3.6)]
            elif s=='N':o=[dr(X(lo+1.6),1.0)]+[shop(X(lo+5.2),2.4,F[0]+.45,F[0]+2.5,2,1,FR,sill=False,glass=GL[0])]
        elif n=='low' and s=='N':o=[W(X(-16.4),1.7,F[0],F[0]+2.15,door=True,frame=FR,leaf=LF,depth=.12,sill=False,head=None)]
        o=[w for w in o if w['x0']>.12 and w['x1']<L-.12]
        def dress(f,L,o):
            if lod or L<.6:return
            top=min(at(f.top,.06),at(f.top,L-.06,False));lw=at(f.low,L/2)
            ptac(f,o,'#b9b3a0')
            if top>5:
                for z in (F[1]-.1,F[2]-.12):
                    if lw<z-.4:band(f,o,z-.14,z+.06,TR,.045,'wood')
                if lw<8.9 and L>1:band(f,o,8.86,9.0,TR,.04,'wood')
                hi_=max(f.g(x)*0+at(f.top,x) for x in (L/2,))
                if hi_>11.4 and L>4 and n!='main' or n=='main' and s=='N':
                    louvre(f,L/2,1.0,hi_-1.75,hi_-.85)
                if n=='main' and s in 'EW':
                    for x in (.25,L-.25):spout(f,x,EV-.3,TR)
                if n=='main' and s=='N':lamp(f,X((lo+hi)/2+.9)+.9,2.2)
                if n in('w0','w1') and s=='W':lamp(f,mid+.85,2.2)
                if n=='wing' and s=='S' and L>4:condenser(f,.8)
                if n=='wing' and s=='N' and L>8:meter(f,.7,n=3)
            elif n=='pool' and s=='W':
                pack(f,.5,2.6);pack(f,L-.5,2.6)
            elif n=='low' and s=='N':pack(f,.75,2.4)
            if n=='main' and s=='S' and lo<1.5 and hi>5:sign(f,X(3.05),3.35,3.4,.6,'#c9c3b3',.12,TR)
        up=n not in('pool','low','box')
        return dict(color=(WAL if up else GAB),slot='clapboard',ops=o,base=((F[1]-.24,'stone',BAS) if up else (.95,'stone',BAS)),extra=dress)
    B=stand(m,ZZ,lod,-1.0,look,cope=TR,g=g)
    # ---- the narrow roof round the ground floor
    for a,b_ in zip(cuts[::2],cuts[1::2]):
        if b_-a>1.2:brow(m,(UE,a+.02),(UE,b_-.02),lod=lod,d=1.4)
    brow(m,(UE+.0,VN),(-5.4,VN),lod=lod,ends=(1,1))
    for a,b_ in ((44.4,36.85),(27.76,13.75),(4.68,-9.55)):brow(m,(UW,a),(UW,b_),lod=lod)
    brow(m,(-5.42,-9.6),(-14.28,-9.6),lod=lod);brow(m,(-12.3,-28.3),(-7.16,-28.3),lod=lod,d=1.1);brow(m,(8.52,VS),(UE,VS),lod=lod,d=1.0)
    # ---- canopy
    for u in (-1.0,8.0):
        for v in (-42.6,-36.9):
            m.box(u-.42,u+.42,v-.42,v+.42,-1.0,1.05,'stone',BAS,'d');m.box(u-.48,u+.48,v-.48,v+.48,1.05,1.15,'concrete','#cfc8b8','d')
            m.box(u-.2,u+.2,v-.2,v+.2,1.15,.337*min(u,6.55-u)+5.35-.2,'wood',TR,'du')
    if lod:return
    for v in (-42.6,-36.9):m.box(-1.0,8.0,v-.14,v+.14,4.3,4.61,'wood',TR,'')
    for u in (-1.0,8.0):m.box(u-.14,u+.14,-42.46,-37.04,4.3,4.61,'wood',TR,'')
    zb=lambda u:5.35+.337*min(u,6.557-u)-.23                                       # boarded gable of the canopy
    u0,u1,um=-1.0,8.0,3.28
    for v,sg in ((-42.7,-1),):
        P=[(u0,v,4.6),(u1,v,4.6),(u1,v,zb(u1)),(um,v,zb(um)),(u0,v,zb(u0))];m.poly(P,'clapboard',GAB);m.poly([(p[0],p[1]+.12,p[2]) for p in P[::-1]],'clapboard',GAB)
    face(m,(um-1.3,-42.71),(um+1.3,-42.71),lambda f,L:sign(f,L/2,5.25,1.9,.55,'#c9c3b3',.1,TR))
    m.box(-1.6,9.6,-31.9,-30.99,-.8,F[0]-.02,'concrete','#aaa59a','dr')
    for u in (-.2,7.6):
        for k in range(2):m.box(u-.45+k*.0,u+.45,-31.85,-31.2,F[0]-.02,.62,'concrete','#8f7f6a','d') if k==0 else m.box(u-.38,u+.38,-31.78,-31.27,.62,.95,'paint','#4f6b43','d')
    for u in (-2.6,9.4):face(m,(u-.2,-43.0),(u+.2,-43.0),lambda f,L:bollard(f,.2,.1,g(3,-43)))
    # ---- roofs
    vents(m,B,[(-1.6,v) for v in (-9,1.5,15.5,24.5,40.5)]+[(9.4,v) for v in (-8,-2,12.4,27.5,34.5)]+[(-10,-15.2),(-15.2,-14.2),(-9.2,-23.4)],.45)
    for v in (-6.0,11.8,29.0):fan(m,1.2,v,11.86,.55,.3)
draw.angle=A
build=turned(draw)
