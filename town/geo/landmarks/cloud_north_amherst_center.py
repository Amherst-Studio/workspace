"""Amherst Survival Center on Sunderland Road (toa-5572): the building that stands there now (opened about 2012), a cluster of
sage board-and-batten gables round a tall skylit hall. The record's outline is that of the older building on the site.

FOUND (web): https://amherstsurvival.org/ (a photograph of the south and east faces);
https://amherstsurvival.org/wp-content/uploads/2019/11/ASC-Capital-Campaign-Report-2013.pdf (cover photograph of the same
faces in snow; a new building replaced a former restaurant). From the photographs: cladding and trim colours, dark roofs,
the recessed corner porch, windows on the south gable and east side, the taller middle part with small high windows, vents
on the gable, the sign on two posts.
MEASURED (public laser scan): every roof block, its ridge and eave heights and its extent.
SEEN (state aerials 2013 to 2025): solar panels, skylights, the flat white roof at the back, the covered walk in front,
which was longer in 2013.
MADE UP: the west and north walls and their openings, porch doors, lamps, meters, pipes, roof units. No planting.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_route9_2_common import *
from letters import sign as letters

NAME='cloud_north_amherst_center';IDS=['toa-5572'];A=20.2
SG='#9a9c79';WT='#e4e2d9';RF='#55443b';FL='#d3d3cd';BR='#46342b';DK='#4a4438';PV='#222a38'
GL=('#2b363b','#384448','#2f3a3d')
# ridge along v: (ridge u, ridge z, slope)
ES=(7.9,6.25,.56);EM=(7.8,6.55,.57);EN=(7.9,6.15,.56);MO=(-5.5,8.65,.65,.68)
def pl(r):u,z,s=r;return [(s,0,z-s*u),(-s,0,z+s*u)]

def ground(u,v):
    """Scanned ground: about level, falling away beside the west wall."""
    if u>-13.5:return .05
    T=((-20,-.5),(-16,-2.2),(-11,-2.43),(-7,-2.44),(-3,-1.75),(0,-1.15),(3,-.2))
    if v<=T[0][0]:return T[0][1]
    for (a,x),(b,y) in zip(T,T[1:]):
        if v<=b:return x+(y-x)*(v-a)/(b-a)
    return T[-1][1]

def draw(m,b,lod,pieces):
    def B(poly,planes,slot='roof_asphalt',color=RF,trim=WT,thick=.2):
        x=Body(poly,planes,slot=slot,color=color,trim=trim,thick=thick);x.cheek=('board_batten',SG);return x
    bodies=[
     B((-15.95,-8.0,-19.15,2.5),[(.32,0,7.74),(0,0,3.75)]),
     B((-8.0,5.0,-17.6,-2.2),[(0,.29,8.22),(0,-.25,3.25)]),
     B((-11.6,-.5,-14.7,-1.9),[(MO[2],0,MO[1]-MO[2]*MO[0]),(-MO[3],0,MO[1]+MO[3]*MO[0])]),
     B([(2.6,-23.05),(11.45,-23.05),(11.45,-18.7),(13.02,-18.7),(13.02,-14.6),(2.6,-14.6)],pl(ES)),
     B((2.6,12.55,-14.6,-6.0),pl(EM)),
     B((2.6,13.4,-6.0,2.15),pl(EN)),
     B([(-8.45,-2.2),(3.2,-2.2),(3.2,1.8),(8.5,1.8),(8.5,6.45),(-8.45,6.45)],[(0,0,3.9)],'roof_membrane',FL),
     B((8.5,12.55,1.8,5.25),[(0,0,2.3)],'roof_membrane','#9a9a94',thick=.14)]
    ring=[(2.9,-22.7),(9.2,-22.7),(9.2,-20.6),(11.4,-20.6),(11.4,-18.6),(12.75,-18.6),(12.75,-14.6),(12.2,-14.6),(12.2,-6.0),(13.0,-6.0),
          (13.0,1.8),(12.3,1.8),(12.3,5.0),(8.5,5.0),(8.5,6.2),(-8.2,6.2),(-8.2,2.2),(-15.6,2.2),(-15.6,-18.8),(-8.0,-18.8),(-8.0,-17.3),(2.9,-17.3)]

    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);o=[]
        um,vm=(p0[0]+p1[0])/2,(p0[1]+p1[1])/2
        def win(t,w,z0,z1,bars=(1,1)):
            x=X(t)
            if x-w/2>.12 and x+w/2<L-.12:o.append(shop(x,w,z0,z1,*bars,WT,glass=GL[int(abs(t*3+z0))%3],sill=False,depth=.11,case=WT))
        def dr(t,w=1.0,glass=False,z0=None):
            x=X(t)
            if x-w/2>.1 and x+w/2<L-.1:o.append(dict(door(x,(ground(um,vm) if z0 is None else z0)+.07,w,2.12,DK,WT,glass),nostep=True))
        if s=='S' and vm<-21.5:                                                        # the south gable
            for t in (4.9,6.8,8.6):win(t,.8,.95,2.55)
            for t in (6.8,8.6):win(t,.8,3.15,4.65)
        elif s=='S' and abs(vm+20.6)<.2:dr(10.3,1.05,True)
        elif s=='E' and abs(um-9.2)<.2:dr(-21.65,1.0)
        elif s=='E' and um>10 and vm<-14.6:
            win(-18.1,.95,1.45,2.5,(1,1));win(-16.7,.8,.9,2.5);win(-15.45,.8,.9,2.5)
        elif s=='E' and abs(um-12.2)<.2:
            for t in (-13.4,-12.55,-11.7,-9.3,-8.45,-7.6):win(t,.6,3.15,3.85,(1,0))
        elif s=='E' and um>12.5:
            win(-3.6,.6,.9,2.4);win(.2,.6,1.5,2.35,(1,0))
        elif s=='W' and um<-15:
            for t in (-16.0,-12.5,-9.0,-5.5,-1.5):win(t,.85,.9,2.4)
        elif s=='S' and vm<-18:
            for t in (-13.8,-11.0):win(t,.85,.9,2.4)
        elif s=='S' and abs(vm+17.3)<.2:
            dr(1.2,1.8,True);win(-6.0,.9,.9,2.4);win(-4.0,.9,.9,2.4);win(-2.0,.9,.9,2.4)
        elif s=='N' and abs(vm-6.2)<.2:
            dr(-5.5);win(-1.5,.9,1.2,2.5);win(3.0,.9,1.2,2.5);dr(6.5,1.2)
        elif s=='N' and um<-10:win(-13.5,.85,.9,2.4)
        elif s=='W' and um<-7 and vm>2:win(4.2,.8,1.2,2.4)

        def ex(f,Lf,ops):
            low=min(ground(*p0),ground(*p1),ground(um,vm))
            if low<-.15:bx(f,0,Lf,0,.04,low-.3,.12,'#8b877d','concrete','b')
            else:bx(f,0,Lf,0,.04,-.35,.16,'#8b877d','concrete','b')
            if lod:return
            for o_ in ops:
                c=(o_['x0']+o_['x1'])/2
                if o_.get('door'):
                    bx(f,o_['x0']-.15,o_['x1']+.15,0,.45,o_['z0']-.3,o_['z0']-.02,'#9a968c','concrete','b')
                    pack(f,c,o_['z1']+.2)
            if s in 'NS' and abs(vm+17.3)>1 and Lf>5:
                spout(f,.25,at(f.top,.25)-.25,WT)
        return dict(color=SG,slot='board_batten',ops=o,base=None,extra=ex)
    stand(m,tile(ring,[],('all',0,dict(bodies=bodies))),lod,-.35,look)
    # the ground falls away on the west: carry those walls down to it
    for (a,c) in (((-15.6,2.2),(-15.6,-18.8)),((-15.6,-18.8),(-13.0,-18.8))):
        def fn(f,L,a=a,c=c):
            g0,g1=ground(*a),ground(*c)
            n=8
            for i in range(n):
                x0,x1=L*i/n,L*(i+1)/n
                za,zb=(ground(a[0]+(c[0]-a[0])*x/L,a[1]+(c[1]-a[1])*x/L) for x in (x0,x1))
                if min(za,zb)<-.05:f.poly([(x0,0,min(za-.35,-.34)),(x1,0,min(zb-.35,-.34)),(x1,0,-.33),(x0,0,-.33)],'concrete','#8b877d')
        face(m,a,c,fn)

    # ---- porch posts and the covered walk to the road side of the gable
    for u,v in ((11.2,-22.55),):m.box(u-.11,u+.11,v-.11,v+.11,0,at_roof(ES,u),'paint',BR,'d')
    m.box(-.6,2.86,-24.2,-17.35,3.22,3.42,'paint',WT)
    if not lod:m.box(-.45,2.72,-24.05,-17.5,3.422,3.45,'roof_membrane',FL,'d')
    for u in (-.4,2.65):
        for v in (-24.0,-20.8):m.box(u-.09,u+.09,v-.09,v+.09,0,3.22,'paint',BR,'d')
    # ---- the sign on two posts beside the road side
    for v in (-15.9,-14.3):m.box(13.62,13.74,v-.06,v+.06,-.3,1.55,'paint',WT,'d')
    m.box(13.65,13.71,-15.84,-14.36,.45,1.4,'paint','#f0efea')
    for txt,zz,h,col in (('AMHERST',1.14,.14,'#b8452c'),('SURVIVAL CENTER',.88,.14,'#b8452c')):
        cap=min(h,1.32/max(1e-6,letters(Mesh(),txt,0,0,0,1.0,lod=1)))
        letters(m,txt,13.71,-15.1,zz,cap,math.pi/2,.012,'paint',col,lod=lod)

    # ---- solar panels and skylights lying on the slopes
    def lay(r,u0,u1,v0,v1,color=PV,rows=1,cols=1,lift=.09,right=None):
        def z(u):
            ru,rz=r[0],r[1];s=r[2] if u<ru or len(r)<4 else r[3];return rz-s*abs(u-ru)
        du,dv=(u1-u0)/cols,(v1-v0)/rows
        for i in range(cols):
            for j in range(rows):
                a,c,d,e=u0+i*du+.03,u0+(i+1)*du-.03,v0+j*dv+.03,v0+(j+1)*dv-.03
                m.poly([(a,d,z(a)+lift),(c,d,z(c)+lift),(c,e,z(c)+lift),(a,e,z(a)+lift)],'metal',color)
    n=lambda k:1 if lod else k
    lay(ES,8.7,11.0,-19.0,-14.9,rows=n(4),cols=n(2));lay(ES,4.2,7.1,-21.8,-16.6,rows=n(5),cols=n(2))
    lay(EM,8.6,11.2,-13.8,-6.8,rows=n(7),cols=n(2));lay(EN,8.7,11.6,-5.0,1.2,rows=n(6),cols=n(2))
    zw=lambda u:min(2.75+.32*(u+15.6),3.75)+.09
    for j in range(n(8)):
        v0=-14.0+j*10.0/n(8);v1=v0+10.0/n(8)-.06
        m.poly([(-15.0,v0,zw(-15.0)),(-12.55,v0,zw(-12.55)),(-12.55,v1,zw(-12.55)),(-15.0,v1,zw(-15.0))],'metal',PV)
    if lod:painted(m);return
    for v in (-12.4,-9.3,-6.2):
        lay(MO,-8.6,-7.3,v,v+1.3,'#dfe4e4',cols=2);lay(MO,-3.6,-2.3,v,v+1.3,'#dfe4e4',cols=2)
    for v in (-10.6,-9.7,-8.8):
        z=5.55-.25*abs(v+9.2)+.09;m.box(.6,1.9,v,v+.6,z-.1,z,'paint','#dfe4e4','d')
    # gable vents on the south face
    def vents(f,L):
        for u in (5.35,10.1):
            x=u-2.9
            bx(f,x-.32,x+.32,0,.04,3.7,4.45,WT,'paint','b')
            for k in range(5):bx(f,x-.25,x+.25,.041,.06,3.78+k*.125,3.85+k*.125,'#4d4c46','metal','b')
    face(m,(2.9,-22.7),(9.2,-22.7),vents)
    # roof units and pipes on the flat back roof
    unit(m,-4.8,.6,3.9,2.0,1.4,1.0,lod);unit(m,-6.8,1.8,3.9,1.2,1.0,.8,lod);unit(m,5.5,4.6,3.9,1.2,1.2,.6,lod)
    pipes(m,[(-2.0,3.0),(1.5,4.8),(6.8,3.0)],3.9,.55)
    painted(m)

def at_roof(r,u):return r[1]-r[2]*abs(u-r[0])-.12
def proud(m,d=.015):
    """Trim that lies in the plane of a wall (a roof edge without overhang) is moved out a little, so the two do not flicker."""
    import numpy as np
    def plane(i):
        P=np.array([m.v[k] for k in i],float);n=sum(np.cross(P[k]-P[0],P[k+1]-P[0]) for k in range(1,len(P)-1));l=np.linalg.norm(n);return P,n/l if l>1e-9 else None
    W={}
    for i,s,c,sm in m.f:
        if s in ('block','clapboard','board_batten'):
            P,n=plane(i)
            if n is not None and abs(n[2])<.01:W.setdefault(tuple(np.round(n[:2],2)),[]).append((n@P[0],P.min(0),P.max(0)))
    for j,(i,s,c,sm) in enumerate(m.f):
        if s!='paint':continue
        P,n=plane(i)
        if n is None or abs(n[2])>.01:continue
        for a,lo,hi in W.get(tuple(np.round(n[:2],2)),()):
            if abs(n@P[0]-a)<.004 and ((np.minimum(hi,P.max(0))-np.maximum(lo,P.min(0)))>-.002).all():
                k0=len(m.v);m.v.extend(tuple(p+n*d) for p in P);m.f[j]=(tuple(range(k0,k0+len(P))),s,c,sm);break
def painted(m):m.f=[(i,'paint' if s=='wood' else s,c,sm) for i,s,c,sm in m.f];proud(m)

draw.angle=A
build=turned(draw)
