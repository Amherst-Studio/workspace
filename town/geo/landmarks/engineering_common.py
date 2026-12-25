"""Shared parts for landmarks/engineering_*.py (Conte, Marcus, Marston, Engineering Lab II).
Each building is drawn in its own plan frame (u,v), then turned by the plan angle. Wall frame: x along the wall,
-y outward, z up. Ground z=0, walls carried down to -1.2."""
import math
from mesh import Mesh

GLASS='#2c3c45';GLASS_B='#3b515c';GLASS_C='#51626a';BLIND='#8b9290';ALU='#a9aeb0';DARK='#3c3f41';METAL='#80858a'
MEMB='#6b6a66';IRON='#2e3032';CONC='#a9a49a';CONC2='#98938a'

def uv(ring,a):
    c,s=math.cos(math.radians(a)),math.sin(math.radians(a))
    return [(x*c+y*s,-x*s+y*c) for x,y in ring]

def turned(draw,angle):
    """Wrap draw(f,b,lod) in plan coordinates into build() in record coordinates."""
    def build(b,lod,m,pieces):
        f=Mesh();draw(f,b,lod);m.add(f,yaw=math.radians(angle))
    return build

def face(m,p0,p1,fn):
    f=Mesh();L=math.dist(p0,p1);fn(f,L)
    m.add(f,at=(p0[0],p0[1],0),yaw=math.atan2(p1[1]-p0[1],p1[0]-p0[0]))

def q(f,x0,x1,z0,z1,d,color,slot='brick'):
    """Quad facing out, d metres outward of the wall plane (negative = recessed)."""
    if x1-x0>.002 and z1-z0>.002:f.poly([(x0,-d,z0),(x1,-d,z0),(x1,-d,z1),(x0,-d,z1)],slot,color)

def bx(f,x0,x1,d0,d1,z0,z1,color,slot='concrete',skip='b'):
    f.box(x0,x1,-d1,-d0,z0,z1,slot,color,skip)

def W(x,w,z0,z1,**k):
    """Opening centred at x. k: d depth, nv/nh mullions, glass, frame, sill, head (colours), arch, door, reveal."""
    return dict(x0=x-w/2,x1=x+w/2,z0=z0,z1=z1,**k)

def bays(L,n,margin=0):
    w=(L-2*margin)/n
    return [margin+w*(i+.5) for i in range(n)]

def arc(o,n=8,grow=0):
    cx=(o['x0']+o['x1'])/2;r=(o['x1']-o['x0'])/2;zs=o['z1']-r
    return [(cx+(r+grow)*math.cos(math.pi-math.pi*i/n),zs+(r+grow)*math.sin(math.pi-math.pi*i/n)) for i in range(n+1)]

def tone(x,z):
    """A steady choice of glass tone so windows differ (blinds up or down)."""
    return (GLASS,GLASS,GLASS_B,GLASS,GLASS_B,GLASS_C)[int(abs(x*7.3+z*3.1))%6]

def wall(f,L,z0,z1,color,ops=(),lod=0,slot='brick',base=None):
    """Wall with real holes for the openings. base: (height, colour, slot) for a different material below."""
    ops=[o for o in ops if o['x0']>-.01 and o['x1']<L+.01 and o['z0']<z1 and o['z1']>z0]
    if base and base[0]>z0:
        h=base[0]
        wall(f,L,z0,min(h,z1),base[1],[o for o in ops if o['z1']<=h+.001],lod,base[2])
        if z1>h:wall(f,L,h,z1,color,[o for o in ops if o['z0']>=h-.001],lod,slot)
        return
    if lod:
        q(f,0,L,z0,z1,0,color,slot);rows={}
        for o in ops:
            if o['x1']-o['x0']<.5:continue
            rows.setdefault((round(o['z0'],1),round(o['z1'],1),bool(o.get('door'))),[]).append(o)
        for (a,b,door),R in rows.items():
            R.sort(key=lambda o:o['x0']);run=[R[0]['x0'],R[0]['x1']]
            for o in R[1:]+[None]:
                if o and o['x0']-run[1]<.6:run[1]=o['x1']
                else:
                    q(f,run[0],run[1],a,b,.03,'#46565e' if not door else '#38454b','glass')
                    if o:run=[o['x0'],o['x1']]
        return
    cuts=sorted({0,L,*[o['x0'] for o in ops],*[o['x1'] for o in ops]});runs=[]
    for a,b in zip(cuts,cuts[1:]):
        if b-a<.002:continue
        z=z0;segs=[]
        for o in sorted((o for o in ops if o['x0']<a+.001 and o['x1']>b-.001),key=lambda o:o['z0']):
            if o['z0']>z+.002:segs.append((z,o['z0']))
            z=max(z,o['z1'])
        if z1>z+.002:segs.append((z,z1))
        if runs and runs[-1][2]==segs:runs[-1][1]=b
        else:runs.append([a,b,segs])
    for a,b,segs in runs:
        for s0,s1 in segs:q(f,a,b,s0,s1,0,color,slot)
    for o in ops:opening(f,o,color,slot)

def opening(f,o,wallcol,slot):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];dp=o.get('d',.22);fr=o.get('frame',ALU);door=o.get('door')
    rv=o.get('reveal',wallcol);rs=slot;cx=(x0+x1)/2;arch=o.get('arch');zs=z1-(x1-x0)/2 if arch else z1
    if arch:
        A=arc(o);h=len(A)//2
        f.poly([(x0,0,z1)]+[(x,0,z) for x,z in A[:h+1]],slot,wallcol)
        f.poly([(x1,0,z1),(x1,0,zs)]+[(x,0,z) for x,z in reversed(A[h:-1])],slot,wallcol)
        for (ax,az),(b_,bz) in zip(A,A[1:]):f.poly([(ax,dp,az),(b_,dp,bz),(b_,0,bz),(ax,0,az)],rs,rv)
        G=arc(o,8,.3)
        for (a,b,c,d) in zip(A,A[1:],G[1:],G):
            f.poly([(d[0],-.03,d[1]),(a[0],-.03,a[1]),(b[0],-.03,b[1]),(c[0],-.03,c[1])],'brick','#8a4535')
        bx(f,cx-.17,cx+.17,0,.09,z1-.06,z1+.4,o['arch'],'stone')
    else:f.poly([(x0,dp,z1),(x1,dp,z1),(x1,0,z1),(x0,0,z1)],rs,rv)
    f.poly([(x0,0,z0),(x1,0,z0),(x1,dp,z0),(x0,dp,z0)],'concrete',o.get('sill') or CONC)
    f.poly([(x0,dp,z0),(x0,dp,zs),(x0,0,zs),(x0,0,z0)],rs,rv)
    f.poly([(x1,0,z0),(x1,0,zs),(x1,dp,zs),(x1,dp,z0)],rs,rv)
    back=[(x0,dp,z0),(x1,dp,z0),(x1,dp,zs)]+([(x,dp,z) for x,z in reversed(arc(o))][1:-1] if arch else [])+[(x0,dp,zs)]
    f.poly(back,'glass',o.get('glass') or tone(x0,z0))
    d=-dp+.035;t=.07
    q(f,x0,x0+t,z0,zs,d,fr,'metal');q(f,x1-t,x1,z0,zs,d,fr,'metal')
    q(f,x0+t,x1-t,z0,z0+t,d,fr,'metal');q(f,x0+t,x1-t,zs-t,zs,d,fr,'metal')
    nv=o.get('nv',1);nh=o.get('nh',0)
    for i in range(1,nv+1):
        x=x0+(x1-x0)*i/(nv+1);q(f,x-.03,x+.03,z0+t,zs-t,d,fr,'metal')
    for i,z in enumerate([z0+(zs-z0)*(i+1)/(nh+1) for i in range(nh)] if isinstance(nh,int) else [z0+(zs-z0)*p for p in nh]):
        q(f,x0+t,x1-t,z-.03,z+.03,d+.008,fr,'metal')
    if door:
        for i in range(nv+1):                                    # kick plates and pull bars per leaf
            a=x0+(x1-x0)*i/(nv+1);b=x0+(x1-x0)*(i+1)/(nv+1)
            q(f,a+.08,b-.08,z0+t,z0+.32,d+.012,DARK,'metal')
            h=b-.2 if i%2==0 else a+.16
            bx(f,h,h+.04,d+.02,d+.09,z0+.9,z0+1.35,'#cfd2d2','metal')
    if o.get('sill'):bx(f,x0-.09,x1+.09,0,.09,z0-.13,z0,o['sill'],'stone')
    if o.get('head'):bx(f,x0-.11,x1+.11,0,.045,z1,z1+.24,o['head'],'stone')

def offset(ring,d):
    n=len(ring);out=[]
    def nrm(a,b):
        x,y=b[0]-a[0],b[1]-a[1];l=math.hypot(x,y) or 1;return (y/l,-x/l)
    for i,p in enumerate(ring):
        a=nrm(ring[i-1],p);b=nrm(p,ring[(i+1)%n]);k=max(.35,1+a[0]*b[0]+a[1]*b[1])
        out.append((p[0]+(a[0]+b[0])*d/k,p[1]+(a[1]+b[1])*d/k))
    return out

def band(m,ring,z0,z1,proj,color,slot='stone',skip=()):
    """Course standing proj proud of the outline."""
    O=offset(ring,proj);n=len(ring)
    for i in range(n):
        if i in skip:continue
        j=(i+1)%n;a,b,c,d=O[i],O[j],ring[j],ring[i]
        m.poly([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],slot,color)
        m.poly([(*a,z1),(*b,z1),(*c,z1),(*d,z1)],slot,color)
        m.poly([(*d,z0),(*c,z0),(*b,z0),(*a,z0)],slot,color)
        if (i-1)%n in skip:m.poly([(*d,z0),(*a,z0),(*a,z1),(*d,z1)],slot,color)
        if j in skip:m.poly([(*b,z0),(*c,z0),(*c,z1),(*b,z1)],slot,color)

def deck(m,ring,z,top,lod=0,cope=CONC,inner=CONC2,skip=()):
    """Roof deck at z inside a parapet: the wall itself runs up to top."""
    if lod:m.poly([(x,y,top-.1) for x,y in ring],'roof_membrane',MEMB);return
    I=offset(ring,-.35);n=len(ring)
    m.poly([(x,y,z) for x,y in ring],'roof_membrane',MEMB)
    for i in range(n):
        j=(i+1)%n
        m.poly([(*I[j],z),(*I[i],z),(*I[i],top),(*I[j],top)],'concrete',inner)
        m.poly([(*ring[i],top),(*ring[j],top),(*I[j],top),(*I[i],top)],'stone',cope)
    band(m,ring,top-.2,top+.012,.09,cope,skip=skip)

def walls(m,ring,z0,z1,color,opsfn=None,lod=0,skip=(),low=None,slot='brick',base=None):
    n=len(ring)
    for i in range(n):
        if i in skip:continue
        def fn(f,L,i=i):
            a=(low or {}).get(i,z0)
            wall(f,L,a,z1,color,opsfn(i,L) if opsfn else (),lod,slot,base if base and base[0]>a else None)
        face(m,ring[i],ring[(i+1)%n],fn)

def louvre(f,x0,x1,z0,z1,color=METAL,step=.3):
    q(f,x0,x1,z0,z1,.012,'#45494b','metal')
    z=z0+.06
    while z<z1-.12:
        f.poly([(x0+.05,-.1,z),(x1-.05,-.1,z),(x1-.05,-.03,z+.12),(x0+.05,-.03,z+.12)],'metal',color);z+=step

def unit(m,x,y,z,w,d,h,lod=0,color='#989c9b'):
    """Rooftop air handler on rails, with fan drums."""
    m.box(x-w/2,x+w/2,y-d/2,y+d/2,z+.25,z+h,'metal_panel',color,'d')
    if lod:return
    for s in (-.35,.35):m.box(x+s*w-.1,x+s*w+.1,y-d/2+.1,y+d/2-.1,z-.02,z+.25,'metal',DARK,'du')
    for s in ((-.22,.22) if w>3 else (0,)):m.tube((x+s*w,y,z+h),(x+s*w,y,z+h+.28),min(w/2.4,d)*.3,n=10,slot='metal',color=METAL)
    for k in range(int(w)):
        m.box(x-w/2+.35+k,x-w/2+.95+k,y-d/2-.02,y-d/2,z+.45,z+h-.25,'metal','#6a6e70','bdu')

def stack(m,x,y,z0,z1,r=.35,lod=0,color='#b4b8b8'):
    m.tube((x,y,z0),(x,y,z1),r,n=4 if lod else 10,slot='metal',color=color,caps=not lod)
    if lod:return
    m.tube((x,y,z1-.55),(x,y,z1-.4),r*1.18,n=10,slot='metal',color=DARK)
    m.tube((x,y,z0),(x,y,z0+.4),r*1.35,r*1.05,n=10,slot='metal',color=DARK,caps=False)

def rail(f,pts,h=1.0,color=IRON,post=1.6):
    """Hand rail along 3D points (the walking surface)."""
    for a,b in zip(pts,pts[1:]):
        L=math.dist(a,b);n=max(1,int(L/post)+1)
        f.tube((a[0],a[1],a[2]+h),(b[0],b[1],b[2]+h),.03,n=5,slot='metal',color=color,caps=False)
        f.tube((a[0],a[1],a[2]+h*.55),(b[0],b[1],b[2]+h*.55),.018,n=4,slot='metal',color=color,caps=False)
        for i in range(n+1):
            p=[a[k]+(b[k]-a[k])*i/n for k in range(3)]
            f.tube((p[0],p[1],p[2]-.1),(p[0],p[1],p[2]+h),.025,n=4,slot='metal',color=color,caps=False)

def steps(f,x0,x1,top,d0=0,tread=.32,rails=True,color='#b5afa2'):
    """Flight coming down from height top at distance d0 out from the wall."""
    n=max(1,round(top/.17));h=top/n
    for i in range(n):
        bx(f,x0,x1,d0+i*tread,d0+(i+1)*tread,-.4,top-i*h-(0 if i else .002),color,'concrete','bd')
    if rails and top>.4:
        for x in (x0+.1,x1-.1):rail(f,[(x,-d0-.1,top),(x,-d0-n*tread+.15,h)],.95)

def lamp(f,x,z,d=0):
    bx(f,x-.12,x+.12,d,d+.2,z,z+.34,'#e8dcae','lit_glass')
    bx(f,x-.15,x+.15,d,d+.23,z+.34,z+.42,IRON,'metal')

def downpipe(f,x,z1,color='#565a5c'):
    f.tube((x,-.11,.05),(x,-.11,z1),.065,n=6,slot='metal',color=color,caps=False)
    bx(f,x-.17,x+.17,0,.25,z1-.02,z1+.28,color,'metal')

def meterbank(f,x,z=0):
    """Electrical cabinet, conduit and a wall pack light."""
    bx(f,x-.7,x+.7,0,.35,z+.05,z+1.6,'#70756f','metal')
    bx(f,x-.02,x+.02,.35,.37,z+.15,z+1.5,DARK,'metal')
    for dx in (-.45,0,.45):f.tube((x+dx,-.12,z+1.6),(x+dx,-.12,z+3.2),.04,n=5,slot='metal',color=METAL,caps=False)
    bx(f,x-.62,x+.62,0,.2,z+3.15,z+3.45,'#70756f','metal')
    lamp(f,x+1.1,z+2.7)

def bollard(f,x,d):
    f.tube((x,-d,-.2),(x,-d,.95),.1,n=8,slot='metal',color='#c9a227')
