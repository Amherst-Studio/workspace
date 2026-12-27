"""Shared builder for the twelve 1989 apartment blocks of Mill Valley Estates, South Amherst. No model of its own.

A block file gives NAME, IDS and a dict P, and says:  def build(b,lod,m,q): draw(P,b,lod,m,q)

PARAMETERS (all from that block's own scan and ring), in the block frame: u across, v along the long axis (+v north end). The
axis angle and the ground come from the block's ring and its section of scan/ground-south-apartments.txt.
 wall      siding colour
 front     -1: the west long side is the front, 1: the east
 sections  list from south to north of (kind, v0, v1, ridge height, extras)
   'main'  cross gable unit; ridge above 10 m = three storeys, below = two. extras: cross=(v,height) of the wide gable,
           bay=(v,apex) of the small gable over the angled bay
   'mid'   the entrance unit between two mains: porches and doors on both long sides, arched window, skylight
   'low'   one-storey wing or link, the roof carried down over a porch on posts
   'pav'   two-storey gabled body with a lean-to porch along both sides (large blocks, north part)
   'porch' small gabled porch on an end wall, two doors behind it
 chimney   (u, v, top) of the sided chimney box on the south wing

MEASURED (public laser scan of each block): every ridge height, eave height, gable position and section length; outline,
 ground; the roof pitches (spine 0.47, cross gables 0.64), the same on all twelve.
FOUND (the complex's own site millvalleyapts.com, gallery and home page; the MassGIS aerial of 2021): grey vinyl lap siding,
 white trim and corner boards, grey shingle roofs, round louvred vents in the gables, angled bays with paired windows under
 small gables, sliding glass doors with grilles, double-hung windows, sleeve air conditioners under windows, dark red doors
 with nine panes, the entrance porch on two posts below a half-round headed window, a skylight above, porches along the low
 wings, black wall lanterns, vent pipes, the sided chimney.
INFERRED: which wall of which block carries which photographed bay; both long sides alike (the aerials and the record's two
 porches say so); the two-storey units from the scan and the photo of the two-storey entrance side.
MADE UP: exact window places, the patios' furniture and planters, blinds, the end doors' places, gutter and pipe places,
 everything on the end walls beyond vents and doors. All of it varies by a seed from the id. Each block file's wall shade
 is made up too.
GROUND: slabs and steps reach 0.3 m below the lowest ground on their edges (ground is sampled along the walls only), their
 tops just over the highest ground beside the door; posts and bay walls reach down likewise. All windows are plain glass.
"""
import os,sys,math,random,hashlib,re
import numpy as np
import shapely as S
from mesh import Mesh
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import face,q,bx

G=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TRIM='#dcdcd7';ROOF='#7c7a74';GLASS='#2c3940';BLIND='#b9b7ae';FOUND='#8d8b84';DOOR='#7a352f';IRON='#2a2c2d';CONC='#a9a69e'
SL=.47;CL=.64;SILL=.95;WIN=1.35;FL=2.7
HALF=dict(main=(8.0,8.3),mid=(8.0,8.3),low=(6.9,8.4),pav=(6.1,6.35),porch=(0,3.1))

def ground(i,ring,ang):
    """Samples (u,v,z) of the ground along the walls."""
    txt=open(G+'/scan/ground-south-apartments.txt').read().split('## ')
    sec=next(s for s in txt if s.split()[:1]==[i]);out=[];c,s=math.cos(ang),math.sin(ang)
    for x0,y0,x1,y1,vals in re.findall(r'\(([-\d.]+),([-\d.]+)\) to \(([-\d.]+),([-\d.]+)\): ([-\d. ]+)',sec):
        z=[float(a) for a in vals.split()]
        for k,h in enumerate(z):
            t=k/max(1,len(z)-1);x=float(x0)+(float(x1)-float(x0))*t;y=float(y0)+(float(y1)-float(y0))*t
            out.append((c*x+s*y,-s*x+c*y,h))
    return out

def reader(i,ring,ang):
    """gz(u,v): ground at the nearest place on the sampled wall line, interpolated between samples."""
    A=np.array(ground(i,ring,ang));a,b=A,np.roll(A,-1,0);d=b[:,:2]-a[:,:2];n=np.maximum((d**2).sum(1),1e-9)
    def gz(u,v):
        t=np.clip(((np.array([u,v])-a[:,:2])*d).sum(1)/n,0,1);k=int(np.argmin(((a[:,:2]+d*t[:,None]-[u,v])**2).sum(1)))
        return float(a[k,2]+(b[k,2]-a[k,2])*t[k])
    return gz,[tuple(p) for p in A]

def level(gz,u,v0,v1,n=1,v=None):
    """Top of the slab (the piece of n that holds v) beside a door: just over the highest ground along the wall."""
    if n>1:
        e=np.linspace(v0,v1,n+1);j=min(n-1,max(0,int((v-v0)/(v1-v0)*n)));v0,v1=e[j],e[j+1]
    return max(gz(u,x) for x in np.linspace(v0,v1,9))+.08

def lowest(gz,ua,ub,va,vb):
    """Lowest ground along the edges of a rectangle."""
    U=np.linspace(ua,ub,int(abs(ub-ua)/.25)+2);V=np.linspace(va,vb,int(abs(vb-va)/.25)+2)
    return min([gz(u,v) for u in U for v in (va,vb)]+[gz(u,v) for v in V for u in (ua,ub)])

SLABS=[];POSTS=[]   # what reaches the ground, for a check against the ground samples

def post(f,gz,u,v,w,top,skip='du'):
    b=gz(u,v)-.3;POSTS.append((u,v,b));f.box(u-w,u+w,v-w,v+w,b,top,'wood',TRIM,skip)

def slab(f,gz,ua,ub,va,vb,top,color=CONC,edge=None):
    """Ground slab, 0.3 m below the lowest ground on its edges. edge=('u'|'v',sign): the open side, which gets steps
    where the drop there is more than 0.25 m."""
    ua,ub=sorted((ua,ub));va,vb=sorted((va,vb));low=lowest(gz,ua,ub,va,vb)-.32
    f.box(ua+.004,ub-.004,va+.004,vb-.004,low,top,'concrete',color,'d');SLABS.append(dict(box=(ua,ub,va,vb),low=low,top=top,edge=edge,steps=0))
    if not edge:return
    ax,sg=edge;out=(ub if sg>0 else ua) if ax=='u' else (vb if sg>0 else va);a,b=(va,vb) if ax=='u' else (ua,ub)
    at=lambda t,o:(o,t) if ax=='u' else (t,o)
    T=np.linspace(a,b,int((b-a)/.25)+2);g=[gz(*at(t,out)) for t in T];drop=top-min(g)
    if drop<=.25:return
    n=1 if drop<=.5 else 2;w=min(1.3,b-a);c=min(max(T[int(np.argmin(g))],a+w/2),b-w/2)
    SLABS[-1]['steps']=n;SLABS[-1]['open']=(out,c)
    for k in range(1,n+1):
        o0,o1=sorted((out+sg*.3*(k-1),out+sg*.3*k));box=(o0,o1,c-w/2,c+w/2) if ax=='u' else (c-w/2,c+w/2,o0,o1)
        b=min(low,lowest(gz,*box)-.32);f.box(*box,b,top-drop*k/(n+1),'concrete',color,'d');SLABS.append(dict(box=box,low=b,top=top-drop*k/(n+1),edge=None,steps=-1))

def angle(ring):
    a=[];w=[]
    for p,r in zip(ring,ring[1:]+ring[:1]):
        d=(r[0]-p[0],r[1]-p[1]);a.append(4*math.atan2(d[1],d[0]));w.append(math.hypot(*d))
    return math.atan2(sum(wi*math.sin(ai) for ai,wi in zip(a,w)),sum(wi*math.cos(ai) for ai,wi in zip(a,w)))/4

class Sec:
    def __init__(s,kind,v0,v1,ridge,ex):
        s.kind,s.v0,s.v1,s.R=kind,v0,v1,ridge;s.W,s.E=HALF[kind];s.sl=.55 if kind=='porch' else SL
        s.cross=ex.get('cross');s.bay=ex.get('bay');s.floors=3 if ridge>10 else 2
    def z(s,u,v):
        a=s.R-s.sl*abs(u)
        return max(a,s.cross[1]-CL*abs(v-s.cross[0])) if s.cross else a
    def vbreaks(s,u,v0,v1):
        out={v0,v1}
        if s.cross:
            vc,H=s.cross;d=(H-(s.R-s.sl*abs(u)))/CL
            out|={v for v in (vc,vc-d,vc+d) if v0<v<v1}
        return sorted(out)
    def ubreaks(s,v,lim):
        out={-lim,0,lim}
        if s.cross:
            u=(s.R-(s.cross[1]-CL*abs(v-s.cross[0])))/s.sl
            out|={x for x in (-u,u) if -lim<x<lim}
        return out

def half(a,b,c):
    """Where a u + b v + c >= 0."""
    n=math.hypot(a,b)
    if n<1e-9:return S.box(-80,-80,80,80) if c>=0 else S.Polygon()
    p=np.array([a,b])/n*(-c/n);d=np.array([-b,a])/n*200;g=np.array([a,b])/n*200
    return S.Polygon([p-d,p+d,p+d+g,p-d+g])

def roof(m,s,v0,v1,color):
    E=s.E;cuts=[v0,v1]
    if s.cross and v0<s.cross[0]<v1:cuts=[v0,s.cross[0],v1]
    for ua,ub,sign in ((-E,0,1),(0,E,-1)):
        p=(sign*s.sl,0,s.R)
        for a,b in zip(cuts,cuts[1:]):
            R=S.box(ua,a,ub,b);todo=[(p,R)]
            if s.cross:
                vc,H=s.cross;k=CL if (a+b)/2<vc else -CL;c=(0,k,H-k*vc)
                h=half(p[0]-c[0],p[1]-c[1],p[2]-c[2]);todo=[(p,R.intersection(h)),(c,R.difference(h))]
            for (A,B,C),g in todo:
                for poly in getattr(g,'geoms',[g]):
                    if poly.geom_type!='Polygon' or poly.area<.03:continue
                    Q=list(S.geometry.polygon.orient(poly.simplify(.001),1.0).exterior.coords)[:-1]
                    m.poly([(u,v,A*u+B*v+C) for u,v in Q],'roof_asphalt',color)

def strip(m,a,b,out,h=.17,color=TRIM):
    """Fascia board hung under the roof edge a-b, facing 'out' (x,y)."""
    p=[(a[0],a[1],a[2]-h),(b[0],b[1],b[2]-h),(b[0],b[1],b[2]+.02),(a[0],a[1],a[2]+.02)]
    d=(b[0]-a[0],b[1]-a[1])
    if d[1]*out[0]-d[0]*out[1]<0:p=[p[1],p[0],p[3],p[2]]
    m.poly(p,'wood',color)

def down(m,pts,color=TRIM):
    """Flat quad seen from below."""
    a=np.array(pts,float);n=np.cross(a[1]-a[0],a[2]-a[0])
    m.poly(pts if n[2]<0 else pts[::-1],'wood',color)

# ------------------------------------------------------------ openings, in a wall frame (x along, -y out)
class Kit:
    def __init__(s,rng,lod,wall):s.r,s.lod,s.wall=rng,lod,wall
    def frame(s,f,x0,x1,z0,z1,t=.09,d=.07):
        bx(f,x0-t,x0,0,d,z0,z1,TRIM,'wood','bdu');bx(f,x1,x1+t,0,d,z0,z1,TRIM,'wood','bdu')
        bx(f,x0-t,x1+t,0,d+.012,z1,z1+t,TRIM,'wood','b');bx(f,x0-t,x1+t,0,d+.04,z0-.08,z0,TRIM,'wood','b')
    def sash(s,f,x0,x1,z0,z1):
        zm=(z0+z1)/2;r=s.r.random()
        if r<.55:q(f,x0,x1,z1-(z1-z0)*s.r.choice((.22,.35,.5,.5)),z1,.019,BLIND if r<.4 else '#8d8a80','paint')
        q(f,x0,x1,zm-.035,zm+.035,.034,TRIM,'wood')
        q(f,(x0+x1)/2-.012,(x0+x1)/2+.012,zm+.035,z1,.027,TRIM,'wood')
        q(f,x0,x1,(zm+z1)/2-.012,(zm+z1)/2+.012,.031,TRIM,'wood')
    def win(s,f,x,z0,w=.92,h=WIN,pair=False,ac=.0):
        W=w*2+.1 if pair else w;x0,x1=x-W/2,x+W/2
        if s.lod and w<.6:return
        if s.lod:q(f,x0,x1,z0,z0+h,.03,GLASS,'glass');return
        s.r.random()   # keeps the seed's later choices where they were
        q(f,x0,x1,z0,z0+h,.015,GLASS,'glass')
        s.frame(f,x0,x1,z0,z0+h)
        for a,b in (((x0,x-.05),(x+.05,x1)) if pair else ((x0,x1),)):s.sash(f,a,b,z0,z0+h)
        if pair:bx(f,x-.05,x+.05,0,.06,z0,z0+h,TRIM,'wood','bdu')
        if s.r.random()<ac:s.ac(f,x+s.r.uniform(-.1,.1),z0-.55)
    def ac(s,f,x,z):
        bx(f,x-.33,x+.33,0,.16,z,z+.4,'#c6c8c4','metal')
        for k in range(4):q(f,x-.28,x+.28,z+.05+k*.085,z+.09+k*.085,.163,'#4d5254','metal')
    def slider(s,f,x,z0,z1,w=1.8):
        x0,x1=x-w/2,x+w/2;z0+=.014   # its sill just clear of the slab top
        if s.lod:q(f,x0,x1,z0,z1,.03,GLASS,'glass');return
        q(f,x0,x1,z0,z1,.015,'#56655f' if s.r.random()<.3 else GLASS,'glass');s.frame(f,x0,x1,z0,z1,.1)
        bx(f,x-.05,x+.05,0,.05,z0,z1,TRIM,'metal','bdu')
        if s.r.random()<.55:
            a=x0+.02 if s.r.random()<.5 else x+.06
            for k in range(6):q(f,a+k*.14,a+k*.14+.11,z0+.05,z1-.03,.019,'#aeb3a4','paint')
        for h in (.33,.66):q(f,x0,x1,z0+(z1-z0)*h-.01,z0+(z1-z0)*h+.01,.028,TRIM,'metal')
        for p in (x0+w*.25,x0+w*.75):q(f,p-.01,p+.01,z0,z1,.032,TRIM,'metal')
    def door(s,f,x,z0,w=.96):
        x0,x1=x-w/2,x+w/2;z1=z0+2.1
        if s.lod:q(f,x0,x1,z0,z1,.03,DOOR,'wood');return
        q(f,x0,x1,z0,z1,.012,DOOR,'wood');s.frame(f,x0,x1,z0+.08,z1,.1,.09)
        q(f,x0+.19,x1-.19,z0+1.02,z1-.17,.02,GLASS,'glass')
        for k in (1,2):
            a=x0+.19+(w-.38)*k/3;q(f,a-.012,a+.012,z0+1.02,z1-.17,.024,TRIM,'wood')
            b=z0+1.02+.91*k/3;q(f,x0+.19,x1-.19,b-.012,b+.012,.028,TRIM,'wood')
        for a,b in ((x0+.12,x-.05),(x+.05,x1-.12)):bx(f,a,b,.012,.026,z0+.16,z0+.82,'#692b27','wood','bd')
        bx(f,x1-.16,x1-.08,.012,.08,z0+.96,z0+1.02,'#b5b3a8','metal')
        bx(f,x0-.14,x1+.14,0,.19,z0-.05,z0-.004,'#8f918e','metal','b')
    def lantern(s,f,x,z):
        if s.lod:return
        bx(f,x-.03,x+.03,0,.14,z+.2,z+.25,IRON,'metal','b')
        bx(f,x-.09,x+.09,.08,.26,z-.1,z+.17,'#e6d9a8','lit_glass','')
        bx(f,x-.12,x+.12,.05,.29,z+.17,z+.24,IRON,'metal','');bx(f,x-.06,x+.06,.11,.23,z-.15,z-.1,IRON,'metal','u')
    def vent(s,f,x,z,r,d=.02):
        if s.lod:return
        n=14;A=[(x+r*math.cos(2*math.pi*i/n),z+r*math.sin(2*math.pi*i/n)) for i in range(n)]
        f.poly([(a,-d-.02,b) for a,b in A],'wood',TRIM)
        k=-r*.66
        while k<r*.6:
            w=math.sqrt(max(0,(r*.82)**2-(k+.03)**2))
            if w>.08:q(f,x-w,x+w,z+k,z+k+.045,d+.026,'#8f9290','metal')
            k+=.11

def arched(k,f,x,z0,zs,r):
    """Paired window with a half-round head."""
    n=4 if k.lod else 12;A=[(x+r*math.cos(math.pi*i/n),zs+r*math.sin(math.pi*i/n)) for i in range(n+1)]
    f.poly([(a,-.015,b) for a,b in [(x-r,z0),(x+r,z0)]+A],'glass',GLASS)
    if k.lod:return
    bx(f,x-r-.09,x-r,0,.07,z0,zs,TRIM,'wood','bdu');bx(f,x+r,x+r+.09,0,.07,z0,zs,TRIM,'wood','bdu')
    bx(f,x-r-.09,x+r+.09,0,.11,z0-.08,z0,TRIM,'wood','b');bx(f,x-.05,x+.05,0,.06,z0,zs,TRIM,'wood','bdu')
    bx(f,x-r,x+r,0,.06,zs-.05,zs+.05,TRIM,'wood','b')
    o=[(x+(r+.09)*math.cos(math.pi*i/n),zs+(r+.09)*math.sin(math.pi*i/n)) for i in range(n+1)]
    for i in range(n):f.poly([(a,-.075,b) for a,b in (o[i],o[i+1],A[i+1],A[i])],'wood',TRIM)
    for t in (45,90,135):
        a,b=math.cos(math.radians(t)),math.sin(math.radians(t));p,w=np.array([x,zs+.05]),np.array([-b,a])*.014;e=np.array([x+a*r,zs+b*r])
        f.poly([(c[0],-.022,c[1]) for c in (p+w,p-w,e-w,e+w)][::-1],'wood',TRIM)
    for a in (x-r/2,x+r/2):
        q(f,a-.012,a+.012,z0,zs-.05,.027,TRIM,'wood')
    q(f,x-r,x+r,(z0+zs)/2-.03,(z0+zs)/2+.03,.033,TRIM,'wood')

# ------------------------------------------------------------ walls
def side_face(m,sg,U,a,b,fn):
    """Wall at u=sg*U over v a..b. fn(f, X) with X(v) = place along the wall."""
    p,r=((sg*U,a),(sg*U,b)) if sg>0 else ((sg*U,b),(sg*U,a))
    face(m,p,r,lambda f,L:fn(f,(lambda v:v-a) if sg>0 else (lambda v:b-v)))

def end_face(m,sg,v,u0,u1,fn):
    """Wall at v facing sg along v; X(u) = place along it."""
    p,r=((u0,v),(u1,v)) if sg<0 else ((u1,v),(u0,v))
    face(m,p,r,lambda f,L:fn(f,(lambda u:u-u0) if sg<0 else (lambda u:u1-u)))

def panel(f,xa,xb,za,zb,ta,tb,color,slot='clapboard'):
    """One wall piece from x=xa to xb, bottom za/zb, top ta/tb."""
    if abs(xb-xa)<.01:return
    if xb<xa:xa,xb,za,zb,ta,tb=xb,xa,zb,za,tb,ta
    pts=[(xa,0,za),(xb,0,zb)]
    if tb>zb+.01:pts.append((xb,0,tb))
    if ta>za+.01:pts.append((xa,0,ta))
    if len(pts)>2:f.poly(pts,slot,color)

def draw(P,b,lod,m,pieces):
    i=b['id'];rng=random.Random(int(hashlib.md5(i.encode()).hexdigest()[:8],16));ang=angle(b['ring'])
    gz,gr=reader(i,b['ring'],ang)
    wallc=P['wall'];front=P['front'];k=Kit(rng,lod,wallc);f=Mesh()
    secs=[Sec(s[0],s[1],s[2],s[3],s[4] if len(s)>4 else {}) for s in P['sections']]
    def low_g(u,v0,v1):return min(gz(u,v) for v in np.linspace(v0,v1,20))
    def floor_of(s):
        if s.kind in('main','mid'):return 0.
        return round(float(np.median([p[2] for p in gr if s.v0-.5<=p[1]<=s.v1+.5])),2)
    for n,s in enumerate(secs):
        fl=floor_of(s);prev=secs[n-1] if n else None;nxt=secs[n+1] if n+1<len(secs) else None
        def over(o):return .25 if o is None or o.R<s.R-.3 else 0
        o0,o1=over(prev),over(nxt);va,vb=s.v0-o0,s.v1+o1
        roof(f,s,va,vb,ROOF)
        # eaves: fascia and soffit
        for sg in (-1,1):
            V=s.vbreaks(s.E,va,vb)
            for a,c in zip(V,V[1:]):
                if lod:break
                za,zc=s.z(s.E,a),s.z(s.E,c);u=sg*s.E
                strip(f,(u,a,za),(u,c,zc),(sg,0),.17 if not lod else .2)
                if not lod and s.W:
                    w=sg*(s.W if s.kind!='low' else s.E-.3)
                    down(f,[(u,a,za-.17),(u,c,zc-.17),(w,c,zc-.17),(w,a,za-.17)])
        # rakes on the free gable ends
        for v,sg,o in ((va,-1,o0),(vb,1,o1)):
            if not o or lod:continue
            U=sorted(s.ubreaks(v,s.E))
            for a,c in zip(U,U[1:]):strip(f,(a,v,s.z(a,v)),(c,v,s.z(c,v)),(0,sg),.22)
        if s.kind=='porch':
            sg=-1 if prev is None else 1;ve=s.v0 if sg<0 else s.v1;vi=s.v1 if sg<0 else s.v0;g=max(gz(u,vi) for u in (-1.05,0,1.05))
            eave=s.z(s.E,0)-.17
            for u in (-s.E+.2,s.E-.2):
                post(f,gz,u,ve-sg*.22,.07,eave,'u')
            end_face(f,sg,ve-sg*.12,-s.E,s.E,lambda w,X:(panel(w,0,2*s.E,eave-.12,eave-.12,eave+.06,eave+.06,TRIM,'wood'),
                w.poly([(0,0,eave+.06),(2*s.E,0,eave+.06),(s.E,0,s.R-.12)],'clapboard',wallc),None if lod else k.vent(w,s.E,eave+(s.R-eave)*.4,.2)))
            slab(f,gz,-s.E,s.E,ve,vi,g+.08,edge=('v',sg))
            def doors(w,X):
                for u in (-1.05,1.05):
                    k.door(w,X(u),g+.08);k.lantern(w,X(u+(.75 if u<0 else -.75)),g+1.9)
            end_face(f,sg,vi+sg*.015,-s.E,s.E,doors)
            continue
        W=s.W
        # ---- end walls, down to the neighbour's roof
        for v,sg,nb,o in ((s.v0,-1,prev,o0),(s.v1,1,nxt,o1)):
            solid=nb if nb and nb.kind!='porch' else None
            U=s.ubreaks(v,W)
            if s.kind=='low' and not solid:U|={-s.E+.1,s.E-.1}
            if solid:
                U|={x for x in solid.ubreaks(v,solid.E)|{-solid.W,solid.W} if abs(x)<max(U)}
            U=sorted(U)
            def endw(w,X):
                for a,c in zip(U,U[1:]):
                    mid=(a+c)/2;ta,tc=s.z(a,v)-.05,s.z(c,v)-.05
                    if abs(mid)>W:za=zc=2.62+fl
                    else:
                        za=zc=min(fl,gz(mid,v))-.0
                        if solid and abs(mid)<solid.W:za,zc=min(ta,solid.z(a,v)-.12),min(tc,solid.z(c,v)-.12)
                    panel(w,X(a),X(c),za,zc,ta,tc,wallc)
                    if not solid and abs(mid)<W:
                        g=min(gz(u,v) for u in np.linspace(a,c,12))
                        if g-.3<min(za,zc):panel(w,X(a),X(c),g-.3,g-.3,za,zc,FOUND,'concrete')
                if solid:
                    if s.R-solid.R>2.6:
                        k.vent(w,X(0),s.R-1.0,.36)
                        zw=FL*(s.floors-1)+SILL
                        for u in (-3.0,3.0):
                            if solid.z(u,v)<zw-.15:k.win(w,X(u),zw,.85)
                    return
                if s.cross:return
                if s.kind!='main':k.vent(w,X(0),s.R-.95,.36 if s.R>8 else .27)
                if lod:return
                porch_here=nb is not None
                if porch_here:
                    for u in (-4.6,4.6):
                        if abs(u)<W-.6:k.win(w,X(u),fl+SILL,ac=.6)
                elif s.kind in('low','pav'):
                    for u in (-3.6,0,3.6):k.win(w,X(u),fl+SILL,ac=.3)
                    if s.kind=='pav':
                        for u in (-2.4,2.4):k.win(w,X(u),fl+FL+SILL,ac=.3)
                else:
                    for flo in range(s.floors):
                        for u in (-4.2,4.2):k.win(w,X(u),fl+flo*FL+SILL,ac=.4)
            end_face(f,sg,v,-max(U),max(U),endw)
        # corner boards
        if not lod:
            for v,d in ((s.v0,1),(s.v1,-1)):
                for sg in (-1,1):
                    g=min(fl,gz(sg*W,v));top=s.z(W,v)-.18
                    f.box(sg*(W-.12),sg*(W+.025),v-d*.022,v+d*.13,g,top,'wood',TRIM,'du')
        # ---- long walls
        for sg in (-1,1):
            isfront=sg==front;V=s.vbreaks(W,s.v0,s.v1)
            def sidew(w,X):
                for a,c in zip(V,V[1:]):
                    ta,tc=s.z(W,a)-.05,s.z(W,c)-.05
                    if s.kind=='low':ta=tc=s.z(W,a)-.02
                    panel(w,X(a),X(c),fl,fl,ta,tc,wallc)
                for a,c in zip(np.linspace(s.v0,s.v1,5),np.linspace(s.v0,s.v1,5)[1:]):
                    g=min(low_g(sg*W,a,c),fl)-.3
                    panel(w,X(a),X(c),g,g,fl,fl,FOUND,'concrete')
                L=s.v1-s.v0
                if s.kind=='main':
                    bv=s.bay[0];ac=.45
                    # the side of the bay away from the entrance is the wide one
                    far=(s.v0,bv-2.15) if (s.cross[0]<bv) else (bv+2.15,s.v1)
                    near=(bv+2.15,s.v1) if far[1]<=bv else (s.v0,bv-2.15)
                    fw=far[1]-far[0];cols=[far[0]+fw*.26,far[0]+fw*.7] if fw>4.2 else [(far[0]+far[1])/2]
                    pairat=rng.randrange(len(cols))
                    for flo in range(s.floors):
                        z=flo*FL+SILL
                        for n2,v in enumerate(cols):
                            if flo==0:
                                if n2==pairat:z0=level(gz,sg*W,v-.9,v+.9);k.slider(w,X(v),z0,z0+2.12,1.75)
                                else:k.win(w,X(v),z,ac=ac)
                            else:k.win(w,X(v),z,pair=n2==pairat and fw>4.2,ac=ac)
                        if near[1]-near[0]>1.4:k.win(w,X((near[0]+near[1])/2),z,ac=ac*.6)
                    if s.cross[1]>s.R-s.sl*s.W+1.6 and s.cross[1]-s.bay[1]>1.5:k.vent(w,X(s.cross[0]),s.cross[1]-1.05,.36)
                    if s.floors==3 and not lod:k.lantern(w,X(cols[-1]+1.0 if cols[-1]+1.3<s.v1 else cols[-1]-1.0),5.3)
                elif s.kind=='mid':
                    c=(s.v0+s.v1)/2;g=level(gz,sg*s.W,c-1,c+1)-.08;flip=rng.choice((-1,1))
                    k.door(w,X(c-.45*flip),g+.08);k.win(w,X(c+.85*flip),.85,.85,1.3)
                    k.lantern(w,X(c-1.3*flip),g+1.85)
                    if not lod:
                        bx(w,X(c+.22*flip)-.09,X(c+.22*flip)+.09,0,.05,g+1.25,g+1.55,'#c9cbc8','metal')
                    arched(k,w,X(c),3.55,5.0,.92)
                elif s.kind=='low':
                    n2=max(1,int(L/1.9))
                    door_at=rng.randrange(n2)
                    for j in range(n2):
                        v=s.v0+L*(j+.5)/n2
                        if j==door_at:z0=level(gz,sg*W,s.v0,s.v1,2,v);k.slider(w,X(v),z0,z0+2.12,1.0);k.lantern(w,X(v+.75),z0+1.8)
                        else:k.win(w,X(v),fl+SILL,ac=.5)
                elif s.kind=='pav':
                    cols=[s.v0+L*t for t in (.17,.5,.82)];d=rng.randrange(3)
                    for j,v in enumerate(cols):
                        if j==d or j==(d+2)%3 and L>7:z0=level(gz,sg*W,s.v0,s.v1,3,v);k.slider(w,X(v),z0,z0+2.12,1.6)
                        else:k.win(w,X(v),fl+SILL,ac=.5)
                        k.win(w,X(v),fl+FL+SILL,pair=j==1,ac=.4)
            side_face(f,sg,W,s.v0,s.v1,sidew)
            if s.kind=='main':bay(f,k,s,sg,gz,rng);hood(f,k,s,sg,gz,rng)
            if s.kind=='mid':entrance(f,k,s,sg,gz,rng,isfront)
            if s.kind=='low':lowporch(f,k,s,sg,fl,gz,rng)
            if s.kind=='pav':lean(f,k,s,sg,fl,gz,rng,s.v0,s.v1,W,7.75,3.45,2.95)
        if s.kind=='mid' and not lod:
            v=(s.v0+s.v1)/2+rng.uniform(-.4,.4)
            u=front*4.6
            pts=lambda du,dv,h:[(u+a*du,v+c*dv,s.R-SL*abs(u+a*du)+h) for a,c in ((-1,-1),(1,-1),(1,1),(-1,1))]
            f.poly(pts(.62,.5,.045),'metal','#55585b');f.poly(pts(.5,.38,.07),'glass','#3c4c56')
    # ---- chimney, vent pipes, roof vents
    cu,cv,ct=P['chimney'];s=next(s for s in secs if s.v0<=cv<=s.v1)
    f.box(cu-.34,cu+.34,cv-.45,cv+.45,s.z(cu+.34,cv)-.1,ct,'clapboard',wallc,'d')
    if not lod:
        f.box(cu-.4,cu+.4,cv-.51,cv+.51,ct,ct+.07,'metal','#8b8e8f')
        for s in secs:
            if s.kind in('porch',):continue
            L=s.v1-s.v0
            for j in range(3 if s.kind=='main' else 1):
                v=s.v0+L*(.2+.28*j+rng.uniform(0,.1));u=rng.choice((-1,1))*rng.uniform(1.0,3.4)
                if s.cross and abs(u)>(s.R-s.z(0,v)+.01)/SL and s.z(u,v)>s.R-SL*abs(u)+.02:u*=.25
                z=s.z(u,v)
                if j%2:f.box(u-.17,u+.17,v-.17,v+.17,z-.05,z+.16,'metal','#55575a','d')
                else:f.tube((u,v,z-.05),(u,v,z+.38),.07,n=6,slot='metal',color='#c9cbc8')
    m.add(f,yaw=ang)

def low_g_(gz,pts):
    """Lowest ground along a line of walls."""
    return min(gz(*(np.array(a)+(np.array(b)-a)*t)) for a,b in zip(pts,pts[1:]) for t in np.linspace(0,1,12))

def bay(f,k,s,sg,gz,rng):
    """Angled bay under its own small gable."""
    v,apex=s.bay;W=s.W;U=8.65;a,c,d,e=v-2.0,v-1.3,v+1.3,v+2.0;eave=apex-CL*2.1-.02
    pts=[(W,a),(U,c),(U,d),(W,e)]
    if sg<0:pts=[(-x,y) for x,y in pts][::-1]
    g=min(0,min(gz(x,y) for x,y in pts),low_g_(gz,pts))
    for n,(p0,p1) in enumerate(zip(pts,pts[1:])):
        def fn(w,L,n=n):
            panel(w,0,L,0,0,eave,eave,k.wall);panel(w,0,L,g-.3,g-.3,0,0,FOUND,'concrete')
            for flo in range(s.floors):
                z=flo*FL+SILL
                if n==1:
                    if flo==0:z0=level(gz,sg*U,v-1,v+1);k.slider(w,L/2,z0,z0+2.12,1.9)
                    else:k.win(w,L/2,z,.9,pair=True,ac=.15)
                else:k.win(w,L/2,z,.55,ac=0)
        face(f,p0,p1,fn)
    if not k.lod:
        for x,y in pts:f.box(x-.055,x+.055,y-.055,y+.055,g,eave,'wood',TRIM,'du')
    # gable over the bay: front triangle, roof, rake boards, flat soffit
    def top(w,X):
        x0,x1=sorted((X(v-2.0),X(v+2.0)));w.poly([(x0,0,eave),(x1,0,eave),(X(v),0,apex-.08)],'clapboard',k.wall)
        k.vent(w,X(v),eave+.5,.25)
        if not k.lod:bx(w,X(v)-2.1,X(v)+2.1,0,.07,eave-.12,eave+.03,TRIM,'wood','b')
    side_face(f,sg,U,v-2.1,v+2.1,top)
    u0,u1=sg*7.9,sg*(U+.25)
    for side in (-1,1):
        ve=v+side*2.25;ze=apex-CL*2.25
        p=[(u0,v,apex),(u0,ve,ze),(u1,ve,ze),(u1,v,apex)]
        arr=np.array(p);nz=np.cross(arr[1]-arr[0],arr[2]-arr[0])[2]
        f.poly(p if nz>0 else p[::-1],'roof_asphalt',ROOF)
        if k.lod:continue
        strip(f,(u1,v,apex),(u1,ve,ze),(sg,0),.2)
        strip(f,(u0,ve,ze),(u1,ve,ze),(0,side),.14)
    down(f,[(sg*W,a,eave),(sg*(U+.02),c,eave),(sg*(U+.02),d,eave),(sg*W,e,eave)])

def lean(f,k,s,sg,fl,gz,rng,a,c,U0,U1,z0,z1):
    """Shed roof along a long wall from U0 (height z0) out to U1 (z1), on posts."""
    z0+=fl;z1+=fl
    p=[(sg*U0,a,z0),(sg*U1,a,z1),(sg*U1,c,z1),(sg*U0,c,z0)]
    f.poly(p if sg>0 else p[::-1],'roof_asphalt',ROOF)
    if not k.lod:
        strip(f,(sg*U1,a,z1),(sg*U1,c,z1),(sg,0),.2)
        down(f,[(sg*U0,a,z1-.19),(sg*U1,a,z1-.19),(sg*U1,c,z1-.19),(sg*U0,c,z1-.19)])
    for v,side in (() if k.lod else ((a,-1),(c,1))):
        t=[(sg*U0,v,z1-.19),(sg*U1,v,z1-.19),(sg*U1,v,z1),(sg*U0,v,z0)]
        arr=np.array(t);ny=np.cross(arr[1]-arr[0],arr[3]-arr[0])[1]
        f.poly(t if ny*side>0 else t[::-1],'wood',TRIM)
    n=2 if k.lod else max(2,int((c-a)/2.8)+1)
    for v in np.linspace(a+.12,c-.12,n):
        u=sg*(U1-.14);g=gz(u,v)
        post(f,gz,u,v,.065,z1-.18)
        if not k.lod:
            f.box(u-.1,u+.1,v-.1,v+.1,g,g+.22,'wood',TRIM,'d')
    if not k.lod:
        for v0,v1 in zip(np.linspace(a,c,4),np.linspace(a,c,4)[1:]):
            top=max(gz(sg*U0,v) for v in np.linspace(v0,v1,9))+.08
            slab(f,gz,sg*U0,sg*(U1+.05),v0,v1,top,edge=('u',sg))
        v=rng.uniform(a+.7,c-.7);patio(f,sg,U1-.75,v,max(gz(sg*U0,x) for x in np.linspace(v-.6,v+.6,5))+.08,rng)

def hood(f,k,s,sg,gz,rng):
    """Low porch roof along the ground floor beside the bay, away from the entrance."""
    v=s.bay[0]
    a,c=(s.v0,v-2.1) if s.cross[0]<v else (v+2.1,s.v1)
    if c-a<2:return
    lean(f,k,s,sg,0,gz,rng,a+.05,c-.05,s.W,8.75,3.3,2.95)

def lowporch(f,k,s,sg,fl,gz,rng):
    U=s.E-.2;zb=s.z(U,0)
    if not k.lod:f.box(sg*(U-.09),sg*(U+.09),s.v0+.025,s.v1-.025,zb-.34,zb-.17,'wood',TRIM,'u')
    L=s.v1-s.v0
    for v in np.linspace(s.v0+.12,s.v1-.12,2 if k.lod else max(2,int(L/2.6)+1)):
        g=gz(sg*U,v);post(f,gz,sg*U,v,.07,zb-.3)
        if not k.lod:f.box(sg*U-.11,sg*U+.11,v-.11,v+.11,g,g+.22,'wood',TRIM,'d')
    if k.lod:return
    top_at=lambda a,c:max(gz(sg*s.W,v) for v in np.linspace(a,c,9))+.08
    for a,c in zip(np.linspace(s.v0,s.v1,3),np.linspace(s.v0,s.v1,3)[1:]):
        slab(f,gz,sg*s.W,sg*(U+.15),a,c,top_at(a,c),edge=('u',sg))
    v=rng.uniform(s.v0+.8,s.v1-.8);mid=(s.v0+s.v1)/2;patio(f,sg,U-.55,v,top_at(*((s.v0,mid) if v<mid else (mid,s.v1))),rng)
    # little vented dormer face on the porch roof, one side only
    if rng.random()<.6 or sg<0:
        v=(s.v0+s.v1)/2;u=7.0;z=s.z(u,v);h=.62;back=u-h/SL
        def tri(w,X):
            w.poly([(X(v)-.95,0,z),(X(v)+.95,0,z),(X(v),0,z+h)],'clapboard',k.wall);k.vent(w,X(v),z+.24,.19)
        side_face(f,sg,u,v-1,v+1,tri)
        for side in (-1,1):
            p=[(sg*u,v,z+h),(sg*u,v+side*.95,z),(sg*back,v,z+h)]
            arr=np.array(p);nz=np.cross(arr[1]-arr[0],arr[2]-arr[0])[2]
            f.poly(p if nz>0 else p[::-1],'roof_asphalt',ROOF)
            strip(f,(sg*(u+.02),v,z+h+.03),(sg*(u+.02),v+side*1.0,z+.02),(sg,0),.11)

def entrance(f,k,s,sg,gz,rng,isfront):
    """The porch over the two-sided entrance."""
    c=(s.v0+s.v1)/2;a,d=s.v0+.1,s.v1-.1;U0,U1=s.W,9.9;g=level(gz,sg*s.W,a,d)-.08
    z0,z1=g+3.3,g+2.82
    p=[(sg*U0,a-.12,z0),(sg*(U1+.12),a-.12,z1),(sg*(U1+.12),d+.12,z1),(sg*U0,d+.12,z0)]
    f.poly(p if sg>0 else p[::-1],'roof_asphalt',ROOF)
    if not k.lod:strip(f,(sg*(U1+.12),a-.12,z1),(sg*(U1+.12),d+.12,z1),(sg,0),.22)
    if not k.lod:f.box(sg*(U1-.18),sg*(U1+.02),a,d,z1-.46,z1-.21,'wood',TRIM,'')
    down(f,[(sg*U0,a,z1-.21),(sg*U1,a,z1-.21),(sg*U1,d,z1-.21),(sg*U0,d,z1-.21)])
    for v,side in ((a,-1),(d,1)):
        t=[(sg*U0,v,z1-.21),(sg*U1,v,z1-.21),(sg*U1,v,z1+.02),(sg*U0,v,z0-.02)]
        arr=np.array(t);ny=np.cross(arr[1]-arr[0],arr[3]-arr[0])[1]
        f.poly(t if ny*side>0 else t[::-1],'clapboard',k.wall)
        if not k.lod:strip(f,(sg*U0,v+side*.12,z0),(sg*(U1+.12),v+side*.12,z1),(0,side),.16)
    for v in (a+.12,d-.12):
        u=sg*(U1-.1)
        post(f,gz,u,v,.075,z1-.44)
        if not k.lod:
            f.box(u-.11,u+.11,v-.11,v+.11,g,g+.24,'wood',TRIM,'d');f.box(u-.11,u+.11,v-.11,v+.11,z1-.54,z1-.46,'wood',TRIM,'')
    slab(f,gz,sg*U0,sg*(U1+.1),a,d,g+.08,edge=('u',sg))
    if k.lod:return
    for u0,u1 in ((U1+.1,U1+1.0),(U1+1.0,U1+2.0)):   # walk, down to the ground
        slab(f,gz,sg*u0,sg*u1,c-.6,c+.6,gz(sg*u1,c)+.04,'#b4b1a9')
    # downpipe, mat, planter by the post
    for v in (a-.05,):f.tube((sg*(U1+.05),v,g+.1),(sg*(U1+.05),v,z1-.2),.04,n=5,slot='metal',color=TRIM,caps=False)
    f.box(sg*(U0+.15),sg*(U0+.65),c-.75,c-.15,g+.08,g+.095,'paint','#4c453d','d')
    for v in (a+.45,d-.45):
        if rng.random()<(.8 if isfront else .45):
            u=sg*(U0+.35)
            f.tube((u,v,g+.08),(u,v,g+.42),.17,.22,n=7,slot='paint',color=rng.choice(('#8a5a44','#6d6f6c','#4d4f52')))
            f.tube((u,v,g+.4),(u,v,g+rng.uniform(.62,.85)),.24,.08,n=6,slot='paint',color=rng.choice(('#4d6340','#5b6b45','#46583c')))

def patio(f,sg,u,v,g,rng):
    """Chair, table or planter on a patio, by the seed."""
    u=sg*u;r=rng.random()
    if r<.55:
        c=rng.choice(('#3b3e40','#c9cac6','#3f5048','#6b5443'))
        for dv in ((0,) if r<.3 else (-.6,.6)):
            y=v+dv
            f.box(u-.24,u+.24,y-.24,y+.24,g+.4,g+.45,'metal',c);f.box(u-sg*.26,u-sg*.2,y-.24,y+.24,g+.45,g+.92,'metal',c)
            for a in (-.2,.2):
                for b in (-.2,.2):f.box(u+a-.018,u+a+.018,y+b-.018,y+b+.018,g,g+.4,'metal',c,'du')
        if r>=.3:
            f.tube((u,v,g+.6),(u,v,g+.63),.32,n=8,slot='metal',color=c);f.tube((u,v,g),(u,v,g+.6),.03,n=5,slot='metal',color=c,caps=False)
    elif r<.8:
        f.box(u-.22,u+.22,v-.55,v+.55,g,g+.34,'wood','#77604a','d');f.box(u-.17,u+.17,v-.5,v+.5,g+.34,g+.52,'paint','#526a42','d')
