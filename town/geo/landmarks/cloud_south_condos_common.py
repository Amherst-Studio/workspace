"""Shared by the cloud_south_condos_*.py buildings (not a landmark itself): the twelve condominium groups of 1986 in the far
south of Amherst. Long low frame houses with one or two kinks, taller homes in some middles, cross gables, entry gablets and
porches, garage ends. Sources of what is read about them: out/research/toa-234.md.

HOW TO DESCRIBE ONE BUILDING
Measure first, with the helper condo_fit.py of the batch's scratch folder (it prints, for each wing, the sections: where along,
where the ridge lies, how high, how steep, how far the roof goes on to each side). Then write one file like
cloud_south_condos_234.py. Its heart is a list of PARTS, each a piece of gable roof with the walls under it:

    from cloud_south_condos_common import *
    A=0.0                                    # plan angle of the building frame (u,v): the main wing lies along u
    tall=part('tall',0,a=(-11.6,-2.8),wall=(-2.2,7.0),ridge=(2.5,8.7),s=.68,floor=.2,walk='R',
              doors=[('R',-10.9)],porches=[('R',-10.9,2.0,1.4)],sliders=[('L',-6.0)])

  part(name, ang, a=(a0,a1), wall=(c_low,c_high), ridge=(c, z), s=slope or (slope low side, slope high side), ...)
  ang: angle of this ridge against A. In the frame turned by A+ang, a runs along the ridge and c across it.
  a: the two ends of the walls; wall: the two long walls; ridge: place and height of the ridge; floor: ground floor height.
  Faces: 'R' the long wall at the low c, 'L' the one at the high c, 'E0' the end at a0, 'E1' the end at a1.
  walk='R' or 'L': the long side with the walk and the entries (the other side gets patio doors among its windows).
  Lists of places on the faces; each is (face, along) where along is a on R and L, and c on E0 and E1:
      doors, garages (face, along, width), sliders, meters, acs, porches (face, along, width, depth[, eave height]),
      patios (face, along, width, depth), decks (the same, a wooden deck with a rail), bays (face, along, width),
      blank=('E0',) faces without automatic windows.
  shutter=False or a colour: this part's homes differ from HOUSE['shutter'].
  HOUSE['walk']=[(part, a0, a1, metres out from its walk wall)]: the concrete walk.
  Windows come by themselves in the free stretches, in two rows where the wall is high enough.
  hip={1:(a_ridge_end, slope)}: the roof falls away at the a1 end (0: the a0 end) instead of ending in a gable.
  over=.3 eave overhang, rake=(.3,.3) overhang past the two ends (use .12 where a part abuts a lower part of the same wing).
Two walls of different parts a few centimetres apart give doubled windows: give both the same number (the build then
fails with 'overlapping coplanar triangles'; the scratch helper cop.py shows where).
clip=True: a part that runs into the corner of a turn is cut to the record's outline.
ORDER of the list: the part that owns a place comes first: gablets and cross gables that stick out, then the tall parts,
then the low ones. Where two parts overlap, the higher roof is drawn (valleys and hips come out by themselves).
At a turn: let the parts run into each other past the corner, with clip=True on them.

Then, in the same file:
    HOUSE=dict(parts=[...], chimneys=[(u,v,top)], skylights=[(u,v)], vents=[(u,v)], door=(colours), shutter=colour or None,
               wall=colour, seed=int)
    def draw(m,b,lod,pieces): condo(m,b,lod,IDS[0],A,SEAT[IDS[0]],HOUSE)
    draw.angle=A;build=turned(draw)
SEAT: the number that condo_fit.py prints (the game's ground lies that much lower than the scan's ground).

INVENTED for the whole family: clapboard colour and lap siding look, white trim, window and door shapes and places, porch
forms, lamps, downpipes, meters, air conditioners, patios, walks. MEASURED in each building file."""
import os,sys,math,re,random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_route9_2_common import *                     # walls, roofs, openings (downtown 2), shop() and friends
import shapely
from shapely.geometry import Polygon,Point,box
from shapely.ops import unary_union

NAME,IDS='cloud_south_condos_common',[]                  # so that building every file in this folder stays harmless
TR='#e9e6dc';ROOF='#92928e';FDN='#9a968d';CONC='#aaa69b';BRICKC='#b3afa4';FRM='#e6e3da'
GL=('#2f3e46','#465459','#3a4a52','#27343b','#8c8a7c')

def ground(id_,ring,seat):
    """g(u,v): ground beside the walls, from scan/ground-south-condos.txt. ring: the outline in the building frame."""
    p=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'scan','ground-south-condos.txt')
    s=open(p).read().split(f'## {id_}\n')[1].split('## ')[0];up=float(re.search(r'raised (-?[\d.]+)',s).group(1))
    return slope(ring,{int(k):[float(x)+up for x in r.split()] for k,r in re.findall(r'edge (\d+) .*?: (.*)',s)},seat)

def splash(f,o,color,slot,h=.2,d=.012):
    """Darker, wavy foot of an outside wall (after the hadley-route9-west common file)."""
    for x0,x1 in free(f,o,f.ends[0]+.17,f.ends[1]-.17,-.9,h+.6,.16):
        k=max(1,round((x1-x0)/2.5));X=[x0+(x1-x0)*i/k for i in range(k+1)]
        for a,e in zip(X,X[1:]):za,ze=f.g(a)+h+.08*math.sin(a*2.1),f.g(e)+h+.08*math.sin(e*2.1);f.poly([(a,-d,f.g(a)-.3),(e,-d,f.g(e)-.3),(e,-d,ze),(a,-d,za)],slot,shade(color,.9))

def streaks(f,x0,x1,z,color,slot,seed=1,n=2,d=.024):
    """A few faint rain marks under a sill whose lower edge is at z."""
    r=random.Random(seed)
    for i in range(n):x=x0+(x1-x0)*(i+.2+r.random()*.5)/n;q(f,x,x+.05+r.random()*.07,z-.3-r.random()*.3,z-.04,d,shade(color,.93),slot)

# ------------------------------------------------------------ parts
def part(name,ang,a,wall,ridge,s=.66,floor=0.,over=.3,rake=(.3,.3),hip=None,walk='R',doors=(),garages=(),sliders=(),meters=(),
         acs=(),porches=(),patios=(),blank=(),upper=True,clip=False,decks=(),bays=(),shutter=True):
    s=s if isinstance(s,(tuple,list)) else (s,s)
    return dict(name=name,ang=ang,a=list(a),wall=list(wall),c=ridge[0],z=ridge[1],s=s,floor=floor,over=over,
                rake=rake if isinstance(rake,(tuple,list)) else (rake,rake),hip=hip or {},walk=walk,doors=doors,garages=garages,
                sliders=sliders,meters=meters,acs=acs,porches=porches,patios=patios,blank=blank,upper=upper,clip=clip,decks=decks,bays=bays,shutter=shutter)

def axes(P):
    t=math.radians(P['ang']);return (math.cos(t),math.sin(t)),(-math.sin(t),math.cos(t))
def pt(P,a,c):
    (ax,ay),(cx,cy)=axes(P);return (a*ax+c*cx,a*ay+c*cy)

def rect(P,a0,a1,c0,c1):
    return Polygon([pt(P,a0,c0),pt(P,a1,c0),pt(P,a1,c1),pt(P,a0,c1)])

def planes(P):
    (ax,ay),(cx,cy)=axes(P);c0,z,(sR,sL)=P['c'],P['z'],P['s']
    out=[(sR*cx,sR*cy,z-sR*c0),(-sL*cx,-sL*cy,z+sL*c0)]
    for end,(h,sh) in P['hip'].items():
        k=1 if end else -1;out.append((-k*sh*ax,-k*sh*ay,z+k*sh*h))
    return out

def body(P,ring,color=ROOF):
    """clip=True parts are also cut to the outline (widened by the eave), walls and roof."""
    a0,a1=P['a'];r0,r1=P['rake'];c0,c1=P['wall'];o=P['over']
    g=rect(P,a0-r0,a1+r1,c0-o,c1+o)
    if P['clip']:g=g.intersection(ring.buffer(o,join_style=2))
    g=max(parts(g),key=lambda x:x.area)
    return Body(g,planes(P),'roof_asphalt',color,TR,.18)

# ------------------------------------------------------------ small things
def unit_(f,x,d=.35):
    """Air conditioner outside a home, on a small pad."""
    z=f.g(x,d+.3)+.08;bx(f,x-.5,x+.5,d-.08,d+.8,z-.5,z,'#9d9a92','concrete','bd');bx(f,x-.4,x+.4,d,d+.7,z,z+.75,'#a7aaa4','metal_panel','d')
    f.tube((x,-d-.35,z+.75),(x,-d-.35,z+.8),.27,n=10,slot='metal',color='#585c5b')
    for k in (.2,.35,.5):q(f,x-.34,x+.34,z+k,z+k+.04,d+.71,'#777b78','metal')
    bx(f,x-.04,x+.04,0,.05,z+.2,z+1.1,'#d5d3ca','metal','b')

def lamp(f,x,z):
    bx(f,x-.07,x+.07,0,.09,z,z+.24,IRON,'metal','b');q(f,x-.045,x+.045,z+.04,z+.18,.096,'#e8dcae','lit_glass')

def louvre_round(f,x,z,r=.28):
    P=[(x+r*math.cos(math.pi/4*i+math.pi/8),z+r*math.sin(math.pi/4*i+math.pi/8)) for i in range(8)]
    f.poly([(a,-.03,b) for a,b in P],'wood',TR)
    for k in (-.14,0,.14):q(f,x-r*.62,x+r*.62,z+k-.03,z+k+.03,.036,'#6d6f6c','wood')

def visible(B,p,z,tol=.03):
    return height(B,*p)<=z+tol

def strip(m,P,B,a0,a1,c0,c1,lift,color,slot,edge,zf,skip=()):
    """Narrow raised band on the roof of part P, only where that roof is the one on top; zf(c) its height."""
    n=max(1,int((a1-a0)/.45));last=None;runs_=[]
    for i in range(n):
        x,y=a0+(a1-a0)*i/n,a0+(a1-a0)*(i+1)/n;am=(x+y)/2
        ok=all(abs(height(B,*pt(P,am,c))-zf(c))<.035 for c in (c0+.02,c1-.02))
        if ok:
            if runs_ and abs(runs_[-1][1]-x)<1e-6:runs_[-1][1]=y
            else:runs_.append([x,y])
    for x,y in runs_:
        Q=[pt(P,x,c0),pt(P,y,c0),pt(P,y,c1),pt(P,x,c1)];Z=[zf(c0),zf(c0),zf(c1),zf(c1)]
        T=[(*p,z+lift) for p,z in zip(Q,Z)];D=[(*p,z-.02) for p,z in zip(Q,Z)]
        m.poly(T,slot,color)
        for i in range(4):
            j=(i+1)%4
            if i not in skip:m.poly([D[i],D[j],T[j],T[i]],slot,edge)

def chimney(m,B,u,v,top,ang,lod):
    """Boxed chimney: sided shaft, cap and metal flue."""
    z0=height(B,u,v)-.45
    if top<z0+.8:top=z0+.9
    t=Mesh();t.box(-.42,.42,-.31,.31,z0,top,'clapboard','#aba89d','du' if lod else 'd')
    if not lod:
        t.box(-.49,.49,-.38,.38,top+.002,top+.09,'metal','#77756e','')
        for x in (-.17,.17):t.tube((x,0,top+.09),(x,0,top+.32),.08,.08,8,'metal','#4f504e')
        t.box(-.44,.44,-.33,.33,z0+.34,z0+.46,'metal','#66645e','du')
    m.add(t,at=(u,v,0),yaw=math.radians(ang))

def sky(m,B,P,u,v):
    """Roof window on the slope of part P."""
    (ax,ay),(cx,cy)=axes(P);a,c=u*ax+v*ay,u*cx+v*cy;w,l=.62,.9
    Z=lambda a_,c_,e:(*pt(P,a_,c_),height(B,*pt(P,a_,c_))+e)
    def ring_(x0,x1,y0,y1,e,sl,co):m.poly([Z(x0,y0,e),Z(x1,y0,e),Z(x1,y1,e),Z(x0,y1,e)],sl,co)
    a0,a1,c0,c1=a-w/2,a+w/2,c-l/2,c+l/2
    for q_ in ((a0,a1,c0,c0+.08),(a0,a1,c1-.08,c1),(a0,a0+.08,c0+.08,c1-.08),(a1-.08,a1,c0+.08,c1-.08)):ring_(*q_,.11,'metal','#5c5f60')
    ring_(a0+.08,a1-.08,c0+.08,c1-.08,.09,'glass','#4d5f68')
    E=[(a0,c0),(a1,c0),(a1,c1),(a0,c1)]
    for i in range(4):
        p,q_=E[i],E[(i+1)%4];m.poly([Z(*p,-.02),Z(*q_,-.02),Z(*q_,.11),Z(*p,.11)],'metal','#4e5152')

def facepts(P,face,at,half=1.):
    """Two points of the wall of a face around a place, outside on the right."""
    a0,a1=P['a'];c0,c1=P['wall']
    if face=='R':return pt(P,at-half,c0),pt(P,at+half,c0)
    if face=='L':return pt(P,at+half,c1),pt(P,at-half,c1)
    if face=='E1':return pt(P,a1,at-half),pt(P,a1,at+half)
    return pt(P,a0,at+half),pt(P,a0,at-half)

def wall_ground(g,p0,p1):
    """Ground under the wall frame of p0-p1: x along the wall, d metres out."""
    L=math.dist(p0,p1);ux,uy=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L
    return lambda x,d=.4:g(p0[0]+ux*x+uy*d,p0[1]+uy*x-ux*d)

def porch(m,P,fc,at,w,d,g,ze=None,lod=0):
    """Entry porch: a small gable towards the walk on two posts; its back runs into the main roof."""
    p0,p1=facepts(P,fc,at);zf=P['floor'];ze=zf+2.3 if ze is None else ze
    def fn(f,L):
        x0,x1,xm=1-w/2,1+w/2,1.;rise=w/2*.55;zr=ze+rise;back=.5;th=.14
        for a_,b_,za,zb in ((x0-.14,xm,ze-.08,zr),(xm,x1+.14,zr,ze-.08)):
            f.poly([(a_,-d-.2,za),(b_,-d-.2,zb),(b_,back,zb),(a_,back,za)],'roof_asphalt',ROOF)
            f.poly([(a_,back,za-th),(b_,back,zb-th),(b_,-d-.2,zb-th),(a_,-d-.2,za-th)],'wood',shade(TR,.92))
            f.poly([(a_,-d-.2,za-th),(b_,-d-.2,zb-th),(b_,-d-.2,zb),(a_,-d-.2,za)],'wood',TR)
        for x,s_ in ((x0-.14,-1),(x1+.14,1)):
            Q=[(x,-d-.2,ze-.08-th),(x,back,ze-.08-th),(x,back,ze-.08),(x,-d-.2,ze-.08)];f.poly(Q if s_>0 else Q[::-1],'wood',TR)
        f.poly([(x0+.02,-d-.02,ze-.2),(x1-.02,-d-.02,ze-.2),(x1-.02,-d-.02,ze-.14),(xm,-d-.02,zr-th),(x0+.02,-d-.02,ze-.14)],'clapboard',shade(TR,.95))
        zg=[g(p0[0]+(p1[0]-p0[0])*t,p0[1]+(p1[1]-p0[1])*t) for t in (.25,.5,.75)]
        z0=max(zf,zg[1]+.07,zg[0]+.02,zg[2]+.02)                 # the door's threshold
        if not lod:                                              # landing under door and both posts, one step where it is high
            gw=wall_ground(g,p0,p1);front=min(gw(x,d) for x in (x0,1.,x1))
            bx(f,x0-.06,x1+.06,0,d+.06,min(front,min(zg))-.5,max(z0-.015,max(zg)+.055),'#a5a197','concrete','bd')
            if z0-front>.24:bx(f,x0+.1,x1-.1,d+.06,d+.4,gw(1.,d+.4)-.5,(z0+front)/2,'#a5a197','concrete','bd')
        if lod:
            for x in (x0+.12,x1-.12):bx(f,x-.07,x+.07,d-.22,d-.08,g(*p0)-.3,ze-.2,TR,'wood','bdu')
            return
        bx(f,x0,x1,d-.22,d-.02,ze-.34,ze-.2,TR,'wood','')
        for x in (x0+.12,x1-.12):
            bx(f,x-.07,x+.07,d-.2,d-.06,z0-.03,ze-.34,TR,'wood','bdu');bx(f,x-.1,x+.1,d-.23,d-.03,ze-.5,ze-.42,TR,'wood','')
    face(m,p0,p1,fn)

def patio(m,P,fc,at,w,d,g,fin=True):
    p0,p1=facepts(P,fc,at)
    def fn(f,L):
        mid=((p0[0]+p1[0])/2,(p0[1]+p1[1])/2);ux,uy=(p1[0]-p0[0])/2,(p1[1]-p0[1])/2
        z=max(g(mid[0]+uy*d/2+ux*k,mid[1]-ux*d/2+uy*k) for k in (-w/2,0,w/2))+.06
        bx(f,1-w/2,1+w/2,.02,d,z-.6,z,CONC,'concrete','bd')
        if fin:
            x=1+w/2-.05;bx(f,x-.05,x+.05,.04,1.5,z+.02,z+1.75,'#8d8578','wood','d')
            for zz in (z+.12,z+1.5):bx(f,x-.075,x-.055,.06,1.48,zz,zz+.12,'#7d766a','wood','r')
    face(m,p0,p1,fn)

def tiles(q):
    """Every polygon of an intersection, thin strips too (parts() drops those, which left walks without an edge)."""
    return [x for x in getattr(q,'geoms',[q]) if x.geom_type=='Polygon' and x.area>1e-4]

def walks(m,areas,foot,g,lod):
    """Concrete walks on the ground. areas: shapely polygons; foot: the walls, which they stop at."""
    if lod or not areas:return
    W_=unary_union(areas).difference(foot.buffer(.03))
    seen=set()
    for p in parts(W_):
        p=p.simplify(.01);x0,y0,x1,y1=p.bounds;rim=p.boundary
        for i in range(int((x1-x0)/1.6)+1):
            for j in range(int((y1-y0)/1.6)+1):
                for c in tiles(p.intersection(box(x0+i*1.6,y0+j*1.6,x0+(i+1)*1.6,y0+(j+1)*1.6))):
                    for t in shapely.constrained_delaunay_triangles(c).geoms:
                        C=list(shapely.geometry.polygon.orient(t).exterior.coords)[:3]
                        m.poly([(a,b,g(a,b)+.04) for a,b in C],'concrete',CONC)
                    C=list(shapely.geometry.polygon.orient(c).exterior.coords)
                    for a,b in zip(C,C[1:]):                        # sides of the slab, down into the ground: only the stretch on the rim
                        L=math.dist(a,b)
                        if L<.02:continue
                        T=[k/24 for k in range(25)];on=[rim.distance(Point(a[0]+(b[0]-a[0])*(t+1/48),a[1]+(b[1]-a[1])*(t+1/48)))<1e-3 for t in T[:-1]]
                        k=0
                        while k<24:
                            if not on[k]:k+=1;continue
                            e=k
                            while e<24 and on[e]:e+=1
                            P=[(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,g(*a)+(g(*b)-g(*a))*t+.04) for t in (T[k],T[e])]
                            key=frozenset((round(q_[0],2),round(q_[1],2)) for q_ in P)
                            if key not in seen:m.poly([(*P[0][:2],P[0][2]-.44),(*P[1][:2],P[1][2]-.44),P[1],P[0]],'concrete',shade(CONC,.85))
                            seen.add(key);k=e

WOOD_D='#8a7d6b'

def deck(m,P,fc,at,w,d,g):
    """Wooden deck at floor height on posts, with a rail on its three open sides."""
    p0,p1=facepts(P,fc,at)
    def fn(f,L):
        x0,x1=1-w/2,1+w/2;gw=wall_ground(g,p0,p1);gz=[gw(x,y) for x in (x0,1.,x1) for y in (.1,d)]
        z=max(P['floor']-.06,max(gz)+.18)
        bx(f,x0,x1,.02,d,z-.14,z,WOOD_D,'wood','')
        for x in (x0+.08,1.,x1-.08):bx(f,x-.06,x+.06,d-.14,d-.04,min(gz)-.4,z-.14,WOOD_D,'wood','bd')
        for x in (x0+.04,x0+w/3,x0+2*w/3,x1-.04):bx(f,x-.045,x+.045,d-.09,d,z,z+.95,WOOD_D,'wood','d')
        for x in (x0+.04,x1-.04):
            bx(f,x-.045,x+.045,.06,.15,z,z+.95,WOOD_D,'wood','d');bx(f,x-.04,x+.04,.15,d-.09,z+.87,z+.93,WOOD_D,'wood','')
        bx(f,x0+.085,x1-.085,d-.08,d-.01,z+.87,z+.93,WOOD_D,'wood','')
        for k in range(1,int(w/.3)):
            x=x0+w*k/int(w/.3);bx(f,x-.02,x+.02,d-.065,d-.025,z+.02,z+.87,WOOD_D,'wood','du')
    face(m,p0,p1,fn)

def bay(f,x,w,zf,color,lod):
    """Shallow box bay with its own small shingled roof."""
    z0,z1,d=zf+.55,zf+2.15,.45;x0,x1=x-w/2,x+w/2
    bx(f,x0,x1,0,d,z0,z1,color,'clapboard','b')
    f.poly([(x0-.1,-d-.12,z1+.04),(x1+.1,-d-.12,z1+.04),(x1+.1,.02,z1+.42),(x0-.1,.02,z1+.42)],'roof_asphalt',ROOF)
    f.poly([(x0-.1,.02,z1+.02),(x1+.1,.02,z1+.02),(x1+.1,-d-.12,z1+.02),(x0-.1,-d-.12,z1+.02)],'wood',TR)
    f.poly([(x0-.1,-d-.12,z1+.02),(x1+.1,-d-.12,z1+.02),(x1+.1,-d-.12,z1+.04),(x0-.1,-d-.12,z1+.04)],'wood',TR)
    for xx,s_ in ((x0-.1,-1),(x1+.1,1)):
        Q=[(xx,-d-.12,z1+.02),(xx,.02,z1+.02),(xx,.02,z1+.42),(xx,-d-.12,z1+.04)];f.poly(Q if s_>0 else Q[::-1],'wood',TR)
    if lod:return
    bx(f,x0-.06,x1+.06,0,d+.05,z0-.12,z0,TR,'wood','')
    n=3;cw=(w-.16)/n
    for k in range(n):
        a=x0+.08+k*cw;q(f,a+.05,a+cw-.05,z0+.14,z1-.16,d+.015,GL[1],'glass')
        for xa,xb,za,zb in ((a,a+.05,z0+.09,z1-.11),(a+cw-.05,a+cw,z0+.09,z1-.11),(a+.05,a+cw-.05,z0+.09,z0+.14),(a+.05,a+cw-.05,z1-.16,z1-.11),(a+.05,a+cw-.05,(z0+z1)/2,(z0+z1)/2+.04)):
            q(f,xa,xb,za,zb,d+.03,FRM,'wood')

# ------------------------------------------------------------ the builder
def condo(m,b,lod,id_,A,seat,H):
    R=square(uv(b['ring'],A));g=ground(id_,R,seat);Ring=Polygon(R).buffer(0);P_=H['parts'];wall_c=H.get('wall','#b4b1a5')
    B={P['name']:body(P,Ring) for P in P_};lim=Ring;taken=Polygon();zones=[];full={}
    for P in P_:
        g_=rect(P,*P['a'],*P['wall']);full[P['name']]=g_.intersection(lim) if P['clip'] else g_
    for P in P_:
        g_=full[P['name']].difference(taken);taken=unary_union([taken,full[P['name']]])
        for a_ in parts(g_):
            a_=shapely.geometry.polygon.orient(a_.simplify(.02))
            if a_.area<.4:continue
            use=[B[P['name']]]+[B[o['name']] for o in P_ if o is not P and full[o['name']].intersection(a_).area>.25]
            zones.append(dict(name=P['name'],poly=a_,deck=0,top=.4,roof=False,o=dict(bodies=use),part=P))
    low=min(g(*p) for p in R);foot=max(low-.4,-2.6);ids={id(z):z for z in zones};doors=H.get('door',('#6e2f2a','#33473b','#2f3f57'))
    used=set();count=[0]
    def look(z,nb,L,s,p0,p1):
        P=z['part'];(ax,ay),(cx,cy)=axes(P);ux,uy=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L;n=(uy,-ux)
        na=n[0]*ax+n[1]*ay;nc=n[0]*cx+n[1]*cy
        face='L' if nc>.72 else 'R' if nc<-.72 else 'E1' if na>.72 else 'E0' if na<-.72 else 'X'
        zf=P['floor'];rng=random.Random(f"{H.get('seed',1)}-{P['name']}-{face}-{round(p0[0],1)}");o=[];marks=[];marks_p=[]
        def here(f_,at_):
            if f_!=face:return None
            a0,a1=P['a'];c0,c1=P['wall']
            p=pt(P,at_,c0) if f_=='R' else pt(P,at_,c1) if f_=='L' else pt(P,a1 if f_=='E1' else a0,at_)
            x=(p[0]-p0[0])*ux+(p[1]-p0[1])*uy;d=(p[0]-p0[0])*n[0]+(p[1]-p0[1])*n[1]
            return x if .05<x<L-.05 and abs(d)<1.2 else None
        gx=lambda x,d=.4:g(p0[0]+ux*x+uy*d,p0[1]+uy*x-ux*d)
        if nb is None:
            for i,(f_,at_) in enumerate(P['doors']):
                x=here(f_,at_)
                if x is None:continue
                z0=max(zf,gx(x)+.07,gx(x-.5)+.02,gx(x+.5)+.02);leaf=doors[(count[0]+H.get('seed',1))%len(doors)];count[0]+=1
                o.append(W(x,.95,z0,z0+2.1,door=True,solid=True,leaf=leaf,frame=FRM,depth=.11,sill=False,head=None,case=TR))
                if any(pf==f_ and abs(pa-at_)<pw/2 for pf,pa,pw,*_ in P['porches']):o[-1]['nostep']=True
                side_=x+.92 if x+1.3<L else x-.92
                o.append(shop(side_,.34,z0+.25,z0+2.05,0,3,FRM,sill=False,depth=.09,glass=GL[1],case=TR));marks.append(x)
            for f_,at_,w in P['garages']:
                x=here(f_,at_)
                if x is None:continue
                z0=max(gx(x-w/2),gx(x),gx(x+w/2))+.04
                r_=roll(x,w,z0,z0+2.2,leaf='#d9d6cb',light=0,case=TR);r_['nostep']=True;o.append(r_);marks.append(x-w/2-.3)
            for f_,at_ in P['sliders']:
                x=here(f_,at_)
                if x is None:continue
                z0=max(zf+.05,gx(x-.9)+.22,gx(x+.9)+.22);o.append(shop(x,1.8,z0,z0+2.05,1,0,FRM,sill=False,depth=.11,glass=GL[rng.randrange(5)],case=TR))
            porch_=[(x-pw/2-.15,x+pw/2+.15) for pf,pa,pw,*_ in P['porches'] for x in [here(pf,pa)] if x is not None]
            marks_p.extend(porch_)
            if face not in P['blank']:
                bays_=[(x,w) for f_,at_,w in P['bays'] for x in [here(f_,at_)] if x is not None]
                busy=sorted([(q_['x0']-.35,q_['x1']+.35) for q_ in o]+[(x-w/2-.3,x+w/2+.3) for x,w in bays_]+porch_);t=.3;free_=[]
                for x0,x1 in busy+[(L-.3,L-.3)]:
                    if x0-t>.95:free_.append((t,x0))
                    t=max(t,x1)
                backside=face not in (P['walk'],'E0','E1')
                for x0,x1 in free_:
                    l=x1-x0;k=max(1,round(l/3.1))
                    for i in range(k):
                        c=x0+l*(i+.5)/k;room=l/k;big=room>2.3
                        w=min(1.0,room-.3);two=big and rng.random()<.55
                        if two:w=1.65
                        if w<.55:continue
                        a_c=(p0[0]+ux*c)*ax+(p0[1]+uy*c)*ay;home=(int((a_c+100)//6.2)+H.get('seed',1))%3       # homes differ
                        if backside and two and home==2 and room>2.8:w=2.25
                        if backside and two and home==0:two=False;w=min(1.0,room-.3)
                        if backside and big and home==0 and (i+rng.randrange(2))%2==0:
                            z0=max(zf+.05,gx(c-.9)+.22,gx(c+.9)+.22);o.append(shop(c,1.75,z0,z0+2.03,1,0,FRM,sill=False,depth=.11,glass=GL[rng.randrange(5)],case=TR))
                        else:
                            z0=max(zf+.9,gx(c)+.45);o.append(shop(c,w,z0,max(zf+2.12,z0+.8),1 if two else 0,1,FRM,sill=False,depth=.11,glass=GL[rng.randrange(5)],case=TR))
                        if P['upper'] and B[P['name']].z(p0[0]+ux*c,p0[1]+uy*c)>zf+4.85:     # only under a high eave
                            z1=zf+3.55;w2=min(w,1.0) if not two else 1.5;o.append(shop(c,w2,z1,z1+1.15,1 if two else 0,1,FRM,sill=False,depth=.11,glass=GL[rng.randrange(5)],case=TR))
            for x0,x1 in porch_ if P['upper'] and face not in P['blank'] else ():   # the rooms over the porches
                c=(x0+x1)/2;z1=zf+3.55
                if B[P['name']].z(p0[0]+ux*c,p0[1]+uy*c)>zf+4.85 and .65<c<L-.65 and not any(q_['z1']>z1 and q_['x0']<c+.75 and q_['x1']>c-.75 for q_ in o):
                    o.append(shop(c,1.0,z1,z1+1.15,0,1,FRM,sill=False,depth=.11,glass=GL[rng.randrange(5)],case=TR))
        def dress(f,L,ops):
            if L<.35:return
            if nb is None:
                for f_,at_,w in P['bays']:
                    x=here(f_,at_)
                    if x is not None:bay(f,x,w,zf,wall_c,lod)
            if lod:return
            a_,b_=f.ends
            if nb is None:
                boards(f,L,ops,TR,zf-.14)
                if min(f.g(x,.05) for x in (0,L/2,L))>zf-.45:splash(f,ops,wall_c,'clapboard',.2)
                for x in {max(.2,q_['x0']-.34) for q_ in ops if q_.get('door')}:
                    d_=min((q_ for q_ in ops if q_.get('door')),key=lambda q_:abs(q_['x0']-.34-x))
                    if not any(q_ is not d_ and q_['x0']<x+.1 and q_['x1']>x-.1 for q_ in ops):lamp(f,x,d_['z0']+1.65)
                if face in('R','L') and L>3.5:
                    for x in (a_+.3,b_-.3):
                        if (x<L/2 and not f.seam[0] and p0 is not None) or (x>L/2 and not f.seam[1]):
                            if not any(q_['x0']-.1<x<q_['x1']+.1 for q_ in ops) and rng.random()<.6:spout(f,x,at(f.top,x)-.22,TR)
                for f_,at_ in P['meters']:
                    x=here(f_,at_)
                    if x is not None and (face,at_,'m') not in used:used.add((face,at_,'m'));meter(f,x,gx(x,.1)+1.4,n=2)
                for f_,at_ in P['acs']:
                    x=here(f_,at_)
                    if x is not None:unit_(f,x)
                if H.get('shutter') and P['shutter'] and face==P['walk']:
                    for d_ in ops:
                        if not d_.get('door') and .8<d_['x1']-d_['x0']<1.2 and d_['z1']-d_['z0']<1.5:
                            if not any(q_ is not d_ and q_['x0']<d_['x1']+1.15 and q_['x1']>d_['x0']-1.15 and abs(q_['z0']-d_['z0'])<1 for q_ in ops) and d_['x0']>.6 and d_['x1']<L-.6 \
                               and not any(d_['z0']<zf+2.9 and a0_<d_['x1']+.7 and a1_>d_['x0']-.7 for a0_,a1_ in marks_p):   # none under a porch
                                shutters(f,[d_],H['shutter'] if P['shutter'] is True else P['shutter'])
                for q_ in ops:
                    if not q_.get('door') and rng.random()<.14:streaks(f,q_['x0'],q_['x1'],q_['z0']-.06,wall_c,'clapboard',rng.randrange(99),2)
            if face in('E0','E1') and L>4:
                x=max(range(9),key=lambda i:at(f.top,L*(i+1)/10));x=L*(x+1)/10;zt=at(f.top,x)
                base=max(at(f.top,.05),at(f.top,L-.05,False))
                if zt-base>1.2 and zt-.75>max(at(f.low,x)+.4,max((q_['z1'] for q_ in ops),default=-9)+.5):louvre_round(f,x,zt-.72,.27)
        return dict(color=wall_c,slot='clapboard',ops=o,base=(zf-.14,'concrete',FDN) if nb is None else None,extra=dress)
    M=Mesh();BB=stand(M,zones,lod,foot,look,cope=TR,g=g)
    # ---- roofs: ridge caps, gutters, steps between parts, chimneys, skylights, pipes
    for P in P_:
        a0,a1=P['a'];r0,r1=P['rake'];c,z,(sR,sL)=P['c'],P['z'],P['s'];c0,c1=P['wall'];o=P['over'];body_=B[P['name']]
        zf_=lambda y,P=P,body_=body_:body_.z(*pt(P,(P['a'][0]+P['a'][1])/2,y))
        zr=lambda y,c=c,z=z,sR=sR,sL=sL:z-(sR*(c-y) if y<c else sL*(y-c))
        if lod:continue
        ha=P['hip'].get(0,(a0-r0,0))[0]+.014;hb=P['hip'].get(1,(a1+r1,0))[0]-.014
        for y0,y1,sk in ((c-.17,c,2),(c,c+.17,0)):strip(M,P,BB,ha,hb,y0,y1,.035,shade(ROOF,.86),'roof_asphalt',shade(ROOF,.75),zr,(sk,))
        for y0,y1 in ((c0-o-.1,c0-o+.01),(c1+o-.01,c1+o+.1)):
            n=max(1,int((a1-a0)/.5));run=[]
            for i in range(n+1):
                x=a0+(a1-a0)*(i+.5)/n;ym=c0-o+.06 if y0<c else c1+o-.06
                ok=i<n and abs(height(BB,*pt(P,x,ym))-zr(ym))<.03 and not Ring.buffer(-.9).contains(Point(pt(P,x,ym)))
                if ok:run.append(x)
                elif run:
                    if len(run)>2:
                        x0_,x1_=run[0]-.2,run[-1]+.2;ze=zr(c0-o if y0<c else c1+o)
                        Q=[pt(P,x0_,y0),pt(P,x1_,y0),pt(P,x1_,y1),pt(P,x0_,y1)];T=[(*p,ze-.02) for p in Q];D=[(*p,ze-.14) for p in Q]
                        M.poly(T,'metal','#d9d7ce');M.poly(D[::-1],'metal','#bcbab2')
                        for k in range(4):j=(k+1)%4;M.poly([D[k],D[j],T[j],T[k]],'metal','#d2d0c7')
                    run=[]
    for hi in P_:                                                   # the step at a party wall: capped rake above, flashing below
        for lo in P_:
            if hi is lo or abs(hi['ang']-lo['ang'])>.1 or hi['z']<lo['z']+.35:continue
            for end,oe,k in ((0,1,-1),(1,0,1)):
                x=hi['a'][end]
                if abs(x-lo['a'][oe])>.45:continue
                y0=max(hi['wall'][0],lo['wall'][0]);y1=min(hi['wall'][1],lo['wall'][1])
                if y1-y0<1 or lod:continue
                edge=x+k*hi['rake'][end]
                cuts=sorted({y0,y1,*[v for v in (hi['c'],lo['c']) if y0<v<y1]})
                for p_,q_ in zip(cuts,cuts[1:]):
                    for P,e0,e1,lift,co in ((hi,min(edge,edge-k*.2),max(edge,edge-k*.2),.11,'#cfccc2'),(lo,min(x,x+k*.24),max(x,x+k*.24),.05,'#5d5f5e')):
                        zz=lambda y,P=P:P['z']-(P['s'][0]*(P['c']-y) if y<P['c'] else P['s'][1]*(y-P['c']))
                        if P is lo and zz((p_+q_)/2)>height(BB,*pt(P,(e0+e1)/2,(p_+q_)/2))+.05:continue
                        Q=[pt(P,e0,p_),pt(P,e1,p_),pt(P,e1,q_),pt(P,e0,q_)];Z=[zz(p_),zz(p_),zz(q_),zz(q_)]
                        if any(height(BB,*pt(P,(e0+e1)/2,y))>zz(y)+.2 for y in (p_+.05,q_-.05)):continue
                        T=[(*p,h+lift) for p,h in zip(Q,Z)];D=[(*p,h-.01) for p,h in zip(Q,Z)];M.poly(T,'metal',co)
                        for i in range(4):
                            j=(i+1)%4
                            if (i==0 and p_>y0+.01) or (i==2 and q_<y1-.01):continue
                            M.poly([D[i],D[j],T[j],T[i]],'metal',shade(co,.85))
    byname={P['name']:P for P in P_}
    def top_part(u,v):
        return max((P for P in P_ if B[P['name']].poly.contains(Point(u,v))),key=lambda P:B[P['name']].z(u,v))
    for u,v,top in H.get('chimneys',()):chimney(M,BB,u,v,top,top_part(u,v)['ang'],lod)
    if not lod:
        for u,v in H.get('skylights',()):sky(M,BB,top_part(u,v),u,v)
        vents(M,BB,H.get('vents',()),.3,.055,'#55585a')
    foot_=unary_union([z['poly'].buffer(.02,join_style=2) for z in zones])
    areas=[]
    for P in P_:
        zf=P['floor']
        for f_,at_,w,d,*e in P['porches']:porch(M,P,f_,at_,w,d,g,e[0] if e else None,lod)
        if lod:continue
        for f_,at_,w,d in P['patios']:patio(M,P,f_,at_,w,d,g)
        for f_,at_,w,d in P['decks']:deck(M,P,f_,at_,w,d,g)
        for f_,at_ in P['doors']:                                   # path from each door to the walk
            p0,p1=facepts(P,f_,at_,.6);l=math.dist(p0,p1);nx,ny=(p1[1]-p0[1])/l,-(p1[0]-p0[0])/l
            areas.append(Polygon([p0,(p0[0]+nx*2.3,p0[1]+ny*2.3),(p1[0]+nx*2.3,p1[1]+ny*2.3),p1]))
    for n_,a0,a1,off in H.get('walk',()):                            # (part, a0, a1, metres out from its walk wall)
        P=byname[n_];c0,c1=P['wall'];y=c0-off if P['walk']=='R' else c1+off
        areas.append(rect(P,a0,a1,y-.6,y+.6))
    walks(M,areas,foot_,g,lod)
    for i,p in enumerate(M.v):                                      # nothing deeper than 1.4 m under the ground
        zz=g(p[0],p[1])-1.4
        if p[2]<zz:M.v[i]=(p[0],p[1],zz)
    m.add(M)
