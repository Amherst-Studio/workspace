"""Helpers of the umass-south batch (not a landmark itself): the parts of the center, outer and north batches it uses, and a few more."""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_umass_center_common import *
from cloud_umass_north import band as belt,spout,rollup,hood,prism,ribs,fascia,frame_panel,rot,into
from cloud_umass_north_shade import stuck

NAME,IDS='cloud_umass_south',[]      # so that building every file in this folder stays harmless

def doors_on(DOORS,p0,p1,L,tol=.4):
    """Doors [((u,v),width,kind)] that stand on the wall p0-p1: [(x,width,kind)]."""
    ux,uy=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L;o=[]
    for c,w,k in DOORS:
        x=(c[0]-p0[0])*ux+(c[1]-p0[1])*uy
        if abs((c[0]-p0[0])*uy-(c[1]-p0[1])*ux)<tol and w/2+.12<x<L-w/2-.12:o.append((x,w,k))
    return o

def laps(f,o,a,e,z0,z1,step,color,slot,d=.008,t=.028):
    """Fine horizontal lines (boards, metal laps, brick courses) that stop at the openings."""
    z=math.ceil(z0/step)*step
    while z<z1:
        x=a
        for x0,x1 in sorted((k['x0']-.12,k['x1']+.12) for k in o if k['z0']-.1<z+.02 and k['z1']+.14>z)+[(e,e)]:
            if x0-x>.05:q(f,x,x0,z,z+t,d,color,slot)
            x=max(x,x1)
        z+=step

def casing(f,k,color,w=.1,d=.055,slot='paint',sill=True):
    """Flat frame round one opening."""
    x0,x1,z0,z1=k['x0'],k['x1'],k['z0'],k['z1']
    for a,c,p,r in ((x0-w,x1+w,z1,z1+w*1.2),(x0-w,x0,z0,z1),(x1,x1+w,z0,z1))+(((x0-w-.04,x1+w+.04,z0-.09,z0),) if sill and not k.get('door') else ()):bx(f,a,c,0,d,p,r,color,slot,'')

# ---- pitched roofs from planes: z = a*u + b*v + c
def plane(p,z,n,s):
    """Roof plane that has height z along the eave through point p and rises s metres per metre inwards; n: outward side 'NESW'."""
    a,b={'N':(0,-s),'S':(0,s),'E':(-s,0),'W':(s,0)}[n];return (a,b,z-a*p[0]-b*p[1])

def envelope(poly,groups):
    """Upper envelope of several hip roofs over poly. groups: [[(name, plane)..]..], each group is the lowest of its planes.
    -> [(name, plane, polygon)]"""
    B=box(*[c+d for c,d in zip(poly.bounds,(-5,-5,5,5))])
    def under(p,r):                                            # where p <= r
        a,b,c=p[0]-r[0],p[1]-r[1],p[2]-r[2]
        if abs(a)+abs(b)<1e-9:return B if c<=1e-9 else Polygon()
        x,y=(B.bounds[0]+B.bounds[2])/2,(B.bounds[1]+B.bounds[3])/2;n=math.hypot(a,b);k=(a*x+b*y+c)/n;px,py=x-a/n*k,y-b/n*k;R=300;t=(-b/n*R,a/n*R);o=(-a/n*R,-b/n*R)
        return B.intersection(Polygon([(px+t[0],py+t[1]),(px-t[0],py-t[1]),(px-t[0]+o[0],py-t[1]+o[1]),(px+t[0]+o[0],py+t[1]+o[1])]))
    def cell(i,G):
        r=poly
        for j,(_,p) in enumerate(G):
            if j!=i:r=r.intersection(under(G[i][1],p))
        return r
    C=[[cell(i,G) for i in range(len(G))] for G in groups];out=[]
    for a,G in enumerate(groups):
        for i,(n,p) in enumerate(G):
            r=C[a][i]
            for b,H in enumerate(groups):
                if b==a or r.is_empty:continue
                r=S.unary_union([r.intersection(C[b][j]).intersection(under(H[j][1],p)).buffer(.003,join_style=2) for j in range(len(H))]).buffer(-.003,join_style=2)
            for k in getattr(r,'geoms',[r]):
                if k.geom_type=='Polygon' and k.area>.03:out.append((n,p,S.geometry.polygon.orient(k.simplify(.004))))
    return out

def pitched(m,facets,lod,color,slot='roof_slate',skip=(),flatc='#77756f'):
    """Draw the facets of envelope(); level ones become membrane."""
    for n,p,g in facets:
        if n in skip:continue
        lv=abs(p[0])+abs(p[1])<1e-9
        K=[g]
        for h in g.interiors:                                  # cut round a hole into four pieces without one
            a,b,c,d=h.bounds;X=9e2;K=[r for k in K for q_ in ((-X,-X,X,b),(-X,d,X,X),(-X,b,a,d),(c,b,X,d)) for r in parts(k.intersection(box(*q_)))]
        for k in K:flat(m,k,lambda x,y,p=p:p[0]*x+p[1]*y+p[2],'roof_membrane' if lv else slot,flatc if lv else color)

def eaves(m,R,W_,zf,lod,trim,depth=.3,gutter=None):
    """Fascia along the eave outline R with a soffit back to the wall outline W_ (same number of corners). zf(p): roof height."""
    n=len(R)
    for i in range(n):
        a,c=R[i],R[(i+1)%n];za,zc=zf(a),zf(c)
        m.poly([(*a,za-depth),(*c,zc-depth),(*c,zc),(*a,za)],'wood',trim)
        if lod:continue
        s,t=W_[i],W_[(i+1)%n];m.poly([(*s,za-depth),(*t,zc-depth),(*c,zc-depth),(*a,za-depth)],'wood',trim)
        if gutter:face(m,a,c,lambda f,L:bx(f,0,L,0,.13,za-.16,za-.02,gutter,'metal','b') if abs(za-zc)<.02 else None)

def inset(R,d):
    """Outline moved d inwards, corner by corner."""
    P=S.geometry.polygon.orient(Polygon(R)).buffer(-d,join_style=2);Q=list(S.geometry.polygon.orient(P).exterior.coords)[:-1]
    return [min(Q,key=lambda q:math.dist(p,q)) for p in R]

def brackets(f,L,z0,z1,d,color,step=.62,w=.16):
    """Row of wooden brackets under an eave."""
    n=max(1,round(L/step))
    for x in bays(L,n):bx(f,x-w/2,x+w/2,0,d,z0,z1,color,'wood','b')

# ---- glass houses
PANE=('#9db3b3','#a9bdbb','#93abac');BAR='#dfe3e1'
def glassroof(m,a,c,d,b,n,lod,vents=0):
    """Glazed slope: a,c the lower corners (left to right seen from outside), b,d above them; n panes with raised bars."""
    mix3=lambda p,r,t:tuple(p[i]+(r[i]-p[i])*t for i in range(3))
    u=[c[i]-a[i] for i in range(3)];v=[b[i]-a[i] for i in range(3)];N=(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]);l=math.sqrt(sum(x*x for x in N));N=[x/l for x in N];W0=math.dist(a,c)
    up=lambda p,h:tuple(p[i]+N[i]*h for i in range(3));lo=lambda t:mix3(a,c,t);hi_=lambda t:mix3(b,d,t);k=1 if lod else max(1,n//4)
    for i in range(k):m.poly([lo(i/k),lo((i+1)/k),hi_((i+1)/k),hi_(i/k)],'glass',PANE[(i*2)%3])
    if lod:return
    for i in range(n+1):
        w=(.05 if i%4==0 else .025)/W0;t0,t1=max(0,i/n-w),min(1,i/n+w);h=.05
        m.poly([up(lo(t0),h),up(lo(t1),h),up(hi_(t1),h),up(hi_(t0),h)],'metal',BAR)
        m.poly([lo(t0),up(lo(t0),h),up(hi_(t0),h),hi_(t0)],'metal',BAR);m.poly([lo(t1),hi_(t1),up(hi_(t1),h),up(lo(t1),h)],'metal',BAR)
    for i in range(1,n-3,8) if vents else ():
        A,C=mix3(hi_((i+.1)/n),lo((i+.1)/n),.2),mix3(hi_((i+3.9)/n),lo((i+3.9)/n),.2);D,E=up(hi_((i+3.9)/n),.08),up(hi_((i+.1)/n),.08);A=(A[0],A[1],A[2]+.4);C=(C[0],C[1],C[2]+.4)
        P=[A,C,D,E];m.poly(P,'glass','#b4c6c4');m.poly([(x,y,z-.05) for x,y,z in P][::-1],'metal',BAR);m.poly([(A[0],A[1],A[2]-.07),(C[0],C[1],C[2]-.07),C,A],'metal',BAR)

def glasswall(f,L,z0,sill,top,n,lod,foot='#b9b2a4',slot='concrete',door=None,g=0):
    """Glazed wall over a low foot wall; top(x): its height. door: x of a door, g: the ground there."""
    f.poly([(0,0,z0),(L,0,z0),(L,0,sill),(0,0,sill)],slot,foot);k=max(1,n//4) if lod else n;X=[L*j/k for j in range(k+1)]
    if any(abs(top(L/2)-(top(0)+top(L))/2)>.05 for _ in (0,)) and not any(abs(x-L/2)<.01 for x in X):X=sorted(X+[L/2])
    for j,(u,v) in enumerate(zip(X,X[1:])):f.poly([(u,0,sill),(v,0,sill),(v,0,top(v)),(u,0,top(u))],'glass',PANE[j%3])
    if lod:return
    for j,x in enumerate(X):
        w=.07 if j in(0,len(X)-1) else .03;p,r=max(0,x-w),min(L,x+w);bx(f,p,r,0,.06,sill,min(top(p),top(r))-.03,BAR,'metal','bdu')
    bx(f,0,L,0,.09,sill-.08,sill+.04,'#cbc6ba','concrete','b')
    if door is not None:
        x=door;z=g+.08;q(f,x-.55,x+.55,z,z+2.05,.08,BAR,'metal');q(f,x-.43,x+.43,z+.95,z+1.95,.095,'#7f979b','glass');q(f,x-.43,x+.43,z+.12,z+.85,.095,'#c7ccca','metal_panel')
        bx(f,x-.9,x+.9,0,1.2,g-.6,z-.02,'#b9b4a8','concrete','bd')
