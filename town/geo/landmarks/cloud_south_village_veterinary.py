"""South Amherst Veterinary Hospital on West Street, South Amherst (toa-682): a long grey-roofed building beside
the road, one storey in the south, one and a half under a steep gable in the north, with a lean-to at the north
end, a porch roof along the west front and a broad low white-roofed addition on the east.

MEASURED  Outline from records/buildings.json. Laser scan (scan/toa-682.npz), in a frame turned 7.8 degrees with
          the building (u east, v north): south roof ridge 6.93 at u -3.96, west slope .333, east slope .325;
          north gable ridge about 9.2 at u -6.95 from v 3.7 to 15.7; lean-to falling .5 per metre to 4.4; porch roof
          4.35 to 5.2 from v 0 to 20, flatter (4.35 to 4.65) and running into the main roof from v -4.6 to 0; addition roof 5.1 falling .096 to 3.8; the sloped wedge south of the north
          gable. The scan's own ground stands near 1.5 on the west and 0 on the east, about 1.1 above the game's
          terrain: hence SEAT, so that the ground meets the doors (west eave 3.25 m and porch 2.8 m above it).
FOUND     Still standing, grey shingle roofs, white membrane on the east (black on the older flights), parking on
          the west and south: MassGIS aerials of 2019, 2021 and 2023.
          The practice and that it is at this building's address today: its own site,
          https://www.southamherstveterinaryhospital.com/ (house number matched against the state parcel map).
          Office building of 1900: state parcel map and the record.
INFERRED  The front is the west side, to the parking and West Street; the two small footprint bays there are
          entrances under the porch roof; the east side stands a floor lower on the falling ground.
MADE UP   All wall materials and colours, every window and door, porch posts, deck and steps, the sign and its
          place, lamps, gutters, meters, vents, condensers. No photo of any wall was found. Other tenants may share
          the building; none was found.
"""
import math
from mesh import Mesh
from letters import signband

NAME='cloud_south_village_veterinary'; IDS=['toa-682']
SEAT={'toa-682':-1.1}             # the model keeps the heights of the scan; the game ground here is that much lower

A=math.radians(7.8)
CLAP='#8f9b96'; CLAP_N='#98a49f'; ADD='#8b9490'; TRIM='#dedcd3'; GLASS='#35434d'; GLASS2='#4a5963'; CONC='#9a978e'
STONE='#76736c'; DARK='#383c3f'; ALU='#a6aaad'; DOOR='#3f5f57'; SHIN='#5f676c'; SHIN2='#596166'; MEMB='#cfd3d2'; POST='#d6d4ca'

# ---- roof surfaces
zSW=lambda u,v=0:4.75+.333*(u+10.5)
zSE=lambda u,v=0:5.80-.325*(u+.5)
zNW=lambda u,v=0:6.70+.713*(u+10.5)
zNE=lambda u,v=0:7.59-.69*(u+4.5)
zLo=lambda u,v=0:5.45-.33*(u+.5)
zM =lambda u,v=0:4.75-.096*(u-5.5)
zL =lambda u,v:6.55-.475*(v-15.8)
zLt=lambda u,v:zL(u,v)-.14*max(0,-8.0-u)-.13*max(0,u+6.0)   # lean-to: tucks under the gable roof's eaves
zP =lambda u,v=0:4.37+.52*(u+13.0)       # porch, north of v .2
zPs=lambda u,v=0:4.37+.13*(u+13.0)       # porch at the south entrance: flatter, runs into the main roof at u -10.77

def top(u,v):
    """Height of the roof that a wall at (u,v) runs up to."""
    if u<-11.5: return zP(u) if v>.2 else zPs(u)
    if v>15.69 and u<-2.39: return zLt(u,v)
    if v>3.7 and (u<=3.648 or (v>6 and u<3.7)):
        if u<=-6.95: return zNW(u)
        return zNE(u) if u<=-2.2 else zLo(u)
    if u<=-3.96: return zSW(u)
    if u<=1.57 or v<-12.685: return zSE(u)
    return zM(u)

# ---- wall details, in a wall's own frame: x along, outside is -y
def q(f,x0,x1,z0,z1,d,color,slot='paint'):
    if x1-x0>.002 and z1-z0>.002: f.poly([(x0,-d,z0),(x1,-d,z0),(x1,-d,z1),(x0,-d,z1)],slot,color)
def bx(f,x0,x1,d0,d1,z0,z1,color,slot='paint',skip='b'): f.box(x0,x1,-d1,-d0,z0,z1,slot,color,skip)
def reveal(f,x0,x1,z0,z1,dp):
    for p in ([(x0,0,z0),(x1,0,z0),(x1,dp,z0),(x0,dp,z0)],[(x0,dp,z1),(x1,dp,z1),(x1,0,z1),(x0,0,z1)],
              [(x0,0,z0),(x0,dp,z0),(x0,dp,z1),(x0,0,z1)],[(x1,dp,z0),(x1,0,z0),(x1,0,z1),(x1,dp,z1)]):
        f.poly(p,'paint',TRIM)
def frame(f,x0,x1,z0,z1,d0,n,glass):
    bx(f,x0-.11,x0+.04,d0,.05,z0,z1,TRIM); bx(f,x1-.04,x1+.11,d0,.05,z0,z1,TRIM)
    bx(f,x0-.14,x1+.14,d0,.075,z1-.03,z1+.14,TRIM); bx(f,x0-.15,x1+.15,d0,.12,z0-.09,z0+.03,TRIM)
    for i in range(n):
        a=x0+(x1-x0)*i/n; b=x0+(x1-x0)*(i+1)/n
        if i: bx(f,a-.035,a+.035,d0,d0+.08,z0,z1,TRIM)
        zm=(z0+z1)/2; bx(f,a,b,d0,d0+.05,zm-.028,zm+.028,TRIM)
        bx(f,(a+b)/2-.012,(a+b)/2+.012,d0,d0+.022,z0,z1,TRIM)
def window(f,o,lod):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1']
    if lod: q(f,x0,x1,z0,z1,.02,GLASS,'glass'); return
    reveal(f,x0,x1,z0,z1,.11); q(f,x0,x1,z0,z1,-.11,o.get('glass',GLASS),'glass')
    frame(f,x0,x1,z0,z1,-.11,o.get('n',1),GLASS)
def proud(f,x0,x1,z0,z1,lod,n=1):
    """A small upper window laid on a gable."""
    q(f,x0,x1,z0,z1,.012,GLASS2,'glass')
    if not lod: frame(f,x0,x1,z0,z1,.012,n,GLASS2)
def door(f,o,lod):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1']; col=o['door']
    if lod: q(f,x0,x1,z0,z1,.02,col); return
    reveal(f,x0,x1,z0,z1,.13); q(f,x0,x1,z0,z1,-.13,col)
    glazed=o.get('glazed',True); n=2 if x1-x0>1.4 else 1; w=(x1-x0)/n
    for i in range(n):
        a=x0+w*i
        if glazed:
            q(f,a+.13,a+w-.13,z0+.95,z1-.17,-.115,GLASS,'glass')
            bx(f,a+w/2-.012,a+w/2+.012,-.115,-.1,z0+.95,z1-.17,col)
            bx(f,a+.13,a+w-.13,-.115,-.1,z0+1.55,z0+1.58,col)
        else:
            for c,d in ((z0+1.05,z1-.18),): bx(f,a+.16,a+w-.16,-.13,-.11,c,d,col)
        bx(f,a+.16,a+w-.16,-.13,-.11,z0+.2,z0+.75,col)
        hx=a+w-.11 if i==0 else a+.06
        bx(f,hx,hx+.05,-.13,-.055,z0+.95,z0+1.2,ALU,'metal')
        if i: bx(f,a-.015,a+.015,-.13,-.11,z0,z1,TRIM)
    bx(f,x0+.3,x0+.75,-.13,-.075,z1-.1,z1-.03,DARK,'metal')
    bx(f,x0-.13,x0+.01,-.13,.05,z0,z1,TRIM); bx(f,x1-.01,x1+.13,-.13,.05,z0,z1,TRIM)
    bx(f,x0-.16,x1+.16,-.13,.08,z1-.01,z1+.16,TRIM); bx(f,x0-.05,x1+.05,-.13,.06,z0-.05,z0+.02,ALU,'metal')
def lamp(f,x,z):
    bx(f,x-.07,x+.07,0,.035,z,z+.25,DARK,'metal'); bx(f,x-.08,x+.08,.035,.18,z+.03,z+.24,'#e6d8b4','lit_glass')
    bx(f,x-.11,x+.11,.02,.21,z+.24,z+.3,DARK,'metal')
def spout(f,x,z1,z0):
    f.tube((x,-.09,z0+.18),(x,-.09,z1),.045,n=6,slot='metal',color=TRIM,caps=False)
    f.tube((x,-.09,z0+.18),(x,-.36,z0+.08),.045,n=6,slot='metal',color=TRIM,caps=False)
def meter(f,x,z,g):
    bx(f,x-.16,x+.16,0,.14,z,z+.44,'#8b9092','metal')
    f.tube((x,-.14,z+.28),(x,-.2,z+.28),.095,n=10,slot='glass',color='#9fb0b8')
    f.tube((x,-.06,g-.2),(x,-.06,z),.03,n=5,slot='metal',color=ALU,caps=False)
def louvre(f,x,z,w=.6,h=.5):
    bx(f,x-w/2-.07,x+w/2+.07,0,.04,z-.07,z+h+.07,TRIM); q(f,x-w/2,x+w/2,z,z+h,.042,DARK,'metal')
    for i in range(4): bx(f,x-w/2,x+w/2,.042,.07,z+.04+i*h/4,z+.1+i*h/4,TRIM)
def step(f,x,w,z,g,d=.6):
    bx(f,x-w/2,x+w/2,0,d,g-.4,z,CONC,'concrete')
    bx(f,x-w/2,x+w/2,d,d+.32,g-.4,(z+g)/2,CONC,'concrete')

def W(x0,x1,z0,z1,**k): return dict(x0=x0,x1=x1,z0=z0,z1=z1,**k)
def D(x0,x1,z0,col=DOOR,h=2.1,**k): return dict(x0=x0,x1=x1,z0=z0,z1=z0+h,door=col,**k)

BREAKS_U=(-8.0,-6.95,-6.0,-3.96,-2.2,1.57)
def run(m,a,b,lod,ops=(),tone=CLAP,slot='clapboard',zb=-.8,extra=None,boards=True,plinth=None,cap=99):
    """Wall from a to b (u,v), walked counter-clockwise; openings are placed by distance from a."""
    du,dv=b[0]-a[0],b[1]-a[1]; L=math.hypot(du,dv); tx,ty=du/L,dv/L
    n=max(1,int(L/1.2))
    ts={i/n for i in range(n+1)}
    if abs(du)>.01: ts|={(x-a[0])/du for x in BREAKS_U if 0<(x-a[0])/du<1}
    if abs(dv)>.01: ts|={(y-a[1])/dv for y in (3.7,-12.66,15.69) if 0<(y-a[1])/dv<1}
    ts=sorted(ts)
    def h(t): return min(cap,top(a[0]+du*t-ty*.03,a[1]+dv*t+tx*.03)-.06)
    low=min(min(h(t+1e-4),h(s-1e-4)) for t,s in zip(ts,ts[1:]))
    f=Mesh()
    cuts=sorted({0,L,*[o['x0'] for o in ops],*[o['x1'] for o in ops]})
    for c,d in zip(cuts,cuts[1:]):
        if d-c<.003: continue
        z=zb
        for o in sorted((o for o in ops if o['x0']<c+.001 and o['x1']>d-.001),key=lambda o:o['z0']):
            q(f,c,d,z,o['z0'],0,tone,slot); z=o['z1']
        q(f,c,d,z,low,0,tone,slot)
    for t,s in zip(ts,ts[1:]):
        h0,h1=h(t+1e-4),h(s-1e-4)
        pts=[(t*L,0,low),(s*L,0,low)]
        if h1>low+.003: pts.append((s*L,0,h1))
        if h0>low+.003: pts.append((t*L,0,h0))
        if len(pts)>2: f.poly(pts,slot,tone)
    for o in ops:
        assert o['z1']+.14<low+.12,('opening above the eave',a,b,o,low)
        if 'door' in o: door(f,o,lod)
        else: window(f,o,lod)
    if not lod:
        if plinth is not None:                    # plinth band at the ground line, broken at doors
            x=0
            for o in sorted((o for o in ops if o['z0']<plinth+.25),key=lambda o:o['x0'])+[W(L,L,0,0)]:
                if o['x0']-x>.05: bx(f,x,o['x0'],0,.04,zb,plinth+.18,STONE,'stone',skip='bd')
                x=max(x,o['x1'])
        if boards:
            for x,t in ((0,1e-4),(L-.14,1-1e-4)): bx(f,x,x+.14,0,.04,(plinth+.18) if plinth is not None else zb,h(t),TRIM,skip='bd')
        if extra: extra(f,L)
    m.add(f,at=(a[0],a[1],0),yaw=math.atan2(dv,du))

def gable(m,u0,u1,v,lowf,highf,face_north,lod,tone,slot='clapboard'):
    """A wall standing on a lower roof along constant v."""
    us=sorted({u0+(u1-u0)*i/24 for i in range(25)}|{x for x in BREAKS_U if u0<x<u1})
    for s,t in zip(us,us[1:]):
        l0,l1=lowf(s),lowf(t); h0,h1=max(highf(s)-.05,l0),max(highf(t)-.05,l1)
        pts=[(s,v,l0),(t,v,l1),(t,v,h1),(s,v,h0)]
        pts=[p for i,p in enumerate(pts) if i==0 or math.dist(p,pts[i-1])>1e-4]
        if len(pts)>2 and math.dist(pts[0],pts[-1])<1e-4: pts.pop()
        if len(pts)>2: m.poly(pts[::-1] if face_north else pts,slot,tone)

def pane(m,pts,zf,color,lod,slot='roof_asphalt',th=.16,edges=()):
    """One roof plane over the (u,v) polygon pts (counter-clockwise from above); fascia on the listed edges."""
    P=[(u,v,zf(u,v)) for u,v in pts]; m.poly(P,slot,color)
    m.poly([(u,v,z-th) for u,v,z in P][::-1],'paint',TRIM)
    for i in edges:
        a,b=P[i],P[(i+1)%len(P)]
        m.poly([(a[0],a[1],a[2]-th),(b[0],b[1],b[2]-th),b,a],'paint',TRIM)

def build(b,lod,out,pieces):
    m=Mesh()
    # ------------------------------------------------ west front (walked north to south)
    G=1.5; F=1.55                                  # ground and floor on the west
    def wall_w(a,b_,ops,**k): run(m,a,b_,lod,ops,plinth=G,**k)
    def north_w(f,L):
        lamp(f,5.7,F+1.75); spout(f,.2,4.7,G)
    # u -11.25, v 20.28 -> 12.3
    wall_w((-11.25,20.28),(-11.25,12.3),[W(1.0,2.3,2.4,3.65,n=2),W(4.0,5.3,2.4,3.65,n=2),W(6.3,7.4,2.4,3.65)],tone=CLAP_N,boards=False,
           extra=lambda f,L:spout(f,.22,3.75,G))
    # north entrance bay
    wall_w((-11.25,12.3),(-12.41,12.3),[],tone=CLAP_N,cap=4.4)
    wall_w((-12.41,12.3),(-12.41,10.26),[D(.55,1.5,F)],tone=CLAP_N,boards=True,
           extra=lambda f,L:lamp(f,1.82,F+1.7))
    wall_w((-12.41,10.26),(-11.4,10.26),[],tone=CLAP_N,cap=4.4)
    # between the bays: v 10.26 -> -1.49
    wall_w((-11.4,10.26),(-11.4,-1.49),[W(.9,2.5,2.4,3.65,n=2),W(3.6,5.2,2.4,3.65,n=2),W(6.4,8.0,2.4,3.65,n=2),W(9.4,11.0,2.4,3.65,n=2)],tone=CLAP_N,boards=False)
    # main entrance bay: double door
    wall_w((-11.4,-1.49),(-12.43,-1.49),[],cap=4.4)
    wall_w((-12.43,-1.49),(-12.43,-4.05),[D(.45,2.11,F)],extra=lambda f,L:(lamp(f,.17,F+1.7),lamp(f,2.39,F+1.7)))
    wall_w((-12.43,-4.05),(-11.4,-4.05),[W(.2,.8,2.4,3.65)],cap=4.4)
    def south_w(f,L):
        meter(f,10.55,2.5,G); meter(f,11.0,2.5,G); spout(f,L-.22,4.15,1.15)
    wall_w((-11.4,-4.05),(-11.4,-15.55),[W(1.0,2.6,2.4,3.65,n=2),W(3.8,5.4,2.4,3.65,n=2),W(6.8,8.4,2.4,3.65,n=2),W(9.1,10.1,2.4,3.65)],extra=south_w)
    # ------------------------------------------------ south end (ground falls from 1.1 to .3)
    def south(f,L):
        louvre(f,7.44,5.55,.7,.55); spout(f,L-.22,4.2,.3); lamp(f,9.95,3.3)
    run(m,(-11.4,-15.55),(3.67,-15.55),lod,
        [W(1.2,2.8,2.3,3.55,n=2),W(4.6,6.2,2.3,3.55,n=2),D(8.6,9.55,1.15,glazed=True),W(11.6,13.2,2.0,3.25,n=2)],extra=south,plinth=.7)
    if not lod:
        f=Mesh(); step(f,9.07,1.5,1.13,.75); m.add(f,at=(-11.4,-15.55,0))
    run(m,(3.67,-15.55),(3.67,-12.68),lod,[W(.8,2.0,1.6,2.85)],plinth=.2)
    # ------------------------------------------------ addition (ground 0)
    run(m,(3.67,-12.68),(15.75,-12.68),lod,[W(1.6,2.9,1.2,2.5,n=2),D(5.4,6.4,.1,glazed=False),W(8.4,9.7,1.2,2.5,n=2)],
        tone=ADD,slot='board_batten',plinth=0,extra=lambda f,L:(lamp(f,6.85,1.9),spout(f,L-.25,3.6,0),louvre(f,11.0,2.3,.5,.4)))
    run(m,(15.75,-12.68),(15.75,5.7),lod,[W(1.6,2.9,1.2,2.4,n=2),W(5.6,6.9,1.2,2.4,n=2),D(9.0,10.7,.1,glazed=False,h=2.3),W(12.4,13.7,1.2,2.4,n=2),W(15.6,16.9,1.2,2.4,n=2)],
        tone=ADD,slot='board_batten',plinth=0,extra=lambda f,L:(lamp(f,9.85,2.75),spout(f,.25,3.5,0),spout(f,L-.25,3.5,0),step(f,9.85,2.1,.08,0,.8)))
    run(m,(15.75,5.7),(3.65,5.7),lod,[W(2.0,3.3,1.2,2.45,n=2),W(5.6,6.9,1.2,2.45,n=2),D(9.4,10.35,.1)],
        tone=ADD,slot='board_batten',plinth=0,extra=lambda f,L:(lamp(f,10.8,1.9),step(f,9.87,1.4,.08,0),meter(f,4.4,1.1,0),spout(f,.25,3.55,0)))
    # ------------------------------------------------ north-east side and north end
    run(m,(3.65,5.7),(3.65,15.67),lod,[W(.9,2.2,1.3,2.6,n=2),W(3.7,5.0,1.3,2.6,n=2),D(6.3,7.25,.1),W(8.1,9.3,1.3,2.6,n=2)],plinth=0,
        extra=lambda f,L:(lamp(f,7.7,1.9),step(f,6.77,1.4,.08,0),spout(f,L-.2,3.95,0)))
    run(m,(3.65,15.67),(-2.4,15.67),lod,[W(1.0,2.3,1.4,2.7,n=2),W(3.7,5.0,1.4,2.7,n=2)],plinth=0)
    run(m,(-2.4,15.67),(-2.4,20.28),lod,[W(1.6,2.9,1.6,2.85,n=2)],tone=CLAP_N,plinth=0)
    def north(f,L):
        spout(f,.2,3.7,0); louvre(f,5.6,3.45,.5,.4)
    run(m,(-2.4,20.28),(-11.25,20.28),lod,[W(1.0,2.3,1.6,2.85,n=2),W(3.6,4.9,1.6,2.85,n=2),W(6.6,7.9,2.4,3.6,n=2)],tone=CLAP_N,plinth=.4,extra=north)
    # ------------------------------------------------ gables above the lower roofs
    hiS=lambda u:zSW(u) if u<=-3.96 else zSE(u)
    hiN=lambda u:zNW(u) if u<=-6.95 else (zNE(u) if u<=-2.2 else zLo(u))
    gable(m,-11.4,-2.95,3.7,hiS,hiN,False,lod,CLAP_N)
    gable(m,-2.95,1.57,3.7,hiN,hiS,True,lod,CLAP)
    gable(m,1.57,3.0,3.7,zLo,zM,True,lod,CLAP)
    gable(m,3.0,3.65,5.93,zLo,zM,True,lod,CLAP)
    gable(m,-11.25,-2.4,15.7,lambda u:zLt(u,15.7),lambda u:hiN(u),True,lod,CLAP_N)
    for u0,v,yaw,z in ((-6.95,3.7,0,7.0),(-6.95,15.7,math.pi,7.15)):
        f=Mesh(); proud(f,-.8,.8,z,z+1.05,lod,2)
        if not lod: louvre(f,0,z+1.38,.36,.26)
        m.add(f,at=(u0,v,0),yaw=yaw)
    m.poly([(-11.32,12.31,4.6),(-11.32,10.26,4.6),(-11.32,10.26,zNW(-11.32)-.06),(-11.32,12.31,zNW(-11.32)-.06)],'clapboard',CLAP_N)   # above the north bay
    # ------------------------------------------------ roofs
    pane(m,[(-11.72,-15.85),(-3.96,-15.85),(-3.96,3.7),(-11.72,3.7)],zSW,SHIN,lod,edges=(0,3))
    pane(m,[(-3.96,-15.85),(3.95,-15.85),(3.95,-12.95),(1.57,-12.95),(1.57,3.7),(-3.96,3.7)],zSE,SHIN2,lod,edges=(0,1,2))
    pane(m,[(1.57,-12.95),(16.0,-12.95),(16.0,5.95),(3.0,5.95),(3.0,3.7),(1.57,3.7)],zM,MEMB,lod,'roof_membrane',.2,edges=(0,1,2,3))
    pane(m,[(-2.2,3.7),(3.0,3.7),(3.0,5.95),(3.95,5.95),(3.95,15.95),(-2.2,15.95)],zLo,MEMB,lod,'roof_membrane',edges=(3,4))
    pane(m,[(-11.62,3.42),(-6.95,3.42),(-6.95,16.05),(-11.62,16.05)],zNW,SHIN,lod,th=.18,edges=(0,2,3))
    pane(m,[(-6.95,3.42),(-2.2,3.42),(-2.2,16.05),(-6.95,16.05)],zNE,SHIN2,lod,th=.18,edges=(0,2))
    for u0,u1,e in ((-11.55,-8.0,(2,3)),(-8.0,-6.0,(2,)),(-6.0,-2.15,(1,2))):     # flat in the middle, falling to the eaves
        pane(m,[(u0,15.7),(u1,15.7),(u1,20.55),(u0,20.55)],zLt,SHIN2,lod,edges=e)
    pane(m,[(-13.05,.2),(-11.35,1.9),(-11.35,20.4),(-13.05,20.4)],zP,SHIN,lod,th=.2,edges=(2,3))
    pane(m,[(-13.05,-4.6),(-10.77,-4.6),(-10.77,.2),(-13.05,.2)],zPs,SHIN,lod,th=.2,edges=(0,3))
    H0,H1,H2=(-13.05,.2,zPs(-13.05)),(-11.35,.2,zPs(-11.35)),(-11.35,1.9,zP(-11.35))       # sloped joint between the two
    m.poly([H0,H1,H2],'roof_asphalt',SHIN); m.poly([(u,v,z-.2) for u,v,z in (H2,H1,H0)],'paint',TRIM)
    m.poly([H1,(-11.35,.2,4.3),(-11.35,1.9,4.3),H2],'roof_asphalt',SHIN)
    m.poly([(3.0,5.95,zM(3.0)),(3.0,3.7,zM(3.0)),(3.0,3.7,zLo(3.0)),(3.0,5.95,zLo(3.0))],'paint',TRIM)   # step between the low roofs
    m.poly([(3.65,5.7,zLo(3.65)-.1),(3.65,5.93,zLo(3.65)-.1),(3.65,5.93,zM(3.65)-.1),(3.65,5.7,zM(3.65)-.1)],'board_batten',ADD)
    # the sloped wedge south of the north gable
    A_=(-11.62,.2,zSW(-11.62)+.02); B_=(-11.62,3.45,5.9); C_=(-6.9,3.45,zSW(-6.9)+.02)
    m.poly([A_,C_,B_],'roof_asphalt','#687075')
    m.poly([A_,B_,(B_[0],B_[1],zSW(B_[0]))],'clapboard',CLAP_N)
    # ------------------------------------------------ porch: deck, posts, beam
    m.box(-13.0,-11.35,-4.5,20.3,-.8,F-.03,'concrete',CONC,'d')
    posts=(-4.4,-1.2,1.9,5.0,8.1,9.9,12.7,15.2,17.7,20.2)
    for v in posts:
        z=(zP if v>.2 else zPs)(-12.82)-.2
        if lod: m.box(-12.9,-12.74,v-.08,v+.08,F,z,'paint',POST,'du'); continue
        m.box(-12.9,-12.74,v-.08,v+.08,F,z-.2,'paint',POST,'d')
        m.box(-12.94,-12.70,v-.12,v+.12,F,F+.14,'paint',POST,'d'); m.box(-12.94,-12.70,v-.12,v+.12,z-.34,z-.24,'paint',POST,'')
    m.box(-12.91,-12.73,-4.55,.2,zPs(-12.82)-.42,zPs(-12.82)-.2,'paint',TRIM,'')
    m.box(-12.91,-12.73,.2,20.35,zPs(-12.82)-.42,zP(-12.82)-.2,'paint',TRIM,'')
    if not lod:
        for v0,v1 in ((2.1,4.8),(5.2,7.9),(15.4,17.5),(17.9,20.0)):      # rails along the walk
            for z in (F+.1,F+.95): m.tube((-12.82,v0,z),(-12.82,v1,z),.035,n=6,slot='paint',color=POST,caps=False)
            n=round((v1-v0)/.15)
            for i in range(1,n): v=v0+(v1-v0)*i/n; m.box(-12.835,-12.805,v-.015,v+.015,F+.1,F+.95,'paint',POST,'ud')
        # steps down to the parking at both entrances
        for vc in (-2.77,11.28):
            m.box(-13.35,-13.0,vc-1.0,vc+1.0,-.4+G,F-.065,'concrete',CONC,'d')
        # a bench by the main door
        m.box(-11.85,-11.42,-.7,.9,F+.4,F+.48,'wood','#8a6e50','')
        m.box(-11.5,-11.42,-.7,.9,F+.62,F+.92,'wood','#8a6e50','')
        for v in (-.6,.8): m.box(-11.82,-11.46,v-.04,v+.04,F,F+.4,'metal',DARK,'d')
    # ------------------------------------------------ sign on the north section, facing West Street
    f=Mesh()
    if lod: q(f,-4.0,4.0,5.24,5.76,.05,DOOR)
    else:
        signband(f,'SOUTH AMHERST VETERINARY HOSPITAL',-4.1,4.1,0,5.24,5.76,color=TRIM,band=DOOR,proud=.08,margin=.2)
    m.add(f,at=(-11.4,9.6,0),yaw=-math.pi/2)
    # ------------------------------------------------ gutters, ridges, roof things, yard service
    if not lod:
        for p0,p1 in (((-11.78,-15.8,zSW(-11.78)-.1),(-11.78,-4.6,zSW(-11.78)-.1)),((-13.11,-4.55,zP(-13.05)-.1),(-13.11,20.35,zP(-13.05)-.1)),
                      ((16.06,-12.9,zM(16)-.13),(16.06,5.9,zM(16)-.13)),((4.0,5.95,zLo(3.95)-.1),(4.0,15.9,zLo(3.95)-.1))):
            m.tube(p0,p1,.075,n=6,slot='metal',color=TRIM)
        for u,z,v0,v1 in ((-3.96,zSW(-3.96),-15.85,3.7),(-6.95,zNW(-6.95),3.42,16.05)):
            m.tube((u,v0+.03,z+.02),(u,v1-.03,z+.02),.09,n=6,slot='roof_asphalt',color='#545b60')
        for u0,u1,um,v,zl,zr in ((-11.62,-2.2,-6.95,3.39,zNW,zNE),(-11.62,-2.2,-6.95,16.08,zNW,zNE),(-11.72,3.95,-3.96,-15.88,zSW,zSE)):
            for s,t,fn in ((u0,um,zl),(um,u1,zr)): m.tube((s,v,fn(s)-.1),(t,v,fn(t)-.1),.095,n=4,slot='paint',color=TRIM)
    for u,v,z,r,h in ((2.2,-9.7,zM(2.2),.09,.55),(-1.0,-4.0,zSE(-1.0),.08,.4),(-5.3,-9.0,zSW(-5.3),.08,.4),(9.0,-2.0,zM(9.0),.12,.35),(.5,9.0,zLo(.5),.08,.4)):
        m.tube((u,v,z-.05),(u,v,z+h),r,n=8,slot='metal',color=ALU)
        if not lod: m.tube((u,v,z+h),(u,v,z+h+.07),r*1.7,n=8,slot='metal',color=DARK)
    m.box(-3.8,-3.3,19.0,19.5,zL(0,19.5)-.05,zL(0,19.0)+.35,'metal_panel',TRIM,'d')
    for u,v in ((4.55,-13.45),(5.75,-13.45)):        # two condensers in the south-east corner
        m.box(u-.45,u+.45,v-.4,v+.4,-.3,.85,'metal',ALU,'d')
        if not lod:
            m.tube((u,v,.85),(u,v,.89),.32,n=12,slot='metal',color=DARK)
            for i in range(5): m.box(u-.4,u+.4,v-.42,v-.4,.1+i*.13,.16+i*.13,'metal',DARK,'bd')
    out.add(m,yaw=-A)
