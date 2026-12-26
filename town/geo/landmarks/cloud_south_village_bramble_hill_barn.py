"""The big cross-gabled barn of Bramble Hill Farm, west of South Pleasant Street, South Amherst (toa-16278): an old
dairy barn with a cupola and a silo, and the connected south wing on the footprint of the hay barn, rebuilt and
taken here to be the farm's "Blue Barn". East side (the yard and the drive) is the front.

MEASURED  Outline from records/buildings.json. Laser scan (scan/toa-16278.npz), planes fitted to the points:
          south wing ridge north-south at x -0.32, 10.0 m, both slopes 1.00 per metre; its cross gable ridge
          east-west at y -11.46, 10.0 m, 1.00; cross wing ridge east-west at y 4.63, 9.7 m, 0.66; north block
          ridge 7.17 m, 0.57; west lean-to roof 3.48 + 0.197 x. Cupola about 3.2 x 2.9 m over its eaves, top 13.
          Silo west of the wall, centre (-9.3, -3.9), about 4.7 m across, dome top 10.5.
FOUND     Still standing, silo and cupola included, light roofs on the south wing and north end, darker shingles
          on the middle: MassGIS aerials of 2023 and 2025,
          https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025/MapServer
          Farm name, former dairy farm, old barns renovated: https://apearts.org/affiliate-projects
          and https://www.bramblehillfarm.com/
          Less sure, from search results only: dairy barn restored from 1997, wing on the footprint of the
          connected hay barn, a "Blue Barn" of about 2,300 sq ft with trusses.
          The drive passes a "blue barn", a grower's pickup directions:
          https://www.oldfriendsfarm.com/flower-pickup
          The farm site's own photo of ANOTHER of its barns: weathered vertical boards, small white windows,
          a sliding-door track, a low lean-to.
INFERRED  That the south wing is the Blue Barn (its plan area fits) and that it is painted blue; the old part
          weathered boards like the farm's other barn.
SEAT      The default.
MADE UP   Every wall of this building: all doors, windows, their places, trim, the muted blue, the sign and its
          place, silo surface and chute, louvres, weathervane, lamps, meter, downspouts. LOOKS UNPROVEN.
"""
import math
from mesh import Mesh
from letters import signband
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

NAME='cloud_south_village_bramble_hill_barn'; IDS=['toa-16278']

OLD='#6e675e'; OLD2='#675f57'; BLUE='#5b7488'; TRIM='#d9d5c8'; GLASS='#35434b'; STONE='#77736a'; CONC='#96928a'
METAL_ROOF='#a9adac'; SHINGLE='#86817a'; CAP='#bcc0bf'; IRON='#35383a'; ALU='#9da1a3'; BDOOR='#46586a'; ODOOR='#59504a'
SILO='#b3afa4'; DOME='#d8d9d4'; LOUV='#3b3632'

# ---------------------------------------------------------------- roofs: (domain, (a,b,c) z=a+bx+cy, slot, colour, ridge)
def gable_x(x0,x1,y0,y1,xr,h,s,slot,col):     # ridge runs north-south
    return [(box(x0,y0,xr,y1),(h-s*xr,s,0),slot,col,('x',xr)),(box(xr,y0,x1,y1),(h+s*xr,-s,0),slot,col,('x',xr))]
def gable_y(x0,x1,y0,y1,yr,h,s,slot,col):     # ridge runs east-west
    return [(box(x0,y0,x1,yr),(h-s*yr,0,s),slot,col,('y',yr)),(box(x0,yr,x1,y1),(h+s*yr,0,-s),slot,col,('y',yr))]
ROOFS=(gable_x(-6.75,6.45,-20.4,4.63,-.32,10.01,1.0,'roof_seam',METAL_ROOF)
      +gable_y(-6.75,6.45,-17.86,-5.06,-11.46,10.01,1.0,'roof_seam',METAL_ROOF)
      +gable_y(-6.75,10.2,-1.88,11.45,4.63,9.70,.657,'roof_asphalt',SHINGLE)
      +gable_x(-6.5,6.35,4.63,18.5,-.13,7.17,.572,'roof_seam',METAL_ROOF))

def zr(p,x,y): return p[0]+p[1]*x+p[2]*y
def roof_z(x,y):
    v=[zr(p,x,y) for d,p,*_ in ROOFS if d.bounds[0]-.01<=x<=d.bounds[2]+.01 and d.bounds[1]-.01<=y<=d.bounds[3]+.01]
    return max(v)

def half(a,b,c):
    """The part of the plane where a+bx+cy > 0, or None/all."""
    R=60; sq=Polygon([(-R,-R),(R,-R),(R,R),(-R,R)])
    if abs(b)<1e-9 and abs(c)<1e-9: return sq if a>0 else None
    n=math.hypot(b,c); nx,ny=b/n,c/n; px,py=-a*b/n**2,-a*c/n**2
    return Polygon([(px-ny*R,py+nx*R),(px+ny*R,py-nx*R),(px+ny*R+nx*R,py-nx*R+ny*R),(px-ny*R+nx*R,py+nx*R+ny*R)])

def roofs(m,lod):
    for i,(d,p,slot,col,ridge) in enumerate(ROOFS):
        cover=[]
        for j,(e,q,*_) in enumerate(ROOFS):
            if i==j: continue
            h=half(q[0]-p[0],q[1]-p[1],q[2]-p[2])
            # a higher eave hides a lower roof only from the wall line inwards: under the overhang the lower roof goes on
            if q[2] and e.bounds[2]>10: e=e.intersection(box(-9,-1.6,11,11.15))
            if h is not None: cover.append(e.intersection(h))
        vis=d.difference(unary_union(cover))
        for g in getattr(vis,'geoms',[vis]):
            if g.geom_type!='Polygon' or g.area<.05: continue
            assert not g.interiors
            g=g.simplify(.005); pts=list(g.exterior.coords)[:-1]
            if not g.exterior.is_ccw: pts=pts[::-1]
            top=[(x,y,zr(p,x,y)) for x,y in pts]; low=[(x,y,z-.14) for x,y,z in top]
            m.poly(top,slot,col); m.poly(low[::-1],'paint',TRIM if not lod else col)
            x0,y0,x1,y1=d.bounds
            for k in range(len(pts)):
                a,b=pts[k],pts[(k+1)%len(pts)]
                for ax,val in ((0,x0),(0,x1),(1,y0),(1,y1)):
                    if abs(a[ax]-val)<.01 and abs(b[ax]-val)<.01 and not (ridge[0]=='xy'[ax] and abs(ridge[1]-val)<.01):
                        n=(k+1)%len(pts)
                        if math.dist(a,b)>.03: m.poly([low[k],low[n],top[n],top[k]],'paint',TRIM)
    if not lod:
        for a,b in (((-.32,-20.42),(-.32,3.4)),((-6.77,-11.46),(-.32,-11.46)),((-.32,-11.46),(6.47,-11.46)),
                    ((-6.62,4.63),(-1.4,4.63)),((1.4,4.63),(10.22,4.63)),((-.13,8.5),(-.13,18.52))):
            z=10.02 if a[1]<3 and b[1]<3.5 else (9.71 if abs(a[1]-4.63)<.1 else 7.18)
            m.tube((*a,z),(*b,z),.08,n=6,slot='metal',color=CAP)

# ---------------------------------------------------------------- walls
def bx(f,x0,x1,o0,o1,z0,z1,color,slot='paint',skip='b'): f.box(x0,x1,-o1,-o0,z0,z1,slot,color,skip)
def q(f,x0,x1,z0,z1,out,color,slot='paint'):
    if x1-x0>.002 and z1-z0>.002: f.poly([(x0,-out,z0),(x1,-out,z0),(x1,-out,z1),(x0,-out,z1)],slot,color)
def reveal(f,x0,x1,z0,z1,dp):
    for p in ([(x0,0,z0),(x1,0,z0),(x1,dp,z0),(x0,dp,z0)],[(x0,dp,z1),(x1,dp,z1),(x1,0,z1),(x0,0,z1)],
              [(x0,0,z0),(x0,dp,z0),(x0,dp,z1),(x0,0,z1)],[(x1,dp,z0),(x1,0,z0),(x1,0,z1),(x1,dp,z1)]):
        f.poly(p,'paint',TRIM)
def casing(f,x0,x1,z0,z1,sill=True):
    bx(f,x0-.11,x0,0,.05,z0,z1,TRIM); bx(f,x1,x1+.11,0,.05,z0,z1,TRIM)
    bx(f,x0-.14,x1+.14,0,.085,z1,z1+.13,TRIM,skip='b')
    if sill: bx(f,x0-.15,x1+.15,0,.12,z0-.09,z0,TRIM,skip='')

def window(f,o,lod):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1']
    if lod: q(f,x0,x1,z0,z1,.02,GLASS,'glass'); return
    reveal(f,x0,x1,z0,z1,.11); q(f,x0,x1,z0,z1,-.11,GLASS,'glass'); casing(f,x0,x1,z0,z1)
    for a,b,c,d in ((x0,x0+.055,z0,z1),(x1-.055,x1,z0,z1),(x0+.055,x1-.055,z0,z0+.06),(x0+.055,x1-.055,z1-.055,z1)):
        bx(f,a,b,-.11,-.07,c,d,TRIM)
    n=max(2,round((x1-x0)/.38))
    for i in range(1,n): x=x0+(x1-x0)*i/n; bx(f,x-.013,x+.013,-.11,-.09,z0+.06,z1-.055,TRIM,skip='bdu')
    bx(f,x0+.055,x1-.055,-.11,-.082,(z0+z1)/2-.02,(z0+z1)/2+.02,TRIM)

def person(f,o,lod):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1']; col=o.get('col',ODOOR)
    if lod: q(f,x0,x1,z0,z1,.02,col); return
    reveal(f,x0,x1,z0,z1,.13); q(f,x0,x1,z0,z1,-.13,col,'wood'); casing(f,x0,x1,z0,z1,False)
    q(f,x0+.2,x1-.2,z0+1.2,z1-.2,-.115,GLASS,'glass')
    for a,b,c,d in ((x0+.14,x1-.14,z0+1.12,z0+1.2),(x0+.14,x1-.14,z1-.2,z1-.13),(x0+.14,x0+.2,z0+1.2,z1-.2),(x1-.2,x1-.14,z0+1.2,z1-.2)):
        bx(f,a,b,-.13,-.1,c,d,TRIM)
    bx(f,x1-.16,x1-.11,-.11,-.05,z0+.95,z0+1.12,IRON,'metal')
    bx(f,x0-.15,x1+.15,0,.42,z0-.6,z0,CONC,'concrete',skip='b')
    step=o.get('ground',z0-.14)
    if z0-.14-step>.12: bx(f,x0-.2,x1+.2,0,.8,step-.1,z0-.14,CONC,'concrete',skip='b')

def stable(f,o,lod):
    """A two-leaf dutch door of boards."""
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1']
    if lod: q(f,x0,x1,z0,z1,.02,ODOOR); return
    reveal(f,x0,x1,z0,z1,.08); q(f,x0,x1,z0,z1,-.08,ODOOR,'board_batten'); casing(f,x0,x1,z0,z1,False)
    for c,d in ((z0+.1,z0+.22),(z0+1.02,z0+1.13),(z0+1.17,z0+1.28),(z1-.22,z1-.1)): bx(f,x0+.03,x1-.03,-.08,-.055,c,d,TRIM)
    for a,c,b,d in ((x0+.1,z0+.22,x1-.1,z0+1.02),(x0+.1,z0+1.28,x1-.1,z1-.22)): f.tube((a,.062,c),(b,.062,d),.035,n=4,slot='paint',color=TRIM,caps=False)
    for z in (z0+.35,z1-.4): bx(f,x0+.02,x0+.35,-.06,-.04,z,z+.05,IRON,'metal')

def slider(f,o,lod):
    """A pair of sliding doors on an iron track outside the wall, glazed lights at the top."""
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1']; mid=(x0+x1)/2; col=o.get('col',BDOOR)
    if lod: q(f,x0,x1,z0,z1,.03,col); return
    for a,b in ((x0,mid-.012),(mid+.012,x1)):
        bx(f,a,b,.03,.09,z0+.04,z1,col,'board_batten')
        for z in (z0+.16,z0+1.15,z1-.82,z1-.12): bx(f,a+.03,b-.03,.09,.122,z-.07,z+.07,TRIM)
        for x in (a+.07,b-.07): bx(f,x-.065,x+.065,.09,.114,z0+.04,z1-.045,TRIM)
        f.tube((a+.14,-.102,z0+.24),(b-.14,-.102,z0+1.07),.045,n=4,slot='paint',color=TRIM,caps=False)
        q(f,a+.2,b-.2,z1-.7,z1-.22,.095,GLASS,'glass')
        for x in ((a+b)/2,): bx(f,x-.015,x+.015,.095,.11,z1-.7,z1-.22,TRIM)
        for x in (a+.3,b-.3): bx(f,x-.035,x+.035,.11,.14,z1-.08,z1+.2,IRON,'metal')
    bx(f,x0-.9,x1+.9,.06,.13,z1+.17,z1+.25,IRON,'metal',skip='')
    bx(f,x0-.95,x1+.95,0,.2,z1+.3,z1+.36,TRIM,skip='')
    bx(f,mid-.2,mid-.14,.115,.16,z0+.95,z0+1.35,IRON,'metal'); bx(f,mid+.14,mid+.2,.115,.16,z0+.95,z0+1.35,IRON,'metal')
    g=o.get('ground',z0-.1)
    bx(f,x0-.2,x1+.2,0,.6,min(g,z0)-.55,z0+.03,CONC,'concrete',skip='b')

def W(x,z0,w,h,kind=window,**k): return dict(x0=x-w/2,x1=x+w/2,z0=z0,z1=z0+h,kind=kind,**k)

def wall(m,a,b,lod,ops=(),zb=-1.5,tone=OLD,top=None,corners=(True,True),footing=None,extra=None):
    """Wall from a to b, walked counter-clockwise. The head follows the roof unless top(x,y) is given."""
    L=math.dist(a,b); f=Mesh(); ux,uy=(b[0]-a[0])/L,(b[1]-a[1])/L
    T=lambda s:(top or (lambda x,y:roof_z(x,y)-.11))(a[0]+ux*s,a[1]+uy*s)
    n=int(L/.04)+1; S=[L*i/n for i in range(n+1)]; V=[T(s) for s in S]
    br={0,L}
    for i in range(1,n):
        if abs(V[i-1]+V[i+1]-2*V[i])>.004 and S[i]-max(br)>.07 and L-S[i]>.07: br.add(S[i])
    cuts=sorted(br|{o[k] for o in ops for k in('x0','x1')})
    for o in ops: assert o['z1']+.12<min(T(o['x0']),T((o['x0']+o['x1'])/2),T(o['x1'])), (a,b,o)
    for s,t in zip(cuts,cuts[1:]):
        if t-s<.003: continue
        z=zb
        for o in sorted((o for o in ops if o['x0']<s+.001 and o['x1']>t-.001),key=lambda o:o['z0']):
            q(f,s,t,z,o['z0'],0,tone,'board_batten'); z=max(z,o['z1'])
        f.poly([(s,0,z),(t,0,z),(t,0,T(t)),(s,0,T(s))],'board_batten',tone)
    for o in ops: o['kind'](f,o,lod)
    if not lod:
        if footing is not None:
            x=0
            for o in sorted((o for o in ops if o['z0']-.1<footing),key=lambda o:o['x0'])+[dict(x0=L+.2,x1=L)]:
                if o['x0']-.2>x+.01: bx(f,x,o['x0']-.2,0,.05,zb,footing,STONE,'stone',skip='b')
                x=max(x,o['x1']+.2)
        for x,on in ((0,corners[0]),(L-.15,corners[1])):
            if on: f.poly([(x,-.035,zb),(x+.15,-.035,zb),(x+.15,-.035,T(x+.15)),(x,-.035,T(x))],'paint',TRIM)
        if extra: extra(f,L)
    m.add(f,at=(a[0],a[1],0),yaw=math.atan2(uy,ux))

def lamp(f,x,z):
    bx(f,x-.06,x+.06,0,.04,z,z+.2,IRON,'metal'); f.tube((x,-.04,z+.16),(x,-.28,z+.28),.018,n=5,slot='metal',color=IRON)
    f.tube((x,-.28,z+.28),(x,-.28,z+.15),.04,.17,n=10,slot='metal',color=IRON,caps=False)
    bx(f,x-.05,x+.05,.23,.33,z+.11,z+.19,'#e8d9b0','lit_glass',skip='')
def spout(f,x,z1,z0):
    f.tube((x,-.1,z0+.15),(x,-.1,z1),.045,n=6,slot='metal',color=ALU,caps=False)
    f.tube((x,-.1,z0+.15),(x,-.34,z0+.05),.045,n=6,slot='metal',color=ALU,caps=False)
def meter(f,x,z,g):
    bx(f,x-.15,x+.15,0,.14,z,z+.42,'#8b9092','metal')
    f.tube((x,-.14,z+.27),(x,-.2,z+.27),.095,n=10,slot='glass',color='#9fb0b8')
    f.tube((x,-.07,g),(x,-.07,z),.03,n=5,slot='metal',color=ALU,caps=False)
def vent(f,x,z,w=.6,h=.5):
    bx(f,x-w/2-.07,x+w/2+.07,0,.05,z-.07,z+h+.07,TRIM); q(f,x-w/2,x+w/2,z,z+h,.056,LOUV)
    for i in range(4): bx(f,x-w/2,x+w/2,.056,.085,z+.06+i*h/4.3,z+.09+i*h/4.3,TRIM,skip='bd')

# ---------------------------------------------------------------- silo, cupola, lean-to
def silo(m,lod):
    c=(-9.32,-3.92); R=2.32; n=10 if lod else 24
    m.lathe([(R,-1.45),(R,8.55)],n=n,center=c,slot='concrete',color=SILO,smooth=True)
    m.lathe([(R+.1,8.5),(R+.08,8.72),(R*.93,9.45),(R*.68,10.05),(R*.36,10.38),(0,10.52)],n=n,center=c,slot='metal_panel',color=DOME)
    if lod: return
    for z in (.2,1.2,2.2,3.2,4.3,5.5,6.8,8.1):
        m.lathe([(R+.005,z-.03),(R+.035,z),(R+.005,z+.03)],n=n,center=c,slot='metal',color='#6e6a62',smooth=False)
    # filling chute with its little doors on the south-west
    a=math.radians(215); ux,uy=math.cos(a),math.sin(a); f=Mesh()
    bx(f,-.34,.34,-.08,.42,-1.3,8.5,'#a19d92','metal_panel')
    for z in range(8): q(f,-.24,.24,-.6+z*1.1,.1+z*1.1,.425,'#6b675e')
    m.add(f,at=(c[0]+ux*(R-.02),c[1]+uy*(R-.02),0),yaw=a+math.pi/2)
    m.lathe([(.22,10.45),(.22,10.62),(0,10.74)],n=8,center=c,slot='metal',color=ALU)

def cupola(m,lod):
    cx,cy=0,4.86; hx,hy=1.25,1.12; z0,head=8.7,11.88
    pts=[(cx-hx,cy-hy),(cx+hx,cy-hy),(cx+hx,cy+hy),(cx-hx,cy+hy)]
    for a,c in zip(pts,pts[1:]+pts[:1]):
        f=Mesh(); L=math.dist(a,c); q(f,0,L,z0,head,0,OLD2,'board_batten')
        x0,x1=.42,L-.42; q(f,x0,x1,10.5,11.5,.008,LOUV)
        if not lod:
            for i in range(6): z=10.55+i*.155; f.poly([(x0,-.012,z+.11),(x0,-.075,z),(x1,-.075,z),(x1,-.012,z+.11)],'paint','#8d877c')
            for x in (x0-.09,x1): bx(f,x,x+.09,0,.09,10.42,11.58,TRIM)
            bx(f,x0-.11,x1+.11,0,.095,11.5,11.62,TRIM,skip=''); bx(f,x0-.11,x1+.11,0,.12,10.38,10.5,TRIM,skip='')
            for x in (0,L-.13): bx(f,x,x+.13,0,.03,z0,head,TRIM)
        m.add(f,at=(a[0],a[1],0),yaw=math.atan2(c[1]-a[1],c[0]-a[0]))
    e=[(-1.58,3.43),(1.56,3.43),(1.56,6.29),(-1.58,6.29)]
    for i in range(4):
        a,d=e[i],e[(i+1)%4]
        m.poly([(*a,head),(*d,head),(cx,cy,13.02)],'roof_seam',METAL_ROOF)
        m.poly([(*a,head-.12),(*d,head-.12),(*d,head),(*a,head)],'paint',TRIM)
    m.poly([(*p,head-.12) for p in e[::-1]],'paint',TRIM)
    if not lod:
        m.tube((cx,cy,12.95),(cx,cy,13.75),.025,n=6,slot='metal',color=IRON)
        m.tube((cx-.38,cy,13.5),(cx+.38,cy,13.5),.018,n=5,slot='metal',color=IRON)
        v=[(cx+.2,cy,13.5),(cx+.48,cy,13.39),(cx+.48,cy,13.61)]
        m.poly(v,'metal',IRON); m.poly(v[::-1],'metal',IRON)

def lean(m,lod):
    z=lambda x,y=0:3.48+.197*x
    head=lambda x,y:z(x)-.1
    stables=[W(s,-.98,1.25,2.08,stable) for s in (2.0,4.9,7.8,10.7)]   # s measured from the north end
    wall(m,(-9.8,11.85),(-9.8,-1.35),lod,stables,-1.35,OLD2,head,footing=-.95,
         extra=lambda f,L:(spout(f,.25,1.4,-1.0),spout(f,L-.25,1.4,-1.0)))
    wall(m,(-9.8,-1.35),(-6.3,-1.35),lod,[W(1.7,-.9,1.0,1.95,stable)],-1.25,OLD2,head,corners=(True,False),footing=-.8)
    wall(m,(-6.3,11.85),(-9.8,11.85),lod,[W(1.7,.0,.9,.8)],-1.05,OLD2,head,corners=(False,True),footing=-.45)
    top=[(x,y,z(x)) for x,y in ((-10.08,-1.6),(-6.3,-1.6),(-6.3,12.1),(-10.08,12.1))]; low=[(x,y,h-.12) for x,y,h in top]
    m.poly(top,'roof_seam','#9a9e9d'); m.poly(low[::-1],'paint',TRIM)
    for i in (0,2,3): j=(i+1)%4; m.poly([low[i],low[j],top[j],top[i]],'paint',TRIM)

def cheeks(m,lod):
    """Where the cross wing's eaves stand higher than the lower roof running into it: the wall between the two."""
    mid=lambda y:9.70-.657*abs(y-4.63)-.11
    for y,low,xs in ((-1.6,lambda x:10.01-abs(x+.32),(-6.45,6.2)),(11.15,lambda x:7.17-.572*abs(x+.13),(-6.2,6.05))):
        for side,x in zip((-1,1),xs):
            z=mid(y); x0=x
            while low(x0-side*.02)<z: x0-=side*.02
            pts=[(x,y,low(x)-.15),(x,y,z),(x0,y,low(x0)-.02)]
            # outside faces south at the south junction, north at the north one
            if (side>0)!=(y<0): pts=pts[::-1]
            m.poly(pts,'board_batten',OLD)

def south(x,y): return max(10.01-abs(x+.32),10.01-abs(y+11.46))-.11

def build(b,lod,m,pieces):
    roofs(m,lod); silo(m,lod); cupola(m,lod); lean(m,lod); cheeks(m,lod)
    # ------------------------------------------------ south wing (the Blue Barn), eaves 3.5 to 3.9
    # south gable end, 12.7 m, ground -1.35 at the west to -.45 at the east
    ops=[W(2.0,.2,.95,1.15),W(4.3,.2,.95,1.15),W(8.2,-.55,2.5,2.75,slider,ground=-1.0),
         W(11.3,.35,.8,1.1),
         W(3.9,3.9,.9,1.2),W(6.18,3.9,.9,1.2),W(8.46,3.9,.9,1.2),
         W(6.18,6.4,1.0,1.25),W(6.18,8.3,.55,.55)]
    wall(m,(-6.5,-20.1),(6.2,-20.1),lod,ops,-1.5,BLUE,footing=-.75,extra=lambda f,L:(lamp(f,6.35,1.7),lamp(f,10.1,1.9)))
    # east side, the front: big doors under the cross gable
    # s = y + 20.1; the cross gable's ridge is at s = 8.64
    ops=[W(1.3,.95,.95,1.3),W(3.5,.95,.95,1.3),
         W(8.64,-.22,3.1,3.0,slider,ground=-.35),
         W(5.6,-.2,1.0,2.1,person,ground=-.35,col=BDOOR),W(11.9,.95,1.1,1.3),W(14.0,.95,1.1,1.3),W(16.9,.95,.95,1.3),
         W(6.2,4.45,.9,1.25),W(8.0,4.45,.9,1.25),W(9.28,4.45,.9,1.25),W(11.08,4.45,.9,1.25),
         W(8.64,7.05,.9,1.1)]
    wall(m,(6.2,-20.1),(6.2,-1.6),lod,ops,-1.0,BLUE,south,corners=(True,False),footing=.0,
         extra=lambda f,L:(spout(f,.3,3.4,-.35),spout(f,L-.3,3.4,-.1),lamp(f,6.55,2.2),lamp(f,11.0,2.55)))
    # west side, a full storey down to the lower ground (ground -.9 to -1.4); silo stands before the north end
    ops=[W(x,-.55,.95,1.0) for x in (2.3,4.4,13.0)]
    ops+=[W(x,1.55,.95,1.25) for x in (2.3,4.4,6.9,10.8,13.0)]
    ops+=[W(8.85,-1.12,1.05,2.1,person,ground=-1.3,col=BDOOR)]     # s from the north end y=-1.6; cross ridge at 9.86
    ops+=[W(x,4.45,.9,1.25) for x in (8.0,9.25,10.5,11.75)]
    ops+=[W(9.86,7.0,.9,1.1)]
    wall(m,(-6.5,-1.35),(-6.5,-20.1),lod,ops,-1.5,BLUE,south,corners=(False,True),footing=-.8,
         extra=lambda f,L:(spout(f,L-.3,3.7,-1.35),meter(f,7.4,.3,-1.2),lamp(f,9.8,.7)))
    # ------------------------------------------------ cross wing of the old barn, eaves about 5.5
    wall(m,(6.2,-1.6),(9.9,-1.6),lod,[W(1.85,.95,.95,1.25),W(1.85,3.4,.95,1.2)],-.6,OLD,footing=.35,
         corners=(False,True),extra=lambda f,L:spout(f,L-.35,5.5,.0))
    # east gable end, 12.75 m: the old barn's door, ground +.2 (south) to +.9 (north)
    ops=[W(1.7,1.15,.95,1.15),W(3.7,1.15,.95,1.15),W(6.23,.62,2.6,2.75,slider,col=ODOOR,ground=.55),
         W(8.9,.88,1.0,2.1,person,ground=.75),W(11.0,1.7,.95,.9)]
    ops+=[W(x,3.9,.9,1.15) for x in (1.7,3.9,6.23,8.56,10.9)]
    ops+=[W(5.55,6.3,.85,1.05),W(6.91,6.3,.85,1.05)]
    wall(m,(9.9,-1.6),(9.9,11.15),lod,ops,-.55,OLD,footing=1.05,
         extra=lambda f,L:(lamp(f,8.0,2.9),lamp(f,4.45,2.5),vent(f,6.23,8.0,.6,.45),spout(f,L-.3,5.3,.8)))
    # farm name over the old barn's door, facing the yard and the street
    f=Mesh(); signband(f,'BRAMBLE HILL FARM',6.23-2.4,6.23+2.4,0,5.42,6.0,color='#2f2b27',band=TRIM,lod=lod,margin=.18)
    m.add(f,at=(9.9,-1.6,0),yaw=math.pi/2)
    wall(m,(9.9,11.15),(6.05,11.15),lod,[W(1.9,1.6,.95,1.0),W(1.9,3.5,.95,1.1)],-.2,OLD,corners=(True,False),footing=1.0)
    # west side of the cross wing, above the lean-to
    wall(m,(-6.3,11.15),(-6.3,-1.6),lod,[W(x,3.0,.9,1.0) for x in (2.0,4.6,8.0,10.6)]+[W(6.52,6.0,1.0,1.2)],
         1.95,OLD,corners=(True,True))
    # ------------------------------------------------ north block, eaves 3.65
    wall(m,(6.05,11.15),(6.05,18.2),lod,[W(1.6,1.6,.95,1.15),W(4.0,.75,1.0,2.1,person,ground=.65),W(5.9,1.6,.8,1.0)],-.2,OLD,
         corners=(False,True),footing=1.0,extra=lambda f,L:(lamp(f,3.1,2.4),spout(f,L-.3,3.5,.7)))
    ops=[W(2.0,.95,.95,1.1),W(6.1,.3,2.4,2.5,slider,col=ODOOR,ground=.2),W(10.3,.95,.95,1.1),W(6.1,4.3,.95,1.15),W(2.9,3.3,.65,.65),W(9.3,3.3,.65,.65)]
    wall(m,(6.05,18.2),(-6.2,18.2),lod,ops,-.6,OLD,footing=.6,extra=lambda f,L:(lamp(f,4.3,2.1),vent(f,6.1,5.85,.55,.4)))
    wall(m,(-6.2,18.2),(-6.2,11.85),lod,[W(1.6,.6,.95,1.1),W(4.5,.6,.95,1.1)],-1.0,OLD,corners=(True,False),footing=-.05,
         extra=lambda f,L:spout(f,.3,3.55,-.2))
    wall(m,(-6.2,11.85),(-6.2,11.15),lod,[],1.9,OLD,corners=(False,False))
