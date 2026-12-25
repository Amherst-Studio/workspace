"""Helpers of the downtown-4 batch (not a landmark itself): the parts that tell one old house from the next. Roofs, walls, dormers and
posts come from the batches before (imported, not changed). New here: round and pointed window heads, window crowns, louvred shutters,
bargeboards, stickwork, shingled gables, porches in several styles, chimneys, bays and turrets, cellar doors, wooden fire stairs.
Wall frame f: x along the wall, d metres out from it, z up; f.g(x) is the ground beside it, f.top its upper edge."""
import os,sys,re,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_gateways import *
from cloud_downtown_3_common import *
from cloud_common import S as shp

NAME,IDS='cloud_downtown_4_common',[]

def ground(id_,ring,seat):
    """Ground beside the walls, straight from scan/ground-downtown-4.txt. seat: how far the model is raised, as in SEAT."""
    p=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'scan','ground-downtown-4.txt');s=open(p).read().split(f'## {id_}\n')[1].split('## ')[0]
    up=float(re.search(r'raised (-?[\d.]+)',s).group(1))
    return slope(ring,{int(k):[float(x)+up for x in r.split()] for k,r in re.findall(r'edge (\d+) .*?: (.*)',s)},seat)

# ------------------------------------------------------------ windows
def head_curve(o,kind,n=8,rise=None):
    """Points of a round, pointed or segmental window head from its left foot to its right foot."""
    x0,x1,z1=o['x0'],o['x1'],o['z1'];w=x1-x0;c=(x0+x1)/2;r=w/2
    if kind=='round':return [(c-r*math.cos(math.pi*i/n),z1-r+r*math.sin(math.pi*i/n)) for i in range(n+1)]
    if kind=='tri':h=rise or w*.6;return [(x0,z1-h),(c,z1),(x1,z1-h)]
    if kind=='point':
        h=w*math.sin(math.pi/3);L=[(x1-w*math.cos(math.pi/3*i/(n//2)),z1-h+w*math.sin(math.pi/3*i/(n//2))) for i in range(n//2+1)]
        return L+[(2*c-x,z) for x,z in L[-2::-1]]
    h=rise or w*.18;R=(r*r+h*h)/2/h;a=math.asin(r/R);return [(c+R*math.sin(-a+2*a*i/n),z1-R+R*math.cos(-a+2*a*i/n)) for i in range(n+1)]

def topped(f,o,kind,wall,slot,trim=None,w=.11,d=.04,rise=None,n=8):
    """Turn the square head of an opening that is already in the wall into a round or pointed one: wall-coloured corners and a moulding."""
    P=head_curve(o,kind,n,rise);c=(o['x0']+o['x1'])/2;z1=o['z1'];k=len(P)//2
    f.poly([(o['x0'],-.003,z1)]+[(x,-.003,z) for x,z in P[:k+1]],slot,wall);f.poly([(o['x1'],-.003,z1)]+[(x,-.003,z) for x,z in P[k:]],slot,wall)
    if not trim:return
    lo=o['z0'];f_=lambda a,b,s0,s1:bx(f,a,b,0,d,s0,s1,trim,'wood','b')
    f_(o['x0']-w,o['x0'],lo,P[0][1]);f_(o['x1'],o['x1']+w,lo,P[-1][1])
    s=(o['x1']-o['x0']+2*w)/(o['x1']-o['x0']);Q=[(c+(x-c)*s,P[0][1]+(z-P[0][1])*s) for x,z in P]
    for a,b,p,r in zip(P,P[1:],Q[1:],Q):
        f.poly([(a[0],-d,a[1]),(b[0],-d,b[1]),(p[0],-d,p[1]),(r[0],-d,r[1])],'wood',trim)
        f.poly([(r[0],-d,r[1]),(p[0],-d,p[1]),(p[0],0,p[1]),(r[0],0,r[1])],'wood',trim)
    bx(f,o['x0']-w-.04,o['x1']+w+.04,0,d+.06,lo-.08,lo-.002,trim,'wood','b')

def crowned(f,ops,color,kind='shelf',w=.1,d=.05,up=.16):
    """Flat boards round the windows with a crown over them. kind: shelf (flat cornice on two small brackets), cap (thin moulding),
    ped (little gable), eared (moulding that runs past the sides), plain."""
    for o in ops:
        x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];lo=z0-(0 if o.get('door') else .006);c=(x0+x1)/2
        bx(f,x0-w,x0,0,d,lo,z1,color,'wood','bdu');bx(f,x1,x1+w,0,d,lo,z1,color,'wood','bdu')
        if not o.get('door'):bx(f,x0-w-.04,x1+w+.04,0,d+.05,z0-.09,z0-.006,color,'wood','b')
        if kind=='plain':bx(f,x0-w,x1+w,0,d+.004,z1,z1+w,color,'wood','b');continue
        bx(f,x0-w,x1+w,0,d+.004,z1,z1+up,color,'wood','bu')
        if kind=='shelf':
            bx(f,x0-w-.08,x1+w+.08,0,d+.17,z1+up,z1+up+.07,color,'wood','b')
            for x in (x0-w/2,x1+w/2):bx(f,x-.045,x+.045,d,d+.12,z1+.0,z1+up-.002,color,'wood','bu')
        elif kind=='cap':bx(f,x0-w-.05,x1+w+.05,0,d+.07,z1+up,z1+up+.05,color,'wood','b')
        elif kind=='eared':bx(f,x0-w-.13,x1+w+.13,0,d+.1,z1+up-.05,z1+up+.05,color,'wood','b');[bx(f,min(x,x+s*.13),max(x,x+s*.13),0,d+.08,z1+up-.19,z1+up-.052,color,'wood','b') for x,s in ((x0-w,-1),(x1+w,1))]
        elif kind=='ped':bx(f,x0-w-.05,x1+w+.05,0,d+.1,z1+up,z1+up+.05,color,'wood','b');pediment(f,c,x1-x0+2*w+.1,z1+up+.052,(x1-x0)*.24,color,.1)

def blinds(f,ops,color,kind='louvre',gap=.12,w=None,d=.045):
    """Shutters: louvre (rails and slats), panel (two panels) or point (louvred, cut to a point like the window between them)."""
    for o in ops:
        ww=w or (o['x1']-o['x0'])*.5;z0,z1=o['z0'],o['z1'];dk=shade(color,.72)
        for a,s in ((o['x0']-gap-ww,1),(o['x1']+gap,-1)):
            b=a+ww
            if a<f.ends[0]+.03 or b>f.ends[1]-.03 or o.get('only',s)!=s:continue
            if kind=='point':
                h=(o['x1']-o['x0'])*.6;P=[(a,z0),(b,z0),(b,z1-(.12 if s>0 else h)),(a,z1-(h if s>0 else .12))];f.poly([(x,-d,z) for x,z in P],'wood',color)
                for p,r in zip(P,P[1:]+P[:1]):f.poly([(p[0],-d,p[1]),(p[0],0,p[1]),(r[0],0,r[1]),(r[0],-d,r[1])],'wood',dk)
                zz=z1-h
            else:bx(f,a,b,0,d,z0,z1,color,'wood','b');zz=z1
            t=.055;k=2;hh=(zz-z0)/k
            for i in range(k):
                p,r=z0+i*hh+t,z0+(i+1)*hh-t
                if kind=='panel':bx(f,a+t+.02,b-t-.02,d,d+.016,p+.03,r-.03,shade(color,1.12),'wood','b')
                else:
                    n=max(3,int((r-p)/.13))
                    for j in range(n):q(f,a+t,b-t,p+(j+.12)*(r-p)/n,p+(j+.62)*(r-p)/n,d+.004,dk,'wood')

def cooler(f,o,color='#c7c6bf'):
    """Window air conditioner standing in the lower sash."""
    c=(o['x0']+o['x1'])/2;w=min(.56,o['x1']-o['x0']-.2);z=o['z0']+.03;bx(f,c-w/2,c+w/2,-.06,.34,z,z+.38,color,'metal','b')
    for i in range(3):q(f,c-w/2+.05,c+w/2-.05,z+.07+i*.09,z+.11+i*.09,.344,shade(color,.7),'metal')

# ------------------------------------------------------------ walls and gables
def wallshape(f,z0=None,z1=None,x0=None,x1=None,inset=0.):
    """The wall itself as a flat shape (x,z), cut to a height range."""
    P=[]
    for a,b in f.top:P.append(Polygon([(a[0],-9),(b[0],-9),(b[0],b[1]-inset),(a[0],a[1]-inset)]))
    lo=[Polygon([(a[0],-20),(b[0],-20),(b[0],b[1]),(a[0],a[1])]) for a,b in f.low];s=shp.unary_union(P).difference(shp.unary_union(lo).buffer(.004))
    a,b=f.ends;return s.intersection(box(a+.004 if x0 is None else x0,-20 if z0 is None else z0,b-.004 if x1 is None else x1,40 if z1 is None else z1))

def skin(f,ops,shape,color,slot,d=.03,pad=.12,edge=True):
    """Lay another cladding over part of a wall (shingles in a gable, boards between two bands), leaving the windows free."""
    for o in ops:shape=shape.difference(box(o['x0']-pad,o['z0']-pad,o['x1']+pad,o['z1']+pad))
    for p in parts(shape):
        p=shp.geometry.polygon.orient(p.simplify(.004))
        for t in ([p] if not p.interiors and p.convex_hull.area-p.area<1e-4 else shp.constrained_delaunay_triangles(p).geoms):
            if t.area>1e-4:t=shp.geometry.polygon.orient(t);f.poly([(x,-d,z) for x,z in list(t.exterior.coords)[:-1]],slot,color)
        if edge:
            for r in (p.exterior,*p.interiors):
                C=list(r.coords)
                for a,b in zip(C,C[1:]):
                    if abs(a[1]-b[1])<.01 and b[0]>a[0]:f.poly([(a[0],0,a[1]),(b[0],0,b[1]),(b[0],-d,b[1]),(a[0],-d,a[1])],slot,color)

def strips(f,ops,L,color,w=.12,d=.05,slot='wood'):
    """Straight boards on a wall: L is a list of ((x,z),(x,z)). Each is kept out of the windows and under the roof."""
    W0=wallshape(f,inset=.02)
    for o in ops:W0=W0.difference(box(o['x0']-.1,o['z0']-.1,o['x1']+.1,o['z1']+.1))
    for i,(a,b) in enumerate(L):
        l=math.dist(a,b);n=(-(b[1]-a[1])/l*w/2,(b[0]-a[0])/l*w/2);e=d+(i%4)*.004
        for p in parts(Polygon([(a[0]-n[0],a[1]-n[1]),(b[0]-n[0],b[1]-n[1]),(b[0]+n[0],b[1]+n[1]),(a[0]+n[0],a[1]+n[1])]).intersection(W0)):
            C=list(shp.geometry.polygon.orient(p.simplify(.01)).exterior.coords)[:-1]
            if len(C)<3 or p.convex_hull.area-p.area>.002:C=list(shp.geometry.polygon.orient(p.convex_hull).exterior.coords)[:-1]
            f.poly([(x,-e,z) for x,z in C],slot,color)
            for s,t in zip(C,C[1:]+C[:1]):f.poly([(s[0],-e,s[1]),(s[0],0,s[1]),(t[0],0,t[1]),(t[0],-e,t[1])],slot,shade(color,.92))

def peak(f):
    """(x, z) of the highest point of a gable wall."""
    return max((p for s in f.top for p in s),key=lambda p:p[1])

def rakes(f,out,least=.15):
    """Sloping roof edges over a gable wall, as they run at the end of the overhang: [((x,z),(x,z))] from foot to top."""
    r=[]
    for a,b in f.top:
        k=(b[1]-a[1])/(b[0]-a[0])
        if abs(k)<least:continue
        lo,hi=(a,b) if k>0 else (b,a);s=1 if hi[0]>lo[0] else -1;r.append(((lo[0]-s*out,lo[1]-abs(k)*out),hi))
    return r

def verge(f,d,color,over=.3,h=.24,kind='scallop',step=.34,t=.05,slot='wood',up=.02):
    """Bargeboard hanging from the roof edge d metres out from a gable wall. kind: plain, scallop (round lobes) or saw (points)."""
    for lo,hi in rakes(f,over):
        L=math.dist(lo,hi);ux,uz=(hi[0]-lo[0])/L,(hi[1]-lo[1])/L;P=lambda s,q_:(lo[0]+ux*s,lo[1]+up+uz*s-q_);rt=hi[0]>lo[0]
        E=[(0,h),(L,h)]
        if kind!='plain':
            n=max(2,round(L/step));E=[]
            for i in range(n):
                a=L*i/n;w=L/n;E+=[(a,h),(a+w*.25,h+w*.3),(a+w*.5,h+w*.4),(a+w*.75,h+w*.3)] if kind=='scallop' else [(a,h),(a+w*.5,h+w*.42)]
            E.append((L,h))
        for (a,qa),(b,qb) in zip(E,E[1:]):
            for y in (d,d-t):
                T=[P(a,qa),P(b,qb),P(b,-.0),P(a,-.0)];T=T if (y==d)==rt else T[::-1];f.poly([(x,-y,z) for x,z in T],slot,color)
            T=[(*P(a,qa),d-t),(*P(b,qb),d-t),(*P(b,qb),d),(*P(a,qa),d)];T=T if rt else T[::-1];f.poly([(x,-y,z) for x,z,y in T],slot,color)

def truss(f,d,color,w=2.2,kind='king',t=.07,b=.09,drop=.0):
    """Open timber ornament in the peak of a gable, d metres out: king (post and tie), arch (a curved brace with a pendant), sun (rays)."""
    x,z=peak(f);sl=[abs((q_[1]-p[1])/(q_[0]-p[0])) for p,q_ in f.top if abs(q_[1]-p[1])>.2]
    if not sl:return
    k=min(sl);h=w/2*k;z0=z-h-drop;y=d-t
    def strip(p,r,ww,e=0.):
        l=math.dist(p,r);n=(-(r[1]-p[1])/l*ww/2,(r[0]-p[0])/l*ww/2);C=[(p[0]-n[0],p[1]-n[1]),(r[0]-n[0],r[1]-n[1]),(r[0]+n[0],r[1]+n[1]),(p[0]+n[0],p[1]+n[1])]
        f.poly([(a,-d+e,c) for a,c in C],'wood',color);f.poly([(a,-y-e,c) for a,c in C[::-1]],'wood',color)
        for s,u in zip(C,C[1:]+C[:1]):f.poly([(s[0],-d+e,s[1]),(s[0],-y-e,s[1]),(u[0],-y-e,u[1]),(u[0],-d+e,u[1])],'wood',shade(color,.9))
    if kind=='king':strip((x-w/2,z0),(x+w/2,z0),b*1.2);strip((x,z0-.32),(x,z-.1),b,.004);[strip((x,z0+h*.1),(x+s*w*.27,z0+h*.44),b*.7,.008) for s in (-1,1)]
    elif kind=='arch':
        P=[(x-w/2*math.cos(math.pi*i/8),z0-.1+h*.72*math.sin(math.pi*i/8)) for i in range(9)]
        for i,(p,r) in enumerate(zip(P,P[1:])):strip(p,r,b,.003*(i%2))
        strip((x,z0+h*.3),(x,z-.1),b,.008);f.tube((x,-(y+d)/2,z0+h*.08),(x,-(y+d)/2,z0+h*.3),.02,.07,7,'wood',color)
    elif kind=='sun':
        strip((x-w/2,z0),(x+w/2,z0),b)
        for i in range(1,6):a=math.pi*i/6;l=min(h*.8/max(.2,math.sin(a)+abs(math.cos(a))*k),w*.42);strip((x,z0+.02),(x+math.cos(a)*l,z0+math.sin(a)*l),b*.55,.004+.002*(i%3))

def finial(m,u,v,z,h=.7,color=WHITE,slot='wood'):
    m.tube((u,v,z-.1),(u,v,z+h*.45),.05,.05,7,slot,color,False);m.tube((u,v,z+h*.45),(u,v,z+h*.6),.05,.11,7,slot,color,False);m.tube((u,v,z+h*.6),(u,v,z+h),.11,.012,7,slot,color)

def cresting(m,a,b,z,h=.32,color='#3a3d3c',step=.34,slot='metal'):
    """Row of small points along a ridge or a flat roof edge."""
    L=math.dist(a,b);n=max(1,round(L/step));f=Mesh();f.box(0,L,-.02,.02,z,z+.06,slot,color,'d')
    for i in range(n):
        x=(i+.5)*L/n;w=L/n*.36
        for y,o in ((-.012,1),(.012,-1)):P=[(x-w,y,z+.055),(x+w,y,z+.055),(x+w*.35,y,z+h*.55),(x,y,z+h),(x-w*.35,y,z+h*.55)];f.poly(P if o>0 else P[::-1],slot,color)
    m.add(f,at=(a[0],a[1],0),yaw=math.atan2(b[1]-a[1],b[0]-a[0]))

def scroll(f,x,z,d=.45,h=.45,color=WHITE,w=.1,slot='wood'):
    """One curved bracket with its top at z."""
    P=[(0,z-h),(d*.28,z-h*.78),(d*.45,z-h*.42),(d,z-h*.25),(d,z),(0,z)];w/=2
    for s in (-1,1):
        for T in ([P[0],P[1],P[5]],[P[1],P[2],P[5]],[P[2],P[3],P[4],P[5]]):f.poly([(x+s*w,-y,q_) for y,q_ in (T if s<0 else T[::-1])],slot,color)
    for (y0,q0),(y1,q1) in zip(P,P[1:4]):f.poly([(x-w,-y0,q0),(x+w,-y0,q0),(x+w,-y1,q1),(x-w,-y1,q1)],slot,shade(color,.94))
    f.poly([(x-w,-d,z-h*.25),(x+w,-d,z-h*.25),(x+w,-d,z),(x-w,-d,z)],slot,color)

def eaves(f,color,h=.42,d=.06,kind=None,step=.9,out=.42,x0=None,x1=None,z=None,pair=.26,bh=.42,rise=0.):
    """Frieze board under a level eave, with brackets (kind='bracket'), modillion blocks ('block') or beads ('bead'). rise: slope of the
    roof, so that brackets stay under it."""
    a,b=f.ends;a=a if x0 is None else x0;b=b if x1 is None else x1;z=min(at(f.top,a+.02),at(f.top,b-.02,False))-.2-rise*out if z is None else z
    if b-a<.3:return
    bx(f,a,b,0,d,z-h,z,color,'wood','bu');bx(f,a,b,0,d+.03,z-h-.05,z-h,color,'wood','b')
    if kind=='bracket':
        e=.14+pair/2;i,j=a+e+(out if f.ends[0]>.01 else 0),b-e-(out if f.ends[1]<f.top[-1][1][0]-.01 else 0)      # clear of the wall that meets this one in a corner
        if j-i>.3:
            n=max(1,round((j-i)/step))
            for c in range(n+1):
                for t in ((-pair/2,pair/2) if pair else (0,)):scroll(f,i+(j-i)*c/n+t,z,out,bh,color)
    if kind in('block','bead'):
        w,o=(.13,out) if kind=='block' else (.07,.1);n=max(1,round((b-a)/step))
        for i in range(n):x=a+(b-a)*(i+.5)/n;bx(f,x-w/2,x+w/2,d,o,z-(.14 if kind=='block' else .11),z-.004,color,'wood','bu')

# ------------------------------------------------------------ porches
def post(m,u,v,z0,z1,kind,r,color,lod=0):
    """One porch post: square, chamfer (square with cut corners between blocks), turned, column."""
    if lod or kind=='square':
        m.box(u-r,u+r,v-r,v+r,z0,z1,'wood',color,'du')
        if not lod:
            for a,b,e in ((z0,z0+.14,.04),(z1-.16,z1-.05,.045)):m.box(u-r-e,u+r+e,v-r-e,v+r+e,a,b,'wood',color,'d' if a==z0 else '')
        return
    if kind=='column':pillar(m,u,v,z0,z1,r,color,0,n=10);return
    zb,zt=z0+.92,z1-.62;m.box(u-r,u+r,v-r,v+r,z0,zb,'wood',color,'d');m.box(u-r,u+r,v-r,v+r,zt,z1,'wood',color,'u')
    if kind=='chamfer':
        k=r*.78;m.tube((u,v,zb),(u,v,zt),k,k,8,'wood',color,False)
        for z in (zb,zt-.07):m.box(u-r-.03,u+r+.03,v-r-.03,v+r+.03,z,z+.07,'wood',color,'')
    else:
        h=zt-zb;P=[(0,r*.95),(.06,r*.55),(.12,r*.9),(.35,r*.8),(.8,r*.6),(.88,r*.9),(.94,r*.55),(1,r*.95)]
        for (a,ra),(b,rb) in zip(P,P[1:]):m.tube((u,v,zb+h*a),(u,v,zb+h*b),ra,rb,8,'wood',color,False)

def gallery(m,P,z0,z1,lod,kind='chamfer',r=.075,step=2.4,color=WHITE,gaps=(),rail='square',frieze=None,brk='curve',beam_=.26,h=.8,ends=(True,True),rc=None,bs=.42,twin=False):
    """Open porch front along the points P. rail: square, turned, solid (boarded), cross, None; frieze: spindle, bead, arch, slats, None;
    brk: curve, fan, knee, None; gaps: [(a,b)] along the line without a rail, for steps; twin: posts in pairs."""
    s0=0;rc=rc or color
    for i,(a,b) in enumerate(zip(P,P[1:])):
        L=math.dist(a,b);k=max(1,round(L/step));last=i==len(P)-2;T=[L*j/k for j in range(k+1)];ux,uy=(b[0]-a[0])/L,(b[1]-a[1])/L;w=lambda x:(a[0]+ux*x,a[1]+uy*x)
        for j,x in enumerate(T):
            if (j==k and not last) or (i==0 and j==0 and not ends[0]) or (last and j==k and not ends[1]):continue
            for o in ((-.13,.13) if twin and 0<j<k else (0,)):post(m,*w(x+o),z0,z1-beam_,kind,r,color,lod)
        f=Mesh();f.box(-.1+(.2 if i else 0),L+.1,-.09,.09,z1-beam_+(.004 if i%2 else 0),z1-.01,'wood',color,'u')
        zb=z1-beam_
        if not lod:
            e=r+(.13 if twin else 0)
            for x0,x1 in zip(T,T[1:]):
                x0,x1=x0+e,x1-e;g0=zb
                if frieze=='spindle':
                    f.box(x0,x1,-.03,.03,zb-.34,zb-.29,'wood',color,'');n=max(3,int((x1-x0)/.13))
                    for j in range(1,n):x=x0+(x1-x0)*j/n;f.box(x-.014,x+.014,-.014,.014,zb-.29,zb,'wood',color,'du')
                    g0=zb-.34
                if frieze=='bead':
                    n=max(3,int((x1-x0)/.16))
                    for j in range(n):x=x0+(x1-x0)*(j+.5)/n;f.tube((x,-.1,zb+.08),(x,-.125,zb+.08),.045,n=6,slot='wood',color=color)
                if frieze=='slats':
                    f.box(x0,x1,-.022,.022,zb-.22,zb-.18,'wood',color,'');f.box(x0,x1,-.018,.018,zb-.1,zb-.07,'wood',color,'');g0=zb-.22
                    for j in range(1,5):x=x0+(x1-x0)*j/5;f.box(x-.03,x+.03,-.017,.017,zb-.18,zb,'wood',color,'du')
                if frieze=='arch':
                    c=(x0+x1)/2;n=8;q0=[(c-(x1-x0)/2*math.cos(math.pi*j/n),zb-.5+.44*math.sin(math.pi*j/n)) for j in range(n+1)]
                    for (xa,za),(xb,z_) in zip(q0,q0[1:]):
                        for y in (-.03,.03):D=[(xa,y,za),(xb,y,z_),(xb,y,zb),(xa,y,zb)];f.poly(D if y<0 else D[::-1],'wood',color)
                        f.poly([(xb,-.03,z_),(xa,-.03,za),(xa,.03,za),(xb,.03,z_)],'wood',color)
                if brk and frieze!='arch':
                    for x,d in ((x0,1),(x1,-1)):
                        C=[(0,0),(bs,0),(bs*.9,-bs*.12),(bs*.5,-bs*.28),(bs*.22,-bs*.62),(bs*.12,-bs),(0,-bs)] if brk=='curve' else [(0,0),(bs,0),(0,-bs)] if brk=='fan' else [(0,-bs*.8),(bs*.8,0),(bs,0),(0,-bs)]
                        for y in (-.025,.025):
                            D=[(x+d*p,y,g0-.002+z) for p,z in C]
                            if brk=='knee' :D=[(x+d*p,y,g0-.002+z) for p,z in ((0,-bs),(bs,0),(bs*.8,0),(0,-bs*.8))]
                            ccw=sum(D[n_][0]*D[(n_+1)%len(D)][2]-D[(n_+1)%len(D)][0]*D[n_][2] for n_ in range(len(D)))>0
                            f.poly(D if ccw==(y<0) else D[::-1],'wood',color)
        m.add(f,at=(a[0],a[1],0),yaw=math.atan2(uy,ux))
        if rail and not lod:
            e=r+(.13 if twin else 0)
            for x0,x1 in zip(T,T[1:]):
                cut=[(x0+e,x1-e)]
                for g0,g1 in gaps:cut=[(p,q_) for c0,c1 in cut for p,q_ in ((c0,min(c1,g0-s0)),(max(c0,g1-s0),c1)) if q_-p>.2]
                for c0,c1 in cut:railing_(m,w(c0),w(c1),z0+.04,h,rc,rail)
        s0+=L

def railing_(m,a,b,z,h,color,kind):
    if kind=='square':balustrade(m,a,b,z,h,color,.15);return
    L=math.dist(a,b);f=Mesh()
    if kind=='solid':
        f.box(0,L,-.035,.035,z,z+h-.06,'clapboard',color,'d');f.box(-.0,L,-.07,.07,z+h-.06,z+h,'wood',color,'')
    else:
        f.box(0,L,-.035,.035,z+h-.07,z+h,'wood',color,'');f.box(0,L,-.025,.025,z+.09,z+.15,'wood',color,'')
        if kind=='turned':
            n=max(1,int(L/.2))
            for i in range(1,n):
                x=L*i/n;q0=z+.15;q1=z+h-.07;c=(q0+q1)/2;f.tube((x,0,q0),(x,0,c),.016,.036,5,'wood',color,False);f.tube((x,0,c),(x,0,q1),.036,.016,5,'wood',color,False)
        if kind=='cross':
            n=max(1,round(L/1.1));q0,q1=z+.15,z+h-.07
            for i in range(n):
                x0,x1=L*i/n,L*(i+1)/n
                if i:f.box(x0-.02,x0+.02,-.02,.02,q0,q1,'wood',color,'du')
                for p,r in (((x0,q0),(x1,q1)),((x0,q1),(x1,q0))):f.tube((p[0],0,p[1]),(r[0],0,r[1]),.018,n=4,slot='wood',color=color,caps=False)
    m.add(f,at=(a[0],a[1],0),yaw=math.atan2(b[1]-a[1],b[0]-a[0]))

def lattice(m,P,zg,z1,color=WHITE,dark='#3b3a36',step=.3):
    """Crossed laths under a porch floor along P (outside on the right), with a dark space behind. zg(u,v): ground."""
    for a,b in zip(P,P[1:]):
        L=math.dist(a,b);g0,g1=zg(*a),zg(*b);lo=min(g0,g1)
        if z1-lo<.22:continue
        def fn(f,L_):
            q(f,0,L,lo-.3,z1,.006,dark,'wood');h=z1-lo+.02;n=max(1,int((L+h)/step))
            for i in range(n+1):
                for s in (1,-1):
                    x=i*step-(h if s>0 else 0);p,r=(x,lo-.02),(x+h,z1)
                    if s<0:p,r=(x+h-h,z1),(x+h,lo-.02)
                    t0=max(0,(0-p[0])/h);t1=min(1,(L-p[0])/h)
                    if t1-t0<.05:continue
                    A=(p[0]+h*t0,p[1]+(r[1]-p[1])*t0);B=(p[0]+h*t1,p[1]+(r[1]-p[1])*t1);w=.026;y=.013 if s>0 else .021
                    f.poly([(A[0],-y,A[1]-w),(B[0],-y,B[1]-w),(B[0],-y,B[1]+w),(A[0],-y,A[1]+w)],'wood',color)
            for x0,x1 in ((0,.09),(L-.09,L)):bx(f,x0,x1,0,.03,lo-.3,z1,color,'wood','b')
        face(m,a,b,fn)

def deckfloor(m,p,z,foot,color='#8b8c88',skirt='#6f6d66',slot='wood',edge=None,ceiling=None):
    """Porch floor: boards, a white edge board and a dark space or skirt under it."""
    floor(m,p,z,foot,color,slot,skirt)
    if edge:
        p=box(p[0],p[2],p[1],p[3]) if isinstance(p[0],(int,float)) else Polygon(p);C=list(shp.geometry.polygon.orient(p).exterior.coords)
        for a,b in zip(C,C[1:]):face(m,a,b,lambda f,L:bx(f,0,L,0,.03,z-.2,z+.004,edge,'wood','b'))

# ------------------------------------------------------------ chimneys, bays, small parts
def chim(m,u,v,z0,z1,w=.8,d=.6,lod=0,color='#8a4f3f',kind='corbel',cap=STONE2):
    """Brick chimney. kind: plain, corbel (courses that step out), panel (recessed faces), pierced (an arched opening and a flaring top),
    pots (two clay pots), stack (three flues side by side)."""
    dk=shade(color,.84);B=lambda e,a,b,c=color,s='',sl='brick':m.box(u-w/2-e,u+w/2+e,v-d/2-e,v+d/2+e,a,b,sl,c,s)
    if lod:B(0,z0,z1);return
    if kind=='pierced':
        h=z1-z0;zt=z1-.34;zb=max(z0+.3,zt-1.0);B(0,z0,zb,s='d');B(.05,zb,zb+.09,dk)
        al=w>=d;l,t=(w,d) if al else (d,w);f=Mesh();screen(f,-l/2,l/2,zb+.09,zt,[(0,l*.42,zt-.12-l*.21)],color,t,'brick',8);m.add(f,at=(u,v,0),yaw=0 if al else math.pi/2)
        for i,e in enumerate((.04,.09,.14)):B(e,zt+i*.1,zt+(i+1)*.1,color if i%2 else dk)
        return
    B(0,z0,z1,s='d')
    if kind=='panel':
        for a,b,c0,c1 in ((u-w/2+.12,u+w/2-.12,-1,1),):
            for s in (-1,1):y=v+s*(d/2+.012);P=[(a,y,z0+.35),(b,y,z0+.35),(b,y,z1-.55),(a,y,z1-.55)];m.poly(P if s<0 else P[::-1],'brick',dk)
    if kind!='plain':
        for i,e in enumerate((.035,.075,.11)):B(e,z1-.38+i*.1,z1-.28+i*.1-.004,dk if i==1 else color)
    B(.05,z1+.004,z1+.08,cap,'','concrete');n=max(1,round(max(w,d)/.42)) if kind!='plain' else 0
    for i in range(n):
        t=(i-(n-1)/2)*.4;x,y=(u+t,v) if w>=d else (u,v+t)
        if kind in('pots','stack'):m.tube((x,y,z1+.08),(x,y,z1+.46),.12,.1,8,'brick','#a2644c')
        else:m.box(x-.1,x+.1,y-.1,y+.1,z1+.08,z1+.2,'brick','#9c5a44','d')

def poly_bay(side_,c,w,d,wall,splay=.7):
    """Outline of a three-sided bay on a wall: c its middle along the wall, w its width there, d how far it stands out."""
    s=1 if side_ in 'NE' else -1;P=[(c-w/2,wall-s*.02),(c-w/2+splay,wall+s*d),(c+w/2-splay,wall+s*d),(c+w/2,wall-s*.02)]
    P=P if side_ in 'NS' else [(b,a) for a,b in P];return list(shp.geometry.polygon.orient(Polygon(P)).exterior.coords)[:-1]

def cone(P,eave,rise,over=.3,skip=(),cap=None,**k):
    """Roof over a convex outline: one plane rises from every edge (leave out the ones named in skip, by compass letter)."""
    P=list(shp.geometry.polygon.orient(Polygon(P)).exterior.coords)[:-1];pl=[]
    for a,b in zip(P,P[1:]+P[:1]):
        L=math.dist(a,b)
        if L<.05 or side(a,b) in skip and abs((b[0]-a[0])*(b[1]-a[1]))<.02:continue
        nx,ny=(b[1]-a[1])/L,-(b[0]-a[0])/L;pl.append((-nx*rise,-ny*rise,eave+rise*(nx*a[0]+ny*a[1])))
    if cap is not None:pl.append((0,0,cap))
    return Body(list(Polygon(P).buffer(over,join_style=2).exterior.coords)[:-1],pl,**k)

def bulkhead(f,x,w=1.5,d=1.7,color='#5d6a63',wall='#9a958b',hi=.75):
    """Sloping cellar doors against the back wall, on low concrete cheeks."""
    zg=f.g(x,.8);zt=zg+hi;zl=zg+.22;a,b=x-w/2,x+w/2
    for p,s in ((a,-1),(b,1)):
        P=[(p,0,zg-.6),(p,-d,zg-.6),(p,-d,zl),(p,0,zt)];f.poly(P if s>0 else P[::-1],'concrete',wall)
    f.poly([(a,-d,zg-.6),(b,-d,zg-.6),(b,-d,zl),(a,-d,zl)],'concrete',wall);z_=lambda y:zl+(zt-zl)*(d-y)/d
    f.poly([(a-.04,-d-.05,zl+.004),(b+.04,-d-.05,zl+.004),(b+.04,0,zt+.01),(a-.04,0,zt+.01)],'metal_panel',color)
    for p,r in ((a+.05,x-.03),(x+.03,b-.05)):
        f.poly([(p,-d+.02,z_(d-.02)+.04),(r,-d+.02,z_(d-.02)+.04),(r,-.06,z_(.06)+.04),(p,-.06,z_(.06)+.04)],'metal_panel',shade(color,1.1))
        for y0,y1,e in ((.06,.14,.055),(d-.12,d-.02,.055)):f.poly([(p,-y1,z_(y1)+e),(r,-y1,z_(y1)+e),(r,-y0,z_(y0)+e),(p,-y0,z_(y0)+e)],'metal',shade(color,.9))
    for s in (-1,1):bx(f,x+s*.12-.05,x+s*.12+.05,d*.55,d*.62,z_(d*.55)+.045,z_(d*.55)+.1,IRON,'metal','b')

def woodstair(f,x0,x1,z0,z1,d0=.02,w=1.0,color='#9a8f7d',rail=True,post_=True,land=1.1):
    """One straight wooden flight along the wall from (x0,z0) up to (x1,z1) with a landing beyond x1 (on the side it climbs to)."""
    s=1 if x1>x0 else -1;n=max(3,round((z1-z0)/.19));t=abs(x1-x0)/n;d1=d0+w;h=(z1-z0)/n
    for i in range(n-1):a=x0+s*i*t;bx(f,min(a,a+s*(t+.03)),max(a,a+s*(t+.03)),d0+.05,d1-.05,z0+(i+1)*h-.045,z0+(i+1)*h,color if i%2 else shade(color,.92),'wood','')
    for y in (d0+.05,d1-.05):
        for e,fl in ((-.02,0),(.02,1)):
            P=[(x0,-y-e,z0-.05),(x1,-y-e,z1-.3),(x1,-y-e,z1-.02),(x0,-y-e,z0+.23)];ok=(e<0)==(s<0);f.poly(P if ok else P[::-1],'wood',shade(color,.85))
    a,b=min(x1,x1+s*land),max(x1,x1+s*land);bx(f,a,b,d0,d1,z1-.18,z1,color,'wood','')
    if post_:
        for x in (a+.06,b-.06):bx(f,x-.05,x+.05,d1-.1,d1,f.g(x,d1)-.3,z1-.18,color,'wood','du')
    if not rail:return
    L=[((x0,z0+.2),(x1,z1)),]
    for (xa,za),(xb,zb) in L:
        for e in (.92,.5):f.tube((xa,-d1+.05,za+e),(xb,-d1+.05,zb+e),.03,n=4,slot='wood',color=color,caps=False)
        k=max(2,round(abs(xb-xa)/.5))
        for i in range(k+1):x=xa+(xb-xa)*i/k;z=za+(zb-za)*i/k;f.tube((x,-d1+.05,z),(x,-d1+.05,z+.92),.02,n=4,slot='wood',color=color,caps=False)
    if land<.3:return
    far=b if s>0 else a
    for p,r in (((a,d1-.05),(b,d1-.05)),((far-s*.05,d0+.05),(far-s*.05,d1-.05))):
        for e in (.95,.52,.1):f.tube((p[0],-p[1],z1+e),(r[0],-r[1],z1+e),.028,n=4,slot='wood',color=color,caps=False)
        f.tube((r[0] if p[1]==r[1] and s>0 else p[0],-p[1],z1),(r[0] if p[1]==r[1] and s>0 else p[0],-p[1],z1+1.0),.04,n=4,slot='wood',color=color)

def solar(m,zf,u0,u1,v0,v1,nu,nv,up=.12,color='#1f2a38'):
    """Panels lying on the roof plane zf(u,v)."""
    du,dv=(u1-u0)/nu,(v1-v0)/nv;Z=lambda u,v,e:(u,v,zf(u,v)+e)
    for i in range(nu):
        for j in range(nv):
            a,b,c,d=u0+i*du+.015,u0+(i+1)*du-.015,v0+j*dv+.015,v0+(j+1)*dv-.015
            m.poly([Z(a,c,up),Z(b,c,up),Z(b,d,up),Z(a,d,up)],'glass',color)
            for p,r in (((a,c),(b,c)),((b,c),(b,d)),((b,d),(a,d)),((a,d),(a,c))):m.poly([Z(*p,up-.05),Z(*r,up-.05),Z(*r,up),Z(*p,up)],'metal','#a3a7a8')

class Flat:
    """A piece of wall frame with its own upper edge, to hang bargeboards on a gable that is only part of a wall."""
    def __init__(s,f,top):s.top=top;s.ends=(top[0][0][0],top[-1][1][0]);s.poly=f.poly;s.tube=f.tube;s.box=f.box

def bar(f,a,b,w,d,color,t=.07,slot='wood'):
    """Straight board between two points (x,z), its face d metres out, t thick, seen from both sides."""
    if b[0]<a[0]:a,b=b,a
    l=math.dist(a,b);n=(-(b[1]-a[1])/l*w/2,(b[0]-a[0])/l*w/2);C=[(a[0]-n[0],a[1]-n[1]),(b[0]-n[0],b[1]-n[1]),(b[0]+n[0],b[1]+n[1]),(a[0]+n[0],a[1]+n[1])]
    f.poly([(x,-d,z) for x,z in C],slot,color);f.poly([(x,-d+t,z) for x,z in C[::-1]],slot,color)
    for s,u in zip(C,C[1:]+C[:1]):f.poly([(s[0],-d,s[1]),(s[0],-d+t,s[1]),(u[0],-d+t,u[1]),(u[0],-d,u[1])],slot,shade(color,.92))

def atticlight(m,side_,c,front,z,r,color,roof,glass='#26313a',kind='port',depth=1.2):
    """Small round attic light in a shaped wooden frame that stands on a mansard slope: port (a full circle in a scalloped frame) or eyebrow
    (a half circle under a curved hood). front = coordinate of its face, z = its sill."""
    a,b={'E':((front,c-1),(front,c+1)),'W':((front,c+1),(front,c-1)),'S':((c-1,front),(c+1,front)),'N':((c+1,front),(c-1,front))}[side_]
    def fn(f,L):
        n=16
        if kind=='port':
            cz=z+r+.16;H=[(1+r*math.cos(2*math.pi*i/n),cz+r*math.sin(2*math.pi*i/n)) for i in range(n)]
            h=[(r+.34,0),(r+.34,.16),(r+.2,.26),(r+.24,.42),(r+.16,r*.9+.2),(r+.2,r*1.5+.18),(r*.72,r*2+.2),(r*.3,r*2+.34)]
        else:
            cz=z+.12;H=[(1+r*math.cos(math.pi*i/n),cz+r*math.sin(math.pi*i/n)) for i in range(n+1)]
            h=[(r+.36,0),(r+.36,.14),(r+.2,.2)]+[((r+.2)*math.cos(t),.2+(r+.12)*math.sin(t)) for t in (.35,.7,1.05,1.35)]
        O=[(1+x,z+y) for x,y in h]+[(1-x,z+y) for x,y in h[::-1]]
        for t in shp.constrained_delaunay_triangles(Polygon(O,[H])).geoms:f.poly([(x,0,zz) for x,zz in list(shp.geometry.polygon.orient(t).exterior.coords)[:-1]],'wood',color)
        for p,q_ in zip(O,O[1:]):f.poly([(p[0],0,p[1]),(p[0],depth,p[1]),(q_[0],depth,q_[1]),(q_[0],0,q_[1])],'metal' if p[1]>z+.3 else 'wood',roof if p[1]>z+.3 else color)
        for p,q_ in zip(H,H[1:]+H[:1]):f.poly([(p[0],0,p[1]),(p[0],.08,p[1]),(q_[0],.08,q_[1]),(q_[0],0,q_[1])],'wood',color)
        f.poly([(x,.08,zz) for x,zz in H],'glass',glass)
        bx(f,1-.02,1+.02,-.07,-.05,cz-(r-.02 if kind=='port' else -.01),cz+r-.02,color,'wood','b');bx(f,1-r,1+r,-.07,-.055,cz-.02,cz+.02,color,'wood','b') if kind=='port' else None
    face(m,a,b,fn)

def lancet(f,o,color,dark,rise=.95,w=.09,d=.05,n=7):
    """Crown of a square-headed window: a pointed wooden fan with louvre ribs that spread from the middle of its foot."""
    a,b,z=o['x0']-w,o['x1']+w,o['z1']+.09;c=(a+b)/2;h=(b-a)/2;r=rise/ (h*math.sqrt(3))
    arc=[(b-2*h*math.cos(math.pi/3*i/4),z+2*h*math.sin(math.pi/3*i/4)*r) for i in range(5)];P=arc+[(2*c-x,y) for x,y in arc[-2::-1]]
    f.poly([(x,-d,y) for x,y in P[::-1]],'wood',dark);f.poly([(a,-d,z),(b,-d,z),(b,0,z),(a,0,z)][::-1],'wood',color)
    Q=[(c+(x-c)*1.14,z+(y-z)*1.09) for x,y in P]
    for p,r_,s,t in zip(P,P[1:],Q,Q[1:]):
        f.poly([(p[0],-d-.04,p[1]),(s[0],-d-.04,s[1]),(t[0],-d-.04,t[1]),(r_[0],-d-.04,r_[1])][::-1],'wood',color);f.poly([(s[0],-d-.04,s[1]),(s[0],0,s[1]),(t[0],0,t[1]),(t[0],-d-.04,t[1])][::-1],'wood',color)
    for i in range(n):
        t=math.pi*(i+1)/(n+1);dx,dz=math.cos(t),math.sin(t);L=0.
        S=Polygon(P)
        while L<3 and S.contains(shp.Point(c+dx*(L+.05),z+.001+dz*(L+.05))):L+=.05
        if L>.15:f.poly([(c+dx*.1+dz*.018,-d-.02,z+dz*.1-dx*.018),(c+dx*L+dz*.036,-d-.02,z+dz*L-dx*.036),(c+dx*L-dz*.036,-d-.02,z+dz*L+dx*.036),(c+dx*.1-dz*.018,-d-.02,z+dz*.1+dx*.018)],'wood',color)
    bx(f,a-.06,b+.06,0,d+.09,o['z1']+.0,z,color,'wood','b')

def oriel(m,side_,c,w,d,wall,z0,z1,slot,color,trim,win,lod=0,splay=.7,roof='#5e6468',foot=.45,bars_=(1,1)):
    """Bay window that hangs on an upper storey: three faces, each with one window (win = (z0,z1)), a hipped lid and a tapered foot."""
    P=list(poly_bay(side_,c,w,d,wall,splay));P=P if Polygon(P).exterior.is_ccw else P[::-1]
    dist=lambda p:abs((p[1] if side_ in 'NS' else p[0])-wall)<.03
    k=next(i for i in range(len(P)) if dist(P[i]) and not dist(P[(i+1)%len(P)]));Q=[P[(k+i)%len(P)] for i in range(len(P))]
    in_=lambda p,t:((p[0]-(c if side_ in 'NS' else wall))*t+(c if side_ in 'NS' else wall),(p[1]-(wall if side_ in 'NS' else c))*t+(wall if side_ in 'NS' else c))
    out=1 if side_ in 'NE' else -1;ov=lambda p,e:(p[0]+(0 if side_ in 'NS' else out*e if not dist(p) else 0),p[1]+(out*e if side_ in 'NS' and not dist(p) else 0))
    for a,b in zip(Q,Q[1:]):
        if dist(a) and dist(b):continue
        def fn(f,L):
            x,wd=L/2,min(L-.36,1.25);o=(x-wd/2,x+wd/2,*win)
            for s in ((0,o[0],z0,z1),(o[1],L,z0,z1),(o[0],o[1],z0,o[2]),(o[0],o[1],o[3],z1)):f.poly([(s[0],0,s[2]),(s[1],0,s[2]),(s[1],0,s[3]),(s[0],0,s[3])],slot,color)
            f.poly([(o[0],.07,o[2]),(o[1],.07,o[2]),(o[1],.07,o[3]),(o[0],.07,o[3])],'glass','#26313a')
            for s in (((o[0],o[2]),(o[1],o[2])),((o[1],o[2]),(o[1],o[3])),((o[1],o[3]),(o[0],o[3])),((o[0],o[3]),(o[0],o[2]))):(p,q_),(r,t)=s;f.poly([(p,0,q_),(p,.07,q_),(r,.07,t),(r,0,t)],'wood',trim)
            if lod:return
            n=bars_[0] if L>1.3 else max(1,bars_[0]-1)
            for i in range(n):y=o[0]+(o[1]-o[0])*(i+1)/(n+1);bx(f,y-.018,y+.018,-.068,-.03,o[2],o[3],trim,'wood','bdu')
            bx(f,o[0],o[1],-.068,-.025,(win[0]+win[1])/2-.025,(win[0]+win[1])/2+.025,trim,'wood','blr')
            for s in ((o[0]-.09,o[0]),(o[1],o[1]+.09)):bx(f,*s,0,.03,o[2],o[3],trim,'wood','bdu')
            bx(f,o[0]-.09,o[1]+.09,0,.035,o[3],o[3]+.1,trim,'wood','b');bx(f,o[0]-.12,o[1]+.12,0,.06,o[2]-.08,o[2]-.004,trim,'wood','b')
            bx(f,0.012,L-.012,0,.05,z0,z0+.16,trim,'wood','bd');bx(f,.012,L-.012,0,.05,z1-.2,z1,trim,'wood','bu')
        face(m,a,b,fn)
    T=[ov(p,.16) for p in Q];top=[in_(p,.35) for p in Q];ft=[in_(p,.55) for p in Q]
    for i in range(len(Q)-1):
        a,b=T[i],T[i+1]
        if dist(Q[i]) and dist(Q[i+1]):continue
        m.poly([(*a,z1+.08),(*b,z1+.08),(*top[i+1],z1+.55),(*top[i],z1+.55)],'roof_slate',roof);m.poly([(*a,z1),(*b,z1),(*b,z1+.08),(*a,z1+.08)],'wood',trim)
        m.poly([(*ft[i],z0-foot),(*ft[i+1],z0-foot),(*Q[i+1],z0),(*Q[i],z0)],'wood',trim)
    m.poly([(*p,z1+.55) for p in top],'roof_slate',roof);m.poly([(*p,z1) for p in T[::-1]],'wood',trim);m.poly([(*p,z0-foot) for p in ft[::-1]],'wood',trim)

def returns(f,color,h=.42,d=.34,w=.62,z=None,roof='#57554f'):
    """Greek Revival gable: the eaves turn the corner for a short way (box, moulding and a small sloping lid) at both feet of the gable."""
    a,b=f.ends
    for x0,s in ((a,1),(b,-1)):
        zz=(at(f.top,x0+s*.02,s>0) if z is None else z)-.16;x0+=s*.025;p,q_=sorted((x0,x0+s*w));bx(f,p,q_,0,d,zz-h,zz-.06,color,'wood','');p2,q2=sorted((x0-s*.012,x0+s*(w+.07)));bx(f,p2,q2,0,d+.07,zz-.058,zz,color,'wood','')
        f.poly([(p2,-d-.07,zz+.002),(q2,-d-.07,zz+.002),(q2,0,zz+.2),(p2,0,zz+.2)],'metal',roof)
        e=x0+s*(w+.07);T=[(e,-d-.07,zz+.002),(e,0,zz+.002),(e,0,zz+.2)];f.poly(T if s>0 else T[::-1],'metal',roof)
