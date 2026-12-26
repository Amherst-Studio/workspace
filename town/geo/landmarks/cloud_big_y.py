"""Big Y plaza, University Drive, Amherst (toa-16870): the supermarket and the south shops.
Every main feature with its source: records/facts/amherst-big-y.json. u,v: +u is the front (to the car park), +v north.

MEASURED  laser scan of 2024: main roof 6.5 at the long edges and 6.3 in the middle; raised rear part 7.75; south block 5.7; brown sloped
          strip 5.65 to 4.75 and flat strip 4.7 along the front, parapet 6.55 behind it; end pavilion roof 5.8 behind a 7.15 parapet; dock
          houses 5.2 / 4.5 and 5.35; roof units; ground 0 in front, about -1 at the back. TWO equal portals: flat piers 7.1, between them an
          arched front band (top 9.83, radius 7.1) before a low gabled metal roof (ridge 9.71), window bars at 5.15 and 6.35, and in
          both the upper edge of a round disc 3.8 across.
SEEN      photograph of the front (2020): salmon stucco portal, tan moulded arch with a light metal cap, arched grid of glass, red disc
          with the name in white script, the two lines of letters and two stars, piers with tan cornice, narrow window and round knobs,
          red brick columns and wall with cream bands, tan band with red letters, white eaves, reddish brown shingles, tan parapet, no
          posts along the wings, carts. Aerials of 2025: white membrane on the supermarket, dark on the south block, pale metal dock
          houses, fans on the condensers.
READ      rebuilt 1998; Big Y and smaller tenants.
INFERRED  the photograph shows the SOUTH portal: its parapet ends 10 m to the left, and only there does the scanned roof step down (v=-31.2).
          The north portal is its twin (measured) and so gets the same colours and disc, but no lines of letters. Big Y is the part north of
          v=-31.2 (by size). Brick, bands and shop windows go on beyond the picture.
GUESSED   doors, sides and back, end pavilion, shops south of the picture (boards without letters).
"""
import math,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import *
from letters import sign
NAME='cloud_big_y';IDS=['toa-16870'];A=-4.75

CR='#c2a67f';CR2='#b3966e';BLK='#a99c88';SIDE='#b7ab97';WHT='#dfddd6';BRN='#6e4c46';SAL='#ba775b';KNOB='#9c5744';BRICK='#9a5642';CRM='#cbc4b4';RED='#ad1f28';BLUE='#25418f';MEM='#dcdbd5';TAR='#3f434a';FLAT='#57534e';PALE='#c3c6c3'
GLS='#33413f';STL='#9a9e9d';DK='#3b3d3e';UNIT='#a3a6a1';FOOT=-2.6;FF=-1.6

def gz(u,v):                                          # ground, from the scan
    if u>22:return .05
    if v<-75 and u>-5:return .2
    if v<-30:return -.7
    if u<-26 and v>40:return -1.05-1.05*min(1,(v-40)/20)
    return -1.05
def glass(c,w,z0,z1,n=2,h=0,**k):return W(c,w,z0,z1,bars=(n-1,h),head=None,sill=False,frame=STL,glass=GLS,depth=.12,**k)
def doors(c,g,w=2.0):return W(c,w,g+.02,g+2.55,bars=(1,0),head=None,sill=False,frame=STL,glass=GLS,depth=.25)
def edge(m,p0,p1,top,color,lod,ops=(),slot='block',foot=FOOT,base=True,cope=WHT,extra=None):
    """One wall with its openings, base course and metal edge."""
    def fn(f,L):
        O=ops(L) if callable(ops) else list(ops);wall(f,L,foot,top,color,O,lod,slot)
        if lod:return
        if base:
            g=max(gz(*p0),gz(*p1));t=0
            for a,b in [*sorted((o['x0'],o['x1']) for o in O if o['z0']<g+.75),(L,L)]:
                if a-t>.05:bx(f,t,a,0,.042,foot,g+.75,BLK,'block','bd')
                t=max(t,b)
        if cope:bx(f,0,L,0,.05,top-.2,top,cope,'metal','b')
        if cope and top in(6.55,5.75):          # the back of the roof edge and its cap
            f.poly([(L-.02,.25,top-1),(.02,.25,top-1),(.02,.25,top),(L-.02,.25,top)],slot,color);f.poly([(0,0,top),(L,0,top),(L,.25,top),(0,.25,top)],'metal',cope)
        if extra:extra(f,L)
    face(m,p0,p1,fn)
def flat(m,P,z,color=MEM,slot='roof_membrane'):m.poly([(u,v,z(u,v) if callable(z) else z) for u,v in P],slot,color)
def rect(a,b,c,d):return [(a,c),(b,c),(b,d),(a,d)]
def pu(m,u,P,color,slot='stucco',s=1):                # upright face in a plane of constant u; P=[(v,z)] seen from +u
    Q=[(u,v,z) for v,z in P];m.poly(Q if s>0 else Q[::-1],slot,color)
def pv(m,v,P,color,slot='stucco',s=-1):               # upright face in a plane of constant v; P=[(u,z)] seen from -v
    Q=[(u,v,z) for u,z in P];m.poly(Q if s<0 else Q[::-1],slot,color)
def box2(a,b,c,d):return [(a,c),(b,c),(b,d),(a,d)]
def back(f,x,z,dock=False):
    """A steel door, or a dock door with its rubber frame."""
    if dock:
        q(f,x-1.3,x+1.3,z+.1,z+2.9,.03,'#b9bab3','metal_panel')
        for s in (-1,1):bx(f,x+s*1.5-.2,x+s*1.5+.2,0,.3,z-.2,z+2.9,'#2a2c2b','metal','bd')
        bx(f,x-1.7,x+1.7,0,.3,z+2.9,z+3.3,'#2a2c2b','metal','b')
    else:
        bx(f,x-.6,x+.6,0,.05,z,z+2.22,'#6f7371','metal','bd');q(f,x-.5,x+.5,z+.04,z+2.12,.06,'#9b9d97','metal');lamp(f,x,z+2.55)

# ------------------------------------------------------------ roofs
def roofs(m,lod):
    zw=lambda u,v:6.3+.2*(-u/31.9);ze=lambda u,v:6.3+.2*(u/24.7)
    flat(m,[(-31.7,-31.2),(0,-31.2),(0,-3),(-22,-3),(-31.7,-3)],zw)
    flat(m,rect(-22,0,-3,36.5),zw)
    flat(m,[(-31.8,36.5),(-22,36.5),(0,36.5),(0,60.4),(-26.1,60.4),(-31.9,51)],zw)
    flat(m,[(0,-31.2),(24.7,-31.2),(24.7,-19.55),(23.4,-19.55),(23.4,-10.85),(24.7,-10.85),(24.7,41.0),(23.4,41.0),(23.4,49.7),(24.7,49.7),(24.7,58.8),(24.3,58.8),(24.3,60.4),(0,60.4)],ze)
    flat(m,[(-33.4,-3),(-22,-3),(-22,36.5),(-31.8,36.5),(-31.7,9.1),(-33.4,9.1)],7.75)
    for p,q_ in (((-31.8,36.5),(-31.7,9.1)),((-31.7,-3),(-22,-3)),((-22,-3),(-22,36.5)),((-22,36.5),(-31.8,36.5))):
        edge(m,p,q_,7.8,'#c9cac5',lod,slot='metal_panel',foot=6.3,base=False)
    flat(m,[(-4.1,-77),(22.7,-77.3),(22.7,-54),(24.7,-54),(24.7,-31.2),(-4.1,-31.2)],5.7,TAR)

# ------------------------------------------------------------ walls of the sides and back
def shell(m,lod):
    def doors_at(*X,z=-1.0):return lambda f,L:[back(f,x,z) for x in X]
    edge(m,(24.0,60.4),(-26.1,60.4),6.55,SIDE,lod,extra=doors_at(14,36))
    edge(m,(-26.1,60.4),(-31.9,51),6.55,SIDE,lod,extra=doors_at(5.5,z=-1.9))
    edge(m,(-31.9,51),(-31.9,42.8),6.55,SIDE,lod)
    edge(m,(-31.9,42.8),(-31.85,36.5),6.55,SIDE,lod,foot=4.45,base=False)
    edge(m,(-31.85,36.5),(-31.85,31.5),6.5,SIDE,lod,foot=4.45,base=False)
    edge(m,(-31.85,31.5),(-31.9,23.8),6.5,SIDE,lod,foot=5.15,base=False,cope=None)
    edge(m,(-31.9,23.8),(-31.8,22.8),6.5,SIDE,lod,cope=None)
    edge(m,(-31.8,22.8),(-31.7,9.1),6.5,SIDE,lod,cope=None,extra=doors_at(8))
    for p,q_ in (((-31.7,9.1),(-33.4,9.1)),((-33.4,9.1),(-33.4,-3)),((-33.4,-3),(-31.7,-3))):
        edge(m,p,q_,6.45,SIDE,lod,cope=None,extra=doors_at(3) if p[0]==-33.4 and q_[0]==-33.4 else None)
        edge(m,p,q_,7.8,'#c9cac5',lod,slot='metal_panel',foot=6.45,base=False)
    edge(m,(-31.7,-3),(-31.7,-12.9),6.55,SIDE,lod,extra=doors_at(5))
    edge(m,(-31.7,-12.9),(-31.6,-23.8),6.55,SIDE,lod,foot=5.3,base=False)
    edge(m,(-31.6,-23.8),(-31.6,-31.2),6.55,SIDE,lod)
    edge(m,(-31.6,-31.2),(-4.1,-31.2),6.55,SIDE,lod,extra=doors_at(6,19))
    edge(m,(-4.1,-31.2),(24.3,-31.2),6.55,SIDE,lod,foot=5.7,base=False)
    edge(m,(-4.1,-31.2),(-4.1,-77),5.75,SIDE,lod,extra=doors_at(8,17,28,39,z=-.7))
    edge(m,(-4.1,-77),(22.7,-77.3),5.75,SIDE,lod,extra=doors_at(9,z=.2))

# ------------------------------------------------------------ dock houses
def docks(m,lod):
    def house(P,i0,z,doors_,skip_last=True):
        for i in range(len(P)-1):
            def ext(f,L,i=i):
                if i==i0:
                    for k in doors_:back(f,L*k,.1,True)
            edge(m,P[i],P[i+1],z(i)+.05,PALE,lod,slot='metal_panel',base=False,extra=ext)
    house([(-31.9,42.8),(-37.6,42.8),(-37.6,31.5),(-39.4,31.5),(-39.4,26.8),(-33.3,23.8),(-31.9,23.8)],4,lambda i:4.5 if i<2 else 5.2,(.5,))
    flat(m,rect(-37.6,-31.85,31.5,42.8),4.5,PALE,'roof_seam')
    flat(m,[(-39.4,26.8),(-33.3,23.8),(-31.9,23.8),(-31.85,31.5),(-39.4,31.5)],5.2,PALE,'roof_seam')
    pv(m,31.5,box2(-37.6,-31.85,4.45,5.25),PALE,'metal_panel',1)
    P=[(-31.7,-12.9),(-39.9,-12.9),(-42.6,-18.9),(-31.6,-23.8)]
    house(P,2,lambda i:5.35,(.3,.7))
    flat(m,P,5.35,PALE,'roof_seam')

# ------------------------------------------------------------ front: covered walk and shop fronts
BANDS=((3.08,3.3),(2.08,2.3),(1.0,1.2))
def walk(m,v0,v1,uf,lod,par,end=False):
    """The low roof in front of the shop wall: soffit, tan band with mouldings, white eave, flat strip, shingles, and (par) the parapet."""
    h=v1-(1.6 if end else 0);e=v1-(.2 if end else 0)
    m.poly([(24.7,v0,5.65),(26.3,v0,4.76),(26.3,e,4.76),(24.7,h,5.65)],'roof_asphalt',BRN)
    if end:
        m.poly([(24.3,h,5.65),(24.7,h,5.65),(26.3,e,4.76),(24.3,e,4.76)],'roof_asphalt',BRN);flat(m,rect(24.0,uf,e,v1),4.72,FLAT)
        pv(m,h,box2(24.3,24.7,5.6,6.55),CR,s=1)
    flat(m,rect(26.3,uf,v0,e),4.72,FLAT);pu(m,uf,box2(v0,v1,3.4,4.72),CR)
    m.poly([(u,v,3.4) for u,v in rect(24.0,uf,v0,v1)][::-1],'paint',CRM)
    if par:pu(m,24.7,box2(v0,h,5.65,6.55),CR);flat(m,rect(24.3,24.7,v0,h),6.55,WHT,'metal');pu(m,24.3,box2(v0,h,6.3,6.55),WHT,'metal',-1)
    if lod:return
    m.box(uf,uf+.12,v0,v1,4.46,4.76,'metal',WHT,'l');m.box(uf,uf+.07,v0,v1,4.3,4.46,'stucco',CR,'lu');m.box(uf,uf+.035,v0,v1,4.17,4.3,'stucco',CR2,'lu')
    if par:
        m.box(24.7,24.92,v0,h,6.32,6.57,'metal',WHT,'l');m.box(24.7,24.85,v0,h,6.1,6.32,'stucco',CR,'lu');m.box(24.7,24.78,v0,h,5.88,6.1,'stucco',CR2,'lu')
        m.box(24.7,24.74,v0,h,5.62,5.74,'metal',WHT,'ld')
    n=max(1,round((v1-v0)/6))
    for i in range(n):
        v=v0+(v1-v0)*(i+.5)/n;m.box(25.6,26.0,v-.2,v+.2,3.34,3.4,'lit_glass','#e8dcae','u')

def swag(m,uf,v0,v1):                                 # the flat curved line in the tan band
    c,h=(v0+v1)/2,(v1-v0)/2;z=lambda v:3.68+.44*(1-((v-c)/h)**2)
    X=[v0+(v1-v0)*i/12 for i in range(13)]
    for a,b in zip(X,X[1:]):pu(m,uf+.012,[(a,z(a)-.035),(b,z(b)-.035),(b,z(b)),(a,z(a))],CR2)

def shop_wall(m,v0,v1,lod,ops=None):
    """Brick wall at the back of the covered walk, with cream bands and flat pilasters between the openings."""
    O=ops(v1-v0) if ops else []
    def ext(f,L):
        for z0,z1 in BANDS:
            t=0
            for a,b in [*sorted((o['x0'],o['x1']) for o in O if o['z0']<z1 and o['z1']>z0),(L,L)]:
                if a-t>.05:q(f,t,a,z0,z1,.012,CRM,'stone')
                t=max(t,b)
    edge(m,(24.0,v0),(24.0,v1),3.4,BRICK,lod,O,slot='brick',foot=FF,base=False,cope=None,extra=ext)
def shops(n,door=()):
    def fn(L):
        o=[];w=L/n
        for i,c in enumerate(bays(L,n,.0)):
            if i in door:o+=[glass(c-w*.29,w*.28,.6,3.0,2,1),doors(c,.05,1.9),glass(c+w*.29,w*.28,.6,3.0,2,1)]
            else:o.append(glass(c,w-1.3,.6,3.05,4,1))
        return o
    return fn
def carts(m,v,n):                                     # a row of shopping carts pushed together
    for i in range(n):
        y=v+.27*i;m.box(24.75,25.25,y,y+.27,.5,.9,'metal','#33373a','ufb');m.box(24.72,25.28,y-.06,y,.96,1.0,'metal','#5b2025')
        for u in (24.73,25.24):m.box(u,u+.03,y+.02,y+.05,.1,.96,'metal','#33373a','du')

S0,S1,N0,N1=-21.7,-8.7,38.8,51.9
def front(m,lod):
    for v0,v1,uf,par,end in ((-54,-31.2,27.5,0,0),(-31.2,S0,27.5,1,0),(S1,N0,27.5,1,0),(N1,60.4,27.3,1,1)):walk(m,v0,v1,uf,lod,par,end)
    pv(m,-31.2,[(24.3,5.6),(24.7,5.6),(24.7,6.55),(24.3,6.55)],CR)
    pv(m,60.4,box2(24.0,27.3,3.4,4.72),CR,s=1);pv(m,60.4,box2(24.0,24.3,4.72,6.55),CR,s=1);pu(m,24.3,box2(58.8,60.4,4.7,6.55),CR)
    shop_wall(m,-54,-35.3,lod,shops(3,(0,1,2)))
    shop_wall(m,-35.3,-31.7,lod,shops(1));shop_wall(m,-31.7,S0,lod)
    shop_wall(m,S1,-6.3,lod);shop_wall(m,-6.3,36.3,lod,shops(9));shop_wall(m,36.3,N0,lod)
    shop_wall(m,N1,60.4,lod,shops(1,(0,)))
    if lod:return
    for a,b in ((-31.9,S0-.1),(S1+.1,1.5),(28.6,N0-.1),(N1+.1,60.2)):swag(m,27.5 if a<50 else 27.3,a,b)
    for text,v in (('LOCAL & ORGANIC PRODUCT',-26.4),('SANDWICH SHOP',-3.9)):
        sign(m,text,27.5,v,3.54,.31,math.pi/2,.05,'paint',RED,'serif',lod)
    carts(m,-28.4,14)

def ribbon(P,w):                                      # a pen line of changing width: [(x,z)], [width]
    L,R=[],[]
    for i,(x,z) in enumerate(P):
        a,b=P[max(0,i-1)],P[min(len(P)-1,i+1)];d=math.hypot(b[0]-a[0],b[1]-a[1]);nx,nz=-(b[1]-a[1])/d,(b[0]-a[0])/d;k=w[i]/2
        L.append((x+nx*k,z+nz*k));R.append((x-nx*k,z-nz*k))
    return [(R[i],R[i+1],L[i+1],L[i]) for i in range(len(P)-1)]
def smooth(P,n=4):
    Q=[P[0],*P,P[-1]];o=[]
    for i in range(1,len(Q)-2):
        a,b,c,d=Q[i-1:i+3]
        for k in range(n):
            t=k/n;o.append(tuple(.5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(3*b[j]-a[j]-3*c[j]+d[j])*t**3) for j in range(len(b))))
    return o+[P[-1]]
# the name in a free running hand, unit = radius of the disc; (x,z,width)
SCRIPT=[[(-.72,.16,.05),(-.6,-.02,.12),(-.72,-.36,.13)],
        [(-.8,.1,.04),(-.62,.34,.08),(-.44,.3,.1),(-.46,.12,.08),(-.62,.0,.04),(-.44,-.04,.09),(-.4,-.22,.11),(-.54,-.38,.08),(-.8,-.42,.04)],
        [(-.24,.08,.05),(-.28,-.08,.1),(-.28,-.22,.09),(-.22,-.3,.06),(-.14,-.27,.03)],
        [(.1,.08,.05),(-.04,.08,.07),(-.11,-.08,.08),(-.05,-.2,.06),(.04,-.16,.045),(.1,-.04,.04)],
        [(.13,.1,.09),(.08,-.2,.1),(-.02,-.46,.09),(-.2,-.5,.07),(-.26,-.38,.03)],
        [(.14,.42,.04),(.21,.51,.08),(.28,.45,.11),(.27,.26,.13),(.27,.08,.12),(.37,.01,.07),(.5,.18,.05)],
        [(.68,.62,.05),(.6,.4,.14),(.46,.02,.15),(.26,-.4,.13),(.02,-.66,.09),(-.17,-.72,.07),(-.27,-.62,.05),(-.16,-.46,.04),(.1,-.33,.04),(.5,-.26,.05),(.86,-.3,.05)]]
def disc(m,u0,u1,c,z,r,lod):
    n=12 if lod else 40;P=[(c+r*math.cos(2*math.pi*i/n),z+r*math.sin(2*math.pi*i/n)) for i in range(n)]
    pu(m,u1,P,RED,'paint')
    for (a,b),(d,e) in zip(P,P[1:]+P[:1]):m.poly([(u1,a,b),(u0,a,b),(u0,d,e),(u1,d,e)],'paint','#7d1a20')
    if lod:return pu(m,u1+.02,box2(c-.62*r,c+.62*r,z-.2*r,z+.15*r),WHT,'paint')
    A=[2*math.pi*i/n for i in range(n+1)]
    for a,b in zip(A,A[1:]):pu(m,u1+.012,[(c+k*r*math.cos(t),z+k*r*math.sin(t)) for k,t in ((.9,a),(.94,a),(.94,b),(.9,b))],WHT,'paint')
    for k,s in enumerate(SCRIPT):
        Q=smooth(s)
        for T in ribbon([(x,y) for x,y,_ in Q],[w for *_,w in Q]):
            T=[(c+r*x,z+r*y) for x,y in T];mx,my=sum(x for x,_ in T)/4,sum(y for _,y in T)/4
            T.sort(key=lambda p:math.atan2(p[1]-my,p[0]-mx))
            if sum(T[i][0]*T[(i+1)%4][1]-T[(i+1)%4][0]*T[i][1] for i in range(4))>.004:pu(m,u1+.02+.004*k,T,WHT,'paint')
    pu(m,u1+.02,[(c+r*(-.2+.05*math.cos(t)),z+r*(.22+.05*math.sin(t))) for t in (2*math.pi*i/8 for i in range(8))],WHT,'paint')
def star(m,u,c,z,r):
    P=[(c+(r if i%2==0 else r*.4)*math.sin(-math.pi*i/5),z+(r if i%2==0 else r*.4)*math.cos(math.pi*i/5)) for i in range(10)]
    for i in range(10):pu(m,u,[(c,z),P[i],P[(i+1)%10]],BLUE,'paint')

def portal(m,v0,v1,uf,lod,words):
    """One arched portal between two flat-topped piers, open below on brick columns. w is measured from v0."""
    H=v1-v0;C=v0+H/2;OP=3.3;ub=23.4;a,b=C-4.35,C+4.35;up=uf+.1;SI,SP,CRW=3.95,7.5,8.8;G=3.65
    TOP,R=9.83,7.1;zc=TOP-R;arc=lambda v,r=R:zc+math.sqrt(max(r*r-(v-C)**2,0));RG=(G*G+(CRW-SP)**2)/(2*(CRW-SP));gl=lambda v:CRW-RG+math.sqrt(RG*RG-(v-C)**2)
    gab=lambda v:9.71-.31*abs(v-C);n=6 if lod else 16
    X=[C-G+2*G*i/n for i in range(n+1)];gu=uf-.14
    # wall round the glass
    pu(m,uf,box2(a,b,OP,SI),SAL)
    for p,q_ in ((a,C-G),(C+G,b)):pu(m,uf,[(p,SI),(q_,SI),(q_,arc(q_)-.1),(p,arc(p)-.1)],SAL)
    for p,q_ in zip(X,X[1:]):
        pu(m,uf,[(p,gl(p)),(q_,gl(q_)),(q_,arc(q_)-.1),(p,arc(p)-.1)],SAL)
        if not lod:m.poly([(gu,p,gl(p)),(gu,q_,gl(q_)),(uf,q_,gl(q_)),(uf,p,gl(p))],'metal',WHT)
    pu(m,gu if not lod else uf,[(C-G,SI),(C+G,SI),*[(x,gl(x)) for x in X[::-1]]],'#4a5654','glass')
    if not lod:
        m.poly([(gu,C-G,SI),(uf,C-G,SI),(uf,C+G,SI),(gu,C+G,SI)],'metal',WHT)
        pv(m,C-G,box2(gu,uf,SI,SP),WHT,'metal',1);pv(m,C+G,box2(gu,uf,SI,SP),WHT,'metal',-1)
        for i in (1,2,3):x=C-G+2*G*i/4;m.box(gu,gu+.06,x-.035,x+.035,SI,gl(x),'metal',WHT,'ldu')
        for z in (5.15,6.35,SP):m.box(gu,gu+.05,C-G,C+G,z-.035,z+.035,'metal',WHT,'lfb')
        for p,q_ in zip(X,X[1:]):pu(m,gu+.055,[(p,gl(p)-.08),(q_,gl(q_)-.08),(q_,gl(q_)),(p,gl(p))],WHT,'metal')
        for x in (C-G,C+G-.07):m.box(gu,gu+.055,x,x+.07,SI,SP,'metal',WHT,'ldu')
        m.box(uf,uf+.08,C-G-.1,C+G+.1,SI-.1,SI,'metal',WHT,'l')
    # sides, rear gable and low metal roof
    for v,s in ((a,-1),(b,1)):pv(m,v,box2(ub,uf,6.4,gab(v)),SAL,s=s)
    pu(m,ub,[(a,6.4),(b,6.4),(b,gab(b)),(C,gab(C)),(a,gab(a))],SAL,s=-1)
    e0,e1,us=C-4.75,C+4.75,uf-.45
    m.poly([(ub-.1,e0,gab(e0)),(us,e0,gab(e0)),(us,C,9.71),(ub-.1,C,9.71)],'roof_seam',PALE);m.poly([(ub-.1,C,9.71),(us,C,9.71),(us,e1,gab(e1)),(ub-.1,e1,gab(e1))],'roof_seam',PALE)
    for v,s in ((e0,-1),(e1,1)):pv(m,v,box2(ub-.1,us,gab(v)-.18,gab(v)),WHT,'metal',s)
    for p,q_ in ((e0,C),(C,e1)):pu(m,ub-.1,[(p,gab(p)-.18),(q_,gab(q_)-.18),(q_,gab(q_)),(p,gab(p))],WHT,'metal',-1)
    m.poly([(ub-.1,e0,gab(e0)-.18),(ub-.1,a,gab(e0)-.18),(us,a,gab(e0)-.18),(us,e0,gab(e0)-.18)],'metal',WHT);m.poly([(ub-.1,b,gab(e0)-.18),(ub-.1,e1,gab(e0)-.18),(us,e1,gab(e0)-.18),(us,b,gab(e0)-.18)],'metal',WHT)
    # the moulded arch
    T=math.asin(4.75/R);k=6 if lod else 18;A=[-T+2*T*i/k for i in range(k+1)];pt=lambda r,t:(C+r*math.sin(t),zc+r*math.cos(t))
    steps=((R,R-.68,.4,CR),) if lod else ((R,R-.1,.5,WHT),(R-.1,R-.36,.43,CR),(R-.36,R-.52,.28,CR2),(R-.52,R-.68,.14,CR))
    for t0,t1 in zip(A,A[1:]):
        (x0,z0),(x1,z1)=pt(R,t0),pt(R,t1);o=uf+steps[0][2]
        m.poly([(us,x0,z0),(o,x0,z0),(o,x1,z1),(us,x1,z1)],'metal',WHT)
        g0,g1=gab(x0),gab(x1);pu(m,us,[(x0,min(g0,z0)-.02),(x1,min(g1,z1)-.02),(x1,z1),(x0,z0)],CR,s=-1)
        if max(g0-z0,g1-z1)>.01:pu(m,us,[(x0,z0),(x1,z1),(x1,max(g1,z1+.002)),(x0,max(g0,z0+.002))],WHT,'metal')
        for r0,r1,p,col in steps:
            (c0,d0),(c1,d1),(e_,f_),(g_,h_)=pt(r1,t0),pt(r1,t1),pt(r0,t1),pt(r0,t0);sl='metal' if col==WHT else 'stucco'
            pu(m,uf+p,[(c0,d0),(c1,d1),(e_,f_),(g_,h_)],col,sl)
            m.poly([(uf-.02,c0,d0),(uf-.02,c1,d1),(uf+p,c1,d1),(uf+p,c0,d0)],sl,col)
    for t,s in ((-T,-1),(T,1)):
        for r0,r1,p,col in steps:
            (x0,z0),(x1,z1)=pt(r1,t),pt(r0,t);Q=[(us,x0,z0),(uf+p,x0,z0),(uf+p,x1,z1),(us,x1,z1)];m.poly(Q if s<0 else Q[::-1],'metal' if col==WHT else 'stucco',col)
        (x0,z0)=pt(R-.68,t);x1=a if s<0 else b;Q=[(us,x0,z0),(us,x1,z0),(uf,x1,z0),(uf,x0,z0)]
    # piers: stucco above, brick columns below
    for s in (-1,1):
        p0,p1=(v0+.05,a) if s<0 else (b,v1-.05);pc=(p0+p1)/2
        edge(m,(up,p0),(up,p1),6.45,SAL,lod,[W(pc-p0,.76,3.92,6.02,bars=(0,2),head=None,sill=False,frame=WHT,glass='#4a5654',depth=.1)],slot='stucco',foot=OP,base=False,cope=None)
        pv(m,p0,box2(24.1,up,OP,6.45),SAL,s=-1);pv(m,p1,box2(24.1,up,OP,6.45),SAL,s=1)
        for z0,z1,d,col in (((6.4,7.12,.3,CR),) if lod else ((6.4,6.58,.1,CR2),(6.58,6.76,.18,CR),(6.76,6.93,.27,CR2))):m.box(24.1,up+d,p0-d,p1+d,z0,z1,'stucco',col,'' if z0==6.4 else 'd')
        m.box(24.05,up+.35,p0-.35,p1+.35,6.93 if not lod else 7.1,7.13,'metal',WHT)
        for y in (p0+.02,p1-.64):
            m.box(up-.66,up-.04,y,y+.62,FF,OP,'brick',BRICK,'du')
            if lod:continue
            for z0,z1 in BANDS:m.box(up-.68,up-.02,y-.02,y+.64,z0,z1,'stone',CRM,'du' if z1>3.2 else '')
            m.add(knob(),(up,y+.31,3.62))
        if not lod:m.box(up,up+.05,pc-.44,pc+.44,3.84,3.92,'metal',WHT,'l')
    m.poly([(u,v,OP) for u,v in rect(24.0,up,v0,v1)][::-1],'paint',CRM)
    m.poly([(24.0,v0,.06),(up,v0,.06),(up,v1,.06),(24.0,v1,.06)],'concrete','#9d9b94');pu(m,up,box2(v0,v1,FF,.06),BLK,'concrete')
    shop_wall(m,v0,v1,lod,lambda L:[glass(L/2-3.0,2.2,.1,2.95,2,1),doors(L/2-.95,.06,1.7),doors(L/2+.95,.06,1.7),glass(L/2+3.0,2.2,.1,2.95,2,1)])
    # signs
    disc(m,uf-.1,uf+.34,C,6.2,1.82,lod)
    if words:
        for text,z,w,col,d in (('WORLD  CLASS  MARKET',3.99,.31,WHT,.06),('AMERICAN  FAMILY  OWNED',3.43,.33,RED,.05)):sign(m,text,uf,C,z,w,math.pi/2,d,'paint',col,'serif',lod)
        if not lod:
            for s in (-1,1):star(m,uf+.04,C+s*3.75,3.6,.2)
def knob():
    from mesh import Mesh
    k=Mesh('knob');N=8;P=[(.2*math.cos(math.pi/2*i/3),.2*math.sin(math.pi/2*i/3)) for i in range(4)]
    for (r0,h0),(r1,h1) in zip(P,P[1:]):
        for i in range(N):
            f=lambda r,h,j:(h,r*math.cos(2*math.pi*j/N),r*math.sin(2*math.pi*j/N))
            k.poly([f(r0,h0,i),f(r0,h0,i+1),f(r1,h1,i+1),f(r1,h1,i)] if r1>.001 else [f(r0,h0,i),f(r0,h0,i+1),f(r1,h1,i)],'stucco',KNOB,True)
    return k

def pavilion(m,lod):
    u0,u1,v0,v1=22.7,28.6,-77.3,-54.0;T=7.15
    edge(m,(u1,v0),(u1,v1),T,CR,lod,[glass(5.0,4.2,.6,3.0,3),doors(11.65,.05),glass(18.3,4.2,.6,3.0,3)],slot='stucco',foot=FF)
    edge(m,(u0,v0),(u1,v0),T,CR,lod,slot='stucco',foot=FF)
    pv(m,v1,box2(24.0,u1,FF,T),CR,s=1);pv(m,v1,box2(u0,24.0,5.7,T),CR,s=1)
    a,b,i=v0+.5,v1-.5,u1-.5
    pu(m,i,box2(a,b,5.8,T),SIDE,s=-1);pv(m,a,box2(u0,i,5.8,T),SIDE,s=1);pv(m,b,box2(u0,i,5.8,T),SIDE,s=-1)
    flat(m,rect(u0,i,a,b),5.8,TAR)
    flat(m,[(i,a),(u1,v0),(u1,v1),(i,b)],T,WHT,'metal');flat(m,[(u0,v0),(u1,v0),(i,a),(u0,a)],T,WHT,'metal');flat(m,[(u0,b),(i,b),(u1,v1),(u0,v1)],T,WHT,'metal')
    for y0,y1 in ((v0,a),(b,v1)):pu(m,u0,box2(y0,y1,5.7,T),CR,s=-1)
    pu(m,u0,box2(a,b,5.7,5.8),SIDE,s=-1)
    m.box(u1,u1+.08,-70.5,-60.8,4.3,6.1,'stucco',CR,'l')
    if not lod:m.box(u1,u1+.3,-69.0,-62.3,3.25,3.45,'metal',WHT,'l')

# ------------------------------------------------------------ things on the roofs
def unit(m,u,v,du,dv,z,top,lod,fan=True):
    m.box(u-du/2,u+du/2,v-dv/2,v+dv/2,z-.05,top,'metal_panel',UNIT,'d')
    if lod:return
    m.box(u-du/2-.06,u+du/2+.06,v-dv/2-.06,v+dv/2+.06,z-.05,z+.14,'metal',DK,'d')
    if fan:
        r=min(du,dv)*.28;x,y=(u,v-dv*.22) if dv>du else (u-du*.22,v)
        m.tube((x,y,top),(x,y,top+.1),r,n=8,slot='metal',color='#5d6260')
    if du>dv:m.box(u-du*.4,u+du*.4,v-dv/2-.025,v-dv/2,z+.35,top-.25,'metal','#777c79','b')
    else:m.box(u+du/2,u+du/2+.025,v-dv*.4,v+dv*.4,z+.35,top-.25,'metal','#777c79','l')
def condenser(m,u,v,du,dv,z,top,lod):
    m.box(u-du/2,u+du/2,v-dv/2,v+dv/2,z+.9,top,'metal_panel','#b4b7b2','' if not lod else 'd')
    if lod:return
    n=int(dv/1.3)
    for j in range(n):
        y=v-dv/2+dv*(j+.5)/n
        for x in (u-du*.23,u+du*.23):m.tube((x,y,top),(x,y,top+.1),.48,n=8,slot='metal',color='#4f5452')
    for x in (u-du/2+.12,u+du/2-.12):
        for y in (v-dv/2+.12,v,v+dv/2-.12):m.box(x-.07,x+.07,y-.07,y+.07,z-.05,z+.9,'metal',STL,'du')

def things(m,lod):
    unit(m,-26,51.5,2.6,7.5,6.45,9.2,lod)
    condenser(m,-20.3,27,2.6,7.6,6.43,8.8,lod);condenser(m,-16.8,27,2.6,7.6,6.4,8.8,lod);condenser(m,-20.3,17.5,2.6,6.0,6.43,8.8,lod)
    unit(m,-25.5,-13,7.6,2.4,6.46,9.2,lod)
    for u,v,du,dv,z,t in ((11,21.5,3.5,2.6,6.39,7.9),(-28,8.5,2,1.6,7.75,8.7),(18.5,47,2,1.4,6.45,7.6),(4.5,-8.5,1,3.4,6.33,7.6),(-1.5,-9,1,3,6.3,7.3)):
        unit(m,u,v,du,dv,z,t,lod)
    for u,v in ((2,-38),(5.5,-41),(2,-48),(5.5,-45),(19,-45),(11.5,-52),(1.5,-64),(9,-64),(17.7,-64)):unit(m,u,v,1.6,1.4,5.7,6.9,lod)
    unit(m,12.5,-45,5,1,5.7,6.9,lod,False)
    if lod:return
    for u,v,z in ((-29,33,7.75),(-26,31,7.75),(-26.5,21,7.75),(-26,11,7.75),(-27,2,7.75),(-20,0,6.4),(-18,-2,6.4),(-9,-3,6.35),(2,-6,6.3),(5,-4,6.33),
                  (7,-27,6.35),(9,-27,6.36),(11,-27,6.38),(19,-27,6.45),(18,55,6.45),(19,52.5,6.45),(0,40,6.3),(0,9,6.3),(-25,-18,6.45),
                  (-1,-41,5.7),(-1,-50,5.7),(10,-56,5.7),(21,-69,5.7)):
        m.tube((u,v,z-.05),(u,v,z+.45),.15,n=6,slot='metal',color='#8f9490');m.tube((u,v,z+.45),(u,v,z+.58),.26,n=6,slot='metal',color='#7e8380')

def draw(m,b,lod,pieces):
    roofs(m,lod);shell(m,lod);docks(m,lod);front(m,lod)
    portal(m,N0,N1,27.75,lod,False);portal(m,S0,S1,28.0,lod,True)
    pavilion(m,lod);things(m,lod)
draw.angle=A
build=turned(draw)
