"""The brick office building with apartments of 1999 on the north side of Belchertown Road in East Amherst, behind
its own car park (toa-9059): two brick storeys under a long brown roof, white clapboard gables with rooms in them,
the big middle gable and the green front door towards the car park on the west.

MEASURED  Outline from records/buildings.json, taken square in a frame turned 4.12 degrees (u east, v north).
          Laser scan (scan/toa-9059.npz): main ridge 12.75 at u 0.25 falling 0.66 m per m; middle west gable ridge
          12.7 falling 0.93 per m, half width 6.3; small west gables ridge 11.7 at v 9.5 and -9.35; four east gables
          (ridges 11.8 at v 2.6 and -2.7, 11.1 at v 9.5 and -9.0); a flat surface at 4.5 along the north-east side.
          Seat left at the default: the scan's ground stands 0.6 to 0.9 m above z 0 along the west wall, so the
          front door's sill is at z 0.75; on the east the ground is 1.2 to 1.9 m below that floor. Wall feet: -0.3
          (west), -0.65 (south), -1.4 (north and east), by the ground along each.
FOUND     Position and footprint: OpenStreetMap (way 217239343, tagged only as a building). Office building of
          two storeys built 1999, offices and homes together: commercial property pages (links left out on purpose).
          One picture of the west front (from such a page, link left out): red brick, cream clapboard gables, the
          three windows and half-round window in the middle gable, window places and black shutters, green door
          with side lights, roof colour, pent strip under the gable, round vent in the small gable, post box unit,
          bicycles at a rack on the right.
          The picture shows no name board on the building, so the model carries none.
INFERRED  The west side is the front (record's front edge, car park side, the one middle gable of the scan). Upper
          windows of the wings, hidden by trees in the picture, repeat those seen. The flat surface at 4.5 is a
          roof over a porch.
MADE UP   Every wall and opening of the north, east and south sides, the porch posts, deck, rail and stair, the
          basement windows, the north door and its steps, gutters, lamps, meters, pipes, the walk at the door.
"""
import math
from mesh import Mesh

NAME='cloud_college_and_southeast_brick_gables'; IDS=['toa-9059']

A=math.radians(4.124); C,S=math.cos(A),math.sin(A)
BRICK='#b07f6e'; CLAP='#dddcd1'; TRIM='#e6e4dc'; SHUT='#23282b'; GLASS='#34434f'; GLASS2='#475a66'; DOOR='#2e4a41'
ROOF='#a58f7e'; ROOFD='#7a675a'; CONC='#a19d94'; FOUND='#85827b'; METAL='#a9adb0'; DARK='#34373a'; BOX='#c4bda9'
BOT=-1.4; WB=-.3; FL=.75              # wall feet: east and north -1.4, west and south by their ground

U0,ZR,SL=.25,12.75,.66                          # main roof: ridge place, height, fall
def zmain(u): return ZR-SL*abs(u-U0)
def V(u,v,z): return (u*C-v*S,u*S+v*C,z)

# cross gables: side (-1 west, +1 east), face u, v centre, ridge, fall, half width, front overhang
GABLES=dict(
    wc=(-1,-10.79,0.0,12.7,.93,6.3,.34),
    wn=(-1,-8.1,9.5,11.7,.8,2.9,.32),
    ws=(-1,-8.1,-9.35,11.7,.8,2.9,.32),
    en=(1,9.98,9.5,11.1,.95,3.9,.32),
    es=(1,9.96,-9.0,11.1,1.0,4.25,.32),
    emn=(1,8.53,2.6,11.8,1.0,2.6,.3),
    ems=(1,8.53,-2.7,11.8,1.0,2.66,.3))
def zg(g,v): _,_,v0,zr,s,hw,_=GABLES[g]; return zr-s*abs(v-v0)
IN=.14                                           # gable walls stand this far inside the roof's side eaves
def gtop(g,v,low): _,_,v0,_,_,hw,_=GABLES[g]; return max(low,zg(g,v)-.08) if abs(v-v0)<=hw-IN+.001 else low
def edges(g,v_of_x): _,_,v0,_,_,hw,_=GABLES[g]; return [v_of_x(v0+k*(hw-IN+d)) for k in (-1,1) for d in (0,.002)]

def face(m,a,b,fn):
    """a, b in (u,v), walked counter-clockwise, so the outside is local -y; fn draws with x running from a to b."""
    p0,p1=V(*a,0),V(*b,0); f=Mesh(); L=math.dist(p0,p1); fn(f,L)
    m.add(f,at=(p0[0],p0[1],0),yaw=math.atan2(p1[1]-p0[1],p1[0]-p0[0]))
def q(f,x0,x1,z0,z1,d,color,slot='paint'):
    if x1-x0>.002 and z1-z0>.002: f.poly([(x0,-d,z0),(x1,-d,z0),(x1,-d,z1),(x0,-d,z1)],slot,color)
def bx(f,x0,x1,d0,d1,z0,z1,color,slot='paint',skip='b'): f.box(x0,x1,-d1,-d0,z0,z1,slot,color,skip)

def wall(f,L,z0,top,ops,color,slot,breaks=()):
    """Wall panel from z0 up to top (number or function of x) with rectangular holes."""
    zt=top if callable(top) else (lambda x:top)
    cuts=sorted({0,L,*[x for x in breaks if 0<x<L],*[o[0] for o in ops],*[o[1] for o in ops]})
    for a,b in zip(cuts,cuts[1:]):
        if b-a<.003: continue
        z=z0
        for o in sorted((o for o in ops if o[0]<a+.001 and o[1]>b-.001),key=lambda o:o[2]):
            q(f,a,b,z,o[2],0,color,slot); z=max(z,o[3])
        za,zb=zt(a),zt(b)
        xa,xb=a,b
        if za<z and zb<z: continue
        if za<z: xa=a+(b-a)*(z-za)/(zb-za); za=z       # the roof line comes down to the base: stop there
        if zb<z: xb=a+(b-a)*(za-z)/(za-zb); zb=z
        pts=[(xa,0,z),(xb,0,z)]
        if zb>z+.003: pts.append((xb,0,zb))
        if za>z+.003: pts.append((xa,0,za))
        if len(pts)>2 and xb-xa>.003: f.poly(pts,slot,color)

def reveal(f,x0,x1,z0,z1,dp):
    for p in ([(x0,0,z0),(x1,0,z0),(x1,dp,z0),(x0,dp,z0)],[(x0,dp,z1),(x1,dp,z1),(x1,0,z1),(x0,0,z1)],
              [(x0,0,z0),(x0,dp,z0),(x0,dp,z1),(x0,0,z1)],[(x1,dp,z0),(x1,0,z0),(x1,0,z1),(x1,dp,z1)]):
        f.poly(p,'paint',TRIM)
def window(f,o,lod,shut=True,lintel=True):
    x0,x1,z0,z1=o
    if lod:
        q(f,x0,x1,z0,z1,.02,GLASS,'glass')
        if shut: q(f,x0-.44,x0-.04,z0,z1,.02,SHUT); q(f,x1+.04,x1+.44,z0,z1,.02,SHUT)
        return
    reveal(f,x0,x1,z0,z1,.11); q(f,x0,x1,z0,z1,-.11,GLASS2 if int(abs(x0*7+z0*3))%3==0 else GLASS,'glass')
    bx(f,x0-.05,x0+.05,-.11,.035,z0,z1,TRIM); bx(f,x1-.05,x1+.05,-.11,.035,z0,z1,TRIM)
    bx(f,x0-.07,x1+.07,-.11,.045,z1-.04,z1+.06,TRIM)
    bx(f,x0-.09,x1+.09,-.11,.09,z0-.09,z0+.035,TRIM)
    if lintel: bx(f,x0-.1,x1+.1,0,.02,z1+.06,z1+.2,'#97685b','brick')
    zm=(z0+z1)/2; bx(f,x0,x1,-.11,-.055,zm-.028,zm+.028,TRIM)
    for i in (1,2):
        x=x0+(x1-x0)*i/3; bx(f,x-.011,x+.011,-.11,-.09,z0,z1,TRIM)
    for zz in ((z0+zm)/2,(zm+z1)/2): bx(f,x0,x1,-.11,-.095,zz-.01,zz+.01,TRIM)
    if shut:
        for a,b in ((x0-.47,x0-.06),(x1+.06,x1+.47)):
            bx(f,a,b,0,.045,z0-.02,z1+.02,SHUT)
            for zz in (z0+.1,zm,z1-.1): bx(f,a+.05,b-.05,.045,.06,zz-.035,zz+.035,'#2f363a')

def door(f,x0,x1,z0,lod,color=DOOR,side=False,h=2.1):
    z1=z0+h; s=.45 if side else 0
    if lod:
        q(f,x0,x1,z0,z1,.02,color)
        if side: q(f,x0-s,x0,z0,z1,.02,TRIM); q(f,x1,x1+s,z0,z1,.02,TRIM)
        return
    reveal(f,x0-s,x1+s,z0,z1,.14)
    q(f,x0,x1,z0,z1,-.14,color)
    q(f,x0+.2,x1-.2,z0+1.05,z1-.22,-.125,GLASS,'glass')
    for a,b in ((x0+.13,(x0+x1)/2-.05),((x0+x1)/2+.05,x1-.13)): bx(f,a,b,-.14,-.12,z0+.18,z0+.8,'#365649')
    bx(f,x1-.15,x1-.1,-.14,-.06,z0+.95,z0+1.12,METAL,'metal')
    if side:
        for a,b in ((x0-s,x0-.07),(x1+.07,x1+s)):
            q(f,a,b,z0,z1,-.11,TRIM)
            q(f,a+.11,b-.11,z0+.55,z1-.2,-.095,GLASS,'glass')
        bx(f,x0-.07,x0+.005,-.14,.03,z0,z1,TRIM); bx(f,x1-.005,x1+.07,-.14,.03,z0,z1,TRIM)
    bx(f,x0-s-.14,x0-s+.01,-.14,.05,z0,z1,TRIM); bx(f,x1+s-.01,x1+s+.14,-.14,.05,z0,z1,TRIM)
    bx(f,x0-s-.18,x1+s+.18,-.14,.09,z1-.01,z1+.2,TRIM); bx(f,x0-s-.02,x1+s+.02,-.14,.07,z0-.05,z0+.012,METAL,'metal')

def lamp(f,x,z):
    bx(f,x-.06,x+.06,0,.03,z,z+.26,DARK,'metal'); bx(f,x-.08,x+.08,.03,.17,z+.02,z+.23,'#e6d8b4','lit_glass')
    bx(f,x-.11,x+.11,.02,.2,z+.23,z+.29,DARK,'metal')
def spout(f,x,z1,z0):
    f.tube((x,-.09,z0+.2),(x,-.09,z1),.045,n=6,slot='metal',color=TRIM,caps=False)
    f.tube((x,-.09,z0+.2),(x,-.36,z0+.07),.045,n=6,slot='metal',color=TRIM,caps=False)
def meter(f,x,z,g):
    bx(f,x-.15,x+.15,0,.13,z,z+.42,'#8b9092','metal')
    f.tube((x,-.13,z+.27),(x,-.19,z+.27),.095,n=10,slot='glass',color='#9fb0b8')
    f.tube((x,-.06,g-.1),(x,-.06,z),.03,n=5,slot='metal',color=METAL,caps=False)
def roundvent(f,x,z,r=.27,y=0):
    t=[i*math.pi/6 for i in range(12)]
    f.poly([(x+(r+.06)*math.cos(a),y-.025,z+(r+.06)*math.sin(a)) for a in t],'paint',TRIM)
    f.poly([(x+r*math.cos(a),y-.035,z+r*math.sin(a)) for a in t],'paint','#c6c5bd')
    for k in (-.14,0,.14): bx(f,x-r*.75,x+r*.75,.035-y,.05-y,z+k-.02,z+k+.02,'#8d8e89')
def fanlight(f,x,z,r,lod):
    n=6 if lod else 14; t=[math.pi*i/n for i in range(n+1)]
    f.poly([(x+r*math.cos(a),-.02,z+r*math.sin(a)) for a in t],'glass',GLASS2)
    if lod: return
    for a,b in zip(t,t[1:]):
        f.tube((x+(r+.04)*math.cos(a),-.035,z+(r+.04)*math.sin(a)),(x+(r+.04)*math.cos(b),-.035,z+(r+.04)*math.sin(b)),.055,n=4,slot='paint',color=TRIM,caps=False)
        f.tube((x+r*.45*math.cos(a),-.03,z+r*.45*math.sin(a)),(x+r*.45*math.cos(b),-.03,z+r*.45*math.sin(b)),.014,n=4,slot='paint',color=TRIM,caps=False)
    for i in range(1,8):
        a=math.pi*i/8; f.tube((x+r*.45*math.cos(a),-.03,z+r*.45*math.sin(a)),(x+r*math.cos(a),-.03,z+r*math.sin(a)),.014,n=4,slot='paint',color=TRIM,caps=False)
    bx(f,x-r-.1,x+r+.1,0,.07,z-.1,z+.01,TRIM)

def W(c,z0,z1,w=.95): return (c-w/2,c+w/2,z0,z1)
GW=(1.32,2.85); UW=(4.95,6.3)                   # ground and upper window heights on the west

def lower(f,L,lod,wins,doors=(),top=6.95,shut=True,extra=None,board=True,cellar=(),base_z=BOT):
    """Brick part of a wall: windows, doors (x, sill, side lights), cellar windows (x)."""
    ops=list(wins)+[(x-.5-(.45 if s else 0),x+.5+(.45 if s else 0),z,z+2.1) for x,z,s in doors]+[W(x,-.1,.45,.9) for x in cellar]
    wall(f,L,base_z,top,ops,BRICK,'brick')
    for o in wins: window(f,o,lod,shut)
    for x,z,s in doors: door(f,x-.5,x+.5,z,lod,side=s)
    for x in cellar: window(f,W(x,-.1,.45,.9),lod,False,False)
    if board and not lod:
        bx(f,0,L,0,.05,top-.2,top+.02,TRIM,skip='bd')
    if extra and not lod: extra(f,L)

def clap(f,L,z0,zt,ops,lod,breaks=(),shut=True):
    wall(f,L,z0,zt,ops,CLAP,'clapboard',breaks)
    for o in ops: window(f,o,lod,shut,False)

def slab(m,pts,color,edges,lod,th=.16):
    """One roof plane, corners counter-clockwise from above; edges: indices i for a fascia on pts[i] to pts[i+1]."""
    m.poly(pts,'roof_asphalt',color)
    if lod: return
    low=[(x,y,z-th) for x,y,z in pts]
    m.poly(low[::-1],'paint',TRIM)
    for i in edges:
        j=(i+1)%len(pts); m.poly([low[i],low[j],pts[j],pts[i]],'paint',TRIM)

def roofs(m,lod):
    v0,v1=-13.84,13.84
    w,e1=-8.45,10.3                              # eaves; the east middle wall stands further in
    # west slope
    slab(m,[V(w,v0,zmain(w)),V(U0,v0,ZR),V(U0,v1,ZR),V(w,v1,zmain(w))],ROOF,(0,2,3),lod)
    # east slope in three parts
    for a,b,e,ed in ((v0,-5.15,e1,(0,1)),(-5.15,5.1,8.9,(1,)),(5.1,v1,e1,(1,2))):
        slab(m,[V(U0,a,ZR),V(e,a,zmain(e)),V(e,b,zmain(e)),V(U0,b,ZR)],ROOF,ed,lod)
    for g,(sd,uf,vc,zr,s,hw,ov) in GABLES.items():
        front=uf+sd*ov; um=U0+sd*(ZR-zr)/SL
        ze=zr-s*hw; ue=U0+sd*(ZR-ze)/SL
        if abs(ue-U0)>abs(front-U0): ue=front
        for side in (-1,1):
            v=vc+side*hw
            pts=[V(front,v,ze),V(front,vc,zr),V(um,vc,zr),V(ue,v,ze)]
            if sd*side>0: pts=pts[::-1]          # keep the face up
            # fascia on the rake and the eave
            rake=(0,) if sd*side<0 else (2,)
            eave=(3,) if sd*side<0 else (3,)
            slab(m,pts,ROOF,rake+eave,lod,th=.18)
        if g!='wc':                              # cheeks between the gable's side eave and the main roof
            for side in (-1,1):
                if (g=='emn' and side<0) or (g=='ems' and side>0): continue
                v=vc+side*(hw-IN); zt=zr-s*(hw-IN)-.06; z0=zmain(uf)-.05
                if zt<=z0+.05: continue
                pts=[V(uf,v,z0),V(U0+sd*(ZR-zt)/SL,v,zt),V(uf,v,zt)]
                if (sd*side<0): pts=pts[::-1]
                m.poly(pts,'clapboard',CLAP)
        if not lod:
            m.tube(V(front-sd*.03,vc,zr+.02),V(um,vc,zr+.02),.07,n=5,slot='metal',color=ROOFD)
    if not lod:
        m.tube(V(U0,v0,ZR+.02),V(U0,v1,ZR+.02),.08,n=5,slot='metal',color=ROOFD)
        for vv in (v0+.05,v1-.05):               # rake boards on the two ends
            for a in (w,e1): m.tube(V(a,vv,zmain(a)-.12),V(U0,vv,ZR-.12),.09,n=4,slot='paint',color=TRIM)
        for u,a,b in ((w-.07,v0,-6.5),(w-.07,6.5,v1),(e1+.07,v0,-13.0),(e1+.07,13.2,v1)):
            m.tube(V(u,a,zmain(u+.07 if u<0 else u-.07)-.1),V(u,b,zmain(u+.07 if u<0 else u-.07)-.1),.07,n=6,slot='metal',color=TRIM)
        for u,v in ((-2.6,12.0),(-3.2,-6.0),(3.1,5.6),(2.2,-12.0),(-1.6,4.5)):
            z=zmain(u)
            m.tube(V(u,v,z-.08),V(u,v,z+.3),.07,n=8,slot='metal',color=METAL)
            m.tube(V(u,v,z+.3),V(u,v,z+.36),.11,n=8,slot='metal',color=DARK)

def west(m,lod):
    # ---- the middle part: door with side lights, windows, three windows and the half round one in the gable
    L=12.55; X=lambda v:6.24-v                   # x along the wall for a place v (north is on the left)
    def front(f,L):
        wins=[W(X(3.9),*GW),W(X(-3.9),*GW),W(X(3.9),*UW),W(X(-3.9),*UW),*[W(X(v),*UW,w=.92) for v in (1.12,0,-1.12)]]
        def ex(f,L):
            lamp(f,X(1.45),2.0); lamp(f,X(-1.45),2.0)
            spout(f,.14,6.7,.5); spout(f,L-.14,6.7,.55)
        ops=wins+[(X(0)-.95,X(0)+.95,FL,FL+2.1)]
        wall(f,L,WB,6.95,ops,BRICK,'brick')
        for o in wins[:4]: window(f,o,lod)
        three=wins[4:]
        for i,o in enumerate(three):
            window(f,o,lod,False,False)
        a,b=three[0][0],three[-1][1]
        for p,r in ((a-.47,a-.07),(b+.07,b+.47)):
            if lod: q(f,p,r,UW[0],UW[1],.02,SHUT)
            else: bx(f,p,r,0,.045,UW[0]-.02,UW[1]+.02,SHUT)
        door(f,X(0)-.5,X(0)+.5,FL,lod,side=True)
        if not lod: ex(f,L)
        # white frieze and the narrow pent roof under the gable
        q(f,0,L,6.62,6.96,.025,TRIM)
        if lod: return
        bx(f,0,L,.025,.09,6.86,6.96,TRIM)
        f.poly([(-.05,-.42,6.98),(L+.05,-.42,6.98),(L+.05,-.02,7.22),(-.05,-.02,7.22)],'roof_asphalt',ROOFD)
        f.poly([(-.05,-.02,6.95),(L+.05,-.02,6.95),(L+.05,-.42,6.9),(-.05,-.42,6.9)],'paint',TRIM)
        q(f,-.05,L+.05,6.9,6.98,.42,TRIM)
        for x,flip in ((-.05,False),(L+.05,True)):   # closed ends of the pent strip
            pts=[(x,-.02,6.95),(x,-.02,7.22),(x,-.42,6.98),(x,-.42,6.9)]
            f.poly(pts[::-1] if flip else pts,'paint',TRIM)
    face(m,(-10.79,6.24),(-10.79,-6.31),front)
    def tri(f,L):
        zt=lambda x:zg('wc',6.24-x)-.1
        ops=[W(X(v),8.3,9.55,w=.92) for v in (1.12,0,-1.12)]
        wall(f,L,6.95,zt,ops,CLAP,'clapboard',(X(0),))
        for o in ops: window(f,o,lod,False,False)
        a,b=ops[0][0],ops[-1][1]
        for p,r in ((a-.47,a-.07),(b+.07,b+.47)):
            if lod: q(f,p,r,8.3,9.55,.02,SHUT)
            else: bx(f,p,r,0,.045,8.28,9.57,SHUT)
        fanlight(f,X(0),9.86,.92,lod)
    face(m,(-10.79,6.24),(-10.79,-6.31),tri)
    # returns of the middle part
    for a,b,south in (((-8.09,6.24),(-10.79,6.24),False),((-10.79,-6.31),(-8.09,-6.31),True)):
        def side(f,L,south=south):
            lower(f,L,lod,[W(L/2,*GW),W(L/2,*UW)],top=6.85,base_z=WB,extra=lambda f,L:meter(f,.35,1.35,.6) if south else None)
        face(m,a,b,side)
    # ---- the two wings
    for a,b,g,vs in (((-8.09,13.49),(-8.09,6.24),'wn',(11.7,8.3)),((-8.11,-6.31),(-8.11,-13.49),'ws',(-8.3,-11.7))):
        va,vb=a[1],b[1]; X2=lambda v,va=va:va-v
        def wing(f,L,g=g,vs=vs,X2=X2,va=va):
            lower(f,L,lod,[W(X2(v),z0,z1) for v in vs for z0,z1 in (GW,UW)],base_z=WB,
                  extra=lambda f,L:(spout(f,.16 if g=='wn' else L-.16,7.0,.45),))
            vc=GABLES[g][2]
            zt=lambda x:gtop(g,va-x,7.22)
            x0=X2(vc)
            ops=[W(x0,7.72,8.95)]
            wall(f,L,6.95,zt,ops,CLAP,'clapboard',(x0,*edges(g,X2)))
            window(f,ops[0],lod,True,False)
            if not lod:
                roundvent(f,x0,10.3)
                bx(f,x0-2.75,x0+2.75,0,.06,7.22,7.34,TRIM)
        face(m,a,b,wing)

def ends(m,lod):
    # ---- south end (towards the road) and north end: brick below, a clapboard gable above
    for a,b,south in (((-8.11,-13.49),(9.96,-13.49),True),((9.99,13.48),(-8.09,13.49),False)):
        L0=b[0]-a[0]
        def wl(f,L,south=south,a=a,L0=L0):
            u=lambda x:a[0]+L0*x/L
            X=lambda uu:(uu-a[0])/L0*L
            us=(-5.4,-1.6,3.0,7.2)
            if south:
                wins=[W(X(uu),z0,z1) for uu in us for z0,z1 in ((1.32,2.85),(4.6,5.95))]
                lower(f,L,lod,wins,top=6.35,base_z=-.65,extra=lambda f,L:(lamp(f,X(.7),2.2),spout(f,.16,6.3,-.05),spout(f,L-.16,6.2,-.55)),
                      cellar=(X(5.0),X(8.2)))
            else:
                wins=[W(X(uu),z0,z1) for uu in us for z0,z1 in ((1.32,2.85),(4.6,5.95)) if not (uu==-5.4 and z0<3)]
                lower(f,L,lod,wins,doors=[(X(-5.4),FL,False)],top=6.35,cellar=(X(5.0),X(8.2)),
                      extra=lambda f,L:(lamp(f,X(-5.4)-.85,2.2),spout(f,.16,6.2,-1.1),spout(f,L-.16,6.3,.0),meter(f,X(1.2),1.2,-.6),meter(f,X(.7),1.2,-.6)))
            zt=lambda x:zmain(u(x))-.12
            ops=[W(X(uu),7.45,8.8) for uu in (-2.0,.25,2.5)]
            clap(f,L,6.35,zt,ops,lod,(X(U0),))
            if not lod: roundvent(f,X(U0),10.7,.34)
        face(m,a,b,wl)
    # the north door's steps
    u=-5.4; n=5
    m.box(*sorted((V(u-.8,13.5,0)[0],V(u+.8,13.5,0)[0])),V(u,13.5,0)[1],V(u,14.45,0)[1],-.6,FL-.02,'concrete',CONC,'d')
    for i in range(1,n):
        y=V(u,14.45+.28*(i-1),0)[1]
        m.box(V(u,14.6,0)[0]-.8,V(u,14.6,0)[0]+.8,y,y+.28,-.8,FL-.02-.17*i,'concrete',CONC,'d')

def east(m,lod):
    X=lambda va:(lambda v:v-va)                  # walking north
    # ---- wings
    for a,b,g in (((9.96,-13.49),(9.96,-5.15),'es'),((9.98,5.1),(9.99,13.48),'en')):
        va=a[1]
        def wl(f,L,g=g,va=va):
            vc=GABLES[g][2]; x=X(va)
            if g=='es':
                lower(f,L,lod,[W(x(v),z0,z1) for v in (-11.4,-7.2) for z0,z1 in ((1.32,2.85),(4.6,5.95))],top=6.35,
                      cellar=(x(-11.4),x(-7.2)),extra=lambda f,L:(spout(f,.16,6.3,-.55),))
            else:
                lower(f,L,lod,[W(x(v),4.6,5.95) for v in (7.2,11.6)]+[W(x(11.6),*GW)],doors=[(x(7.4),FL,False)],top=6.35,
                      extra=lambda f,L:(lamp(f,x(8.25),2.2),spout(f,L-.16,6.3,-1.2)))
            zt=lambda xx:gtop(g,va+xx,6.4)
            ops=[W(x(vc-.75),7.3,8.65),W(x(vc+.75),7.3,8.65)]
            clap(f,L,6.35,zt,ops,lod,(x(vc),*edges(g,x)),shut=False)
            if not lod: roundvent(f,x(vc),9.8)
        face(m,a,b,wl)
    # returns of the wings
    for a,b in (((9.96,-5.15),(8.53,-5.16)),((8.53,5.09),(9.98,5.1))):
        def side(f,L): lower(f,L,lod,[],top=6.35,board=False); clap(f,L,6.35,7.05,[],lod)
        face(m,a,b,side)
    # ---- middle part with two gables
    def mid(f,L):
        x=X(-5.16)
        ups=[W(x(v),4.95,6.3) for v in (-3.5,-1.3,1.6,3.7)]
        lower(f,L,lod,ups+[W(x(-3.5),*GW),W(x(3.7),*GW)],doors=[(x(-1.3),FL,False),(x(1.6),FL,False)],
              extra=lambda f,L:(lamp(f,x(.15),2.2),meter(f,x(-4.7),1.1,-.5)))
        def zt(xx):
            v=-5.16+xx
            if -2.7<=v<=2.6: return max(zg('ems',v),zg('emn',v))-.08      # the two gables meet in one valley
            return max(gtop('ems',v,7.2),gtop('emn',v,7.2))
        ops=[W(x(v),7.75,9.0) for v in (-2.7,2.6)]
        clap(f,L,6.95,zt,ops,lod,(x(-2.7),x(2.6),x(-.05),*edges('ems',x),*edges('emn',x)),shut=False)
        if not lod:
            for v in (-2.7,2.6): roundvent(f,x(v),10.35)
    face(m,(8.53,-5.16),(8.53,5.09),mid)

def ubox(m,u0,u1,v0,v1,z0,z1,slot,color,skip=''):
    b=Mesh(); b.box(u0,u1,v0,v1,z0,z1,slot,color,skip); m.add(b,yaw=A)

def porch(m,lod):
    UE=11.95; RZ=4.5
    # flat roof at 4.5: beside the middle part and along the north-east wing
    for u0,v0,v1 in ((8.54,.45,5.1),(10.0,5.1,13.3)):
        ubox(m,u0,UE,v0,v1,RZ-.24,RZ-.02,'paint',TRIM,'u')
        m.poly([V(u0,v0,RZ),V(UE,v0,RZ),V(UE,v1,RZ),V(u0,v1,RZ)],'roof_membrane','#77746d')
        ubox(m,u0,UE-.1,v0+.05,v1-.05,.55,FL,'wood','#8a7a66','')
    for v in (.6,4.0,7.1,10.2,13.15):
        ubox(m,UE-.2,UE-.04,v-.08,v+.08,-1.4,RZ-.24,'paint',TRIM,'d')
    if lod: return
    # rail
    for a,b in ((.6,4.0),(4.0,7.1),(7.1,10.2),(10.2,13.15)):
        for z in (FL+.12,FL+.95): ubox(m,UE-.16,UE-.08,a+.08,b-.08,z,z+.07,'paint',TRIM)
        n=int((b-a)/.17)
        for i in range(1,n): v=a+(b-a)*i/n; ubox(m,UE-.145,UE-.095,v-.022,v+.022,FL+.19,FL+.95,'paint',TRIM,'du')
    ubox(m,10.1,UE-.2,13.15,13.21,FL+.95,FL+1.02,'paint',TRIM)
    for i in range(8): u=10.15+i*.2; ubox(m,u,u+.045,13.16,13.2,FL,FL+.95,'paint',TRIM,'du')
    # stair down to the south
    n=9; rise=(FL+.9)/n
    for i in range(n):
        v=.45-.27*i; z=FL-rise*(i+1)
        ubox(m,10.45,11.75,v-.29,v,z-.04,z,'wood','#8a7a66')
    for u in (10.45,11.75):
        m.tube(V(u,.45,FL+.95),V(u,.45-.27*n,FL+.95-rise*n),.035,n=6,slot='paint',color=TRIM)
        m.tube(V(u,.45,FL-.2),V(u,.45-.27*n,FL-.2-rise*n),.07,n=4,slot='wood',color='#7b6c5a')
        for i in (0,4,8):
            v=.3-.27*i; z=FL-rise*(i+.5); m.tube(V(u,v,z-.1),V(u,v,z+.95),.035,n=5,slot='paint',color=TRIM)

def front_things(m,lod):
    # concrete walk and door slab; post box unit and bicycle rack on the right as seen from the car park
    ubox(m,-12.0,-10.8,-6.0,6.0,-.1,.7,'concrete',CONC,'d')
    ubox(m,-11.4,-10.8,-1.15,1.15,.69,FL-.01,'concrete','#b0aca2','d')
    ubox(m,-11.64,-11.56,-5.56,-5.44,.65,1.55,'metal',METAL,'d')
    ubox(m,-11.82,-11.4,-5.95,-5.05,1.5,2.3,'metal',BOX)
    if lod: return
    for k in range(3):
        for j in range(4): ubox(m,-11.84,-11.82,-5.9+.28*k,-5.66+.28*k,1.57+.175*j,1.72+.175*j,'metal','#b3ac98','r')
    ubox(m,-11.9,-11.32,-6.0,-5.0,2.3,2.36,'metal','#a9a28f')
    ubox(m,-10.2,-8.3,-9.6,-7.0,-.1,.62,'concrete',CONC,'d')
    for v in (-9.2,-8.5,-7.8):
        pts=[(-9.6,.62),(-9.6,1.3),(-9.4,1.48),(-9.1,1.48),(-8.9,1.3),(-8.9,.62)]
        for (a,za),(b,zb) in zip(pts,pts[1:]): m.tube(V(a,v,za),V(b,v,zb),.03,n=6,slot='metal',color=DARK)

def build(b,lod,m,pieces):
    west(m,lod); ends(m,lod); east(m,lod); roofs(m,lod); porch(m,lod); front_things(m,lod)
