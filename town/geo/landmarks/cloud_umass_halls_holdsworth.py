"""Holdsworth Hall, UMass Amherst, toa-3504: the natural resources building of 1963, a long three-storey brick bar bent in the middle.

MEASURED (2015 public laser scan): roof 13.35 m, parapet 13.75; three rooftop plant houses to 16.3 to 16.65 (their plans from the
 scan); the bridge deck at 5.4 m to the east door; the ground (heights in the model are those of the scan).
MEASURED (record): the outline with its two bends.
FOUND (a 2012 retrofit report on the university's ScholarWorks, looked at: its text, two photographs of about 1963, one later photograph
 of the west front, a window drawing and the original elevations): built 1961 to 1963 by M.A. Dyer Company; red brick; three storeys;
 wide windows of four lights in pale surrounds, 4.3 x 2.27 m, the vent at the top of the outer lights and at the foot of the middle
 ones; window air conditioners; a concrete base; west front: glazed middle bay with two curved balconies and their rails, door with
 steps and rails, the name above; east front: three tall framed windows at the bend, the door on the second floor reached by a bridge
 (its old canopy roof is gone), stair bays with small square windows and curved hoods over the doors; barrel-roofed plant houses; overhead and
 steel doors at the ends.
INFERRED: storeys of 3.8 m; window positions along each half from the small elevation drawing; heights of bay parts and balconies.
MADE UP: both end walls, door places there, which windows have air conditioners, lamps, vents, the plant houses' cladding, the bridge
 past 6 m from the wall (cut off there).
SEAT: the model keeps the heights of the scan; the ground file (raised 0) reads 0.77 m lower, so the seat is -0.77.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import face,q,bx,shade,bays
from letters import sign

NAME='cloud_umass_halls_holdsworth';IDS=['toa-3504'];SEAT={'toa-3504':-.77}
BRICK='#885244';BRICK2='#844f41';CREAM='#d6cfbc';CREAM2='#c5bea9';FRAME='#d9d8cf';BASE='#77736b';BASE2='#6b6861';COPE='#67635f'
GLW=('#6f7d79','#77847f','#67746f');GLE=('#34444a','#3c4c52','#2e3d43');CLAD='#5b4d46';CLAD2='#4d413b';MEMB='#77756f';CONC='#a5a197'
IRON='#2b2c2e';WHITE='#d5d3ca';DECK=13.35;TOP=13.75;SILL=(2.6,6.4,10.2);WH=2.25;PL=1.45
RING=[(8.88,-9.39),(12.53,-2.0),(23.63,38.57),(7.33,43.01),(-3.75,2.6),(-5.69,-.78),(-30.42,-31.35),(-17.35,-41.92)]

def interp(x,pts):
    if x<=pts[0][0]:return pts[0][1]
    for (a,u),(b,v) in zip(pts,pts[1:]):
        if x<=b:return u+(v-u)*(x-a)/(b-a)
    return pts[-1][1]

def ground(x,y):
    """Scanned ground round the building (record coordinates)."""
    if x>interp(y,[(-37,-23.9),(-3,3.4),(41,15.5)]):return interp(y,[(-42,.1),(-9,1.1),(-2,1.0),(38,.2)])
    return interp(y,[(-42,0),(-31,.0),(-1,.5),(43,.45)])

# ------------------------------------------------------------ windows
def lights(f,x,z0,w,h,n,lod,k,east,d=.1,surround=True,ac=False):
    """A wide metal window of n lights in a pale surround; the reveal reaches d back."""
    a,c,z1=x-w/2,x+w/2,z0+h;G=GLE if east else GLW
    if lod:q(f,a,c,z0,z1,.03,'#aeb2aa' if not east else '#8d9693','glass');return
    for p in ([(a,d,z1),(c,d,z1),(c,0,z1),(a,0,z1)],[(a,0,z0),(c,0,z0),(c,d,z0),(a,d,z0)],
              [(a,d,z0),(a,d,z1),(a,0,z1),(a,0,z0)],[(c,0,z0),(c,0,z1),(c,d,z1),(c,d,z0)]):f.poly(p,'concrete',CREAM2)
    q(f,a,c,z0,z1,-d,G[k%3],'glass');e=-d+.02;lw=w/n
    for p in ((a,a+.05,z0,z1),(c-.05,c,z0,z1),(a+.05,c-.05,z1-.05,z1),(a+.05,c-.05,z0,z0+.06)):q(f,*p,e,FRAME,'metal')
    for i in range(1,n):t=a+lw*i;q(f,t-.035,t+.035,z0+.06,z1-.05,e+.006,FRAME,'metal')
    for i in range(n):
        s,t=a+lw*i+.04,a+lw*(i+1)-.04;zt=z1-.45 if i in (0,n-1) else z0+.5
        q(f,s,t,zt-.025,zt+.025,e+.012,FRAME,'metal')
    if surround:                                                  # the pale frame standing a little proud of the brick
        for p in ((a-.11,a,z0,z1),(c,c+.11,z0,z1),(a-.11,c+.11,z1,z1+.11),(a-.11,c+.11,z0-.11,z0)):q(f,*p,.045,CREAM,'concrete')
        bx(f,a-.14,c+.14,0,.1,z0-.16,z0-.11,CREAM2,'concrete','b')
    if ac:
        s=a+lw*min(n-1,1+k%2)+(lw-.66)/2;bx(f,s,s+.66,-d+.03,.24,z0+.06,z0+.5,'#c9c8c0','metal','b')
        for j in range(3):q(f,s+.06,s+.6,z0+.14+j*.1,z0+.18+j*.1,.246,'#6d6f6c','metal')

def brickface(f,L,color,holes,lod,gz,z0=PL,z1=TOP):
    """Brick from the concrete base to the parapet with real holes (x0,x1,z0,z1)."""
    if lod:holes=[]
    cuts=sorted({0,L,*[h[0] for h in holes],*[h[1] for h in holes]})
    for a,b in zip(cuts,cuts[1:]):
        if b-a<.002:continue
        z=z0;segs=[]
        for h in sorted((h for h in holes if h[0]<a+.001 and h[1]>b-.001),key=lambda h:h[2]):
            if h[2]>z+.002:segs.append((z,h[2]))
            z=max(z,h[3])
        if z1>z+.002:segs.append((z,z1))
        for s0,s1 in segs:q(f,a,b,s0,s1,0,color)

def base(f,L,lod,gz,gaps=()):
    """Ribbed concrete base down to the ground; gaps (x0,x1) stay open for doors."""
    n=max(1,int(L/(8 if lod else 3)));cuts=sorted({0,L,*[L*i/n for i in range(1,n)],*[v for g in gaps for v in g]})
    for a,b in zip(cuts,cuts[1:]):
        if b-a<.01 or any(a>=g[0]-.001 and b<=g[1]+.001 for g in gaps):continue
        f.poly([(a,-.04,gz(a)-.8),(b,-.04,gz(b)-.8),(b,-.04,PL),(a,-.04,PL)],'concrete',BASE)
        if lod:continue
        t=a+.2
        while t<b-.1:
            zz=max(gz(t)-.2,0-.2);bx(f,t-.04,t+.04,.04,.07,zz,PL-.12,BASE2,'concrete','bd');t+=.42
    if not lod:
        t=0
        for g in sorted(gaps)+[(L,L)]:
            if g[0]-t>.05:bx(f,t,g[0],0,.09,PL-.06,PL+.05,CREAM2,'concrete','b')
            t=g[1]

def parapet(f,L,lod):
    bx(f,0,L,-.02,.07,TOP,TOP+.1,COPE,'metal','bd' if not lod else 'bdlr')
    if lod:return
    f.poly([(0,.3,DECK),(0,.3,TOP),(L,.3,TOP),(L,.3,DECK)],'brick',shade(BRICK,.9))
    f.poly([(0,0,TOP),(L,0,TOP),(L,.3,TOP),(0,.3,TOP)],'metal',COPE)

def wallgz(p0,p1):
    L=math.dist(p0,p1)
    def gz(x):
        t=min(1,max(0,x/L))
        return ground(p0[0]+(p1[0]-p0[0])*t+(p1[1]-p0[1])/L*.4,p0[1]+(p1[1]-p0[1])*t-(p1[0]-p0[0])/L*.4)
    return gz

def wall(m,p0,p1,lod,fn):
    gz=wallgz(p0,p1)
    def draw(f,L):fn(f,L,gz);parapet(f,L,lod)
    face(m,p0,p1,draw)

# ------------------------------------------------------------ the long walls
WEST=[(3.6,3.2,3),(8.0,4.31,4),(12.85,4.31,4),(17.7,4.31,4),(22.55,4.31,4),(27.4,4.31,4),(32.25,4.31,4),(36.7,3.2,3)]
EAST=[(2.7,3.2,3),(6.15,2.4,2),(8.75,1.3,1),(15.9,3.3,3),(20.3,4.31,4),(25.2,4.31,4),(30.1,4.31,4),(34.7,3.3,3)]
STAIR=11.4

def westhalf(m,p0,p1,end0,lod):
    """One half of the west front; end0: the outer end is at p0."""
    def fn(f,L,gz):
        X=lambda s:s if end0 else L-s
        W=[(X(s),w,n,i,r) for i,(s,w,n) in enumerate(WEST) for r in range(3)]
        brickface(f,L,BRICK,[(x-w/2,x+w/2,SILL[r],SILL[r]+WH) for x,w,n,i,r in W],lod,gz)
        for x,w,n,i,r in W:lights(f,x,SILL[r],w,WH,n,lod,i+r,False,ac=(i*7+r*3+end0)%9==2)
        base(f,L,lod,gz)
        if not lod:
            for s in (5.8,20.1,34.6):bx(f,X(s)-.25,X(s)+.25,.04,.1,gz(X(s))+.4,gz(X(s))+.75,'#55585a','metal','b')
    wall(m,p0,p1,lod,fn)

def stairbay(f,x,lod,gz):
    """Fire stair: two small square windows between floors, a steel and glass door under a curved hood."""
    for z in (5.4,9.2):lights(f,x,z,1.9,1.9,2,lod,int(z),True)
    g=gz(x)
    if lod:q(f,x-.9,x+.9,g,g+2.3,.05,'#4a5256','metal');return
    for p in ((x-.95,x-.85,g,g+2.55),(x+.85,x+.95,g,g+2.55),(x-.85,x+.85,g+2.45,g+2.55)):q(f,*p,.07,FRAME,'metal')
    q(f,x-.85,x+.85,g,g+2.45,.05,'#41484b','metal')
    for s in (-1,1):
        a,b=sorted((x+s*.08,x+s*.76));q(f,a,b,g+.3,g+2.05,.06,GLE[0],'glass')
        bx(f,x+s*.12-.02,x+s*.12+.02,.06,.13,g+.95,g+1.25,'#b9bab2','metal','b')
    hood=[(x-1.5,0)]+[(x-1.5*math.cos(math.pi*i/10),1.15*math.sin(math.pi*i/10)) for i in range(1,10)]+[(x+1.5,0)]
    f.poly([(a,-d,g+2.95) for a,d in hood][::-1],'concrete',CREAM)
    f.poly([(a,-d,g+2.7) for a,d in hood],'concrete',CREAM2)
    for (a,d),(b,e) in zip(hood,hood[1:]):f.poly([(a,-d,g+2.7),(b,-e,g+2.7),(b,-e,g+2.95),(a,-d,g+2.95)][::-1],'concrete',CREAM)
    bx(f,x-1.2,x+1.2,0,1.3,g-.5,g+.02,CONC,'concrete','bd')

def easthalf(m,p0,p1,end0,lod):
    def fn(f,L,gz):
        X=lambda s:s if end0 else L-s
        W=[(X(s),w,n,i,r) for i,(s,w,n) in enumerate(EAST) for r in range(3)]
        xs=X(STAIR);holes=[(x-w/2,x+w/2,SILL[r],SILL[r]+WH) for x,w,n,i,r in W]+[(xs-.95,xs+.95,z,z+1.9) for z in (5.4,9.2)]
        brickface(f,L,BRICK2,holes,lod,gz)
        for x,w,n,i,r in W:lights(f,x,SILL[r],w,WH,n,lod,i+r*2,True,ac=(i*5+r+end0)%8==3)
        base(f,L,lod,gz,[(xs-.95,xs+.95)]);stairbay(f,xs,lod,gz)
        
    wall(m,p0,p1,lod,fn)

# ------------------------------------------------------------ the two middle bays
def grid(f,a,c,z0,z1,nx,zs,lod,east,d=.14):
    """A tall glazed field: nx lights across, rails at the heights zs."""
    q(f,a,c,z0,z1,-d,(GLE if east else GLW)[1],'glass')
    if lod:return
    e=-d+.02
    for p in ([(a,d,z1),(c,d,z1),(c,0,z1),(a,0,z1)],[(a,0,z0),(c,0,z0),(c,d,z0),(a,d,z0)],
              [(a,d,z0),(a,d,z1),(a,0,z1),(a,0,z0)],[(c,0,z0),(c,0,z1),(c,d,z1),(c,d,z0)]):f.poly(p,'concrete',CREAM2)
    for p in ((a,a+.06,z0,z1),(c-.06,c,z0,z1),(a+.06,c-.06,z1-.06,z1),(a+.06,c-.06,z0,z0+.07)):q(f,*p,e,FRAME,'metal')
    for i in range(1,nx):t=a+(c-a)*i/nx;q(f,t-.035,t+.035,z0+.07,z1-.06,e+.006,FRAME,'metal')
    for z in zs:q(f,a+.06,c-.06,z-.035,z+.035,e+.012,FRAME,'metal')

def framed(f,a,c,z0,z1,t=.16,d=.09,foot=True):
    bx(f,a-t,a,0,d,z0,z1,CREAM,'concrete','bd');bx(f,c,c+t,0,d,z0,z1,CREAM,'concrete','bd')
    bx(f,a-t,c+t,0,d,z1,z1+t,CREAM,'concrete','b')
    if foot:bx(f,a-t,c+t,0,d,z0-t,z0,CREAM,'concrete','b')

def rails(f,pts,h=1.0,color=IRON,step=.16):
    """Upright bars under a handrail along (x, d, z) points."""
    for (x0,d0,z0),(x1,d1,z1) in zip(pts,pts[1:]):
        L=math.hypot(x1-x0,d1-d0);n=max(1,round(L/step))
        f.tube((x0,-d0,z0+h),(x1,-d1,z1+h),.032,n=4,slot='metal',color=color,caps=False)
        for i in range(n):
            t=(i+.5)/n;x,d,z=x0+(x1-x0)*t,d0+(d1-d0)*t,z0+(z1-z0)*t
            f.tube((x,-d,z),(x,-d,z+h),.012,n=3,slot='metal',color=color,caps=False)

def balcony(f,x,z,lod):
    """Curved concrete deck with a ribbed edge and a rail."""
    hw,dp=2.85,1.55
    P=[(x-hw,0)]+[(x-hw*math.cos(math.pi*i/12),dp*math.sin(math.pi*i/12)**.6) for i in range(1,12)]+[(x+hw,0)]
    if lod:P=P[::3]
    f.poly([(a,-d,z) for a,d in P][::-1],'concrete',CREAM)
    f.poly([(a,-d,z-.55) for a,d in P],'concrete',CREAM2)
    for (a,d),(b,e) in zip(P,P[1:]):
        f.poly([(a,-d,z-.55),(b,-e,z-.55),(b,-e,z),(a,-d,z)][::-1],'concrete',CREAM)
        if not lod:
            for t in (.25,.75):
                u,v=a+(b-a)*t,d+(e-d)*t;n=(-(e-d),b-a);l=math.hypot(*n) or 1
                bx(f,u-.03,u+.03,v-.02,v+.03,z-.48,z-.08,CREAM2,'concrete','du')
    if not lod:rails(f,[(a,max(0,d-.08),z) for a,d in P],1.0,IRON,.17)

def westmiddle(m,p0,p1,lod):
    def fn(f,L,gz):
        x=L/2;a,c=.22,L-.22;g=gz(x);fl=1.2
        brickface(f,L,BRICK,[(a,c,fl,4.6),(a,c,5.15,8.4),(a,c,8.95,12.45)],lod,gz,z0=PL)
        base(f,L,lod,gz,[(a-.17,c+.17)])
        q(f,a-.17,a,g-.6,PL,.02,BASE,'concrete');q(f,c,c+.17,g-.6,PL,.02,BASE,'concrete')
        # upper two floors behind the balconies
        grid(f,a,c,5.15,8.4,4,[6.2,7.55],lod,False)
        grid(f,a,c,8.95,11.45,4,[9.9,10.6],lod,False)
        q(f,a,c,11.45,12.45,-.1,CREAM,'metal')
        if not lod:
            for i in range(1,4):t=a+(c-a)*i/4;q(f,t-.02,t+.02,11.45,12.45,-.09,CREAM2,'metal')
        framed(f,a,c,fl+.0,12.45,.16,.1,False)
        for z in (5.15,8.95):balcony(f,x,z,lod)
        # the west door under the lower balcony
        q(f,a,c,g-.6,fl,0,BASE,'concrete')
        if lod:q(f,a,c,fl,4.6,-.02,GLW[1],'glass')
        else:
            grid(f,a,c,fl,4.6,4,[fl+2.35],lod,False,d=.3)
            for s in (-1,1):
                lo,hi=sorted((x+s*.04,x+s*.94))
                for pp in ((lo,lo+.09,fl,fl+2.3),(hi-.09,hi,fl,fl+2.3),(lo+.09,hi-.09,fl+2.2,fl+2.3),(lo+.09,hi-.09,fl,fl+.2),(lo+.09,hi-.09,fl+1.0,fl+1.08)):
                    q(f,*pp,-.24,FRAME,'metal')
                bx(f,x+s*.17-.02,x+s*.17+.02,-.24,-.16,fl+.95,fl+1.3,'#8d8f8a','metal','b')
                bx(f,x+s*2.1-.11,x+s*2.1+.11,0,.14,fl+1.9,fl+2.25,'#e2d8b0','lit_glass','b')
        sign(f,'HOLDSWORTH',x,-.0,12.82,.36,color=CREAM,depth=.04,slot='metal',lod=lod)
        # steps and white handrails
        bx(f,x-2.0,x+2.0,0,1.3,g-.5,fl,CONC,'concrete','bd')
        n=max(1,round((fl-g)/.17))
        for i in range(1,n):bx(f,x-2.0,x+2.0,1.3+(i-1)*.32,1.3+i*.32,g-.5,fl-(fl-g)*i/n,CONC,'concrete','bd')
        if not lod:
            for e in (-1.9,0,1.9):rails(f,[(x+e,.2,fl),(x+e,1.3,fl),(x+e,1.3+(n-1)*.32,g+.15)],.9,WHITE,.45)
    wall(m,p0,p1,lod,fn)

def eastmiddle(m,p0,p1,lod):
    """The main front at the bend: three tall framed windows, the door on the second floor and the bridge to it."""
    def fn(f,L,gz):
        x=L/2;g=gz(x);fl=5.4
        side=[(.45,2.0),(L-2.0,L-.45)];mid=(x-1.65,x+1.65)
        holes=[(a,c,fl+.1,12.45) for a,c in side]+[(mid[0],mid[1],8.5,12.45),(mid[0],mid[1],fl,8.1)]+[(a,c,2.6,4.6) for a,c in side+[mid]]
        brickface(f,L,BRICK2,holes,lod,gz)
        base(f,L,lod,gz)
        for a,c in side:
            grid(f,a,c,fl+.1,12.45,3,[6.4,8.1,8.8,10.0,11.3],lod,True);framed(f,a,c,fl+.1,12.45)
        grid(f,*mid,8.5,12.45,6,[9.4,10.0,11.3],lod,True);framed(f,*mid,8.5,12.45)
        for a,c in side+[mid]:grid(f,a,c,2.6,4.6,3 if c-a<2 else 5,[3.9],lod,True,d=.12);framed(f,a,c,2.6,4.6,.1,.05)
        # doors at bridge level
        if lod:q(f,*mid,fl,8.1,-.02,GLE[2],'glass')
        else:
            grid(f,*mid,fl,8.1,4,[fl+2.3],lod,True,d=.3)
            for s in (-1.05,-.02,1.01):
                for pp in ((x+s-.04,x+s+.04,fl,fl+2.3),):q(f,*pp,-.24,FRAME,'metal')
            for s in (-.5,.5):
                q(f,x+s-.42,x+s+.42,fl+1.0,fl+1.08,-.23,FRAME,'metal')
                bx(f,x+s*.3-.02,x+s*.3+.02,-.24,-.16,fl+.95,fl+1.3,'#8d8f8a','metal','b')
        bx(f,mid[0]-.5,mid[1]+.5,0,1.5,8.16,8.38,CREAM,'concrete','b')
        # bridge to the hill, with white rails
        a,c=1.3,L-1.3
        bx(f,a,c,0,6.0,fl-.4,fl,CONC,'concrete','b')
        bx(f,a-.08,a,0,6.0,fl-.45,fl+.06,CREAM2,'concrete','b');bx(f,c,c+.08,0,6.0,fl-.45,fl+.06,CREAM2,'concrete','b')
        for t in (a+.3,c-.3):bx(f,t-.2,t+.2,5.2,5.6,g-.7,fl-.4,BASE,'concrete','du')
        if not lod:
            rails(f,[(a+.1,.15,fl),(a+.1,5.95,fl)],1.05,WHITE,.2);rails(f,[(c-.1,.15,fl),(c-.1,5.95,fl)],1.05,WHITE,.2);rails(f,[(a+.1,5.95,fl),(c-.1,5.95,fl)],1.05,WHITE,.2)
            for t in (mid[0]-.35,mid[1]+.35):
                bx(f,t-.03,t+.03,0,.22,7.5,7.56,IRON,'metal','b');bx(f,t-.13,t+.13,.16,.42,7.2,7.48,'#ece6cc','lit_glass','')
    wall(m,p0,p1,lod,fn)

# ------------------------------------------------------------ ends
def steeldoor(f,x,g,w,h,lod,rollup=False):
    if lod:q(f,x-w/2,x+w/2,g,g+h,.06,'#6d7173','metal');return
    for p in ((x-w/2-.1,x-w/2,g,g+h+.1),(x+w/2,x+w/2+.1,g,g+h+.1),(x-w/2,x+w/2,g+h,g+h+.1)):q(f,*p,.08,CREAM2,'concrete')
    q(f,x-w/2,x+w/2,g,g+h,.055,'#74787a' if rollup else '#4e5456','metal')
    if rollup:
        for j in range(1,int(h/.22)):q(f,x-w/2,x+w/2,g+j*.22,g+j*.22+.035,.064,'#5c6062','metal')
        for s in (-1,1):bx(f,x+s*(w/2+.3)-.08,x+s*(w/2+.3)+.08,0,.3,g-.1,g+1.0,'#b9a13f','metal','b')
        return
    q(f,x-.02,x+.02,g,g+h,.064,'#363b3d','metal')
    for s in (-1,1):
        q(f,x+s*w/4-.13,x+s*w/4+.13,g+1.35,g+1.85,.064,GLE[0],'glass')
        bx(f,x+s*.13-.02,x+s*.13+.02,.064,.13,g+.95,g+1.2,'#b9bab2','metal','b')

def end(m,p0,p1,south,lod):
    def fn(f,L,gz):
        W=[(x,r) for x in (4.2,L-4.2) for r in range(3) if not (south and r==0 and x<L/2)]
        door=L-4.0 if south else L/2;w,h=(3.2,3.0) if south else (1.9,2.3);g=gz(door)
        W=[(x,r) for x,r in W if not (r==0 and abs(x-door)<w/2+1.6)]
        holes=[(x-1.2,x+1.2,SILL[r],SILL[r]+WH) for x,r in W]
        brickface(f,L,BRICK,holes,lod,gz)
        for x,r in W:lights(f,x,SILL[r],2.4,WH,2,lod,r,False)
        base(f,L,lod,gz,[(door-w/2-.1,door+w/2+.1)])
        if g+h<PL:q(f,door-w/2-.1,door+w/2+.1,g+h,PL,0,BASE,'concrete')
        steeldoor(f,door,g,w,h,lod,south)
        if not lod:
            bx(f,door-w/2-.3,door+w/2+.3,0,1.0,g+h+.25,g+h+.4,CREAM,'concrete','b')
            bx(f,door-w/2-.2,door+w/2+.2,0,1.2,g-.5,g+.02,CONC,'concrete','bd')
            bx(f,door+w/2+.55,door+w/2+.8,0,.16,g+2.0,g+2.3,'#e2d8b0','lit_glass','b')
            for t in (1.3,1.9):bx(f,t,t+.45,.04,.16,gz(t)+.5,gz(t)+1.2,'#6c706e','metal','b')
    wall(m,p0,p1,lod,fn)

# ------------------------------------------------------------ roof
HOUSES=[([(-14.2,-31.7),(-10.4,-27.2),(-12.9,-24.7),(-14.3,-25.1),(-17.2,-29.1)],(.63,.78),16.4),
        ([(1.3,-6.6),(4.9,-3.4),(6.4,2.0),(6.3,2.9),(1.2,5.4),(-1.6,1.9),(-3.8,-3.9)],(.45,.89),16.7),
        ([(14.9,24.1),(16.4,25.4),(17.4,29.8),(13.6,31.1),(12.0,25.3)],(.26,.97),16.4)]

def clip(P,d,v,sign):
    """The part of a convex plan polygon with sign*(dot(p,d)-v) >= 0."""
    out=[]
    for a,b in zip(P,P[1:]+P[:1]):
        u,w=sign*(a[0]*d[0]+a[1]*d[1]-v),sign*(b[0]*d[0]+b[1]*d[1]-v)
        if u>=0:out.append(a)
        if u*w<0:t=u/(u-w);out.append((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t))
    return out

def house(m,P,d,top,lod):
    """A plant house: standing-seam walls under a barrel roof that is curved along the building (direction d)."""
    S=[x*d[0]+y*d[1] for x,y in P];lo,hi=min(S),max(S);n=3 if lod else 6;V=[lo+(hi-lo)*i/n for i in range(n+1)]
    Z=[top-.8*((2*i/n-1)**2) for i in range(n+1)]
    at=lambda p:interp(p[0]*d[0]+p[1]*d[1],list(zip(V,Z)))
    for a,b in zip(P,P[1:]+P[:1]):
        u,w=a[0]*d[0]+a[1]*d[1],b[0]*d[0]+b[1]*d[1]
        ts=sorted({0.,1.,*[(v-u)/(w-u) for v in V if abs(w-u)>1e-6 and .001<(v-u)/(w-u)<.999]})
        E=[(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t) for t in ts]
        for p,q_ in zip(E,E[1:]):
            m.poly([(*p,DECK),(*q_,DECK),(*q_,at(q_)),(*p,at(p))],'metal',CLAD)
            if lod:continue
            def fn(f,L,za=at(p),zb=at(q_)):
                f.poly([(0,-.09,za-.14),(L,-.09,zb-.14),(L,-.09,zb+.03),(0,-.09,za+.03)],'metal',CREAM2)
                f.poly([(0,-.09,za+.03),(L,-.09,zb+.03),(L,0,zb+.03),(0,0,za+.03)],'metal',CREAM2)
                f.poly([(0,0,za-.14),(L,0,zb-.14),(L,-.09,zb-.14),(0,-.09,za-.14)],'metal',CREAM2)
            face(m,p,q_,fn)
        if not lod:
            def ribs(f,L,a=a,b=b):
                for x in bays(L,max(1,int(L/.6))):
                    z=at((a[0]+(b[0]-a[0])*x/L,a[1]+(b[1]-a[1])*x/L));bx(f,x-.03,x+.03,0,.05,DECK,z-.2,CLAD2,'metal','bd')
            face(m,a,b,ribs)
    for i in range(n):
        C=clip(clip(P,d,V[i],1),d,V[i+1],-1)
        if len(C)>2:m.poly([(*p,at(p)) for p in C],'roof_seam',CLAD2)

def build(b,lod,m,pieces):
    P=RING
    eastmiddle(m,P[0],P[1],lod)
    easthalf(m,P[1],P[2],False,lod)          # north half: the outer end is at its far point
    end(m,P[2],P[3],False,lod)
    westhalf(m,P[3],P[4],True,lod)
    westmiddle(m,P[4],P[5],lod)
    westhalf(m,P[5],P[6],False,lod)
    end(m,P[6],P[7],True,lod)
    easthalf(m,P[7],P[0],True,lod)
    m.poly([(x,y,DECK) for x,y in P],'roof_membrane',MEMB)
    for H,d,top in HOUSES:house(m,H,d,top,lod)
    if lod:return
    for x,y in ((12,37),(10,20),(15,15),(9,8),(-6,-12),(-12,-18),(-20,-33),(-25,-33),(8,30)):
        m.tube((x,y,DECK),(x,y,DECK+.55),.14,n=6,slot='metal',color='#73777a')
    for x,y,w in ((11.5,37.3,1.6),(5,13,1.2),(-8,-17,1.4)):
        m.box(x-w/2,x+w/2,y-.7,y+.7,DECK,DECK+1.15 if x>10 else DECK+.8,'metal_panel','#9a9c98','d')
