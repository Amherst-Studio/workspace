"""Shared parts of the brick halls of the Northeast area of UMass Amherst.

The window, wall, door and trim functions serve all four halls of this batch. `corner_hall` draws the L-shaped pair (Crabtree,
Leach), which are mirror images: it draws in the frame of Crabtree (u east of the long bar's axis, v north, z of Crabtree's
scan), and Leach is the same mesh mirrored in v and raised. Wall frame: x along the wall, -y outward, z up.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mesh import Mesh
from old_campus_common import face,q,bx,shade,offset,turned

NAME='cloud_umass_west_northeast_common';IDS=[]
BRICK='#945b53';BRICK2='#8b554e';CREAM='#dad4c0';CREAM2='#cbc5b2';SLATE='#70767a';SLATE2='#666c71';LEAD='#4c545c'
PIPE='#49535f';IRON='#232527';DOOR='#5d605e';CONC='#a5a095';GL=('#2c3a42','#3a474e','#313f48','#46525a');BLIND='#b9b7aa'

# ------------------------------------------------------------ openings
def W(x,z0,z1,w=1.17,**k):return dict(x0=x-w/2,x1=x+w/2,z0=z0,z1=z1,**k)

def window(f,o,wallcol):
    """Double-hung sash, twelve small panes in each, in a cream frame; glass .16 behind the brick face."""
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];dp=.16;h=int(abs(x0*13+z0*7));gl=o.get('glass',GL[h%4])
    for p in ([(x0,dp,z1),(x1,dp,z1),(x1,0,z1),(x0,0,z1)],[(x0,0,z0),(x1,0,z0),(x1,dp,z0),(x0,dp,z0)],
              [(x0,dp,z0),(x0,dp,z1),(x0,0,z1),(x0,0,z0)],[(x1,0,z0),(x1,0,z1),(x1,dp,z1),(x1,dp,z0)]):
        f.poly(p,'brick',shade(wallcol,.82))
    zm=(z0+z1)/2;d=-dp+.02
    q(f,x0,x1,z0,z1,-dp,gl,'glass')
    if x1-x0>1.8:                                                       # a pair of sashes: two windows and a post
        xm=(x0+x1)/2;pair(f,x0,xm-.06,z0,z1,d,h);pair(f,xm+.06,x1,z0,z1,d,h+1);q(f,xm-.06,xm+.06,z0,z1,d+.015,CREAM,'paint')
    else:pair(f,x0,x1,z0,z1,d,h)
    for a,b,c,e in ((x0-.09,x0,z0,z1),(x1,x1+.09,z0,z1),(x0-.09,x1+.09,z1,z1+.09)):q(f,a,b,c,e,.022,CREAM,'paint')
    bx(f,x0-.11,x1+.11,0,.08,z0-.1,z0,CREAM2,'paint','blr')

def pair(f,x0,x1,z0,z1,d,h):
    """One upper and one lower sash between x0 and x1."""
    zm=(z0+z1)/2
    if h%5<2:q(f,x0+.07,x1-.07,z1-(z1-z0)*(.2+.1*(h%3)),z1-.07,d-.012,BLIND,'paint')
    for a,b,c,e in ((x0,x0+.07,z0,z1),(x1-.07,x1,z0,z1),(x0+.07,x1-.07,z1-.07,z1),(x0+.07,x1-.07,z0,z0+.1),(x0+.07,x1-.07,zm-.04,zm+.04)):
        q(f,a,b,c,e,d,CREAM,'paint')
    for c,e in ((z0+.1,zm-.04),(zm+.04,z1-.07)):
        for i in (1,2,3):t=x0+.07+(x1-x0-.14)*i/4;q(f,t-.012,t+.012,c,e,d-.004,CREAM2,'paint')
        for i in (1,2):t=c+(e-c)*i/3;q(f,x0+.07,x1-.07,t-.012,t+.012,d+.004,CREAM2,'paint')

def door(f,o,wallcol):
    """Door with real leaves 2.1 m high, lights, handles, a transom of small panes and a cream frame."""
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];dp=.28;leaf=o.get('leaf',DOOR);zt=min(z1,z0+2.13)
    for p in ([(x0,dp,z1),(x1,dp,z1),(x1,0,z1),(x0,0,z1)],[(x0,0,z0),(x1,0,z0),(x1,dp,z0),(x0,dp,z0)],
              [(x0,dp,z0),(x0,dp,z1),(x0,0,z1),(x0,0,z0)],[(x1,0,z0),(x1,0,z1),(x1,dp,z1),(x1,dp,z0)]):
        f.poly(p,'paint',CREAM2)
    q(f,x0,x1,z0,z1,-dp,'#1d2226','glass');n=2 if x1-x0>1.3 else 1;w=(x1-x0)/n
    for i in range(n):
        a,b=x0+i*w+.012,x0+(i+1)*w-.012;d=-dp+.05;s=a+.14;t=b-.14;m=(a+b)/2
        for c,e,g,h in ((a,s,z0+.02,zt),(t,b,z0+.02,zt),(s,t,z0+.02,z0+1.0),(s,t,zt-.2,zt),(m-.05,m+.05,z0+1.0,zt-.2)):q(f,c,e,g,h,d,leaf,'paint')
        q(f,s,m-.05,z0+1.0,zt-.2,d-.025,'#3c4b54','glass');q(f,m+.05,t,z0+1.0,zt-.2,d-.025,'#3c4b54','glass')
        q(f,s+.06,t-.06,z0+.2,z0+.8,d+.012,shade(leaf,1.15),'paint')
        k=b-.11 if i==0 and n==2 else a+.07
        bx(f,k,k+.04,d,d+.07,z0+.95,z0+1.25,'#b09a5e','metal');bx(f,k,k+.04,d+.07,d+.09,z0+.93,z0+1.27,'#b09a5e','metal')
    if z1-zt>.15:
        q(f,x0,x1,zt,zt+.1,-dp+.06,CREAM,'paint');q(f,x0+.06,x1-.06,zt+.13,z1-.06,-dp+.02,GL[1],'glass')
        k=round((x1-x0)/.2)
        for i in range(1,k):t=x0+(x1-x0)*i/k;q(f,t-.015,t+.015,zt+.13,z1-.06,-dp+.04,CREAM,'paint')
    for a,b,c,e in ((x0-.14,x0,z0,z1),(x1,x1+.14,z0,z1),(x0-.14,x1+.14,z1,z1+.14)):q(f,a,b,c,e,.025,CREAM,'paint')

def grille(f,o,wallcol):
    """Window opening closed by a metal screen."""
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1']
    for p in ([(x0,.14,z1),(x1,.14,z1),(x1,0,z1),(x0,0,z1)],[(x0,0,z0),(x1,0,z0),(x1,.14,z0),(x0,.14,z0)],
              [(x0,.14,z0),(x0,.14,z1),(x0,0,z1),(x0,0,z0)],[(x1,0,z0),(x1,0,z1),(x1,.14,z1),(x1,.14,z0)]):f.poly(p,'brick',shade(wallcol,.82))
    q(f,x0,x1,z0,z1,-.14,'#8d9092','metal')
    for i in range(1,8):t=x0+(x1-x0)*i/8;q(f,t-.012,t+.012,z0,z1,-.12,'#5d6265','metal')
    for i in range(1,6):t=z0+(z1-z0)*i/6;q(f,x0,x1,t-.012,t+.012,-.11,'#5d6265','metal')
    for a,b,c,e in ((x0-.09,x0,z0,z1),(x1,x1+.09,z0,z1),(x0-.09,x1+.09,z1,z1+.09),(x0-.09,x1+.09,z0-.09,z0)):q(f,a,b,c,e,.022,CREAM,'paint')

def wall(f,L,z0,z1,color,ops=(),lod=0):
    """Brick wall with real holes for the openings."""
    if lod:
        q(f,0,L,z0,z1,0,color)
        for o in ops:q(f,o['x0']-.06,o['x1']+.06,o['z0'],o['z1'],.03,DOOR if o.get('door') else '#7d8481','glass')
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
        for s0,s1 in segs:q(f,a,b,s0,s1,0,color)
    for o in ops:(door if o.get('door') else grille if o.get('grille') else window)(f,o,color)

# ------------------------------------------------------------ trim
def belt(f,L,ops,z0,z1,d,color,slot='brick'):
    """Raised course, stopping at the openings."""
    t=0
    for a,b in sorted((o['x0']-.14,o['x1']+.14) for o in ops if o['z0']-.1<z1 and o['z1']+.14>z0)+[(L,L)]:
        if a-t>.1:bx(f,t,a,0,d,z0,z1,color,slot,'b')
        t=max(t,b)

def ring(m,pts,profile,slot,color):
    """Moulding run round a counter-clockwise outline with mitred corners; profile = [(outward, z), ...] from bottom to top."""
    for (d0,a),(d1,b) in zip(profile,profile[1:]):
        P,Q=offset(pts,d0),offset(pts,d1)
        for i in range(len(pts)):
            j=(i+1)%len(pts);m.poly([(*P[i],a),(*P[j],a),(*Q[j],b),(*Q[i],b)],slot,color)

def downpipe(f,x,z0,z1,d=.12):
    f.tube((x,-d,z0+.25),(x,-d,z1-.3),.05,n=5,slot='metal',color=PIPE,caps=False)
    f.tube((x,-d,z1-.3),(x,-d-.22,z1),.05,n=5,slot='metal',color=PIPE,caps=False)
    f.tube((x,-d,z0+.25),(x,-d-.22,z0+.05),.05,n=5,slot='metal',color=PIPE,caps=True)

def lamp(f,x,z,d=.24):
    bx(f,x-.03,x+.03,0,d,z+.26,z+.3,IRON,'metal','b')
    bx(f,x-.09,x+.09,d-.1,d+.08,z-.08,z+.18,'#e3d6a8','lit_glass','');bx(f,x-.12,x+.12,d-.13,d+.11,z+.18,z+.27,IRON,'metal','')

def surround(f,x,w,z0,z1,d=.3):
    """Cream pilasters, frieze and cornice round a doorway."""
    for s in (-1,1):
        a,b=sorted((x+s*(w/2+.14),x+s*(w/2+.42)))
        bx(f,a,b,0,d*.5,z0+.28,z1+.06,CREAM,'paint','bd');bx(f,a-.04,b+.04,0,d*.66,z0,z0+.28,CREAM2,'paint','bd')
        bx(f,a-.04,b+.04,0,d*.66,z1+.06,z1+.16,CREAM2,'paint','b')
    bx(f,x-w/2-.5,x+w/2+.5,0,d*.6,z1+.16,z1+.38,CREAM,'paint','b')
    bx(f,x-w/2-.64,x+w/2+.64,0,d,z1+.38,z1+.48,CREAM2,'paint','b')

def rails(f,pts,h=1.0,step=1.5,r=.026):
    """Black iron rail along points (x, d outward, z of the floor under it): posts, top and middle bar."""
    for (x0,d0,z0),(x1,d1,z1) in zip(pts,pts[1:]):
        L=math.hypot(x1-x0,d1-d0);n=max(1,round(L/step))
        for k in (h,h*.55,h*.14):f.tube((x0,-d0,z0+k),(x1,-d1,z1+k),r,n=4,slot='metal',color=IRON,caps=False)
        for i in range(0 if (x0,d0,z0)==tuple(pts[0]) else 1,n+1):
            t=i/n;x,d,z=x0+(x1-x0)*t,d0+(d1-d0)*t,z0+(z1-z0)*t
            f.tube((x,-d,z),(x,-d,z+h+.03),r*1.2,n=4,slot='metal',color=IRON,caps=True)

def lunette(f,x,z0,r,lod=0):
    """Half-round attic window with radiating bars in a cream rim."""
    n=10;P=lambda R,i:(x+R*math.cos(math.pi*i/n),z0+R*math.sin(math.pi*i/n))
    f.poly([(a,-.015,b) for a,b in (P(r,i) for i in range(n+1))],'glass',GL[1])
    for i in range(n):
        a,b,c,d=P(r,i),P(r+.13,i),P(r+.13,i+1),P(r,i+1)
        f.poly([(a[0],-.06,a[1]),(b[0],-.06,b[1]),(c[0],-.06,c[1]),(d[0],-.06,d[1])],'paint',CREAM)
    bx(f,x-r-.2,x+r+.2,0,.1,z0-.12,z0,CREAM,'paint','b')
    if lod:return
    for i in (2,4,5,6,8):
        a=P(r*.98,i);ux,uz=a[0]-x,a[1]-z0;l=math.hypot(ux,uz);px,pz=-uz/l*.018,ux/l*.018
        f.poly([(x+px,-.035,z0+pz),(x-px,-.035,z0-pz),(a[0]-px,-.035,a[1]-pz),(a[0]+px,-.035,a[1]+pz)],'paint',CREAM)
    for i in range(n):
        a,b,c,d=P(r*.42,i),P(r*.42+.035,i),P(r*.42+.035,i+1),P(r*.42,i+1)
        f.poly([(a[0],-.04,a[1]),(b[0],-.04,b[1]),(c[0],-.04,c[1]),(d[0],-.04,d[1])],'paint',CREAM)

def raking(f,L,ze,zr,over,d,lod=0):
    """Cream raking cornice of a pediment over a wall of length L: roof edge from (-over, ze) to (L/2, zr), d out from the wall."""
    for (x0,a),(x1,b) in (((-over,ze),(L/2,zr)),((L/2,zr),(L+over,ze))):
        f.poly([(x0,-d,a-.3),(x1,-d,b-.3),(x1,-d,b),(x0,-d,a)],'paint',CREAM)
        if lod:continue
        f.poly([(x0,-d,a-.3),(x0,0,a-.3),(x1,0,b-.3),(x1,-d,b-.3)],'paint',CREAM2)
        f.poly([(x0,-.08,a-.45),(x1,-.08,b-.45),(x1,-.08,b-.3),(x0,-.08,a-.3)],'paint',CREAM2)
        f.poly([(x0,-d-.03,a-.02),(x1,-d-.03,b-.02),(x1,-d-.03,b+.05),(x0,-d-.03,a+.05)],'metal',LEAD)

# ------------------------------------------------------------ ground
def ground_of(samples):
    """samples (u, v, z) round the building; -> height at (u, v), the mean of the nearest ones."""
    def g(u,v):
        near=sorted((math.hypot(u-a,v-b),c) for a,b,c in samples)[:3]
        if near[0][0]<.05:return near[0][1]
        return sum(c/d**2 for d,c in near)/sum(1/d**2 for d,c in near)
    return g

# ------------------------------------------------------------ the L-shaped pair
UE,UW,US=8.11,-4.02,-16.86                  # east wall, inner (west) wall of the long bar, west end of the short bar
VS,VM,VN=-15.49,-3.34,23.0                  # south wall, inner wall of the short bar, north end
RU,RV=2.045,-9.415                          # ridges
ZR,ZW=15.34,12.0                            # ridge, roof at the wall face
SL=(ZR-ZW)/(UE-RU);OV=.42;ZE=ZW-OV*SL
SILL=(-.25,2.25,4.8,7.3,9.75);HIGH=(1.45,1.65,1.7,1.7,1.45)
VC,PW,ZP=11.0,5.5,15.02                     # cross gable over the entrance: centre, half width, ridge
WU,WS,WN,WZ=13.71,-10.64,-.17,4.67          # low wing: east wall, south, north, roof
TU,TS,TN=11.2,-.17,15.7                     # entrance terrace
OUTLINE=[(US,VS),(UE,VS),(UE,VN),(UW,VN),(UW,VM),(US,VM)]

def corner_hall(m,lod,g,deck,sdoor=2.75,pipe=6.85):
    """g(u,v) ground height in this frame, deck = height of the entrance terrace and door, sdoor = where the door of the
    south face stands (u), pipe = the downpipe beside the outer corner of that face."""
    def side(p0,p1,cols,doors=(),extra=None,plinth=True,col=BRICK,zt=11.6,skip=None,gap=()):
        L=math.dist(p0,p1)
        def gz(x):x=min(L,max(0,x));return g(p0[0]+(p1[0]-p0[0])*x/L,p0[1]+(p1[1]-p0[1])*x/L)
        ops=[]
        for x,rows,w,*kind in cols:
            for r in rows:
                a,b=SILL[r],SILL[r]+HIGH[r]
                if a<gz(x)+.1:continue
                if any(abs(x-d[0])<(w+d[1])/2+.2 and a<d[3]+.3 and b>d[2]-.2 for d in doors):continue
                if skip and skip(x,r):continue
                o=W(x,a,b,w)
                if kind and r==0:o['grille']=True
                ops.append(o)
        ops+=[W(x,a,b,w,door=True) for x,w,a,b in doors]
        def fn(f,L):
            low=min(gz(L*i/12) for i in range(13))-.5
            wall(f,L,low,ZW,col,ops,lod)
            if not lod:
                stop=ops+[W((a+b)/2,0,9,b-a) for a,b in gap]
                if plinth:belt(f,L,stop,1.95,2.14,.07,shade(col,1.06))
                belt(f,L,stop,4.2,4.36,.05,shade(col,1.07))
            if extra:extra(f,L,gz)
            for i,(x,y,z) in enumerate(f.v):f.v[i]=(x,y,max(z,gz(x)-1.2))
        face(m,p0,p1,fn)
    ALL=(0,1,2,3,4)
    def wide(x,n):                              # a window of the lower two floors may be a pair
        return [(x,(0,1),2.3 if n else 1.17),(x,(2,3,4),1.17)]
    # ---- south face of the short bar: three groups of three windows, a door, areaway grates
    X=[u-US for u in (-13.8,-11.5,-9.25,-6.3,-4.4,-2.5,.45,2.7,5.0)];xd=sdoor-US
    zd=g(sdoor,VS)+.05
    if zd>.3:zd=max(zd,1.55)
    def south(f,L,gz):
        for u in (-15.75,-7.9,-.9,pipe):downpipe(f,u-US,gz(u-US),11.6)
        if lod:return
        lamp(f,xd-1.15,zd+2.3);bx(f,xd-1.3,xd-1.0,0,.16,zd+.8,zd+1.1,IRON,'metal','b')
        low=gz(xd);bx(f,xd-.85,xd+.85,0,.9,low-.4,max(zd,low+.04),CONC,'concrete','bd')
        rails(f,[(xd+.78,.12,zd),(xd+.78,.85,zd)],.95)
        for u in (.4,6.0):
            if gz(u-US)<.3:continue
            x=u-US;z=gz(x);bx(f,x-.75,x+.75,0,.55,z-.3,z+.07,CONC,'concrete','bd');bx(f,x-.65,x+.65,.06,.49,z+.07,z+.09,'#2c2e2f','metal','bd')
    side((US,VS),(UE,VS),[(x,ALL,1.17) for x in X],[(xd,1.12,zd,zd+2.5)],south)
    # ---- east face: chimney side, then the pavilion with the entrance
    E=lambda v:v-VS
    xc=E(VC);zd2=deck
    cols=[(E(v),ALL,1.17) for v in (-13.0,-9.7,-6.5,-2.35,.75,3.9,6.8,8.9,13.1,15.2,18.7,21.2)]+[(xc,(2,3,4),1.17)]
    def east(f,L,gz):
        for v in (-14.9,5.2,16.9,22.6):downpipe(f,E(v),gz(E(v)),11.6)
        if lod:
            q(f,xc-1.3,xc+1.3,zd2+2.35,zd2+2.83,.2,CREAM,'paint');return
        surround(f,xc,1.7,zd2,zd2+2.34)
        lamp(f,xc-1.06,zd2+1.8,.3);lamp(f,xc+1.06,zd2+1.8,.3)
        bx(f,xc+1.0,xc+1.12,.15,.2,zd2+1.05,zd2+1.4,'#8f9496','metal','b')      # card reader
    side((UE,VS),(UE,VN),cols,[(xc,1.7,zd2,zd2+2.45)],east,skip=lambda x,r:r<1 and VS+x<WN+.3,gap=((xc-1.36,xc+1.36),))
    # ---- north end of the long bar (pediment, service door)
    L=UE-UW;three=(L/2-3.1,L/2,L/2+3.1);zn=g((UE+UW)/2,VN)+.12
    def north(f,L,gz):
        for x in (.35,L-.35):downpipe(f,x,gz(x),11.6)
        if lod:return
        lamp(f,L/2+1.0,zn+1.9);bx(f,L/2-.9,L/2+.9,0,.9,gz(L/2)-.4,zn,CONC,'concrete','bd')
    side((UE,VN),(UW,VN),[(x,ALL,1.17) for x in three],[(L/2,1.12,zn,zn+2.45)],north,col=BRICK2)
    # ---- inner face of the long bar, door beside the inner corner
    L=VN-VM;d=[1.6+2.75*i for i in range(9)];zc=g(UW,VM+1.7)+.1
    cols=[]
    for i,t in enumerate(d):cols+=wide(L-t,i in (2,4,6))
    def inner(f,L,gz):
        for t in (.25,L-11.23,L-2.98):downpipe(f,t,gz(t),11.6)
        if lod:return
        x=L-d[0];lamp(f,x,zc+2.7,.2);bx(f,x-.85,x+.85,0,.8,gz(x)-.4,zc,CONC,'concrete','bd')
    side((UW,VN),(UW,VM),cols,[(L-d[0],1.12,zc,zc+2.4)],inner)
    # ---- inner face of the short bar
    L=UW-US
    cols=[(t,(0,1,2,3,4) if i<2 else (1,2,3,4),1.17) for i,t in enumerate((1.6,4.6,7.6,10.8))]
    side((UW,VM),(US,VM),cols,col=BRICK2)
    # ---- west end of the short bar: door, screened openings, railing along the walk
    L=VM-VS;three=(L/2-3.1,L/2,L/2+3.1);zw=g(US,(VM+VS)/2)+.1
    def west(f,L,gz):
        for x in (.3,L-.3):downpipe(f,x,gz(x),11.6)
        if lod:return
        lamp(f,L/2-.95,zw+2.0)
        for x,z in ((L/2-1.55,1.2),(L/2+1.55,1.15),(L/2+1.0,8.4)):
            bx(f,x-.3,x+.3,0,.28,z,z+.42,'#9a9c98','metal','b');q(f,x-.22,x+.22,z+.08,z+.34,.29,'#4c5052','metal')
        rails(f,[(.3,1.5,gz(.3)),(L/2,1.5,gz(L/2)),(L-.3,1.5,gz(L-.3))],1.05,1.9)
    side((US,VM),(US,VS),[(three[0],ALL,1.17,'g'),(three[1],(1,2,3,4),1.17),(three[2],ALL,1.17,'g')],[(L/2,1.12,zw,zw+2.4)],west)
    gables(m,lod)
    ring(m,OUTLINE,[(0,11.4),(.07,11.42),(.09,11.56),(.22,11.6),(.34,11.66),(.36,11.76),(0,11.78)],'paint',CREAM)
    roof(m,lod);chimney(m,lod);wing(m,lod,g);terrace(m,lod,g,deck)

def gables(m,lod):
    for p0,p1 in (((UE,VN),(UW,VN)),((US,VM),(US,VS))):
        def fn(f,L):
            f.poly([(0,0,ZW),(L,0,ZW),(L/2,0,ZR-.05)],'brick',BRICK)
            raking(f,L,ZE,ZR,OV,.34,lod);lunette(f,L/2,12.45,.6,lod)
        face(m,p0,p1,fn)
    def fn(f,L):
        x=L/2;top=ZP-.05
        f.poly([(x-PW,0,ZW),(x+PW,0,ZW),(x,0,top)],'brick',BRICK)
        h=(ZP-ZE)/SL
        g=Mesh();raking(g,2*PW,ZE,ZP,h-PW,.4,lod);f.add(g,at=(x-PW,0,0))
        lunette(f,x,12.45,.62,lod)
    face(m,(UE,VC-PW),(UE,VC+PW),fn)

def up(m,pts,slot,col):
    n=0
    for i in range(len(pts)):
        a,b=pts[i],pts[(i+1)%len(pts)];n+=a[0]*b[1]-b[0]*a[1]
    m.poly(pts if n>0 else pts[::-1],slot,col)

def roof(m,lod):
    E,So,Nv,Wi,Ws,Mv=UE+OV,VS-OV,VN+.41,UW-OV,US-.41,VM+OV
    hip=(RU,RV,ZR)
    up(m,[(E,So,ZE),(E,Nv,ZE),(RU,Nv,ZR),hip],'roof_slate',SLATE)
    up(m,[(Ws,So,ZE),(E,So,ZE),hip,(Ws,RV,ZR)],'roof_slate',SLATE2)
    up(m,[(Ws,RV,ZR),hip,(Wi,Mv,ZE),(Ws,Mv,ZE)],'roof_slate',SLATE)
    up(m,[hip,(RU,Nv,ZR),(Wi,Nv,ZE),(Wi,Mv,ZE)],'roof_slate',SLATE2)
    half=(ZP-ZE)/SL;ui=RU+(ZR-ZP)/SL
    for s in (-1,1):up(m,[(E,VC+s*half,ZE),(E,VC,ZP),(ui,VC,ZP)],'roof_slate',SLATE2 if s<0 else SLATE)
    if lod:return
    for a,b in ((hip,(RU,Nv,ZR)),(hip,(Ws,RV,ZR)),(hip,(E,So,ZE)),((E,VC,ZP),(ui,VC,ZP))):
        m.tube((a[0],a[1],a[2]+.03),(b[0],b[1],b[2]+.03),.07,n=5,slot='metal',color=LEAD)
    for s in (-1,1):m.tube((E,VC+s*half,ZE+.04),(ui,VC,ZP+.03),.07,n=4,slot='metal',color='#a7abad',caps=False)
    # gutter along the eaves
    for a,b in (((E,So),(E,VC-half)),((E,VC+half),(E,Nv)),((Ws,So),(E,So)),((Wi,Mv),(Ws,Mv)),((Wi,Nv),(Wi,Mv))):
        m.tube((*a,ZE-.04),(*b,ZE-.04),.06,n=5,slot='metal',color=LEAD)
    # louvred vent box on the south slope, and two pipes
    u0,u1,v0,v1,z0,z1=-1.5,.1,-12.1,-9.9,13.3,14.75
    m.box(u0,u1,v0,v1,z0,z1,'metal','#565d66','d');m.box(u0-.1,u1+.1,v0-.1,v1+.1,z1,z1+.1,'metal','#6a727a','')
    for i in range(6):m.box(u0+.1,u1-.1,v0-.04,v0-.012,z0+.62+i*.12,z0+.68+i*.12,'metal','#2a2e32','b')
    for u,v,z in ((-3.4,-12.4,13.6),(5.2,7.0,13.6),(5.0,19.0,13.7)):
        m.tube((u,v,z-.2),(u,v,z+.75),.09,n=6,slot='metal',color='#5a5450')

def chimney(m,lod):
    u0,u1,v0,v1=7.2,8.66,-5.5,-3.5
    m.box(u0,u1,v0,v1,WZ-.1,16.55,'brick',BRICK2,'d')
    m.box(u0-.07,u1+.07,v0-.07,v1+.07,16.55,16.68,'concrete','#77736b','')
    if not lod:m.box(u0+.2,u1-.2,v0+.3,v1-.3,16.68,16.86,'metal','#35373a','d')

def wing(m,lod,g):
    """Low flat-roofed wing in the outer corner, with a railed terrace on top."""
    def side(p0,p1,cols):
        L=math.dist(p0,p1)
        def gz(x):x=min(L,max(0,x));return g(p0[0]+(p1[0]-p0[0])*x/L,p0[1]+(p1[1]-p0[1])*x/L)
        ops=[]
        for x,w in cols:
            if gz(x)<-.35:ops.append(W(x,-.15,.85,min(w,1.17)))
            if gz(x)<1.9:ops.append(W(x,2.0,3.85,w))
        def fn(f,L):
            wall(f,L,min(gz(0),gz(L),gz(L/2))-.5,WZ-.3,BRICK,ops,lod)
            q(f,0,L,WZ-.3,WZ,.02,CREAM,'paint')
            if not lod:
                bx(f,0,L,0,.12,WZ-.08,WZ+.06,CREAM2,'paint','blr')
                for o in ops:
                    if o['x1']-o['x0']>2:
                        for t in (1,2):x=o['x0']+(o['x1']-o['x0'])*t/3;q(f,x-.06,x+.06,o['z0'],o['z1'],-.12,CREAM,'paint')
                x=.3
                downpipe(f,x,gz(x),WZ-.1)
        face(m,p0,p1,fn)
    L=WN-WS
    side((UE,WS),(WU,WS),[(1.5,1.17),(3.9,1.17)])
    side((WU,WS),(WU,WN),[(1.8,1.17),(L/2,3.0),(L-1.8,1.17)])
    side((WU,WN),(UE,WN),[(2.8,1.17)])
    up(m,[(UE,WS,WZ),(WU,WS,WZ),(WU,WN,WZ),(UE,WN,WZ)],'roof_membrane','#5f6062')
    if lod:return
    pts=[(UE+.1,WS+.12),(WU-.12,WS+.12),(WU-.12,WN-.12),(UE+.1,WN-.12)]
    for a,b in zip(pts,pts[1:]):
        L=math.dist(a,b);n=max(1,round(L/1.3));P=lambda t:(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
        for z in (WZ+1.08,WZ+.9,WZ+.16):m.tube((*a,z),(*b,z),.028,n=4,slot='metal',color=IRON,caps=False)
        for i in range(0 if a==pts[0] else 1,n+1):m.tube((*P(i/n),WZ),(*P(i/n),WZ+1.12),.035,n=4,slot='metal',color=IRON)
        for i in range(n):
            for k in range(1,6):
                t=(i+k/6)/n;m.tube((*P(t),WZ+.16),(*P(t),WZ+.9),.012,n=3,slot='metal',color=IRON,caps=False)

def terrace(m,lod,g,deck):
    """Paved terrace to the entrance, its rail, and the steps off it."""
    low=min(g(TU,v) for v in (0,4,8,12,15))-.3
    m.box(UE,TU,TS+.01,TN,low,deck,'concrete',CONC,'ld')
    if lod:return
    zg=g(TU+.5,VC);n=max(1,round((deck-zg)/.17));h=(deck-zg)/n
    for i in range(1,n+1):
        m.box(TU+.3*(i-1),TU+.3*i,VC-1.7,VC+1.7,zg-.3,deck-h*i+.02,'concrete',CONC if i%2 else '#b4ae9f','ld')
    def rail(a,b,za=deck,zb=deck):
        L=math.dist(a,b);k=max(1,round(L/1.5))
        for z in (1.0,.6):m.tube((a[0],a[1],za+z),(b[0],b[1],zb+z),.028,n=4,slot='metal',color=IRON,caps=False)
        for i in range(k+1):
            t=i/k;p=(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t);z=za+(zb-za)*t
            m.tube((*p,z),(*p,z+1.03),.033,n=4,slot='metal',color=IRON)
    u=TU-.08
    rail((u,TS+.12),(u,VC-1.75));rail((u,VC+1.75),(u,TN-.1));rail((UE+.15,TN-.1),(u-.2,TN-.1))
    for v in (VC-1.62,VC+1.62):rail((u+.05,v),(TU+.3*n-.05,v),deck,zg)
    # bicycle hoops by the wing
    for i in range(7):
        v=1.0+i*.55;z=g(TU+1.2,v)
        for a,b in (((TU+.8,v,z-.1),(TU+.8,v,z+.8)),((TU+.8,v,z+.8),(TU+1.55,v,z+.8)),((TU+1.55,v,z+.8),(TU+1.55,v,z-.1))):
            m.tube(a,b,.03,n=4,slot='metal',color=IRON,caps=False)

def place(src,m,mirror,dz,M=.02):
    """Copy the drawing into m, mirrored north for south (v -> M - v) and raised by dz."""
    i=len(m.v)
    for x,y,z in src.v:m.v.append((x,M-y if mirror else y,z+dz))
    for idx,sl,co,sm in src.f:m.f.append((tuple(k+i for k in (idx[::-1] if mirror else idx)),sl,co,sm))

LETTERS={'L':[(0,1,0,0),(0,0,.6,0)],'E':[(0,0,0,1),(0,1,.62,1),(0,.5,.5,.5),(0,0,.62,0)],'A':[(0,0,.33,1),(.33,1,.66,0),(.13,.36,.53,.36)],
         'C':[(.62,.85,.42,1),(.42,1,.16,1),(.16,1,0,.78),(0,.78,0,.22),(0,.22,.16,0),(.16,0,.42,0),(.42,0,.62,.15)],
         'H':[(0,0,0,1),(.62,0,.62,1),(0,.5,.62,.5)]}
def banner(m,name,u,v,z0,z1,lod):
    """Blue hall banner on a wall facing +v, its name read from the top down, as photographed."""
    def fn(f,L):
        bx(f,0,.8,.14,.17,z0,z1,'#1f3a86','paint','')
        for z in (z0+.04,z1-.04):f.tube((-.06,-.155,z),(.86,-.155,z),.018,n=4,slot='metal',color=IRON)
        for x in (.02,.78):
            for z in (z0+.04,z1-.04):f.tube((x,0,z),(x,-.15,z),.015,n=3,slot='metal',color=IRON,caps=False)
        if lod:return
        h=.36;step=(z1-z0-.5)/len(name);top=z1-.3
        for i,c in enumerate(name):
            for k,(a,b,e,g) in enumerate(LETTERS[c]):
                p=(.4-h/2+b*h,top-i*step-a*h*.8);r=(.4-h/2+g*h,top-i*step-e*h*.8)
                dx,dz=r[0]-p[0],r[1]-p[1];l=math.hypot(dx,dz);dx,dz=dx/l*.026,dz/l*.026;d=-.175-.003*k
                f.poly([(p[0]-dx+dz,d,p[1]-dz-dx),(r[0]+dx+dz,d,r[1]+dz-dx),(r[0]+dx-dz,d,r[1]+dz+dx),(p[0]-dx-dz,d,p[1]-dz+dx)],'paint','#e9e9ee')
    face(m,(u+.8,v),(u,v),fn)
