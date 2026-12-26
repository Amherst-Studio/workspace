"""The big green-roofed barn at the end of a farm lane west of Leverett Road, North Amherst, beside the railway
(ma-116572_908965). The record says "Farmhouse"; what stands there is a barn-like workshop or farm building:
one wide low-pitched gable, a narrower roof along its east side that turns the corner along the south end.

MEASURED  Laser scan (scan/ma-116572_908965.npz), in a frame turned 16.85 deg: main roof u -8.9..9.15,
          v -9.1..10.75, slopes .332 and .332 per metre, ridge 9.04 m, eaves 6.0; east roof u 8.8..13.1,
          slope .338, 4.9 down to 3.5; south roof v -13.0..-8.8, slope .326, 4.85 down to 3.5; hip between them
          at the south-east corner. Game ground along the walls from scan/ground-south-village.txt.
FOUND     Standing; green ribbed metal roofs, a narrow wall strip between the east roof and the main eave
          (its shadow), solar panels on the west slope and on the south roof that are on the 2025 aerial and
          not on those of 2023 and 2021: MassGIS aerials of 2025, 2023 and 2021 and Esri World Imagery,
          looked at from above only,
          https://www.mass.gov/info-details/massgis-data-2025-aerial-imagery
          https://www.mass.gov/info-details/massgis-data-2023-aerial-imagery
          https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer
          Railway and position: OpenStreetMap, https://www.openstreetmap.org
          No name of a farm or business and no picture of any wall was found.
INFERRED  The north gable is the front: the lane arrives there at a gravel forecourt, and the gable stands full
          height. The strips east and south are lower rooms under lean-to roofs (walled here).
MADE UP   Every wall: weathered vertical boards, dark green trim, all doors and windows, footing, gutters,
          downpipes, lamps, meter, aprons, west door and its stair. LOOKS UNPROVEN.
SEAT      The default.
HEIGHT    The record says one and a half storeys. Eaves 6.0 m above the floor: a tall ground room and a low
          upper row of small windows under them.
"""
import math
from mesh import Mesh

NAME='cloud_south_village_green_roof_barn'; IDS=['ma-116572_908965']

A=math.atan2(6.3,20.8)
WALL='#a48a68'; TRIM='#3f5646'; LIGHT='#d9d5c6'; DOOR='#56705c'; GLASS='#34434a'; CONC='#948f85'
ROOF='#87998a'; SOFFIT='#8d8570'; IRON='#343739'; ALU='#9a9e9f'; PANEL='#1e2733'; STEP='#a09b90'

MW,ME,MS,MN=-8.6,8.8,-8.8,10.4          # main walls
EW,SW,SU0,EN=12.75,-12.5,-8.0,10.0      # lean walls: east face, south face, south roof's west wall, east's north end
def zW(u): return 8.973+.3323*u
def zE(u): return 9.100-.3315*u
def zM(u): return min(zW(u),zE(u))
def zLE(u): return 7.912-.3381*u
def zLS(v): return 7.728+.3264*v
RID=(9.100-8.973)/(.3323+.3315)

def bx(f,x0,x1,o0,o1,z0,z1,color,slot='paint',skip='b'): f.box(x0,x1,-o1,-o0,z0,z1,slot,color,skip)
def q(f,x0,x1,z0,z1,out,color,slot='paint'):
    if x1-x0>.002 and z1-z0>.002: f.poly([(x0,-out,z0),(x1,-out,z0),(x1,-out,z1),(x0,-out,z1)],slot,color)
def reveal(f,x0,x1,z0,z1,dp):
    for p in ([(x0,0,z0),(x1,0,z0),(x1,dp,z0),(x0,dp,z0)],[(x0,dp,z1),(x1,dp,z1),(x1,0,z1),(x0,0,z1)],
              [(x0,0,z0),(x0,dp,z0),(x0,dp,z1),(x0,0,z1)],[(x1,dp,z0),(x1,0,z0),(x1,0,z1),(x1,dp,z1)]):
        f.poly(p,'paint',TRIM)
def casing(f,x0,x1,z0,z1,sill=True):
    bx(f,x0-.11,x0,0,.05,z0,z1,TRIM); bx(f,x1,x1+.11,0,.05,z0,z1,TRIM)
    bx(f,x0-.15,x1+.15,0,.085,z1,z1+.13,TRIM,skip='')
    if sill: bx(f,x0-.15,x1+.15,0,.11,z0-.08,z0,TRIM,skip='')

def window(f,x0,x1,z0,z1,lod,cols=2,rows=2):
    if lod: q(f,x0,x1,z0,z1,.02,GLASS,'glass'); return
    reveal(f,x0,x1,z0,z1,.1); q(f,x0,x1,z0,z1,-.1,GLASS,'glass'); casing(f,x0,x1,z0,z1)
    for a,b,c,d in ((x0,x0+.06,z0,z1),(x1-.06,x1,z0,z1),(x0+.06,x1-.06,z0,z0+.06),(x0+.06,x1-.06,z1-.06,z1)):
        bx(f,a,b,-.1,-.06,c,d,LIGHT)
    for i in range(1,cols):
        x=x0+(x1-x0)*i/cols; bx(f,x-.02,x+.02,-.1,-.075,z0+.06,z1-.06,LIGHT,skip='bdu')
    for i in range(1,rows):
        z=z0+(z1-z0)*i/rows; bx(f,x0+.06,x1-.06,-.1,-.08,z-.018,z+.018,LIGHT)
def ribbon(f,x0,x1,z0,z1,lod): window(f,x0,x1,z0,z1,lod,3,1)

def door(f,x0,x1,z0,z1,lod):
    if lod: q(f,x0,x1,z0,z1,.02,DOOR); return
    reveal(f,x0,x1,z0,z1,.12); q(f,x0,x1,z0,z1,-.12,DOOR); casing(f,x0,x1,z0,z1,False)
    for a,b,c,d in ((x0+.1,x1-.1,z0+.14,z0+.26),(x0+.1,x1-.1,z0+.92,z0+1.06),(x0+.1,x0+.2,z0+.26,z0+.92),(x1-.2,x1-.1,z0+.26,z0+.92)):
        bx(f,a,b,-.12,-.1,c,d,DOOR)
    q(f,x0+.18,x1-.18,z0+1.22,z1-.2,-.11,GLASS,'glass')
    bx(f,(x0+x1)/2-.015,(x0+x1)/2+.015,-.11,-.095,z0+1.22,z1-.2,DOOR)
    bx(f,x1-.15,x1-.08,-.12,-.05,z0+.99,z0+1.05,ALU,'metal')
    bx(f,x0-.04,x1+.04,-.12,.055,z0-.03,z0+.015,ALU,'metal',skip='')

def slider(f,x0,x1,z0,z1,lod):
    """Two braced board leaves on an iron track, closed."""
    c=(x0+x1)/2
    if lod: q(f,x0,x1,z0,z1,.03,DOOR); return
    for a,b in ((x0-.06,c-.01),(c+.01,x1+.06)):
        bx(f,a,b,.02,.09,z0+.02,z1+.06,DOOR,'board_batten',skip='b')
        zm=z0+(z1-z0)*.52
        for z in (z0+.13,zm,z1-.04): bx(f,a,b,.09,.115,z-.09,z+.09,LIGHT)
        for x in (a+.06,b-.06): bx(f,x-.055,x+.055,.09,.11,z0+.02,z1+.06,LIGHT)
        for lo,hi in ((z0+.22,zm-.09),(zm+.09,z1-.13)):
            f.tube((a+.14,-.098,lo),(b-.14,-.098,hi),.05,n=4,slot='paint',color=LIGHT,caps=False)
        for x in (a+.3,b-.3): bx(f,x-.03,x+.03,.1,.14,z1-.05,z1+.22,IRON,'metal')
    bx(f,x0-1.9,x1+1.9,.07,.13,z1+.17,z1+.25,IRON,'metal',skip='')
    bx(f,x0-1.95,x1+1.95,0,.24,z1+.28,z1+.34,ROOF,'roof_seam',skip='')
    for s in (-.18,.12): bx(f,c+s,c+s+.06,.115,.17,z0+1.05,z0+1.4,IRON,'metal')

def overhead(f,x0,x1,z0,z1,lod):
    if lod: q(f,x0,x1,z0,z1,.02,DOOR); return
    reveal(f,x0,x1,z0,z1,.17); q(f,x0,x1,z0,z1,-.17,DOOR,'metal_panel'); casing(f,x0,x1,z0,z1,False)
    for i in range(1,5): z=z0+(z1-z0)*i/5; bx(f,x0,x1,-.17,-.155,z-.012,z+.012,TRIM)
    n=4; w=(x1-x0-.3)/n
    for i in range(n):
        a=x0+.15+w*i; q(f,a+.09,a+w-.09,z0+(z1-z0)*.64,z0+(z1-z0)*.77,-.16,GLASS,'glass')
    bx(f,(x0+x1)/2-.12,(x0+x1)/2+.12,-.17,-.13,z0+.85,z0+.9,IRON,'metal')

def louvre(f,x0,x1,z0,z1,lod):
    if lod: q(f,x0,x1,z0,z1,.02,IRON); return
    reveal(f,x0,x1,z0,z1,.08); q(f,x0,x1,z0,z1,-.08,IRON); casing(f,x0,x1,z0,z1)
    for i in range(int((z1-z0)/.14)):
        z=z0+i*.14+.02; f.poly([(x0,.07,z+.11),(x0,.005,z),(x1,.005,z),(x1,.07,z+.11)],'paint',SOFFIT)

OPEN=dict(win=window,rib=ribbon,door=door,slide=slider,over=overhead,vent=louvre)
def W(x,w,z0,h): return ('win',x-w/2,x+w/2,z0,z0+h)
def D(x,z0): return ('door',x-.52,x+.52,z0,z0+2.12)

def facade(m,a,b,top,breaks,openings,lod,base=-1.2,corners=(1,1)):
    """Wall from a to b (u,v), outside on the right. top(x) is the wall head. base None: stands on a roof at z=base_z."""
    L=math.dist(a,b); f=Mesh()
    lo=base if isinstance(base,(int,float)) else None
    xs=sorted({0.,L,*[x for x in breaks if 0<x<L],*[x for o in openings for x in o[1:3]]})
    foot=.17 if lo is not None and lo<0 else None
    for x0,x1 in zip(xs,xs[1:]):
        z=foot if foot is not None else lo
        for z0,z1 in ([] if lod else sorted((o[3],o[4]) for o in openings if o[1]<=x0+1e-6 and o[2]>=x1-1e-6)):
            if z0>z+.002: q(f,x0,x1,z,z0,0,WALL,'board_batten')
            z=max(z,z1)
        if min(top(x0),top(x1))>z:
            f.poly([(x0,0,z),(x1,0,z),(x1,0,top(x1)),(x0,0,top(x0))],'board_batten',WALL)
        if foot is None: continue
        cut=[o for o in openings if o[1]<=x0+1e-6 and o[2]>=x1-1e-6 and o[3]<foot+.03]
        zt=min([foot]+[o[3] for o in cut]) if not lod else foot
        q(f,x0,x1,lo,zt,.04,CONC,'concrete')
        if not lod and not cut: f.poly([(x0,-.04,foot),(x1,-.04,foot),(x1,0,foot),(x0,0,foot)],'concrete',CONC)
    if not lod:
        for x,on in zip((0,L-.14),corners):
            if on: bx(f,x,x+.14,0,.035,foot if foot is not None else lo,top(x+.07)-.02,TRIM)
    for o in openings: OPEN[o[0]](f,*o[1:],lod)
    m.add(f,at=(a[0],a[1],0),yaw=math.atan2(b[1]-a[1],b[0]-a[0]))

def sheet(m,T,thick=.13,slot='roof_seam',edge=TRIM):
    """A roof slope (corners counter-clockwise from above) with soffit and fascia."""
    m.poly(T,slot,ROOF); B=[(x,y,h-thick) for x,y,h in T]; m.poly(B[::-1],'wood',SOFFIT)
    for i in range(len(T)):
        a,b=T[i],T[(i+1)%len(T)]; c,d=B[(i+1)%len(T)],B[i]; m.poly([d,c,b,a],'paint',edge)

def panels(g,u0,u1,v0,v1,z,nu,nv,lod):
    """Solar modules on the plane z(u,v)."""
    def pl(a,b,c,d,h): return [(a,c,z(a,c)+h),(b,c,z(b,c)+h),(b,d,z(b,d)+h),(a,d,z(a,d)+h)]
    if lod: g.poly(pl(u0,u1,v0,v1,.06),'glass',PANEL); return
    du,dv=(u1-u0)/nu,(v1-v0)/nv
    for i in range(nu):
        for j in range(nv):
            a,b,c,d=u0+du*i+.025,u0+du*(i+1)-.025,v0+dv*j+.025,v0+dv*(j+1)-.025
            T=pl(a,b,c,d,.1); B=pl(a,b,c,d,.055); g.poly(T,'glass',PANEL)
            for k in range(4): g.poly([B[k],B[(k+1)%4],T[(k+1)%4],T[k]],'metal',ALU)

def build(b,lod,m,pieces):
    g=Mesh()
    mw=ME-MW
    head=lambda x0,d: (lambda x: zM(x0+d*x)-.12)
    # ---- front: the north gable end
    u=lambda U: ME-U                        # position along the north wall, running east to west
    nb=[u(RID)]
    north=[D(u(5.6),.17), W(u(7.6),.9,1.15,1.15),
           ('slide',u(.2)-2.05,u(.2)+2.05,.17,3.85),
           W(u(-4.0),1.1,1.15,1.25), W(u(-6.6),1.1,1.15,1.25),
           W(u(5.9),1.0,4.15,1.15), W(u(3.6),1.0,4.6,1.15), W(u(-3.6),1.0,4.6,1.15), W(u(-5.9),1.0,4.15,1.15),
           ('slide',u(.2)-.95,u(.2)+.95,4.75,6.65),
           ('vent',u(.2)-.45,u(.2)+.45,7.55,8.3)]
    facade(g,(ME,MN),(MW,MN),head(ME,-1),nb,north,lod)
    if not lod:                                       # hoist beam over the loft door
        g.box(.08,.32,MN,MN+.75,7.08,7.3,'wood',TRIM,skip='f'); g.tube((.2,MN+.66,7.08),(.2,MN+.66,6.75),.05,n=8,slot='metal',color=IRON)
    # ---- west side: the ground lies about 0.9 m low, so a tall footing
    lw=MN-MS
    west=[*[W(x,1.15,1.05,1.3) for x in (2.2,5.4,11.6,14.8,17.6)],D(8.6,.17),
          *[W(x,1.0,4.1,.9) for x in (2.2,5.4,8.5,11.6,14.8,17.6)]]
    facade(g,(MW,MN),(MW,MS),lambda x: zW(MW)-.12,[],west,lod)
    # ---- south end: only the part above the lean-to roof is seen
    zr=zLS(MS)-.2
    south_up=[W(mw*.5-3.6,1.1,5.2,.95), W(mw*.5-1.0,1.1,5.6,1.1), W(mw*.5+1.0,1.1,5.6,1.1), W(mw*.5+3.6,1.1,5.2,.95),
              ('vent',mw*.5-.4,mw*.5+.4,7.5,8.15)]
    facade(g,(MW,MS),(ME,MS),head(MW,1),[RID-MW],south_up,lod,base=zr,corners=(0,0))
    # west end of the south wall below the lean-to (main wall beyond the lean's west end)
    facade(g,(MW,MS),(SU0,MS),lambda x: zr,[],[],lod,corners=(1,0))
    # ---- east clerestory, over the lean-to roof
    zc=zLE(ME)-.2
    east_up=[('rib',x-1.0,x+1.0,5.12,5.72) for x in (2.6,6.2,9.8,13.4,16.8)]
    facade(g,(ME,MS),(ME,MN),lambda x: zE(ME)-.12,[],east_up,lod,base=zc,corners=(0,0))
    facade(g,(ME,EN),(ME,MN),lambda x: zc,[],[],lod,corners=(0,1))
    # ---- east lean-to
    le=EN-SW
    V=lambda v: v-SW
    east=[W(V(-10.4),1.1,1.05,1.15), D(V(-7.6),.08), ('over',V(-5.6),V(-2.4),.1,2.95), W(V(-.4),1.1,1.15,1.1),
          W(V(2.0),1.1,1.15,1.1), D(V(4.2),.22), ('slide',V(5.6),V(8.4),.22,2.7)]
    facade(g,(EW,SW),(EW,EN),lambda x: zLE(EW)-.12,[],east,lod)
    facade(g,(EW,EN),(ME,EN),lambda x: zLE(EW-x)-.12,[],[D(1.05,.2), W(2.9,.8,1.2,1.0)],lod,corners=(1,0))
    # ---- south lean-to
    ls=EW-SU0
    U=lambda U_: U_-SU0
    south=[W(U(-6.2),1.1,1.1,1.1), W(U(-3.6),1.1,1.1,1.1), W(U(-1.0),1.1,1.1,1.1),
           ('slide',U(1.0),U(4.4),.05,2.75), D(U(6.0),.05), W(U(7.9),1.0,1.1,1.1), ('over',U(9.1),U(11.9),.05,2.75)]
    facade(g,(SU0,SW),(EW,SW),lambda x: zLS(SW)-.12,[],south,lod)
    facade(g,(SU0,MS),(SU0,SW),lambda x: zLS(MS-x)-.12,[],[W(1.9,.9,1.2,1.0)],lod,corners=(0,1))
    # ---- roofs
    u0,u1,v0,v1=-8.9,9.15,-9.1,10.75
    sheet(g,[(u0,v0,zW(u0)),(RID,v0,zW(RID)),(RID,v1,zW(RID)),(u0,v1,zW(u0))])
    sheet(g,[(RID,v0,zE(RID)),(u1,v0,zE(u1)),(u1,v1,zE(u1)),(RID,v1,zE(RID))])
    sheet(g,[(ME,MS,zLE(ME)),(13.1,-13.0,zLE(13.1)),(13.1,10.3,zLE(13.1)),(ME,10.3,zLE(ME))],.12)
    sheet(g,[(-8.25,-13.0,zLS(-13.0)),(13.1,-13.0,zLS(-13.0)),(ME,MS,zLS(MS)),(-8.25,MS,zLS(MS))],.12)
    g.box(RID-.16,RID+.16,v0,v1,zM(RID)-.04,zM(RID)+.05,'metal',ROOF,skip='d')
    if not lod:
        g.tube((ME,MS,zLE(ME)+.02),(13.1,-13.0,zLE(13.1)+.02),.07,n=6,slot='metal',color=ROOF)       # hip cap
        g.box(ME,ME+.12,MS,MN,zLE(ME)-.02,zLE(ME)+.14,'metal',ROOF,skip='ld')                        # flashings
        g.box(MW,ME,MS-.12,MS,zLS(MS)-.02,zLS(MS)+.14,'metal',ROOF,skip='bd')
    # solar modules: west slope and south roof
    panels(g,-7.7,-2.3,-8.1,9.9,lambda a,c: zW(a),3,11,lod)
    panels(g,-6.6,8.6,-12.15,-10.35,lambda a,c: zLS(c),9,1,lod)
    if not lod:
        # ---- gutters and downpipes
        def gutter(a,b_,z): g.box(a[0],b_[0],a[1],b_[1],z-.19,z-.08,'metal',ALU,skip='')
        gutter((u0-.12,v0),(u0,v1),zW(u0)); gutter((u1,v0),(u1+.12,v1),zE(u1))
        gutter((13.1,-13.0),(13.22,10.3),zLE(13.1)); gutter((-8.25,-13.12),(13.1,-13.0),zLS(-13.0))
        def pipe(eu,ev,ez,wu,wv):
            g.tube((eu,ev,ez-.16),(wu,wv,ez-.6),.045,n=6,slot='metal',color=ALU,caps=False)
            g.tube((wu,wv,ez-.6),(wu,wv,-.9),.045,n=6,slot='metal',color=ALU,caps=False)
        for v in (-8.3,9.9):
            pipe(u0-.06,v,zW(u0),MW-.08,v)
        pipe(u1+.06,9.9,zE(u1),ME+.08,10.25)
        for v in (-11.9,9.4): pipe(13.16,v,zLE(13.1),EW+.08,v)
        pipe(-7.6,-13.06,zLS(-13.0),-7.6,SW-.08)
        # ---- meter, conduit, lamps, roof vent pipe
        g.box(MW-.16,MW,-2.6,-2.1,.7,1.35,'metal',ALU,skip='r'); g.tube((MW-.06,-2.35,1.35),(MW-.06,-2.35,5.4),.03,n=6,slot='metal',color=ALU)
        def lamp(x,y,z,dx,dy):
            g.tube((x,y,z),(x+dx*.24,y+dy*.24,z+.07),.022,n=6,slot='metal',color=IRON)
            g.lathe([(.17,z-.06),(.06,z+.09),(0,z+.11)],n=8,center=(x+dx*.27,y+dy*.27),slot='metal',color=IRON)
            g.lathe([(0,z-.12),(.055,z-.07),(.055,z-.03)],n=8,center=(x+dx*.27,y+dy*.27),slot='lit_glass',color='#e8dfb8')
        lamp(5.6,MN,2.75,0,1); lamp(-2.5,MN,3.3,0,1); lamp(2.9,MN,3.3,0,1); lamp(EW,-7.6,2.55,1,0); lamp(EW,4.2,2.7,1,0)
        lamp(6.0,SW,2.5,0,-1); lamp(.6,SW,2.5,0,-1)
        g.tube((4.6,-3.0,zE(4.6)-.05),(4.6,-3.0,zE(4.6)+.6),.11,n=8,slot='metal',color=IRON)
        g.lathe([(.19,zE(4.6)+.62),(0,zE(4.6)+.76)],n=8,center=(4.6,-3.0),slot='metal',color=IRON)
    # ---- ground work: aprons and sills where the game ground lies
    def pad(u0_,u1_,v0_,v1_,top,skip):
        g.box(u0_,u1_,v0_,v1_,top-.5,top,'concrete',STEP,skip=skip)
    pad(-2.2,2.6,MN+.05,MN+1.5,.16,'d'); pad(4.9,6.3,MN+.05,MN+1.0,.16,'d')
    if not lod:
        pad(EW+.05,EW+1.0,-8.3,-6.9,.07,'dl'); pad(EW+.05,EW+1.2,-5.7,-2.3,.08,'dl'); pad(EW+.05,EW+1.0,3.5,4.9,.21,'dl')
        pad(EW+.05,EW+1.2,5.5,8.5,.21,'dl'); pad(ME+.5,ME+1.6,EN+.05,EN+1.0,.19,'d')
        pad(.9,4.5,SW-1.2,SW-.05,.03,'d'); pad(5.3,6.7,SW-1.0,SW-.05,.03,'d'); pad(9.0,12.0,SW-1.2,SW-.05,.03,'d')
    # west door: the ground is about 0.95 m low there, so a landing and six risers running north along the wall
    v=MN-8.6
    g.box(MW-1.2,MW-.05,v-.8,v+.8,.02,.15,'concrete',STEP,skip='')
    for i in range(1,6):
        a=v+.8+(i-1)*.29; g.box(MW-1.2,MW-.05,a,a+.29,-1.15,.15-i*.183,'concrete',STEP,skip='d')
    if not lod:
        for y,o in ((v-.74,MW-1.14),(v+.74,MW-1.14)): g.box(o-.06,o+.06,y-.06,y+.06,-1.15,.02,'wood',SOFFIT,skip='du')
        r=[(MW-1.14,v-.74,.15),(MW-1.14,v+.8,.15),(MW-1.14,v+2.2,-.77)]
        for p in r: g.tube(p,(p[0],p[1],p[2]+.95),.035,n=8,slot='paint',color=TRIM)
        for p,q_ in zip(r,r[1:]): g.tube((p[0],p[1],p[2]+.95),(q_[0],q_[1],q_[2]+.95),.04,n=8,slot='paint',color=TRIM)
        g.tube((MW,v,2.7),(MW-.26,v,2.77),.022,n=6,slot='metal',color=IRON)
        g.lathe([(.17,2.64),(.06,2.79),(0,2.81)],n=8,center=(MW-.29,v),slot='metal',color=IRON)
        g.lathe([(0,2.58),(.055,2.63),(.055,2.67)],n=8,center=(MW-.29,v),slot='lit_glass',color='#e8dfb8')
    m.add(g,yaw=A)
