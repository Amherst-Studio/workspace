"""The white clapboard Greek Revival house with its wings on Main Street, between downtown Amherst and East Amherst, used by
Amherst Dental Group (toa-9557): a two-storey gable-front house on the east, a lower one-and-a-half-storey wing
standing forward on the west, a low cross block joining them and a rear ell, around a small front court.

MEASURED  Outline from records/buildings.json. Laser scan (scan/toa-9557.npz, x east, y north): house ridge north-south
          at x 7.8, 8.86 m, eaves 6.0; rear ell ridge 6.95 at x 7.1, eaves 4.5; west wing ridge 7.07 at x -5.4,
          eaves 4.45, its west roof running down to 3.2 over the low bay; cross block ridge 5.3 at y 2.65, eaves 3.2,
          its north slope rising on to meet the wing ridge; low strip east of the ell 3.2 to 2.9; rear vestibule 3.3.
          A large tree hides the north-west corner of the roof in the scan.
FOUND     Outline, position and the business: OpenStreetMap (way 217240249 and a dentist node, Amherst Dental Group).
          Front photos on the practice's own site, amherstdental.net (tour page and front page): white clapboard,
          grey shutters, pediment with a round-headed window, three bays, grey front door with sidelights at the east,
          the wing's paired windows, the white sign with purple and teal lettering near the street, black lamp posts
          with round globes. MassGIS 2023 aerial: still standing, roof colours (brown-grey on house and ell, grey on
          the rest), the valleys of the wing roof, four skylights, rear deck and walks.
INFERRED  The front is the south side towards Main Street; window heights read off the photos; the stair record at the
          south-west is a side door in the low bay; the chimney stub from a high return in the scan.
          Colours measured against the front photo (out/research/toa-9557.md).
MADE UP   The back (north) and the west side: windows, doors, rear landing, stairs, ramp, railings, vestibule, meters,
          condensers, gutters. The left lower window of the wing's gable, hidden in the photos by the sign.
"""
import math
from mesh import Mesh
from letters import sign

NAME='cloud_college_and_southeast_dental_group'; IDS=['toa-9557']

CLAP='#ebeae5'; TRIM='#f3f2ed'; GLASS='#323f49'; SHUT='#918d86'; SHUT2='#83807a'; SHUTW='#a2adb0'; SHUTW2='#939da1'; DOOR='#777f83'
STONE='#8a867d'; CONC='#9c998f'; DARK='#33373a'; ALU='#a6a9ac'; ROOFH='#9e9484'; ROOFG='#a9a297'; WOOD='#8d877c'
ZB=-.85

def q(f,x0,x1,z0,z1,d,color,slot='paint'):
    if x1-x0>.002 and z1-z0>.002: f.poly([(x0,-d,z0),(x1,-d,z0),(x1,-d,z1),(x0,-d,z1)],slot,color)
def bx(f,x0,x1,d0,d1,z0,z1,color,slot='paint',skip='b'): f.box(x0,x1,-d1,-d0,z0,z1,slot,color,skip)

def W(x,w,z0,z1,**k): return dict(x0=x-w/2,x1=x+w/2,z0=z0,z1=z1,**k)
def wall(f,x0,x1,z0,z1,tone,slot,ops):
    cuts=sorted({x0,x1,*[o['x0'] for o in ops],*[o['x1'] for o in ops]})
    for a,b in zip(cuts,cuts[1:]):
        if b-a<.003: continue
        z=z0
        for o in sorted((o for o in ops if o['x0']<a+.001 and o['x1']>b-.001),key=lambda o:o['z0']):
            q(f,a,b,z,o['z0'],0,tone,slot); z=o['z1']
        q(f,a,b,z,z1,0,tone,slot)

def reveal(f,x0,x1,z0,z1,dp,color):
    for p in ([(x0,0,z0),(x1,0,z0),(x1,dp,z0),(x0,dp,z0)],[(x0,dp,z1),(x1,dp,z1),(x1,0,z1),(x0,0,z1)],
              [(x0,0,z0),(x0,dp,z0),(x0,dp,z1),(x0,0,z1)],[(x1,dp,z0),(x1,0,z0),(x1,0,z1),(x1,dp,z1)]):
        f.poly(p,'paint',color)

def shutter(f,a,b,z0,z1,c=(SHUT,SHUT2)):
    bx(f,a,b,0,.04,z0,z1,c[0])
    n=int((z1-z0)/.13)
    for i in range(1,n):
        if i==n//2: continue
        z=z0+i*(z1-z0)/n; bx(f,a+.05,b-.05,.04,.055,z-.03,z+.02,c[1],skip='bd')

def window(f,o,lod):
    """A double-hung window (n of them side by side). flat=True: laid on the wall, for the gables."""
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1']; flat=o.get('flat'); g=.014 if flat else -.09
    sw=o.get('shut',0); sc=(SHUTW,SHUTW2) if o.get('blue') else (SHUT,SHUT2)
    if lod:
        q(f,x0,x1,z0,z1,.02,GLASS,'glass')
        if sw: q(f,x0-sw-.1,x0-.1,z0,z1,.02,sc[0]); q(f,x1+.1,x1+sw+.1,z0,z1,.02,sc[0])
        return
    if not flat: reveal(f,x0,x1,z0,z1,.09,TRIM)
    q(f,x0,x1,z0,z1,g,GLASS,'glass'); k=g-.004
    bx(f,x0-.09,x0+.04,k,.045,z0,z1,TRIM); bx(f,x1-.04,x1+.09,k,.045,z0,z1,TRIM)
    bx(f,x0-.12,x1+.12,k,.075,z1-.025,z1+.12,TRIM); bx(f,x0-.13,x1+.13,k,.11,z0-.08,z0+.035,TRIM)
    n=o.get('n',1)
    for i in range(n):
        a=x0+(x1-x0)*i/n; b=x0+(x1-x0)*(i+1)/n; zm=(z0+z1)/2
        if i: bx(f,a-.045,a+.045,k,g+.07,z0,z1,TRIM)
        bx(f,a,b,k,g+.045,zm-.028,zm+.028,TRIM)
        c=o.get('cols',2)
        for j in range(1,c+1): x=a+(b-a)*j/(c+1); bx(f,x-.011,x+.011,k,g+.024,z0,z1,TRIM)
        for z in ((z0+zm)/2,(zm+z1)/2): bx(f,a,b,k,g+.016,z-.011,z+.011,TRIM)
    if sw: shutter(f,x0-.1-sw,x0-.1,z0,z1,sc); shutter(f,x1+.1,x1+.1+sw,z0,z1,sc)

def door(f,x0,x1,z0,lod,color=DOOR,h=2.1,side=0,glazed=False):
    z1=z0+h
    if lod: q(f,x0-side,x1+side,z0,z1,.02,color); return
    a,b=x0-side,x1+side
    reveal(f,a,b,z0,z1,.14,TRIM); q(f,a,b,z0,z1,-.14,color)
    if side:
        for u,v in ((a,x0-.1),(x1+.1,b)):
            q(f,u+.05,v,z0+.6,z1-.12,-.13,GLASS,'glass')
            for j in range(1,4): z=z0+.6+j*(h-.72)/4; bx(f,u+.05,v,-.135,-.115,z-.012,z+.012,TRIM)
        for u in (x0-.1,x1): bx(f,u,u+.1,-.14,.03,z0,z1,TRIM)
    w=x1-x0
    for u in (x0+.1,x0+w/2+.03):
        for c,d in ((.2,.75),(.95,1.55),(1.68,1.95)):
            if glazed and c>.9: continue
            bx(f,u,u+w/2-.13,-.14,-.115,z0+c,z0+d,color)
    if glazed: q(f,x0+.12,x1-.12,z0+1.0,z1-.15,-.128,GLASS,'glass'); bx(f,(x0+x1)/2-.015,(x0+x1)/2+.015,-.13,-.11,z0+1.0,z1-.15,color)
    f.tube((x1-.11,.09,z0+1.0),(x1-.11,.05,z0+1.0),.04,n=8,slot='metal',color='#b49a5c')
    bx(f,a-.14,a+.01,-.14,.055,z0,z1,TRIM); bx(f,b-.01,b+.14,-.14,.055,z0,z1,TRIM)
    bx(f,a-.17,b+.17,-.14,.09,z1-.01,z1+.2,TRIM); bx(f,a-.22,b+.22,-.14,.16,z1+.2,z1+.28,TRIM)
    bx(f,a-.04,b+.04,-.14,.06,z0-.06,z0+.012,STONE,'stone')

def lamp(f,x,z):
    bx(f,x-.06,x+.06,0,.03,z,z+.22,DARK,'metal'); bx(f,x-.08,x+.08,.03,.17,z+.02,z+.22,'#e8dcb8','lit_glass')
    bx(f,x-.11,x+.11,.02,.2,z+.22,z+.28,DARK,'metal')
def spout(f,x,z1,z0=-.35):
    f.tube((x,-.08,z0+.18),(x,-.08,z1),.045,n=6,slot='metal',color=TRIM,caps=False)
    f.tube((x,-.08,z0+.18),(x,-.36,z0+.06),.045,n=6,slot='metal',color=TRIM,caps=False)
def meter(f,x,z):
    bx(f,x-.15,x+.15,0,.13,z,z+.42,'#8b9092','metal')
    f.tube((x,-.13,z+.27),(x,-.19,z+.27),.095,n=10,slot='glass',color='#9fb0b8')
    f.tube((x,-.06,-.4),(x,-.06,z),.03,n=5,slot='metal',color=ALU,caps=False)
def condenser(f,x,z=-.4):
    bx(f,x-.55,x+.55,.2,1.0,z,z+.1,CONC,'concrete'); bx(f,x-.45,x+.45,.27,.93,z+.1,z+.88,'#a9aca6','metal')
    for i in range(6): bx(f,x-.4,x+.4,.93,.945,z+.2+i*.1,z+.24+i*.1,DARK,'metal')
    f.tube((x,-.6,z+.88),(x,-.6,z+.91),.27,n=12,slot='metal',color=DARK)

def run(m,a,b,top,ops,lod,zb=ZB,z0=None,tone=CLAP,corners=True,extra=None,gable=None,over=()):
    """A wall from a to b (walked counter-clockwise), windows W and doors W(door=colour).
    gable=(x along the wall of the ridge, ridge z): triangle above the top. over: windows laid on the gable."""
    def fn(f,L):
        base=zb if z0 is None else z0
        wall(f,0,L,base,top,tone,'clapboard',[dict(o,x0=o['x0']-o.get('side',0),x1=o['x1']+o.get('side',0)) for o in ops])
        if gable:
            gx,gz=gable
            f.poly([(0,0,top),(L,0,top),(gx,0,gz)],'clapboard',tone)
        for o in list(ops)+list(over):
            if 'door' in o: door(f,o['x0'],o['x1'],o['z0'],lod,o['door'],side=o.get('side',0),glazed=o.get('glazed',False))
            else: window(f,o,lod)
        if lod: return
        if z0 is None:
            x=0
            for o in sorted((o for o in ops if o['z0']<.3),key=lambda o:o['x0'])+[W(L,0,0,0)]:
                e=o['x0']-o.get('side',0)
                if e>x+.01: bx(f,x,e,0,.04,zb,.02,STONE,'stone',skip='bd'); bx(f,x,e,0,.06,.02,.14,TRIM)
                x=o['x1']+o.get('side',0)
        if corners:
            for x in (0,L-.16): bx(f,x,x+.16,0,.04,.14 if z0 is None else base,top,TRIM,skip='bd')
        if extra: extra(f,L)
    L=math.dist(a,b); f=Mesh(); fn(f,L)
    m.add(f,at=(a[0],a[1],0),yaw=math.atan2(b[1]-a[1],b[0]-a[0]))

def slope(m,pts,color,lod,eaves=(),th=.16):
    """One roof plane (corners counter-clockwise from above, with z); eaves = indices of edges that get a fascia."""
    m.poly(pts,'roof_asphalt',color)
    if not lod: m.poly([(x,y,z-th) for x,y,z in reversed(pts)],'paint',TRIM)
    for i in eaves:
        a,b=pts[i],pts[(i+1)%len(pts)]
        m.poly([(a[0],a[1],a[2]-th-.02),(b[0],b[1],b[2]-th-.02),(b[0],b[1],b[2]+.01),(a[0],a[1],a[2]+.01)],'paint',TRIM)

def rail(m,a,b,za,zb,lod,posts=True):
    """White wooden railing from a to b, deck heights za, zb."""
    if lod: return
    L=math.dist(a,b); n=max(1,int(L/.16))
    at=lambda t,dz: (a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,za+(zb-za)*t+dz)
    m.tube(at(0,.95),at(1,.95),.045,n=6,slot='paint',color=TRIM); m.tube(at(0,.12),at(1,.12),.03,n=4,slot='paint',color=TRIM)
    for i in range(1,n): m.tube(at(i/n,.12),at(i/n,.93),.018,n=4,slot='paint',color=TRIM,caps=False)
    for t in (0,1): m.tube(at(t,-.05),at(t,1.05),.06,n=8,slot='paint',color=TRIM)

# ---- roof surfaces
def zH(x): return 8.86-.67*abs(x-7.77)                       # house, ridge north-south
def zE(x): return 6.95-.685*abs(x-7.12)                      # rear ell
def zG(x): return 7.07-.622*abs(x+5.43)                      # west wing
def zS(y): return 4.43+.33*y                                 # cross block, south slope
def zN(y): return 6.19-.33*y                                 # cross block, north slope

def build(b,lod,m,pieces):
    house(m,lod); wing(m,lod); cross(m,lod); ell(m,lod); back(m,lod); yard(m,lod)

def house(m,lod):
    X0,X1,Y0,Y1=3.64,11.93,-7.1,3.5; T=5.95; xm=7.77-X0; zr=zH(7.77)-.1
    def front(f,L):
        bx(f,0,L,0,.07,5.3,5.62,TRIM)                        # frieze and the pediment's bed cornice
        bx(f,-.16,L+.16,0,.17,5.62,5.76,TRIM); bx(f,-.3,L+.3,0,.3,5.76,5.92,TRIM)
        for x in (0,L-.26): bx(f,x,x+.26,0,.07,.14,5.12,TRIM,skip='bd'); bx(f,x-.03,x+.29,0,.1,5.12,5.3,TRIM)
        for u,v in ((0,xm),(L,xm)):                          # raking cornice on the wall under the verge
            za,zc=zH(X0+u)-.16,zH(X0+v)-.16
            pts=[(u,-.09,za-.24),(v,-.09,zc-.24),(v,-.09,zc),(u,-.09,za)]
            f.poly(pts if u<v else pts[::-1],'paint',TRIM)
        lamp(f,10.1-X0+1.35,1.6)
    def arch(f):
        x,z0,zs,r=7.65-X0,6.2,6.88,.38
        pts=[(x-r,-.02,z0),(x+r,-.02,z0)]+[(x+r*math.cos(t),-.02,zs+r*math.sin(t)) for t in [math.pi*i/10 for i in range(11)]]
        f.poly(pts,'glass',GLASS)
        if lod: return
        rim=[(x+r,z0)]+[(x+r*math.cos(math.pi*i/10),zs+r*math.sin(math.pi*i/10)) for i in range(11)]+[(x-r,z0)]
        for (u,za),(v,zc) in zip(rim,rim[1:]): f.tube((u,-.04,za),(v,-.04,zc),.055,n=6,slot='paint',color=TRIM)
        bx(f,x-r-.1,x+r+.1,0,.1,z0-.09,z0+.02,TRIM)
        bx(f,x-.012,x+.012,.018,.04,z0,zs+r,TRIM)
        for z in (z0+.36,zs): bx(f,x-r,x+r,.018,.035,z-.012,z+.012,TRIM)
    up=[W(x-X0,.8,3.15,4.62,shut=.42) for x in (5.35,7.6,9.95)]
    dn=[W(x-X0,.98,.62,2.22,shut=.4,cols=1) for x in (5.35,7.6)]
    dn.append(W(10.05-X0,1.05,0,2.1,door=DOOR,side=.34))
    def fr(f,L): front(f,L); arch(f)
    run(m,(X0,Y0),(X1,Y0),T,up+dn,lod,corners=False,extra=fr,gable=(xm,zr))
    if lod:                                                  # far: the arch and the cornice
        f=Mesh(); arch(f); bx(f,-.3,X1-X0+.3,0,.3,5.62,5.92,TRIM); m.add(f,at=(X0,Y0,0))
    side=[W(y,.82,3.15,4.62,shut=.42) for y in (1.9,5.3,8.7)]+[W(y,.86,.68,2.22,shut=.42) for y in (1.9,5.3,8.7)]
    def eext(f,L): spout(f,.3,5.7); spout(f,L-.3,5.7); bx(f,0,L,0,.05,5.45,T-.02,TRIM)
    run(m,(X1,Y0),(X1,Y1),T,side,lod,extra=eext)
    def wext(f,L): bx(f,0,L,0,.05,5.45,T-.02,TRIM)
    run(m,(X0,Y1),(X0,Y0),T,[W(8.6,.82,3.3,4.62,shut=.42),W(8.6,.86,.68,2.22,shut=.42)],lod,extra=wext)
    run(m,(X1,Y1),(X0,Y1),T,[],lod,corners=False,gable=(X1-7.77,zr),
        over=[W(X1-5.6,.75,6.27,7.0,flat=True),W(X1-9.5,.8,5.95,7.0,flat=True)])
    xe0,xe1,y0,y1=3.32,12.27,-7.42,3.72
    slope(m,[(xe0,y0,zH(xe0)),(7.77,y0,zH(7.77)),(7.77,y1,zH(7.77)),(xe0,y1,zH(xe0))],ROOFH,lod,(0,2,3))
    slope(m,[(7.77,y0,zH(7.77)),(xe1,y0,zH(xe1)),(xe1,y1,zH(xe1)),(7.77,y1,zH(7.77))],ROOFH,lod,(0,1,2))
    m.box(7.3,7.95,-1.95,-1.35,8.3,9.55,'brick','#8a4f40',skip='d')
    m.box(7.25,8.0,-2.0,-1.3,9.55,9.65,'concrete',CONC)
    # stone steps at the front door
    for i,(d,z) in enumerate(((.55,-.01),(.9,-.19),(1.25,-.34))):
        m.box(9.1-i*.12,11.1+i*.12,-7.1-d,-7.1 if i==0 else -7.1-d+.36,ZB,z,'stone',STONE,skip='d')
    if not lod:
        for x,s in ((xe0,-1),(xe1,1)): m.tube((x,-7.4,zH(x)-.1),(x,3.7,zH(x)-.1),.075,n=4,slot='paint',color=TRIM)

def wing(m,lod):
    X0,X1,Y0=-9.6,-1.08,-13.4; T=4.45; xm=-5.43-X0; zr=zG(-5.43)-.1
    def fr(f,L):
        lamp(f,xm,2.3); spout(f,L-.25,4.2)
    run(m,(X0,Y0),(X1,Y0),T,[W(-7.6-X0,1.7,1.0,2.3,n=2,shut=.36,blue=1),W(-3.15-X0,1.7,1.0,2.3,n=2,shut=.36,blue=1)],lod,extra=fr,
        gable=(xm,zr),over=[W(xm,1.7,3.75,5.05,n=2,shut=.36,flat=True,blue=1)])
    # east side, on the front court; runs on under the cross block's roof
    def ee(f,L): spout(f,.25,4.2); lamp(f,9.2,2.1)
    run(m,(X1,Y0),(X1,-3.72),T,[W(y,1.6,1.05,2.3,n=2,shut=.3,blue=1) for y in (2.0,5.0,7.9)],lod,extra=ee)
    run(m,(X1,-3.72),(X1,.25),T,[],lod,z0=3.0,corners=False)
    run(m,(X0,.25),(X0,-3.72),T,[],lod,z0=3.0,corners=False)
    run(m,(X0,-3.72),(X0,Y0),T,[W(1.2,.85,1.0,2.3),W(1.2,.85,2.95,4.0),W(8.0,.85,3.0,4.0)],lod)
    # low bay under the run-down west roof
    BX=-11.55
    def baytop(x): return zG(x)-.1
    def bayend(y,a,c):
        run(m,(a,y),(c,y),3.08,[W(1.05,.95,0,2.1,door=DOOR,glazed=True)] if a<c else [],lod)
        za,zc=baytop(a),baytop(c)
        if za>zc: m.poly([(a,y,3.08),(c,y,3.08),(a,y,za)],'clapboard',CLAP)
        else: m.poly([(a,y,3.08),(c,y,3.08),(c,y,zc)],'clapboard',CLAP)
    bayend(-10.05,BX,X0); bayend(-7.12,X0,BX)
    run(m,(BX,-7.12),(BX,-10.05),3.08,[W(1.45,1.4,1.0,2.2,n=2)],lod)
    # side door's landing and steps
    for i,(y,z) in enumerate(((-10.05,-.02),(-10.75,-.22),(-11.1,-.42),(-11.45,-.6))):
        m.box(-11.05,-9.95,y-(.7 if i==0 else .35),y,ZB,z,'wood',WOOD,skip='d')
    rail(m,(-11.05,-10.1),(-11.05,-11.7),0,-.6,lod)
    # roof: wing slopes cut along the valleys with the cross block
    y0=-13.68; r=-5.43; ya=-2.67; yb=2.65; d=2.83
    for s,xe,col in ((-1,-9.88,ROOFG),(1,-.8,ROOFG)):
        de=abs(xe-r); yv=(zG(xe)-4.43)/.33
        pts=[(xe,y0,zG(xe)),(r,y0,zG(r)),(r,ya,zG(r)),(r+s*d,yb,zG(r+s*d)),(xe,yv,zG(xe))]
        if s>0: pts=[pts[1],pts[0],pts[4],pts[3],pts[2]]; ev=(0,1)
        else: ev=(0,4)
        slope(m,pts,col,lod,ev)
    slope(m,[(-11.8,-10.3,zG(-11.8)),(-9.88,-10.3,zG(-9.88)),(-9.88,-6.9,zG(-9.88)),(-11.8,-6.9,zG(-11.8))],ROOFG,lod,(0,2,3))
    m.poly([(r-d,yb,zN(yb)),(r,ya,zN(ya)),(r+d,yb,zN(yb))],'roof_asphalt',ROOFG)
    for u,y in ((-7.9,-5.6),(-7.9,-10.9),(-2.8,-6.8),(-2.8,-10.9)):          # skylights
        a,c=u-.32,u+.32
        for dz,w,slot,col in ((.07,0,'metal',DARK),(.09,.08,'glass','#566672')):
            m.poly([(a+w,y-.45+w,zG(a+w)+dz),(c-w,y-.45+w,zG(c-w)+dz),(c-w,y+.45-w,zG(c-w)+dz),(a+w,y+.45-w,zG(a+w)+dz)],slot,col)
    m.tube((-3.0,-9.0,zG(-3.0)-.05),(-3.0,-9.0,zG(-3.0)+.55),.07,n=8,slot='metal',color='#8a5a3c')
    if not lod:
        for x in (-9.88,-.8): m.tube((x,-13.6,zG(x)-.1),(x,-.2,zG(x)-.1),.075,n=4,slot='paint',color=TRIM)
        m.tube((-5.43,-13.68,7.08),(-5.43,-2.7,7.08),.06,n=4,slot='roof_asphalt',color='#66686c')

def cross(m,lod):
    X0,X1,Y0,Y1=-10.72,3.64,-3.76,8.9; T=3.2; zr=zS(2.65)-.08
    # courtyard face, between wing and house: an office door and windows
    run(m,(-1.08,Y0),(X1,Y0),3.08,[W(.9,.8,1.0,2.25),W(2.5,.95,0,2.1,door=DOOR,glazed=True),W(3.9,.7,1.0,2.25)],lod,corners=False,
        extra=lambda f,L: lamp(f,1.72,1.65))
    m.box(.85,2.0,-4.55,-3.76,ZB,-.02,'concrete',CONC,skip='d'); m.box(.85,2.0,-4.95,-4.55,ZB,-.2,'concrete',CONC,skip='d')
    run(m,(X0,-4.1),(-9.6,-4.1),3.0,[],lod)
    run(m,(X0,Y1),(X0,-4.1),2.95,[W(y,.85,.9,2.25) for y in (2.0,4.6,8.3,11.2)],lod,extra=lambda f,L: (spout(f,.25,2.9),condenser(f,6.4,-.55)))
    # west gable above the eave
    m.poly([(X0,-4.1,2.95),(X0,2.65,zr),(X0,2.65,2.95)][::-1],'clapboard',CLAP)
    m.poly([(X0,2.65,2.95),(X0,2.65,zr),(X0,Y1,2.95)][::-1],'clapboard',CLAP)
    def nb(f,L):
        meter(f,L-.9,1.0); meter(f,L-1.35,1.0); spout(f,.3,3.0); lamp(f,9.0,2.2)
    # north wall, walked from east to west: x = 3.64 - u
    run(m,(X1,Y1),(X0,Y1),T,[W(1.6,.9,.9,2.25),W(3.9,1.0,0,2.1,door=DOOR,glazed=True),W(5.9,1.5,.9,2.25,n=2),W(9.1,1.0,0,2.1,door=DOOR),
        W(11.0,.85,.9,2.25),W(12.9,.85,.9,2.25)],lod,extra=nb)
    slope(m,[(-10.98,-4.35,zS(-4.35)),(3.64,-4.0,zS(-4.0)),(3.64,2.65,zS(2.65)),(-10.98,2.65,zS(2.65))],ROOFG,lod,(0,3))
    slope(m,[(-10.98,2.65,zN(2.65)),(3.64,2.65,zN(2.65)),(3.64,9.2,zN(9.2)),(-10.98,9.2,zN(9.2))],ROOFG,lod,(2,3))
    if not lod:
        m.tube((-10.9,9.22,zN(9.2)-.09),(3.64,9.22,zN(9.2)-.09),.075,n=4,slot='paint',color=TRIM)
        m.tube((-1.0,-4.05,zS(-4.0)-.09),(3.5,-4.05,zS(-4.0)-.09),.075,n=4,slot='paint',color=TRIM)
    for x,y in ((1.4,5.0),(-8.5,6.0)):
        z=zN(y); m.tube((x,y,z-.05),(x,y,z+.35),.07,n=8,slot='metal',color=ALU)
        if not lod: m.tube((x,y,z+.35),(x,y,z+.41),.11,n=8,slot='metal',color=DARK)

def ell(m,lod):
    X0,X1,Y0,Y1=3.64,10.65,3.5,10.55; T=4.45; xm=7.12-X0; zr=zE(7.12)-.1
    run(m,(X0,Y1),(X0,8.9),T,[],lod,corners=False); run(m,(X0,8.9),(X0,Y0),T,[],lod,z0=3.0,corners=False)
    run(m,(X1,Y0),(X1,Y1),T,[W(y,.85,3.36,4.26) for y in (1.8,5.2)],lod,z0=2.9,corners=False)
    # north gable: x = 10.65 - u
    run(m,(X1,Y1),(X0,Y1),T,[W(X1-5.3,1.0,0,2.1,door=DOOR,glazed=True),W(X1-5.3,.9,3.1,4.2)],lod,gable=(X1-7.12,zr),
        over=[W(X1-7.9,1.5,4.3,5.3,n=2,flat=True)])
    y0,y1=3.5,10.8
    slope(m,[(3.4,y0,zE(3.4)),(7.12,y0,zE(7.12)),(7.12,y1,zE(7.12)),(3.4,y1,zE(3.4))],ROOFH,lod,(2,3))
    slope(m,[(7.12,y0,zE(7.12)),(10.88,y0,zE(10.88)),(10.88,y1,zE(10.88)),(7.12,y1,zE(7.12))],ROOFH,lod,(1,2))
    # low strip along the east side
    run(m,(11.55,3.5),(11.55,10.45),2.78,[W(1.8,1.3,.95,2.15,n=2),W(5.0,1.3,.95,2.15,n=2)],lod)
    run(m,(11.55,10.45),(10.65,10.45),2.78,[],lod)
    m.poly([(10.65,10.45,2.78),(10.65,10.45,3.18),(11.55,10.45,2.78)][::-1],'clapboard',CLAP)
    slope(m,[(10.65,3.5,3.22),(11.78,3.5,2.85),(11.78,10.6,2.85),(10.65,10.6,3.22)],ROOFH,lod,(1,2))

def back(m,lod):
    # enclosed rear vestibule, then the landing, stairs and ramp to the parking behind (invented)
    run(m,(10.62,12.05),(7.42,12.05),3.12,[W(1.6,1.1,.95,2.15,n=2)],lod)
    run(m,(10.62,10.55),(10.62,12.05),3.12,[],lod)
    run(m,(7.42,12.05),(7.42,10.55),3.12,[W(.75,.7,1.0,2.15)],lod)
    slope(m,[(7.22,10.5,3.36),(10.82,10.5,3.36),(10.82,12.3,3.24),(7.22,12.3,3.24)],ROOFG,lod,(1,2,3))
    m.box(3.0,7.34,10.55,11.75,-.14,-.02,'wood',WOOD)
    for x in (3.1,5.2,7.3): m.box(x-.07,x+.07,11.56,11.7,ZB,-.14,'wood',WOOD,skip='du')
    for i in range(3): m.box(4.2,5.6,11.75+i*.3,12.05+i*.3,ZB,-.17-i*.18,'wood',WOOD,skip='d')
    rail(m,(5.65,11.7),(7.35,11.7),0,0,lod); rail(m,(3.2,11.7),(4.15,11.7),0,0,lod)
    # level landing at the middle back door, then a ramp westwards along the cross block
    m.box(-1.3,3.64,9.0,10.55,-.14,-.02,'wood',WOOD)
    m.poly([(-4.2,9.0,-.42),(-1.3,9.0,-.02),(-1.3,10.45,-.02),(-4.2,10.45,-.42)],'wood',WOOD)
    m.poly([(-1.3,10.45,ZB),(-1.3,10.45,-.02),(-4.2,10.45,-.42),(-4.2,10.45,ZB)],'wood',WOOD)
    m.box(-6.1,-4.85,8.9,9.6,ZB,-.03,'concrete',CONC,skip='d')
    rail(m,(-4.2,10.4),(-1.3,10.4),-.42,0,lod); rail(m,(-1.1,10.45),(2.9,10.45),0,0,lod); rail(m,(3.05,10.65),(3.05,11.55),0,0,lod)

def yard(m,lod):
    # the practice's sign near the street, and two globe lamps
    cx,y=-10.4,-18.0
    for x in (cx-1.45,cx+1.45): m.box(x-.08,x+.08,y-.08,y+.08,ZB,2.2,'paint',TRIM,skip='d')
    m.box(cx-1.37,cx+1.37,y-.05,y+.05,.55,2.05,'paint','#eceae6')
    for s,yaw,yy in ((1,0,y-.055),(-1,math.pi,y+.055)):
        sign(m,'Amherst',cx,yy,1.42,.38,yaw,.012,'paint','#6b2478',style='serif',lod=lod)
        sign(m,'DENTAL GROUP',cx,yy,.86,.22,yaw,.012,'paint','#1f7f8c',lod=lod)
        if not lod: m.box(cx-1.15,cx+1.15,yy-.006,yy+.006,1.24,1.28,'paint','#6b2478')
    for x,yy in ((12.6,-12.0),(2.0,-12.6)):
        m.tube((x,yy,ZB),(x,yy,1.75),.055,n=8,slot='metal',color=DARK)
        if not lod:
            m.lathe([(0,1.74),(.14,1.8),(.2,1.95),(.14,2.1),(0,2.16)],n=10,center=(x,yy),slot='lit_glass',color='#e6e4da')
