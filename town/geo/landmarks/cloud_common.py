"""Shared by the cloud_*.py buildings (not a landmark itself): a plan cut into zones of different roof height.
tile() cuts the outline into zones, runs() finds every wall between a zone and the ground or a lower neighbour, and
mass() draws those walls (with real openings), parapets and roof decks. Coordinates are the building frame (u,v);
walls run counter-clockwise, so outside is on the right, exactly as in old_campus_common.py."""
import math,os,sys
import shapely as S
from shapely.geometry import Polygon,Point,box
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import *

NAME,IDS='cloud_common',[]      # so that building every file in this folder stays harmless

def parts(g):
    return [p for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon' and p.area>.02 and not p.buffer(-.07).is_empty]

def square(ring,tol=2.0):
    """Make walls that are square to the frame within tol degrees exactly square (they are a few cm off in the record)."""
    P=[list(p) for p in ring];n=len(P)
    for k in (0,1):                                       # k=0: walls along v share one u; k=1: walls along u share one v
        i=0;done=set()
        for i in range(n):
            if i in done:continue
            grp=[i];j=i
            while True:
                a,b=ring[j],ring[(j+1)%n];d=(abs(b[k]-a[k]),abs(b[1-k]-a[1-k]))
                if d[0]>.45 or d[0]>math.tan(math.radians(tol))*d[1]+.02 or (j+1)%n in grp:break
                j=(j+1)%n;grp.append(j)
            j=i
            while True:
                a,b=ring[j-1],ring[j];d=(abs(b[k]-a[k]),abs(b[1-k]-a[1-k]))
                if d[0]>.45 or d[0]>math.tan(math.radians(tol))*d[1]+.02 or (j-1)%n in grp:break
                j=(j-1)%n;grp.append(j)
            c=round(sum(ring[t][k] for t in grp)/len(grp),2)
            for t in grp:P[t][k]=c;done.add(t)
    return [tuple(p) for p in P]

def tile(ring,specs,rest):
    """specs: [(name, polygon or (u0,u1,v0,v1), deck height, options)], first wins; rest: the same for what is left over.
    options: top (parapet height above the deck, .4), roof=False (the caller draws the roof), any others are kept."""
    left=Polygon(ring).buffer(0);out=[]
    for name,shape,deck,o in list(specs)+[(rest[0],None,rest[1],rest[2])]:
        p=left if shape is None else left.intersection(box(shape[0],shape[2],shape[1],shape[3]) if isinstance(shape,tuple) else Polygon(shape))
        left=left.difference(p)
        for a in parts(p):
            a=S.geometry.polygon.orient(a.simplify(.02));out.append(dict(name=name,poly=a,deck=deck,top=deck+o.get('top',.4),roof=o.get('roof',True),o=o))
    return out

def runs(zones):
    """-> [(zone, neighbour or None, p0, p1)] with straight neighbours merged."""
    pts=[c for z in zones for r in (z['poly'].exterior,*z['poly'].interiors) for c in r.coords];big=[(z,z['poly'].buffer(.03)) for z in zones];out=[]
    for z in zones:
        for r in (z['poly'].exterior,*z['poly'].interiors):
            C=list(r.coords)[:-1];row=[]
            for a,b in zip(C,C[1:]+C[:1]):
                L=math.dist(a,b)
                if L<.03:continue
                ux,uy=(b[0]-a[0])/L,(b[1]-a[1])/L;t={0.,L}
                for p in pts:
                    s=(p[0]-a[0])*ux+(p[1]-a[1])*uy;d=abs((p[1]-a[1])*ux-(p[0]-a[0])*uy)
                    if d<.05 and .05<s<L-.05:t.add(s)
                t=sorted(t)
                for s0,s1 in zip(t,t[1:]):
                    if s1-s0<.03:continue
                    m=Point(a[0]+ux*(s0+s1)/2+uy*.12,a[1]+uy*(s0+s1)/2-ux*.12)
                    nb=next((y for y,g in big if y is not z and g.contains(m)),None)
                    p0,p1=(a[0]+ux*s0,a[1]+uy*s0),(a[0]+ux*s1,a[1]+uy*s1)
                    if row and row[-1][1] is nb and math.dist(row[-1][3],p0)<.05 and abs((row[-1][4][0]*uy-row[-1][4][1]*ux))<.02 and row[-1][4][0]*ux+row[-1][4][1]*uy>0:
                        row[-1][3]=p1
                    else:row.append([z,nb,p0,p1,(ux,uy)])
            if len(row)>1 and row[0][1] is row[-1][1] and math.dist(row[-1][3],row[0][2])<.05 and abs(row[0][4][0]*row[-1][4][1]-row[0][4][1]*row[-1][4][0])<.02:
                row[0][2]=row.pop()[2]
            out+=[tuple(x[:4]) for x in row]
    return out

def flat(m,g,z,slot,color,up=True):
    """Horizontal polygon (holes allowed) at height z; z may be a function (u,v) of a plane."""
    h=z if callable(z) else (lambda u,v:z)
    for p in parts(g):
        if p.interiors:
            x0,y0,x1,y1=p.bounds;c=p.interiors[0].centroid.x
            flat(m,p.intersection(box(x0-1,y0-1,c,y1+1)),z,slot,color,up);flat(m,p.intersection(box(c,y0-1,x1+1,y1+1)),z,slot,color,up);continue
        C=list(S.geometry.polygon.orient(p.simplify(.005)).exterior.coords)[:-1]
        m.poly([(u,v,h(u,v)) for u,v in (C if up else C[::-1])],slot,color)

def side(p0,p1):
    """Compass letter of a wall in the building frame: E +u, N +v, W -u, S -v."""
    x,y=p1[1]-p0[1],p0[0]-p1[0]
    return ('E' if x>0 else 'W') if abs(x)>abs(y) else ('N' if y>0 else 'S')

def mass(m,zones,lod,foot,look,deckcol=MEMB,cope=STONE,copeslot='concrete',thick=.32,back='#8a4c3d'):
    """look(zone,neighbour,L,side,p0,p1,low) -> dict(color, slot, ops, extra=fn(f,L)) or None for no wall."""
    R=runs(zones)
    for z,nb,p0,p1 in R:
        low=foot if nb is None else nb['deck']-.06
        if z['top']<low+.12:continue
        if nb is not None and z['deck']<nb['deck']+.12:continue      # the taller zone draws the wall between them
        L=math.dist(p0,p1);k=look(z,nb,L,side(p0,p1),p0,p1,low)
        if k is None:continue
        ux,uy=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L;G=z['poly'].buffer(.01)        # bands stop short of an inside corner
        a_=.1 if G.contains(Point(p0[0]-ux*.05+uy*.05,p0[1]-uy*.05-ux*.05)) else 0;b_=.1 if G.contains(Point(p1[0]+ux*.05+uy*.05,p1[1]+uy*.05-ux*.05)) else 0
        def fn(f,L):
            f.ends=(a_,L-b_)
            wall(f,L,low,z['top'],k['color'],k.get('ops',()),lod,k.get('slot','brick'))
            if k.get('extra'):k['extra'](f,L)
            if not lod and z['roof'] and z['top']-z['deck']>.1:bx(f,a_,L-b_,0,.07,z['top']-.2,z['top']+.004,cope,copeslot)
        face(m,p0,p1,fn)
    for z in zones:
        if not z['roof']:continue
        if lod:flat(m,z['poly'],z['deck']+.12,'roof_membrane',deckcol);continue
        if z['top']-z['deck']<.1:flat(m,z['poly'],z['deck'],'roof_membrane',deckcol);continue
        rects=[]
        for y,nb,a,b in R:
            if y is not z or (nb is not None and nb['deck']>z['deck']-.3):continue
            L=math.dist(a,b);ux,uy=(b[0]-a[0])/L,(b[1]-a[1])/L;e=thick
            rects.append(Polygon([(a[0]-ux*e,a[1]-uy*e),(b[0]+ux*e,b[1]+uy*e),(b[0]+ux*e-uy*e,b[1]+uy*e+ux*e),(a[0]-ux*e-uy*e,a[1]-uy*e+ux*e)]))
        if not rects:flat(m,z['poly'],z['deck'],'roof_membrane',deckcol);continue
        st=S.union_all(rects).intersection(z['poly']).simplify(.01)
        flat(m,st,z['top'],copeslot,cope);flat(m,z['poly'].difference(st),z['deck'],'roof_membrane',deckcol)
        edge=z['poly'].boundary
        for p in parts(st):
            p=S.geometry.polygon.orient(p)
            for r in (p.exterior,*p.interiors):
                C=list(r.coords)
                for a,b in zip(C,C[1:]):
                    if math.dist(a,b)<.02 or edge.distance(Point((a[0]+b[0])/2,(a[1]+b[1])/2))<.02:continue
                    m.poly([(*a,z['deck']),(*b,z['deck']),(*b,z['top']),(*a,z['top'])],'brick',back)
    return R

def slope(ring,table,seat=0):
    """Ground height at a point beside a wall, from scan/ground.txt rows copied into the script. ring in any one frame."""
    def g(u,v):
        best=(1e9,0)
        for i,row in table.items():
            a,b=ring[i],ring[(i+1)%len(ring)];L=math.dist(a,b) or 1;t=max(0,min(1,((u-a[0])*(b[0]-a[0])+(v-a[1])*(b[1]-a[1]))/L/L))
            d=math.dist((u,v),(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t));x=t*(len(row)-1);k=min(int(x),len(row)-2)
            if d<best[0]:best=(d,row[k]+(row[k+1]-row[k])*(x-k)-seat)
        return best[1]
    return g

def clear(ops,p0,p1,g,gap=.2):
    """Drop openings whose foot is below the ground beside them."""
    L=math.dist(p0,p1);o=[]
    for w in ops:
        ok=True
        for x in (w['x0'],w['x1']):
            t=x/L
            if w['z0']<g(p0[0]+(p1[0]-p0[0])*t,p0[1]+(p1[1]-p0[1])*t)+(gap if not w.get('door') else -.05):ok=False
        if ok:o.append(w)
    return o

def hip(m,u0,u1,v0,v1,eave,rise,flat_z,over=.45,color=SLATE,slot='roof_slate',lod=0,trim=FRAME,deck=MEMB,sides='WESN',fascia=True):
    """Hip roof, rise metres per metre, cut off level at flat_z (or meeting in a ridge). Eave height is at the walls."""
    a,b,c,d=u0-over,u1+over,v0-over,v1+over;ze=eave-over*rise;k=min((flat_z-ze)/rise,(b-a)/2,(d-c)/2);zt=ze+k*rise
    lo=[(a,c),(b,c),(b,d),(a,d)];hi=[(a+k,c+k),(b-k,c+k),(b-k,d-k),(a+k,d-k)]
    for i,s_ in enumerate('SENW'):
        j=(i+1)%4;P=[(*lo[i],ze),(*lo[j],ze),(*hi[j],zt)]+([(*hi[i],zt)] if math.dist(hi[i],hi[j])>.02 else [])
        m.poly(P,slot,color)
        if s_ not in sides:continue
        if fascia:m.poly([(*lo[i],ze-.26),(*lo[j],ze-.26),(*lo[j],ze),(*lo[i],ze)],'wood',trim)
    if not lod and fascia:m.poly([(a,d,ze-.26),(b,d,ze-.26),(b,c,ze-.26),(a,c,ze-.26)],'wood',trim)
    if (b-a)/2-k>.02 and (d-c)/2-k>.02:m.poly([(*p,zt) for p in hi],'roof_membrane',deck)
    return zt

def stair(f,cx,w,z0,zg,d0=0,rail=True,color=STONE,tread=.3):
    """Flight from a sill at z0 down to the ground zg, starting d0 out from the wall."""
    n=max(1,math.ceil((z0-zg)/.17));h=(z0-zg)/n
    for i in range(n):bx(f,cx-w/2,cx+w/2,d0+i*tread,d0+(i+1)*tread,zg-.5,z0-i*h-.015,color if i%2 else shade(color,.94),'concrete','bd')
    if rail and n>2:
        D=d0+n*tread
        for x in (cx-w/2+.1,cx+w/2-.1):
            f.tube((x,-d0-.1,z0+.92),(x,-D+.15,zg+h+.92),.03,n=5,slot='metal',color=IRON,caps=False)
            for d,z in ((d0+.1,z0),(D-.15,zg+h)):f.tube((x,-d,z-.1),(x,-d,z+.92),.026,n=5,slot='metal',color=IRON,caps=False)
