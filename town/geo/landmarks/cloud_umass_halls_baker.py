"""Baker House (Baker Hall), UMass Amherst, toa-10739: a long brick residence hall of 1952 on the east hill, bent twice.

MEASURED (2015 public laser scan): slate roof with one ridge at 14.8 m and eaves at 11.6 m over the middle and both bent wings, the
 wings hipped at their ends; a cross gable over the centre of the east front, two narrower ones at the bends (ridge 14.4 m), two gabled
 stubs to the west (13.6 m); a flat brick block at 15.4 m over each bend.
MEASURED (record): the outline. SEAT: the model keeps the heights of the scan; the ground file (raised .56) reads .8 m higher than the
 scan along the walls, so the seat is 1.36. Ground in the model: about -.1 on the east, -2.7 on the west.
FOUND (umass.edu/living, Central Area page, end wall; Wikimedia Commons "Baker Hall, UMass", east front; both looked at): red brick,
 cream trim, grey slate, four floors on the east, sash windows with small panes, pediments over the pavilions, round window, main door
 with cream frame, pediment, balcony and framed window above, triple windows over it, two cream window strips with iron balconies on the
 pavilions at the bends and a door there, half-round attic windows, cream cornice, dark downpipes; on the south end wall three windows a
 floor, the door with steps, a balcony window, the name plaque BAKER and a half-round louvre on the roof.
INFERRED: the east front is the front; the north pavilion and north end mirror the south ones (without the name).
MADE UP: the west side (windows, basement row, doors), the blocks' coping, ramp and rail details, lamps.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_halls_central_common import *

NAME='cloud_umass_halls_baker';IDS=['toa-10739'];A=102;SEAT={'toa-10739':1.36}
FL=[.6+2.75*k for k in range(-1,4)]
ROW={k:(FL[k+1]+.7,FL[k+1]+2.2) for k in range(-1,4)}
ZE,ZR,HW,VR,OV=11.6,14.8,5.65,2.35,.38
SL=(ZR-ZE)/HW
BRICK,BRICK2='#ab6a5e','#9b6055'                         # lighter than Van Meter's, as in the photograph
RS,RN=(-31.9,VR),(32.7,VR)                                  # where the wing ridges meet the middle ridge
ES=((-56.1,-9.1),(-49.5,-18.1));EN=((50.0,-16.2),(56.3,-6.8))

def ground(u,v):
    t=min(1,max(0,(v+4)/12))
    if u<-31 or u>31:                                       # wings: measure across them
        J,e=(RS,mid(ES)) if u<0 else (RN,mid(EN));d=unit(J,e);c=(u-J[0])*-d[1]+(v-J[1])*d[0]
        if u<0:c=-c                                         # c > 0 is the west side of each wing
        t=min(1,max(0,(c+5)/10))
    return -.1+(-2.6)*t
def mid(e):return ((e[0][0]+e[1][0])/2,(e[0][1]+e[1][1])/2)
def unit(a,b):
    L=math.dist(a,b);return ((b[0]-a[0])/L,(b[1]-a[1])/L)

def span(m,p0,p1,cols,lod,doors=(),rows=(-1,0,1,2,3),extra=None,z1=ZE,z0=-4.0,cornice=True,ledge=True,k=0):
    L=math.dist(p0,p1)
    def gz(x):return ground(p0[0]+(p1[0]-p0[0])*x/L,p0[1]+(p1[1]-p0[1])*x/L)
    def fn(f,L):
        ops=[]
        for x,rr,w in cols:
            for r in (rows if rr is None else rr):
                a,b=ROW[r]
                if a<gz(x)+.22 or b>z1-.1:continue
                if any(abs(x-d[0])<(w+d[1])/2+.3 and a<d[3]+.5 and b>d[2] for d in doors):continue
                ops.append(W(x,a,b,w))
        ops+=[W(x,a,b,w,door=True) for x,w,a,b in doors]
        wall(f,L,z0,z1,shade(BRICK,1+.025*(k%3-1)),ops,lod)
        if cornice:eave(f,0,L,z1,lod)
        if ledge and not lod:                               # raised brick course over the ground floor
            t=0;a,b=3.42,3.6
            for x0,x1 in sorted((o['x0']-.12,o['x1']+.12) for o in ops if o['z0']<b and o['z1']>a)+[(L,L)]:
                if x0-t>.1:bx(f,t,x0,0,.035,a,b,BRICK2,'brick','b')
                t=x1
        if extra:extra(f,L,gz)
        for i,(x,y,z) in enumerate(f.v):f.v[i]=(x,y,max(z,gz(min(L,max(0,x)))-1.2))     # not deep under the slope
    face(m,p0,p1,fn)

def steps_(f,x,w,z,gz,lod=0):
    """Landing and steps from a threshold at z down to the ground, with iron rails."""
    n=max(1,round((z-gz)/.17));h=(z-gz)/n
    bx(f,x-w/2,x+w/2,0,1.2,gz-.6,z,CONC,'concrete','bd')
    for i in range(1,n):bx(f,x-w/2,x+w/2,1.2+(i-1)*.3,1.2+i*.3,gz-.6,z-i*h,STONE if i%2 else CONC,'concrete','bd')
    d1=1.2+max(0,n-1)*.3
    for t in (x-w/2+.08,x+w/2-.08):
        for d,zz in ((.15,z),(1.15,z),(d1,gz+h)):f.tube((t,-d,zz),(t,-d,zz+.95),.025,n=5,slot='metal',color=IRON,caps=False)
        f.tube((t,-.05,z+.95),(t,-1.15,z+.95),.032,n=5,slot='metal',color=IRON,caps=False)
        f.tube((t,-1.15,z+.95),(t,-d1,gz+h+.95),.032,n=5,slot='metal',color=IRON,caps=False)

def pediment(f,x,w,z,h,d=.3):
    """Small cream triangle on a cornice board."""
    bx(f,x-w/2-.08,x+w/2+.08,0,d,z,z+.1,CREAM2,'paint','b')
    a,b,c=(x-w/2,z+.1),(x+w/2,z+.1),(x,z+.1+h)
    f.poly([(a[0],-d*.6,a[1]),(b[0],-d*.6,b[1]),(c[0],-d*.6,c[1])],'paint',CREAM)
    for p,q_ in ((a,c),(c,b)):
        f.poly([(p[0],-d,p[1]+.02),(q_[0],-d,q_[1]+.02),(q_[0],-d,q_[1]+.12),(p[0],-d,p[1]+.12)],'paint',CREAM2)
        f.poly([(p[0],-d,p[1]+.12),(q_[0],-d,q_[1]+.12),(q_[0],0,q_[1]+.12),(p[0],0,p[1]+.12)],'paint',CREAM2)

def gable(f,L,zr,lod,round_=False):
    """Brick pediment with cream raking cornice over a wall of length L."""
    x=L/2;f.poly([(0,0,ZE),(L,0,ZE),(x,0,zr-.1)],'brick',BRICK)
    for p,q_ in (((-.3,ZE-.05),(x,zr+.02)),((x,zr+.02),(L+.3,ZE-.05))):
        f.poly([(p[0],-.3,p[1]-.28),(q_[0],-.3,q_[1]-.28),(q_[0],-.3,q_[1]),(p[0],-.3,p[1])],'paint',CREAM)
        if not lod:
            f.poly([(p[0],-.3,p[1]-.28),(p[0],0,p[1]-.28),(q_[0],0,q_[1]-.28),(q_[0],-.3,q_[1]-.28)],'paint',CREAM2)
            f.poly([(p[0],-.09,p[1]-.45),(q_[0],-.09,q_[1]-.45),(q_[0],-.09,q_[1]-.28),(p[0],-.09,p[1]-.28)],'paint',CREAM2)
    if round_ and not lod:
        zc=ZE+1.25;n=12
        P=[(x+.42*math.cos(2*math.pi*i/n),zc+.42*math.sin(2*math.pi*i/n)) for i in range(n)]
        O=[(x+.6*math.cos(2*math.pi*i/n),zc+.6*math.sin(2*math.pi*i/n)) for i in range(n)]
        f.poly([(a,-.02,b) for a,b in P],'glass',GL[1])
        for i in range(n):
            j=(i+1)%n;f.poly([(O[i][0],-.05,O[i][1]),(O[j][0],-.05,O[j][1]),(P[j][0],-.05,P[j][1]),(P[i][0],-.05,P[i][1])],'paint',CREAM)
        q(f,x-.02,x+.02,zc-.41,zc+.41,.035,CREAM,'paint');q(f,x-.41,x+.41,zc-.02,zc+.02,.045,CREAM,'paint')

def strips(f,xs,lod,balc=True):
    """Cream panels between the windows of a vertical strip, with an iron balcony at the second floor."""
    for x in xs:
        for r in (1,2):
            a,b=ROW[r][1]+.1,ROW[r+1][0]-.1
            if lod:q(f,x-.68,x+.68,a-.1,b+.1,.035,CREAM,'paint');continue
            q(f,x-.68,x+.68,a,b,.03,CREAM,'paint');q(f,x-.5,x+.5,a+.17,b-.17,.045,CREAM2,'paint')
        if lod:continue
        for s in (-1,1):q(f,x+s*.73-.05,x+s*.73+.05,ROW[1][0]-.1,ROW[3][1]+.1,.04,CREAM,'paint')
        if balc:balcony(f,x,1.75,ROW[1][0]-.12,.55,.95)

LETTERS={'B':[(0,0,0,1),(0,1,.7,1),(.7,1,.7,.5),(0,.5,.8,.5),(.8,.5,.8,0),(0,0,.8,0)],'A':[(0,0,.4,1),(.4,1,.8,0),(.16,.36,.64,.36)],
         'K':[(0,0,0,1),(0,.45,.75,1),(.28,.66,.8,0)],'E':[(0,0,0,1),(0,1,.75,1),(0,.5,.6,.5),(0,0,.75,0)],
         'R':[(0,0,0,1),(0,1,.75,1),(.75,1,.75,.5),(0,.5,.75,.5),(.3,.5,.8,0)]}
def plaque(f,x,z):
    bx(f,x-.82,x+.82,0,.05,z,z+.46,CREAM,'paint','b')
    for i,c in enumerate('BAKER'):
        x0=x-.66+i*.28
        for k,(a,b,e,g) in enumerate(LETTERS[c]):
            p=(x0+a*.2,z+.09+b*.28);r=(x0+e*.2,z+.09+g*.28);ux,uz=unit(p,r);nx,nz=-uz*.022,ux*.022;d=-.056-.006*k
            f.poly([(p[0]-nx,d,p[1]-nz),(r[0]-nx,d,r[1]-nz),(r[0]+nx,d,r[1]+nz),(p[0]+nx,d,p[1]+nz)],'metal',IRON)

def endwall(m,p0,p1,lod,name):
    L=math.dist(p0,p1);x=L/2
    gx=ground((p0[0]+p1[0])/2,(p0[1]+p1[1])/2);z=FL[1]+.12
    def ex(f,L,gz):
        if lod:return
        surround(f,x,1.15,z,z+2.2,.16);steps_(f,x,2.0,z,max(gz(x),gx))
        lantern(f,x+1.15,z+1.8)
        balcony(f,x,2.4,3.86,.6,.95)
        for s in (-1,1):bx(f,x+s*.74-.1,x+s*.74+.1,0,.06,3.86,ROW[1][1]+.14,CREAM,'paint','b')
        bx(f,x-.9,x+.9,0,.09,ROW[1][1]+.1,ROW[1][1]+.24,CREAM,'paint','b');bx(f,x-.13,x+.13,0,.12,ROW[1][1]+.02,ROW[1][1]+.42,CREAM2,'paint','b')
        downpipe(f,.3,gz(.3)-.1,ZE-.4);downpipe(f,L-.3,gz(L-.3)-.1,ZE-.4)
        if name:plaque(f,x+3.2,2.95)
    span(m,p0,p1,[(t,None,1.25) for t in (x-3.4,x+3.4)]+[(x,(1,2,3),1.25)],lod,[(x,1.15,z,z+2.2)],rows=(0,1,2,3),extra=ex)

def walls(m,lod):
    s0,s1=ES;n0,n1=EN
    endwall(m,s0,s1,lod,True);endwall(m,n0,n1,lod,False)
    for side,(p0,p1) in enumerate(((s1,(-31,-4.4)),((31,-3.4),n0))):   # end wings, east
        L=math.dist(p0,p1);X=bays(L,5,.6);far=0 if side==0 else 4
        def ex(f,L,gz,X=X,far=far):
            strips(f,(X[far],),lod)
            if not lod:
                for i in (1,3):downpipe(f,(X[i]+X[i+1])/2 if far==0 else (X[i]+X[i-1])/2,gz((X[i]+X[i+1])/2)-.1,ZE-.4)
        span(m,p0,p1,[(x,(0,1,2,3),1.18) for x in X],lod,extra=ex,rows=(0,1,2,3),k=side)
    # bend pavilions, east: two cream strips, a door under the inner one
    for s,p0,p1 in ((-1,(-31,-4.4),(-22.7,-4.35)),(1,(22.7,-3.5),(31,-3.4))):
        L=math.dist(p0,p1);xs=(L/2-1.9,L/2+1.9);xd=xs[1] if s<0 else xs[0];xw=xs[0] if s<0 else xs[1];z=FL[1]+.12
        def ex(f,L,gz,xs=xs,xd=xd,z=z):
            strips(f,xs,lod);gable(f,L,14.4,lod)
            if not lod:
                surround(f,xd,1.1,z,z+2.15,.15);steps_(f,xd,1.9,z,gz(xd));lantern(f,xd+1.05,z+1.8)
        span(m,p0,p1,[(xw,(0,1,2,3),1.25),(xd,(1,2,3),1.25)],lod,[(xd,1.1,z,z+2.15)],extra=ex)
    # steps in the outline
    for p0,p1 in (((-22.7,-4.35),(-22.75,-3.4)),((-6.7,-3.33),(-6.7,-4.0)),((6.5,-3.88),(6.5,-3.0)),((22.7,-2.73),(22.7,-3.5))):
        span(m,p0,p1,[],lod,cornice=False,ledge=False)
    # middle wings, east
    for p0,p1 in (((-22.75,-3.4),(-6.7,-3.33)),((6.5,-3.0),(22.7,-2.73))):
        L=math.dist(p0,p1);X=bays(L,4,.3)
        def ex(f,L,gz,X=X):
            if not lod:downpipe(f,(X[1]+X[2])/2,gz(L/2)-.1,ZE-.4)
        span(m,p0,p1,[(x,(0,1,2,3),1.9 if i==3 else 1.18) if False else (x,(0,1,2,3),1.18) for i,x in enumerate(X)],lod,extra=ex,rows=(0,1,2,3),k=1)
    centre(m,lod)
    # west side and the stubs
    def west(p0,p1,n,extra=None,doors=(),k=0):
        L=math.dist(p0,p1);span(m,p0,p1,[(x,None,1.18) for x in bays(L,n,.4)],lod,doors,extra=extra,k=k)
    def service(p0,p1,n,f_,k=0):
        L=math.dist(p0,p1);x=bays(L,n,.4)[f_];g=ground(p0[0]+(p1[0]-p0[0])*x/L,p0[1]+(p1[1]-p0[1])*x/L);z=g+.14
        def ex(f,L,gz):
            if not lod:
                surround(f,x,1.1,z,z+2.15,.14);bx(f,x-1,x+1,0,1.1,g-.5,z,CONC,'concrete','bd');lantern(f,x-1.0,z+1.8)
                downpipe(f,.5,gz(.5)-.1,ZE-.4);downpipe(f,L-.5,gz(L-.5)-.1,ZE-.4)
        west(p0,p1,n,ex,[(x,1.1,z,z+2.15)],k)
    service(n1,(33.2,8.7),7,3,1);service((-33.7,7.5),s0,7,3,2)
    span(m,(33.2,8.7),(31,8.7),[],lod);span(m,(-31.5,7.5),(-33.7,7.5),[],lod)
    west((31,8.7),(30.9,14.7),1);west((30.9,14.7),(22.4,14.6),2);west((22.4,14.6),(22.5,8.4),1)
    service((22.5,8.4),(-23.1,7.7),12,8)
    west((-23.1,7.7),(-23.1,13.7),1);west((-23.1,13.7),(-31.6,13.6),2);west((-31.6,13.6),(-31.5,7.5),1)
    for p0,p1 in (((30.9,14.7),(22.4,14.6)),((-23.1,13.7),(-31.6,13.6))):
        face(m,p0,p1,lambda f,L:gable(f,L,13.6,lod))

def centre(m,lod):
    p0,p1=(-6.7,-4.0),(6.5,-3.88);L=math.dist(p0,p1);c=L/2;z=FL[1]+.12
    def ex(f,L,gz):
        gable(f,L,ZR,lod,True)
        if lod:
            bx(f,c-1.4,c+1.4,0,.5,z+2.3,z+2.9,CREAM,'paint','bd');return
        surround(f,c,1.5,z,z+2.25,.6)
        steps_(f,c,3.2,z,gz(c));lantern(f,c-1.55,z+1.8);lantern(f,c+1.55,z+1.8)
        balcony(f,c,2.7,z+2.98,.7,.95)
        for s in (-1,1):bx(f,c+s*.77-.13,c+s*.77+.13,0,.1,z+2.98,ROW[1][1]+.25,CREAM,'paint','b')
        pediment(f,c,1.8,ROW[1][1]+.25,.45,.22)
        for r in (2,3):                                     # mullions making the triple windows
            for t in (-.4,.4):q(f,c+t-.06,c+t+.06,ROW[r][0]+.09,ROW[r][1]-.06,-.11,CREAM,'paint')
        downpipe(f,.35,gz(.35)-.1,ZE-.4);downpipe(f,L-.35,gz(L-.35)-.1,ZE-.4)
    cols=[(c-4.2,(0,1,2,3),1.3),(c+4.2,(0,1,2,3),1.18),(c,(1,),1.1),(c,(2,3),2.3)]
    span(m,p0,p1,cols,lod,[(c,1.5,z,z+2.25)],rows=(0,1,2,3),extra=ex)

def up(m,pts,slot,col):
    n=0
    for i in range(len(pts)):
        a,b=pts[i],pts[(i+1)%len(pts)];n+=a[0]*b[1]-b[0]*a[1]
    m.poly(pts if n>0 else pts[::-1],slot,col)

def roofs(m,lod):
    ds=unit(RS,mid(ES));dn=unit(RN,mid(EN));es,en=mid(ES),mid(EN)
    # the bent ridge; both ends hipped
    R=[(es[0]-ds[0]*HW,es[1]-ds[1]*HW),RS,RN,(en[0]-dn[0]*HW,en[1]-dn[1]*HW)]
    W_=HW+OV;ze=ZE-OV*SL
    ends=[(es[0]+ds[0]*OV,es[1]+ds[1]*OV),RS,RN,(en[0]+dn[0]*OV,en[1]+dn[1]*OV)]
    def side(sg):                                           # offset of the open ridge line, mitred at the bends
        nm=[];out=[]
        for p,q_ in zip(ends,ends[1:]):u=unit(p,q_);nm.append((-u[1]*sg,u[0]*sg))
        for i,p in enumerate(ends):
            a=nm[max(0,i-1)];b=nm[min(i,2)];k=1+a[0]*b[0]+a[1]*b[1]
            out.append((p[0]+(a[0]+b[0])*W_/k,p[1]+(a[1]+b[1])*W_/k))
        return out
    lo,hi=side(-1),side(1)
    for i in range(3):
        for side,col in ((lo,SLATE),(hi,SLATE2)):
            up(m,[(*side[i],ze),(*side[i+1],ze),(*R[i+1],ZR),(*R[i],ZR)],'roof_slate',col)
    for e,r in ((0,0),(3,3)):
        up(m,[(*lo[e],ze),(*hi[e],ze),(*R[r],ZR)],'roof_slate',SLATE2)
    if not lod:
        for i in range(3):m.tube((*R[i],ZR+.02),(*R[i+1],ZR+.02),.08,n=5,slot='metal',color='#6b7270')
        m.poly([(*p,ze-.02) for p in (lo+hi[::-1])[::-1]],'paint',CREAM2)
    # cross gables: (centre u, half width, face v, far v, ridge)
    for uc,hw,v0,v1,zr,dv in ((-26.85,4.15,-4.35,VR,14.4,-1),(26.85,4.15,-3.45,VR,14.4,-1),(-.1,6.6,-3.94,VR,ZR,-1),
                              (-27.35,4.25,13.65,VR,13.6,1),(26.65,4.25,14.65,VR,13.6,1)):
        sl=(zr-ZE)/hw;vf=v0+dv*.32
        for s in (-1,1):
            up(m,[(uc+s*(hw+.3),vf,ZE-.3*sl),(uc+s*(hw+.3),v1,ZE-.3*sl),(uc,v1,zr+.02),(uc,vf,zr+.02)],'roof_slate',SLATE if s<0 else SLATE2)
    # the flat brick blocks over the bends
    for u0,u1,v0,v1 in ((-32.4,-21.8,-.5,4.6),(21.9,32.55,.4,5.5)):
        m.box(u0,u1,v0,v1,12.4,15.28,'brick',BRICK2,'du')
        if not lod:m.box(u0-.1,u1+.1,v0-.1,v1+.1,15.28,15.42,'metal','#565c5c','')
        else:m.poly([(u0,v0,15.3),(u1,v0,15.3),(u1,v1,15.3),(u0,v1,15.3)],'roof_membrane','#77736c')
    if lod:return
    # half-round attic windows
    for u in (-17.5,-11,11,17.5):
        lun(m,(u-2,VR-HW),(u+2,VR-HW));lun(m,(u+2,VR+HW),(u-2,VR+HW))
    for J,e,d in ((RS,es,ds),(RN,en,dn)):
        n=(-d[1],d[0])
        for t in (.3,.68):
            c=(J[0]+(e[0]-J[0])*t,J[1]+(e[1]-J[1])*t)
            for s in (-1,1):
                o=(c[0]+n[0]*s*HW,c[1]+n[1]*s*HW);dirx=(-n[1]*s,n[0]*s)
                lun(m,(o[0]-dirx[0]*2,o[1]-dirx[1]*2),(o[0]+dirx[0]*2,o[1]+dirx[1]*2))
        o=(e[0],e[1]);dirx=(-d[1],d[0])
        lun(m,(o[0]-dirx[0]*2,o[1]-dirx[1]*2),(o[0]+dirx[0]*2,o[1]+dirx[1]*2))

def lun(m,p0,p1):
    """Half-round attic window with a curved hood on a roof slope; p0->p1 along the wall below it."""
    r=.68;d0=1.0;z0=ZE+d0*SL-.04;n=8
    d=unit(p0,p1);nx,ny=d[1],-d[0]                            # outward
    a=(p0[0]-nx*d0,p0[1]-ny*d0);b=(p1[0]-nx*d0,p1[1]-ny*d0)
    def fn(f,L):
        x=2;lunette(f,x,z0+.12,r-.14,n,.02)
        f.poly([(x+r*math.cos(math.pi*i/n),0,z0+r*math.sin(math.pi*i/n)) for i in range(n+1)],'paint',CREAM)
        R=r+.18;O=[(x+R*math.cos(math.pi*i/n),z0+R*math.sin(math.pi*i/n)) for i in range(n+1)]
        for i in range(n):
            (ax,za),(bx_,zb)=O[i],O[i+1]
            f.poly([(ax,-.14,za),(bx_,-.14,zb),(bx_,(zb-z0)/SL+.12,zb),(ax,(za-z0)/SL+.12,za)][::-1],'roof_slate',SLATE2)
            P=lambda k:(x+r*math.cos(math.pi*k/n),z0+r*math.sin(math.pi*k/n))
            f.poly([(O[i+1][0],-.14,O[i+1][1]),(O[i][0],-.14,O[i][1]),(P(i)[0],-.14,P(i)[1]),(P(i+1)[0],-.14,P(i+1)[1])],'paint',CREAM)
    face(m,a,b,fn)

def draw(m,b,lod,pieces):
    walls(m,lod);roofs(m,lod)
draw.angle=A
build=turned(draw)
