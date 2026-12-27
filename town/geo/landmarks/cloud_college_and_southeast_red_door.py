"""The long shop building on the south side of Main Street in the East Village of Amherst, by the Fort River
(toa-9638): a one-and-a-half-storey clapboard house front with a porch, its gable to the street, a lower cross
section, a broad low addition on the east side and a long low shop wing running south into the yard.

MEASURED  Outline from records/buildings.json. Laser scan (scan/toa-9638.npz), in a frame sheared with the
          building (u = x - 0.0345 y): front gable ridge 8.05 at u -4.45, west eave 4.75, east slope down to 4.8,
          addition roof falling on to 3.34; cross section ridge 5.52, eaves 3.73; porch roof 3.17 falling to
          2.57; wing ridge 4.07, eaves 3.05 and 3.3; south lean-to 2.81 falling to 2.3. Floor at the record's ground.
FOUND     Outline and position: OpenStreetMap way 217239123, tagged as a hair salon (name not copied).
          Red Door Salon moved into this building in 2023: Amherst Bulletin,
          https://amherstbulletin.com/2023/10/11/amherst-hair-salon-relocates-52604079/
          (whether it is still there in 2026 is not confirmed). A plumbing contractor is listed at the same
          address in search results only (less sure), which fits the trucks in the yard on the aerial.
          Still standing, pale grey roofs, parking and walk on the west side: MassGIS 2023 aerial.
INFERRED  The front is the north gable towards Main Street; the shop entrances face the parking on the west;
          one storey with attic windows (the eaves stand 4.8 m high); red front door and sign from the salon's name.
MADE UP   All wall materials and colours, every window and door, the porch posts and steps, the sign, lamps,
          gutters, meters, vents, the wing's overhead door and the lean-to's doors. No photo of a wall was found.
"""
import math
from mesh import Mesh
from letters import signband

NAME='cloud_college_and_southeast_red_door'; IDS=['toa-9638']

K=.0345
CLAP='#cbc7b8'; CLAP2='#c4c0b1'; WING='#8d877b'; TRIM='#e4e2da'; GLASS='#33424c'; GLASS2='#485964'; CONC='#9b9890'
STONE='#7f7b73'; DARK='#383c3f'; ALU='#a7abae'; RED='#8c2f2b'; ROOF1='#c9cdd0'; ROOF2='#c1c5c8'; ROOFW='#a9acae'
WOOD='#76675a'

def P(u,y): return (u+K*y,y)
def V(u,y,z): return (u+K*y,y,z)
def face(m,a,b,fn):
    """a, b in (u,y); walked counter-clockwise, so the outside is local -y."""
    p0,p1=P(*a),P(*b); f=Mesh(); L=math.dist(p0,p1); fn(f,L)
    m.add(f,at=(p0[0],p0[1],0),yaw=math.atan2(p1[1]-p0[1],p1[0]-p0[0]))
def q(f,x0,x1,z0,z1,d,color,slot='paint'):
    if x1-x0>.002 and z1-z0>.002: f.poly([(x0,-d,z0),(x1,-d,z0),(x1,-d,z1),(x0,-d,z1)],slot,color)
def bx(f,x0,x1,d0,d1,z0,z1,color,slot='paint',skip='b'): f.box(x0,x1,-d1,-d0,z0,z1,slot,color,skip)

# ---- roof heights (z of the roof surface at u, y)
def zA(u,y=0):                                     # front gable, then the addition east of u=0
    if u<=-4.45: return 4.75+(u+8.65)*(8.05-4.75)/4.2
    if u<=0: return 8.05-(u+4.45)*(8.05-4.81)/4.45
    return 4.81-u*.235
def zB(u,y=0): return min(.246*u+5.86,-.245*u+5.19)
def zW(u,y=0): return min(.253*u+3.40,-.241*u+4.69)
def zL(u,y): return 2.81+(y+22.7)*(2.81-2.30)/5.5

def W(x0,x1,z0,z1,**k): return dict(x0=x0,x1=x1,z0=z0,z1=z1,**k)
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
def window(f,o,lod):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1']
    if lod: q(f,x0,x1,z0,z1,.02,GLASS,'glass'); return
    reveal(f,x0,x1,z0,z1,.1,TRIM); q(f,x0,x1,z0,z1,-.1,o.get('glass',GLASS),'glass')
    bx(f,x0-.1,x0+.04,-.1,.045,z0,z1,TRIM); bx(f,x1-.04,x1+.1,-.1,.045,z0,z1,TRIM)
    bx(f,x0-.13,x1+.13,-.1,.07,z1-.03,z1+.13,TRIM); bx(f,x0-.14,x1+.14,-.1,.11,z0-.09,z0+.03,TRIM)
    n=o.get('n',1)
    for i in range(n):
        a=x0+(x1-x0)*i/n; b=x0+(x1-x0)*(i+1)/n
        if i: bx(f,a-.035,a+.035,-.1,-.02,z0,z1,TRIM)
        zm=(z0+z1)/2; bx(f,a,b,-.1,-.05,zm-.028,zm+.028,TRIM)
        bx(f,(a+b)/2-.012,(a+b)/2+.012,-.1,-.08,zm,z1,TRIM)

def door(f,x0,x1,z0,lod,color=TRIM,glazed=True,h=2.1):
    z1=z0+h
    if lod: q(f,x0,x1,z0,z1,.02,color); return
    reveal(f,x0,x1,z0,z1,.13,TRIM)
    q(f,x0,x1,z0,z1,-.13,color,'paint')
    if glazed:
        q(f,x0+.14,x1-.14,z0+1.05,z1-.16,-.115,GLASS,'glass')
        bx(f,(x0+x1)/2-.015,(x0+x1)/2+.015,-.115,-.095,z0+1.05,z1-.16,color)
    for a,b in ((z0+.22,z0+.82),):
        bx(f,x0+.16,x1-.16,-.13,-.11,a,b,color)
    bx(f,x1-.14,x1-.09,-.13,-.06,z0+.95,z0+1.12,ALU,'metal')
    bx(f,x0-.12,x0+.01,-.13,.045,z0,z1,TRIM); bx(f,x1-.01,x1+.12,-.13,.045,z0,z1,TRIM)
    bx(f,x0-.15,x1+.15,-.13,.07,z1-.01,z1+.15,TRIM); bx(f,x0-.05,x1+.05,-.13,.05,z0-.05,z0+.012,ALU,'metal')

def lamp(f,x,z):
    bx(f,x-.07,x+.07,0,.03,z,z+.25,DARK,'metal'); bx(f,x-.08,x+.08,.03,.17,z+.03,z+.24,'#e6d8b4','lit_glass')
    bx(f,x-.11,x+.11,.02,.2,z+.24,z+.3,DARK,'metal')
def spout(f,x,z1,z0=-.2):
    f.tube((x,-.08,z0+.18),(x,-.08,z1),.045,n=6,slot='metal',color=TRIM,caps=False)
    f.tube((x,-.08,z0+.18),(x,-.34,z0+.08),.045,n=6,slot='metal',color=TRIM,caps=False)
def meter(f,x,z):
    bx(f,x-.15,x+.15,0,.13,z,z+.42,'#8b9092','metal')
    f.tube((x,-.13,z+.27),(x,-.19,z+.27),.095,n=10,slot='glass',color='#9fb0b8')
    f.tube((x,-.06,-.2),(x,-.06,z),.03,n=5,slot='metal',color=ALU,caps=False)
def vent(f,x,z,w=.5,h=.4):
    bx(f,x-w/2,x+w/2,0,.04,z,z+h,TRIM)
    for i in range(4): bx(f,x-w/2+.05,x+w/2-.05,.04,.06,z+.05+i*h/4.5,z+.1+i*h/4.5,DARK,'metal')
def hood(f,x,z,w=1.7,d=.75):
    """Small shed hood on two brackets over a door."""
    a,b=x-w/2,x+w/2
    f.poly([(a,-d,z),(b,-d,z),(b,0,z+.3),(a,0,z+.3)],'roof_seam',ROOF2)
    f.poly([(a,0,z+.22),(b,0,z+.22),(b,-d,z-.08),(a,-d,z-.08)],'paint',TRIM)
    q(f,a,b,z-.08,z,d,TRIM)
    for s,u in ((-1,a),(1,b)):
        pts=[(u,0,z+.22),(u,-d,z-.08),(u,-d,z),(u,0,z+.3)]
        f.poly(pts if s<0 else pts[::-1],'paint',TRIM)
    for u in (a+.12,b-.12): f.tube((u,0,z-.55),(u,-d*.75,z-.08),.035,n=5,slot='paint',color=TRIM)
def step(f,x,w,top,d=1.1):
    bx(f,x-w/2,x+w/2,0,d,-.55,top-.01,CONC,'concrete')
    bx(f,x-w/2-.1,x+w/2+.1,d,d+.35,-.55,top-.18,CONC,'concrete')

def run(m,a,b,top,ops,lod,tone=CLAP,slot='clapboard',zb=-.6,boards=True,base=True,extra=None,z1fn=None):
    """A wall from a to b, windows (W) and doors (W with door=colour)."""
    def fn(f,L):
        wall(f,0,L,zb,top,tone,slot,ops)
        for o in ops:
            if 'door' in o: door(f,o['x0'],o['x1'],o['z0'],lod,o['door'],o.get('glazed',True))
            elif 'roll' in o:
                if lod: q(f,o['x0'],o['x1'],o['z0'],o['z1'],.02,'#b4b6b4'); continue
                reveal(f,o['x0'],o['x1'],o['z0'],o['z1'],.14,TRIM); q(f,o['x0'],o['x1'],o['z0'],o['z1'],-.14,'#b4b6b4','metal_panel')
                for i in range(1,6): z=o['z0']+i*(o['z1']-o['z0'])/6; bx(f,o['x0'],o['x1'],-.14,-.12,z-.015,z+.015,'#8f9294','metal')
                for i in range(4): x=o['x0']+.2+i*(o['x1']-o['x0']-.4)/4; q(f,x+.08,x+(o['x1']-o['x0']-.4)/4-.08,o['z0']+1.55,o['z0']+1.85,-.11,GLASS,'glass')
                bx(f,o['x0']-.1,o['x0'],0,.04,o['z0'],o['z1']+.1,TRIM); bx(f,o['x1'],o['x1']+.1,0,.04,o['z0'],o['z1']+.1,TRIM)
                bx(f,o['x0'],o['x1'],0,.04,o['z1'],o['z1']+.1,TRIM)
            else: window(f,o,lod)
        if lod: return
        if base and zb<0:
            x=0
            for o in sorted((o for o in ops if o['z0']<.2),key=lambda o:o['x0'])+[W(L,L,0,0)]:
                if o['x0']>x+.01: bx(f,x,o['x0'],0,.035,zb,.04,STONE,'stone',skip='bd')
                x=o['x1']
        if boards:
            for x in (0,L-.13): bx(f,x,x+.13,0,.035,.04 if base and zb<0 else zb,top,TRIM,skip='bd')
        if extra: extra(f,L)
    face(m,a,b,fn)

def band(m,a,b,zfn,lod,under=None,tone=CLAP,slot='clapboard',out=1):
    """Wall between a flat eave (or a lower roof `under`) and a roof profile zfn(u), along constant y; u runs a to b."""
    (u0,y),(u1,_)=a,b; n=48
    us=sorted({u0+(u1-u0)*i/n for i in range(n+1)}|{v for v in (-4.45,-1.36,0.0,2.6) if min(u0,u1)<v<max(u0,u1)},reverse=u1<u0)
    for s,t in zip(us,us[1:]):
        l0=under(s) if callable(under) else under; l1=under(t) if callable(under) else under
        h0=zfn(s)-.03; h1=zfn(t)-.03
        if h0<=l0+.002 and h1<=l1+.002: continue
        h0=max(h0,l0); h1=max(h1,l1)
        pts=[V(s,y,l0),V(t,y,l1),V(t,y,h1),V(s,y,h0)]
        pts=[p for i,p in enumerate(pts) if i==0 or math.dist(p,pts[i-1])>1e-4]
        if len(pts)>2 and math.dist(pts[0],pts[-1])<1e-4: pts.pop()
        if len(pts)>2: m.poly(pts,slot,tone)

def roofpane(m,u0,u1,y0,y1,zfn,color,lod,slot='roof_seam',seams=True,th=.14,edges='lrfb'):
    """One plane of roof from u0 to u1, y0..y1, with a fascia on the listed edges (l/r = u ends, f = south, b = north)."""
    a,b,c,d=V(u0,y0,zfn(u0,y0)),V(u1,y0,zfn(u1,y0)),V(u1,y1,zfn(u1,y1)),V(u0,y1,zfn(u0,y1))
    m.poly([a,b,c,d],slot,color)
    low=lambda p:(p[0],p[1],p[2]-th)
    m.poly([low(d),low(c),low(b),low(a)],'paint',TRIM)
    for k,(p,r) in dict(f=(a,b),r=(b,c),b=(c,d),l=(d,a)).items():
        if k in edges: m.poly([low(p),low(r),r,p],'paint',TRIM)
    if seams and not lod:
        yy=y0+.45
        while yy<y1-.2:
            m.tube(V(u0,yy,zfn(u0,yy)+.012),V(u1,yy,zfn(u1,yy)+.012),.016,n=4,slot='metal',color=color,caps=False); yy+=.6

def gutter(m,u,y0,y1,z):
    m.tube(V(u,y0,z),V(u,y1,z),.07,n=6,slot='metal',color=TRIM)

def build(b,lod,m,pieces):
    # ------------------------------------------------ front gable and addition: north front at y 19.1 / 18.65
    FW,FE,FA=-8.42,0.0,5.95
    # front, west part, under the porch: red salon door, two shop windows, two attic windows above the porch
    def u2x(u,u0): return u-u0
    ops=[W(u2x(-4.95,FW),u2x(-3.95,FW),.02,2.12,door=RED),
         W(u2x(-7.75,FW),u2x(-5.95,FW),.75,2.3,n=2),W(u2x(-2.95,FW),u2x(-.75,FW),.75,2.3,n=2),
         W(u2x(-7.3,FW),u2x(-6.35,FW),3.45,4.7),W(u2x(-2.15,FW),u2x(-1.2,FW),3.45,4.7)]
    # walls are walked counter-clockwise, so the north wall runs westwards: mirror the openings
    Lw=FE-FW
    mir=[dict(o,x0=Lw-o['x1'],x1=Lw-o['x0']) for o in ops]
    def north_extra(f,L):
        X=lambda u:FE-u
        if lod: q(f,X(-2.55),X(-5.95),3.4,4.05,.03,RED); return
        signband(f,'RED DOOR SALON',X(-2.55),X(-5.95),0,3.4,4.05,color=TRIM,band=RED,proud=.07,margin=.18)
        vent(f,X(-4.45),6.1,.7,.55); lamp(f,X(-3.5),1.6); step(f,X(-4.45),1.6,.02,.5); spout(f,L-.2,4.7,-.02)
    run(m,(FE,19.1),(FW,19.1),4.78,mir,lod,extra=north_extra,zb=-.5)
    band(m,(FE,19.1),(FW,19.1),zA,lod,under=4.78)
    # front, addition part
    La=FA-FE
    run(m,(FA,18.65),(FE,18.65),3.3,[W(.75,2.35,.8,2.25,n=2),W(3.05,4.0,.02,2.12,door='#59655c'),W(4.75,5.65,.8,2.25)],lod,
        extra=lambda f,L:None if lod else (lamp(f,2.7,1.6),step(f,3.52,1.6,.02,.8),spout(f,.2,3.2)))
    band(m,(FA,18.65),(FE,18.65),zA,lod,under=3.3)
    run(m,(FE,18.65),(FE,19.1),4.8,[],lod,boards=False,zb=-.5)
    # shallow canopy over the addition's front
    zc=lambda u,y:3.12-(y-18.65)*.33
    roofpane(m,0,6.05,18.65,19.6,zc,ROOF2,lod,seams=False,th=.16,edges='rb')
    # porch: deck, posts, roof, beam
    zp=lambda u,y:3.18-(y-19.1)*.21
    roofpane(m,-8.6,.55,19.1,22.1,zp,ROOF2,lod,edges='lrb',th=.12)
    PU=(-8.3,-5.6,-3.3,-.55,.35)
    m.box(-8.5+K*20.6,.45+K*20.6,19.1,21.95,-.5,-.02,'concrete',CONC,'d')
    for u in (-8.3,-5.75,-3.15,.3):
        x,y=P(u,21.8)
        m.box(x-.075,x+.075,y-.075,y+.075,-.02,2.38,'paint',TRIM,'d')
        if not lod:
            m.box(x-.11,x+.11,y-.11,y+.11,-.02,.14,'paint',TRIM,'d'); m.box(x-.11,x+.11,y-.11,y+.11,2.18,2.28,'paint',TRIM,'')
    x0,y0=P(-8.45,21.8); x1,_=P(.45,21.8)
    m.box(x0,x1,y0-.09,y0+.09,2.3,2.5,'paint',TRIM,'')
    for u in (-8.3,.3):
        x,y=P(u,19.1); m.box(x-.06,x+.06,y,21.8,2.36,2.52,'paint',TRIM,'f')
    # west wall of the front block: two entrances under hoods, shop windows, small attic windows
    def west_front(f,L):
        if lod: return
        for x in (4.55,12.45): hood(f,x,2.45); step(f,x,1.5,.02,.8); lamp(f,x+.85,1.6)
        spout(f,.22,4.7); spout(f,L-.22,4.7); meter(f,3.1,1.0); meter(f,3.5,1.0)
    Lw=19.1-2.6
    run(m,(FW,19.1),(FW,2.6),4.78,
        [W(.8,2.8,.8,2.3,n=2),W(4.05,5.05,.02,2.12,door=TRIM),W(6.4,8.4,.8,2.3,n=2),W(9.2,10.2,.8,2.3),W(11.95,12.95,.02,2.12,door='#59655c'),
         W(13.9,15.5,.8,2.3,n=2),
         W(1.4,2.25,3.45,4.35),W(7.0,7.85,3.45,4.35),W(14.3,15.15,3.45,4.35)],lod,extra=west_front)
    # east wall of the addition and on under the cross section
    def east(f,L):
        if lod: return
        spout(f,.25,3.3,-.3); spout(f,L-.25,3.3,-.3); vent(f,L*.33,2.4)
    run(m,(FA,-5.6),(FA,18.65),3.3,
        [W(2.0,3.4,1.0,2.25,n=2),W(5.6,6.5,.02,2.12,door='#59655c',glazed=False),W(8.8,10.2,1.0,2.25,n=2),W(13.6,15.0,1.0,2.25,n=2),
         W(17.4,18.8,1.0,2.25,n=2),W(21.4,22.8,1.0,2.25,n=2)],lod,extra=east,zb=-.9)
    def upper(f,L): q(f,0,L,3.3,3.72,0,CLAP,'clapboard')
    face(m,(FA,-5.6),(FA,2.6),upper)
    # front block roofs
    roofpane(m,-8.68,-4.45,2.48,19.35,zA,ROOF1,lod,edges='lfb')
    roofpane(m,-4.45,0,2.48,19.35,zA,ROOF1,lod,edges='fb')
    roofpane(m,0,6.2,2.48,18.8,zA,ROOF1,lod,edges='rfb')
    if not lod:
        m.tube(V(-4.45,2.55,8.07),V(-4.45,19.4,8.07),.08,n=6,slot='metal',color=ALU)
        for y in (2.48,19.36):                  # rake boards
            for s,t in ((-8.68,-4.45),(-4.45,0)):
                m.tube(V(s,y,zA(s)-.09),V(t,y,zA(t)-.09),.09,n=4,slot='paint',color=TRIM)
        gutter(m,-8.74,2.6,19.3,4.66); gutter(m,6.26,2.6,18.75,3.27)
    # the step between the front block and the cross section
    band(m,(-8.42,2.6),(6.2,2.6),zA,lod,under=lambda u:max(zB(u),3.3) if u>-8.42 else 3.7)
    band(m,(6.2,2.6),(-8.42,2.6),zB,lod,under=lambda u:max(zA(u),3.3))
    # ------------------------------------------------ cross section, y -5.6 .. 2.6
    run(m,(FW,2.6),(FW,-5.6),3.74,[W(.9,2.9,.8,2.3,n=2),W(3.6,4.6,.02,2.12,door=TRIM),W(5.4,7.4,.8,2.3,n=2)],lod,
        extra=lambda f,L:None if lod else (hood(f,4.1,2.45),step(f,4.1,1.5,.02,.8),lamp(f,4.95,1.6),spout(f,L-.22,3.65)))
    def south(f,L):
        if not lod: bx(f,0,.13,0,.035,.04,3.74,TRIM,skip='bd'); spout(f,.22,3.65); meter(f,3.35,1.0)
    run(m,(FW,-5.6),(-1.3,-5.6),3.74,[W(1.0,2.4,.8,2.25,n=2),W(4.3,5.7,.8,2.25,n=2)],lod,extra=south,boards=False)
    band(m,(-8.42,-5.6),(-1.3,-5.6),zB,lod,under=3.74)
    band(m,(-1.3,-5.6),(5.95,-5.6),zB,lod,under=zW)
    roofpane(m,-8.68,-1.36,-5.8,2.6,zB,ROOF2,lod,edges='lf')
    roofpane(m,-1.36,6.25,-5.8,2.6,zB,ROOF2,lod,edges='rf')
    if not lod:
        gutter(m,-8.73,-5.75,2.6,3.66)
        for s,t in ((-8.68,-1.36),(-1.36,6.25)): m.tube(V(s,-5.8,zB(s)-.09),V(t,-5.8,zB(t)-.09),.09,n=4,slot='paint',color=TRIM)
    # ------------------------------------------------ shop wing, y -22.7 .. -5.6
    WW,WE=-1.3,6.4
    def wingw(f,L):
        if lod: return
        for x in (2.2,12.3): lamp(f,x,2.3)
        step(f,2.95,1.4,.0,.7); spout(f,L-.2,3.0); vent(f,12.0,2.2,.45,.35)
    run(m,(WW,-5.6),(WW,-22.7),3.07,[W(.8,1.7,1.1,2.2),W(2.5,3.45,.02,2.12,door='#67706f',glazed=False),W(5.0,6.4,1.0,2.2,n=2),
        dict(W(8.0,11.0,-.12,2.65),roll=1),W(13.2,14.6,1.0,2.2,n=2),W(15.3,16.2,1.0,2.2)],lod,tone=WING,slot='board_batten',extra=wingw)
    def winge(f,L):
        if not lod: spout(f,.2,3.25,-.6); spout(f,L-.2,3.25,-.6); vent(f,8.0,1.9)
    run(m,(WE,-22.7),(WE,-5.6),3.3,[W(2.0,3.2,1.2,2.2,n=2),W(7.0,8.2-.9,1.2,2.2),W(10.5,11.7,1.2,2.2,n=2),W(14.2,15.4,1.2,2.2,n=2)],lod,
        tone=WING,slot='board_batten',zb=-1.2,extra=winge)
    run(m,(FA,-5.6),(WE,-5.6),3.25,[],lod,tone=WING,slot='board_batten',boards=False,zb=-1.0)
    band(m,(WW,-22.7),(WE,-22.7),zW,lod,under=2.76,tone=WING,slot='board_batten')
    def wsouth(f,L): q(f,0,L,-.9,2.76,0,WING,'board_batten')
    face(m,(WW,-22.7),(.05,-22.7),wsouth)
    roofpane(m,-1.58,2.6,-22.95,-5.6,zW,ROOFW,lod,edges='lf')
    roofpane(m,2.6,6.62,-22.95,-5.6,zW,ROOFW,lod,edges='rf')
    if not lod:
        gutter(m,-1.64,-22.9,-5.65,2.92); gutter(m,6.68,-22.9,-5.65,3.0)
    # ------------------------------------------------ lean-to at the south end
    LW,LE=.05,6.35
    for a,c,zb in (((LW,-22.7),(LW,-28.15),-.7),((LE,-28.15),(LE,-22.7),-1.4)):
        def fn(f,L,a=a,c=c,zb=zb):
            za=zL(0,a[1])-.08; zc_=zL(0,c[1])-.08
            f.poly([(0,0,zb),(L,0,zb),(L,0,zc_),(0,0,za)],'board_batten',WING)
            if a[0]==LW:
                q(f,1.0,3.6,-.15,1.98,.012,'#5f594f','wood')
                if not lod:
                    for x in (1.0,2.3,3.6): bx(f,x-.05,x+.05,0,.045,-.15,1.98,TRIM)
                    bx(f,.95,3.65,0,.045,1.98,2.08,TRIM)
                    for x in (2.15,2.45): bx(f,x-.02,x+.02,.012,.07,.95,1.2,DARK,'metal')
        face(m,a,c,fn)
    run(m,(LW,-28.15),(LE,-28.15),2.2,[W(1.2,2.4,.9,1.8,n=2),W(4.0,4.9,.9,1.8)],lod,tone=WING,slot='board_batten',zb=-1.4)
    roofpane(m,-.2,6.6,-28.4,-22.7,zL,ROOF2,lod,edges='lrf',th=.12)
    # ------------------------------------------------ roof things
    for u,y,zf in ((-2.6,12.0,zA),(-6.0,7.5,zA),(2.4,5.0,zA),(1.0,-12.0,zW)):
        x,yy=P(u,y); z=zf(u,y)
        m.tube((x,yy,z-.05),(x,yy,z+.32),.08,n=8,slot='metal',color=ALU)
        if not lod: m.tube((x,yy,z+.32),(x,yy,z+.38),.13,n=8,slot='metal',color=DARK)
