"""Hitchcock Center for the Environment, on Hampshire College land (record ma-115422_898030). Opened 2016: NEWER THAN THE
LASER SCAN, which shows only bare ground and trees here, so nothing is measured from the scan.

MEASURED (record ring; three published photographs, from the air, the south-west and the east, resected on the ring corners,
 agreeing to a few pixels): the ring is the roof outline; north wing ridge near its north side (4.5 m), long slope down to a
 porch eave on the south (2.9 m), short steep slope to the north (2.2 m); south wing the other way round, ridge near its
 south side (4.85 m), long slope down to the north (2.55 m), steep face with one row of panels on the south; entrance canopy
 about 3 m; door, porch windows and gable strips placed by their positions in the photographs.
FOUND (architects', centre's, trade press and encyclopedia pages, sources in out/research/ma-115422_898030.md): one storey,
 timber frame, local cedar boards, dark standing-seam roofs with photovoltaics, rainwater collection, raised timber porches.
INFERRED: the link's walls and roof pitch; the north wall of the north wing (only an architects' axonometric drawing shows
 it); post and strut spacing where hidden; the south wing's north wall beyond its visible eastern part.
MADE UP: openings on the south wing's west end, board joint spacing, door hardware, the foundation piers, the paving.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','lib'))
from old_campus_common import face,q,bx,shade
from mesh import Mesh

NAME='cloud_hampshire_college_hitchcock';IDS=['ma-115422_898030']

TURN=-.0619                       # the wings lie 3.55 degrees off east; everything below is in their own (u,v) frame
CEDAR=('#cbaa7a','#c2a172','#d0b082','#c6a576');SOFFIT='#d2ad74';GLULAM='#c9a56c';PANEL='#646a70';FRAME='#777c80'
GL=('#2c393f','#35464d','#27343a');ROOF='#454b52';SEAM='#59606a';LIP='#8b929a';FASCIA='#80878e';PV=('#151d33','#1b2540','#121a2e')
CONC='#aaa79e';BASE='#77736b';DECK='#b99a6e';PIPE='#b6babc';LOG='#9c7446'
TH=.2

# ------------------------------------------------------------ roof lines, z of the top surface by v
def line(P,v):
    for (a,za),(b,zb) in zip(P,P[1:]):
        if v<=b:return za+(zb-za)*(v-a)/(b-a)
    return P[-1][1]
NORTH=[(1.8,2.9),(3.9,3.2),(11.7,4.5),(13.7,2.2)]
SOUTH=[(-14.2,2.8),(-13.6,2.98),(-11.67,4.85),(-2.6,2.55)]
LINK=[(-2.6,2.56),(1.8,2.88)]
NU=(-11.9,22.95);SU=(-20.25,6.9)

# ------------------------------------------------------------ walls
def wall(m,p0,p1,prof,lod,ops=(),grey=(),base=0.,flat=None,boards=True):
    """Cedar wall p0->p1 (outside on the right). Top follows the roof line prof. grey: (s0,s1) strips of dark panel.
    ops: (s0,s1,z0,z1,kind) with kind 'w' window, 'd' glazed door(s)."""
    L=math.dist(p0,p1)
    def top(s):
        return flat if flat is not None else line(prof,p0[1]+(p1[1]-p0[1])*s/L)-TH-.005
    def fn(f,L):
        if not lod:q(f,0,L,-.65,base,0,BASE,'concrete')
        else:q(f,0,L,-.65,base,0,CEDAR[0],'wood')
        cuts={0.,L}
        for o in ops:cuts|={o[0],o[1]}
        for g in grey:cuts|={g[0],g[1]}
        if abs(p1[1]-p0[1])>.1:
            for v,_ in prof:
                s=(v-p0[1])/(p1[1]-p0[1])*L
                if 0<s<L:cuts.add(s)
        cuts=sorted(min(max(c,0),L) for c in cuts)
        for i,(a,b) in enumerate(zip(cuts,cuts[1:])):
            if b-a<.004:continue
            g=any(x0<=a+.001 and x1>=b-.001 for x0,x1 in grey)
            col,slot=(PANEL,'metal_panel') if g else (CEDAR[i%4],'paint')
            z=base
            for o in sorted((o for o in ops if o[0]<=a+.001 and o[1]>=b-.001),key=lambda o:o[2]):
                if o[2]>z+.002:q(f,a,b,z,o[2],0,col,slot)
                z=o[3]
            f.poly([(a,0,z),(b,0,z),(b,0,top(b)),(a,0,top(a))],slot,col)
            if not lod and boards and not g:                           # shadow joints of the upright boards
                x=a+.28
                while x<b-.05:
                    zt=min(top(x),top(x+.014))-.02
                    openz=[o for o in ops if o[0]-.01<x<o[1]+.01]
                    if not openz:q(f,x,x+.014,base+.01,zt,.004,shade(col,.8),'paint')
                    x+=.28
        for o in ops:opening(f,*o,lod)
        if not lod:
            for x0,x1 in grey:                                         # joints across the dark panels
                for z in (.55,2.3,3.15):
                    if z<min(top(x0),top(x1))-.06 and not any(o[0]<x1 and o[1]>x0 and o[2]-.04<z<o[3]+.04 for o in ops):
                        q(f,x0,x1,z,z+.015,.005,'#3b3f44','metal')
    face(m,p0,p1,fn)

def opening(f,x0,x1,z0,z1,kind,lod):
    g=GL[int(abs(x0)*3)%3]
    if lod:q(f,x0,x1,z0,z1,0,g,'glass');return
    dp=.45 if kind=='d' else .1
    for x,s in ((x0,1),(x1,-1)):
        P=[(x,0,z0),(x,dp,z0),(x,dp,z1),(x,0,z1)];f.poly(P if s>0 else P[::-1],'metal',FRAME)
    f.poly([(x0,dp,z1),(x1,dp,z1),(x1,0,z1),(x0,0,z1)],'metal',FRAME)
    f.poly([(x0,0,z0),(x1,0,z0),(x1,dp,z0),(x0,dp,z0)],'metal',FRAME)
    q(f,x0,x1,z0,z1,-dp,g,'glass')
    w=.11 if kind=='d' else .065
    n=2 if kind=='d' and x1-x0>1.4 else 1 if kind=='d' else max(1,round((x1-x0)/.78))
    for i in range(n+1):
        x=min(max(x0+(x1-x0)*i/n,x0+w/2),x1-w/2)
        bx(f,x-w/2,x+w/2,-dp,-dp+.06,z0+w,z1-w,FRAME,'metal','bdu')
    for z in (z0,z1-w):bx(f,x0,x1,-dp,-dp+.05,z,z+w,FRAME,'metal','b')
    if kind=='d':
        bx(f,x0+w,x1-w,-dp,-dp+.045,z0+w,z0+.28,FRAME,'metal','bdlr')
        for i in range(n):
            x=x0+(x1-x0)*(i+(.82 if i==0 else .18))/n
            f.tube((x,dp-.09,.85),(x,dp-.09,1.35),.022,n=6,slot='metal',color=PIPE)
    else:
        bx(f,x0-.04,x1+.04,0,.05,z0-.05,z0,FRAME,'metal','b')

# ------------------------------------------------------------ roofs
def slab(m,u0,u1,prof,col,under,lod,slot='roof_seam'):
    """A roof strip u0..u1 over the profile: top, boarded underside, metal edges."""
    for (a,za),(b,zb) in zip(prof,prof[1:]):
        m.poly([(u0,a,za),(u1,a,za),(u1,b,zb),(u0,b,zb)],slot,col)
        m.poly([(u0,b,zb-TH),(u1,b,zb-TH),(u1,a,za-TH),(u0,a,za-TH)],'wood',under)
        m.poly([(u0,b,zb-TH),(u0,a,za-TH),(u0,a,za),(u0,b,zb)],'metal',FASCIA)
        m.poly([(u1,a,za-TH),(u1,b,zb-TH),(u1,b,zb),(u1,a,za)],'metal',FASCIA)
    (a,za),(b,zb)=prof[0],prof[-1]
    m.poly([(u0,a,za-TH),(u1,a,za-TH),(u1,a,za),(u0,a,za)],'metal',FASCIA)
    m.poly([(u1,b,zb-TH),(u0,b,zb-TH),(u0,b,zb),(u1,b,zb)],'metal',FASCIA)

def seams(m,u0,u1,prof,a,b,step=.5):
    u=u0+.3
    vs=[a]+[v for v,_ in prof if a<v<b]+[b]
    while u<u1-.1:
        for v0,v1 in zip(vs,vs[1:]):
            z0,z1=line(prof,v0)+.018,line(prof,v1)+.018
            m.poly([(u-.016,v0,z0),(u+.016,v0,z0),(u+.016,v1,z1),(u-.016,v1,z1)],'metal',SEAM)
        u+=step

def pv(m,u0,u1,prof,a,b,rows,lod):
    """Array lying on the roof between v=a and v=b."""
    def quad(x0,x1,v0,v1,col):
        z0,z1=line(prof,v0)+.1,line(prof,v1)+.1
        m.poly([(x0,v0,z0),(x1,v0,z0),(x1,v1,z1),(x0,v1,z1)],'glass',col)
    if lod:quad(u0,u1,a,b,PV[0]);return
    n=max(1,round((u1-u0)/1.06));w=(u1-u0)/n;h=(b-a)/rows
    for i in range(n):
        for j in range(rows):quad(u0+w*i+.025,u0+w*(i+1)-.025,a+h*j+.025,a+h*(j+1)-.025,PV[(i*5+j*3)%7%3])
    z0,z1=line(prof,a)+.075,line(prof,b)+.075                          # rails' shadow under the modules
    m.poly([(u0,a,z0),(u1,a,z0),(u1,b,z1),(u0,b,z1)],'metal','#9aa0a6')

# ------------------------------------------------------------ timber
def beam(m,a,b,r,col=GLULAM):
    m.tube(a,b,r,n=4,slot='paint',color=col)

def deck(m,u0,u1,v0,v1,lod):
    m.box(u0,u1,v0,v1,-.24,.03,'wood',DECK,'d')
    if lod:return
    x=u0+.5
    while x<u1-.2:
        m.poly([(x,v0,.034),(x+.012,v0,.034),(x+.012,v1,.034),(x,v1,.034)],'wood',shade(DECK,.75));x+=.5
    for x in [u0+.15+i*2.3 for i in range(int((u1-u0-.3)/2.3)+1)]:
        for y in (v0+.1,v1-.4):m.box(x,x+.3,y,y+.3,-.7,-.241,'concrete',CONC,'ud')

def build(b,lod,m,pieces):
    h=Mesh()
    S0,S1,SS,SN=-19.95,6.6,-13.41,-2.9          # south wing walls
    N0,N1,NS,NN,NW=-11.6,22.6,3.55,13.35,2.6    # north wing walls; NW: the recessed south wall west of the link
    LW,LE=-2.8,2.6                              # link

    # ---- south wing, south front: cedar bays, windows in dark strips, the glazed entrance
    def s(u):return u-S0
    ops=[];grey=[]
    for a,b_ in ((-17.8,-17.15),(-15.5,-14.85),(-13.2,-12.55),(-10.9,-10.25),(-8.7,-8.0),(-6.5,-5.9),(-5.4,-4.75)):
        ops.append((s(a),s(b_),.55,2.1,'w'));grey.append((s(a)-.03,s(b_)+.03))
    for a,b_ in ((-4.1,-2.6),(-2.3,-.8),(2.5,4.1),(4.3,5.8)):ops.append((s(a),s(b_),.53,2.08,'w'))
    grey+=[(s(-4.2),s(-.7)),(s(2.4),s(5.9)),(s(0.0),s(2.03))]
    ops.append((s(.07),s(1.96),0,2.18,'d'))
    wall(h,(S0,SS),(S1,SS),SOUTH,lod,ops,grey)
    # east gable: the tall grey strips
    def e(v):return v-SS
    ops=[(e(-13.25),e(-12.15),.5,2.05,'w'),(e(-10.8),e(-10.25),.95,1.95,'w'),(e(-9.3),e(-8.75),.95,1.95,'w'),(e(-7.55),e(-6.35),.15,2.1,'w')]
    grey=[(e(-13.41),e(-12.0)),(e(-10.9),e(-10.15)),(e(-9.4),e(-8.65)),(e(-7.7),e(-6.2))]
    wall(h,(S1,SS),(S1,SN),SOUTH,lod,ops,grey)
    # north side: regular small windows
    def n(u):return S1-u
    ops=[];grey=[]
    for u in (-4.6,-6.9,-9.2,-11.5,-13.8,-16.1,-18.4):
        ops.append((n(u)-.32,n(u)+.32,.85,1.95,'w'));grey.append((n(u)-.36,n(u)+.36))
    wall(h,(S1,SN),(S0,SN),SOUTH,lod,ops,grey)
    def w(v):return SN-v
    wall(h,(S0,SN),(S0,SS),SOUTH,lod,[(w(-5.35),w(-6.0),.95,1.95,'w'),(w(-9.95),w(-10.6),.95,1.95,'w')],[(w(-5.3),w(-6.05)),(w(-9.9),w(-10.65))])

    # ---- north wing: the porch front
    def p(u):return u-LE
    ops=[];grey=[]
    for a,b_,k in ((3.3,5.6,'w'),(7.7,8.65,'d'),(9.8,11.6,'w'),(11.8,13.9,'w'),(16.4,18.2,'w'),(18.6,20.3,'w'),(21.35,22.3,'d')):
        ops.append((p(a),p(b_),0 if k=='d' else .58,2.18,k));grey.append((p(a)-.05,p(b_)+.05))
    grey=[(p(3.25),p(5.65)),(p(7.65),p(8.7)),(p(9.75),p(13.95)),(p(16.35),p(20.35)),(p(21.3),p(22.35))]
    wall(h,(LE,NS),(N1,NS),NORTH,lod,ops,grey)
    # east gable: cedar, four dark strips, window wall at the south, door at the north
    def e(v):return v-NS
    ops=[(e(3.95),e(5.6),.6,2.05,'w'),(e(6.75),e(7.35),.95,1.95,'w'),(e(8.5),e(9.1),.95,1.95,'w'),(e(11.45),e(12.1),.3,2.15,'w'),(e(12.2),e(13.0),0,2.15,'d')]
    grey=[(e(3.85),e(5.7)),(e(6.7),e(7.4)),(e(8.45),e(9.15)),(e(11.4),e(13.05))]
    wall(h,(N1,NS),(N1,NN),NORTH,lod,ops,grey)
    # north side: a row of small high windows (architects' drawing)
    ops=[(N1-u-.4,N1-u+.4,1.45,2.15,'w') for u in (20.2,17.6,15.0,12.4,9.8,4.6,2.0,-3.2,-7.8)]
    wall(h,(N1,NN),(N0,NN),NORTH,lod,ops)
    # west gable
    def w(v):return NN-v
    ops=[(w(11.3),w(10.55),.95,1.95,'w'),(w(9.0),w(8.3),.95,1.95,'w'),(w(6.8),w(5.85),0,2.15,'d'),(w(5.0),w(3.7),.5,2.1,'w')]
    grey=[(w(11.35),w(10.5)),(w(9.05),w(8.25)),(w(6.85),w(5.8)),(w(5.1),w(3.6))]
    wall(h,(N0,NN),(N0,NW),NORTH,lod,ops,grey)
    wall(h,(N0,NW),(LW,NW),NORTH,lod,[(.6,2.0,.55,2.05,'w'),(5.3,5.95,.9,1.95,'w')],[(.55,2.05),(5.25,6.0)])

    # ---- the link: glazed both sides under its own low roof
    wall(h,(LE,SN),(LE,NS),LINK,lod,[(.35,1.85,.55,2.18,'w'),(2.15,2.95,.55,2.18,'w'),(3.3,4.35,0,2.18,'d'),(4.7,6.2,.55,2.18,'w')],
         [(.3,6.25)],flat=2.34)
    wall(h,(LW,NW),(LW,SN),LINK,lod,[(.5,2.3,.55,2.1,'w'),(3.1,4.9,.55,2.1,'w')],[(.4,5.0)],flat=2.34)

    # ---- roofs
    slab(h,*NU,NORTH[1:],ROOF,SOFFIT,lod)
    slab(h,*NU,NORTH[:2],LIP,SOFFIT,lod)
    slab(h,*SU,SOUTH[1:],ROOF,SOFFIT,lod)
    slab(h,*SU,SOUTH[:2],LIP,SOFFIT,lod)
    slab(h,-3.09,4.75,LINK,LIP,SOFFIT,lod,'roof_membrane')
    CAN=[(-15.46,3.0),(-14.2,2.8)]                                     # the entrance canopy, lifting outward
    slab(h,-4.9,6.9,CAN,LIP,SOFFIT,lod)
    if not lod:
        seams(h,*NU,NORTH,11.75,13.68);seams(h,*NU,NORTH,3.95,4.25);seams(h,*NU,NORTH,11.5,11.68)
        seams(h,*SU,SOUTH,-11.64,-2.65);seams(h,*SU,SOUTH,-13.55,-13.1)
        for u0,u1,prof,v,z in ((*NU,NORTH,11.7,4.5),(*SU,SOUTH,-11.67,4.85)):
            h.box(u0,u1,v-.09,v+.09,z-.02,z+.07,'metal',SEAM,'d')
    pv(h,-10.9,4.0,NORTH,4.3,11.45,5,lod);pv(h,4.45,22.3,NORTH,4.3,11.45,5,lod)
    pv(h,-19.5,6.3,SOUTH,-13.05,-11.78,1,lod)

    # ---- raised porches and boardwalk
    deck(h,LE,24.2,1.8,NS,lod);deck(h,N1,24.2,NS,12.6,lod);deck(h,LE,8.6,SN,1.8,lod);deck(h,S1,8.6,SS,SN,lod)

    # ---- the leaning porch posts and their rafters
    for i in range(9):
        u=22.6-2.35*i
        if u<3:continue
        zt=line(NORTH,2.1)-TH-.08
        if lod:
            h.poly([(u-.09,2.95,0),(u+.09,2.95,0),(u+.09,2.1,zt),(u-.09,2.1,zt)],'paint',GLULAM)
            h.poly([(u-.09,2.1,zt),(u+.09,2.1,zt),(u+.09,2.95,0),(u-.09,2.95,0)],'paint',GLULAM);continue
        for du in (-.075,.075):beam(h,(u+du,2.95,0),(u+du,2.1,zt),.085)
        beam(h,(u,2.0,zt+.01),(u,NS,line(NORTH,NS)-TH-.09),.11)
        beam(h,(u,NS-.09,0),(u,NS-.09,line(NORTH,NS)-TH-.05),.1)       # the frame's post in the wall
    for u in (3.0,4.6):                                                # link porch posts
        if not lod:beam(h,(u,1.6,0),(u,1.6,line(LINK,1.6)-TH),.08)

    # ---- entrance canopy struts on their footings, braces under the west eave
    for u in (-4.6,-2.45,-.3,2.05,4.25,6.3):
        a=(u,SS-.32,.28);c=(u,-15.15,line(CAN,-15.15)-TH-.06)
        if lod:
            h.poly([(u-.09,a[1],a[2]),(u+.09,a[1],a[2]),(u+.09,c[1],c[2]),(u-.09,c[1],c[2])],'paint',GLULAM)
            h.poly([(u-.09,c[1],c[2]),(u+.09,c[1],c[2]),(u+.09,a[1],a[2]),(u-.09,a[1],a[2])],'paint',GLULAM);continue
        h.box(u-.19,u+.19,SS-.5,SS-.1,-.5,.3,'concrete',CONC,'d')
        for du in (-.07,.07):beam(h,(u+du,a[1],a[2]),(u+du,c[1],c[2]),.085)
        beam(h,(u,-15.3,line(CAN,-15.3)-TH-.07),(u,SS,2.52),.09)
        beam(h,(u,SS-.07,0),(u,SS-.07,line(SOUTH,SS)-TH-.02),.09)
    if not lod:
        for u in (-19.5,-16.8,-14.5,-12.2,-9.8,-7.6):
            beam(h,(u,SS-.04,1.85),(u,-14.05,line(SOUTH,-14.05)-TH-.05),.07)
        # downpipe at the south-east corner, light over the doors, log benches, rain barrels
        h.tube((6.75,-13.62,line(SOUTH,-13.62)-TH),(6.75,-13.62,.05),.06,n=8,slot='metal',color=PIPE)
        h.box(.1,1.95,SS-.14,SS-.01,2.3,2.38,'lit_glass','#efe3b8','b')
        for a,c in (((8.3,-16.9,.25),(10.9,-14.6,.25)),((12.0,-1.2,.25),(14.8,-1.2,.25))):
            h.tube(a,c,.21,n=8,slot='wood',color=LOG)
            for t in (.18,.82):
                x,y=a[0]+(c[0]-a[0])*t,a[1]+(c[1]-a[1])*t;h.box(x-.14,x+.14,y-.14,y+.14,-.45,.08,'concrete',CONC,'d')
        h.tube((7.1,-4.0,0),(7.1,-4.0,.95),.33,n=10,slot='metal',color='#33373a')
        # entrance paving
        h.box(-1.6,4.4,-18.6,SS-.02,-.5,.035,'concrete',CONC,'d')
    m.add(h,yaw=TURN)
