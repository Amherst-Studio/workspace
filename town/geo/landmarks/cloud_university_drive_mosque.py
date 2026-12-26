"""The Hampshire Mosque building on Russell Street (Route 9), Hadley (ma-114476_901970), 1968: one storey of red
brick under two dark shingle gable roofs with pale yellow gables, two shop fronts toward the road, the mosque in
the south part with its door and tall windows to the west, and a low flat-roofed corner with units at the south-west.

MEASURED  Laser scan: long roof slopes 0.332 / 0.329, ridge 6.55; cross roof slopes 0.330 / 0.332, ridge 6.96;
          flat corner about 4.1; four level-topped boxes on the long roof (tops 5.72); three units on the flat roof;
          low roofs at the north front (3.05), south end (2.7) and south side (3.0). Outline from
          records/buildings.json, walls set 0.9 west and 0.6 south of it so that they sit under the measured roofs.
FOUND     The mosque owns the building, opened there in 2018; about half is its own, half for business tenants:
          https://hampshiremosque.org/   https://hampshiremosque.org/future-home-hampshire-mosque/
          Its door faces the gas station to the west (the site's daily services page).
          On that page a drawing of the proposed road front: two shop signs with lamps on the gable, a round vent,
          a porch with two doors between two tall window groups, plain brick to the right, a canopy to the side.
          Photograph of the west side during renovation (red brick, deep white cornice, pale yellow clapboard gable, the
          order of windows and doors, the white metal shed at the south end):
          https://www.gazettenet.com/Online-fundraiser-aims-to-get-money-so-Hadley-mosque-can-open-12912267
INFERRED  The drawing is taken as the north side (it fits the scan's roofs there) and as built. Window sizes.
MADE UP   East and south walls, porch post feet and door details, shop glazing bars, units' detail, lamps,
          meters, gutters, bike rack. The shop boards are blank: no current tenant could be confirmed.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import turned
from common_east_parts import face,q,bx,rect,reveals
from letters import sign,width

NAME='cloud_university_drive_mosque';IDS=['ma-114476_901970']
BRICK='#a25c44';YEL='#e0d5a9';TRIM='#e9e7df';ROOF='#4b4540';ROOF2='#504a44';CAP='#3f3a36';MEMB='#77756f'
GLASS='#31424b';CONC='#a5a299';SHED='#d6d7d2';ALU='#b2b6b6';IRON='#2e3032';UNIT='#a7aba8';DOORC='#e4e3dc'
FOOT=-.55
UW,UE,US=-7.5,9.7,-13.1          # walls: west of the front part, east, west of the wide part
VN,VM,VS,VF=23.05,0.0,-17.9,-24.3 # road end, the step, south wall, south end of the flat corner
UF=-3.9

def zw(u,v=0):return .332*u+6.0
def ze(u,v=0):return 7.09-.329*u
def zn(u,v):return 4.067-.330*v
def zs(u,v):return 9.882+.332*v
def zns(u,v):return min(zw(u),ze(u))
def zew(u,v):return min(zn(0,v),zs(0,v))
def zfl(u,v):return 4.09

def up(P):
    a=sum(P[i][0]*P[(i+1)%len(P)][1]-P[(i+1)%len(P)][0]*P[i][1] for i in range(len(P)))
    return P if a>0 else P[::-1]
def plane(m,fz,pts,color,lod,slot='roof_asphalt',under=TRIM):
    T=[(u,v,fz(u,v)) for u,v in up(pts)];m.poly(T,slot,color)
    if not lod:m.poly([(u,v,z-.1) for u,v,z in T][::-1],'paint',under)
def board(m,a,b,h=.22,t=.06,color=TRIM):
    """Fascia or rake board hanging under a roof edge from a to b (3D)."""
    dx,dy=b[0]-a[0],b[1]-a[1];L=math.hypot(dx,dy);nx,ny=dy/L*t,-dx/L*t
    A=[(a[0]+s*nx,a[1]+s*ny,a[2]-.004) for s in (-.5,.5)];B=[(b[0]+s*nx,b[1]+s*ny,b[2]-.004) for s in (-.5,.5)]
    d=lambda p:(p[0],p[1],p[2]-h)
    m.poly([d(A[1]),d(B[1]),B[1],A[1]],'paint',color);m.poly([d(B[0]),d(A[0]),A[0],B[0]],'paint',color)
    m.poly([d(A[0]),d(B[0]),d(B[1]),d(A[1])],'paint',color);m.poly([A[1],B[1],B[0],A[0]],'paint',color)
def edge(m,fz,a,b,**k):board(m,(a[0],a[1],fz(*a)),(b[0],b[1],fz(*b)),**k)
def gutter(m,fz,a,b):
    m.tube((a[0],a[1],fz(*a)-.085),(b[0],b[1],fz(*b)-.085),.07,n=6,slot='metal',color='#dcddd8')

# ------------------------------------------------------------ roofs
def roofs(m,lod):
    plane(m,zw,[(-8.3,.7),(-6.5,.7),(1.65,-7.5),(1.65,23.4),(-8.3,23.4)],ROOF,lod)
    plane(m,ze,[(1.65,-7.5),(9.88,.7),(10.05,.7),(10.05,23.4),(1.65,23.4)],ROOF2,lod)
    plane(m,zn,[(-13.4,-8.78),(9.95,-8.78),(9.95,.7),(9.88,.7),(1.65,-7.5),(-6.5,.7),(-13.4,.7)],ROOF2,lod)
    plane(m,zs,[(-13.4,-18.4),(9.95,-18.4),(9.95,-8.78),(-13.4,-8.78)],ROOF,lod)
    plane(m,zfl,[(-13.4,-24.7),(-3.5,-24.7),(-3.5,-17.45),(-13.4,-17.45)],MEMB,lod,'roof_membrane')
    for a,b in (((-13.4,-24.7),(-3.5,-24.7)),((-3.5,-24.7),(-3.5,-18.4)),((-13.4,-18.4),(-13.4,-24.7))):
        edge(m,zfl,a,b,h=.3,t=.1)
    if lod:return
    for u in (-13.4,9.95):                               # rakes of the cross roof
        edge(m,zs,(u,-18.4),(u,-8.78));edge(m,zn,(u,-8.78),(u,.7))
    edge(m,zw,(-8.3,23.4),(1.65,23.4));edge(m,ze,(1.65,23.4),(10.05,23.4))
    for fz,a,b in ((zw,(-8.3,.7),(-8.3,23.4)),(ze,(10.05,23.4),(10.05,.7)),(zn,(-13.4,.7),(-6.5,.7)),
                   (zs,(-3.5,-18.4),(9.95,-18.4))):
        edge(m,fz,a,b,h=.18);gutter(m,fz,a,b)
    edge(m,zs,(-13.4,-18.4),(-3.5,-18.4),h=.1)
    for a,b,z in (((1.65,-7.4),(1.65,23.4),6.55),((-13.4,-8.78),(9.95,-8.78),6.96)):
        m.tube((*a,z-.01),(*b,z-.01),.08,n=5,slot='roof_asphalt',color=CAP)
    for a,b in (((-6.5,.7),(1.65,-7.5)),((9.88,.7),(1.65,-7.5))):      # valley flashing
        m.tube((*a,zn(*a)+.0),(*b,zn(*b)+.0),.05,n=4,slot='metal',color='#5b5a58')

def boxunit(m,fz,u0,u1,v0,v1,top,lod,fan=True):
    z=min(fz(u,v) for u in (u0,u1) for v in (v0,v1))-.05
    m.box(u0,u1,v0,v1,z,top,'metal_panel',UNIT,'d')
    if lod:return
    m.box(u0-.05,u1+.05,v0-.05,v1+.05,top,top+.05,'metal','#8f9492','d')
    if fan:m.tube(((u0+u1)/2,(v0+v1)/2,top+.05),((u0+u1)/2,(v0+v1)/2,top+.09),min(u1-u0,v1-v0)*.3,n=10,slot='metal',color='#55595b')
    for i in range(4):
        a=top-.12-i*.09;m.box(u0+.15,u1-.15,v1,v1+.012,a,a+.035,'metal','#6d7275','f')

def units(m,lod):
    for v0,v1 in ((3.85,5.25),(16.5,17.75)):
        boxunit(m,zns,-4.1,-1.75,v0,v1,5.68,lod,False);boxunit(m,zns,4.85,7.2,v0,v1,5.68,lod,False)
    boxunit(m,zfl,-8.85,-7.1,-21.6,-20.4,5.0,lod);boxunit(m,zfl,-6.85,-5.1,-21.6,-20.4,5.0,lod)
    boxunit(m,zfl,-8.6,-5.4,-19.9,-18.6,4.6,lod)
    if not lod:
        for u,v in ((-1.0,-12.5),(5.5,-11.0),(4.0,12.0)):
            z=max(zew(u,v),zns(u,v) if v>0 else 0);m.tube((u,v,z-.15),(u,v,z+.45),.09,n=8,slot='metal',color=ALU)

# ------------------------------------------------------------ walls
def wall(f,L,top,brk,ops,split):
    """Brick up to split, siding above it, up to the piecewise linear profile top(x); holes for ops."""
    cuts=sorted({0,L,*[b for b in brk if 0<b<L],*[o['x0'] for o in ops],*[o['x1'] for o in ops]})
    for a,b in zip(cuts,cuts[1:]):
        if b-a<.003:continue
        ta,tb=top(a),top(b);z=FOOT;s=min(split,ta,tb)
        for o in sorted((o for o in ops if o['x0']<a+.001 and o['x1']>b-.001),key=lambda o:o['z0']):
            q(f,a,b,z,o['z0'],0,BRICK,'brick');z=o['z1']
        q(f,a,b,z,s,0,BRICK,'brick')
        if max(ta,tb)>s+.004:
            P=[(a,0,s),(b,0,s)]
            if tb>s+.002:P.append((b,0,tb))
            if ta>s+.002:P.append((a,0,ta))
            f.poly(P,'clapboard',YEL)

def cornice(f,a,b,z0,z1,lod):
    if lod:q(f,a,b,z0,z1,.04,TRIM,'paint');return
    bx(f,a,b,0,.07,z0,z1-.12,TRIM,'paint');bx(f,a,b,0,.17,z1-.12,z1,TRIM,'paint');bx(f,a,b,.07,.1,z0,z0+.06,TRIM,'paint')

def window(f,o):
    """White frame, n lights across; transom = height of the lower lights under a bar."""
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];n=o.get('n',1)
    reveals(f,o,.13,TRIM,'paint',GLASS)
    for a,b in ((x0-.09,x0+.06),(x1-.06,x1+.09)):bx(f,a,b,0,.045,z0,z1,TRIM,'paint')
    bx(f,x0-.09,x1+.09,0,.055,z1,z1+.09,TRIM,'paint');bx(f,x0-.13,x1+.13,0,.11,z0-.1,z0+.03,TRIM,'paint')
    bx(f,x0-.13,x1+.13,0,.03,z0-.17,z0-.1,'#7d4233','brick')
    for i in range(1,n):x=x0+(x1-x0)*i/n;bx(f,x-.065,x+.065,-.13,-.02,z0+.03,z1,TRIM,'paint')
    t=o.get('transom',0)
    if t:bx(f,x0+.06,x1-.06,-.12,-.04,z0+t-.05,z0+t+.05,TRIM,'paint')
    for i in range(n):
        a=x0+(x1-x0)*i/n+.09;b=x0+(x1-x0)*(i+1)/n-.09
        for c,d in ((a-.02,a+.025),(b-.025,b+.02)):bx(f,c,d,-.125,-.09,z0+.03,z1-.07,TRIM,'paint')
        bx(f,a-.02,b+.02,-.125,-.09,z1-.07,z1-.02,TRIM,'paint')

def door(f,o):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];solid=o.get('solid')
    reveals(f,o,.13,TRIM,'paint',DOORC,'paint')
    for a,b in ((x0-.1,x0+.05),(x1-.05,x1+.1)):bx(f,a,b,0,.05,z0,z1,TRIM,'paint')
    bx(f,x0-.13,x1+.13,0,.07,z1,z1+.13,TRIM,'paint');bx(f,x0,x1,-.13,.07,z0-.03,z0+.02,ALU,'metal')
    if not solid:
        q(f,x0+.14,x1-.14,z0+.28,z1-.16,-.12,GLASS,'glass')
        for a,b in ((x0+.1,x0+.14),(x1-.14,x1-.1)):bx(f,a,b,-.13,-.1,z0+.24,z1-.12,ALU,'metal')
        bx(f,x0+.14,x1-.14,-.12,-.09,z0+1.02,z0+1.08,ALU,'metal')
        bx(f,x0+.3,x1-.3,-.12,-.105,z1-.14,z1-.06,IRON,'metal')
    bx(f,x1-.16,x1-.11,-.13,-.06,z0+.9,z0+1.2,'#c9cbc8','metal')
    for z in (.25,1.0,1.8):bx(f,x0+.01,x0+.05,-.13,-.105,z0+z,z0+z+.12,ALU,'metal')

def lamp(f,x,z):
    bx(f,x-.08,x+.08,0,.05,z-.04,z+.28,IRON,'metal');bx(f,x-.13,x+.13,.05,.22,z+.18,z+.26,IRON,'metal')
    bx(f,x-.09,x+.09,.06,.19,z+.01,z+.18,'#e8ddb4','lit_glass')
def goose(f,x,z):
    f.tube((x,-.06,z),(x,-.3,z+.18),.02,n=5,slot='metal',color=IRON,caps=False)
    f.tube((x,-.3,z+.18),(x,-.45,z+.08),.02,n=5,slot='metal',color=IRON,caps=False)
    f.tube((x,-.45,z+.1),(x,-.47,z-.03),.03,.1,n=8,slot='metal',color=IRON)
def spout(f,x,z1):
    w='#dcddd8'
    f.tube((x,-.12,.2),(x,-.12,z1),.05,n=6,slot='metal',color=w,caps=False)
    f.tube((x,-.12,.2),(x,-.4,.05),.05,n=6,slot='metal',color=w,caps=False)
    for z in (.9,z1-.6):bx(f,x-.07,x+.07,0,.14,z,z+.05,w,'metal')
def vent(f,x,z,r=.36):
    ring=[(x+r*math.cos(2*math.pi*i/14),z+r*math.sin(2*math.pi*i/14)) for i in range(14)]
    f.poly([(a,-.04,b) for a,b in ring],'paint','#8c8f8d')
    for i in range(14):
        a,b=ring[i],ring[(i+1)%14]
        f.tube((a[0],-.05,a[1]),(b[0],-.05,b[1]),.05,n=5,slot='paint',color=TRIM,caps=False)
    for k in range(-2,3):
        h=math.sqrt(r*r-(k*.12)**2)-.04;bx(f,x-h,x+h,.04,.065,z+k*.12-.025,z+k*.12+.02,TRIM,'paint')
def step(f,x,ww=1.5,d=1.1):bx(f,x-ww/2,x+ww/2,0,d,FOOT,-.02,CONC,'concrete')
def meter(f,x):
    bx(f,x-.2,x+.2,0,.14,1.1,1.6,'#8b9094','metal');f.tube((x,-.1,1.6),(x,-.1,1.66),.09,n=8,slot='glass',color='#c5ced0')
    f.tube((x,-.07,.1),(x,-.07,1.1),.03,n=5,slot='metal',color=ALU,caps=False)

def W(x,ww,z0,z1,**k):return dict(rect(x,ww,z0,z1),kind='win',**k)
def D(x,ww=1.0,z0=0,h=2.15,**k):return dict(rect(x,ww,z0,z0+h),kind='door',**k)

def side(m,p0,p1,top,lod,ops=(),brk=(),extra=None,corn=(3.55,3.9),split=None,spans=None):
    """top(x) gives the wall's upper profile; corn the cornice band; spans where along x it runs."""
    t=top if callable(top) else (lambda x:top)
    def fn(f,L):
        s=corn[0] if split is None else split
        if lod:
            wall(f,L,t,brk,[],s)
            for o in ops:q(f,o['x0'],o['x1'],o['z0'],o['z1'],.03,GLASS,'glass')
        else:
            wall(f,L,t,brk,ops,s)
            for o in ops:(door if o['kind']=='door' else window)(f,o)
            gaps=sorted((o['x0']-.13,o['x1']+.13) for o in ops if o['kind']=='door');prev=0
            for a,b in gaps+[(L,L)]:
                if a>prev:bx(f,prev,a,0,.04,FOOT,.18,CONC,'concrete','bd')
                prev=max(prev,b)
        for a,b in (spans or [(0,L)]):cornice(f,a,b,*corn,lod)
        if extra:extra(f,L,lod)
    face(m,p0,p1,fn)

# ------------------------------------------------------------ the road front (north)
def north(m,lod):
    X=lambda u:UE-u;L=UE-UW
    top=lambda x:zns(UE-x,0)-.06
    groups=[W(X(7.35),3.5,.85,3.05,n=4,transom=.7),W(X(-5.2),3.5,.85,3.05,n=4,transom=.7)]
    doors=[D(X(3.9),1.05),D(X(-.3),1.05)]
    def extra(f,L,lod):
        for u in (3.75,-.45):
            x=X(u)
            bx(f,x-1.45,x+1.45,0,.07,4.05,4.72,TRIM,'paint')
            q(f,x-1.34,x+1.34,4.14,4.63,.075,'#f2f1ec','paint')
            if not lod:
                for dx in (-.95,0,.95):goose(f,x+dx,4.95)
        if lod:return
        vent(f,X(1.65),5.55)
        for x in (.2,L-.2):spout(f,x,3.1)
        for u in (4.95,-1.45):lamp(f,X(u),1.75)
        for u in (3.9,-.3):step(f,X(u),1.7,1.6)
    side(m,(UE,VN),(UW,VN),top,lod,groups+doors,[X(1.65)],extra,(3.15,3.5))
    # porch between the window groups: flat white roof on posts
    u0,u1,v1=-3.25,5.3,VN+1.75
    m.box(u0,u1,VN,v1,2.72,3.02,'paint',TRIM,'f')
    m.box(u0-.06,u1+.06,VN,v1+.06,3.02,3.09,'roof_membrane',MEMB,'d')
    m.box(u0,u1,VN,v1,FOOT,.035,'concrete',CONC,'d')
    for u in (u0+.14,(u0+u1)/2-.9,(u0+u1)/2+.9,u1-.14):
        m.tube((u,v1-.16,0),(u,v1-.16,2.72),.075,n=10 if not lod else 5,slot='paint',color=TRIM,caps=False)
        if not lod:
            m.box(u-.12,u+.12,v1-.28,v1-.04,0,.14,'paint',TRIM,'d');m.box(u-.11,u+.11,v1-.27,v1-.05,2.6,2.72,'paint',TRIM,'u')
    if not lod:
        for u in (-1.8,1.0,3.9):m.box(u-.2,u+.2,VN+.65,VN+1.05,2.68,2.72,'lit_glass','#e8ddb4','u')
        for i in range(4):                               # bike hoops by the east windows
            u=6.1+i*.7
            for v in (VN+1.0,VN+1.55):m.tube((u,v,0),(u,v,.75),.03,n=6,slot='metal',color=IRON,caps=False)
            m.tube((u,VN+1.0,.75),(u,VN+1.55,.75),.03,n=6,slot='metal',color=IRON)

# ------------------------------------------------------------ the west side: the mosque
def west(m,lod):
    X=lambda v:-v
    def top(x):return zew(0,-x)-.06
    ops=[D(X(-16.9),1.05),W(X(-14.3),.65,1.55,2.75),W(X(-12.6),.65,1.55,2.75),
         W(X(-9.3),2.75,.75,3.3,n=3,transom=.75),W(X(-5.7),2.75,.75,3.3,n=3,transom=.75),
         D(X(-2.6),1.1),W(X(-.95),.8,.75,3.3,transom=.75)]
    def extra(f,L,lod):
        c=X(-8.78)
        bx(f,c-2.35,c+2.35,0,.08,4.22,5.02,TRIM,'paint');q(f,c-2.25,c+2.25,4.31,4.93,.084,'#27553f','paint')
        t='HAMPSHIRE MOSQUE'
        sign(f,t,c,-.09,4.47,min(.34,4.2/width(t,1)),0,.012,'paint','#f3f1e8',lod=lod)
        if lod:return
        for dx in (-1.6,0,1.6):goose(f,c+dx,5.2)
        vent(f,c,5.95,.34)
        for x in (X(-15.4),X(-11.0),X(-3.8)):lamp(f,x,2.0)
        spout(f,X(-17.75),3.5)
        step(f,X(-16.9));step(f,X(-2.6),1.9,1.5)
        spout(f,.18,3.5)
        # canopy at the mosque's door
        a,b=X(-1.6),X(-3.65)
        bx(f,a,b,0,1.25,2.52,2.72,TRIM,'paint','b');bx(f,a-.04,b+.04,0,1.29,2.72,2.78,CAP,'metal','b')
        for x in (a+.15,b-.15):f.tube((x,-.02,3.25),(x,-1.1,2.76),.022,n=5,slot='metal',color=IRON,caps=False)
    side(m,(US,VM),(US,VS),top,lod,ops,[X(-8.78)],extra,(3.55,3.9))
    # the flat corner: the big window
    side(m,(US,VS),(US,VF),4.05,lod,[W(VS+21.2,1.75,.85,3.3)],corn=(3.75,4.08),
         extra=None if lod else lambda f,L,l:(spout(f,L-.2,3.75),lamp(f,.9,2.0)))

def shed(m,lod):
    """White ribbed metal lean-to at the south end."""
    u0,u1,v0,v1=US+.25,-4.6,VF-1.65,VF
    m.box(u0,u1,v0,v1,FOOT,2.62,'metal_panel',SHED,'bu')
    m.box(u0-.1,u1+.1,v0-.12,v1,2.62,2.74,'metal','#cfd0ca','')
    if lod:return
    def wfn(f,L):
        o=D(L/2+.1,.95,0,2.1,solid=True);o['x0'],o['x1']=L/2-.45,L/2+.5
        for a,b in ((o['x0']-.07,o['x0']),(o['x1'],o['x1']+.07)):bx(f,a,b,0,.04,0,2.1,TRIM,'paint')
        bx(f,o['x0']-.07,o['x1']+.07,0,.04,2.1,2.17,TRIM,'paint')
        q(f,o['x0'],o['x1'],.02,2.1,.012,DOORC,'paint');q(f,o['x0'],o['x1'],.02,.4,.018,ALU,'metal')
        bx(f,o['x1']-.16,o['x1']-.1,.012,.08,.95,1.12,'#c9cbc8','metal')
        q(f,L/2-.14,L/2+.2,1.45,1.6,.02,'#8d3327','paint');step(f,L/2,1.3,.8)
        for x in (.08,L-.08):bx(f,x-.05,x+.05,0,.03,0,2.62,TRIM,'metal')
    face(m,(u0-.001,v1),(u0-.001,v0),wfn)
    def sfn(f,L):
        x=.35
        while x<L-.2:bx(f,x,x+.05,0,.025,.05,2.6,'#c3c5c0','metal');x+=.45
    face(m,(u0,v0-.001),(u1,v0-.001),sfn)

def walls(m,lod):
    north(m,lod);west(m,lod);shed(m,lod)
    # west wall of the front part, under the long eave
    side(m,(UW,VN),(UW,VM),zw(UW)-.06,lod,[W(x,1.6,.9,2.85,n=2,transom=.65) for x in (3.2,8.4,17.0)]+[D(12.8,1.0,glazed=True)],
         extra=None if lod else lambda f,L,l:(step(f,12.8),lamp(f,13.9,1.8),spout(f,L-.25,3.1)),corn=(3.12,3.45))
    # plain brick right of the road front
    side(m,(UW,VM),(US,VM),zn(0,0)-.05,lod,[],extra=None if lod else lambda f,L,l:(lamp(f,2.6,2.1),))
    # flat corner: south and east
    side(m,(US,VF),(UF,VF),4.05,lod,[],corn=(3.75,4.08))
    side(m,(UF,VF),(UF,VS),4.05,lod,[W(3.0,1.0,1.4,2.6)],corn=(3.75,4.08),
         extra=None if lod else lambda f,L,l:(meter(f,1.0),meter(f,1.55),spout(f,.2,3.75)))
    # south side with the low canopy over the back door
    X=lambda u:u-UF
    def sx(f,L,lod):
        if lod:return
        step(f,X(.3));lamp(f,X(1.35),1.9)
        for x in (X(5.0),X(5.45)):f.box(x,x+.3,-.16,0,.8,1.3,'metal_panel','#8d9294','b')
    side(m,(UF,VS),(UE,VS),zs(0,VS)-.05,lod,[W(X(-1.9),1.4,1.0,2.6,n=2),D(X(.3),1.0,solid=True),W(X(7.0),1.4,1.0,2.6,n=2)],extra=sx,corn=(3.48,3.82))
    m.box(-3.0,3.6,VS-1.9,VS,2.86,3.02,'metal','#cfd0ca','b')
    if not lod:
        for u in (-2.85,3.45):m.tube((u,VS-1.75,0),(u,VS-1.75,2.86),.05,n=8,slot='paint',color=TRIM,caps=False)
        m.box(-3.0,3.6,VS-1.9,VS,FOOT,-.03,'concrete',CONC,'d')
    # east side: the cross gable and the front part
    Y=lambda v:v-VS
    def et(x):
        v=VS+x
        return zew(0,v)-.06 if v<.7 else ze(UE)-.06
    def ex(f,L,lod):
        if lod:return
        vent(f,Y(-8.78),5.55)
        for v in (-17.7,.2,11.6):spout(f,Y(v),3.4)
        for x in (Y(-10.2),Y(-9.7)):meter(f,x)
        step(f,Y(-2.0));step(f,Y(14.6));lamp(f,Y(-1.0),1.9);lamp(f,Y(13.6),1.9)
    ops=[W(Y(v),1.3,1.0,2.9,n=2,transom=.6) for v in (-14.8,-6.2)]+[D(Y(-2.0),1.0,solid=True),D(Y(14.6),1.0,solid=True)]+[W(Y(v),1.7,1.0,2.85,n=2,transom=.6) for v in (4.5,8.8,19.3)]
    brk=[Y(-8.78),Y(.7),Y(.701)]
    side(m,(UE,VS),(UE,VN),et,lod,ops,brk,ex,(3.5,3.83),spans=[(0,Y(.3))])
    def fr(f,L):cornice(f,0,L,3.45,3.8,lod)
    face(m,(UE+.002,VM+.3),(UE+.002,VN),fr)

def draw(m,b,lod,pieces):
    roofs(m,lod);units(m,lod);walls(m,lod)
draw.angle=-2.9
build=turned(draw)
