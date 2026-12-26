"""College Inn Apartments, the long one-storey wing (toa-9114), Belchertown Road, East Amherst: a former motel row, a long
low gable from the west that bends to the north-east, a hipped entrance porch with a raised gabled lantern near the west
end, a flat-roofed cross piece behind it and a small south gable.

MEASURED  Outline from records/buildings.json (bar turned -1.4 degrees, north-east arm 56.4 degrees). Laser scan: roof
          profile across both wings (outer eave about 2.9, ridge 4.9 to 5.05, a break to a flatter pitch about 3 m from
          the court side, court eave 3.0), porch eave 3.0 and top 4.25, lantern eaves 5.1 to 5.35 and ridge 6.45, cross
          piece deck 4.0, small south gable 4.15. The low roof just beyond the north-east tip is record toa-12016, not
          modelled here.
          MassGIS aerial picture of 2021 (looked at only): the outline fits by position; grey shingle roof with a darker
          part east of the middle; roof vents; small patios along the south-east side of the arm; white wall at the
          cross piece.
FOUND     The one-storey building of College Inn Apartments has 14 apartments; the two-storey neighbour was a
          hotel (a trade news page, link left out on purpose).
          Name and place also: a public listing page, link left out on purpose
INFERRED  Former motel row: form, the neighbour's past. Entrance front = south (Belchertown Road, parking). Doors of the
          14 units on the court side.
MADE UP   No picture from the ground was found. Wall material and colour (off-white clapboard), every door and window,
          the porch's recess and posts, the sign board and its place, lamps, gutters, meters, patio doors, the walls of
          the cross piece and of the north-east end.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common_east_parts import face,q,bx,rect,wall,reveals,steps
from letters import sign,width

NAME='cloud_college_and_southeast_college_inn';IDS=['toa-9114']
CLAP='#d3d0c5';CLAP2='#cbc8bd';TRIM='#eceae2';FOUND='#8f8c85';DOOR='#44566a';GLASS='#2c363f';ROOF='#85888a';ROOFD='#696e74'
ROOFE='#5a606a';MEMB='#8d9092';METAL='#a9adb0';IRON='#34373a';CONC='#a7a49c';BOARD='#27374a';DECK='#77746d'
FOOT=-.7

def rot(a):
    c,s=math.cos(math.radians(a)),math.sin(math.radians(a))
    return lambda u,v,z=0:(u*c-v*s,u*s+v*c,z)
B=rot(-1.4);A=rot(56.4)                       # bar frame and arm frame: u along the wing, v to the court side
BV0,AV0,W=-15.52,-19.63,11.75                 # outer eave line of each wing, width (profile distance d)
P9,P12=(13.04,-15.84),(7.1,-3.81)             # the mitre where the wings meet
UW,UE,US=-45.45,48.8,-4.0                     # west roof end, north-east roof end, step in the ridge
PROF=((0,2.90),(5.45,4.92),(8.75,3.70),(W,3.02))
def zr(d,west=False):
    P=[(a,b+(.13 if west and i==1 else 0)) for i,(a,b) in enumerate(PROF)]
    for (a,za),(b,zb) in zip(P,P[1:]):
        if d<=b+1e-9:return za+(zb-za)*(d-a)/(b-a)
    return P[-1][1]
def mitre(d,z):t=d/W;return (P9[0]+(P12[0]-P9[0])*t,P9[1]+(P12[1]-P9[1])*t,z)
def bar_pt(u,d,z):return B(u,BV0+d,z)
def arm_pt(u,d,z):return A(u,AV0+d*11.61/W,z)

def pipe(m,a,b,r,color=METAL,n=5):m.tube(a,b,r,n=n,slot='metal',color=color,caps=False)

def board(m,o,n,p):
    """Bargeboard: the face p (any order) with a back 4 cm behind; o->n is the way the front looks."""
    d=(n[0]-o[0],n[1]-o[1])
    u=[p[1][i]-p[0][i] for i in range(3)];w=[p[2][i]-p[0][i] for i in range(3)]
    if (u[1]*w[2]-u[2]*w[1])*d[0]+(u[2]*w[0]-u[0]*w[2])*d[1]<0:p=p[::-1]
    m.poly(p,'paint',TRIM);m.poly([(x-d[0]*.04,y-d[1]*.04,z) for x,y,z in p[::-1]],'paint',TRIM)

# ------------------------------------------------------------ roofs
def roofs(m,lod):
    parts=((lambda d,z:bar_pt(UW,d,z),lambda d,z:bar_pt(US,d,z),True,(ROOF,ROOFD)),
           (lambda d,z:bar_pt(US,d,z),mitre,False,(ROOF,ROOFE)),
           (mitre,lambda d,z:arm_pt(UE,d,z),False,(ROOF,ROOFD)))
    for L,R,west,(c0,c1) in parts:
        for (d0,_),(d1,_) in zip(PROF,PROF[1:]):
            z0,z1=zr(d0,west),zr(d1,west)
            m.poly([L(d0,z0),R(d0,z0),R(d1,z1),L(d1,z1)],'roof_asphalt',c0 if d1<=5.5 else c1)
            if not lod:m.poly([L(d1,z1-.09),R(d1,z1-.09),R(d0,z0-.09),L(d0,z0-.09)],'wood',TRIM)
        # eave fascias, gutters, ridge cap
        for d,out in ((0,-.1),(W,.1)):
            z=zr(d);a,b=L(d,z),R(d,z)
            if d:a,b=b,a
            m.poly([(a[0],a[1],z-.2),(b[0],b[1],z-.2),(b[0],b[1],z),(a[0],a[1],z)],'paint',TRIM)
            if not lod:
                g0,g1=L(d+out,z),R(d+out,z);pipe(m,(g0[0],g0[1],z-.11),(g1[0],g1[1],z-.11),.06,'#d8d8d2',6)
        if not lod:
            z=zr(5.45,west);pipe(m,L(5.45,z+.02),R(5.45,z+.02),.07,'#55595e')
    # step of the ridge at US
    o,w_,e_,k=bar_pt(US,0,zr(0)),bar_pt(US,5.45,zr(5.45,True)),bar_pt(US,5.45,zr(5.45)),bar_pt(US,8.75,zr(8.75))
    m.poly([o,e_,w_],'paint',TRIM);m.poly([e_,k,w_],'paint',TRIM)
    # rake boards at the two ends
    for P,u,west,sgn in ((bar_pt,UW,True,-1),(arm_pt,UE,False,1)):
        for (d0,_),(d1,_) in zip(PROF,PROF[1:]):
            z0,z1=zr(d0,west),zr(d1,west);p=[P(u,d0,z0-.2),P(u,d1,z1-.2),P(u,d1,z1+.02),P(u,d0,z0+.02)]
            board(m,P(u,d0,0),P(u+sgn,d0,0),p)
    # gable walls
    for P,u,west,sgn in ((bar_pt,UW+.35,True,-1),(arm_pt,UE-.35,False,1)):
        low=zr(.35)-.1
        A_,B_,C_,D_,E_=(P(u,.35,low),P(u,W-.35,low),P(u,W-.35,zr(W-.35)-.1),P(u,8.75,zr(8.75)-.1),P(u,5.45,zr(5.45,west)-.1))
        for p in ([A_,B_,C_,D_],[A_,D_,E_]):m.poly(p if sgn>0 else p[::-1],'clapboard',CLAP)

def cross(m,lod):
    u0,u1,v0,v1,z=-32.0,-22.7,-7.2,3.45,4.02
    m.poly([B(u0,v0,z),B(u1,v0,z),B(u1,v1,z),B(u0,v1,z)],'roof_membrane',MEMB)
    ring=[(u0,v0),(u0,v1),(u1,v1),(u1,v0)]
    for a,b in zip(ring[::-1],ring[::-1][1:]):       # fascia, counter-clockwise
        m.poly([B(*a,z-.28),B(*b,z-.28),B(*b,z+.05),B(*a,z+.05)],'metal',TRIM)
        if not lod:m.poly([B(*b,z-.28),B(*a,z-.28),B(*a,z+.05),B(*b,z+.05)],'metal',TRIM)
    m.poly([B(u0,v0,z-.28),B(u0,v1,z-.28),B(u1,v1,z-.28),B(u1,v0,z-.28)],'paint',TRIM)
    # cheeks above the main roof
    for u,s in ((u0+.02,-1),(u1-.02,1)):
        p=[B(u,v0,3.87),B(u,-3.6,zr(W,True)),B(u,-3.6,z-.2)]
        m.poly(p if s>0 else p[::-1],'clapboard',CLAP)
    if lod:return
    for u,v in ((-29.0,1.2),(-28.1,1.2)):
        m.box(u-.28,u+.28,v-.3,v+.3,z,z+.45,'metal',METAL,'d')
    pipe(m,B(-24.0,-2.0,z-.05),B(-24.0,-2.0,z+.45),.12,METAL,8);m.lathe([(.22,z+.4),(.22,z+.5),(.02,z+.6)],n=8,center=B(-24.0,-2.0)[:2],slot='metal',color=IRON)

PU0,PU1,PV=-32.6,-22.15,-19.9                  # porch eave rectangle
def porch(m,lod):
    a,b=-30.5,-23.9;e,t=3.0,4.25;back,join=-15.26,-11.96
    m.poly([B(PU0,PV,e),B(PU1,PV,e),B(b,-18.5,t),B(a,-18.5,t)],'roof_asphalt',ROOF)
    m.poly([B(PU0,PV,e),B(a,-18.5,t),B(a,join,t),B(PU0,back,e)],'roof_asphalt',ROOF)
    m.poly([B(PU1,PV,e),B(PU1,back,e),B(b,join,t),B(b,-18.5,t)],'roof_asphalt',ROOFD)
    m.poly([B(a,-18.5,t),B(b,-18.5,t),B(b,join,t),B(a,join,t)],'roof_asphalt',ROOFD)
    ed=[(PU0,back),(PU0,PV),(PU1,PV),(PU1,back)]
    for p,r in zip(ed,ed[1:]):m.poly([B(*p,e-.2),B(*r,e-.2),B(*r,e+.01),B(*p,e+.01)],'paint',TRIM)
    m.poly([B(PU0,PV,e-.14),B(PU0,back,e-.14),B(PU1,back,e-.14),B(PU1,PV,e-.14)],'wood',TRIM)
    # lantern: ridge east-west
    v0,vr,v1,z0,zz,z1=-17.7,-16.05,-14.4,5.35,6.45,5.1;o=.28
    s0=(zz-z0)/(vr-v0);s1=(zz-z1)/(v1-vr)
    m.poly([B(a-o,v0-o,z0-o*s0),B(b+o,v0-o,z0-o*s0),B(b+o,vr,zz),B(a-o,vr,zz)],'roof_asphalt',ROOF)
    m.poly([B(a-o,vr,zz),B(b+o,vr,zz),B(b+o,v1+o,z1-o*s1),B(a-o,v1+o,z1-o*s1)],'roof_asphalt',ROOFD)
    if not lod:
        m.poly([B(a-o,vr,zz-.1),B(b+o,vr,zz-.1),B(b+o,v0-o,z0-o*s0-.1),B(a-o,v0-o,z0-o*s0-.1)],'wood',TRIM)
        m.poly([B(a-o,v1+o,z1-o*s1-.1),B(b+o,v1+o,z1-o*s1-.1),B(b+o,vr,zz-.1),B(a-o,vr,zz-.1)],'wood',TRIM)
        for u in (a-o,b+o):
            for p,r in (((v0-o,z0-o*s0),(vr,zz)),((vr,zz),(v1+o,z1-o*s1))):
                Q=[B(u,p[0],p[1]-.16),B(u,r[0],r[1]-.16),B(u,r[0],r[1]+.02),B(u,p[0],p[1]+.02)]
                board(m,B(0,0),B(1 if u>b else -1,0),Q)
        pipe(m,B(a-o,v0-o,z0-o*s0-.06),B(b+o,v0-o,z0-o*s0-.06),.06,'#d8d8d2',6)
        pipe(m,B(a-o,vr,zz+.02),B(b+o,vr,zz+.02),.07,'#55595e')
    m.poly([B(a,v0,3.9),B(b,v0,3.9),B(b,v0,z0),B(a,v0,z0)],'clapboard',CLAP)
    m.poly([B(b,v1,3.3),B(a,v1,3.3),B(a,v1,z1),B(b,v1,z1)],'clapboard',CLAP2)
    for u,s in ((a,-1),(b,1)):
        p=[B(u,v0,3.0),B(u,v1,3.0),B(u,v1,z1),B(u,vr,zz-.05),B(u,v0,z0)]
        m.poly(p if s>0 else p[::-1],'clapboard',CLAP)
    # small gable behind the lantern, ridge north-south
    c,h,du=-27.2,5.02,2.0
    m.poly([B(c,v1,h),B(c,-10.17,h),B(c-du,join,t),B(c-du,v1,t)],'roof_asphalt',ROOF)
    m.poly([B(c,v1,h),B(c+du,v1,t),B(c+du,join,t),B(c,-10.17,h)],'roof_asphalt',ROOFD)
    # sign board on the lantern's front, plain letters
    cx=(a+b)/2;w=5.9;text='COLLEGE INN APARTMENTS'
    def fn(f,L):
        mid=cx-a
        bx(f,mid-w/2-.08,mid+w/2+.08,0,.04,4.42,5.14,TRIM,'paint')
        bx(f,mid-w/2,mid+w/2,.04,.07,4.5,5.06,BOARD,'paint')
        cap=min(.34,(w-.5)/width(text,1))
        sign(f,text,mid,-.07,4.78-cap/2,cap,0,.012,'paint',TRIM,lod=lod)
    face(m,B(a,v0)[:2],B(b,v0)[:2],fn)

SGU,SGV=(-7.1,-3.7),-17.7
def south_gable(m,lod):
    u0,u1=SGU;c=(u0+u1)/2;e,h=3.0,4.15
    m.poly([B(u0,SGV,e),B(c,SGV,h),B(c,-12.2,h),B(u0,-15.26,e)],'roof_asphalt',ROOF)
    m.poly([B(c,SGV,h),B(u1,SGV,e),B(u1,-15.26,e),B(c,-12.2,h)],'roof_asphalt',ROOFD)
    for p,r in (((u0,e),(c,h)),((c,h),(u1,e))):
        Q=[B(p[0],SGV,p[1]-.18),B(r[0],SGV,r[1]-.18),B(r[0],SGV,r[1]+.02),B(p[0],SGV,p[1]+.02)]
        board(m,B(0,0),B(0,-1),Q)
    m.poly([B(u0+.25,SGV+.3,2.9),B(u1-.25,SGV+.3,2.9),B(u1-.25,SGV+.3,e-.05),B(c,SGV+.3,h-.12),B(u0+.25,SGV+.3,e-.05)],'clapboard',CLAP)
    for u,s in ((u0,0),(u1,1)):
        p=[B(u,SGV,e-.16),B(u,-15.3,e-.16),B(u,-15.3,e+.01),B(u,SGV,e+.01)]
        m.poly(p if s else p[::-1],'paint',TRIM)
    m.poly([B(u0,SGV,e-.14),B(u0,-15.3,e-.14),B(u1,-15.3,e-.14),B(u1,SGV,e-.14)],'wood',TRIM)

# ------------------------------------------------------------ openings (wall frame)
def window(f,o):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];c=(x0+x1)/2
    reveals(f,o,.09,TRIM,'paint',GLASS)
    for u,v in ((x0-.09,x0),(x1,x1+.09)):bx(f,u,v,0,.035,z0,z1,TRIM,'paint')
    bx(f,x0-.09,x1+.09,0,.04,z1,z1+.11,TRIM,'paint');bx(f,x0-.13,x1+.13,0,.09,z0-.07,z0,TRIM,'paint')
    for u,v in ((x0,x0+.05),(x1-.05,x1),(c-.03,c+.03)):bx(f,u,v,-.085,-.05,z0+.05,z1-.05,'#e2e2dc','paint')
    bx(f,x0,x1,-.085,-.05,z0,z0+.05,'#e2e2dc','paint');bx(f,x0,x1,-.085,-.05,z1-.05,z1,'#e2e2dc','paint')
    if x1-x0>1.0:
        for u,v in ((x0+.05,c-.03),(c+.03,x1-.05)):bx(f,u,v,-.085,-.06,(z0+z1)/2-.02,(z0+z1)/2+.02,'#e2e2dc','paint')

def door(f,o):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];col=o.get('col',DOOR)
    reveals(f,o,.1,TRIM,'paint',col,'paint')
    for u,v in ((x0-.1,x0),(x1,x1+.1)):bx(f,u,v,0,.04,z0,z1,TRIM,'paint')
    bx(f,x0-.1,x1+.1,0,.045,z1,z1+.12,TRIM,'paint')
    for u,v in ((x0+.14,(x0+x1)/2-.05),((x0+x1)/2+.05,x1-.14)):
        for a,b in ((z0+.2,z0+.85),(z0+1.02,z0+1.5)):bx(f,u,v,-.1,-.085,a,b,'#394a5c','paint')
    bx(f,x0+.3,x1-.3,-.1,-.09,z0+1.65,z0+1.92,GLASS,'glass')
    bx(f,x1-.17,x1-.11,-.1,-.04,z0+.98,z0+1.06,'#c9c6b8','metal','')
    bx(f,x0,x1,-.1,.06,z0,z0+.03,METAL,'metal')

def glazed(f,o):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];c=(x0+x1)/2
    reveals(f,o,.1,TRIM,'paint',GLASS)
    for u,v in ((x0-.09,x0),(x1,x1+.09)):bx(f,u,v,0,.04,z0,z1,TRIM,'paint')
    bx(f,x0-.09,x1+.09,0,.045,z1,z1+.11,TRIM,'paint')
    for u,v in ((x0,x0+.07),(c-.07,c-.005),(c+.005,c+.07),(x1-.07,x1)):bx(f,u,v,-.095,-.05,z0+.09,z1-.07,IRON,'metal')
    for a,b in ((z0,z0+.09),(z1-.07,z1)):bx(f,x0,x1,-.095,-.05,a,b,IRON,'metal')
    for s in (-.14,.14):bx(f,c+s-.015,c+s+.015,-.05,0,z0+.85,z0+1.3,'#c9c6b8','metal','')

def lamp(f,x,z):
    bx(f,x-.05,x+.05,0,.03,z-.1,z+.1,IRON,'metal');bx(f,x-.08,x+.08,.03,.17,z-.08,z+.12,'#e9dfbd','lit_glass')
    bx(f,x-.1,x+.1,.01,.19,z+.12,z+.16,IRON,'metal','')

def run(m,p0,p1,top,ops,lod,extra=None,tone=CLAP,base=True):
    """Clapboard wall with openings; p0->p1 with the outside on the right. ops: ('w'|'d'|'g', centre, width, z0, z1)."""
    def fn(f,L):
        O=[rect(c,w,a,b,kind=k) for k,c,w,a,b in ops]
        wall(f,L,FOOT,top,lambda x,z:tone,O,lod,'clapboard',lambda f_,o:{'w':window,'d':door,'g':glazed}[o['kind']](f_,o))
        if lod:return
        if base:
            x=0.
            for o in sorted((o for o in O if o['z0']<.16),key=lambda o:o['x0'])+[dict(x0=L,x1=L)]:
                if o['x0']-.1>x:bx(f,x,o['x0']-.1 if o['x1']>o['x0'] else L,0,.03,FOOT,.02,FOUND,'concrete')
                x=o['x1']+.1
        bx(f,.04,.16,0,.035,0,top,TRIM,'paint');bx(f,L-.16,L-.04,0,.035,0,top,TRIM,'paint')
        if extra:extra(f,L)
    face(m,p0[:2],p1[:2],fn)

def downpipe(f,x,top):
    bx(f,x-.04,x+.04,.04,.12,.12,top,'#d8d8d2','metal','');bx(f,x-.04,x+.04,.04,.34,.05,.14,'#d8d8d2','metal','')

def court_extra(doors,L_,top,pipes):
    def ex(f,L):
        for x in doors:
            lamp(f,x+.75,1.85)
            bx(f,x-.75,x+.75,0,1.0,FOOT,.035,CONC,'concrete','bd')
        for x in pipes:downpipe(f,x,top)
    return ex

def court(m,p0,p1,top,n,lod,flip=False,first=.2):
    """One side of units facing the court: per unit a door, a wide window and a small one."""
    L=math.dist(p0[:2],p1[:2]);step=(L-first*2)/n;ops=[];doors=[]
    for i in range(n):
        x=first+step*i
        d,w1,w2=x+step*.17,x+step*.47,x+step*.81
        if flip:d,w1,w2=2*x+step-d,2*x+step-w1,2*x+step-w2
        ops+=[('d',d,.95,.04,2.14),('w',w1,1.7,.85,2.15),('w',w2,.95,1.05,2.15)];doors.append(d)
    pipes=[first+step*i for i in range(2,n,2)]+[.3,L-.3]
    run(m,p0,p1,top,ops,lod,court_extra(doors,L,top,pipes))

def back_ops(L,n,first=.2,patio=False):
    step=(L-first*2)/n;ops=[];at=[]
    for i in range(n):
        x=first+step*i
        if patio:ops+=[('g',x+step*.3,1.8,.04,2.14),('w',x+step*.72,1.2,.95,2.15)];at.append(x+step*.3)
        else:ops+=[('w',x+step*.28,1.5,.9,2.15),('w',x+step*.73,1.0,1.05,2.15)]
    return ops,at

def walls(m,lod):
    top_o,top_c=zr(.35)-.1,zr(W-.35)-.1
    di,do=W-.35,.35
    bp=lambda u,d:bar_pt(u,d,0)[:2]
    ap=lambda u,d:arm_pt(u,d,0)[:2]
    mi,mo=mitre(di,0)[:2],mitre(do,0)[:2]
    # court side: north of the bar (both sides of the cross piece) and north-west of the arm: 2 + 5 + 7 units
    court(m,bp(-31.7,di),bp(UW+.35,di),top_c,2,lod,flip=True)
    court(m,mi,bp(-23.0,di),top_c,5,lod)
    court(m,ap(UE-.35,di),mi,top_c,7,lod)
    # west end
    run(m,bp(UW+.35,di),bp(UW+.35,do),top_o,[('w',2.6,1.3,.95,2.15),('w',8.4,1.3,.95,2.15)],lod)
    # south side, west of the porch
    L=math.dist(bp(UW+.35,do),bp(-32.25,do));o,_=back_ops(L,2)
    run(m,bp(UW+.35,do),bp(-32.25,do),top_o,o,lod,lambda f,L_:downpipe(f,.3,top_o))
    for a,b,n in ((-22.5,SGU[0]+.25,3),(SGU[1]-.25,None,3)):
        p0=bp(a,do);p1=bp(b,do) if b is not None else mo;L=math.dist(p0,p1);o,_=back_ops(L,n)
        def meters(f,L_,a=a):
            downpipe(f,.3,top_o);downpipe(f,L_-.3,top_o)
            if a<-10:
                for i in range(7):
                    x=.6+i*.3;bx(f,x,x+.22,0,.12,1.1,1.5,METAL,'metal');bx(f,x+.04,x+.18,.12,.16,1.3,1.46,GLASS,'glass')
                bx(f,.6,2.7,0,.06,.85,1.02,METAL,'metal');bx(f,.62,.68,0,.06,FOOT,.85,METAL,'metal')
        if a<-10:o=[p for p in o if p[1]-p[2]/2>3.0]
        run(m,p0,p1,top_o,o,lod,meters)
    # south-east side of the arm: patio doors
    p1=ap(UE-.35,do);L=math.dist(mo,p1);o,at=back_ops(L,8,.6,patio=True)
    def patios(f,L_):
        for x in at:
            bx(f,x-1.3,x+1.3,0,1.7,FOOT,.03,DECK,'concrete','bd');lamp(f,x-1.25,1.85)
        for i in range(0,9,2):downpipe(f,min(L_-.3,.3+(L_-.6)*i/8),top_o)
    run(m,mo,p1,top_o,o,lod,patios)
    # north-east end of the arm (the small building beyond it is another record, toa-12016)
    run(m,p1,ap(UE-.35,di),top_o,[('w',2.6,1.3,.95,2.15),('d',5.6,.95,.04,2.14),('w',8.6,1.3,.95,2.15)],lod,lambda f,L:lamp(f,6.35,1.85))
    # south gable: a side entrance
    u0,u1=SGU[0]+.25,SGU[1]-.25;v=SGV+.3;sv=BV0+do
    run(m,B(u0,sv),B(u0,v),2.9,[],lod)
    run(m,B(u0,v),B(u1,v),2.9,[('d',(u1-u0)/2,1.0,.04,2.14)],lod,lambda f,L:(lamp(f,L/2+.85,1.85),steps(f,L/2,1.6,.02,-.5,CONC)))
    run(m,B(u1,v),B(u1,sv),2.9,[],lod)
    # porch: two side rooms and a recessed entrance between them
    w0,w1,fr,r0,r1,rv=-32.25,-22.5,-19.55,-29.6,-24.8,-18.1;t=2.9
    run(m,B(w0,sv),B(w0,fr),t,[('w',2.1,1.3,.95,2.15)],lod)
    run(m,B(w0,fr),B(r0,fr),t,[('w',1.33,1.5,.9,2.15)],lod)
    run(m,B(r0,fr),B(r0,rv),t,[],lod,base=False)
    run(m,B(r0,rv),B(r1,rv),t,[('w',.8,.9,.75,2.14),('g',2.4,1.6,.04,2.14),('w',4.0,.9,.75,2.14)],lod,
        lambda f,L:(lamp(f,1.35,2.35),lamp(f,3.45,2.35)),tone=CLAP2,base=False)
    run(m,B(r1,rv),B(r1,fr),t,[],lod,base=False)
    run(m,B(r1,fr),B(w1,fr),t,[('w',1.15,1.3,.9,2.15)],lod)
    run(m,B(w1,fr),B(w1,sv),t,[('w',2.3,1.3,.95,2.15)],lod)
    for u in (-28.45,-25.95):
        p=B(u,fr-.12)
        m.tube((p[0],p[1],0),(p[0],p[1],2.87),.09,n=8,slot='paint',color=TRIM,caps=False)
        if not lod:
            for z0,z1 in ((0,.14),(2.74,2.88)):m.tube((p[0],p[1],z0),(p[0],p[1],z1),.14,n=8,slot='paint',color=TRIM)
    def entry(f,L):
        x0,x1=0,L;bx(f,x0,x1,0,.35,FOOT,.035,CONC,'concrete','bd')
        steps(f,L/2,3.4,0,-.5,CONC)
    face(m,B(r0,fr-.0)[:2],B(r1,fr-.0)[:2],lambda f,L:entry(f,L) if not lod else None)
    m.poly([B(r0,fr,.03),B(r1,fr,.03),B(r1,rv,.03),B(r0,rv,.03)],'concrete',CONC)
    # cross piece: its side rooms
    cu0,cu1,cv=-31.7,-23.0,3.15;sj=BV0+di;t=3.8
    run(m,B(cu1,sj),B(cu1,cv),t,[('d',2.0,.95,.04,2.14),('w',4.9,1.2,1.0,2.15)],lod,lambda f,L:(lamp(f,2.75,1.85),downpipe(f,L-.3,t)))
    run(m,B(cu1,cv),B(cu0,cv),t,[('w',2.2,1.4,.95,2.15),('w',6.4,1.4,.95,2.15)],lod)
    run(m,B(cu0,cv),B(cu0,sj),t,[('w',3.6,1.0,1.1,2.15)],lod,lambda f,L:downpipe(f,.35,t))
def vents(m,lod):
    if lod:return
    def vent(p,z):
        pipe(m,(p[0],p[1],z-.05),(p[0],p[1],z+.28),.1,METAL,8)
        m.lathe([(.2,z+.24),(.2,z+.31),(.03,z+.4)],n=8,center=(p[0],p[1]),slot='metal',color='#d5d6d2')
    for u in range(5,48,5):vent(arm_pt(u,2.6,0),zr(2.6))
    for u in (-40,-27.6,-13,-7,3):vent(bar_pt(u,7.0,0),zr(7.0,u<US))
    for u in (-38,-17,-14.5):vent(bar_pt(u,3.0,0),zr(3.0,u<US))

def build(b,lod,m,pieces):
    roofs(m,lod);cross(m,lod);porch(m,lod);south_gable(m,lod);walls(m,lod);vents(m,lod)
