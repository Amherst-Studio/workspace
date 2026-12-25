"""Shared parts for the old_campus_*.py red-brick buildings (Goodell, Curry Hicks, Boyden, Goessmann).
Everything is drawn in a building frame (u,v), turned by the plan angle at the end. Wall frame: x along the wall,
-y outward, z up."""
import math
from mesh import Mesh

STONE='#cbc4b2';STONE2='#bdb6a5';SLATE='#4c5258';SLATE2='#596066';MEMB='#6a6864';GLASS='#2b3940';GLASS2='#394a52'
FRAME='#d8d4c8';DARK='#3b3d3e';DOOR='#4a3429';METAL='#787c7e';COPPER='#5f8477';IRON='#2f3132'

def uv(ring,a):
    c,s=math.cos(math.radians(a)),math.sin(math.radians(a))
    return [(x*c+y*s,-x*s+y*c) for x,y in ring]

def turned(draw):
    """Wrap a draw(f,b,lod,pieces) in building coordinates into a build() in record coordinates. draw.angle = degrees."""
    def build(b,lod,m,pieces):
        f=Mesh();q=[];draw(f,b,lod,q);a=math.radians(draw.angle);m.add(f,yaw=a);c,s=math.cos(a),math.sin(a)
        for k,x,y,z,yaw,sx,sz in q:pieces.append((k,x*c-y*s,x*s+y*c,z,yaw+a,sx,sz))
    return build

def face(m,p0,p1,fn):
    f=Mesh();L=math.dist(p0,p1);fn(f,L)
    m.add(f,at=(p0[0],p0[1],0),yaw=math.atan2(p1[1]-p0[1],p1[0]-p0[0]))
def q(f,x0,x1,z0,z1,d,color,slot='brick'):
    """Quad facing out, d metres outward of the wall plane (negative = recessed)."""
    if x1-x0>.002 and z1-z0>.002:f.poly([(x0,-d,z0),(x1,-d,z0),(x1,-d,z1),(x0,-d,z1)],slot,color)
def bx(f,x0,x1,d0,d1,z0,z1,color,slot='stone',skip='b'):
    f.box(x0,x1,-d1,-d0,z0,z1,slot,color,skip)

# ------------------------------------------------------------ openings
def W(x,w,z0,z1,**k):
    """Opening centred at x. k: arch, door, bars=(vertical,horizontal), sill, head ('flat'|'key'|None), depth, frame, glass."""
    return dict(x0=x-w/2,x1=x+w/2,z0=z0,z1=z1,**k)

def bays(L,n,margin=0):
    """Centres of n equal bays."""
    w=(L-2*margin)/n
    return [margin+w*(i+.5) for i in range(n)]

def arc(o,n=8,grow=0):
    cx=(o['x0']+o['x1'])/2;r=(o['x1']-o['x0'])/2;zs=o['z1']-r
    return [(cx+(r+grow)*math.cos(math.pi-math.pi*i/n),zs+(r+grow)*math.sin(math.pi-math.pi*i/n)) for i in range(n+1)]

def wall(f,L,z0,z1,color,ops=(),lod=0,slot='brick'):
    """Wall of length L from z0 to z1 with real holes for the openings, then the windows and doors in them."""
    ops=[o for o in ops if o['z0']<z1 and o['x0']>-.01 and o['x1']<L+.01]
    if lod:
        q(f,0,L,z0,z1,0,color,slot)
        for o in ops:
            if o['z1']-o['z0']<1.3 or o['x1']-o['x0']<.6:continue
            q(f,o['x0'],o['x1'],o['z0'],o['z1'],.03,DOOR if o.get('door') else o.get('glass',GLASS),'glass')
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
        for s0,s1 in segs:
            if s0<.55 and slot=='brick':
                q(f,a,b,s0,min(s1,.55),0,shade(color,.82),slot);s0=.55
            q(f,a,b,s0,s1,0,color,slot)
    for o in ops:opening(f,o,color,slot)

def opening(f,o,wallcol,slot):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];door=o.get('door');dp=o.get('depth',.38 if door else .22)
    fr=o.get('frame',FRAME);gl=o.get('glass',GLASS);arch=o.get('arch');cx=(x0+x1)/2;r=(x1-x0)/2;zs=z1-r if arch else z1
    reveal=STONE2 if door else '#8a5244' if slot=='brick' else STONE2
    if arch:
        A=arc(o);h=len(A)//2
        f.poly([(x0,0,z1)]+[(x,0,z) for x,z in A[:h+1]],slot,wallcol)                 # spandrels
        f.poly([(x1,0,z1),(x1,0,zs)]+[(x,0,z) for x,z in reversed(A[h:-1])],slot,wallcol)
        for (ax,az),(bx_,bz) in zip(A,A[1:]):
            f.poly([(ax,dp,az),(bx_,dp,bz),(bx_,0,bz),(ax,0,az)],slot,reveal)
        G=arc(o,8,.34)
        for (a,b,c,d) in zip(A,A[1:],G[1:],G):                                       # archivolt
            f.poly([(d[0],-.035,d[1]),(a[0],-.035,a[1]),(b[0],-.035,b[1]),(c[0],-.035,c[1])],'stone' if o.get('stonearch') else 'brick',STONE if o.get('stonearch') else '#7f4033')
        bx(f,cx-.16,cx+.16,0,.1,z1-.02,z1+.46,STONE)                                 # keystone
    else:
        f.poly([(x0,dp,z1),(x1,dp,z1),(x1,0,z1),(x0,0,z1)],slot,reveal)
    f.poly([(x0,0,z0),(x1,0,z0),(x1,dp,z0),(x0,dp,z0)],'stone',STONE2)
    f.poly([(x0,dp,z0),(x0,dp,zs),(x0,0,zs),(x0,0,z0)],slot,reveal)
    f.poly([(x1,0,z0),(x1,0,zs),(x1,dp,zs),(x1,dp,z0)],slot,reveal)
    back=[(x0,dp,z0),(x1,dp,z0),(x1,dp,zs)]+([(x,dp,z) for x,z in reversed(arc(o))][1:-1] if arch else [])+[(x0,dp,zs)]
    f.poly(back,'glass',gl)
    d=-dp+.03
    if door:
        leaf=o.get('leaf',DOOR);n=max(1,round((x1-x0)/1.1));w=(x1-x0)/n;zt=min(zs,z0+2.3)
        for i in range(n):
            a,b=x0+i*w+.06,x0+(i+1)*w-.06
            q(f,a,a+.14,z0,zt,d,leaf,'wood');q(f,b-.14,b,z0,zt,d,leaf,'wood')
            q(f,a+.14,b-.14,z0,z0+.85,d,leaf,'wood');q(f,a+.14,b-.14,zt-.18,zt,d,leaf,'wood')
            h=(b-.2) if i%2==0 else (a+.16)
            bx(f,h,h+.04,-dp+.03,-dp+.09,z0+.95,z0+1.25,'#b09a5e','metal')
        q(f,x0,x1,zt,zt+.14,d,fr,'wood')
        for i in range(1,n*2):q(f,x0+i*w/2-.03,x0+i*w/2+.03,zt+.14,zs,d,fr,'wood')
        return
    nv,nh=o.get('bars',(1,2));t=.05
    q(f,x0,x0+.09,z0,zs,d,fr,'wood');q(f,x1-.09,x1,z0,zs,d,fr,'wood')
    for i in range(1,nv+1):
        x=x0+(x1-x0)*i/(nv+1);q(f,x-t/2,x+t/2,z0,zs,d,fr,'wood')
    q(f,x0+.09,x1-.09,z0,z0+.1,d+.008,fr,'wood');q(f,x0+.09,x1-.09,zs-.09,zs,d+.008,fr,'wood')
    for i in range(1,nh+1):
        z=z0+(zs-z0)*i/(nh+1);q(f,x0+.09,x1-.09,z-t/2,z+t/2,d+.008,fr,'wood')
    if arch:
        for k in (2,4,6):
            ax,az=arc(o)[k];ux,uz=ax-cx,az-zs;n=math.hypot(ux,uz);px,pz=-uz/n*.025,ux/n*.025
            f.poly([(cx-px,-d-.02,zs-pz),(cx+px,-d-.02,zs+pz),(ax+px,-d-.02,az+pz),(ax-px,-d-.02,az-pz)][::-1],'wood',fr)
    if o.get('sill',True):
        bx(f,x0-.1,x1+.1,0,.1,z0-.14,z0,STONE)
        if slot=='brick' and z0>.9:q(f,x0-.06,x1+.06,z0-.55,z0-.14,.006,shade(wallcol,.87),slot)
    head=o.get('head','flat')
    if head and not arch:
        if head=='key':
            f.poly([(x0-.04,-.012,z1),(x1+.04,-.012,z1),(x1+.22,-.012,z1+.34),(x0-.22,-.012,z1+.34)],'brick','#7f4033')
            bx(f,cx-.13,cx+.13,0,.07,z1-.02,z1+.42,STONE)
        else:bx(f,x0-.12,x1+.12,0,.05,z1,z1+.24,STONE)

# ------------------------------------------------------------ whole-outline parts
def offset(ring,d):
    """Mitred offset of a counter-clockwise ring, outward when d>0."""
    n=len(ring);out=[]
    def nrm(a,b):
        x,y=b[0]-a[0],b[1]-a[1];l=math.hypot(x,y) or 1;return (y/l,-x/l)
    for i,p in enumerate(ring):
        a=nrm(ring[i-1],p);b=nrm(p,ring[(i+1)%n]);k=max(.3,1+a[0]*b[0]+a[1]*b[1])
        out.append((p[0]+(a[0]+b[0])*d/k,p[1]+(a[1]+b[1])*d/k))
    return out
def shade(h,k):
    return '#'+''.join(f'{min(255,int(int(h[i:i+2],16)*k)):02x}' for i in (1,3,5))

def cornice(m,ring,z0,z1,proj,color=STONE,slot='stone',skip=(),ops=None):
    """Band standing proj proud of the outline, running round it. ops(i,L): the wall's openings; the band stops at them."""
    O=offset(ring,proj);n=len(ring)
    for i in range(n):
        if i in skip:continue
        j=(i+1)%n;p,q_=ring[i],ring[j];L=math.dist(p,q_)
        if L<.01:continue
        gaps=[]
        for o in (ops(i,L) if ops else ()):
            if o['z0']<z1-.02 and o['z1']>z0+.02:
                e=.4 if o.get('arch') else .03;gaps.append((o['x0']-e,o['x1']+e))
        spans=[];t=0
        for g0,g1 in sorted(gaps):
            if g0>t:spans.append((t,g0))
            t=max(t,g1)
        if t<L:spans.append((t,L))
        ux,uy=(q_[0]-p[0])/L,(q_[1]-p[1])/L
        for s0,s1 in spans:
            d=(p[0]+ux*s0,p[1]+uy*s0);c=(p[0]+ux*s1,p[1]+uy*s1)
            a=O[i] if s0<=0 else (d[0]+uy*proj,d[1]-ux*proj);b=O[j] if s1>=L else (c[0]+uy*proj,c[1]-ux*proj)
            m.poly([(*a,z0),(*b,z0),(*b,z1),(*a,z1)],slot,color)
            m.poly([(*a,z1),(*b,z1),(*c,z1),(*d,z1)],slot,color)
            m.poly([(*d,z0),(*c,z0),(*b,z0),(*a,z0)],slot,color)
            if s0>0:m.poly([(*d,z0),(*a,z0),(*a,z1),(*d,z1)],slot,color)
            if s1<L:m.poly([(*b,z0),(*c,z0),(*c,z1),(*b,z1)],slot,color)
def flat_roof(m,ring,z,top,color=MEMB,lod=0,cope=STONE,skip=()):
    """Roof deck at z inside a parapet whose outer face is the wall up to top."""
    I=offset(ring,-.35);n=len(ring)
    if lod:m.poly([(x,y,top-.15) for x,y in ring],'roof_membrane',color);return
    m.poly([(x,y,z) for x,y in I],'roof_membrane',color)
    for i in range(n):
        j=(i+1)%n
        if i in skip:continue
        m.poly([(*I[j],z),(*I[i],z),(*I[i],top),(*I[j],top)],'brick','#8a4c3d')
        m.poly([(*ring[i],top),(*ring[j],top),(*I[j],top),(*I[i],top)],'stone',cope)
    cornice(m,ring,top-.22,top,.12,cope,skip=skip)

def walls(m,ring,z0,z1,color,opsfn=None,lod=0,skip=(),low=None,slot='brick'):
    """One wall a ring edge. opsfn(i,L) -> openings. low: {edge: z0} for edges that start higher (over a lower roof)."""
    n=len(ring)
    for i in range(n):
        if i in skip:continue
        a,b=ring[i],ring[(i+1)%n]
        def fn(f,L,i=i):wall(f,L,(low or {}).get(i,z0),z1,color,opsfn(i,L) if opsfn else (),lod,slot)
        face(m,a,b,fn)

def pitched(m,u0,u1,v0,v1,eave,pitch,axis='u',hip=False,over=.45,color=SLATE,gable=None,lod=0,ends=(True,True)):
    """Gable or hip roof on a rectangle; ridge runs along axis. Returns ridge height.
    gable: colour of the brick triangles; ends: which gable ends (low, high) get one."""
    if axis=='v':   # draw along u then turn a quarter turn
        f=Mesh();z=pitched(f,v0,v1,-u1,-u0,eave,pitch,'u',hip,over,color,gable,lod,ends)
        m.add(f,yaw=math.pi/2);return z
    hw=(v1-v0)/2;cv=(v0+v1)/2;t=math.tan(math.radians(pitch));ridge=eave+hw*t;ze=eave-over*t
    a,b,c,d=u0-over,u1+over,v0-over,v1+over
    if hip:
        h=min(hw,(u1-u0)/2);r0,r1=u0+h,u1-h
        if r1-r0<.05:
            r0=r1=(u0+u1)/2;ap=(r0,cv,ridge)
            for p in ([(a,c),(b,c)],[(b,c),(b,d)],[(b,d),(a,d)],[(a,d),(a,c)]):m.poly([(*p[0],ze),(*p[1],ze),ap],'roof_slate',color)
        else:
            m.poly([(a,c,ze),(b,c,ze),(r1,cv,ridge),(r0,cv,ridge)],'roof_slate',color)
            m.poly([(b,d,ze),(a,d,ze),(r0,cv,ridge),(r1,cv,ridge)],'roof_slate',color)
            m.poly([(b,c,ze),(b,d,ze),(r1,cv,ridge)],'roof_slate',color)
            m.poly([(a,d,ze),(a,c,ze),(r0,cv,ridge)],'roof_slate',color)
    else:
        m.poly([(a,c,ze),(b,c,ze),(b,cv,ridge),(a,cv,ridge)],'roof_slate',color)
        m.poly([(b,d,ze),(a,d,ze),(a,cv,ridge),(b,cv,ridge)],'roof_slate',color)
        if not lod:   # soffits of the rakes and eaves
            m.poly([(a,cv,ridge-.12),(b,cv,ridge-.12),(b,c,ze-.12),(a,c,ze-.12)],'wood',FRAME)
            m.poly([(b,cv,ridge-.12),(a,cv,ridge-.12),(a,d,ze-.12),(b,d,ze-.12)],'wood',FRAME)
            for x,s in ((a,-1),(b,1)):
                for y in (c,d):
                    p=[(x,y,ze-.12),(x,cv,ridge-.12),(x,cv,ridge),(x,y,ze)]
                    if (s>0)!=(y==c):p.reverse()
                    m.poly(p,'wood',FRAME)
        if gable:
            if ends[0]:m.poly([(u0,v1,eave),(u0,v0,eave),(u0,cv,ridge-.13)],'brick',gable)
            if ends[1]:m.poly([(u1,v0,eave),(u1,v1,eave),(u1,cv,ridge-.13)],'brick',gable)
    if not lod:
        for y,s in ((c,1),(d,-1)):      # fascia and gutter board at the eaves
            x0,x1=(a,b) if s>0 else (b,a)
            m.poly([(x0,y,ze-.24),(x1,y,ze-.24),(x1,y,ze),(x0,y,ze)],'wood',FRAME)
        if hip:
            for x,s in ((b,1),(a,-1)):
                y0,y1=(c,d) if s>0 else (d,c)
                m.poly([(x,y0,ze-.24),(x,y1,ze-.24),(x,y1,ze),(x,y0,ze)],'wood',FRAME)
            m.poly([(a,d,ze-.2),(b,d,ze-.2),(b,c,ze-.2),(a,c,ze-.2)],'wood',STONE2)
        bx_=m.box
        if not hip:bx_(a,b,cv-.09,cv+.09,ridge-.03,ridge+.1,'metal',COPPER,'d')
    return ridge

def chimney(m,x,y,z0,z1,w=1.5,d=.8,lod=0):
    m.box(x-w/2,x+w/2,y-d/2,y+d/2,z0,z1,'brick','#8c4a3a','du' if lod else 'd')
    if lod:return
    m.box(x-w/2-.1,x+w/2+.1,y-d/2-.1,y+d/2+.1,z1-.45,z1-.25,'stone',STONE,'')
    for i in (-1,1):m.tube((x+i*w*.23,y,z1),(x+i*w*.23,y,z1+.4),.14,.11,8,'brick','#9c5a44')

def steps(f,x0,x1,top,d0=0,tread=.33,rail=True):
    """Stone flight coming down from height top at distance d0 out from the wall."""
    n=max(1,round(top/.17));h=top/n
    for i in range(n):
        bx(f,x0,x1,d0+i*tread,d0+(i+1)*tread,-.3,top-i*h-(0 if i else .001),STONE2 if i%2 else STONE,'stone','bd')
    if rail and top>.4:
        for x in (x0+.12,x1-.12):
            d1=d0+n*tread-.15
            f.tube((x,-d0-.1,top+.92),(x,-d1,h+.92),.035,n=6,slot='metal',color=IRON,caps=False)
            for dd,z in ((d0+.1,top),((d0+d1)/2,(top+h)/2),(d1,h)):
                f.tube((x,-dd,z-.1),(x,-dd,z+.92),.028,n=5,slot='metal',color=IRON,caps=False)

def column(f,x,d,z0,z1,r=.38,n=12,color=FRAME):
    bx(f,x-r*1.35,x+r*1.35,d-r*1.35,d+r*1.35,z0,z0+.28,color,'stone','d')
    f.tube((x,-d,z0+.28),(x,-d,z0+(z1-z0)*.38),r,r*.99,n,'stone',color,False)
    f.tube((x,-d,z0+(z1-z0)*.38),(x,-d,z1-.34),r*.99,r*.82,n,'stone',color,False)
    f.tube((x,-d,z1-.34),(x,-d,z1-.18),r*.9,r*1.18,n,'stone',color,False)
    bx(f,x-r*1.3,x+r*1.3,d-r*1.3,d+r*1.3,z1-.18,z1,color,'stone','u')

def lamp(f,x,z):
    bx(f,x-.05,x+.05,0,.18,z+.28,z+.34,IRON,'metal')
    bx(f,x-.13,x+.13,.08,.34,z-.12,z+.28,'#e8dcae','lit_glass','')
    bx(f,x-.16,x+.16,.05,.37,z+.34,z+.4,IRON,'metal','')

def downpipe(f,x,z1):
    f.tube((x,-.12,.1),(x,-.12,z1),.06,n=6,slot='metal',color=COPPER,caps=False)
    bx(f,x-.16,x+.16,0,.24,z1-.02,z1+.24,COPPER,'metal','b')

def louvre(f,x,w,z0,z1):
    q(f,x-w/2,x+w/2,z0,z1,.02,'#4a4c4c','metal')
    z=z0+.08
    while z<z1-.1:
        f.poly([(x-w/2+.05,-.09,z),(x+w/2-.05,-.09,z),(x+w/2-.05,-.025,z+.09),(x-w/2+.05,-.025,z+.09)],'metal',METAL);z+=.2

def plant(m,x,y,z,w,d,h,lod=0):
    """Rooftop air handler with a fan drum."""
    m.box(x-w/2,x+w/2,y-d/2,y+d/2,z,z+h,'metal_panel','#9a9d9c','d')
    if lod:return
    m.box(x-w/2-.15,x+w/2+.15,y-d/2-.15,y+d/2+.15,z,z+.12,'metal',DARK,'d')
    m.tube((x-w*.2,y,z+h),(x-w*.2,y,z+h+.3),min(w,d)*.28,n=10,slot='metal',color=METAL)
    m.box(x+w*.12,x+w*.42,y-d/2-.02,y-d/2,z+.3,z+h-.2,'metal','#5d6061','bdu')

def bikes(f,x0,n,d,z=0):
    """Row of hoop bike racks d metres out from the wall."""
    for i in range(n):
        x=x0+i*.8
        for a,b in (((x,-d,z),(x,-d,z+.82)),((x,-d,z+.82),(x,-d-.55,z+.82)),((x,-d-.55,z+.82),(x,-d-.55,z))):
            f.tube(a,b,.03,n=5,slot='metal',color=IRON,caps=False)

def bench(f,x,d,z=0):
    bx(f,x-.9,x+.9,d,d+.45,z+.4,z+.47,'#7a5a3c','wood','')
    bx(f,x-.9,x+.9,d,d+.06,z+.55,z+.85,'#7a5a3c','wood','')
    for s in (-.75,.75):bx(f,x+s-.04,x+s+.04,d+.02,d+.4,z,z+.4,IRON,'metal','du')

def bin_(f,x,d,z=0):
    f.tube((x,-d,z),(x,-d,z+.95),.3,n=8,slot='metal',color='#3f4a41')

def dumpster(f,x,d):
    bx(f,x-1.0,x+1.0,d,d+1.2,.15,1.35,'#4e5b4c','metal','')
    bx(f,x-1.05,x+1.05,d-.03,d+1.25,1.35,1.45,DARK,'metal','')
    for s in (-.8,.8):bx(f,x+s-.1,x+s+.1,d+.1,d+.3,0,.15,DARK,'metal','u')
