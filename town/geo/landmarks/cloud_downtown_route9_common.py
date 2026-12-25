"""Shared by the cloud_downtown_route9_*.py buildings (not a landmark itself): pitched roofs that meet each other.
A Body is a piece of roof: an outline and a few planes, its height is the lowest of them (a gable is two planes, a hip
four). roof() draws the highest body at every point, so cross gables, valleys and dormers come out exact. stand() draws
the wall under every zone up to the underside of its own roof and down to the ground or to the roof next door.
Zones come from cloud_common.tile(); options: bodies=[...], par=(parapet height), open=True (a porch: no walls)."""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_common import *
from cloud_common import S as shp
from shapely.geometry import LineString

NAME,IDS='cloud_downtown_route9_common',[]
WHITE='#dcdad0';ASPH='#5b5b58';CLAP='clapboard';TAR='#6f6d68';BIG=400

class Body:
    """planes: [(a,b,c)] with z=a*u+b*v+c."""
    def __init__(s,poly,planes,slot='roof_asphalt',color=ASPH,trim=WHITE,thick=.2):
        s.poly=Polygon(poly) if isinstance(poly,(list,tuple)) and not isinstance(poly[0],(int,float)) else box(poly[0],poly[2],poly[1],poly[3]) if isinstance(poly,(list,tuple)) else poly
        s.planes=list(dict.fromkeys(tuple(round(x,6) for x in p) for p in planes));s.slot=slot;s.color=color;s.trim=trim;s.thick=thick;s.own=s.cov=None
    def z(s,u,v):return min(a*u+b*v+c for a,b,c in s.planes)

def slope_(axis,at,z,rise):
    """Plane that is z high where the coordinate equals at and climbs rise per metre along +axis."""
    return (rise,0,z-rise*at) if axis=='u' else (0,rise,z-rise*at)

def gable(u0,u1,v0,v1,eave,ridge,axis='u',over=.4,end=.3,c=None,eave2=None,**k):
    """Ridge along axis. eave: height at the walls. over: past the eave walls (one number or (low side, high side)); end: past the gables."""
    o0,o1=over if isinstance(over,tuple) else (over,over);e0,e1=end if isinstance(end,tuple) else (end,end)
    a,b=(v0,v1) if axis=='u' else (u0,u1);x='v' if axis=='u' else 'u';c=(a+b)/2 if c is None else c;e2=eave if eave2 is None else eave2
    P=[slope_(x,a,eave,(ridge-eave)/(c-a)),slope_(x,b,e2,-(ridge-e2)/(b-c))]
    return Body((u0-e0,u1+e1,v0-o0,v1+o1) if axis=='u' else (u0-o0,u1+o1,v0-e0,v1+e1),P,**k)

def hipped(u0,u1,v0,v1,eave,rise,cap=None,over=.4,sides='WESN',**k):
    """Hip roof with the same slope on the sides named; cap: level top."""
    P=[]
    for s_,x,at,g in (('W','u',u0,1),('E','u',u1,-1),('S','v',v0,1),('N','v',v1,-1)):
        if s_ in sides:P.append(slope_(x,at,eave,rise*g))
    if cap is not None:P.append((0,0,cap))
    o={s_:over if s_ in sides else 0 for s_ in 'WESN'}
    return Body((u0-o['W'],u1+o['E'],v0-o['S'],v1+o['N']),P,**k)

def shed(u0,u1,v0,v1,low,high,up='N',over=.3,end=.2,back=0,**k):
    """Lean-to: low at the outer edge, high on the side named by up (where it meets a wall)."""
    d={'N':('v',v0,v1),'S':('v',v1,v0),'E':('u',u0,u1),'W':('u',u1,u0)}[up];p=slope_(d[0],d[1],low,(high-low)/(d[2]-d[1]))
    q=dict(N=(u0-end,u1+end,v0-over,v1+back),S=(u0-end,u1+end,v0-back,v1+over),E=(u0-over,u1+back,v0-end,v1+end),W=(u0-back,u1+over,v0-end,v1+end))[up]
    return Body(q,[p],**k)

def level(poly,z,slot='roof_membrane',color=TAR,**k):
    return Body(poly,[(0,0,z)],slot,color,**k)

def half(p,q_,eps=0.):
    """Big polygon where plane p <= plane q_ + eps; None when that is everywhere, False when nowhere."""
    a,b,c=p[0]-q_[0],p[1]-q_[1],p[2]-q_[2]-eps;n=math.hypot(a,b)
    if n<1e-9:return None if c<=0 else False
    x,y=-a*c/n/n,-b*c/n/n;dx,dy=-b/n*BIG,a/n*BIG;ex,ey=-a/n*BIG,-b/n*BIG
    return Polygon([(x+dx,y+dy),(x-dx,y-dy),(x-dx+ex,y-dy+ey),(x+dx+ex,y+dy+ey)])

def cells(bodies):
    """-> [(body, plane, polygon)]: the part of every plane that can be seen from above."""
    out=[]
    for n,b in enumerate(bodies):
        for i,p in enumerate(b.planes):
            g=b.poly
            for j,q_ in enumerate(b.planes):
                if i==j:continue
                h=half(p,q_)
                if h is False:g=Polygon()
                elif h is not None:g=g.intersection(h)
            for k,c in enumerate(bodies):
                if k==n or g.is_empty or not c.poly.intersects(g):continue
                r=c.poly
                for q_ in c.planes:                                   # where c is higher than this plane
                    h=half(p,q_,0 if k<n else -1e-5)
                    if h is False:r=Polygon();break
                    if h is not None:r=r.intersection(h)
                if b.cov is not None and c.cov is not None:r=r.difference(b.cov.difference(c.cov))   # a lower roof goes on under the eaves of a higher one
                g=g.difference(r)
            out+=[(b,p,x) for x in parts(g)]
    return out

def roof(m,bodies,lod,soffit=True):
    F=lambda p:(lambda u,v:p[0]*u+p[1]*v+p[2])
    for b,p,g in cells(bodies):
        z=F(p);flat(m,g,z,b.slot,b.color)
        if b.thick<=0:continue
        g=shp.geometry.polygon.orient(g);edge=b.poly.exterior
        for r in (g.exterior,*g.interiors):
            C=[]
            for a,c in zip(r.coords,list(r.coords)[1:]):                   # cut where another roof begins or ends beside this edge
                L=math.dist(a,c);t={0.,1.}
                if L>.06:
                    ln=LineString([(a[0]+(c[1]-a[1])/L*.05,a[1]-(c[0]-a[0])/L*.05),(c[0]+(c[1]-a[1])/L*.05,c[1]-(c[0]-a[0])/L*.05)])
                    for e_ in [o.poly.exterior for o in bodies if o is not b]+([x.exterior for x in parts(b.own.buffer(-.02))] if b.own is not None else []):
                        k=e_.intersection(ln);t|={ln.project(Point(q_))/ln.length for g_ in getattr(k,'geoms',[k]) for q_ in getattr(g_,'coords',[])}
                t=sorted(t);t=[x for i,x in enumerate(t) if i==0 or x-t[i-1]>.03/max(L,.03)];t[-1]=1.
                C+=[((a[0]+(c[0]-a[0])*x,a[1]+(c[1]-a[1])*x),(a[0]+(c[0]-a[0])*y,a[1]+(c[1]-a[1])*y)) for x,y in zip(t,t[1:])]
            for a,c in C:
                L=math.dist(a,c)
                if L<.03 or edge.distance(Point((a[0]+c[0])/2,(a[1]+c[1])/2))>.004:continue
                x,y=(a[0]+c[0])/2+(c[1]-a[1])/L*.05,(a[1]+c[1])/2-(c[0]-a[0])/L*.05
                if b.poly.contains(Point(x,y)):continue
                if any(o is not b and o.poly.contains(Point(x,y)) and z(x,y)-.02<o.z(x,y)<z(x,y)+.6 for o in bodies):continue
                if b.own is not None and b.own.buffer(-.02).contains(Point(x,y)):   # ends inside the house, above a lower roof: close the gap
                    ot=[o for o in bodies if o is not b and o.poly.buffer(-.01).contains(Point(x,y))]
                    if ot:
                        n_=((c[1]-a[1])/L*.05,-(c[0]-a[0])/L*.05);sl,co=getattr(b,'cheek',None) or ('wood',b.trim)
                        lo_=profile(ot,(a[0]+n_[0],a[1]+n_[1]),(c[0]+n_[0],c[1]+n_[1]),-.08);hi_=[[(0.,z(*a)-.002),(L,z(*c)-.002)]]
                        lo_=[[(p_[0],p_[1] if p_[1]>-90 else at(hi_,min(p_[0],L-1e-4))) for p_ in q_] for q_ in lo_]
                        face(m,a[:2],c[:2],lambda f,L_:upwall(f,lo_,hi_,co,[],1,sl))
                        continue
                m.poly([(*a,z(*a)-b.thick),(*c,z(*c)-b.thick),(*c,z(*c)),(*a,z(*a))],'wood',b.trim)
        if soffit and b.own is not None and (not lod or b.own.area<.1):
            s_=g.difference(b.own.buffer(-.01))
            if s_.area>.05:                                               # porch ceilings with a house corner in them are cut into clean triangles
                for t in ([q_ for p_ in parts(s_) for q_ in shp.constrained_delaunay_triangles(p_.simplify(.005)).geoms if q_.area>1e-4] if b.own.area<.1 else [s_]):flat(m,t,lambda u,v:z(u,v)-b.thick,'wood',b.trim,up=False)

def profile(bodies,p0,p1,off=0.):
    """Roof height along a wall: [(x, z)], exact at every bend. None where no body covers it."""
    L=math.dist(p0,p1);ux,uy=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L;t={0.,L}
    ln=LineString([p0,p1]);P=[(p[0]*ux+p[1]*uy,p[0]*p0[0]+p[1]*p0[1]+p[2]) for b in bodies if b.poly.distance(ln)<.05 for p in b.planes]
    for i,(k,c) in enumerate(P):
        for k2,c2 in P[:i]:
            if abs(k-k2)>1e-6:
                x=(c2-c)/(k-k2)
                if .01<x<L-.01:t.add(x)
    for b in bodies:
        q_=b.poly.exterior.intersection(ln)
        for g in getattr(q_,'geoms',[q_]):
            for c in getattr(g,'coords',[]):
                x=(c[0]-p0[0])*ux+(c[1]-p0[1])*uy
                if .01<x<L-.01:t.add(x)
    def h(x,xm):
        u,v=p0[0]+ux*xm-uy*.03,p0[1]+uy*xm+ux*.03;pt=Point(u,v)     # a hair inside the wall; which roofs cover a piece is asked at its middle
        z=[min(k*x+c for k,c in [(p[0]*ux+p[1]*uy,p[0]*p0[0]+p[1]*p0[1]+p[2]) for p in b.planes]) for b in bodies if b.poly.buffer(.04).contains(pt)]
        return max(z)+off if z else None
    t=sorted(t);O=[]
    for a,b in zip(t,t[1:]):
        if b-a<.004:continue
        e=min(.002,(b-a)/4);za,zb=h(a+e,(a+b)/2),h(b-e,(a+b)/2)
        if za is None or zb is None:za=zb=-99.
        k=(zb-za)/(b-a-2*e);O+=[(a,za-k*e),(b,zb+k*e)]
    R=[]                                                              # merge straight neighbours
    for a,b in zip(O[::2],O[1::2]):
        if R and abs(R[-1][1][1]-a[1])<.01 and abs((R[-1][1][1]-R[-1][0][1])/(R[-1][1][0]-R[-1][0][0])-(b[1]-a[1])/(b[0]-a[0]))<1e-3:R[-1][1]=b
        else:R.append([a,b])
    return R

def at(R,x,right=True):
    """Height of a profile at x, taken from the piece on its right or left."""
    for a,b in (R if right else R[::-1]):
        if a[0]-1e-6<=x<=b[0]+1e-6 and (x<b[0]-1e-6 if right else x>a[0]+1e-6):return a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0])
    return R[-1][1][1] if right else R[0][0][1]

def upwall(f,low,top,color,ops,lod,slot,base=None,g=None):
    """Wall between two profiles with real holes. base: (height, slot, colour) of the foundation strip."""
    L=top[-1][1][0];X={0.,L}|{p[0] for R in (low,top) for s_ in R for p in s_}
    for a0,a1 in low:                                                 # where the roof next door crosses this one
        for b0,b1 in top:
            x0,x1=max(a0[0],b0[0]),min(a1[0],b1[0])
            if x1-x0<.01:continue
            d0,d1=at([[b0,b1]],x0)-at([[a0,a1]],x0),at([[b0,b1]],x1,False)-at([[a0,a1]],x1,False)
            if d0*d1<0:X.add(x0+(x1-x0)*d0/(d0-d1))
    keep=[]
    for o in ops:
        xs=[o['x0'],(o['x0']+o['x1'])/2,o['x1']]
        if o['x0']<.04 or o['x1']>L-.04 or any(at(top,x)<o['z1']+.08 for x in xs) or any(at(low,x)>o['z0']-(.12 if not o.get('door') else -.06) for x in xs):continue
        keep.append(o)
    ops=keep
    if not lod:X|={o[k] for o in ops for k in ('x0','x1')}
    X=sorted(X);Q=[]
    for a,b in zip(X,X[1:]):
        if b-a<.003:continue
        la,lb,ta,tb=at(low,a),at(low,b,False),at(top,a),at(top,b,False)
        if max(ta-la,tb-lb)<.02:continue
        ta,tb=max(ta,la),max(tb,lb);z=[(la,lb)];col=[]
        for o in sorted((o for o in ops if not lod and o['x0']<a+.001 and o['x1']>b-.001),key=lambda o:o['z0']):
            col.append((z[-1],(o['z0'],)*2));z.append((o['z1'],)*2)
        col.append((z[-1],(ta,tb)));Q.append((a,b,col))
    def quad(a,b,s0,s1,sl,co):
        if max(s1[0]-s0[0],s1[1]-s0[1])<.003:return
        P=[(a,0,s0[0]),(b,0,s0[1]),(b,0,s1[1]),(a,0,s1[0])]
        if s1[1]-s0[1]<.003:P.pop(2)
        elif s1[0]-s0[0]<.003:P.pop(3)
        f.poly(P,sl,co)
    for a,b,col in Q:
        for s0,s1 in col:
            if base and max(s0)<base[0]-.01:
                t=(min(base[0],s1[0]),min(base[0],s1[1]));quad(a,b,s0,t,*base[1:]);s0=(max(s0[0],t[0]),max(s0[1],t[1]))
            quad(a,b,s0,s1,slot,color)
    for o in ops:
        if lod:
            if o['x1']-o['x0']>=.6 and o['z1']-o['z0']>=.9:q(f,o['x0'],o['x1'],o['z0'],o['z1'],.03,o.get('leaf',DOOR) if o.get('door') and o.get('solid') else o.get('glass',GLASS),'glass')
            continue
        sl='concrete' if slot in('metal_panel',CLAP,'wall_shingle','stucco') else slot
        opening(f,dict(o,sill=o.get('sill',slot in('brick','stone')),head=o.get('head')),color,sl)
        c=o.get('case')
        if c:casing(f,o,c)
    return ops

def casing(f,o,color,w=.11,d=.035):
    """Flat boards round an opening, with a sill and a small cap."""
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];lo=z0-(0 if o.get('door') else .01)
    q(f,x0-w,x0,lo,z1,d,color,'wood');q(f,x1,x1+w,lo,z1,d,color,'wood');bx(f,x0-w-.03,x1+w+.03,0,.07,z1,z1+.15,color,'wood')
    if not o.get('door'):bx(f,x0-w-.04,x1+w+.04,0,.09,z0-.08,z0,color,'wood')

def shutters(f,ops,color):
    for o in ops:
        w=(o['x1']-o['x0'])*.45
        for x in (o['x0']-.12-w,o['x1']+.12):bx(f,x,x+w,0,.05,o['z0'],o['z1'],color,'wood')

def stand(m,zones,lod,foot,look,cope=WHITE,g=None):
    """Walls of every zone, parapets of the flat ones, and all the roofs. look(zone, neighbour, L, side, p0, p1) ->
    dict(color, slot, ops, base, extra=fn(f,L,ops)) or None. ops whose foot is under the ground are dropped."""
    B=[]
    for z in zones:
        z['b']=z['o'].get('bodies',[]);par=z['o'].get('par')
        for b in z['b']:
            if b.own is None:b.own=Point(999,999).buffer(.01) if z['o'].get('open') else z['poly']
            else:b.own=b.own.union(z['poly']) if not z['o'].get('open') else b.own
            if b not in B:B.append(b)
            b.cov=z['poly'] if b.cov is None else b.cov.union(z['poly'])
    for z,nb,p0,p1 in runs(zones):
        if z['o'].get('open') or z['o'].get('void'):continue
        L=math.dist(p0,p1);par=z['o'].get('par')
        top=[[(0,z['deck']+par),(L,z['deck']+par)]] if par is not None else profile(z['b'],p0,p1,-.02)
        if nb is None or nb['o'].get('open') or nb['o'].get('void'):low=[[(0,foot),(L,foot)]];nb_=None if nb is None or nb['o'].get('void') else nb
        else:
            nb_=nb;low=[[(0,nb['deck']-.05),(L,nb['deck']-.05)]] if nb['o'].get('par') is not None else profile(nb['b'],(p0[0]+(p1[1]-p0[1])/L*.06,p0[1]-(p1[0]-p0[0])/L*.06),(p1[0]+(p1[1]-p0[1])/L*.06,p1[1]-(p1[0]-p0[0])/L*.06),-.08)
        low=[[(x,max(h,foot)) for x,h in q_] for q_ in low]            # no roof next door: the wall goes to the ground
        if all(a[1]<at(low,a[0])+.05 and b[1]<at(low,b[0],False)+.05 for a,b in top):continue
        k=look(z,nb_,L,side(p0,p1),p0,p1)
        if k is None:continue
        ops=list(k.get('ops',()))
        if g and nb_ is None:ops=clear(ops,p0,p1,g)
        def fn(f,L):
            e=z['poly'].buffer(.01);ux,uy=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L
            f.ends=(.1 if e.contains(Point(p0[0]-ux*.05+uy*.05,p0[1]-uy*.05-ux*.05)) else 0,L-(.1 if e.contains(Point(p1[0]+ux*.05+uy*.05,p1[1]+uy*.05-ux*.05)) else 0));f.top=top;f.low=low
            seam=lambda x,y,k:e.contains(Point(x+k*ux*.05-uy*.05,y+k*uy*.05+ux*.05)) and not e.contains(Point(x+k*ux*.05+uy*.05,y+k*uy*.05-ux*.05))
            f.seam=(seam(*p0,-1),seam(*p1,1))                         # the same wall goes on past this end
            o=upwall(f,low,top,k['color'],ops,lod,k.get('slot','brick'),k.get('base'))
            if k.get('extra'):k['extra'](f,L,o)
            if par is not None and not lod and par>.1:bx(f,f.ends[0],f.ends[1],0,.06,z['deck']+par-.2,z['deck']+par+.004,cope,z['o'].get('copeslot','metal'))
        face(m,p0,p1,fn)
    for z in zones:
        par=z['o'].get('par')
        if par is None:continue
        d=z['deck'];sl,co=z['o'].get('decks',('roof_membrane',TAR))
        inner=z['poly'].buffer(-.3,join_style=2)
        if lod or par<.05 or inner.is_empty:flat(m,z['poly'],d+(par if lod else 0),sl,co);continue
        flat(m,z['poly'].difference(inner),d+par,z['o'].get('copeslot','metal'),cope);flat(m,inner,d,sl,co)
        for p in parts(inner):
            C=list(shp.geometry.polygon.orient(p).exterior.coords)
            for a,b in zip(C,C[1:]):m.poly([(*b,d),(*a,d),(*a,d+par),(*b,d+par)],'metal' if z['o'].get('copeslot','metal')=='metal' else 'brick',z['o'].get('inner','#8b8a85'))
    roof(m,B,lod)
    return B

def height(B,u,v):
    p=Point(u,v);return max([b.z(u,v) for b in B if b.poly.contains(p)],default=0)

def stack(m,u,v,z0,z1,w=.8,d=.6,lod=0,color='#8a4f3f',pots=1):
    """Brick chimney with a cap."""
    m.box(u-w/2,u+w/2,v-d/2,v+d/2,z0,z1,'brick',color,'d')
    if lod:return
    m.box(u-w/2-.06,u+w/2+.06,v-d/2-.06,v+d/2+.06,z1-.34,z1-.16,'brick',shade(color,.88),'')
    m.box(u-w/2-.05,u+w/2+.05,v-d/2-.05,v+d/2+.05,z1+.004,z1+.08,'concrete',STONE2,'')
    for i in range(pots):x=u+(i-(pots-1)/2)*.36;m.tube((x,v,z1+.08),(x,v,z1+.36),.11,.1,8,'brick','#9c5a44')

def trimmed(f,L,ops,color=WHITE,z0=.5,corner=True):
    """Corner boards and a water table board for a clapboard wall."""
    a,b=f.ends;t0,t1=at(f.top,0)-.02,at(f.top,L,False)-.02;l0,l1=max(z0,at(f.low,0)),max(z0,at(f.low,L,False))
    if corner:
        if t0>l0+.3 and not f.seam[0]:bx(f,a+.002,a+.13,0,.03,l0,t0,color,'wood','bdu')
        if t1>l1+.3 and not f.seam[1]:bx(f,b-.13,b-.002,0,.03,l1,t1,color,'wood','bdu')
    if min(at(f.low,x) for x in (0,L/2,L))<z0-.1:
        x=a
        for g0,g1 in sorted((o['x0']-.12,o['x1']+.12) for o in ops if o['z0']<z0+.1)+[(b,b)]:
            if g0-x>.05:bx(f,x,g0,0,.045,z0-.14,z0+.004,color,'wood')
            x=max(x,g1)

def posts(m,P,z0,z1,r=.09,color=WHITE,slot='wood'):
    for u,v in P:
        m.box(u-r,u+r,v-r,v+r,z0,z1,slot,color,'du')
        m.box(u-r-.04,u+r+.04,v-r-.04,v+r+.04,z1-.16,z1-.02,slot,color,'')
        m.box(u-r-.04,u+r+.04,v-r-.04,v+r+.04,z0,z0+.16,slot,color,'d')

def balustrade(m,a,b,z,h=.85,color=WHITE,step=.16,slot='wood'):
    """Rail between two points, with square balusters."""
    L=math.dist(a,b)
    if L<.2:return
    f=Mesh();bx(f,0,L,-.03,.03,z+h-.07,z+h,color,slot,'');bx(f,0,L,-.025,.025,z+.1,z+.16,color,slot,'')
    n=max(1,int(L/step))
    for i in range(1,n):x=L*i/n;f.box(x-.015,x+.015,-.015,.015,z+.16,z+h-.07,slot,color,'du')
    m.add(f,at=(a[0],a[1],0),yaw=math.atan2(b[1]-a[1],b[0]-a[0]))

def floor(m,poly,z,foot,color='#8d8b85',slot='wood',skirt='#7b7a75'):
    """Porch or landing: a deck and its skirt down to the ground."""
    p=box(poly[0],poly[2],poly[1],poly[3]) if isinstance(poly[0],(int,float)) else Polygon(poly)
    p=shp.geometry.polygon.orient(p);flat(m,p,z,slot,color);C=list(p.exterior.coords)
    for a,b in zip(C,C[1:]):m.poly([(*a,foot),(*b,foot),(*b,z),(*a,z)],slot,skirt)

def flight(m,p0,p1,z0,z1,n=None,color='#a5a297',slot='concrete',rail=IRON):
    """Outside steps in front of the edge p0->p1 (outside on its right), from z0 down to z1."""
    def fn(f,L):
        k=n or max(1,math.ceil((z0-z1)/.18));h=(z0-z1)/k
        for i in range(k):bx(f,0,L,i*.28,(i+1)*.28,z1-1.4,z0-i*h-.012,color if i%2 else shade(color,.93),slot,'bd')
        if rail and k>2:
            D=k*.28
            for x in (.05,L-.05):
                f.tube((x,-.05,z0+.9),(x,-D+.1,z1+h+.9),.025,n=5,slot='metal',color=rail,caps=False)
                for d,z in ((.06,z0),(D-.12,z1+h)):f.tube((x,-d,z-.1),(x,-d,z+.9),.022,n=5,slot='metal',color=rail,caps=False)
    if z0-z1>.06:face(m,p0,p1,fn)

def vents(m,B,P,h=.45,r=.06,color='#6f7274'):
    for u,v in P:z=height(B,u,v);m.tube((u,v,z-.15),(u,v,z+h),r,n=7,slot='metal',color=color)
