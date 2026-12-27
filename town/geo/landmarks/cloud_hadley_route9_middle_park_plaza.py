"""Hadley Park Plaza, the office building with the square cupola off Russell Street, Hadley (ma-111752_900132).

MEASURED  2015 laser scan in a frame turned 6 degrees: one long hip roof (ridge 11, eaves about 6.2), a shallower north slope in
          the middle, a gabled entry bay on the north (ridge 8.7), the square cupola (top 14.8). The scan and the aerials put the
          roof about 1.8 m west and 0.5 m south of the footprint ring, so the building is set where the scan has it. Ground: the
          south parking lot lies about 1.3 m under the floor.
FOUND     Looked at only, no pixel used: MassGIS aerials 2021 and 2025 (dark grey shingles, cupola, walks on both long sides);
          listings name the property Hadley Park Plaza, offices with a lower level.
INFERRED  The bay under the cupola is the main entrance.
MADE UP   Everything on the walls: no photograph of this building could be had. Pale clapboards, windows, doors, cupola louvres
          and the sign's place.
"""
import math,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_hadley_route9_middle_safety import turned,face,q,bx,gwall,windows,holes_of,doorway,slab,band,casing,lamp,louvre,downpipe_
from letters import sign

NAME='cloud_hadley_route9_middle_park_plaza';IDS=['ma-111752_900132']
SID='#bcbab0';TRIM='#d6d4cd';ROOF='#56595c';CONC='#96938b';DOOR_GL='#2c3940'
DU,DV=-1.8,-.5                       # footprint ring -> where the scan and aerials have the building
FOOT=-1.45;ZR=11.0
RW,RE=-18.0,17.5                      # ridge ends; the ridge runs a little askew of the walls
def VR(u):return -.3+(max(RW,min(RE,u))-RW)/(RE-RW)*.9

def P(u,v,z):return (u+DU,v+DV,z)

def planes():
    """The roof, as planes in ring coordinates, each counter-clockwise from above."""
    A,B=(RW,VR(RW),ZR),(RE,VR(RE),ZR);a,b=(-6.3,VR(-6.3),ZR),(5.0,VR(5.0),ZR)
    SW,SE,NW,NE=(-24.2,-8,6.2),(24.7,-7,6.1),(-24.2,6.5,6.2),(24.7,6.5,6.1)
    return [[SW,SE,B],[SW,B,A],[SE,NE,B],[NW,SW,A],[a,A,NW,(-13.4,6.5,6.2)],[b,a,(-13.4,7.9,6.4),(13.3,7.9,6.4)],[B,b,(13.3,6.5,6.2),NE]]

def H(u,v):
    """Height of the roof over a point of the plan (lowest plane there)."""
    best=99
    for pl in planes():
        for i in range(1,len(pl)-1):
            (ax,ay,az),(bx_,by,bz),(cx,cy,cz)=pl[0],pl[i],pl[i+1]
            d=(by-cy)*(ax-cx)+(cx-bx_)*(ay-cy)
            if abs(d)<1e-6:continue
            s=((by-cy)*(u-cx)+(cx-bx_)*(v-cy))/d;t=((cy-ay)*(u-cx)+(ax-cx)*(v-cy))/d
            if min(s,t,1-s-t)>-1e-6:best=min(best,s*az+t*bz+(1-s-t)*cz)
    return best if best<99 else 6.2

def wall(m,p0,p1,wins,lod,doors=(),top=None,extra=None,foot=FOOT):
    def fn(f,L):
        n=max(1,int(L/.5))
        def zt(x):
            if top:return top
            u=p0[0]+(p1[0]-p0[0])*x/L;v=p0[1]+(p1[1]-p0[1])*x/L
            return min(7.6,H(u,v)-.14)
        out=[(L*i/n,zt(L*i/n)) for i in range(n,-1,-1)]
        ws=[w for w in wins if w[0]-w[1]/2>.25 and w[0]+w[1]/2<L-.25 and w[3]<min(zt(w[0]-w[1]/2),zt(w[0]+w[1]/2))-.2]
        gwall(f,[(0,foot),(L,foot),*out],SID,holes_of(ws)+[(x-w/2,x+w/2,z0,z1) for x,w,z0,z1,k in doors])
        windows(f,SID,ws,lod,trim=TRIM,frame=TRIM,depth=.12)
        for x,w,z0,z1,k in doors:doorway(f,x,w,z0,z1,lod,.22,frame=TRIM,leaves=k,color=SID,trim=TRIM)
        if extra:extra(f,L)
        if lod:return
        bx(f,0,.15,0,.045,foot,zt(0)-.04,TRIM,'wood','b');bx(f,L-.15,L,0,.045,foot,zt(L)-.04,TRIM,'wood','b')
    face(m,(p0[0]+DU,p0[1]+DV),(p1[0]+DU,p1[1]+DV),fn)

def bays(L,step=2.7):
    n=max(1,int((L-1.0)/step));return [L/2+(i-(n-1)/2)*(L-1.0)/n for i in range(n)]
def two(xs,w=1.05):return [(x,w,.95,2.45,1,1) for x in xs]+[(x,w,4.1,5.5,1,1) for x in xs]
def cellar(xs):return [(x,1.0,-.95,-.2,1,0) for x in xs]

def walls(m,lod):
    # north side and its entry bay
    wall(m,(-12.6,5.9),(-23.6,5.9),two(bays(11.0)),lod)
    wall(m,(-12.6,7.1),(-12.6,5.9),[],lod,top=6.1)
    wall(m,(-4.1,7.1),(-12.6,7.1),two(bays(8.5)),lod,top=6.65)
    wall(m,(-4.1,9.4),(-4.1,7.1),[],lod,top=6.3)
    def entry(f,L):
        c=L/2
        gwall(f,[(0,6.3),(L,6.3),(c,8.5)],SID,[(c-.45,c+.45,6.55,7.35)])
        windows(f,SID,[(c,.9,6.55,7.35,1,0)],lod,trim=TRIM,frame=TRIM,depth=.1)
        bx(f,c-2.6,c+2.6,.0,.07,5.72,6.28,'#31473c','paint','b')
        sign(f,'HADLEY PARK PLAZA',c,-.07,5.86,.3,0,.01,'paint','#e4e1d6',lod=lod)
        slab(f,[(c-1.9,-1.5,3.0),(c+1.9,-1.5,3.0),(c+1.9,0,3.45),(c-1.9,0,3.45)],'roof_asphalt',ROOF,.14,TRIM,lod)
        band(f,(c-1.9,-1.5,3.0),(c+1.9,-1.5,3.0),.18,TRIM)
        if lod:return
        for x in (c-1.75,c+1.75):bx(f,x-.08,x+.08,1.25,1.41,-.2,2.85,TRIM,'wood','')
        bx(f,c-1.9,c+1.9,0,1.6,-.6,.5,CONC,'concrete','b')
        lamp(f,c-1.6,2.3);lamp(f,c+1.6,2.3)
    wall(m,(3.8,9.4),(-4.1,9.4),[(1.3,1.0,1.3,2.6,1,1),(6.6,1.0,1.3,2.6,1,1),(1.3,1.0,4.1,5.3,1,1),(3.95,1.7,4.1,5.3,3,1),(6.6,1.0,4.1,5.3,1,1)],
         lod,doors=[(3.95,2.0,.5,2.9,2)],top=6.3,extra=entry,foot=-.5)
    wall(m,(3.8,7.4),(3.8,9.4),[],lod,top=6.3)
    wall(m,(12.5,7.4),(3.8,7.4),two(bays(8.7)),lod,top=6.5)
    wall(m,(12.5,6.2),(12.5,7.4),[],lod,top=6.3)
    wall(m,(24.1,6.2),(12.5,6.2),two(bays(11.6)),lod)
    # east end
    wall(m,(24.1,-6.3),(24.1,6.2),two(bays(12.5,2.9))+cellar(bays(12.5,2.9)[:2]),lod)
    wall(m,(12.6,-6.3),(24.1,-6.3),two(bays(11.5))+cellar(bays(11.5)),lod)
    wall(m,(12.6,-7.4),(12.6,-6.3),[],lod)
    # south side: the floor stands clear of the lot, so there is a lower row of windows
    L=36.2;dx=25.45;xs=[x for x in bays(L) if abs(x-dx)>1.9]
    def south(f,L):
        slab(f,[(dx-1.6,-1.3,1.45),(dx+1.6,-1.3,1.45),(dx+1.6,0,1.85),(dx-1.6,0,1.85)],'roof_asphalt',ROOF,.12,TRIM,lod)
        band(f,(dx-1.6,-1.3,1.45),(dx+1.6,-1.3,1.45),.16,TRIM)
        if lod:return
        for x in (dx-1.45,dx+1.45):bx(f,x-.07,x+.07,1.05,1.19,-1.45,1.3,TRIM,'wood','')
        lamp(f,dx+1.2,.9)
        for x in (6.0,18.0,31.0):downpipe_(f,x+.6,6.0,FOOT)
    wall(m,(-23.6,-7.4),(12.6,-7.4),two(xs)+cellar(xs),lod,doors=[(dx,1.8,-1.35,1.05,2)],extra=south)
    # west end: the ground rises here to about the sills
    ws=bays(13.3,2.9)
    wall(m,(-23.6,5.9),(-23.6,-7.4),[(x,1.05,4.1,5.5,1,1) for x in ws]+[(x,1.05,1.75,2.7,1,0) for x in ws],lod)

def roof(m,lod):
    def pl(pts):
        # The north slopes and the entry are laid out from the opposite eave.
        area=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(pts,pts[1:]+pts[:1]))
        slab(m,pts if area>0 else pts[::-1],'roof_asphalt',ROOF,.14,TRIM,lod)
    for q_ in planes():pl([P(*p) for p in q_])
    a,b=P(-6.3,VR(-6.3),ZR),P(5.0,VR(5.0),ZR)
    m.poly([a,P(-13.4,7.9,6.4),P(-13.4,6.5,6.2)],'roof_asphalt',ROOF)
    m.poly([b,P(13.3,6.5,6.2),P(13.3,7.9,6.4)],'roof_asphalt',ROOF)
    SW,SE,NE=P(-24.2,-8,6.2),P(24.7,-7,6.1),P(24.7,6.5,6.1)
    for p,r in ((SW,SE),(SE,NE),(NE,P(13.3,6.5,6.2)),(P(13.3,7.9,6.4),P(-13.4,7.9,6.4)),(P(-13.4,6.5,6.2),P(-24.2,6.5,6.2)),(P(-24.2,6.5,6.2),SW)):
        band(m,p,r,.24,TRIM)
    # entry gable
    c,zt=-.15,8.7
    pl([P(-4.5,9.9,6.4),P(c,9.9,zt),P(c,3.4,zt),P(-4.5,3.4,6.4)])
    pl([P(c,9.9,zt),P(4.2,9.9,6.4),P(4.2,3.4,6.4),P(c,3.4,zt)])
    band(m,P(c,9.9,zt),P(-4.5,9.9,6.4),.24,TRIM);band(m,P(4.2,9.9,6.4),P(c,9.9,zt),.24,TRIM)
    band(m,P(-4.5,9.9,6.4),P(-4.5,7.1,6.4),.2,TRIM);band(m,P(4.2,7.4,6.4),P(4.2,9.9,6.4),.2,TRIM)

def cupola(m,lod):
    cu,cv,h=-.4,-.4,2.05
    C=[(cu-h,cv-h),(cu+h,cv-h),(cu+h,cv+h),(cu-h,cv+h)]
    for i in range(4):
        p0,p1=C[i],C[(i+1)%4]
        def fn(f,L):
            gwall(f,[(0,8.2),(L,8.2),(L,13.25),(0,13.25)],SID)
            for x in (L/2-.8,L/2+.8):
                q(f,x-.45,x+.45,11.55,12.75,.012,'#3a3d3e','wood')
                if not lod:
                    casing(f,x-.45,x+.45,11.55,12.75,TRIM,.1,.05)
                    for k in range(5):bx(f,x-.45,x+.45,.012,.045,11.65+k*.22,11.75+k*.22,'#8a8a83','wood','b')
            if not lod:
                bx(f,0,.16,0,.05,8.2,13.05,TRIM,'wood','b');bx(f,L-.16,L,0,.05,8.2,13.05,TRIM,'wood','b')
                bx(f,0,L,0,.07,13.05,13.25,TRIM,'wood','b')
        face(m,(p0[0]+DU,p0[1]+DV),(p1[0]+DU,p1[1]+DV),fn)
    e=h+.35
    E=[P(cu-e,cv-e,13.25),P(cu+e,cv-e,13.25),P(cu+e,cv+e,13.25),P(cu-e,cv+e,13.25)];T=P(cu,cv,14.85)
    m.poly(E[::-1],'wood',TRIM)
    for i in range(4):
        m.poly([E[i],E[(i+1)%4],T],'roof_asphalt',ROOF);band(m,E[i],E[(i+1)%4],.12,TRIM)
    if not lod:m.tube(P(cu,cv,14.75),P(cu,cv,15.3),.04,n=6,slot='metal',color='#55585a')

def draw(m,b,lod,pieces):walls(m,lod);roof(m,lod);cupola(m,lod)
draw.angle=6.0
build=turned(draw)
