"""University Village, ma-114964_906421: the single-storey house in the middle, between the playgrounds.
Read: the village has a community centre and playgrounds, all-electric (RFS Engineering); this outline is no apartment block in OpenStreetMap,
 two playgrounds lie beside it (OpenStreetMap).
Measured in the public laser scan of 14 May 2024: walls 22.5 x 12.4 m, ridge 7.23 m, pitch 1 in 2, eaves at 3.95 m, higher than those of the homes;
 the roof runs 1 m further down over 7.7 m of the front (eave 3.38 m); the ground is level with the floor.
Seen in the photograph from the air on the maker's page (signaturebuildingsystems.com, looked at, not copied): the west end and the north slope: lap
 siding in a warm light grey, white boards at the corners and at the height of the eaves, two small windows high in the gable, a dark double door,
 five fans of heat pumps on a white board beside it, grey shingles with one white pipe on the front slope.
Inferred: that this is the community centre; the main door under the deeper eave; the same siding all round; the size of the units.
Invented: windows and doors of the other three sides, posts, benches, bicycle rack, plants."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_newer_2_villagecommon import *
NAME,IDS='cloud_newer_2_village_906421',['ma-114964_906421']
ORIGIN=(-1481.06,-1518.01);ZERO=-44.71;A=9.22;_r,_z,g=ground(IDS[0],ORIGIN,ZERO,A);SEAT={IDS[0]:seat_of(_z,ZERO)}
E0,E1,V0,V1=-12.05,10.45,-6.35,5.95;VR,ZR=-.38,7.23;C1=C2='#a8a299';LO=-.7;P0,P1=2.35,10.1;T=.2
ze=lambda v:ZR-.5*abs(v-VR)
def draw(m,lod):
    WS[0]=6100.
    k=lambda i:hsh(i,61);big=lambda x,w,n,i:win(x,w,.75,2.75,n,k(i))
    def front(f,L,X):
        plinth(f,L,LO,.12,lod);o=[big(X(-10.0),2.1,2,1),big(X(-6.4),2.1,2,2),big(X(-2.8),2.1,2,3),big(X(.2),1.2,1,4)]
        a,b=X(8.9),X(3.5);
        if lod:clad(f,L,.12,3.72,C1,o,lod,'clapboard')
        else:
            q(f,0,a,.12,3.72,0,C1,'clapboard');weather(f,a,.12,3.72,C1,[],'clapboard',True);q(f,a,b,2.95,3.72,0,C1,'clapboard');f2=Mesh();clad(f2,L-b,.12,3.72,C1,[dict(d,x0=d['x0']-b,x1=d['x1']-b) for d in o],lod,'clapboard');f.add(f2,at=(b,0,0))
        curtain(f,a,b,.14,2.95,5,(2.3,),TR,('#46606a','#3f535c','#4c5f63'),y=.02 if not lod else -.03,lod=lod,seed=3,depth=.08,w=.09,slot='wood');bx(f,a-.12,b+.12,0,.1,2.95,3.1,TR,'paint','b')
        if not lod:doors(f,X(6.2),.14,2.0,2.2,frame=RED,d=.06)
    def back(f,L,X):
        plinth(f,L,LO,.12,lod);clad(f,L,.12,3.85,C1,[big(X(u),2.1,2,i+5) for i,u in enumerate((-9.8,-6.2,4.4))]+[win(X(-2.6),1.0,1.7,2.75,1,k(9)),win(X(-.8),1.0,1.7,2.75,1,k(10)),door(X(1.4),0,RED,z0=.14),big(X(7.9),2.1,2,11)],lod,'clapboard')
    side_(m,1,E0,E1,V1,front);side_(m,-1,E0,E1,V0,back)
    for s,u in ((-1,E0),(1,E1)):
        gablewall(m,lod,u,s,V0,V1,VR,ZR,C2,LAP,61,3.3,[]);dr=[] if s<0 else [0]
        def low(f,L):
            X=(lambda v:v-V0) if s>0 else (lambda v:V1-v);plinth(f,L,LO,.12,lod);clad(f,L,.12,3.3,C1,([big(X(-3.6),2.1,2,12+s),big(X(3.0),2.1,2,14+s)] if s>0 else [])+([door(X(-.35),0,'#3b3f42',z0=.14,gl=True)] if s>0 else []),lod,'clapboard')
            if s<0:
                a,b=X(5.35),X(3.55);q(f,a,b,.12,2.35,.02,'#34383b','paint')
                if not lod:
                    bx(f,(a+b)/2-.02,(a+b)/2+.02,0,.04,.14,2.33,'#1f2224','metal','b');[bx(f,x,x+.1,0,.05,.12,2.35,TR,'paint','bd') for x in (a-.1,b)];bx(f,a-.1,b+.1,0,.05,2.35,2.47,TR,'paint','b');bx(f,(a+b)/2+.08,(a+b)/2+.12,.02,.07,.95,1.2,'#8f8c80','metal','b')
                    bx(f,X(3.2),X(-1.0),0,.03,.7,2.75,TR,'paint','b')
                    for v,z0 in ((2.6,.75),(1.35,.75),(1.35,1.72),(.1,.75),(.1,1.72)):
                        bx(f,X(v)-.5,X(v)+.5,.14,.5,z0,z0+.88,'#c3c2ba','metal_panel','');P=[(X(v)-.08+.35*math.cos(i*math.pi/5),-.51,z0+.44+.35*math.sin(i*math.pi/5)) for i in range(10)];f.poly(P,'metal','#4b5052')
                        bx(f,X(v)-.5,X(v)+.5,.03,.45,z0-.06,z0,'#8d9291','metal','b')
                    for v in (-1.0,.85):
                        q(f,X(v)-.26,X(v)+.26,4.8,5.35,.012,GLS[0],'glass');bx(f,X(v)-.35,X(v)+.35,0,.045,5.35,5.46,TR,'paint','b');bx(f,X(v)-.38,X(v)+.38,0,.055,4.7,4.8,TR,'paint','b')
                        [bx(f,x,x+.09,0,.04,4.8,5.35,TR,'paint','bdu') for x in (X(v)-.35,X(v)+.26)];q(f,X(v)-.26,X(v)+.26,5.05,5.09,.018,TR,'paint')
        face(m,*(((u,V0),(u,V1)) if s>0 else ((u,V1),(u,V0))),low)
        if not lod:
            for v,t in ((V0,-1),(V1,1)):corner(m,u,v,s,t,.12,3.7)
    # roof: the same pitch all along, the front slope longer over the entrance
    u0,u1=E0-.48,E1+.48;R=('roof_asphalt',ROOF);a,b,c=VR-6.62,VR+6.65,VR+7.72
    m.poly([(u0,a,ze(a)),(u1,a,ze(a)),(u1,VR,ZR),(u0,VR,ZR)],*R);m.poly([(u1,b,ze(b)),(P1,b,ze(b)),(P1,c,ze(c)),(P0,c,ze(c)),(P0,b,ze(b)),(u0,b,ze(b)),(u0,VR,ZR),(u1,VR,ZR)],*R)
    for p,q_,v,s in ((u0,u1,a,1),(u0,P0,b,-1),(P1,u1,b,-1),(P0,P1,c,-1)):
        f_=[(p,v,ze(v)-T),(q_,v,ze(v)-T),(q_,v,ze(v)),(p,v,ze(v))];m.poly(f_ if s>0 else f_[::-1],'paint',TR)
        w=V0 if s>0 else V1;h=ze(v)-T;f_=[(p,v,h),(p,w,h),(q_,w,h),(q_,v,h)];m.poly(f_ if s>0 else f_[::-1],'paint',shade(TR,.92))
        if not lod:m.box(p+.02,q_-.02,*sorted((v,v-s*.11)),ze(v)-.13,ze(v)-.01,'metal',TR,'b' if s>0 else 'f')
    for u,s in ((P0,-1),(P1,1)):f_=[(u,b,ze(c)-T),(u,c,ze(c)-T),(u,c,ze(c)),(u,b,ze(b))];m.poly(f_ if s>0 else f_[::-1],'paint',TR)
    for u,s in ((u0,-1),(u1,1)):
        for v,e in ((a,1),(b,-1)):
            w=V0 if e>0 else V1;f_=[(u,v,ze(v)-T),(u,w,ze(v)-T),(u,w,ze(w)-T),(u,VR,ZR-T),(u,VR,ZR),(u,v,ze(v))];m.poly(f_ if s*e>0 else f_[::-1],'paint',TR);i=u-s*.48;f_=[(u,v,ze(v)-T),(i,v,ze(v)-T),(i,VR,ZR-T),(u,VR,ZR-T)];m.poly(f_ if s*e>0 else f_[::-1],'paint',shade(TR,.9))
    for u in (P0+.3,4.15,8.3,P1-.3):m.box(u-.1,u+.1,c-.45,c-.25,LO,ze(c)-T,'paint',TR,'du')
    m.box(P0-.2,P1+.2,V1+.003,c+.5,LO,.12,'concrete',CONC,'df')
    if lod:return
    roofwear(m,u0,u1,VR,ZR,6.6,ROOF);worn(m,P0-.2,P1+.2,V1+.01,c+.5,.12,9)
    for s in (1,-1):f_=[(u0+.3,VR+s*.2,ZR-.05),(u1-.3,VR+s*.2,ZR-.05),(u1-.3,VR,ZR+.05),(u0+.3,VR,ZR+.05)];m.poly(f_[::-1] if s>0 else f_,'roof_asphalt',shade(ROOF,.85))
    for u,v,s in ((E0+.35,V1,1),(P1+.2,V1,1),(E0+.35,V0,-1),(E1-.35,V0,-1)):spout(m,u,v,s,ze(b)-.02)
    lantern(m,9.25,V1,1);lantern(m,3.2,V1,1);lantern(m,2.1,V0,-1);vents(m,[(-4.6,2.2)],[],VR,ZR);slab(m,.6,2.2,V0,-1,1.6,.1,g,step=False);m.box(E1+.003,E1+1.7,-1.2,.5,LO,.1,'concrete',CONC,'dl')
    for u in (9.4,2.9):                                                    # benches under the eave
        m.box(u-.55,u+.55,V1+.3,V1+.7,.52,.58,'wood','#7c6a55','');[m.box(u+i-.04,u+i+.04,V1+.33,V1+.67,.12,.52,'metal',DK,'du') for i in (-.45,.45)]
    for i in range(4):                                                     # bicycle rack beside the entrance
        u=-1.6-i*.8;z=g(u,8.2);m.tube((u,7.8,z-.1),(u,7.8,z+.8),.025,n=5,slot='metal',color='#8d9291',caps=False);m.tube((u,8.6,z-.1),(u,8.6,z+.8),.025,n=5,slot='metal',color='#8d9291',caps=False);m.tube((u,7.8,z+.8),(u,8.6,z+.8),.025,n=5,slot='metal',color='#8d9291')
        if i!=1:bike(m,u+.14,8.2,z,math.pi/2+.08*(i-1),STUFF[(i*2+1)%7])
    for u in (1.7,10.7):pot(m,u,c+.1,g(u,c),int(u),.3)
build=placed(draw,A)
