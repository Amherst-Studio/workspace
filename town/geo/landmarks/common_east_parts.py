"""Shared parts of common_east_church.py and common_east_inn.py: walls with real holes (square, pointed, round
openings), gable roofs, masonry tones. Wall frame: x along the wall, -y outward, z up; a wall runs p0->p1
counter-clockwise, so outside is on its right. No IDS: not a landmark by itself."""
import math,random
from mesh import Mesh

def face(m,p0,p1,fn):
    f=Mesh();L=math.dist(p0,p1);fn(f,L)
    m.add(f,at=(p0[0],p0[1],0),yaw=math.atan2(p1[1]-p0[1],p1[0]-p0[0]))
def q(f,x0,x1,z0,z1,d,color,slot):
    """Quad facing out, d metres outward of the wall plane (negative = recessed)."""
    if x1-x0>.002 and z1-z0>.002:f.poly([(x0,-d,z0),(x1,-d,z0),(x1,-d,z1),(x0,-d,z1)],slot,color)
def bx(f,x0,x1,d0,d1,z0,z1,color,slot,skip='b'):
    f.box(x0,x1,-d1,-d0,z0,z1,slot,color,skip)

# ------------------------------------------------------------ openings
def rect(cx,w,z0,z1,**k):
    return dict(x0=cx-w/2,x1=cx+w/2,z0=z0,z1=z1,shape='rect',**k)
def lancet(cx,w,z0,spring,**k):
    """Equilateral pointed opening."""
    return dict(x0=cx-w/2,x1=cx+w/2,z0=z0,z1=spring+w*.866,spring=spring,shape='lancet',**k)
def rose(cx,cz,r,**k):
    return dict(x0=cx-r,x1=cx+r,z0=cz-r,z1=cz+r,shape='round',**k)

def arch_pts(o,n=5,grow=0):
    """From the left springing over the apex to the right springing."""
    x0,x1,zs=o['x0'],o['x1'],o['spring'];w=x1-x0;cx=(x0+x1)/2
    a=math.acos(min(1,(w/2)/(w+grow)));L=[]
    for i in range(n+1):                       # left arc, centred on the right springing
        t=math.pi-a*i/n;L.append((x1+(w+grow)*math.cos(t),zs+(w+grow)*math.sin(t)))
    return L+[(2*cx-x,z) for x,z in reversed(L[:-1])]

def outline(o,n=None):
    """Opening outline, counter-clockwise seen from outside."""
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1']
    if o['shape']=='rect':return [(x0,z0),(x1,z0),(x1,z1),(x0,z1)]
    if o['shape']=='lancet':return [(x0,z0),(x1,z0)]+list(reversed(arch_pts(o)))
    cx,cz,r=(x0+x1)/2,(z0+z1)/2,(x1-x0)/2
    return [(cx+r*math.cos(2*math.pi*i/20),cz+r*math.sin(2*math.pi*i/20)) for i in range(20)]

def wall(f,L,z0,z1,tone,ops,lod,slot,opening,course=None,block=None):
    """Wall strip with holes; opening(f,o) fills each. tone(x,z)->colour; course: height of colour courses."""
    ops=[o for o in ops if o['x0']>.02 and o['x1']<L-.02 and o['z0']>=z0-.001 and o['z1']<=z1+.001]
    if lod:
        q(f,0,L,z0,z1,0,tone(0,0),slot)
        for o in ops:
            if (o['x1']-o['x0'])<.55:continue
            f.poly([(x,-.03,z) for x,z in outline(o)],'glass',o.get('far','#333d44'))
        return
    cuts=sorted({0,L,*[o['x0'] for o in ops],*[o['x1'] for o in ops]})
    if block:                                      # split wide runs so the masonry has patches, not stripes
        cuts=sorted(set(cuts)|{a+(b-a)*i/max(1,round((b-a)/block)) for a,b in zip(cuts,cuts[1:]) for i in range(1,max(1,round((b-a)/block)))})
    for a,b in zip(cuts,cuts[1:]):
        if b-a<.002:continue
        z=z0;segs=[]
        for o in sorted((o for o in ops if o['x0']<a+.001 and o['x1']>b-.001),key=lambda o:o['z0']):
            if o['z0']>z+.002:segs.append((z,o['z0']))
            z=max(z,o['z1'])
        if z1>z+.002:segs.append((z,z1))
        for s0,s1 in segs:
            if not course:q(f,a,b,s0,s1,0,tone(a,s0),slot);continue
            zz=s0
            while zz<s1-.002:
                nz=min(s1,(math.floor(zz/course+1e-6)+1)*course)
                if s1-nz<.25:nz=s1
                q(f,a,b,zz,nz,0,tone(a,zz),slot);zz=nz
    for o in ops:
        x0,x1,a0,a1=o['x0'],o['x1'],o['z0'],o['z1'];col=tone(x0,a0)
        if o['shape']=='lancet':
            P=arch_pts(o);h=len(P)//2
            f.poly([(x0,0,a1)]+[(x,0,z) for x,z in P[:h+1]],slot,col)
            f.poly([(x,0,z) for x,z in P[h:]]+[(x1,0,a1)],slot,col)
        elif o['shape']=='round':
            P=outline(o);cx=(x0+x1)/2;cz=(a0+a1)/2
            for k,(px,pz) in enumerate(((x1,a1),(x0,a1),(x0,a0),(x1,a0))):
                arc=[P[(k*5+i)%20] for i in range(6)]
                f.poly([(px,0,pz)]+[(x,0,z) for x,z in reversed(arc)],slot,col)
        opening(f,o)

def reveals(f,o,dp,color,slot,glass,glass_slot='glass'):
    P=outline(o)
    for (ax,az),(bx_,bz) in zip(P,P[1:]+P[:1]):
        f.poly([(ax,0,az),(bx_,0,bz),(bx_,dp,bz),(ax,dp,az)],slot,color)
    f.poly([(x,dp,z) for x,z in P],glass_slot,glass)

def strip(f,A,B,d,color,slot,edge=None):
    """Band between two matching point lists (inner A, outer B), d proud; A runs left to right over a head."""
    for a,a2,b2,b in zip(A,A[1:],B[1:],B):
        f.poly([(a[0],-d,a[1]),(a2[0],-d,a2[1]),(b2[0],-d,b2[1]),(b[0],-d,b[1])],slot,color)
        if d>.03:f.poly([(b[0],-d,b[1]),(b2[0],-d,b2[1]),(b2[0],0,b2[1]),(b[0],0,b[1])],slot,edge or color)

def bar(f,a,b,w,y,color,slot):
    """Flat bar from a to b (x,z) on the plane y."""
    ux,uz=b[0]-a[0],b[1]-a[1];l=math.hypot(ux,uz) or 1;px,pz=-uz/l*w/2,ux/l*w/2
    f.poly([(a[0]-px,y,a[1]-pz),(b[0]-px,y,b[1]-pz),(b[0]+px,y,b[1]+pz),(a[0]+px,y,a[1]+pz)],slot,color)

# ------------------------------------------------------------ roofs
def gable(m,x0,x1,y0,y1,eave,ridge,axis,color,lod=0,over=.3,ends=(None,None),ov_end=(None,None),
          board='#d8d4c8',slot='roof_slate',ridgecol='#33363b'):
    """Gable roof over a rectangle, ridge along axis 'x' or 'y'. ends: (colour,slot) of the low / high gable wall."""
    f=Mesh()
    if axis=='y':u0,u1,v0,v1=y0,y1,-x1,-x0
    else:u0,u1,v0,v1=x0,x1,y0,y1
    if axis=='y':ends=ends;ov_end=ov_end
    hw=(v1-v0)/2;cv=(v0+v1)/2;t=(ridge-eave)/hw;ze=eave-over*t
    a=u0-(over if ov_end[0] is None else ov_end[0]);b=u1+(over if ov_end[1] is None else ov_end[1]);c,d=v0-over,v1+over
    f.poly([(a,c,ze),(b,c,ze),(b,cv,ridge),(a,cv,ridge)],slot,color)
    f.poly([(b,d,ze),(a,d,ze),(a,cv,ridge),(b,cv,ridge)],slot,color)
    if not lod:
        th=.14
        f.poly([(a,cv,ridge-th),(b,cv,ridge-th),(b,c,ze-th),(a,c,ze-th)],'wood',board)
        f.poly([(b,cv,ridge-th),(a,cv,ridge-th),(a,d,ze-th),(b,d,ze-th)],'wood',board)
        f.poly([(a,c,ze-th),(b,c,ze-th),(b,c,ze),(a,c,ze)],'wood',board)
        f.poly([(b,d,ze-th),(a,d,ze-th),(a,d,ze),(b,d,ze)],'wood',board)
        for x,s in ((a,-1),(b,1)):
            for y in (c,d):
                p=[(x,y,ze-th),(x,cv,ridge-th),(x,cv,ridge),(x,y,ze)]
                if (s>0)!=(y==c):p.reverse()
                f.poly(p,'wood',board)
        f.box(a,b,cv-.09,cv+.09,ridge-.04,ridge+.09,'metal',ridgecol,'d')
    for k,(u,g) in enumerate(((u0,ends[0]),(u1,ends[1]))):
        if not g:continue
        col,sl=g
        p=[(u,v0,eave),(u,v1,eave),(u,cv,ridge-.15)]
        if k==0:p=[(u,v1,eave),(u,v0,eave),(u,cv,ridge-.15)]
        f.poly(p,sl,col)
    m.add(f,yaw=math.pi/2 if axis=='y' else 0)

def tones(cols,seed):
    r=random.Random(seed);memo={}
    def t(x,z):
        k=(round(x*3),round(z*3))
        if k not in memo:memo[k]=r.choice(cols)
        return memo[k]
    return t

def group(m,dz,build):
    """A mass that steps down the slope: build(mesh) in its own floor level, placed dz lower."""
    g=Mesh();build(g);m.add(g,at=(0,0,dz))

def steps(f,cx,w,z0,zg,color,rail=None):
    """Flight from a door sill at z0 down to the ground zg, in the wall frame, with iron handrails."""
    n=max(1,math.ceil((z0-zg)/.17));h=(z0-zg)/n
    for k in range(n):bx(f,cx-w/2-.002*k,cx+w/2+.002*k,.3*k,.3*(k+1),zg-.5,z0-k*h-.012,color,'stone','bd')
    if rail and n>1:
        D=.3*n
        for x in (cx-w/2+.08,cx+w/2-.08):
            for d,z in ((.15,z0),(D-.15,zg+h)):bx(f,x-.025,x+.025,d-.025,d+.025,z-.1,z+.95,rail,'metal','d')
            P=[(x,-.15,z0+.95),(x,-D+.15,zg+h+.95)]
            for s in (-.03,.03):
                Q=[(x+s,P[0][1],P[0][2]),(x+s,P[1][1],P[1][2]),(x+s,P[1][1],P[1][2]+.05),(x+s,P[0][1],P[0][2]+.05)]
                f.poly(Q if s>0 else Q[::-1],'metal',rail)
            f.poly([(x-.03,P[0][1],P[0][2]+.05),(x-.03,P[1][1],P[1][2]+.05),(x+.03,P[1][1],P[1][2]+.05),(x+.03,P[0][1],P[0][2]+.05)][::-1],'metal',rail)
