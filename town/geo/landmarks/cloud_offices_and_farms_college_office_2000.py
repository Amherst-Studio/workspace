"""Long bent office at the north end of the Research Drive park, off Old Belchertown Road, Amherst (toa-15938, built 2000).

FOUND (out/research/toa-15938.md): the state's public aerials of 2021 and 2023 show a grey asphalt-shingle roof with hips at both ends, a wider
 middle block, two small gable dormers on the south-east, a broad cross gable on the north-west, the car park and concrete walk on the
 south-east, and paved pads at both ends. No picture of any wall was found: the look of every wall is LOOKS UNPROVEN.
MEASURED (public laser scan): one eave height (3.38 m) and one pitch (0.755) on the whole building; the three arms are 10.8 m wide with
 ridges at 7.46 m and turn at 100, 56 and 13 degrees; the middle block is 13.8 x 24.3 m with its ridge at 8.58 m; the cross gable reaches
 7.2 m, the dormers 6.8 m, the small gable over the entrance 5.2 m. Walls follow the record's outline, except that its slanting south-east wall of the middle block is straight here
 (the scan's eave is straight).
INFERRED: the main entrance in the middle of the south-east side (the walk widens there), set in under the eave where the outline has a
 notch; a door at each end pad and where the walk begins and ends.
MADE UP: the grey-blue clapboard and cream trim, every window and door, the lamps, plaque, downpipes and outdoor units.
"""
import math,os,sys
import shapely as S
from shapely.geometry import Polygon,Point,box
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import *
from cloud_common import flat,parts
from letters import sign as letters

NAME='cloud_offices_and_farms_college_office_2000';IDS=['toa-15938']
SID='#8796a0';SID_END='#83929c';TRIM='#e6e3d8';ROOF='#85847f';CONC='#a5a198';BLK='#26282a';GL='#33444c';LEAF='#5d3b34';UNIT='#d5d6d1'
E,K,OVER,FOOT,AXIS=3.38,.755,.3,-1.2,55.8

# ------------------------------------------------------------ the roof: every part is a hip or gable roof of its own, the highest one wins
def plane(a,b):
    """Roof plane rising K per metre inward from the wall line a->b (inside on the left): z = p*u + q*v + r."""
    L=math.dist(a,b);nx,ny=-(b[1]-a[1])/L,(b[0]-a[0])/L
    return (K*nx,K*ny,E-K*(nx*a[0]+ny*a[1]))
def shift(a,b,d=OVER):
    """The wall line moved outward by d."""
    L=math.dist(a,b);x,y=(b[1]-a[1])/L*d,-(b[0]-a[0])/L*d
    return ((a[0]+x,a[1]+y),(b[0]+x,b[1]+y))
def cross(l,m):
    (a,b),(c,d)=l,m;r=(b[0]-a[0],b[1]-a[1]);s=(d[0]-c[0],d[1]-c[1])
    t=((c[0]-a[0])*s[1]-(c[1]-a[1])*s[0])/(r[0]*s[1]-r[1]*s[0])
    return (a[0]+r[0]*t,a[1]+r[1]*t)
def below(P,f):
    """The part of polygon P where f(u,v)=p*u+q*v+r <= 0."""
    p,q_,r=f;n=math.hypot(p,q_)
    if n<1e-9:return P if r<=0 else Polygon()
    x,y=-r*p/n**2,-r*q_/n**2;ux,uy=p/n,q_/n;R=200
    H=Polygon([(x-uy*R,y+ux*R),(x+uy*R,y-ux*R),(x+uy*R-ux*R,y-ux*R-uy*R),(x-uy*R-ux*R,y+ux*R-uy*R)])
    return P.intersection(H)
minus=lambda a,b:(a[0]-b[0],a[1]-b[1],a[2]-b[2])

GC,GW,GZ=.2,5.36,7.2                        # the north-west cross gable: centre, half width, ridge
# the small gables on the south-east: centre, front, ridge, half width of the front; the low one is over the entrance
GABLETS=((-3.1,-3.6,6.8,1.3),(3.5,-3.6,6.8,1.3),(.4,-4.5,5.2,.9))
VS,VN=-5.05,8.72                              # walls of the middle block

def layout(ring):
    R=uv(ring,AXIS);edge=lambda i:(R[i],R[(i+1)%len(R)])
    u0,u1=-12.14,12.15
    C=[((u0,VS),(u1,VS)),((u1,VS),(u1,VN)),((u1,VN),(u0,VN)),((u0,VN),(u0,VS))]
    pieces=[(box(u0-OVER,VS-OVER,u1+OVER,VN+OVER),[plane(*l) for l in C])]
    # the arms: (end wall, one side, other side, and the two walls of the narrow middle arm it turns into)
    for end,right,left,mr,ml,uu in ((17,0,16,1,15,-4.0),(9,8,10,7,11,4.0)):
        o=lambda i:shift(*edge(i))
        inner=cross(o(right),o(mr));outer=cross(o(left),o(ml))
        ce=(cross(o(end),o(right)),cross(o(end),o(left)))
        wing=Polygon([ce[0],inner,outer,ce[1]]).convex_hull
        pieces.append((wing,[plane(*edge(i)) for i in (end,right,left)]))
        line=((uu,-20),(uu,20))
        mid=Polygon([inner,cross(o(mr),line),cross(o(ml),line),outer]).convex_hull
        pieces.append((mid,[plane(*edge(i)) for i in (mr,ml)]))
    pieces.append((box(GC-GW,1.0,GC+GW,VN+OVER),[(K,0,GZ-K*GC),(-K,0,GZ+K*GC)]))
    for d,f_,z,h in GABLETS:pieces.append((box(d-h-.15,f_-.18,d+h+.15,-1.0),[(K,0,z-K*d),(-K,0,z+K*d)],box(d-h,f_,d+h,-1.0)))   # third: what it takes off the other roofs
    return R,pieces

def roof_regions(pieces):
    out=[]
    for i,(F,P,*_) in enumerate(pieces):
        for j,p in enumerate(P):
            r=F
            for k,q_ in enumerate(P):
                if k!=j:r=below(r,minus(p,q_))
            for i2,(F2,P2,*cut) in enumerate(pieces):
                if i2==i or r.is_empty:continue
                over=cut[0] if cut else F2
                for q_ in P2:over=below(over,minus(p,q_))       # where the other roof stands above this plane
                r=r.difference(over)
            for g in parts(r):
                if g.area>.05:out.append((g,p))
    return out

def height(pieces,u,v):
    return max([min(p*u+q_*v+r for p,q_,r in P) for F,P,*_ in pieces if F.buffer(.01).contains(Point(u,v))],default=E)

def roofs(m,lod,pieces,foot_poly):
    U=S.union_all([F for F,*_ in pieces]).buffer(.02).buffer(-.02);rim=U.boundary;house=foot_poly
    for g,(p,q_,r) in roof_regions(pieces):
        z=lambda u,v,p=p,q_=q_,r=r:p*u+q_*v+r
        flat(m,g,z,'roof_asphalt',ROOF)
        over=g.difference(house)
        if not lod:flat(m,over,lambda u,v,z=z:z(u,v)-.1,'paint',TRIM,up=False)
        g=S.geometry.polygon.orient(g.simplify(.005));C=list(g.exterior.coords)
        for a,b in zip(C,C[1:]):
            mid=Point((a[0]+b[0])/2,(a[1]+b[1])/2)
            if math.dist(a,b)>.05 and rim.distance(mid)<.03:
                m.poly([(*a,z(*a)-.24),(*b,z(*b)-.24),(*b,z(*b)+.005),(*a,z(*a)+.005)],'wood',TRIM)

# ------------------------------------------------------------ walls
def win(x,w=1.7,z0=.85,z1=2.4,n=2):
    return W(x,w,z0,z1,bars=(n-1,1),sill=False,head=None,frame=TRIM,glass=GL,depth=.14)
def dr(x,w=1.05,leaf=LEAF):
    return W(x,w,.05,2.45,door=True,frame=TRIM,leaf=leaf,glass=GL,depth=.16,sill=False,head=None)
def casing(f,o):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1']
    for a,b in ((x0-.11,x0),(x1,x1+.11)):bx(f,a,b,0,.045,z0,z1,TRIM,'paint')
    bx(f,x0-.15,x1+.15,0,.065,z1,z1+.16,TRIM,'paint');bx(f,x0-.18,x1+.18,0,.09,z1+.16,z1+.2,TRIM,'paint')
    if not o.get('door'):bx(f,x0-.15,x1+.15,0,.1,z0-.11,z0,TRIM,'paint');bx(f,x0-.11,x1+.11,0,.035,z0-.22,z0-.11,TRIM,'paint')
def goose(f,x,z=2.45):
    f.tube((x,0,z),(x,-.24,z+.06),.022,n=5,slot='metal',color=BLK)
    f.tube((x,-.24,z+.06),(x,-.3,z-.14),.05,.17,n=8,slot='metal',color=BLK)
def pipe(f,x):
    f.tube((x,-.11,-.15),(x,-.11,3.05),.045,n=6,slot='metal',color=TRIM)
    f.tube((x,-.11,-.1),(x,-.34,-.2),.045,n=6,slot='metal',color=TRIM)

def wall_edge(m,p0,p1,lod,ops=(),extra=None,top=E,color=SID,corners=(True,True)):
    def fn(f,L):
        wall(f,L,FOOT,top,color,ops,lod,'clapboard')
        if lod:return
        x=0                                                   # concrete base, broken at the doors
        for o in sorted((o for o in ops if o.get('door')),key=lambda o:o['x0'])+[dict(x0=L,x1=L)]:
            if o['x0']-x>.05:bx(f,x,o['x0'],0,.04,FOOT,.2,CONC,'concrete','bd')
            if o['x1']>o['x0']:bx(f,o['x0'],o['x1'],0,.1,FOOT,.02,CONC,'concrete','bd')
            x=o['x1']
        for o in ops:casing(f,o)
        if L>1.5:bx(f,.006,L-.006,0,.03,2.86,3.04,TRIM,'paint','b')     # frieze board under the soffit
        for c,x in zip(corners,(.075,L-.075)):
            if c:bx(f,x-.075,x+.075,0,.05,.2,min(top,3.06),TRIM,'paint')
        if extra:extra(f,L)
    face(m,p0,p1,fn)

def step_slab(m,p0,p1,x,w,d,z=0.0):
    """Door landing outside the wall p0->p1 at distance x along it."""
    def fn(f,L):
        bx(f,x-w/2,x+w/2,0,d,-.6,z,CONC,'concrete','bd')
    face(m,p0,p1,fn)

def draw(m,b,lod,pieces_):
    R,pieces=layout(b['ring'])
    # the outline: the record's, with the middle of the south-east side straight and the entrance set in
    u1=12.15;A,B,C_,D=(-1.55,VS),(-1.55,-3.8),(1.95,-3.8),(1.95,VS)
    Q=[R[0],R[1],R[2],R[3],A,B,C_,D,(u1,VS),R[7],R[8],R[9],R[10],R[11],R[12],R[13],R[14],R[15],R[16],R[17]]
    house=Polygon(Q).buffer(0)
    L=lambda i:math.dist(Q[i],Q[(i+1)%len(Q)])
    def W_(i,ops=(),extra=None,**k):wall_edge(m,Q[i],Q[(i+1)%len(Q)],lod,ops,extra,**k)
    lamps=lambda *xs:(lambda f,L:[goose(f,x) for x in xs])
    def both(*fs):return lambda f,L:[g(f,L) for g in fs]
    pipes=lambda *xs:(lambda f,L:[pipe(f,x if x>=0 else L+x) for x in xs])
    n=L(0);W_(0,[win(1.6),dr(5.6),win(8.9)],both(lamps(6.55),pipes(.3)))                     # south arm, car park side
    W_(1,[win(L(1)/2,.8,n=1)]);W_(2,corners=(False,False))
    W_(3,[win(x) for x in (1.5,3.9,6.3,8.8)],both(pipes(.3),lamps(L(3)-.4)))
    W_(4,color=SID_END,corners=(False,False));W_(6,color=SID_END,corners=(False,False))
    def entry(f,L):
        bx(f,L/2-.9,L/2+.9,.0,.05,2.68,2.98,BLK,'wood')
        letters(f,'OFFICES',L/2,-.056,2.73,.2,yaw=0,depth=.015,color=TRIM,style='serif')
    W_(5,[win(.38,.34,.3,2.45,1),dr(L(5)/2,1.6),win(L(5)-.38,.34,.3,2.45,1)],entry,corners=(False,False))
    W_(7,[win(x) for x in (1.5,3.9,6.4,8.8)],both(pipes(-.3),lamps(.34)))
    W_(8,corners=(False,False));W_(9,[win(L(9)/2,1.0,n=1)])
    W_(10,[win(1.7),dr(5.0),win(8.4)],both(lamps(5.95),pipes(-.3)))
    W_(11,[win(2.0),dr(L(11)/2,1.05),win(L(11)-2.0)],lamps(L(11)/2+.95),color=SID_END)    # north end
    def meters(f,L):
        for x in (7.4,7.9,8.4):
            bx(f,x-.15,x+.15,0,.12,1.15,1.6,'#8d9294','metal');f.tube((x,-.06,1.6),(x,-.06,2.9),.022,n=5,slot='metal',color='#8d9294')
    W_(12,[win(x) for x in (2.0,5.0,10.2,13.0)],both(meters,pipes(.3)))
    W_(13,[win(1.8),win(4.6)]);W_(14,corners=(False,False))
    g0=Q[15];n=L(15);mid=g0[0]-GC                                                          # x of the gable's centre on the middle wall
    ops=[win(x) for x in (1.6,4.4,n-4.4,n-1.6)]+[win(mid-2.0),win(mid+.4),win(mid+2.8,.8,n=1)]
    W_(15,sorted(ops,key=lambda o:o['x0']),pipes(.3,-.3))
    W_(16,corners=(False,False));W_(17,[win(1.8),win(L(17)-1.8)])
    W_(18,[win(x) for x in (2.0,5.6,9.4,13.0)],pipes(-.3))
    n=L(19);W_(19,[win(2.0),dr(n/2,1.05),win(n-2.0)],lamps(n/2+.95),color=SID_END)         # south end
    # the north-west cross gable: its wall above the eave, two windows and rake boards
    half=(GZ-E)/K
    def gable(f,L):
        c=L/2;o=[win(c-.72,1.0,3.7,5.0,1),win(c+.72,1.0,3.7,5.0,1)]
        z=lambda x:GZ-K*abs(x-c)
        # wall round the two windows
        x0,x1,x2,x3=o[0]['x0'],o[0]['x1'],o[1]['x0'],o[1]['x1']
        for a,bb,holes in ((0,x0,False),(x0,x1,True),(x1,c,False),(c,x2,False),(x2,x3,True),(x3,L,False)):
            if holes and not lod:
                f.poly([(a,0,E),(bb,0,E),(bb,0,3.7),(a,0,3.7)],'clapboard',SID)
                f.poly([(a,0,5.0),(bb,0,5.0),(bb,0,z(bb)),(a,0,z(a))],'clapboard',SID)
            else:
                P=[(a,0,E),(bb,0,E),(bb,0,z(bb)),(a,0,z(a))]
                f.poly([p for i,p in enumerate(P) if math.dist(p,P[i-1])>.001],'clapboard',SID)
        for w in o:
            if lod:q(f,w['x0'],w['x1'],w['z0'],w['z1'],.03,GL,'glass')
            else:opening(f,w,SID,'clapboard');casing(f,w)
    face(m,(GC+half,VN),(GC-half,VN),gable)
    roofs(m,lod,pieces,house)
    # the small gables on the south-east
    for d,fv,zz,half_ in GABLETS:
        zr=lambda v:E+K*(v-VS);ze=zz-K*half_;vb=VS+(ze-E)/K;z0=zr(fv)
        def front(f,L,d=d):
            c=L/2;big=half_>1;w=win(c,1.25 if big else .7,z0+.22,z0+(1.2 if big else .72),2 if big else 1)
            x0,x1=w['x0'],w['x1'];top=lambda x:zz-K*abs(x-c)
            for a,bb in ((0,x0),(x1,L)):f.poly([(a,0,z0),(bb,0,z0),(bb,0,top(bb)),(a,0,top(a))],'clapboard',SID)
            f.poly([(x0,0,z0),(x1,0,z0),(x1,0,w['z0']),(x0,0,w['z0'])],'clapboard',SID)
            f.poly([(x0,0,w['z1']),(x1,0,w['z1']),(x1,0,top(x1)),(c,0,zz),(x0,0,top(x0))],'clapboard',SID)
            if lod:q(f,x0,x1,w['z0'],w['z1'],.03,GL,'glass');return
            opening(f,w,SID,'clapboard');casing(f,w)
            for x in (.06,L-.06):bx(f,x-.06,x+.06,0,.035,z0,top(x)-.03,TRIM,'paint')
        face(m,(d-half_,fv),(d+half_,fv),front)
        for s_ in (-1,1):
            w_=half_+.15;a,b_=(d+s_*w_,fv-.18,zz-K*w_),(d,fv-.18,zz)          # rake boards under the little roof's edge
            P=[(a[0],a[1],a[2]-.13),(b_[0],b_[1],b_[2]-.13),b_,a];m.poly(P if s_<0 else P[::-1],'wood',TRIM)
            x=d+s_*half_;P=[(x,fv,z0),(x,vb,ze),(x,fv,ze)]
            m.poly(P if s_>0 else P[::-1],'clapboard',SID)
    if lod:return
    # landings at the doors
    step_slab(m,Q[0],Q[1],5.6,1.8,1.2,.015)
    step_slab(m,Q[5],Q[6],L(5)/2,3.3,1.55,.018)
    step_slab(m,Q[10],Q[11],5.0,1.8,1.2,.035)
    step_slab(m,Q[11],Q[12],L(11)/2,1.8,1.3,.025)
    step_slab(m,Q[19],Q[0],L(19)/2,1.8,1.3,.015)
    def ceiling(f,Ln):                                        # the soffit and beam over the set-in entrance
        f.poly([(0,0,3.0),(0,1.25,3.0),(Ln,1.25,3.0),(Ln,0,3.0)],'paint',TRIM)
        bx(f,.006,Ln-.006,0,.04,2.92,E-.08,TRIM,'paint','')
    face(m,A,D,ceiling)
    # roof vents on the north-west slope and the outdoor units behind
    for u,v in ((5.6,3.4),(6.4,3.6),(-3.0,4.0),(-9.0,3.2)):
        z=height(pieces,u,v);m.tube((u,v,z-.06),(u,v,z+.3),.09,n=6,slot='metal',color=BLK)
    for x in (10.5,11.8):
        def unit(f,Ln,x=x):
            bx(f,x-.48,x+.48,.25,.75,-.17,.66,UNIT,'metal','d');bx(f,x-.58,x+.58,.17,.85,-.5,-.17,CONC,'concrete','d')
            for i in range(4):bx(f,x-.4,x+.4,.75,.765,-.02+i*.15,.05+i*.15,'#7d8284','metal','b')
        face(m,Q[12],Q[13],unit)
draw.angle=AXIS
build=turned(draw)
