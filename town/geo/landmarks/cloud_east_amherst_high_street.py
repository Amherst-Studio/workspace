"""The joined wood building at the corner of Main Street and High Street, East Amherst (toa-9577). Research: out/research/toa-9577.md.

MEASURED  (laser scan) every roof: the south wing (ridge 8.05 m) with its east cross gable (7.45), the middle wing (7.55), the north-west
          block with its two cross gables (7.45, 6.83, 6.8), the north wing (7.05), the low north-east part (4.35, small gable 4.65), the flat
          link (3.35), the lean-to porch roofs on the south end and in the yard, three chimneys. (record) outline, decks, outside stairs.
          (ground file) ground along the walls, falling about 3 m from north to south. All heights above the scan's zero; the model is 0.2 m lower.
FOUND     state aerial photos, MassGIS orthos 2021 and 2023,
          https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services : grey shingle roofs, dark flat link, this outline; a walk from
          Main Street to the south end that forks to the west parking lot and to the east side; parking with an accessible bay along High Street;
          a white-railed yard between the wings. No picture of any wall was found.
INFERRED  the main door is in the south end, where the walk ends, under the porch roof; a second door on the north-west block faces the parking
          lot and the accessible bay; the mapped outside stair on the east side climbs to an upper floor door; the north stoop is at the upper
          floor because the ground is high there.
MADE UP   everything on the walls: yellow clapboard, white trim, window places and sizes, doors, porch posts and rails, blank signboard,
          lamps, meters, downpipes, air conditioners, shrubs, bins. No business name: none could be tied to this building.
SEAT      -0.3 (the default would be 0.95): with the default the floor stands 1.45 m above the scan's zero, about 1.4 m over the parking lot,
          and the measured north-west eaves (5.0 to 5.2) leave only 3.7 m for the two floors above it. At -0.3 the floor is 0.2 m above the yard and
          the lot, and the eaves are 4.95 and more above it.
Frame: u east, v north (turned 1 degree with the outline), z up. Main Street is south, High Street west.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_east_amherst_flats_common import *

NAME='cloud_east_amherst_high_street';IDS=['toa-9577'];SEAT={'toa-9577':-.3}
ANG=1.0;DZ=-.2;F2=2.8
WALL='#dccd96';TRIM='#ebe8de';ROOF='#72716c';FLAT='#55585a';FOUND='#85837d';DECK='#8b8880';DOORC='#3e5348'
P=dict(seed=9.577,trim=TRIM,shingle=ROOF,wall=WALL,gable=WALL)
# scan ground file values + 0.95 + 0.3
GROUND={i:[x+1.25 for x in r] for i,r in {0:[-.97,-1.19],1:[-1.19,-1.42],2:[-1.42,-1.40],3:[-1.40,-1.58],4:[-1.58,-1.67],5:[-1.67,-1.72,-2.20],
    6:[-2.20,-2.30],7:[-2.30,-2.00],8:[-2.00,-2.04],9:[-2.04,-1.84],10:[-1.84,-2.09],11:[-2.09,-1.61],12:[-1.61,-1.47],13:[-1.47,-1.39],
    14:[-1.39,-1.52],15:[-1.52,-1.15,-.53],16:[-.53,-.15,.23,.74,.99],17:[.99,.69],18:[.69,.19],19:[.19,-.30,-.88],20:[-.88,-1.46],21:[-1.46,-.97]}.items()}

# ------------------------------------------------------------ roof: (u0,u1,v0,v1), planes (a,b,c): z=a*u+b*v+c, the lowest of each set
def gu(u0,z,s,se=None):
    """Ridge along v at u=u0."""
    se=s if se is None else se
    return [(s,0.,z+DZ-s*u0),(-se,0.,z+DZ+se*u0)]
def gv(v0,z,s,sn=None):
    """Ridge along u at v=v0."""
    sn=s if sn is None else sn
    return [(0.,s,z+DZ-s*v0),(0.,-sn,z+DZ+sn*v0)]
MASS=[((-6.0,3.05,-18.8,-7.3),gu(-1.6,8.05,.535),ROOF),            # south wing
      ((-1.63,10.05,-14.35,-7.4),gv(-10.9,7.45,.535),ROOF),         # its east cross gable
      ((1.5,8.5,-10.9,2.7),gu(4.95,7.55,.575),ROOF),               # middle wing
      ((.35,1.75,-7.3,-4.4),[(0.,0.,5.5+DZ)],FLAT),                # stair bay on the yard
      ((-4.75,2.7,1.05,6.9),[(0.,0.,3.35+DZ)],FLAT),               # flat link
      ((2.55,12.75,1.8,13.7),gv(9.55,4.35,.215,.41),ROOF),         # low north-east part
      ((2.55,7.4,2.6,13.6),gu(5.0,4.65,.52),ROOF),
      ((-10.9,2.55,6.65,13.75),gv(10.2,7.05,.485),ROOF),           # north wing
      ((-14.45,-4.6,-3.85,4.25),gu(-9.6,7.45,.47,.43),ROOF),       # north-west block
      ((-14.35,-4.8,.8,7.6),gv(4.2,6.83,.47),ROOF),
      ((-10.9,-5.3,4.2,10.2),gu(-8.0,6.8,.48),ROOF),
      ((-5.35,2.15,-20.4,-18.8),[(0.,.33,2.85+DZ+.33*20.4)],ROOF),# south porch
      ((.35,1.5,-4.4,1.05),[(.52,0.,2.6+DZ-.52*.4)],ROOF),         # porch roofs on the yard
      ((-4.75,1.5,-.2,1.05),[(0.,.55,2.4+DZ+.55*.2)],ROOF)]
PORCH=(11,12,13)
def zk(k,u,v):return min(a*u+b*v+c for a,b,c in MASS[k][1])
def zf(u,v):
    z=[zk(k,u,v) for k,((a,b,c,d),_,_) in enumerate(MASS) if a-1e-6<=u<=b+1e-6 and c-1e-6<=v<=d+1e-6]
    return max(z) if z else -9.
XS=sorted({x for m_ in MASS for x in m_[0][:2]});YS=sorted({y for m_ in MASS for y in m_[0][2:]})

# enclosed walls
RECTS=((-5.2,2.85,-18.65,-7.3),(2.0,9.85,-14.05,-7.45),(1.75,8.35,-11.,2.5),(.45,1.8,-7.3,-4.4),(-4.8,2.4,1.05,7.0),
       (2.3,12.55,2.0,13.45),(-10.7,2.35,6.9,13.45),(-14.2,-4.75,-3.65,7.4))

XS=sorted({*XS,*[x for r in RECTS for x in r[:2]]});YS=sorted({*YS,*[y for r in RECTS for y in r[2:]]})   # cells end at wall corners too

def top_line(p0,p1,a,c):
    """Roof height along the wall p0-p1 between a and c, just inside it."""
    L=math.dist(p0,p1);ux,uy=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L
    at=lambda s:(p0[0]+ux*s-uy*.04,p0[1]+uy*s+ux*.04)
    T=line(zf,at(a+.004),at(c-.004))
    return [(a+(x*(c-a)/(c-a-.008)),z-.03) for x,z in T]

def roofs(m,lod,W_):
    cells={}
    for a,b in zip(XS,XS[1:]):
        for c,d in zip(YS,YS[1:]):
            u,v=(a+b)/2,(c+d)/2
            key=tuple(k for k,((p,q_,r,s_),_,_) in enumerate(MASS) if p<u<q_ and r<v<s_)
            if key:cells.setdefault(key,[]).append(box(a,c,b,d))
    U_=S.union_all([g for gs in cells.values() for g in gs]).buffer(.001,join_style=2).buffer(-.001,join_style=2)
    for key,gs in cells.items():
        for t in (lambda h:[x for x in getattr(h,'geoms',[h]) if x.area>.004])(S.union_all(gs)):
            t=S.geometry.polygon.orient(t.simplify(.004));G=[[(str(k),p) for p in MASS[k][1]] for k in key]
            F=crown(t,G) if len(key)>1 or len(G[0])>1 else [('',G[0][0][1],t)]
            for n_,p,g_ in F:
                col=FLAT if any(MASS[k][2]==FLAT and p in MASS[k][1] for k in key) else ROOF
                m.poly([(u,v,p[0]*u+p[1]*v+p[2]) for u,v in list(S.geometry.polygon.orient(g_).exterior.coords)[:-1]],
                       'roof_membrane' if col==FLAT else 'roof_asphalt',col)
            E=list(t.exterior.coords)[:-1]
            for p0,p1 in zip(E,E[1:]+E[:1]):
                L=math.dist(p0,p1)
                if L<.03:continue
                ux,uy=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L;n=max(1,int(L/(1.2 if lod else .4)))
                S_=[]
                brk=sorted({L*i/n for i in range(n+1)}|{t for x,y in W_.exterior.coords for t in [(x-p0[0])*ux+(y-p0[1])*uy] if 0<t<L}|{x for x,_ in line(lambda x,y:max(zk(k,x,y) for k in key),p0,p1)})     # a point at every ridge
                for a,c in zip(brk,brk[1:]):
                    if c-a<.03:continue
                    row=[]
                    for s in (a+.005,c-.005):
                        x,y=p0[0]+ux*s,p0[1]+uy*s
                        row.append((max(zk(k,x,y) for k in key),zf(x+uy*.03,y-ux*.03)))
                    (za,oa),(zc,oc)=row
                    if za-oa<.06 and zc-oc<.06:continue
                    mx,my=p0[0]+ux*(a+c)/2,p0[1]+uy*(a+c)/2
                    edge=U_.exterior.distance(Point(mx,my))<.02
                    S_.append((a,c,za,zc,oa,oc,edge or not W_.buffer(-.02).contains(Point(mx,my))))
                def fn(f,L):
                    for a,c,za,zc,oa,oc,eave in S_:
                        if eave:
                            d=.18;o_=-.008;h=.007 if abs(uy)>.5 else 0              # perpendicular soffits never share a plane
                            f.poly([(a,o_,za-d),(c,o_,zc-d),(c,o_,zc),(a,o_,za)],'paint',TRIM)
                            if not lod:f.poly([(a,.27,za-d-h),(c,.27,zc-d-h),(c,o_,zc-d-h),(a,o_,za-d-h)],'paint',shade(TRIM,.9))
                        else:
                            la,lc=min(za,max(oa,-.5)-.02),min(zc,max(oc,-.5)-.02)     # where the roofs cross, one end is a point
                            V=[(a,la),(c,lc)]+([(c,zc)] if zc-lc>.004 else [])+([(a,za)] if za-la>.004 else [])
                            if len(V)>2:f.poly([(x,0,z) for x,z in V],'clapboard',WALL)
                            if not lod:f.poly([(a,-.012,za-.16),(c,-.012,zc-.16),(c,-.012,zc),(a,-.012,za)],'paint',TRIM)
                if S_:face(m,p0,p1,fn)
    # the porch roofs run on under the higher eaves, up to the wall: (mass, u0,u1,v0,v1)
    for k,a,b,c,d in ((12,1.5,1.75,-4.4,1.05),(11,-5.35,2.15,-18.8,-18.65)):
        C=((a,c),(b,c),(b,d),(a,d))
        m.poly([(u,v,zk(k,u,v)) for u,v in C],'roof_asphalt',ROOF);m.poly([(u,v,zk(k,u,v)-.15) for u,v in C[::-1]],'wood',shade(TRIM,.84))
    # undersides of the porch roofs
    for k in PORCH:
        a,b,c,d=MASS[k][0]
        m.poly([(u,v,zk(k,u,v)-.15) for u,v in ((a,d),(b,d),(b,c),(a,c))],'wood',shade(TRIM,.84))

def rail(m,p0,p1,z,lod,h=.95):
    if not lod:railing(m,p0,p1,z,lod,TRIM,h=h,step=.22,back=True)
def post(m,u,v,z0,z1,lod):
    m.box(u-.08,u+.08,v-.08,v+.08,z0,z1,'paint',TRIM,'d')
    if not lod:
        m.box(u-.12,u+.12,v-.12,v+.12,z0,z0+.22,'paint',TRIM,'d');m.box(u-.12,u+.12,v-.12,v+.12,z1-.16,z1-.06,'paint',TRIM,'')
def steps(m,u0,u1,v,dv,z,gz,c=DECK):
    """Flight from a floor at z down to gz, starting at v and running in dv (+-1) along v."""
    n=max(1,math.ceil((z-gz)/.18));h=(z-gz)/n
    for i in range(1,n):
        a,b=sorted((v+dv*(i-1)*.3,v+dv*i*.3));m.box(u0,u1,a,b,gz-.4,z-i*h,'wood',c if i%2 else shade(c,.93),'d')

# ------------------------------------------------------------ the building
def openings(p0,p1,L,g):
    """Windows and doors of one straight wall of the outline, positions along it."""
    s=side(p0,p1);ux,uy=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L;O_=[]
    def X(u=None,v=None):return (u-p0[0])/ux if v is None else (v-p0[1])/uy
    def put(x,w,z0,h,kind='win',**k):O_.append(O(x,w,z0,z0+h,kind,**k))
    mu,mv=(p0[0]+p1[0])/2,(p0[1]+p1[1])/2
    special=[]
    def door(x,z,color=DOORC,w=1.0,**k):put(x,w,z,2.12,'door',color=color,gl=(.52,.92),**k);special.append((x-w/2-.45,x+w/2+.45,z,z+2.2))
    if s=='S' and abs(mv+18.65)<.3:                       # the front door on Main Street
        door(X(u=-2.3),0.,w=1.05)
        for u in (-4.2,-.2,1.6):put(X(u=u),.95,.75,1.45,n=1,id=int(u*10))
        for u in (-3.5,-1.2,1.1):put(X(u=u),.9,F2+.8,1.4,id=int(u*7))
        put(X(u=-1.6),.85,5.75,.95,id=3)
        return O_
    if s=='S' and abs(mv+3.65)<.3:                        # the door by the parking lot
        door(X(u=-6.6),0.,color='#7c2f2a')
        for u in (-12.6,-10.6,-8.7):put(X(u=u),1.0,.8,1.45,id=int(u))
        for u in (-12.3,-9.6,-6.9):put(X(u=u),1.0,F2+.75,1.35,id=int(u*3))
        put(X(u=-9.6),.8,5.45,.8,id=5)
        return O_
    if s=='S' and abs(mv+14.05)<.3:                        # cross gable, the door at the head of the outside stair
        door(X(u=3.75),F2,color='#e3e0d6',w=.95)
        for u,z in ((5.9,.8),(8.2,.8),(5.9,F2+.8),(8.2,F2+.8)):put(X(u=u),1.0,z,1.35,id=int(u*5+z))
        return O_
    if s=='N' and abs(mv-13.45)<.3 and mu<2.4:             # north wing, back door with its stoop
        door(X(u=-2.6),1.75,color='#e3e0d6',w=.95)
        for u in (-8.9,-6.4,.3):put(X(u=u),1.0,F2+.75,1.3,id=int(u*2))
        for u in (4.1,7.3,10.5):put(X(u=u),.9,max(g(u,13.6)+.3,1.45),.65,n=2,id=int(u))
        return O_
    if s=='W' and abs(mu+10.7)<.3:put(X(v=12.3),.9,F2+.75,1.3,id=4);return O_       # behind the deck's door
    if L<1.2:return O_
    w=1.0 if L>2.4 else .8
    n=max(1,round((L-.6)/2.7))
    for i in range(n):
        x=.3+(L-.6)*(i+.5)/n;gz=g(p0[0]+ux*x,p0[1]+uy*x)
        for j,z in enumerate((.8,F2+.75)):
            if j==0 and s=='N' and gz>.6:
                z=max(gz+.3,1.5)
                put(x,.85,z,.65,n=2,id=i*11+int(L*3));continue
            if j==0 and z<gz+.25:                              # the ground climbs: a shorter window, if it still fits
                if gz+.4<=1.55:put(x,w,gz+.4,2.2-gz-.4,n=1,id=i*13+int(L*5))
                continue
            ww=w*(1.55 if j==0 and (s=='W' and L>7 and i%2==0) else 1.)
            put(x,ww,z,1.4 if j==0 else 1.3,n=2 if ww>1.2 else 1,id=i*13+j+int(L*5))
    return O_

def build(m,b,lod,pieces):
    R0=uv(b['ring'],ANG);g=slope(R0,GROUND);sd=P['seed']
    W_=S.union_all([box(a,c,e,d) for a,e,c,d in RECTS]).buffer(.002,join_style=2).buffer(-.002,join_style=2)
    W_=S.geometry.polygon.orient(max(parts(W_),key=lambda p:p.area).simplify(.01));C=list(W_.exterior.coords)[:-1]
    roofs(m,lod,W_)
    convex=lambda p:Point(p).buffer(.2).difference(W_).area/(.04*math.pi)>.6
    for i in range(len(C)):
        p0,p1=C[i],C[(i+1)%len(C)];L=math.dist(p0,p1)
        if L<.1:continue
        ux,uy=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L;s=side(p0,p1)
        cuts={0.,L}
        for x in (XS if abs(ux)>.5 else YS):
            t=(x-p0[0])/ux if abs(ux)>.5 else (x-p0[1])/uy
            if .06<t<L-.06:cuts.add(round(t,3))
        cuts=sorted(cuts);pieces_=[]
        for a,c in zip(cuts,cuts[1:]):
            T=top_line(p0,p1,a,c)
            if pieces_ and abs(pieces_[-1][2][-1][1]-T[0][1])<.05:pieces_[-1][1]=c;pieces_[-1][2]+=T[1:]
            else:pieces_.append([a,c,T])
        plan=openings(p0,p1,L,g)
        for a,c,T in pieces_:
            q0=(p0[0]+ux*a,p0[1]+uy*a);q1=(p0[0]+ux*c,p0[1]+uy*c);Lp=c-a
            T=[(x-a,z) for x,z in T]
            gs=[g(q0[0]+ux*Lp*k/6,q0[1]+uy*Lp*k/6) for k in range(7)]
            foot=min(gs)-.45;zr=min(z for _,z in T)
            if zr<foot+.1:continue
            rh=lambda x:next((za+(zc-za)*(x-a_)/(c_-a_) for (a_,za),(c_,zc) in zip(T,T[1:]) if c_>a_ and a_-1e-6<=x<=c_+1e-6),T[-1][1])
            under=lambda x0,x1:min([rh(x0),rh(x1)]+[z for x,z in T if x0<x<x1])
            ops=[];high=[]
            for o in plan:
                x0,x1=o['x0']-a,o['x1']-a
                if x0<.14 or x1>Lp-.14:continue
                if o['z1']>under(x0-.1,x1+.1)-.16:continue
                if o['kind']=='win' and o['z0']<max(g(q0[0]+ux*x0,q0[1]+uy*x0),g(q0[0]+ux*x1,q0[1]+uy*x1))+.15:continue
                (high if o['z1']>zr-.04 else ops).append(dict(o,x0=x0,x1=x1))
            ftop=-.06
            layers=[(ftop,FOUND,'concrete'),(99,WALL,'clapboard')] if foot<ftop else [(99,WALL,'clapboard')]
            def fn(f,L):
                boards(f,L,foot,T,layers,ops,lod,P,(WALL,'clapboard'))
                for o in high:
                    if lod:q(f,o['x0'],o['x1'],o['z0'],o['z1'],.02,GLZ[1],'glass')
                    elif o['kind']=='win':gwin(f,(o['x0']+o['x1'])/2,o['z0'],o['x1']-o['x0'],o['z1']-o['z0'],P,lod,o.get('n',1))
                    else:leaf(f,o,P)
                if lod:return
                for x0,x1,on in ((0,.13,a<.01 and convex(p0)),(Lp-.13,Lp,c>L-.01 and convex(p1))):
                    if on and rh((x0+x1)/2)-.05>max(ftop,foot)+.3:q(f,x0,x1,max(ftop,foot),rh((x0+x1)/2)-.02,.018,TRIM,'paint')
                if zr>F2+.6 and min(gs)<1.6:                                   # water table and the band at the upper floor
                    q(f,.13,Lp-.13,max(ftop,foot),max(ftop,foot)+.13,.024,TRIM,'paint')
                for o in ops+high:
                    x=(o['x0']+o['x1'])/2;w=o['x1']-o['x0']
                    if o['kind']=='win':
                        if o in high:continue
                        bx(f,o['x0']-.12,o['x1']+.12,0,.08,o['z0']-.11,o['z0']-.045,TRIM,'paint','b')
                        bx(f,o['x0']-.11,o['x1']+.11,0,.06,o['z1']+.125,o['z1']+.165,TRIM,'paint','b') if o['z1']+.17<under(o['x0'],o['x1']) else None
                        if hsh(x+q0[0],o['z0'],sd)<.1 and o['z0']>2.5 and w<1.2:
                            bx(f,x-.28,x+.28,0,.3,o['z0']+.02,o['z0']+.36,'#cfcec6','metal_panel','b');q(f,x-.22,x+.22,o['z0']+.07,o['z0']+.31,.305,'#77797a','metal')
                    else:
                        z=o['z0'];xl=o['x1']+.32
                        bx(f,xl-.08,xl+.08,0,.13,z+1.65,z+1.9,'#34373a','metal','b');q(f,xl-.05,xl+.05,z+1.69,z+1.86,.135,'#e8dcae','lit_glass')
                        if z<1 and s=='S' and abs(q0[1]+3.65)<.3:           # hood over the door by the parking lot
                            f.poly([(x-.95,-.95,z+2.42),(x+.95,-.95,z+2.42),(x+.95,0,z+2.72),(x-.95,0,z+2.72)],'roof_asphalt',ROOF)
                            f.poly([(x-.95,0,z+2.62),(x+.95,0,z+2.62),(x+.95,-.95,z+2.32),(x-.95,-.95,z+2.32)],'paint',shade(TRIM,.9))
                            f.poly([(x-.95,-.95,z+2.32),(x+.95,-.95,z+2.32),(x+.95,-.95,z+2.42),(x-.95,-.95,z+2.42)],'paint',TRIM)
                            for dx in (-.82,.82):
                                f.tube((x+dx,-.04,z+1.95),(x+dx,-.7,z+2.34),.035,n=4,slot='paint',color=TRIM,caps=False)
                            gz=g(q0[0]+ux*x,q0[1]+uy*x-.4)
                            bx(f,x-1.0,x+1.0,0,1.1,gz-.4,z-.015,CONC,'concrete','bd')
                            if z-gz>.2:stair(f,x,1.6,z-.015,gz-.03,1.1,True,CONC)
                # downpipe and a tap or vent on the longer pieces
                if Lp>3.5:
                    x=.3 if hsh(i,a,sd)<.5 else Lp-.3
                    if not any(o['x0']-.2<x<o['x1']+.2 for o in ops+high) and rh(x)-.2>gs[0]+.8:
                        gz=g(q0[0]+ux*x,q0[1]+uy*x)
                        bx(f,x-.045,x+.045,.02,.11,gz+.12,rh(x)-.17,'#d9d7cf','metal','b');bx(f,x-.05,x+.05,.02,.42,gz+.04,gz+.13,'#cfcdc5','metal')
                    x=Lp*(.2+.6*hsh(i,sd))
                    gz=g(q0[0]+ux*x,q0[1]+uy*x)
                    if not any(o['x0']-.2<x<o['x1']+.2 and o['z0']<gz+.8 for o in ops):bx(f,x,x+.13,0,.11,gz+.42,gz+.54,'#8b8e8c','metal','b')
                if s=='E' and q0[0]>8 and Lp>5:meters(f,Lp*.45,g(q0[0],q0[1]+Lp*.45)+.95,5)
                if s=='W' and q0[0]<-13 and Lp>8:                              # blank signboard toward High Street
                    x=Lp*.5;q(f,x-1.15,x+1.15,2.4,2.95,.03,TRIM,'paint');q(f,x-1.07,x+1.07,2.47,2.88,.04,'#2f473d','paint')
            face(m,q0,q1,fn)

    # ---- windows in the walls that stand above a lower roof: (p0,p1), positions, sill
    for p0,p1,xs,z,h in (((8.2,2.7),(1.75,2.7),(1.3,5.1),4.05,.9),((-4.75,6.65),(2.35,6.65),(1.3,3.5,5.7),3.55,1.0),((-4.6,1.3),(-4.6,6.4),(1.2,3.9),3.55,1.05)):
        def fn(f,L):
            for x in xs:gwin(f,x,z,.9,h,P,lod,2)
        face(m,p0,p1,fn)
    # ---- front porch on the south end, steps to the walk
    zp=lambda v:zk(11,0.,v)-.14
    m.box(-5.25,2.1,-20.25,-18.65,-.14,-.01,'wood',DECK,'')
    for u in (-5.1,-3.3,-1.3,.55,1.95):
        post(m,u,-20.1,-.02,zp(-20.1),lod);m.box(u-.14,u+.14,-20.24,-19.96,g(u,-20.1)-.4,-.14,'concrete',FOUND,'du')
    gz=g(-2.3,-21.)
    steps(m,-3.2,-1.4,-20.25,-1,-.01,gz)
    q_=[((-5.18,-20.18),(-3.3,-20.18)),((-1.3,-20.18),(2.03,-20.18)),((-5.18,-18.7),(-5.18,-20.18)),((2.03,-20.18),(2.03,-18.7))]
    for p0,p1 in q_:rail(m,p0,p1,-.01,lod)
    if not lod:
        for u in (-4.9,1.8):m.box(u-.02,u+.02,-20.22,-20.18,-.95,-.14,'wood',DECK,'du')
        for i in range(36):
            u=-5.2+i*.2
            if not(-3.3<u<-1.35):m.box(u,u+.06,-20.2,-20.17,g(u,-20.2)-.1,-.14,'wood',shade(TRIM,.86),'dub')
    # ---- the porches on the yard
    m.box(-4.75,1.75,.05,1.05,-.4,-.01,'wood',DECK,'d');m.box(.5,1.75,-4.4,.05,-.4,-.01,'wood',DECK,'d')
    for u,v,k in ((-4.6,.05,13),(-2.4,.05,13),(-.3,.05,13),(.55,-2.2,12),(.55,-4.25,12)):post(m,u,v,-.02,zk(k,u,v)-.13,lod)
    for p0,p1 in (((-4.55,.08),(-2.45,.08)),((-.25,.08),(.52,.08)),((.52,.08),(.52,-2.1))):rail(m,p0,p1,-.01,lod)
    # ---- the outside stair on the east side of the south wing
    zl=F2-.02;gz=g(3.8,-18.3)
    m.box(2.85,4.45,-15.15,-14.05,zl-.18,zl,'wood',DECK,'')
    n=max(1,math.ceil((zl-gz)/.2));run=3.3
    for k in range(n):
        v1=-15.15-run*k/n;z=zl-(zl-gz)*(k+1)/n
        m.box(3.15,4.35,v1-run/n-.03,v1,z-.05,z,'wood',DECK if k%2 else shade(DECK,.92),'')
    for u in (3.13,4.37):
        m.poly([(u,-15.15,zl-.3),(u,-15.15-run,gz-.3),(u,-15.15-run,gz+.02),(u,-15.15,zl+.02)],'wood',shade(DECK,.75))
        m.poly([(u,-15.15,zl+.02),(u,-15.15-run,gz+.02),(u,-15.15-run,gz-.3),(u,-15.15,zl-.3)],'wood',shade(DECK,.75))
        m.tube((u,-15.15,zl+.95),(u,-15.15-run,gz+.95),.04,n=5,slot='paint',color=TRIM,caps=False)
        if not lod:
            for k in range(8):
                t=k/7;v=-15.15-run*t;z=zl+(gz-zl)*t;m.box(u-.025,u+.025,v-.025,v+.025,z-.1,z+.95,'paint',TRIM,'d')
    for u,v in ((4.35,-14.2),(4.35,-15.05)):post(m,u,v,g(u,v)-.4,zl-.18,lod)
    rail(m,(4.42,-15.15),(4.42,-14.1),zl,lod)
    # ---- back stoop on the north, at the upper ground
    gz=g(-2.6,14.8)
    m.box(-3.5,-1.7,13.45,14.4,gz-.5,1.74,'concrete',CONC,'d')
    steps(m,-3.3,-1.9,14.4,1,1.74,gz,CONC)
    for p0,p1 in (((-3.45,13.5),(-3.45,14.37)),((-1.75,14.37),(-1.75,13.5))):rail(m,p0,p1,1.74,lod)
    # ---- the deck at the north-west and its steps
    zd=2.9+DZ
    m.box(-12.85,-10.7,7.4,10.8,zd-.2,zd,'wood',DECK,'')
    for u in (-12.7,-11.0):
        for v in (7.55,10.65):m.box(u-.07,u+.07,v-.07,v+.07,g(u,v)-.5,zd-.2,'wood',shade(DECK,.8),'du')
    steps(m,-12.2,-10.95,10.8,1,zd,g(-11.6,13.))
    for p0,p1 in (((-12.8,10.75),(-12.8,7.45)),((-12.8,7.45),(-10.75,7.45)),((-12.2,10.75),(-12.8,10.75))):rail(m,p0,p1,zd,lod)
    if not lod:
        def dr(f,L):
            bx(f,1.3-.55,1.3+.55,0,.05,zd,zd+2.22,TRIM,'paint','b');q(f,.83,1.77,zd,zd+2.1,.056,'#e3e0d6','paint');q(f,.97,1.63,zd+1.1,zd+1.9,.062,GLZ[1],'glass')
        face(m,(-10.7,10.0),(-10.7,7.4),dr)
    # ---- chimneys, vents
    for u,v,z,w in ((-1.6,-13.2,9.55,.28),(6.5,-10.8,8.45,.24),(4.9,-2.9,8.65,.24)):
        base=zf(u,v)-.5
        m.box(u-w,u+w,v-w,v+w,base,z+DZ-.12,'brick','#8a5444','d');m.box(u-w-.05,u+w+.05,v-w-.05,v+w+.05,z+DZ-.12,z+DZ,'concrete',CONC,'')
    for u,v,top in ((5.0,12.5,5.6),(-6.5,11.4,None),(-12.,.5,None),(3.6,-12.2,None),(-3.2,-15.5,None),(1.0,11.2,None),(6.2,-7.4,None)):
        z=zf(u,v);t=top+DZ if top else z+.4
        m.tube((u,v,z-.08),(u,v,t),.07,n=6,slot='metal',color='#4b4e50')
    # flat link: a condenser and a hatch
    z=3.35+DZ
    m.box(-2.6,-1.7,3.2,3.95,z,z+.6,'metal_panel','#b9bab4','d');m.box(.2,1.0,4.6,5.4,z,z+.18,'metal','#6a6d6f','d')
    if lod:return
    m.tube((-2.15,3.58,z+.6),(-2.15,3.58,z+.64),.3,n=10,slot='metal',color=DK)
    # ---- things on the ground
    for u,v,r,c in ((-4.6,-21.0,.45,'#4f6138'),(.3,-20.9,.5,'#566a39'),(1.5,-20.85,.4,'#46592f'),(-12.9,-4.35,.45,'#52663a'),(-11.4,-4.3,.35,'#46592f'),
                    (9.1,-12.6,.5,'#4f6138'),(9.0,-4.5,.55,'#5a6b3c'),(9.05,-2.9,.4,'#46592f'),(-5.85,-12.5,.5,'#52663a'),(-5.9,-9.2,.4,'#4f6138')):
        z=g(u,v);m.lathe([(r*.6,z-.1),(r,z+r*.6),(r*.75,z+r*1.2),(0,z+r*1.5)],n=7,center=(u,v),slot='wood',color=c)
    for k,u in enumerate((10.3,11.1)):bin_(m,u,1.45,g(u,1.45)-.02,('#3d5a45','#3b4a63')[k])
    condenser(m,9.3,-.8,g(9.3,-.8)+.2)
    bike(m,-3.6,.5,0.,0.,'#35506b');chair(m,-1.2,.6,0.,.3,'#7a5a3c');pot(m,-2.9,-19.2,0.,1);pot(m,-1.55,-19.1,0.,2)

build.angle=ANG;build=turned(build)
