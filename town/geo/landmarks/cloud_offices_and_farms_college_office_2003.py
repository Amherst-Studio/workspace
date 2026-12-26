"""Office condominiums of 2003 at the south end of the office park on Research Drive, in the south-east of Amherst (toa-15802): a long
north-south chain of dark-shingled gables and hips over one storey of greige clapboard with white trim, the upper floor in the roof.

FOUND (links in out/research/toa-15802.md): a listing photo of the east front, which is the real front (the record's front edge is the west side):
 a gable with three double-hung windows under a half-round fan window, a taller gable behind it, the recessed porch with a dark door and a white
 post to its right, a sign over the porch, a lamp at the gable's tip, pairs of white windows either side, an outdoor heat unit on the south
 stretch. State aerials of 2021 and 2023: the roof plan, the white walk along the east side, the paved spot on the west. Listings: built 2003,
 offices and one flat.
MEASURED (2015 public laser scan): every roof plane: ridges of 9.45 m (cross gable), 8.35 m (north), 7.85 m (south), 7.7 and 6.7 m (the two
 front gables), 5.9 m (south link), 6.3 m (north porch), the hipped ends, the eaves of about 3.3 m. Ground from scan/ground-offices-and-farms-college.txt.
INFERRED: window sizes and places on the front from the photo; the door near the south end where the walk turns in.
MADE UP: all windows and doors of the west, south and north sides, downpipes, meters, units, vents. The sign is left blank.
"""
import math,os,sys
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_common import *

NAME='cloud_offices_and_farms_college_office_2003';IDS=['toa-15802']
SID='#d6d3c6';TRIM='#e7e5dc';ROOFC='#54565a';CONC='#a6a298';GL='#33434c';GL2='#43545d';DOORC='#2e2423';BLK='#232526';UNIT='#d3d4cf'
MET='#8b8f91';SIGN='#ece9df'
FOOT=-.8;CEIL=2.95;PU=7.6                                  # porch: ceiling and the back wall with the door

# ------------------------------------------------------------ roofs: each block is a rectangle whose height is the lowest of its planes
def east(u,e,s):return (-s,0,e+s*u)          # rises westward from the eave line u
def west(u,e,s):return (s,0,e-s*u)
def north(v,e,s):return (0,-s,e+s*v)
def south(v,e,s):return (0,s,e-s*v)
def flatp(z):return (0,0,z)
O=.35
BLOCKS=[ # rect with overhang (u0,u1,v0,v1), planes, the gable ends (side, wall line, from, to)
 ((-4.13-O,5.39+O,-25.13-O,-17.27+O),[west(-4.13,3.3,.72),east(5.39,3.3,.72),south(-25.13,3.3,.72),north(-17.27,3.35,.72),flatp(5.0)],[]),
 ((-3.17-O,4.11+O,-23.0,-10.0),[west(-3.17,3.25,.73),east(4.11,3.25,.73),south(-25.13,3.3,.72)],[]),
 ((-7.88-O,4.77+O,-12.45-O,2.0),[west(-7.88,3.3,.72),east(4.77,3.3,.72),south(-12.45,3.4,1.0)],[]),
 ((-8.52-O,8.95+O,-3.5-O,9.24+O),[south(-3.5,3.15,.99),north(9.24,3.15,.99),east(8.95,3.3,1.0)],[('W',-8.52,-3.5,9.24)]),
 ((-7.3-O,6.5+O,2.0,18.91+O),[west(-7.3,3.22,.74),east(6.5,3.22,.74),north(18.91,3.4,.93)],[]),
 ((-5.48-O,-.22+O,13.5,22.39+O),[west(-5.48,3.4,1.1),east(-.22,3.4,1.1)],[('N',22.39,-5.48,-.22)]),
 ((5.0,11.14+O,.2-O,7.08+O),[south(.2,3.25,1.0),north(7.08,3.25,1.0)],[('E',11.14,.2,7.08),('W',5.0,.2,7.08)]),
 ((-1.0,9.77+O,.75-O,9.25+O),[south(.75,3.45,1.0),north(9.25,3.45,1.0)],[('E',9.77,.75,9.25)]),
 ((-.22,1.36+O,18.7,20.44+O),[south(20.44,3.2,.2)],[]),
]
def pz(p,u,v):return p[0]*u+p[1]*v+p[2]
def zb(i,u,v):
    r,pl,_=BLOCKS[i]
    if not (r[0]-1e-6<=u<=r[1]+1e-6 and r[2]-1e-6<=v<=r[3]+1e-6):return -99.
    return min(pz(p,u,v) for p in pl)
def H(u,v,skip=None):return max(zb(i,u,v) for i in range(len(BLOCKS)) if i!=skip)

def half(poly,a,b,c):
    """poly cut to a*u+b*v+c <= 0."""
    n=math.hypot(a,b)
    if n<1e-9:return poly if c<=0 else Polygon()
    a,b,c=a/n,b/n,c/n;px,py=-a*c,-b*c;tx,ty=-b,a;R=200
    big=Polygon([(px+tx*R,py+ty*R),(px-tx*R,py-ty*R),(px-tx*R-a*R,py-ty*R-b*R),(px+tx*R-a*R,py+ty*R-b*R)])
    return poly.intersection(big)

def faces():
    """-> [(plan polygon, plane)] of the upper surface of all blocks together."""
    out=[]
    for i,(r,pl,_) in enumerate(BLOCKS):
        for k,p in enumerate(pl):
            g=box(r[0],r[2],r[1],r[3])
            for m,q_ in enumerate(pl):
                if m!=k:g=half(g,p[0]-q_[0],p[1]-q_[1],p[2]-q_[2])
            for j,(r2,pl2,ends2) in enumerate(BLOCKS):
                if j==i or g.is_empty:continue
                c=list(r2)                                       # no cut under a rake: the roof below runs on to the gable
                for s_,at_,_a,_b in ends2:c[dict(W=0,E=1,S=2,N=3)[s_]]=at_
                h=box(c[0],c[2],c[1],c[3]);e=-2e-3 if j<i else 2e-3
                for q_ in pl2:h=half(h,p[0]-q_[0],p[1]-q_[1],p[2]-q_[2]+e)
                if not h.is_empty:g=g.difference(h)
            for a in getattr(g,'geoms',[g]):
                if a.geom_type=='Polygon' and a.area>.03:out.append((S.geometry.polygon.orient(a.simplify(.01)),p))
    return out

def roofs(m,lod,plan):
    F=faces()
    for g,p in F:
        z=lambda u,v,p=p:pz(p,u,v)
        flat(m,g,z,'roof_asphalt',ROOFC)
        if lod:continue
        out=g.difference(plan)                                 # soffits under the overhangs
        if not out.is_empty:flat(m,out,lambda u,v,p=p:pz(p,u,v)-.13,'paint',TRIM,False)
        C=list(g.exterior.coords)
        for a,b in zip(C,C[1:]):
            L=math.dist(a,b)
            if L<.05:continue
            nx,ny=(b[1]-a[1])/L,-(b[0]-a[0])/L;n=max(1,int(L/.35));run=[]
            at=lambda t:(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
            for k in range(n+1):
                edge=False
                if k<n:
                    u,v=at((k+.5)/n);edge=H(u+nx*.06,v+ny*.06)<pz(p,u,v)-.3
                if edge:run.append(k)
                elif run:
                    s,e=at(run[0]/n),at((run[-1]+1)/n);zs,ze=pz(p,*s),pz(p,*e)
                    w_=.2 if abs(zs-ze)<.1 else .3
                    m.poly([(s[0]+nx*.01,s[1]+ny*.01,zs-w_),(e[0]+nx*.01,e[1]+ny*.01,ze-w_),(e[0]+nx*.01,e[1]+ny*.01,ze+.015),(s[0]+nx*.01,s[1]+ny*.01,zs+.015)],'wood',TRIM)
                    run=[]

def gables(m,lod,outline):
    """Upright faces where a block ends inside the outline, above the roofs beside it."""
    inner=outline.buffer(-.05)
    for i,(r,pl,ends) in enumerate(BLOCKS):
        for s,c,a,b in ends:
            nx,ny=dict(N=(0,1),S=(0,-1),E=(1,0),W=(-1,0))[s]
            P=(lambda t:(c,t)) if s in 'EW' else (lambda t:(t,c))
            if (s=='E' or s=='N') == (s in 'EW'):ts=np.arange(a,b+1e-6,.1)
            else:ts=np.arange(b,a-1e-6,-.1)
            for t0,t1 in zip(ts,ts[1:]):
                pts=[]
                for t in (t0,t1):
                    u,v=P(t);top=zb(i,u-nx*.01,v-ny*.01)-.06;low=max(H(u+nx*.04,v+ny*.04,i),H(u-nx*.04,v-ny*.04,i))-.05
                    pts.append((u,v,low,top))
                (u0,v0,l0,h0),(u1,v1,l1,h1)=pts
                if not inner.contains(Point((u0+u1)/2+nx*.04,(v0+v1)/2+ny*.04)):continue
                if h0<l0+.02 and h1<l1+.02:continue
                m.poly([(u0,v0,min(l0,h0)),(u1,v1,min(l1,h1)),(u1,v1,h1),(u0,v0,h0)],'clapboard',SID)

# ------------------------------------------------------------ openings in a wall (x along, -y out)
def win(x,w,z0,z1,n=1,**k):return dict(x0=x-w/2,x1=x+w/2,z0=z0,z1=z1,n=n,kind='win',**k)
def door(x,w=1.0,z0=.03,h=2.1,**k):return dict(x0=x-w/2,x1=x+w/2,z0=z0,z1=z0+h,kind='door',n=1,**k)
def fan(x,w,z0):return dict(x0=x-w/2,x1=x+w/2,z0=z0,z1=z0+w/2,kind='fan',n=1)
DP=.12
def reveal(f,x0,x1,z0,z1):
    f.poly([(x0,DP,z1),(x1,DP,z1),(x1,0,z1),(x0,0,z1)],'paint',TRIM);f.poly([(x0,0,z0),(x1,0,z0),(x1,DP,z0),(x0,DP,z0)],'paint',TRIM)
    f.poly([(x0,DP,z0),(x0,DP,z1),(x0,0,z1),(x0,0,z0)],'paint',TRIM);f.poly([(x1,0,z0),(x1,0,z1),(x1,DP,z1),(x1,DP,z0)],'paint',TRIM)

def opening(f,o):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];cx=(x0+x1)/2;d=-DP+.025
    if o['kind']=='fan':
        r=(x1-x0)/2;A=[(cx+r*math.cos(math.pi-math.pi*i/12),z0+r*math.sin(math.pi-math.pi*i/12)) for i in range(13)]
        for i in range(12):                                      # siding in the corners, the glass, the white arch
            (ax,az),(bx_,bz)=A[i],A[i+1];cor=x0 if i<6 else x1
            f.poly([(cor,0,z1),(ax,0,az),(bx_,0,bz)],'clapboard',SID)
            f.poly([(cx,DP,z0),(bx_,DP,bz),(ax,DP,az)][::-1],'glass',GL)
            f.poly([(ax,DP,az),(bx_,DP,bz),(bx_,0,bz),(ax,0,az)],'paint',TRIM)
            for r0,r1,y in ((1.0,1.11,-.04),(.66,.69,-d),(.33,.36,-d)):
                p=[(cx+(x-cx)*k,z0+(z-z0)*k) for (x,z),k in (((ax,az),r0),((bx_,bz),r0),((bx_,bz),r1),((ax,az),r1))]
                f.poly([(x,y,z) for x,z in p],'wood',TRIM)
        for i in (3,6,9):
            ax,az=A[i];ux,uz=(ax-cx)/r,(az-z0)/r;px,pz_=-uz*.016,ux*.016
            f.poly([(cx-px,-d-.004,z0-pz_),(cx+px,-d-.004,z0+pz_),(ax+px,-d-.004,az+pz_),(ax-px,-d-.004,az-pz_)][::-1],'wood',TRIM)
        bx(f,x0-.12,x1+.12,0,.05,z0-.09,z0+.02,TRIM,'paint')
        return
    reveal(f,x0,x1,z0,z1)
    if o['kind']=='door':
        q(f,x0,x1,z0,z1,-DP,GL,'glass')
        side=.34 if o.get('side') else 0;l1=x1-side;top=z0+2.1
        q(f,x0,l1,z0,top,d,o.get('leaf',DOORC),'wood')
        if not o.get('solid'):q(f,x0+.2,l1-.2,z0+1.25,top-.22,d+.008,GL2,'glass')
        for a,b in ((.3,.55),(.68,1.05)):
            for xa,xb in ((x0+.12,(x0+l1)/2-.05),((x0+l1)/2+.05,l1-.12)):q(f,xa,xb,z0+a,z0+b,d+.008,shade(o.get('leaf',DOORC),1.35),'wood')
        bx(f,l1-.17,l1-.07,d,d+.07,z0+.98,z0+1.08,'#c2a259','metal')
        if side:
            for x in (l1,x1-.05):bx(f,x-.035,x+.035,d,d+.05,z0,top,TRIM,'paint')
            for i in range(1,5):q(f,l1,x1,z0+i*.42-.015,z0+i*.42+.015,d,TRIM,'wood')
        if z1>top+.15:
            q(f,x0,x1,top,top+.08,d+.01,TRIM,'wood')
            for i in range(1,6):x=x0+(x1-x0)*i/6;q(f,x-.015,x+.015,top+.08,z1,d,TRIM,'wood')
        bx(f,x0-.06,x1+.06,-DP,.05,z0-.05,z0+.012,CONC,'concrete')
    else:
        q(f,x0,x1,z0,z1,-DP,GL,'glass')
        n=o['n'];w=(x1-x0)/n;t=.06
        for i in range(n):
            a,b=x0+i*w,x0+(i+1)*w
            for p,r in ((a,a+t),(b-t,b)):q(f,p,r,z0,z1,d+.012,TRIM,'wood')
            for p,r in ((z0,z0+t+.02),(z1-t,z1),((z0+z1)/2-.035,(z0+z1)/2+.035)):q(f,a+t,b-t,p,r,d+.014,TRIM,'wood')
            m_=4 if w>.7 else 3
            for k in range(1,m_):q(f,a+w*k/m_-.01,a+w*k/m_+.01,z0+t,z1-t,d,TRIM,'wood')
            for k in (1,2,4,5):q(f,a+t,b-t,z0+(z1-z0)*k/6-.01,z0+(z1-z0)*k/6+.01,d+.004,TRIM,'wood')
        for i in range(1,n):bx(f,x0+i*w-.05,x0+i*w+.05,d,.02,z0,z1,TRIM,'paint')
    ct=z1+.13
    for a,b in ((x0-.11,x0),(x1,x1+.11)):bx(f,a,b,0,.04,z0,z1,TRIM,'paint')
    bx(f,x0-.14,x1+.14,0,.055,z1,ct,TRIM,'paint')
    if o['kind']=='win':bx(f,x0-.14,x1+.14,0,.085,z0-.1,z0,TRIM,'paint')

def wallrun(f,L,prof,ops,lod,ends=(0,0),frieze=True):
    """Clapboard wall under the roof profile prof [(x,z)], with real holes for the openings."""
    top=lambda x:float(np.interp(x,[p[0] for p in prof],[p[1] for p in prof]))
    if lod:
        f.poly([(0,0,FOOT),(L,0,FOOT)]+[(x,0,z) for x,z in prof[::-1]],'clapboard',SID)
        for o in ops:
            if o['kind']=='fan':continue
            q(f,o['x0'],o['x1'],o['z0'],o['z1'],.04,DOORC if o['kind']=='door' else GL,'glass')
        return
    cuts=sorted({0,L,*[p[0] for p in prof],*[o['x0'] for o in ops],*[o['x1'] for o in ops]})
    for a,b in zip(cuts,cuts[1:]):
        if b-a<.002:continue
        z=FOOT
        for o in sorted((o for o in ops if o['x0']<a+.001 and o['x1']>b-.001),key=lambda o:o['z0']):
            q(f,a,b,z,o['z0'],0,SID,'clapboard');z=max(z,o['z1'])
        f.poly([(a,0,z),(b,0,z),(b,0,max(z,top(b))),(a,0,max(z,top(a)))],'clapboard',SID)
    for o in ops:opening(f,o)
    lo,hi=ends[0],L-ends[1];x=lo                                 # bands stop short of an inside corner
    for o in sorted((o for o in ops if o['z0']<.3),key=lambda o:o['x0'])+[dict(x0=hi,x1=hi)]:
        if o['x0']-x>.05:bx(f,x,o['x0'],0,.035,FOOT,.14,CONC,'concrete','bd')
        x=o['x1']
    if frieze:                                                  # white board under level eaves
        for (a,za),(b,zz) in zip(prof,prof[1:]):
            if b-a>.4 and abs(za-zz)<.02 and za<4:
                a,b=max(a,.14),min(b,L-.14)
                if b-a<.1:continue
                if not any(o['x1']>a and o['x0']<b and o['z1']>za-.3 for o in ops):bx(f,a,b,0,.03,za-.24,za,TRIM,'paint','blr')

def profile(p0,p1,cap=None):
    L=math.dist(p0,p1);ux,uy=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L;n=max(2,int(L/.05))
    pts=[]
    for i in range(n+1):
        x=L*i/n;s=min(max(x,.03),L-.03)
        z=H(p0[0]+ux*s-uy*.04,p0[1]+uy*s+ux*.04)-.07
        pts.append((x,min(z,cap) if cap else z))
    return [tuple(c) for c in S.LineString(pts).simplify(.015).coords]

# openings by wall: (facing, wall line) -> list of (builder, centre along u or v, args)
def V(c,w=1.7,z0=.9,z1=2.38,n=2):return (c,lambda x:win(x,w,z0,z1,n))
def D(c,**k):return (c,lambda x:door(x,**k))
OPS={
 # the front, east
 ('E',11.14):[(3.65,lambda x:win(x,3.0,.93,2.55,3)),(3.65,lambda x:fan(x,2.3,2.76))],
 ('E',8.95):[V(-1.65)],
 ('E',7.6):[D(8.15,w=1.34,h=2.55,side=True)],
 ('E',6.5):[V(10.75),V(14.05),V(17.1,1.6)],
 ('E',4.77):[V(-4.5,.55,n=1),V(-6.75),V(-10.2)],
 ('E',4.11):[D(-15.3,w=1.0),V(-13.4,.9,n=1)],
 ('E',5.39):[V(-19.4),V(-22.9)],
 ('E',1.36):[V(19.65,.6,1.2,n=1)],
 ('E',-.22):[V(21.4,.8,1.0,n=1)],
 # west (not photographed)
 ('W',-8.52):[V(-1.4),V(1.9),D(4.5,solid=True),V(7.2),V(.6,1.7,3.75,5.05),V(5.0,1.7,3.75,5.05),V(2.8,.8,6.3,7.3,1)],
 ('W',-7.3):[V(11.0),V(14.1),V(17.1,.9,n=1)],
 ('W',-7.88):[V(-5.6),V(-9.6)],
 ('W',-3.17):[D(-14.0),V(-15.9,.9,n=1)],
 ('W',-4.13):[V(-19.4),V(-23.0)],
 ('W',-5.48):[V(20.6,.9,n=1)],
 # south and north (not photographed)
 ('S',-25.13):[V(-1.9),V(2.9)],
 ('S',-12.48):[V(-5.5,1.6)],
 ('N',22.39):[D(-1.7),V(-4.1,.9,n=1),V(-2.85,.8,3.7,4.6,1)],
 ('N',18.91):[V(-6.4,.9,n=1),V(3.9,1.6)],
 ('N',9.24):[V(-7.9,.55,n=1)],
}
def facing(a,b):
    dx,dy=b[0]-a[0],b[1]-a[1]
    return ('N' if dx<0 else 'S') if abs(dx)>abs(dy) else ('E' if dy>0 else 'W')

def walls_(m,poly,lod):
    C=list(S.geometry.polygon.orient(poly).exterior.coords)[:-1]
    for a,b in zip(C,C[1:]+C[:1]):
        L=math.dist(a,b)
        if L<.05:continue
        s=facing(a,b);line=(a[0]+b[0])/2 if s in 'EW' else (a[1]+b[1])/2
        porch=s=='E' and abs(line-PU)<.01
        ops=[]
        for (s_,l_),lst in OPS.items():
            if s_!=s or abs(l_-line)>.06:continue
            for c,mk in lst:
                x=(c-a[1]) if s=='E' else (a[1]-c) if s=='W' else (c-a[0]) if s=='S' else (a[0]-c)
                o=mk(x)
                if o['x0']>.04 and o['x1']<L-.04:ops.append(o)
        prof=profile(a,b,CEIL if porch else 3.25 if s=='N' and abs(line-7.08)<.02 else None)   # the porch side of the front gable stops at its eave
        ux,uy=(b[0]-a[0])/L,(b[1]-a[1])/L                        # .05 where the corner turns inward
        ends=tuple(.05 if poly.buffer(.001).contains(Point(px+uy*.04,py-ux*.04)) else 0 for px,py in ((a[0]-ux*.04,a[1]-uy*.04),(b[0]+ux*.04,b[1]+uy*.04)))
        def fn(f,L,s=s,porch=porch,line=line,ops=ops,prof=prof,a=a,ends=ends):
            wallrun(f,L,prof,ops,lod,ends,frieze=not porch)
            if lod:return
            top=lambda x:float(np.interp(x,[p[0] for p in prof],[p[1] for p in prof]))
            for x,e in ((.07,ends[0]),(L-.07,ends[1])):
                if L>.6 and not e:bx(f,x-.07,x+.07,0,.045,.14,top(x)-.02,TRIM,'paint')
            if s=='E' and abs(line-11.14)<.01:                  # flood lamp at the gable's tip
                x=3.65-.2;bx(f,x-.14,x+.14,0,.16,5.55,5.78,'#5d5a52','metal','b')
                q(f,x-.11,x+.11,5.57,5.68,.165,'#e8e2c4','lit_glass')
            if s=='E' and abs(line-4.77)<.01:                   # heat pump on the south stretch of the front
                x=-7.95-a[1]
                bx(f,x-.45,x+.45,.14,.5,.28,.95,UNIT,'metal','')
                for k in range(5):q(f,x-.38,x+.2,.36+k*.11,.41+k*.11,.505,'#6f7476','metal')
                for t in (-.3,.3):bx(f,x+t-.04,x+t+.04,.14,.5,FOOT,.28,BLK,'metal')
                f.tube((x+.45,-.3,.6),(x+.62,-.02,1.4),.025,n=5,slot='metal',color=UNIT)
            if porch:
                lamp(f,8.15-a[1]-.9,1.75)
            if s=='E' and abs(line-4.11)<.01:                   # small hood over the south door
                x=-15.3-a[1]
                f.poly([(x-.75,-.7,2.42),(x+.75,-.7,2.42),(x+.75,-.02,2.85),(x-.75,-.02,2.85)],'roof_asphalt',ROOFC)
                f.poly([(x-.75,-.02,2.76),(x+.75,-.02,2.76),(x+.75,-.7,2.34),(x-.75,-.7,2.34)],'paint',TRIM)
                bx(f,x-.75,x+.75,.68,.71,2.32,2.43,TRIM,'paint','')
                for t in (-.6,.6):f.tube((x+t,0,2.0),(x+t,-.6,2.4),.035,n=4,slot='wood',color=TRIM)
                lamp(f,x+.95,1.75)
            if s=='N' and abs(line-22.39)<.01:lamp(f,-1.7*-1+a[0]+.85,1.75)
            if s=='W' and abs(line+8.52)<.01:                   # meters and conduit on the west
                for k in range(3):
                    x=a[1]-8.75+k*.34;bx(f,x,x+.26,0,.14,1.15,1.6,'#9b9e9c','metal');f.tube((x+.13,-.15,1.42),(x+.13,-.19,1.42),.09,n=8,slot='glass',color='#a9bcc2')
                    f.tube((x+.13,-.05,.1),(x+.13,-.05,1.15),.025,n=5,slot='metal',color=MET,caps=False)
        face(m,a,b,fn)

def porch(m,lod):
    a,b,c,d=PU,9.77,7.08,9.24
    # gable above the porch: white beam, then siding up to the roof
    vs=[c-.03+(d-c+.03)*i/12 for i in range(13)]
    for v0,v1 in zip(vs,vs[1:]):m.poly([(b,v0,CEIL),(b,v1,CEIL),(b,v1,max(CEIL,H(b-.02,v1)-.07)),(b,v0,max(CEIL,H(b-.02,v0)-.07))],'clapboard',SID)
    m.box(b-.16,b+.03,c,d,CEIL-.27,CEIL+.03,'paint',TRIM,'')
    if lod:
        m.box(b-.14,b,d-.14,d,0,CEIL-.27,'paint',TRIM,'du');return
    m.box(a,b-.16,d-.16,d,CEIL-.27,CEIL+.03,'paint',TRIM,'')
    m.poly([(a,c,CEIL-.02),(a,d,CEIL-.02),(b,d,CEIL-.02),(b,c,CEIL-.02)],'paint',TRIM)
    u,v=b-.13,d-.13
    m.box(u-.08,u+.08,v-.08,v+.08,.02,CEIL-.27,'paint',TRIM,'du')
    for z0,z1 in ((.02,.22),(CEIL-.42,CEIL-.27)):m.box(u-.11,u+.11,v-.11,v+.11,z0,z1,'paint',TRIM,'')
    m.box(a,b+.25,c,d+.05,-.5,.025,'concrete',CONC,'d')
    m.box(a+.15,a+1.0,7.65,8.65,.025,.04,'metal',BLK,'d')       # door mat
    # the sign board over the porch (left blank)
    m.box(b+.03,b+.09,7.35,9.05,CEIL-.3,CEIL+.22,'paint',SIGN,'')
    for t in (-.6,.55):m.tube((a+1.1,8.15+t,CEIL-.02),(a+1.1,8.15+t,CEIL-.05),.1,n=8,slot='lit_glass',color='#e8e2c4')

def returns(m):
    for u,v0,v1,e in ((11.14,.2,7.08,3.25),(9.77,9.25,None,3.45)):
        for v,s_ in ((v0,1),(v1,-1) if v1 else (None,0)):
            if v is None:continue
            if u<10:s_=-1
            z=e-O*1.0
            a,b=sorted((v-s_*(O+.02),v+s_*.24))
            m.box(u+.012,u+O+.03,a,b,z-.17,z+.01,'paint',TRIM,'')

def extras(m,lod):
    def onroof(u,v):return H(u,v)
    for u,v in ((-1.0,-6.6),(1.9,11.5),(-3.6,13.0),(-.6,-15.2),(-5.5,-1.0)):
        z=onroof(u,v);m.tube((u,v,z-.08),(u,v,z+.38),.06,n=6,slot='metal',color=BLK)
    u,v=3.9,-1.0                                                # the roof window seen from the air
    P=[(u-.4,v-.4),(u+.4,v-.4),(u+.4,v+.4),(u-.4,v+.4)]
    m.poly([(a,b,H(a,b)+.07) for a,b in P],'metal','#d6d8d6')
    m.poly([((a-u)*.75+u,(b-v)*.75+v,H((a-u)*.75+u,(b-v)*.75+v)+.085) for a,b in P],'glass',GL2)
    def pipe(u,v,du,dv,z):
        m.tube((u+du*.07,v+dv*.07,.1),(u+du*.07,v+dv*.07,z),.045,n=6,slot='metal',color=TRIM,caps=False)
        m.tube((u+du*.07,v+dv*.07,.12),(u+du*.32,v+dv*.32,.02),.045,n=6,slot='metal',color=TRIM)
    pipe(6.5,9.55,1,0,3.05);pipe(6.5,18.7,1,0,3.05);pipe(4.77,-12.2,1,0,3.1);pipe(-7.88,-12.2,-1,0,3.1);pipe(-7.3,18.6,-1,0,3.0)
    pipe(-7.88,-3.7,-1,0,3.1);pipe(5.39,-24.9,1,0,3.1);pipe(-4.13,-24.9,-1,0,3.1)
    for u,v in ((-7.75,12.55),(-8.4,-7.6)):                     # outdoor units on the west
        m.box(u-.2,u+.2,v-.45,v+.45,.08,.8,'metal',UNIT,'');m.box(u-.3,u+.3,v-.55,v+.55,-.5,.08,'concrete',CONC,'d')
        for k in range(4):m.box(u-.215,u-.2,v-.36,v+.36,.18+k*.13,.24+k*.13,'metal','#6f7476','r')
    m.box(-5.2,-3.17,-15.0,-13.0,-.5,.035,'concrete',CONC,'d')    # paved spot at the west door
    m.box(4.11,5.0,-16.0,-14.6,-.5,.035,'concrete',CONC,'d')      # pad at the south door
    m.box(-2.4,-1.0,22.39,23.5,-.6,-.04,'concrete',CONC,'d')    # step at the north door
    m.box(-9.4,-8.52,3.85,5.15,-.6,-.04,'concrete',CONC,'d')    # step at the west door

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],draw.angle));ring=Polygon(R).buffer(0)
    plan=ring.difference(box(PU,7.08,10.5,9.6)).simplify(.01)
    roofs(m,lod,ring);gables(m,lod,ring);walls_(m,plan,lod);porch(m,lod)
    if not lod:extras(m,lod);returns(m)
draw.angle=1.47
build=turned(draw)
