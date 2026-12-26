"""Shared parts of the two Central Area halls on the east hill of UMass Amherst (Van Meter, Baker): red brick, cream wood trim,
double-hung windows with small panes, grey slate, dark downpipes. Seen in the university's own photographs of both halls and in a
Wikimedia Commons view of Van Meter (links in out/research). Wall frame: x along the wall, -y outward, z up.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mesh import Mesh
from old_campus_common import face,q,bx,shade,uv,turned,bays,offset

NAME='cloud_umass_halls_central_common';IDS=[]
BRICK='#9a6159';BRICK2='#8b564f';CREAM='#dbd3ae';CREAM2='#ccc4a2';STONE='#c2bcae';SLATE='#999c9a';SLATE2='#8f9290'
COPPER='#7a9c8a';PIPE='#4a5c53';IRON='#26282a';GL=('#2e3c45','#394951','#33444e','#41525a');DOOR='#41403c';CONC='#a39e93'

def W(x,z0,z1,w=1.18,**k):return dict(x0=x-w/2,x1=x+w/2,z0=z0,z1=z1,**k)

def window(f,o,wallcol,lod):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];door=o.get('door');dp=.3 if door else .17;gl=o.get('glass',GL[int(abs(x0*7+z0*3))%4])
    for p in ([(x0,dp,z1),(x1,dp,z1),(x1,0,z1),(x0,0,z1)],[(x0,0,z0),(x1,0,z0),(x1,dp,z0),(x0,dp,z0)],
              [(x0,dp,z0),(x0,dp,z1),(x0,0,z1),(x0,0,z0)],[(x1,0,z0),(x1,0,z1),(x1,dp,z1),(x1,dp,z0)]):
        f.poly(p,'brick' if not door else 'paint',shade(wallcol,.85) if not door else CREAM2)
    if door:
        n=2 if x1-x0>1.3 else 1;w=(x1-x0)/n;zt=min(z1,z0+2.15)
        for i in range(n):
            a,b=x0+i*w,x0+(i+1)*w
            q(f,a+.008,b-.008,z0,zt,-dp+.02,o.get('leaf',DOOR),'wood')
            q(f,a+.17,b-.17,z0+1.05,zt-.18,-dp+.035,'#35464f','glass');q(f,a+.17,b-.17,z0+.18,z0+.82,-dp+.035,shade(DOOR,1.25),'wood')
            t=b-.13 if i==0 else a+.09;bx(f,t,t+.035,-dp+.02,-dp+.09,z0+.95,z0+1.25,'#b09a5e','metal')
        if z1-zt>.2:
            q(f,x0,x1,zt,z1,-dp+.02,CREAM,'paint');q(f,x0+.08,x1-.08,zt+.1,z1-.08,-dp+.035,gl,'glass')
            for i in range(1,5):t=x0+(x1-x0)*i/5;q(f,t-.018,t+.018,zt+.1,z1-.08,-dp+.05,CREAM,'paint')
        else:q(f,x0,x1,zt,z1,-dp+.02,CREAM,'paint')
    else:
        q(f,x0,x1,z0,z1,-dp,gl,'glass');d=-dp+.02;zm=(z0+z1)/2
        for a,b,c,e in ((x0,x0+.06,z0,z1),(x1-.06,x1,z0,z1),(x0+.06,x1-.06,z1-.06,z1),(x0+.06,x1-.06,z0,z0+.09),(x0+.06,x1-.06,zm-.04,zm+.04)):q(f,a,b,c,e,d,CREAM,'paint')
        for i in (1,2,3):t=x0+(x1-x0)*i/4;q(f,t-.015,t+.015,zm+.04,z1-.06,d-.004,CREAM,'paint')
        t=zm+(z1-zm)/2;q(f,x0+.06,x1-.06,t-.015,t+.015,d+.004,CREAM,'paint')
    # casing round the opening, cream, a little proud
    for a,b,c,e in ((x0-.09,x0,z0,z1),(x1,x1+.09,z0,z1),(x0-.09,x1+.09,z1,z1+.1)):q(f,a,b,c,e,.022,CREAM,'paint')
    if not door:bx(f,x0-.13,x1+.13,0,.09,z0-.1,z0,CREAM2,'paint','blr')

def wall(f,L,z0,z1,color,ops=(),lod=0):
    """Brick wall with real holes; ops from W()."""
    ops=[o for o in ops if o['x0']>.05 and o['x1']<L-.05 and o['z0']>=z0-.01 and o['z1']<=z1-.05]
    if lod:
        q(f,0,L,z0,z1,0,color)
        for o in ops:q(f,o['x0']-.05,o['x1']+.05,o['z0'],o['z1'],.03,DOOR if o.get('door') else '#8d958f','glass')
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
    for k,(a,b,segs) in enumerate(runs):
        for s0,s1 in segs:q(f,a,b,s0,s1,0,color)
    for o in ops:window(f,o,color,lod)

def rail(f,x0,x1,d,z,h=1.0,step=1.0,ends=True):
    """Iron rail with crossed bars d metres out from the wall, from height z."""
    n=max(1,round((x1-x0)/step));xs=[x0+(x1-x0)*i/n for i in range(n+1)]
    bx(f,x0-.03,x1+.03,d-.03,d+.03,z+h-.05,z+h,IRON,'metal','')
    bx(f,x0-.06,x1+.06,d-.018,d+.018,z+.08,z+.12,IRON,'metal','')
    for x in xs:bx(f,x-.022,x+.022,d-.022,d+.022,z,z+h-.05,IRON,'metal','du')
    for a,b in zip(xs,xs[1:]):
        f.tube((a,-d,z+.12),(b,-d,z+h-.05),.012,n=3,slot='metal',color=IRON,caps=False)
        f.tube((b,-d-.02,z+.12),(a,-d-.02,z+h-.05),.012,n=3,slot='metal',color=IRON,caps=False)

def balcony(f,x,w,z,d=.75,h=1.0):
    bx(f,x-w/2,x+w/2,0,d,z-.16,z,STONE,'stone','b');rail(f,x-w/2+.06,x+w/2-.06,d-.06,z,h,.8)
    for s in (-1,1):
        t=x+s*(w/2-.06)
        for zz in (z+h-.03,z+.1):f.tube((t,0,zz),(t,-d+.06,zz),.02,n=4,slot='metal',color=IRON,caps=False)
        for p in ([(t-.06,0,z-.62),(t-.06,0,z-.16),(t-.06,-d+.15,z-.16)],[(t+.06,-d+.15,z-.16),(t+.06,0,z-.16),(t+.06,0,z-.62)]):f.poly(p,'metal',IRON)

def downpipe(f,x,z0,z1,d=.1):
    f.tube((x,-d,z0),(x,-d,z1),.055,n=5,slot='metal',color=PIPE,caps=False)
    bx(f,x-.15,x+.15,0,.26,z1-.04,z1+.22,PIPE,'metal','b')

def surround(f,x,w,z0,z1,d=.32):
    """Doorway frame: two cream pilasters, entablature and a little cornice."""
    for s in (-1,1):
        a,b=sorted((x+s*(w/2+.1),x+s*(w/2+.45)))
        bx(f,a,b,0,d*.55,z0,z1+.12,CREAM,'paint','bd');bx(f,a-.04,b+.04,0,d*.7,z0,z0+.3,CREAM2,'paint','bd')
        bx(f,a-.04,b+.04,0,d*.7,z1-.12,z1,CREAM2,'paint','b')
    bx(f,x-w/2-.55,x+w/2+.55,0,d*.7,z1+.12,z1+.42,CREAM,'paint','b')
    bx(f,x-w/2-.68,x+w/2+.68,0,d,z1+.42,z1+.56,CREAM2,'paint','b')

def lantern(f,x,z,d=.34):
    bx(f,x-.03,x+.03,0,d,z+.3,z+.34,IRON,'metal','b')
    bx(f,x-.08,x+.08,d-.09,d+.07,z-.1,z+.2,'#e3d6a8','lit_glass','')
    bx(f,x-.11,x+.11,d-.12,d+.1,z+.22,z+.3,IRON,'metal','')

def eave(f,x0,x1,z,lod=0):
    """Cream cornice with a dark gutter under the eave height z."""
    if lod:q(f,x0,x1,z-.34,z,.04,CREAM,'paint');return
    bx(f,x0,x1,0,.14,z-.36,z-.18,CREAM,'paint','bu');bx(f,x0,x1,0,.3,z-.18,z-.06,CREAM2,'paint','b')

def lunette(f,x,z0,r,n=8,d=.03):
    """Half-round louvre with a cream rim on a wall face."""
    P=[(x+r*math.cos(math.pi*i/n),z0+r*math.sin(math.pi*i/n)) for i in range(n+1)]
    f.poly([(a,-d,b) for a,b in P],'metal','#596066')
    O=[(x+(r+.14)*math.cos(math.pi*i/n),z0+(r+.14)*math.sin(math.pi*i/n)) for i in range(n+1)]
    for i in range(n):
        f.poly([(O[i][0],-d-.03,O[i][1]),(O[i+1][0],-d-.03,O[i+1][1]),(P[i+1][0],-d-.03,P[i+1][1]),(P[i][0],-d-.03,P[i][1])],'paint',CREAM)
    bx(f,x-r-.18,x+r+.18,0,d+.08,z0-.12,z0,CREAM,'paint','b')
    for k in range(1,4):
        zz=z0+r*k/4;hw=math.sqrt(r*r-(zz-z0)**2)-.05;q(f,x-hw,x+hw,zz-.03,zz+.03,d+.02,CREAM2,'paint')
