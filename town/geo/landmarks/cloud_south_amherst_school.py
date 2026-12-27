"""The old South Amherst School (toa-15321), a town building: the brick schoolhouse of about 1902 with its hipped roof and white columned porch
on the east, and the one storey flat roofed wing of the 1950s at the south, joined to it by a glazed link.

Building frame: u east, v north, turned -1.8 degrees; z above the ground of the scan.

MEASURED (laser scan of 2015): eave and ridge of the school's hipped roof, its pitch, the middle bay's and the porch's roofs, the chimney's
place and top, the flat link and the wing with its sloping roof; the plan (record outline, which the scan agrees with).
FOUND (town planning study of 2025 for the site and news photographs, see out/research/toa-15321.md): red brick with corner piers, water
table, half sunk basement with small windows, tall white sash windows, white eaves, pale weathered roof, porch with two white columns,
pediment with a half round window, red entry wall with a white door frame and dark double doors, wide grey wooden steps, brick chimney with a
hood, the rear with five windows, a red door and a wooden stair, a small metal roofed shed, the link's white glazed front, the wing's brick
with ribbon windows and its glazed north side with red panels.
INFERRED: window sizes and positions from the photographs.
MADE UP: the north side and the hidden parts of the south side of the school, the south and west sides of the wing, gutters, pipes, lamps,
the small roof vents' exact form.
"""
import math,os,sys
import shapely as S
from shapely.geometry import Polygon,box
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import Mesh,face,q,bx,shade,turned

NAME,IDS='cloud_south_amherst_school',['toa-15321']
SEAT={'toa-15321':-.27}

BRICK='#975539';TRIM='#e4e3dc';ROOF='#c6c3c0';FLAT='#46474a';STONE='#b8b2a4';GLASS='#2a3740';RED='#6f2b2a';DOOR='#2d2a2c'
STEP='#a0a6a9';IRON='#2b2d2e';BRASS='#a98f55';METAL='#aeb1ae'
FOOT=-.95;FLOOR=1.75;ZE=6.95;K=.55

# ------------------------------------------------------------ walls
def W(x,w,z0,z1,kind='sash',**k):return dict(x0=x-w/2,x1=x+w/2,z0=z0,z1=z1,kind=kind,**k)

def wall(f,L,z0,z1,ops,lod,color=BRICK,slot='brick'):
    ops=[o for o in ops if o['x0']>.02 and o['x1']<L-.02 and o['z1']<z1+.001]
    if lod:
        q(f,0,L,z0,z1,0,color,slot)
        for o in ops:q(f,o['x0'],o['x1'],o['z0'],o['z1'],.03,DOOR if o['kind']=='door' else GLASS,'glass')
        return
    cuts=sorted({0,L,*[o['x0'] for o in ops],*[o['x1'] for o in ops]})
    for a,b in zip(cuts,cuts[1:]):
        if b-a<.002:continue
        z=z0
        for o in sorted((o for o in ops if o['x0']<a+.001 and o['x1']>b-.001),key=lambda o:o['z0']):
            q(f,a,b,z,o['z0'],0,color,slot);z=o['z1']
        q(f,a,b,z,z1,0,color,slot)
    for o in ops:opening(f,o,color,slot)

def opening(f,o,wallcol,slot):
    x0,x1,z0,z1,kind=o['x0'],o['x1'],o['z0'],o['z1'],o['kind'];dp=.18;rv=shade(wallcol,.86)
    f.poly([(x0,dp,z1),(x1,dp,z1),(x1,0,z1),(x0,0,z1)],slot,rv);f.poly([(x0,0,z0),(x1,0,z0),(x1,dp,z0),(x0,dp,z0)],'concrete',STONE)
    f.poly([(x0,dp,z0),(x0,dp,z1),(x0,0,z1),(x0,0,z0)],slot,rv);f.poly([(x1,0,z0),(x1,0,z1),(x1,dp,z1),(x1,dp,z0)],slot,rv)
    f.poly([(x0,dp,z0),(x1,dp,z0),(x1,dp,z1),(x0,dp,z1)],'glass',GLASS)
    def bar(a,b,s,t,d=.045,c=TRIM):bx(f,a,b,-dp+.005,-dp+d,s,t,c,'paint','b')
    if kind=='door':
        n=2 if x1-x0>1.3 else 1;w=(x1-x0)/n;zt=min(z1,z0+2.25);leaf=o.get('leaf',DOOR)
        for i in range(n):
            a,b=x0+i*w+.02,x0+(i+1)*w-.02
            bar(a,a+.13,z0,zt,.07,leaf);bar(b-.13,b,z0,zt,.07,leaf);bar(a+.13,b-.13,z0,z0+.95,.06,leaf);bar(a+.13,b-.13,zt-.14,zt,.06,leaf)
            bar((a+b)/2-.025,(a+b)/2+.025,z0+.95,zt-.14,.055,leaf)
            h=b-.11 if (i==0 and n==2) else a+.06
            bx(f,h,h+.04,-dp+.07,-dp+.13,z0+.98,z0+1.22,BRASS,'metal','b')
        if z1>zt+.1:bar(x0,x1,zt,zt+.09)
        return
    # a sash window: frame, meeting rail, muntins, stone sill and lintel
    bar(x0,x0+.09,z0,z1,.07);bar(x1-.09,x1,z0,z1,.07);bar(x0+.09,x1-.09,z0,z0+.1,.07);bar(x0+.09,x1-.09,z1-.1,z1,.07)
    nv,nh=o.get('bars',(1,2))
    zm=(z0+z1)/2
    if nh:bar(x0+.09,x1-.09,zm-.04,zm+.04,.06)
    for i in range(1,nv+1):
        x=x0+(x1-x0)*i/(nv+1);bar(x-.018,x+.018,z0+.1,z1-.1,.05)
    for s,t in ((z0,zm),(zm,z1)):
        for i in range(1,nh):
            z=s+(t-s)*i/nh;bar(x0+.09,x1-.09,z-.016,z+.016,.035)
    if o.get('sill',True):bx(f,x0-.08,x1+.08,0,.09,z0-.14,z0,STONE,'concrete')
    if o.get('lintel',True):bx(f,x0-.06,x1+.06,0,.03,z1,z1+.2,shade(wallcol,.8),'brick')

# ------------------------------------------------------------ the school's roof: upper envelope of three hipped pieces
def plane(a,b,c):return (a,b,c)                        # z = a*u + b*v + c
def zof(p,u,v):return p[0]*u+p[1]*v+p[2]
PIECES=[
    (box(-12.2,2.2,2.9,21.9),[(K,0,ZE+K*12.2),(-K,0,ZE+K*2.9),(0,K,ZE-K*2.2),(0,-K,ZE+K*21.9),(0,0,11.0)]),
    (box(-4.65,5.0,5.5,18.9),[(-K,0,ZE+K*5.5),(0,K,ZE-K*5.0),(0,-K,ZE+K*18.9)]),
    (box(-5,8.25,7.55,15.25),[(0,K,ZE-K*8.25),(0,-K,ZE+K*15.25)])]

def half(poly,a,b,c):
    """Part of poly where a*u+b*v+c >= 0."""
    if abs(a)<1e-9 and abs(b)<1e-9:return poly if c>=0 else Polygon()
    n=math.hypot(a,b);a,b,c=a/n,b/n,c/n;x,y=-a*c,-b*c;R=200
    return poly.intersection(Polygon([(x-b*R,y+a*R),(x+b*R,y-a*R),(x+b*R+a*R,y-a*R+b*R),(x-b*R+a*R,y+a*R+b*R)]))

def roof_faces():
    out=[]
    for i,(R,P) in enumerate(PIECES):
        for j,p in enumerate(P):
            g=R
            for k,o in enumerate(P):
                if k!=j:g=half(g,o[0]-p[0],o[1]-p[1],o[2]-p[2])
            for n,(R2,P2) in enumerate(PIECES):
                if n==i or g.is_empty:continue
                h=R2
                for o in P2:h=half(h,o[0]-p[0],o[1]-p[1],o[2]-p[2]-(.001 if n<i else -.001))
                g=g.difference(h)
            for part in getattr(g,'geoms',[g]):
                if part.geom_type=='Polygon' and part.area>.03:out.append((part,p))
    return out

def roofz(u,v):
    z=0
    for R,P in PIECES:
        x0,y0,x1,y1=R.bounds
        if x0<=u<=x1 and y0<=v<=y1:z=max(z,min(zof(p,u,v) for p in P))
    return z

def school_roof(m,lod):
    for g,p in roof_faces():
        g=S.geometry.polygon.orient(g.simplify(.01))
        tris=[g] if not g.interiors and g.convex_hull.area-g.area<1e-3 else S.constrained_delaunay_triangles(g).geoms
        for t in tris:
            C=list(S.geometry.polygon.orient(t).exterior.coords)[:-1]
            if len(C)>=3:m.poly([(u,v,zof(p,u,v)) for u,v in C],'roof_slate',ROOF)

def eaves(m,pts,th=.18,drop=.0):
    """White eaves board round a rectangle edge run at height ZE, outward face on the right of p0->p1."""
    for (a,b),(c,d) in zip(pts,pts[1:]):
        m.poly([(a,b,ZE-th),(c,d,ZE-th),(c,d,ZE),(a,b,ZE)],'paint',TRIM)

def soffit(m,u0,v0,u1,v1):
    m.poly([(u0,v1,ZE-.18),(u1,v1,ZE-.18),(u1,v0,ZE-.18),(u0,v0,ZE-.18)],'paint',shade(TRIM,.92))

# ------------------------------------------------------------ school walls
def brickface(f,L,ops,lod,z1=ZE-.18,piers=(True,True),frieze=True,z0=FOOT):
    wall(f,L,z0,z1,ops,lod)
    if lod:
        if frieze:q(f,0,L,z1-.3,z1,.03,TRIM,'paint')
        return
    if frieze:bx(f,0,L,0,.07,z1-.22,z1,TRIM,'paint','b');bx(f,0,L,0,.05,z1-.52,z1-.22,shade(BRICK,.85),'brick')
    # the water table and the raised brick courses of the basement, stopped at the openings
    for s0,s1,d,c in ((1.68,1.86,.06,.8),(1.36,1.52,.04,.95),(1.04,1.2,.04,.95),(.72,.88,.04,.95),(.4,.56,.04,.95),(.08,.24,.04,.95)):
        cut=sorted((o['x0']-.09,o['x1']+.09) for o in ops if o['z0']<s1+.15 and o['z1']>s0);a=.63 if piers[0] and L>2 else 0
        end=L-.63 if piers[1] and L>2 else L
        for x0,x1 in cut+[(end,L)]:
            if min(x0,end)-a>.05:bx(f,a,min(x0,end),0,d,s0,s1,shade(BRICK,c),'brick')
            a=max(a,x1)
    for side,x in zip(piers,(0,L-.62)):
        if side and L>2:bx(f,x+.001,x+.619,0,.09,1.861,z1-.521,shade(BRICK,1.04),'brick');bx(f,x+.001,x+.619,0,.11,FOOT,1.679,shade(BRICK,.9),'brick')
        if side and L>2:
            for s0 in (.08,.4,.72,1.04,1.36):bx(f,x-.02,x+.64,.111,.14,s0,s0+.16,BRICK,'brick')

def tall(x,**k):return W(x,1.2,2.75,5.55,bars=(1,2),**k)
def cellar(x,**k):return W(x,1.15,.28,1.22,bars=(1,0),sill=False,**k)
def row(xs):return [w for x in xs for w in (tall(x),cellar(x))]

def school(m,lod):
    u0,u1,v0,v1=-11.85,2.55,2.55,21.5
    # north
    face(m,(u1,v1),(u0,v1),lambda f,L:brickface(f,L,row((L/2-3.3,L/2,L/2+3.3)),lod))
    # west: from north to south: two windows, the red door, three windows
    vs=(19.6,16.55,13.5,10.45,7.4,4.35)
    def west(f,L):
        ops=[]
        for i,v in enumerate(vs[:5]):
            x=v1-v
            if i==2:ops.append(W(x,1.05,FLOOR+.02,4.05,'door',leaf=RED));ops.append(cellar(x))
            else:ops+=[tall(x),cellar(x)]
        ops.append(tall(v1-vs[5]))
        brickface(f,L,ops,lod)
    face(m,(u0,v1),(u0,v0),west)
    # south: the link takes the eastern end
    def south(f,L):
        ops=row((2.4,5.6,8.8))
        brickface(f,L,ops,lod,piers=(True,False))
    face(m,(u0,v0),(u1,v0),south)
    # east: recessed ends, the middle bay and the porch between its two halves
    face(m,(u1,v0),(u1,5.35),lambda f,L:brickface(f,L,[],lod,piers=(False,False)))
    face(m,(u1,18.55),(u1,v1),lambda f,L:brickface(f,L,[tall(L/2),cellar(L/2)],lod,piers=(False,True)))
    for p0,p1 in (((u1,5.35),(5.2,5.35)),((5.2,18.55),(u1,18.55))):
        face(m,p0,p1,lambda f,L:brickface(f,L,[],lod,piers=(False,False)))
    face(m,(5.2,5.35),(5.2,8.55),lambda f,L:brickface(f,L,[tall(L/2),cellar(L/2)],lod))
    face(m,(5.2,14.95),(5.2,18.55),lambda f,L:brickface(f,L,[tall(L/2),cellar(L/2)],lod))
    school_roof(m,lod)
    # eaves boards and soffits round the roof
    eaves(m,[(2.9,18.9),(2.9,21.9),(-12.2,21.9),(-12.2,2.2),(2.9,2.2),(2.9,5.0),(5.5,5.0),(5.5,8.25)])
    eaves(m,[(5.5,15.25),(5.5,18.9),(2.9,18.9)])
    if not lod:
        for r in ((-12.2,2.2,u0,21.9),(u0,21.5,u1,21.9),(u1,18.9,2.9,21.9),(u0,2.2,u1,v0),(u1,2.2,2.9,5.0),(u1,5.0,5.5,5.35),(u1,18.55,5.5,18.9),(5.2,5.35,5.5,8.25),(5.2,15.25,5.5,18.55)):soffit(m,*r)

# ------------------------------------------------------------ porch
def column(m,u,v,z0,z1,lod):
    n=6 if lod else 14
    m.box(u-.29,u+.29,v-.29,v+.29,z0,z0+.14,'paint',TRIM,'d')
    m.lathe([(.26,z0+.14),(.26,z0+.2),(.21,z0+.28),(.205,z0+1.3),(.17,z1-.24),(.2,z1-.2),(.19,z1-.16),(.27,z1-.12)],n,(u,v),'paint',TRIM)
    m.box(u-.29,u+.29,v-.29,v+.29,z1-.12,z1,'paint',TRIM,'u')

def porch(m,lod):
    vc,u1=11.75,7.2;a,b=8.55,14.95
    # brick cheeks at the sides, up to the beam
    for s0,s1 in ((a,a+.55),(b-.55,b)):
        m.box(5.2,u1,s0,s1,FOOT,5.7,'brick',BRICK,'l')
        if not lod:m.box(5.21,u1+.05,s0-.05,s1+.05,1.68,1.86,'brick',shade(BRICK,.78),'')
    # entry wall, set back, painted
    def entry(f,L):
        ops=[W(L/2,1.6,FLOOR,4.1,'door'),W(L/2-1.18,.46,2.7,4.1,bars=(1,3),sill=False,lintel=False),W(L/2+1.18,.46,2.7,4.1,bars=(1,3),sill=False,lintel=False),
             W(L/2,1.6,4.3,4.85,bars=(5,0),sill=False,lintel=False),W(L/2-1.18,.46,4.3,4.85,bars=(1,0),sill=False,lintel=False),W(L/2+1.18,.46,4.3,4.85,bars=(1,0),sill=False,lintel=False)]
        wall(f,L,FOOT,5.7,ops,lod,RED,'paint')
        if not lod:
            for x0,x1 in ((L/2-1.56,L/2-1.42),(L/2-.94,L/2-.8),(L/2+.8,L/2+.94),(L/2+1.42,L/2+1.56)):bx(f,x0,x1,0,.05,FLOOR,5.0,TRIM,'paint')
            bx(f,L/2-1.62,L/2+1.62,0,.08,5.0,5.14,TRIM,'paint');bx(f,L/2-1.41,L/2-.95,0,.035,FLOOR,2.56,TRIM,'paint');bx(f,L/2+.95,L/2+1.41,0,.035,FLOOR,2.56,TRIM,'paint')
            for x0,x1 in ((L/2-1.42,L/2-.94),(L/2-.8,L/2+.8),(L/2+.94,L/2+1.42)):bx(f,x0,x1,0,.04,4.12,4.28,TRIM,'paint')
    face(m,(5.2,a+.55),(5.2,b-.55),entry)
    # deck and ceiling
    m.box(5.2,u1,a+.55,b-.55,FOOT,FLOOR,'paint',shade(STEP,.9),'dl')
    m.poly([(5.2,b-.55,5.7),(u1,b-.55,5.7),(u1,a+.55,5.7),(5.2,a+.55,5.7)],'paint',TRIM)
    for v in (9.55,13.95):column(m,6.9,v,FLOOR,5.7,lod)
    # beam and pediment
    m.poly([(u1,b-.6,5.7),(u1+.12,b-.6,5.7),(u1+.12,a+.6,5.7),(u1,a+.6,5.7)],'paint',TRIM)      # the beam's underside in front of the ceiling
    m.box(5.2,u1+.12,a-.06,b+.06,5.7,6.45,'paint',TRIM,'d')
    m.poly([(5.2,a-.06,5.7),(u1+.12,a-.06,5.7),(u1+.12,a+.6,5.7),(5.2,a+.6,5.7)][::-1],'paint',TRIM)
    m.poly([(5.2,b-.6,5.7),(u1+.12,b-.6,5.7),(u1+.12,b+.06,5.7),(5.2,b+.06,5.7)][::-1],'paint',TRIM)
    m.box(5.6,u1+.28,a-.25,b+.25,6.45,6.6,'paint',TRIM,'l')
    zt=lambda v:ZE+K*(3.5-abs(v-vc))-.14
    m.poly([(u1+.1,vc-3.42,6.6),(u1+.1,vc+3.42,6.6),(u1+.1,vc+3.42,max(6.6,zt(vc+3.42))),(u1+.1,vc,zt(vc)),(u1+.1,vc-3.42,max(6.6,zt(vc-3.42)))],'paint',TRIM)
    for s in (-1,1):                                             # raking boards
        e=vc+s*3.5;P=[(7.55,e,ZE-.18),(7.55,vc,ZE+K*3.5-.18),(7.55,vc,ZE+K*3.5),(7.55,e,ZE)]
        m.poly(P[::-1] if s>0 else P,'paint',TRIM)
        U=[(u1+.1,e,ZE-.18),(7.55,e,ZE-.18),(7.55,vc,ZE+K*3.5-.18),(u1+.1,vc,ZE+K*3.5-.18)]
        m.poly(U if s>0 else U[::-1],'paint',shade(TRIM,.92))
        f=[(5.5,e,ZE-.18),(7.55,e,ZE-.18),(7.55,e,ZE),(5.5,e,ZE)]
        m.poly(f if s<0 else f[::-1],'paint',TRIM)
    for v0_,v1_ in ((vc-3.5,a-.06),(b+.06,vc+3.5)):          # the eave ends beside the beam, closed from below
        m.poly([(5.5,v1_,ZE-.18),(u1+.1,v1_,ZE-.18),(u1+.1,v0_,ZE-.18),(5.5,v0_,ZE-.18)],'paint',shade(TRIM,.92))
    m.poly([(5.21,a,6.45),(5.21,b,6.45),(5.21,b,ZE),(5.21,a,ZE)],'paint',TRIM)       # closes the gap above the porch beam
    def fan(f,L):
        r,z=.62,7.25;A=[(L/2-r*math.cos(math.pi*i/10),z+r*math.sin(math.pi*i/10)) for i in range(11)]
        f.poly([(x,-.012,y) for x,y in A][::-1],'glass',GLASS)
        G=[(L/2-(r+.11)*math.cos(math.pi*i/10),z+(r+.11)*math.sin(math.pi*i/10)) for i in range(11)]
        for p,s_,g,h in zip(A,A[1:],G[1:],G):f.poly([(p[0],-.04,p[1]),(s_[0],-.04,s_[1]),(g[0],-.04,g[1]),(h[0],-.04,h[1])],'paint',TRIM)
        if not lod:
            for i in (2,4,6,8):
                x,y=A[i];ux,uy=x-L/2,y-z;n=math.hypot(ux,uy);px,pz=-uy/n*.016,ux/n*.016
                f.poly([(L/2-px,-.026,z-pz),(x-px,-.026,y-pz),(x+px,-.026,y+pz),(L/2+px,-.026,z+pz)],'paint',TRIM)
            bx(f,L/2-r-.15,L/2+r+.15,0,.05,z-.1,z,TRIM,'paint')
    face(m,(u1+.1,vc-1),(u1+.1,vc+1),fan)
    # the wide wooden steps and their rails
    n=10;h=FLOOR/(n)
    for i in range(1,n):
        x=u1+(i-1)*.3;m.box(x,x+.3,vc-1.95,vc+1.95,FOOT,FLOOR-i*h,'paint',shade(STEP,1-.05*(i%2)),'dl')
    if not lod:
        for v in (vc-1.9,vc+1.9,vc):
            m.tube((u1,v,FLOOR+.92),(u1+2.72,v,h+.95),.032,.032,5,'metal',IRON)
            for x,z in ((u1+.08,FLOOR),(u1+1.36,FLOOR-4.5*h),(u1+2.65,h)):m.tube((x,v,z-.15),(x,v,z+.93),.025,.025,5,'metal',IRON)
        m.box(u1+.13,u1+.2,vc-.02,vc+.02,6.0,6.12,'metal',IRON,'')
        for v in (vc-1.55,vc+1.55):                                # lamps beside the door
            m.box(5.2,5.33,v-.07,v+.07,3.6,3.9,'metal',IRON,'l')

def chimney(m,lod):
    u,v=-3.55,12.3
    m.box(u-.55,u+.55,v-.55,v+.55,10.4,12.55,'brick',shade(BRICK,.95),'du')
    if not lod:
        for s,t in ((-1,-1),(1,-1),(1,1),(-1,1)):m.box(u+s*.45-.06,u+s*.45+.06,v+t*.45-.06,v+t*.45+.06,12.55,12.85,'brick',BRICK,'du')
        m.box(u-.4,u+.4,v-.4,v+.4,12.5,12.6,'metal','#2e2f30','d')
    a=.82;z=12.85
    m.box(u-a,u+a,v-a,v+a,z,z+.1,'metal','#54443a','')
    for i,(p,r) in enumerate((((-a,-a),(a,-a)),((a,-a),(a,a)),((a,a),(-a,a)),((-a,a),(-a,-a)))):
        m.poly([(u+p[0],v+p[1],z+.1),(u+r[0],v+r[1],z+.1),(u,v,z+.45)],'metal','#5e4c40')

def extras(m,lod):
    # small gabled roof vents on the south and north slopes, pipes
    for v,d in ((6.0,-1),(18.3,1)):
        u=-4.6;z=roofz(u,v)
        a=[(u-.45,v+d*.45,z-.25),(u+.45,v+d*.45,z-.25),(u,v+d*.45,z+.3)]
        m.poly(a if d<0 else a[::-1],'paint',shade(TRIM,.9))
        zb=roofz(u,v-d*.55)
        for s in (-1,1):
            P=[(u+s*.55,v+d*.55,z-.3),(u,v+d*.55,z+.36),(u,v-d*.55,z+.36),(u+s*.55,v-d*.55,z-.3)]
            m.poly(P if s*d>0 else P[::-1],'roof_slate',shade(ROOF,.92))
    if lod:return
    z=roofz(1.0,8.0);m.tube((1.0,8.0,z-.2),(1.0,8.0,z+.55),.14,.14,8,'metal',METAL);m.lathe([(.14,z+.55),(.24,z+.62),(.02,z+.74)],8,(1.0,8.0),'metal',METAL)
    for u,v in ((-11.93,2.75),(-11.93,21.3),(2.63,21.3),(2.63,3.0)):m.tube((u,v,0),(u,v,ZE-.2),.055,.055,6,'metal',TRIM,caps=False)

def rear(m,lod):
    # wooden stair from the red door down towards the south
    u0=-11.85;x0,x1=u0-1.15,u0
    m.box(x0,x1,12.75,14.25,FLOOR-.14,FLOOR,'wood','#7d6a55','')
    n=9;h=FLOOR/n
    for i in range(n-1):
        v=12.75-(i+1)*.3;z=FLOOR-(i+1)*h
        m.box(x0,x1-.15,v,v+.3,z-.05,z,'wood','#7d6a55','')
    if not lod:
        for x in (x0+.04,x1-.19):
            m.tube((x,12.75,FLOOR-.2),(x,12.75-2.45,.0),.06,.06,4,'wood','#6e5c49')
            m.tube((x,12.75,FLOOR+.95),(x,12.75-2.45,1.1),.035,.035,4,'wood','#8a7660')
            for v,z in ((14.2,FLOOR),(12.75,FLOOR),(11.5,1.0),(10.35,.15)):m.tube((x,v,z-.3),(x,v,z+.95),.04,.04,4,'wood','#8a7660')
        m.tube((x0+.04,14.2,FLOOR+.95),(x0+.04,12.75,FLOOR+.95),.035,.035,4,'wood','#8a7660')
        for v in (14.1,12.9):m.tube((x0+.1,v,-.3),(x0+.1,v,FLOOR-.14),.06,.06,4,'wood','#6e5c49')
    # two low hoods over the cellar ways
    for v0,v1 in ((4.3,6.4),(17.7,19.8)):
        m.box(-13.35,u0,v0+.1,v1-.1,FOOT,1.55,'paint','#cfcdc5','r')
        T=[(-13.55,v0,1.65),(u0,v0,2.3),(u0,v1,2.3),(-13.55,v1,1.65)]
        m.poly(T,'metal','#9aa0a2');m.poly([(x,y,z-.07) for x,y,z in T][::-1],'metal','#7d8285')
        m.poly([(-13.55,v0,1.58),(-13.55,v1,1.58),(-13.55,v1,1.65),(-13.55,v0,1.65)][::-1],'metal','#9aa0a2')
        for v,flip in ((v0+.1,False),(v1-.1,True)):
            P=[(-13.35,v,1.55),(u0,v,1.55),(u0,v,2.2),(-13.35,v,1.62)];m.poly(P if not flip else P[::-1],'paint','#cfcdc5')
        if not lod:
            face(m,(-13.35,v1-.1),(-13.35,v0+.1),lambda f,L:(bx(f,.45,L-.45,0,.03,.05,1.35,'#8f9294','metal'),bx(f,L-.65,L-.58,.03,.07,.7,.85,IRON,'metal')))

# ------------------------------------------------------------ link and wing of the 1950s
def glazed(f,x0,x1,z0,z1,lod,panel=None,bay=1.2,door=(),top=False):
    """A window wall: glass set back with white posts and rails; panel colour below the sill rail."""
    q(f,x0,x1,z0,z1,-.1,GLASS,'glass')
    f.poly([(x0,.1,z1),(x1,.1,z1),(x1,0,z1),(x0,0,z1)],'paint',TRIM);f.poly([(x0,0,z0),(x1,0,z0),(x1,.1,z0),(x0,.1,z0)],'paint',TRIM)
    f.poly([(x0,.1,z0),(x0,.1,z1),(x0,0,z1),(x0,0,z0)],'paint',TRIM);f.poly([(x1,0,z0),(x1,0,z1),(x1,.1,z1),(x1,.1,z0)],'paint',TRIM)
    n=max(1,round((x1-x0)/bay));w=(x1-x0)/n
    if lod:
        if panel:q(f,x0,x1,*((z1-.55,z1) if top else (z0,z0+.8)),-.05,panel,'paint')
        return
    for i in range(n+1):
        x=x0+i*w;a,b=max(x0,x-.04),min(x1,x+.04);bx(f,a,b,-.098,.02,z0,z1,TRIM,'paint')
    for i in range(n):
        a,b=x0+i*w+.042,x0+(i+1)*w-.042
        if i in door:
            bx(f,a,b,-.098,-.03,z0,z0+.9,RED,'paint');bx(f,a,a+.1,-.098,-.03,z0+.9,z0+2.15,RED,'paint');bx(f,b-.1,b,-.098,-.03,z0+.9,z0+2.15,RED,'paint')
            bx(f,a,b,-.098,-.03,z0+2.152,z0+2.24,RED,'paint');h=b-.18;bx(f,h,h+.04,-.028,.03,z0+1.0,z0+1.2,METAL,'metal')
            continue
        if panel and top:bx(f,a,b,-.098,-.05,z1-.55,z1-.03,panel,'paint');bx(f,a,b,-.098,-.04,z1-.62,z1-.552,TRIM,'paint');bx(f,a,b,-.098,-.04,z0+.55,z0+.61,TRIM,'paint');continue
        if panel:bx(f,a,b,-.098,-.05,z0,z0+.8,panel,'paint');bx(f,a,b,-.098,-.04,z0+.802,z0+.86,TRIM,'paint')
        else:bx(f,a,b,-.098,-.04,z0+.02,z0+.08,TRIM,'paint')
        bx(f,a,b,-.098,-.045,z1-.62,z1-.57,TRIM,'paint')

def low(f,L,z1,ops,lod,glass=()):
    """A brick wall of the wing or link; glass: (x0,x1,z0,z1,panel,bay,door) window walls."""
    cuts=[(g[0],g[1]) for g in glass];a=0
    for x0,x1 in sorted(cuts)+[(L,L)]:
        if x0-a>.01:
            wall_=[o for o in ops if o['x0']>=a and o['x1']<=x0]
            g=Mesh();wall(g,x0-a,FOOT,z1,[dict(o,x0=o['x0']-a,x1=o['x1']-a) for o in wall_],lod);f.add(g,at=(a,0,0))
        a=x1
    for x0,x1,z0,zz,panel,bay,door,*top in glass:
        q(f,x0,x1,FOOT,z0,0,BRICK if z0>.3 else '#8d8a84','brick' if z0>.3 else 'concrete');q(f,x0,x1,zz,z1,0,TRIM,'paint')
        glazed(f,x0,x1,z0,zz,lod,panel,bay,door,bool(top))

def link(m,lod):
    z=2.9
    def fascia(m_,pts):
        for (a,b),(c,d) in zip(pts,pts[1:]):m_.poly([(a,b,z-.3),(c,d,z-.3),(c,d,z),(a,b,z)],'paint',TRIM)
    # walls (0.25 inside the roof edge)
    u0,u1=.97,5.53
    face(m,(u1,-3.35),(u1,5.3),lambda f,L:low(f,L,z-.3,[],lod,[(.3,L-.3,.15,2.45,None,1.05,(2,))]))
    face(m,(u0,2.55),(u0,-3.35),lambda f,L:low(f,L,z-.3,[],lod,[(2.6,L-.4,.15,2.45,None,1.1,(1,))]))
    face(m,(u1,5.3),(u1,8.5),lambda f,L:low(f,L,z-.3,[],lod))
    face(m,(u1,8.5),(5.2,8.5),lambda f,L:q(f,0,L,FOOT,z-.3,0,BRICK,'brick'))
    a0,a1,b0,b1=-2.78,9.3,-8.67,-3.35
    face(m,(a1,b1),(u1,b1),lambda f,L:low(f,L,z-.3,[],lod,[(.3,L-.3,.15,2.45,None,1.1,())]))
    face(m,(u0,b1),(a0,b1),lambda f,L:low(f,L,z-.3,[],lod,[(.35,L-.35,.15,2.45,None,1.2,(1,))]))
    face(m,(a0,b1),(a0,b0),lambda f,L:low(f,L,z-.3,[W(L/2,1.6,1.0,2.3,bars=(2,0))],lod))
    face(m,(a1,b0),(a1,b1),lambda f,L:low(f,L,z-.3,[W(L/2,1.6,1.0,2.3,bars=(2,0))],lod))
    # flat roof, one outline
    roofshape=S.union_all([box(.72,-3.13,5.78,8.6),box(-3.03,-8.67,9.55,-3.1),box(.72,1.82,5.78,2.2)])
    C=list(S.geometry.polygon.orient(roofshape.simplify(.01)).exterior.coords)
    for t in S.constrained_delaunay_triangles(roofshape).geoms:
        m.poly([(x,y,z-.02) for x,y in list(S.geometry.polygon.orient(t).exterior.coords)[:-1]],'roof_membrane',FLAT)
        if not lod:m.poly([(x,y,z-.3) for x,y in list(S.geometry.polygon.orient(t,sign=-1.0).exterior.coords)[:-1]],'paint',shade(TRIM,.9))
    fascia(m,C)
    if not lod:
        for u,v in ((3.2,-.5),(1.8,-5.5)):m.box(u-.25,u+.25,v-.25,v+.25,z-.02,z+.28,'metal',METAL,'d')

def wing(m,lod):
    u0,u1,v0,v1=-7.93,14.34,-19.93,-8.67
    zr=lambda v:2.66+(4.17-2.66)*(v-v0)/(v1-v0)
    a0,a1,b0,b1=u0+.3,u1-.3,v0+.45,v1-.02
    th=.28
    def rake(f,x0,x1,za,zb):
        """Brick under the sloping roof: from za at x0 to zb at x1, above the flat top of the wall."""
        base=min(za,zb)
        f.poly([(x0,0,base),(x1,0,base)]+([(x1,0,zb)] if zb>base+.01 else [])+([(x0,0,za)] if za>base+.01 else []),'brick',BRICK)
    H=zr(b0)-th
    # south: a row of classroom windows
    def south(f,L):
        low(f,L,H,[],lod,[(1.0+i*5.3,1.0+i*5.3+4.3,.85,H-.12,RED,1.08,()) for i in range(4)])
    face(m,(a0,b0),(a1,b0),south)
    # north: glazed on both sides of the link
    HN=zr(b1)-th
    face(m,(a1,b1),(9.3,b1),lambda f,L:low(f,L,HN,[],lod,[(.6,L-.3,.15,3.0,RED,1.1,(1,),True)]))
    face(m,(-2.78,b1),(a0,b1),lambda f,L:low(f,L,HN,[],lod,[(.3,L-.5,.15,3.0,RED,1.05,(),True)]))
    face(m,(9.3,b1),(-2.78,b1),lambda f,L:q(f,0,L,2.6,HN,0,BRICK,'brick'))
    # east (front) and west: brick with a high ribbon of windows
    def east(f,L):
        low(f,L,H,[W(x,1.5,1.55,2.3,bars=(1,0),lintel=False) for x in (1.3,2.9,4.5,6.1)],lod);rake(f,0,L,zr(b0)-th,zr(b1)-th)
    face(m,(a1,b0),(a1,b1),east)
    def westf(f,L):
        low(f,L,H,[W(L/2,1.05,.12,2.25,'door',leaf=RED),W(L/2+3,1.5,1.3,2.2,bars=(1,0))],lod);rake(f,0,L,zr(b1)-th,zr(b0)-th)
    face(m,(a0,b1),(a0,b0),westf)
    # the sloping roof with its white edge
    T=[(u0,v0,zr(v0)),(u1,v0,zr(v0)),(u1,v1,zr(v1)),(u0,v1,zr(v1))]
    m.poly(T,'roof_membrane',FLAT);m.poly([(x,y,z-th) for x,y,z in T][::-1],'paint',shade(TRIM,.9))
    for p,r in zip(T,T[1:]+T[:1]):m.poly([(p[0],p[1],p[2]-th),(r[0],r[1],r[2]-th),r,p],'paint',TRIM)
    if not lod:
        m.tube((-6.8,-9.6,zr(-9.6)-.1),(-6.8,-9.6,9.5),.05,.02,5,'metal',METAL)
        for u,v in ((-4,-12),(6,-15)):
            z=zr(v);m.tube((u,v,z-.1),(u,v,z+.35),.12,.12,8,'metal',METAL)

def build(f,b,lod,pieces):
    school(f,lod);porch(f,lod);chimney(f,lod);extras(f,lod);rear(f,lod);link(f,lod);wing(f,lod)

turned_=build
turned_.angle=-1.8
build=turned(turned_)
