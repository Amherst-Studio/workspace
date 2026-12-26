"""The office of a centre for independent living on Old Farm Road, East Amherst (toa-16307), built 1977: a free plan
of flat white roofs, a long white one-storey bar running north to south, a two-storey grey wing to the east with
tapered fins between its upper windows, and a lower rounded part in the west where the ground falls away.

MEASURED  Outline from records/buildings.json. Laser scan (scan/toa-16307.npz): bar roof flat at 4.03, east wing
          roof 7.82 with a screen wall to 9.2 round a roof well, a square block turned 45 degrees to 9.2 at the
          junction, west part roof 0.76, triangular skylight there to 2.5, skylight strip on the east wing. Ground of
          the scan: about 0.5 before the entrance, -1.45 west of the bar's south end, -2.55 round the west part.
          SEAT 1.25: the game's ground along every wall stands 1.15 to 1.33 m above the scan's own ground
          (entrance wall 1.59-1.74 against 0.46-0.50, far west -1.3 against -2.6); 1.25 puts doors on the ground.
FOUND     Which building this is, by position: OpenStreetMap way 217238197 (same outline). Office use and the move
          here in 2005-2006: the organisation's own website (about and history pages; address not copied).
          The entrance side, from one photo on that website: grey walls, a deep top band, corner glazing over a
          glazed door with side lights, tapered fins between the upper windows, square piers and white frames
          below, the white bar with tall windows under a strip of high windows, a white screen wall by the walk.
          Roofs, solar panel rows, skylights, roof units and walks: MassGIS 2023 aerial and Esri World Imagery.
INFERRED  Storey heights and bay widths from the photo's proportions; the walls are weathered vertical boards
          (could also be a textured panel); the west part is a lower level with its floor near -2.45.
MADE UP   Every window and door on the north, east, west and south sides, the west door and canopy, the sign,
          lamps, downspouts, meters, the detail of the roof units.
"""
import math
from mesh import Mesh
from letters import sign, width

NAME='cloud_college_and_southeast_independent_living'; IDS=['toa-16307']; SEAT={'toa-16307':1.25}

WHITE='#dfe1de'; WHITE2='#d6d9d6'; GREY='#9badb8'; GREY2='#92a4af'; GREYB='#a5b6c0'; FR='#eef0ee'; GLASS='#33424c'
GLASS2='#4a5c68'; CONC='#a5a49d'; MEMB='#cdcfcd'; DARK='#3a3f43'; ALU='#aeb3b5'; PANEL='#262c38'; UNIT='#a9adac'
ROOF=7.82; BAR=4.03; WEST=.76

def face(m,p0,p1,fn):
    f=Mesh();L=math.dist(p0,p1);fn(f,L)
    m.add(f,at=(p0[0],p0[1],0),yaw=math.atan2(p1[1]-p0[1],p1[0]-p0[0]))
def q(f,x0,x1,z0,z1,d,color,slot='paint'):
    if x1-x0>.002 and z1-z0>.002: f.poly([(x0,-d,z0),(x1,-d,z0),(x1,-d,z1),(x0,-d,z1)],slot,color)
def bx(f,x0,x1,d0,d1,z0,z1,color,slot='paint',skip='b'): f.box(x0,x1,-d1,-d0,z0,z1,slot,color,skip)

def wall(f,L,z0,z1,tone,slot,ops):
    """Wall from z0 to z1 with holes; ops = (x0,x1,z0,z1,...) not overlapping in x unless stacked."""
    cuts=sorted({0,L,*[o['x0'] for o in ops],*[o['x1'] for o in ops]})
    for a,b in zip(cuts,cuts[1:]):
        if b-a<.003: continue
        z=z0
        for o in sorted((o for o in ops if o['x0']<a+.001 and o['x1']>b-.001),key=lambda o:o['z0']):
            q(f,a,b,z,o['z0'],0,tone,slot); z=o['z1']
        q(f,a,b,z,z1,0,tone,slot)

def W(x0,x1,z0,z1,**k): return dict(x0=x0,x1=x1,z0=z0,z1=z1,**k)

def glaze(f,o,dp=.12):
    """White frame, glass set back, mullions n and transom heights t, sill."""
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1']
    for P in ([(x0,0,z0),(x1,0,z0),(x1,dp,z0),(x0,dp,z0)],[(x0,dp,z1),(x1,dp,z1),(x1,0,z1),(x0,0,z1)],
              [(x0,0,z0),(x0,dp,z0),(x0,dp,z1),(x0,0,z1)],[(x1,dp,z0),(x1,0,z0),(x1,0,z1),(x1,dp,z1)]):
        f.poly(P,'paint',FR)
    q(f,x0,x1,z0,z1,-dp,o.get('glass',GLASS),'glass')
    for a,b in ((x0-.03,x0+.07),(x1-.07,x1+.03)): bx(f,a,b,-dp,.03,z0,z1,FR)
    bx(f,x0,x1,-dp,.03,z1-.07,z1+.02,FR); bx(f,x0-.05,x1+.05,-dp,.07,z0-.05,z0+.05,FR)
    n=o.get('n',1)
    for i in range(1,n):
        x=x0+(x1-x0)*i/n; bx(f,x-.03,x+.03,-dp,-.04,z0,z1,FR)
    for z in o.get('t',()): bx(f,x0,x1,-dp,-.045,z-.03,z+.03,FR)

def door(f,x0,x1,z0,dp=.14,side=.0):
    """Glazed door 2.1 m in a white frame, with side lights and transom when side > 0."""
    z1=z0+2.1; top=z0+2.55 if side else z1; a,b=x0-side,x1+side
    for P in ([(a,dp,top),(b,dp,top),(b,0,top),(a,0,top)],[(a,0,z0),(a,dp,z0),(a,dp,top),(a,0,top)],[(b,dp,z0),(b,0,z0),(b,0,top),(b,dp,top)]):
        f.poly(P,'paint',FR)
    q(f,a,b,z0,top,-dp,GLASS,'glass')
    for x in sorted({a,x0,x1,b}): bx(f,x-.045,x+.045,-dp,.01,z0,top,FR,skip='bd')
    bx(f,a,b,-dp,.02,top-.07,top+.012,FR)
    if side: bx(f,a,b,-dp,.0,z1,z1+.08,FR)
    # leaf: stiles, rails, pull and closer
    for u,v in ((x0+.045,x0+.14),(x1-.14,x1-.045)): bx(f,u,v,-dp,-.09,z0,z1,FR,skip='bd')
    bx(f,x0+.14,x1-.14,-dp,-.095,z0,z0+.22,FR,skip='bd'); bx(f,x0+.14,x1-.14,-dp,-.095,z1-.1,z1-.004,FR)
    bx(f,x1-.22,x1-.17,-.09,-.03,z0+.9,z0+1.3,DARK,'metal'); bx(f,x0+.1,x0+.45,-.09,-.03,z1-.18,z1-.11,DARK,'metal')
    if side:
        for u,v in ((a+.045,x0-.045),(x1+.045,b-.045)): bx(f,u,v,-dp,-.06,z0,z0+.5,FR,skip='bd')
    bx(f,a-.05,b+.05,-dp,.06,z0-.06,z0+.015,ALU,'metal')

def lamp(f,x,z):
    bx(f,x-.08,x+.08,0,.03,z,z+.27,DARK,'metal'); bx(f,x-.1,x+.1,.03,.2,z+.04,z+.28,'#e9dfba','lit_glass')
    bx(f,x-.13,x+.13,.03,.23,z+.28,z+.34,DARK,'metal')
def spout(f,x,z0,z1):
    f.tube((x,-.08,z0+.2),(x,-.08,z1),.05,n=6,slot='metal',color=ALU,caps=False)
    f.tube((x,-.08,z0+.2),(x,-.32,z0+.08),.05,n=6,slot='metal',color=ALU,caps=False)
def vent(f,x,z,w=.6,h=.45):
    bx(f,x-w/2,x+w/2,0,.05,z,z+h,ALU,'metal')
    for i in range(4): bx(f,x-w/2+.04,x+w/2-.04,.05,.08,z+.05+i*h/4.4,z+.1+i*h/4.4,DARK,'metal')
def meter(f,x,z):
    bx(f,x-.16,x+.16,0,.14,z,z+.45,'#8d9294','metal')
    f.tube((x,-.14,z+.28),(x,-.2,z+.28),.1,n=10,slot='glass',color='#9fb0b8')
    f.tube((x,-.06,z-.9),(x,-.06,z),.03,n=5,slot='metal',color=ALU,caps=False)

def every(L,pitch,w,margin=.45):
    """Centres of openings spread evenly on a wall of length L."""
    n=int((L-2*margin+(pitch-w))//pitch)
    if n<1: return [L/2] if L>w+2*margin*.6 else []
    s=(L-2*margin)/n; return [margin+s*(i+.5) for i in range(n)]

# ------------------------------------------------------------ white one-storey walls (the bar)
def white(m,p0,p1,zg,lod,floor=-.1,extra=None,wins=True,doors=()):
    """zg: ground of the scan along this wall."""
    def fn(f,L):
        zb=zg-.3; hi=[]; lo=[]
        if wins and L>1.3:
            for c in every(L,2.35,1.45,.25 if L<3 else .5):
                w=min(1.45,L-.5)/2
                if any(abs(c-d)<w+.8 for d in doors): continue
                lo.append(W(c-w,c+w,floor+.35,floor+2.4,n=2,t=(floor+.95,)))
            if L>1.6: hi=[W(.25,L-.25,2.62,3.08,n=max(1,round((L-.5)/1.2)))]
        dr=[W(d-.95,d+.95,floor,floor+2.55) for d in doors]
        ops=lo+dr+[o for o in hi]
        if lod:
            wall(f,L,zb,BAR,WHITE,'paint',[])
            for o in lo+hi+dr: q(f,o['x0'],o['x1'],o['z0'],o['z1'],.03,GLASS,'glass')
            bx(f,0,L,0,.14,3.2,4.1,WHITE2,skip='bd' ); return
        # the high strip is cut as its own layer above the tall windows
        wall(f,L,zb,2.56,WHITE,'board_batten',lo+dr); wall(f,L,2.56,3.2,WHITE,'paint',hi)
        q(f,0,L,3.2,BAR,0,WHITE2)
        for o in lo+hi: glaze(f,o)
        for d in doors: door(f,d-.5,d+.5,floor,side=.45); lamp(f,d+1.2 if d+1.4<L else d-1.2,floor+1.75)
        bx(f,-.05,L+.05,0,.16,3.2,3.95,WHITE2,skip='b'); bx(f,-.08,L+.08,0,.22,3.95,4.14,FR,skip='b')
        bx(f,0,L,0,.05,3.14,3.22,ALU,'metal')
        for x in (.09,L-.09): bx(f,x-.11,x+.11,0,.09,floor,3.2,WHITE2,skip='bud')
        if floor-zg>.12: bx(f,0,L,0,.04,zb,floor+.02,CONC,'concrete')
        if extra: extra(f,L)
    face(m,p0,p1,fn)

# ------------------------------------------------------------ grey two-storey walls
def fin(f,x,z0,z1,w0=.28,d0=.2,w1=1.0,d1=.62):
    """The tapered fin: narrow and shallow at the foot, wide and deep at the head."""
    a=[(x-w0/2,0,z0),(x-w0/2*.6,-d0,z0),(x+w0/2*.6,-d0,z0),(x+w0/2,0,z0)]
    b=[(x-w1/2,0,z1),(x-w1/2*.45,-d1,z1),(x+w1/2*.45,-d1,z1),(x+w1/2,0,z1)]
    for i in range(3): f.poly([a[i],a[i+1],b[i+1],b[i]],'board_batten',(GREY2,GREYB,GREY2)[i])
    f.poly([a[3],a[2],a[1],a[0]],'paint',GREY2)

def finned(f,L,xs,zg,lod,F=.55,ground=True,upper=True,doors=()):
    """Fins at xs; windows between them on two floors. xs sorted, along the wall."""
    zb=zg-.3; zs=max(F+.3,zg+.5)
    gaps=list(zip(xs,xs[1:]))
    up=[W(a+.34,b-.34,4.9,6.62,n=2,glass=GLASS2 if i%3==1 else GLASS) for i,(a,b) in enumerate(gaps) if upper and b-a>1.3]
    dn=[W(a+.42,b-.42,zs,F+2.55,n=2,t=(zs+.55,)) for a,b in gaps if ground and b-a>1.4 and not any(a-.3<d<b+.3 for d in doors)]
    return zb,up,dn

def grey(m,p0,p1,zg,lod,F=.55,pitch=2.6,doors=(),upper=True,ground=True,piers=True,extra=None,z0=None):
    def fn(f,L):
        n=max(1,round(L/pitch)); xs=[L*i/n for i in range(n+1)]
        xs[0]+=.18; xs[-1]-=.18
        if L<1.9: xs=[]
        zb,up,dn=finned(f,L,xs,zg,lod,F,ground and z0 is None,upper,doors)
        if z0 is not None: zb=z0
        dr=[W(d-.95,d+.95,F,F+2.55) for d in doors]
        if lod:
            wall(f,L,zb,ROOF,GREY,'paint',[])
            for o in up+dn+dr: q(f,o['x0'],o['x1'],o['z0'],o['z1'],.03,GLASS,'glass')
            bx(f,0,L,0,.5,6.65,8.0,GREY,skip='b')
            return
        wall(f,L,zb,6.65,GREY,'board_batten',dn+dr+up)
        q(f,0,L,6.65,ROOF,0,GREY,'board_batten')
        for o in up+dn: glaze(f,o)
        for d in doors: door(f,d-.5,d+.5,F,side=.4); lamp(f,d+1.15,F+1.75)
        # top band over the fin heads, its coping, and the sill band under the upper windows
        bx(f,-.02,L+.02,0,.55,6.65,7.9,GREY,'board_batten'); bx(f,-.05,L+.05,0,.61,7.9,8.02,ALU,'metal')
        if upper: bx(f,0,L,0,.22,4.2,4.86,GREY2,'board_batten'); bx(f,-.015,L+.015,0,.26,4.82,4.9,ALU,'metal')
        for x in xs:
            if upper: fin(f,x,4.86,6.66)
            if ground and piers and z0 is None and not any(abs(x-d)<1.1 for d in doors):
                bx(f,x-.24,x+.24,0,.34,zb,4.2,GREY,'board_batten')
        if z0 is None and F-zg>.12:
            x=0
            for d in sorted(doors)+[L+9]:
                if min(L,d-.95)>x: bx(f,x,min(L,d-.95),0,.03,zb,F+.02,CONC,'concrete')
                x=d+.95
        if extra: extra(f,L)
    face(m,p0,p1,fn)

# ------------------------------------------------------------ the front: entrance wall of the east wing
def front(m,lod):
    def fn(f,L):
        F=.55; zg=.47; dx=1.75
        xs=[3.55+i*(L-.2-3.55)/9 for i in range(10)]
        _,up,dn=finned(f,L,xs,zg,lod,F)
        corner=W(.18,3.25,4.9,6.62,n=3,glass=GLASS2)
        dr=W(dx-1.08,dx+1.08,F,F+2.55)
        dn=[o for o in dn if o['x0']>3.0]
        if lod:
            wall(f,L,zg-.3,ROOF,GREY,'paint',[])
            for o in up+dn+[corner,dr]: q(f,o['x0'],o['x1'],o['z0'],o['z1'],.03,GLASS,'glass')
            bx(f,0,L,0,.6,6.65,8.0,GREY,skip='b'); return
        wall(f,L,zg-.3,6.65,GREY,'board_batten',up+dn+[corner,dr])
        q(f,0,L,6.65,ROOF,0,GREY,'board_batten')
        for o in up+dn+[corner]: glaze(f,o)
        door(f,dx-.52,dx+.52,F,dp=.18,side=.56)
        bx(f,-.02,L+.02,0,.65,6.65,7.9,GREY,'board_batten',skip='b'); bx(f,-.06,L+.06,0,.71,7.9,8.02,ALU,'metal')
        bx(f,3.3,L,0,.24,4.2,4.86,GREY2,'board_batten'); bx(f,3.3,L,0,.28,4.82,4.9,ALU,'metal')
        # porch: the grey floor edge over the door, soffit, and the pier beside it
        bx(f,0,3.3,0,.6,3.3,4.86,GREY,'board_batten'); bx(f,0,3.3,0,.64,4.82,4.9,ALU,'metal')
        bx(f,0,.2,0,.6,4.9,6.65,GREY,'board_batten')
        for x in (.95,2.45): bx(f,x-.11,x+.11,.2,.42,3.27,3.31,'#efe5bd','lit_glass',skip='u')
        for x in xs:
            fin(f,x,4.86,6.66)
            bx(f,x-.25,x+.25,0,.36,zg-.3,4.2,GREY,'board_batten')
        lamp(f,3.14,2.0)
        # step, mat, door bell post
        bx(f,dx-1.4,dx+1.45,0,1.5,zg-.3,F-.01,CONC,'concrete'); bx(f,dx-.6,dx+.6,.15,.95,F-.01,F+.01,'#3f3c38','paint')
        f.tube((.12,-1.2,F-.1),(.12,-1.2,F+1.0),.05,n=8,slot='metal',color=ALU); bx(f,.04,.2,1.17,1.24,F+.85,F+1.05,'#2c5f9e','metal','')
        # sign board on the band over the door
        t1,t2='CENTER FOR','INDEPENDENT LIVING'
        bx(f,.2,3.1,.6,.66,3.55,4.6,FR,'paint',skip='b')
        h=min(.3,2.55/width(t2,1))
        sign(f,t1,1.65,-.66,4.17,h,0,.012,'paint','#1f4e79'); sign(f,t2,1.65,-.66,3.74,h,0,.012,'paint','#1f4e79')
        spout(f,L-.55,zg,6.7)
        for x in (8.0,18.5): vent(f,x,3.5,.5,.35)
    face(m,(4.27,-1.96),(30.95,-5.75),fn)

# ------------------------------------------------------------ west lower part
WP=[(-10.71,-10.35),(-18.8,-9.21),(-21.44,-11.32),(-25.72,-10.72),(-28.74,-6.78),(-27.77,.06),(-23.6,3.27),(-23.38,4.77),(-18.28,8.81),
    (-16.72,8.59),(-9.94,13.83),(-7.3,14.0)]                  # walked clockwise: walls run the reverse way
def low(m,p0,p1,lod,zg=-2.55,wins=True,door_at=None,extra=None):
    def fn(f,L):
        F=-2.45; ops=[]
        if wins and L>2:
            for c in every(L,2.4,1.3,.4):
                if door_at is not None and abs(c-door_at)<1.75: continue
                ops.append(W(c-.65,c+.65,F+1.0,F+2.3,n=2))
        dr=[W(door_at-.5,door_at+.5,F,F+2.1)] if door_at is not None else []
        if lod:
            wall(f,L,zg-.3,WEST+.18,WHITE,'paint',[])
            for o in ops+dr: q(f,o['x0'],o['x1'],o['z0'],o['z1'],.03,GLASS,'glass')
            return
        wall(f,L,zg-.3,.3,WHITE,'board_batten',ops+dr)
        for o in ops: glaze(f,o,.1)
        if door_at is not None:
            door(f,door_at-.5,door_at+.5,F,dp=.1); lamp(f,door_at+.85,F+1.6)
            bx(f,door_at-1.0,door_at+1.0,0,1.0,F+2.3,F+2.45,FR,skip='b')
            bx(f,door_at-1.0,door_at+1.0,0,1.3,zg-.33,F-.01,CONC,'concrete')
        bx(f,-.05,L+.05,0,.12,.3,.82,WHITE2); bx(f,-.07,L+.07,0,.17,.82,.94,FR)
        q(f,0,L,.3,WEST,0,WHITE2)
        bx(f,0,L,0,.04,zg-.3,F+.15,CONC,'concrete')
        if extra: extra(f,L)
    face(m,p0,p1,fn)

def west(m,lod):
    pts=WP[::-1]                       # counter-clockwise: from the junction in the north round to the bar
    for i,(a,b) in enumerate(zip(pts,pts[1:])):
        L=math.dist(a,b)
        ex={1:lambda f,L:meter(f,.55,-1.4),3:lambda f,L:spout(f,L-.25,-2.55,.3),6:lambda f,L:spout(f,.25,-2.55,.3),
            8:lambda f,L:spout(f,L-.25,-2.55,.3)}.get(i)
        low(m,a,b,lod,wins=L>2.2,door_at=L-2.0 if i==1 else None,zg=-2.55 if i<9 else -2.1,extra=ex)

# ------------------------------------------------------------ roofs
def roof(m,pts,z,color=MEMB,slot='roof_membrane'): m.poly([(x,y,z) for x,y in pts],slot,color)

BARP=[(2.3,.77),(.4,1.2),(.9,4.7),(2.7,6.3),(6.0,8.8),(6.4,11.6),(8.9,14.3),(15.22,13.96),(15.53,16.07),(9.76,22.9),(7.25,20.78),
      (-.96,21.94),(-3.9,19.83),(-4.87,21.27),(-8.5,18.5),(-7.3,14.0),(-5.0,11.3),(-5.7,3.0),(-7.3,-3.0),(-8.2,-7.6),(-10.71,-10.35),
      (-12.27,-21.33),(-10.63,-21.56),(-10.86,-23.17),(-9.02,-25.67),(-7.4,-25.9),(-7.62,-27.44),(-5.87,-29.86),(-4.22,-30.09),
      (-4.45,-31.68),(-2.58,-34.04),(.88,-34.53),(1.16,-32.55),(3.6,-30.76),(3.84,-29.1),(.64,-24.89),(-.05,-24.79),(.33,-22.17),(-.93,-21.99)]
EASTP=[(2.3,.77),(4.27,-1.96),(30.95,-5.75),(32.48,5.02),(33.96,6.07),(32.86,7.51),(28.11,8.19),(27.08,9.6),(25.75,8.5),(24.49,9.95),
       (23.13,8.84),(18.74,9.47),(15.22,13.96),(11.6,11.3),(8.7,8.8),(6.0,8.8),(2.7,6.3),(.9,4.7),(.4,1.2)]
CUBE=[(8.7,8.8),(11.6,11.3),(8.9,14.3),(6.4,11.6)]

def bar_walls(m,lod):
    B=BARP; i=B.index((-10.71,-10.35))
    # west face of the bar above the lower part
    north=B[B.index((-8.5,18.5)):i+1]
    for a,b in zip(north,north[1:]):
        if a[1]>13.9 and b[1]>13.9:
            white(m,a,b,-2.3,lod,floor=-.1)
        else:
            def fn(f,L,a=a,b=b):
                ops=[W(c-.7,c+.7,1.5,2.9,n=2) for c in every(L,2.6,1.4,.4)] if L>2 else []
                wall(f,L,WEST-.05,3.2,WHITE,'paint' if lod else 'board_batten',[] if lod else ops)
                q(f,0,L,3.2,BAR,0,WHITE2)
                for o in ops:
                    if lod: q(f,o['x0'],o['x1'],o['z0'],o['z1'],.03,GLASS,'glass')
                    else: glaze(f,o)
                bx(f,-.05,L+.05,0,.16,3.2,4.14,WHITE2)
            face(m,a,b,fn)
    # the south end and the east face
    rest=B[i:]+[B[0]]
    for a,b in zip(rest,rest[1:]):
        L=math.dist(a,b); mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2
        zg=-1.45 if (mx<-1 ) else -.45 if my<-27 else .08 if my<-12 else .3
        ex=None; drs=()
        if a==(-.93,-21.99):
            drs=(2.4,)
            def ex(f,L): spout(f,.3,.1,3.2); meter(f,L-2.0,.9); meter(f,L-1.45,.9)
        if a==(.88,-34.53): zg=-.45
        if a==(1.16,-32.55): drs=(L/2,); zg=-.45
        if a==(-10.71,-10.35):
            def ex(f,L): spout(f,L-.3,-1.45,3.2); vent(f,.9,-.7)
        white(m,a,b,zg,lod,floor=-.1,extra=ex,doors=drs,wins=L>1.4)
    # the north round end
    nn=B[B.index((15.22,13.96)):B.index((-8.5,18.5))+1]
    for a,b in zip(nn,nn[1:]):
        L=math.dist(a,b); mx=(a[0]+b[0])/2
        zg=.6 if mx>9 else .1 if mx>-2 else -.6 if mx>-4.5 else -1.8
        white(m,a,b,zg,lod,floor=max(-.1,zg) if mx>9 else -.1,doors=(L/2,) if a==(-.96,21.94) else (),wins=L>1.6,
              extra=(lambda f,L:(bx(f,L/2-1.3,L/2+1.3,0,1.3,2.62,2.8,FR),bx(f,L/2-1.2,L/2+1.2,0,1.4,zg-.3,-.11,CONC,'concrete'))) if a==(-.96,21.94) else None)

def east_walls(m,lod):
    front(m,lod)
    def rear(f,L): spout(f,.3,.5,6.7); meter(f,1.0,1.4)
    grey(m,(30.95,-5.75),(32.48,5.02),.5,lod,pitch=2.7,doors=(8.9,),extra=rear)
    n=EASTP[EASTP.index((32.48,5.02)):EASTP.index((15.22,13.96))+1]
    for a,b in zip(n,n[1:]):
        L=math.dist(a,b); mx=(a[0]+b[0])/2
        grey(m,a,b,.9 if mx>22 else .6,lod,F=.9 if mx>22 else .6,pitch=2.3,piers=False,
             extra=(lambda f,L:(vent(f,L/2,3.45),spout(f,.45,.7,6.7))) if L>4 else None)
    grey(m,(15.22,13.96),(11.6,11.3),0,lod,z0=BAR,pitch=2.3)
    # west side of the wing: standing on the low roof of the bar
    s=[(8.7,8.8),(6.0,8.8),(2.7,6.3),(.9,4.7),(.4,1.2),(2.3,.77)]
    for a,b in zip(s,s[1:]):
        grey(m,a,b,0,lod,z0=BAR,pitch=2.4)
    # the stub between the bar's face and the entrance wall
    def stub(f,L):
        if not lod: spout(f,.25,.4,6.7)
    grey(m,(2.3,.77),(4.27,-1.96),.4,lod,pitch=3.4,upper=False,ground=False,piers=False,extra=stub)

def cube(m,lod):
    z1=9.2
    for a,b in zip(CUBE,CUBE[1:]+CUBE[:1]):
        def fn(f,L):
            wall(f,L,BAR,z1,GREY,'paint' if lod else 'board_batten',[])
            if not lod:
                o=W(.6,L-.6,8.1,8.75,n=3); q(f,o['x0'],o['x1'],o['z0'],o['z1'],.012,GLASS2,'glass')
                for x in (o['x0'],o['x0']+(L-1.2)/3,o['x0']+2*(L-1.2)/3,o['x1']): bx(f,x-.035,x+.035,0,.04,8.08,8.78,FR)
                bx(f,.55,L-.55,0,.06,8.75,8.82,FR); bx(f,.55,L-.55,0,.08,8.02,8.1,FR)
                bx(f,-.05,L+.05,0,.08,z1-.1,z1+.04,ALU,'metal')
        face(m,a,b,fn)
    roof(m,CUBE,z1)

def roof_things(m,lod):
    # screen wall round the roof well
    S=[(17.7,7.0),(16.7,-1.45),(26.0,-2.45),(25.9,-5.0),(30.75,-5.55),(32.2,5.15),(17.7,7.0)]
    for a,b in zip(S,S[1:]):
        def fn(f,L):
            bx(f,-.14,L+.14,-.16,.16,ROOF,9.16,GREYB,'paint' if lod else 'metal_panel','d')
            if not lod:
                bx(f,-.18,L+.18,-.2,.2,9.16,9.24,ALU,'metal','d')
                for i in range(1,int(L/1.2)): bx(f,i*1.2-.03,i*1.2+.03,.16,.19,ROOF,9.16,ALU,'metal')
        face(m,a,b,fn)
    for x0,x1,y0,y1,z in ((22.7,24.3,3.2,5.7,9.3),(24.6,26.1,3.0,5.2,9.1),(26.3,27.3,3.3,5.4,9.0),(20.0,21.0,.0,1.1,8.55)):
        m.box(x0,x1,y0,y1,ROOF+.15,z,'metal_panel',UNIT,'')
        if lod: continue
        m.box(x0+.1,x1-.1,y0+.1,y1-.1,ROOF,ROOF+.15,'metal',DARK,'du')
        m.tube(((x0+x1)/2,(y0+y1)/2,z),((x0+x1)/2,(y0+y1)/2,z+.05),min(x1-x0,y1-y0)*.32,n=10,slot='metal',color='#54585a')
        for i in range(4): m.box(x0+.12,x1-.12,y0-.015,y0,ROOF+.35+i*.18,ROOF+.41+i*.18,'metal','#6d7275','b')
    # skylight strip on the east wing
    m.box(6.45,8.45,1.4,7.5,ROOF,8.05,'metal',ALU,'du')
    for i in range(4):
        y0=1.45+i*1.51; y1=y0+1.45
        m.poly([(6.5,y0,8.05),(7.45,y0,8.34),(7.45,y1,8.34),(6.5,y1,8.05)],'glass',GLASS2)
        m.poly([(7.45,y0,8.34),(8.4,y0,8.05),(8.4,y1,8.05),(7.45,y1,8.34)],'glass',GLASS2)
        m.poly([(6.5,y0,8.05),(8.4,y0,8.05),(7.45,y0,8.34)],'metal',ALU); m.poly([(8.4,y1,8.05),(6.5,y1,8.05),(7.45,y1,8.34)],'metal',ALU)
    # triangular skylight on the west part
    A,B,C=(-20.3,-.9),(-15.0,-2.8),(-15.0,1.6)
    a=(*A,WEST+.12);b=(*B,2.5);c=(*C,2.5)
    m.poly([a,b,c],'glass','#c6d6dc')
    for p,r in ((A,B),(C,A)):
        P=r;m.poly([(p[0],p[1],WEST),(r[0],r[1],WEST),(r[0],r[1],2.5 if r!=A else WEST+.12),(p[0],p[1],2.5 if p!=A else WEST+.12)],'paint',FR)
    m.poly([(*B,WEST),(*C,WEST),c,b],'paint',WHITE2)
    if not lod:
        for p,r in ((a,b),(a,c),(b,c),(a,((b[0]+c[0])/2,(b[1]+c[1])/2,2.5))): m.tube(p,r,.05,n=5,slot='metal',color=ALU)
    for x,y in ((-1.6,8.0),(1.2,17.0),(-3.0,-15.0),(14.0,3.0)):
        z=BAR if x<10 else ROOF
        m.tube((x,y,z),(x,y,z+.45),.12,n=8,slot='metal',color=ALU); m.tube((x,y,z+.45),(x,y,z+.53),.2,n=8,slot='metal',color=ALU)

def panels(m,lod):
    """Rows of solar panels, as on the 2023 aerial."""
    rows=[((-7.6,-2.9),(-9.7,-22.0),BAR),((-6.3,-2.9),(-8.4,-22.0),BAR),((-9.0,-11.0),(-10.0,-20.5),BAR),
          ((-24.3,-.9),(-9.2,11.0),WEST),((-24.4,-2.6),(-8.3,10.0),WEST),((-24.6,-4.4),(-18.8,.1),WEST),((-24.8,-6.1),(-21.6,-3.6),WEST),
          ((-12.4,5.6),(-8.0,9.0),WEST),((-11.6,4.0),(-8.8,6.2),WEST)]
    for a,b,z in rows:
        if a[1]>b[1]: a,b=b,a
        def fn(f,L):
            f.poly([(0,-.5,z+.1),(L,-.5,z+.1),(L,.5,z+.34),(0,.5,z+.34)],'glass',PANEL)
            f.poly([(0,.5,z+.325),(L,.5,z+.325),(L,-.5,z+.085),(0,-.5,z+.085)],'metal',DARK)
            f.poly([(0,.5,z+.34),(L,.5,z+.34),(L,.5,z+.29),(0,.5,z+.29)],'metal',ALU)
            if lod: return
            for i in range(int(L/1.05)+1):
                x=min(L-.04,i*1.05); f.poly([(x,-.5,z+.105),(x+.04,-.5,z+.105),(x+.04,.5,z+.345),(x,.5,z+.345)],'metal',ALU)
                f.box(x,x+.04,-.48,-.42,z,z+.1,'metal',ALU,'du'); f.box(x,x+.04,.4,.46,z,z+.31,'metal',ALU,'du')
        face(m,a,b,fn)

# ------------------------------------------------------------ the entrance walk and yard
def site(m,lod):
    # white screen wall beside the walk, the yard units behind it
    def fn(f,L):
        bx(f,0,L,-.1,.1,-.2,2.05,WHITE,'paint' if lod else 'stucco','d')
        if not lod:
            bx(f,-.04,L+.04,-.14,.14,2.05,2.15,FR,skip='d'); lamp(f,L-.6,1.45)
    face(m,(3.35,-3.2),(6.6,-8.2),fn)
    for x0,y0,w,d,h in ((1.7,-5.6,1.1,1.7,1.2),(3.0,-5.9,.9,.9,1.0)):
        m.box(x0,x0+w,y0,y0+d,.15,.3,'concrete',CONC,'d'); m.box(x0+.05,x0+w-.05,y0+.05,y0+d-.05,.3,.3+h,'metal_panel',UNIT,'d')
        if not lod:
            m.tube((x0+w/2,y0+d/2,.3+h),(x0+w/2,y0+d/2,.34+h),min(w,d)*.3,n=10,slot='metal',color='#54585a')
    if lod: return
    # walk from the lot to the door, a slab down into the ground
    def walk(f,L): bx(f,0,L,-1.1,1.1,.1,.52,'#b4b1a8','concrete','d')
    face(m,(9.1,-9.2),(5.9,-3.7),walk)

def build(b,lod,m,pieces):
    roof(m,BARP,BAR); roof(m,EASTP,ROOF)
    roof(m,[(-10.71,-10.35),(-8.2,-7.6),(-7.3,-3.0),(-5.7,3.0),(-5.0,11.3),(-7.3,14.0),(-9.94,13.83),(-16.72,8.59),(-18.28,8.81),(-23.38,4.77),
            (-23.6,3.27),(-27.77,.06),(-28.74,-6.78),(-25.72,-10.72),(-21.44,-11.32),(-18.8,-9.21)],WEST,'#c4c6c4')
    bar_walls(m,lod); west(m,lod); east_walls(m,lod); cube(m,lod); roof_things(m,lod); panels(m,lod); site(m,lod)
