"""A house of 1968 (toa-15264): a tall gabled block like a barn at the east with a small south wing, two lower gabled parts to the west with
a cross gable over the north door, and decks on the south. A private home: outside only, and no photograph of it was used.

Building frame: u east, v north, square with the record outline; z above the ground of the scan.

MEASURED (laser scan of 2015): every roof plane (ridge lines, heights and pitches), the plan (record outline), the height of the high deck.
FOUND (aerials of 2013 to 2025, see out/research/toa-15264.md): grey brown shingled roofs, a small dark square on the tall roof's west slope,
pale edges along the walls, the decks' places (record).
MADE UP: all walls: vertical boards and their colour, every window and door, trim, steps, rails, lamps, the low chimney's form, service boxes.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import Mesh,face,q,bx,shade,turned

NAME,IDS='cloud_south_amherst_modern_house',['toa-15264']
SEAT={'toa-15264':0.0}

SIDING='#b9b2a2';TRIM='#dedbd2';ROOF='#706960';GLASS='#2a353d';DOOR='#6b4a3a';DECK='#8d7a66';BASE='#86827a';IRON='#303334';METAL='#a9acaa';BRICK='#8a5040'
FOOT=-.9;TH=.16

# ------------------------------------------------------------ roofs
def slab(m,P,lod,th=TH):
    """A roof plane: corners (u,v,z) counter clockwise seen from above; top, underside and white edges."""
    m.poly(P,'roof_asphalt',ROOF)
    m.poly([(a,b,c-th) for a,b,c in P][::-1],'paint',TRIM)
    for a,b in zip(P,P[1:]+P[:1]):m.poly([(a[0],a[1],a[2]-th),(b[0],b[1],b[2]-th),b,a],'paint',TRIM)

def ridge_u(m,u0,u1,vc,zr,s,va,vb,lod):
    """Gable roof with its ridge east-west at v=vc; eaves at v=va and vb."""
    za,zb=zr-s*(vc-va),zr-s*(vb-vc)
    slab(m,[(u0,va,za),(u1,va,za),(u1,vc,zr),(u0,vc,zr)],lod);slab(m,[(u0,vc,zr),(u1,vc,zr),(u1,vb,zb),(u0,vb,zb)],lod)

def ridge_v(m,v0,v1,uc,zr,sa,sb,ua,ub,lod):
    za,zb=zr-sa*(uc-ua),zr-sb*(ub-uc)
    slab(m,[(ua,v0,za),(uc,v0,zr),(uc,v1,zr),(ua,v1,za)],lod);slab(m,[(uc,v0,zr),(ub,v0,zb),(ub,v1,zb),(uc,v1,zr)],lod)

def main_z(u):return 10.4-.59*(3.8-u) if u<3.8 else 10.4-.58*(u-3.8) if u<11.3 else 6.05-.34*(u-11.3)
def wing_z(u):return 6.05-.34*abs(u-11.3)
def mid_z(v):return 5.68-.5*abs(v-1.7)
def west_z(v):return 3.98-.31*abs(v-1.7)
def gab_z(u):return 4.0-.63*abs(u+10.05)

def roofs(m,lod):
    ridge_u(m,-19.34,-9.35,1.7,3.98,.31,-2.42,5.86,lod)
    ridge_u(m,-9.6,-.22,1.7,5.68,.5,-2.5,5.73,lod)
    slab(m,[(-8.53,-4.38,mid_z(-2.5)-.38),(-.22,-4.38,mid_z(-2.5)-.38),(-.22,-2.5,mid_z(-2.5)-.005),(-8.53,-2.5,mid_z(-2.5)-.005)],lod)
    ridge_v(m,1.7,7.96,-10.05,4.0,.63,.63,-11.75,-8.3,lod)
    # the tall block: one plane west, two east
    for a,b in ((-.45,3.8),(3.8,11.3),(11.3,15.45)):slab(m,[(a,-5.6,main_z(a)),(b,-5.6,main_z(b)),(b,5.6,main_z(b)),(a,5.6,main_z(a))],lod)
    ridge_v(m,-9.69,-5.6,11.3,6.05,.34,.34,7.23,15.45,lod)
    if not lod:
        for u0,u1,v,z in ((-19.3,-9.4,1.7,3.98),(-9.55,-.3,1.7,5.68)):m.tube((u0,v,z),(u1,v,z),.07,.07,5,'roof_asphalt',shade(ROOF,.8))
        m.tube((3.8,-5.55,10.4),(3.8,5.55,10.4),.08,.08,5,'roof_asphalt',shade(ROOF,.8))

# ------------------------------------------------------------ walls
def W(x,w,z0,z1,kind='window',**k):return dict(x0=x-w/2,x1=x+w/2,z0=z0,z1=z1,kind=kind,**k)

def wall(f,L,zt,ops,lod,breaks=()):
    cuts={0,L,*[b for b in breaks if 0<b<L]}
    if not lod:
        for o in ops:cuts|={o['x0'],o['x1']}
    cuts=sorted(cuts)
    for a,b in zip(cuts,cuts[1:]):
        if b-a<.002:continue
        z=FOOT
        if not lod:
            for o in sorted((o for o in ops if o['x0']<a+.001 and o['x1']>b-.001),key=lambda o:o['z0']):
                if o['z0']>z:f.poly([(a,0,z),(b,0,z),(b,0,o['z0']),(a,0,o['z0'])],'board_batten',SIDING)
                z=o['z1']
        f.poly([(a,0,z),(b,0,z),(b,0,zt(b)),(a,0,zt(a))],'board_batten',SIDING)
    for o in ops:
        if lod:q(f,o['x0'],o['x1'],o['z0'],o['z1'],.03,DOOR if o['kind']=='door' else GLASS,'paint' if o['kind']=='door' else 'glass')
        else:opening(f,o)
    if not lod:                                        # a low concrete base, stopped at the doors
        a=0
        for x0,x1 in sorted((o['x0']-.1,o['x1']+.1) for o in ops if o['z0']<.3)+[(L,L)]:
            if min(x0,L-.04)-max(a,.04)>.05:bx(f,max(a,.04),min(x0,L-.04),0,.025,FOOT,.22,BASE,'concrete')
            a=max(a,x1)

def opening(f,o):
    x0,x1,z0,z1,kind=o['x0'],o['x1'],o['z0'],o['z1'],o['kind'];dp=.07
    f.poly([(x0,dp,z1),(x1,dp,z1),(x1,0,z1),(x0,0,z1)],'paint',TRIM);f.poly([(x0,0,z0),(x1,0,z0),(x1,dp,z0),(x0,dp,z0)],'paint',TRIM)
    f.poly([(x0,dp,z0),(x0,dp,z1),(x0,0,z1),(x0,0,z0)],'paint',TRIM);f.poly([(x1,0,z0),(x1,0,z1),(x1,dp,z1),(x1,dp,z0)],'paint',TRIM)
    f.poly([(x0,dp,z0),(x1,dp,z0),(x1,dp,z1),(x0,dp,z1)],'paint' if kind=='door' else 'glass',DOOR if kind=='door' else GLASS)
    bx(f,x0-.1,x0,0,.035,z0,z1,TRIM,'paint');bx(f,x1,x1+.1,0,.035,z0,z1,TRIM,'paint');bx(f,x0-.1,x1+.1,0,.045,z1,z1+.11,TRIM,'paint')
    def bar(a,b,s,t,d=.03):bx(f,a,b,-dp+.004,-dp+d,s,t,TRIM,'paint')
    if kind=='door':
        for s,t in ((.25,.95),(1.12,1.95)):bx(f,x0+.14,x1-.14,-dp+.004,-dp+.02,z0+s,z0+t,shade(DOOR,1.12),'paint')
        bx(f,x1-.15,x1-.11,-dp+.022,-dp+.09,z0+.98,z0+1.18,METAL,'metal')
        return
    bx(f,x0-.1,x1+.1,0,.07,z0-.08,z0,TRIM,'paint')
    bar(x0,x0+.06,z0,z1,.045);bar(x1-.06,x1,z0,z1,.045);bar(x0+.06,x1-.06,z0,z0+.07,.045);bar(x0+.06,x1-.06,z1-.06,z1,.045)
    n=o.get('lights',2)
    for i in range(1,n):x=x0+(x1-x0)*i/n;bar(x-.03,x+.03,z0+.07,z1-.06)
    if kind=='slider':
        x=(x0+x1)/2;bx(f,x+.07,x+.1,-dp+.05,-dp+.11,z0+.9,z0+1.15,IRON,'metal')

def lamp(f,x,z):bx(f,x-.07,x+.07,0,.12,z-.12,z+.12,IRON,'metal')

def walls(m,lod):
    U=TH
    # west wing
    w0,w1,a,b=-19.08,-9.4,-2.2,5.62
    face(m,(w0,a),(w1,a),lambda f,L:wall(f,L,lambda x:west_z(a)-U,[W(2.2,1.6,.85,2.05),W(6.4,1.6,.85,2.05)],lod))
    face(m,(w1,b),(w0,b),lambda f,L:wall(f,L,lambda x:west_z(b)-U,[W(3.6,1.2,1.0,2.0),W(7.0,1.2,1.0,2.0)],lod))
    face(m,(w0,b),(w0,a),lambda f,L:wall(f,L,lambda x:west_z(b-x)-U,[W(L/2-1.7,1.2,.95,2.05),W(L/2+1.7,1.2,.95,2.05)],lod,(b-1.7,)))
    # the cross gable bay with the north door
    def north(f,L):
        ops=[W(L/2-.45,1.05,.18,2.3,'door'),W(L/2+.75,.6,.95,2.1,lights=1)]
        wall(f,L,lambda x:gab_z(-8.55-x)-U,ops,lod,(1.5,))
        if not lod:
            lamp(f,L/2+.28,1.9);bx(f,L/2-1.25,L/2+.35,.03,.7,FOOT,.16,BASE,'concrete')
    face(m,(-8.55,7.72),(-11.55,7.72),north)
    face(m,(-11.55,7.72),(-11.55,5.6),lambda f,L:wall(f,L,lambda x:gab_z(-11.55)-U,[],lod))
    face(m,(-8.55,5.5),(-8.55,7.72),lambda f,L:wall(f,L,lambda x:gab_z(-8.55)-U,[W(L/2,.7,1.0,2.0,lights=1)],lod))
    # middle part and its south bay
    m0,m1,c,d=-9.4,-.22,-2.3,5.5
    g_=5.36
    face(m,(m1,d),(m0,d),lambda f,L:wall(f,L,lambda x:mid_z(d)-U,[W(2.4,1.8,1.0,2.4,lights=3),W(5.6,1.2,1.0,2.4)],lod))
    face(m,(m1,g_),(m1,d),lambda f,L:wall(f,L,lambda x:mid_z(g_+x)-U,[],lod))    # the middle part stands a little proud of the block
    face(m,(m0,d),(m0,c),lambda f,L:wall(f,L,lambda x:mid_z(d-x)-U,[W(L/2+1.5,.9,2.9,3.85)],lod,(d-1.7,)))
    face(m,(m0,c),(-8.28,c),lambda f,L:wall(f,L,lambda x:mid_z(c)-U,[],lod))
    bz=mid_z(-2.5)-.38+.2*.26-U
    face(m,(-8.28,-4.12),(m1,-4.12),lambda f,L:wall(f,L,lambda x:bz,[W(2.0,2.1,.38,2.45,'slider'),W(5.6,2.2,.95,2.35,lights=3)],lod))
    face(m,(-8.28,c),(-8.28,-4.12),lambda f,L:wall(f,L,lambda x:bz+(mid_z(-2.5)-U-bz)*(1-x/L),[],lod))
    # the tall block: gable walls north and south, side walls
    t0,t1,e,g=-.22,15.12,-5.36,5.36
    def gwall(f,L,x2u,ops,brk):wall(f,L,lambda x:main_z(x2u(x))-U-.02,ops,lod,brk)
    def tn(f,L):
        x=lambda u:t1-u
        gwall(f,L,lambda s:t1-s,[W(x(2.4),1.3,1.0,2.3),W(x(6.4),1.3,1.0,2.3),W(x(11.8),1.0,1.0,2.1),
              W(x(2.4),1.3,3.6,4.9),W(x(6.4),1.3,3.6,4.9),W(x(3.8),1.1,6.6,7.7)],(t1-11.3,t1-3.8))
    face(m,(t1,g),(t0,g),tn)
    def ts(f,L):
        x=lambda u:u-t0
        gwall(f,L,lambda s:t0+s,[W(x(2.0),2.2,.45,2.55,'slider'),W(x(5.4),1.4,.95,2.3),W(x(2.0),1.6,3.4,4.8),W(x(5.4),1.6,3.4,4.8),W(x(3.8),1.6,6.3,7.8)],(3.8-t0,11.3-t0))
    face(m,(t0,e),(7.47,e),lambda f,L:ts(f,L))
    face(m,(7.47,e),(t1,e),lambda f,L:wall(f,L,lambda x:main_z(7.47+x)-U-.02,[],lod,(11.3-7.47,)))
    face(m,(t0,g),(t0,e),lambda f,L:wall(f,L,lambda x:main_z(t0)-U-.02,[],lod))
    def te(f,L):
        x=lambda v:v-e
        wall(f,L,lambda s:main_z(t1)-U,[W(x(-2.8),1.3,.9,2.15),W(x(1.0),1.3,.9,2.15),W(x(-2.8),1.2,2.9,4.0),W(x(1.0),1.2,2.9,4.0),W(x(4.0),.9,.08,2.18,'door')],lod)
        if not lod:
            lamp(f,x(3.2),2.0);bx(f,x(4.0)-.6,x(4.0)+.6,0,.6,FOOT,.06,BASE,'concrete')
            bx(f,x(-.9),x(-.3),0,.16,1.0,1.7,'#8a8e8c','metal');f.tube((x(5.0),-.09,0),(x(5.0),-.09,main_z(t1)-TH),.04,.04,6,'metal',TRIM,caps=False)
    face(m,(t1,e),(t1,g),te)
    # the south wing
    s0,s1,h=7.47,15.12,-9.45
    def ss(f,L):
        ops=[W(2.0,1.6,.6,1.7),W(2.0,1.9,2.15,4.0,'slider'),W(5.4,1.6,2.9,4.0),W(5.4,1.4,.6,1.7)]
        wall(f,L,lambda x:wing_z(s0+x)-U,ops,lod,(11.3-s0,))
    face(m,(s0,h),(s1,h),ss)
    face(m,(s1,h),(s1,e),lambda f,L:wall(f,L,lambda x:wing_z(s1)-U,[W(L/2,1.2,2.9,4.0),W(L/2,1.2,.9,2.0)],lod))
    face(m,(s0,e),(s0,h),lambda f,L:wall(f,L,lambda x:wing_z(s0)-U,[W(L/2,1.2,2.9,4.0),W(L/2,1.2,.9,2.0)],lod))

# ------------------------------------------------------------ decks, chimney
def deck(m,u0,u1,v0,v1,z,lod):
    m.box(u0,u1,v0,v1,z-.16,z,'wood',DECK)
    if lod:return
    nu=max(2,round((u1-u0)/2.4)+1)
    if z>.6:
        for i in range(nu):
            u=u0+.08+(u1-u0-.16)*i/(nu-1)
            for v in (v0+.08,v1-.08):m.box(u-.07,u+.07,v-.07,v+.07,FOOT,z-.16,'wood',shade(DECK,.85),'du')
    else:m.box(u0+.06,u1-.06,v0+.06,v1-.06,FOOT,z-.16,'wood',shade(DECK,.7),'du')

def rail(m,p0,p1,z,lod,first=0):
    if lod:return
    (a,b),(c,d)=p0,p1;n=max(1,round(((c-a)**2+(d-b)**2)**.5/.14))
    for i in range(first,n+1):
        t=i/n;u,v=a+(c-a)*t,b+(d-b)*t;w=.045 if i%12==0 or i==n else .018
        m.box(u-w,u+w,v-w,v+w,z,z+.92,'wood',shade(DECK,1.08),'du')
    m.tube((a,b,z+.95),(c,d,z+.95),.045,.045,4,'wood',DECK)

def decks(m,lod):
    z=2.08
    deck(m,8.1,14.96,-12.0,-9.45,z,lod)
    rail(m,(8.8,-11.95),(14.9,-11.95),z,lod);rail(m,(14.9,-11.95),(14.9,-9.55),z,lod,1);rail(m,(8.15,-10.45),(8.15,-9.55),z,lod)
    n=11                                                     # stair west and down from the high deck
    for i in range(n):
        top=z-(i+1)*z/(n+1);u=8.1-(i+1)*.24
        m.box(u,u+.24,-11.95,-10.5,top-.06,top,'wood',DECK)
    if not lod:
        for v in (-11.95,-10.5):
            m.tube((8.1,v,z-.2),(8.1-n*.24,v,.0),.07,.07,4,'wood',shade(DECK,.85))
            m.tube((8.1,v,z+.92),(8.1-n*.24,v,1.05),.035,.035,4,'wood',DECK)
            for u,s in ((8.1,z),(6.8,1.02),(5.5,.12)):m.box(u-.04,u+.04,v-.04,v+.04,s-.3,s+.93,'wood',DECK,'d')
    deck(m,-1.68,7.25,-7.26,-5.36,.38,lod)
    deck(m,-12.0,-8.52,-3.9,-2.47,.35,lod)
    if not lod:m.box(1.0,3.0,-7.62,-7.26,FOOT,.18,'wood',DECK,'d')

def chimney(m,lod):
    u,v=1.9,1.8;z=main_z(u)
    m.box(u-.32,u+.32,v-.32,v+.32,z-.5,z+.55,'brick',BRICK,'du')
    m.box(u-.37,u+.37,v-.37,v+.37,z+.55,z+.65,'concrete',BASE)
    if not lod:
        m.tube((1.2,.2,main_z(1.2)-.1),(1.2,.2,main_z(1.2)+.45),.07,.07,8,'metal',METAL)
        for u,v,z in ((-5.0,.2,mid_z(.2)),(-15.0,3.2,west_z(3.2))):m.tube((u,v,z-.1),(u,v,z+.35),.06,.06,6,'metal',METAL)

def build(f,b,lod,pieces):
    roofs(f,lod);walls(f,lod);decks(f,lod);chimney(f,lod)

turned_=build
turned_.angle=0.0
build=turned(turned_)
