"""Solar-powered medical office of 2012 in the office park on Research Drive, Amherst (ma-119462_900587): taupe clapboard, a red
board-and-batten bay with a long red porch and red chairs facing the south car park, silver letters standing on the porch roof.

FOUND (sources in out/research/ma-119462_900587.md): a family medical practice broke ground here in April 2012 (architect Kuhn Riddle, builder
 Wright Builders). Photos show the south front (the entrance side) and the west gable: taupe clapboard, the red two-storey bay, porch on six red
 posts with a wooden ceiling and a flat dark roof, glass door at the west end of the porch, paired dark sliding windows, small windows with red
 casings, brown shingle roofs, solar panels over the whole south slope, a porch swing, a playground fence and cabinets on the west, a red flat
 canopy over a side entrance, black lamp posts.
MEASURED (public laser scan): south slope 32.8 degrees with its eave at 6.2 m; main ridge 10.4 m; the raised western bay of the roof (ridge
 11.8 m); the long low north slope of the east half (eave 3.45 m); the dormer roof over the red bay; the porch roof (3.3 m).
INFERRED: window positions and sizes read from the photos, floor heights, number of panels.
MADE UP: the whole north and east walls (no picture), the door under the west canopy, vent pipes. The real letters on the porch spell a building
 name that contains a person's name; the model says FAMILY PRACTICE in the same manner instead.
"""
import math,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import *
from letters import sign as letters

NAME='cloud_offices_and_farms_college_office_2012';IDS=['ma-119462_900587']
SID='#948780';SID2='#988b84';RED='#c9362d';REDB='#d03b31';REDT='#ab2d27';BRT='#73665f';FR='#2e2b2a';GL='#3d5052';SHADE='#7f9388'
ROOF='#baab96';ROOF2='#b3a490';MEM='#4a4745';CEIL='#b2875a';CONC='#aaa69d';PV='#273552';PVL='#8d96a4';SILVER='#c3c6c8';BLK='#242628'
CHAIR='#b4262e';FENCE='#7d6c5e';CAB='#827566';WOOD='#7c5a40'
FOOT=-1.2
T,N=0.645,0.625
zS=lambda v:12.42+T*v                    # south slope of both roofs
zN=lambda v:8.53-N*v                     # north slope, main and east
zR=lambda v:11.18-N*v                    # north slope of the raised bay
zD=lambda v:9.69+0.32*v                  # dormer over the red bay
RV,RR,VD=-3.06,-0.98,-8.4                # main ridge, raised ridge, where the dormer leaves the main slope
U0,U1,Ra,Rb,E=-13.85,15.2,-11.1,-1.2,12.6
VS,VB,VE,VM,VR=-9.3,-10.9,3.85,7.85,8.2  # south wall, bay front, end walls north, low north wall, raised north wall
B1=-1.35                                 # east side of the bay
PU0,PU1,PV0=-14.0,1.5,-12.85             # porch

# ------------------------------------------------------------ openings
def win(x,w,z0,z1,n=2,trim=BRT,**k):return dict(x0=x-w/2,x1=x+w/2,z0=z0,z1=z1,n=n,trim=trim,**k)
def door(x,w=1.05,z1=2.2,trim=RED,leaf=REDT,z0=0.05):return dict(x0=x-w/2,x1=x+w/2,z0=z0,z1=z1,n=1,trim=trim,door=True,leaf=leaf)

def opening(f,o,wallc,slot,lod):
    x0,x1,z0,z1,tr=o['x0'],o['x1'],o['z0'],o['z1'],o['trim'];dp=.1 if o.get('door') else .08
    if lod:
        q(f,x0-.05,x1+.05,z0,z1+.05,.02,o.get('leaf',GL),'glass');return
    rv=shade(tr,.8)
    f.poly([(x0,dp,z1),(x1,dp,z1),(x1,0,z1),(x0,0,z1)],'wood',rv);f.poly([(x0,0,z0),(x1,0,z0),(x1,dp,z0),(x0,dp,z0)],'wood',rv)
    f.poly([(x0,dp,z0),(x0,dp,z1),(x0,0,z1),(x0,0,z0)],'wood',rv);f.poly([(x1,0,z0),(x1,0,z1),(x1,dp,z1),(x1,dp,z0)],'wood',rv)
    q(f,x0,x1,z0,z1,-dp,GL,'glass')
    for a,b in ((x0-.1,x0),(x1,x1+.1)):bx(f,a,b,0,.045,z0,z1,tr,'wood')
    bx(f,x0-.12,x1+.12,0,.055,z1,z1+.11,tr,'wood')
    if o.get('door'):
        leaf=o['leaf']
        for a,b,c,d in ((x0,x0+.14,z0,z1),(x1-.14,x1,z0,z1),(x0+.14,x1-.14,z0,z0+.32),(x0+.14,x1-.14,z1-.16,z1)):q(f,a,b,c,d,-.05,leaf,'wood')
        bx(f,x1-.24,x1-.19,-.05,.03,.95,1.2,SILVER,'metal');q(f,x0+.25,x1-.25,1.45,1.5,-.045,'#d9d8cc','paint');q(f,x0+.33,x1-.33,1.33,1.38,-.045,'#d9d8cc','paint')
        bx(f,x0+.1,x0+.55,-.06,.01,z1-.12,z1-.04,SILVER,'metal')
        return
    bx(f,x0-.12,x1+.12,0,.075,z0-.09,z0,tr,'wood')
    q(f,x0,x0+.05,z0,z1,-.05,FR,'metal');q(f,x1-.05,x1,z0,z1,-.05,FR,'metal')
    q(f,x0+.05,x1-.05,z0,z0+.06,-.05,FR,'metal');q(f,x0+.05,x1-.05,z1-.06,z1,-.05,FR,'metal')
    for i in range(1,o['n']):
        x=x0+(x1-x0)*i/o['n'];q(f,x-.035,x+.035,z0,z1,-.045,FR,'metal')
    if o.get('blind'):q(f,x0+.06,x1-.06,z1-(z1-z0)*o['blind'],z1-.06,-.06,SHADE,'glass')

def wallp(f,L,color,slot,ops,prof,lod,z0=FOOT):
    """Wall under a roof line: prof = [(x, z), ...] from x=0 to x=L; openings are real holes."""
    def top(x):
        for (a,za),(b,zb) in zip(prof,prof[1:]):
            if x<=b+1e-6:return za+(zb-za)*(x-a)/max(b-a,1e-6)
        return prof[-1][1]
    if lod:
        f.poly([(0,0,z0),(L,0,z0)]+[(x,0,z) for x,z in prof[::-1]],slot,color)
        for o in ops:
            if o['z1']-o['z0']>.9:opening(f,o,color,slot,1)
        return top
    cuts=sorted({0,L,*[x for x,_ in prof],*[o['x0'] for o in ops],*[o['x1'] for o in ops]})
    for a,b in zip(cuts,cuts[1:]):
        if b-a<.003:continue
        z=z0
        for o in sorted((o for o in ops if o['x0']<a+.001 and o['x1']>b-.001),key=lambda o:o['z0']):
            if o['z0']>z+.002:q(f,a,b,z,o['z0'],0,color,slot)
            z=o['z1']
        ta,tb=top(a+1e-4),top(b-1e-4)
        if min(ta,tb)>z+.002:f.poly([(a,0,z),(b,0,z),(b,0,tb),(a,0,ta)],slot,color)
    for o in ops:opening(f,o,color,slot,0)
    return top

def wallface(m,p0,p1,prof,lod,ops=(),color=SID,slot='clapboard',extra=None,corner=(0,1),bat=False,z0=FOOT,base=True):
    """prof: [(x, z)] with x from p0, or a single height."""
    def fn(f,L):
        P=[(0,prof),(L,prof)] if isinstance(prof,(int,float)) else prof
        top=wallp(f,L,color,slot,ops,P,lod,z0)
        if lod:return
        if base:
            x=.012
            for o in sorted((o for o in ops if o.get('door')),key=lambda o:o['x0'])+[dict(x0=L+.088,x1=L)]:
                if o['x0']-.1-x>.05:bx(f,x,o['x0']-.1,0,.04,-.5,.2,CONC,'concrete','bd')
                x=o['x1']+.1
        if bat:
            x=.45
            while x<L-.2:
                spans=[(.2,top(x)-.05)]
                for o in ops:
                    if o['x0']-.15<x<o['x1']+.15:spans=[s for a,b in spans for s in ((a,min(b,o['z0']-.1)),(max(a,o['z1']+.12),b)) if s[1]-s[0]>.1]
                for a,b in spans:bx(f,x-.028,x+.028,0,.028,a,b,REDB,'paint','bdu')
                x+=.56
        else:
            if top(L/2)>4.5:bx(f,0,L,0,.03,3.33,3.45,shade(color,.9),'wood','b')
        for i,x in enumerate((.07,L-.07)):
            if i in corner:bx(f,x-.062,x+.062,0,.055,-.1 if z0<0 else z0,top(x)-.04,REDT if color==RED else BRT,'wood')
        if extra:extra(f,L)
    face(m,p0,p1,fn)

# ------------------------------------------------------------ roofs
def plane(m,u0,u1,v0,v1,z,color,lod):
    m.poly([(u0,v0,z(v0)),(u1,v0,z(v0)),(u1,v1,z(v1)),(u0,v1,z(v1))],'roof_asphalt',color)
    if not lod:m.poly([(u0,v1,z(v1)-.12),(u1,v1,z(v1)-.12),(u1,v0,z(v0)-.12),(u0,v0,z(v0)-.12)],'paint','#9a8d85')
def board(m,a,b,d=.24,color=BRT):
    """Fascia under a roof edge, both faces."""
    P=[(a[0],a[1],a[2]-d),(b[0],b[1],b[2]-d),tuple(b),tuple(a)]
    m.poly(P,'wood',color);m.poly(P[::-1],'wood',color)

def roofs(m,lod):
    w0,w1=-14.15,15.5;ru0,ru1=Ra-.1,Rb+.05;du0,du1=Ra-.2,B1+.2
    # south slopes
    plane(m,w0,ru0,-9.7,RV,zS,ROOF,lod)
    plane(m,ru0,du0,-9.7,RR,zS,ROOF,lod);plane(m,du0,du1,VD,RR,zS,ROOF,lod);plane(m,du1,ru1,-9.7,RR,zS,ROOF,lod)
    plane(m,ru1,w1,-9.7,RV,zS,ROOF,lod)
    plane(m,du0,du1,-11.3,VD,zD,ROOF2,lod)
    # north slopes
    plane(m,w0,ru0,RV,4.2,zN,ROOF2,lod);plane(m,ru0,ru1,RR,8.55,zR,ROOF,lod)
    plane(m,ru1,E+.2,RV,8.2,zN,ROOF,lod);plane(m,E+.2,w1,RV,4.2,zN,ROOF2,lod)
    S=lambda u,v:(u,v,zS(v));Nn=lambda u,v:(u,v,zN(v));R=lambda u,v:(u,v,zR(v));D=lambda u,v:(u,v,zD(v))
    for a,b in ((S(w0,-9.7),S(du0,-9.7)),(S(du1,-9.7),S(w1,-9.7)),(S(w0,-9.7),S(w0,RV)),(S(w1,-9.7),S(w1,RV)),(S(ru0,RV),S(ru0,RR)),(S(ru1,RV),S(ru1,RR)),
                (Nn(w0,RV),Nn(w0,4.2)),(Nn(w0,4.2),Nn(ru0,4.2)),(R(ru0,RR),R(ru0,8.55)),(R(ru0,8.55),R(ru1,8.55)),(R(ru1,8.55),R(ru1,RR)),
                (Nn(ru1,8.2),Nn(E+.2,8.2)),(Nn(E+.2,4.2),Nn(E+.2,8.2)),(Nn(E+.2,4.2),Nn(w1,4.2)),(Nn(w1,RV),Nn(w1,4.2))):board(m,a,b)
    for a,b in ((D(du0,-11.3),D(du1,-11.3)),(D(du0,-11.3),D(du0,VD)),(D(du1,-11.3),D(du1,VD))):board(m,a,b,.3,RED)
    # red gables of the raised bay, standing over the lower roofs
    for u,east in ((Ra,False),(Rb,True)):
        P=[(u,RV,zN(RV)-.05),(u,3.85 if u==Ra else VM,zN(3.85 if u==Ra else VM)-.05),(u,3.85 if u==Ra else VM,zR(3.85 if u==Ra else VM)-.1),(u,RR,zS(RR)-.1),(u,RV,zS(RV)-.05)]
        m.poly(P if east else P[::-1],'board_batten',RED)

def solar(m,lod):
    c=.8406
    def quad(a,b,s0,s1,lift,slot,color):
        v0,v1=-9.7+s0*c,-9.7+s1*c
        m.poly([(a,v0,zS(v0)+lift),(b,v0,zS(v0)+lift),(b,v1,zS(v1)+lift),(a,v1,zS(v1)+lift)],slot,color)
    fields=((-13.7,-11.98,1.45,4),(-11.95,-11.3,2.95,3),(-11.0,-1.35,1.95,5),(-1.0,15.15,1.45,4))
    for u0,u1,s0,rows in fields:
        h=1.5
        if lod:quad(u0,u1,s0,s0+rows*h-.05,.11,'metal',PV);continue
        n=max(1,round((u1-u0)/1.03));w=(u1-u0)/n
        for r in range(rows):
            t=s0+r*h
            quad(u0,u1,t,t+h-.06,.11,'metal',PV)
            for i in range(n+1):
                x=u0+i*w;quad(x-.016,x+.016,t,t+h-.06,.118,'metal',PVL)
            for tt in (t,t+(h-.06)/2-.01,t+h-.085):quad(u0,u1,tt,tt+.025,.121,'metal',PVL)
        for u in (u0,u1):
            a,b=-9.7+s0*c,-9.7+(s0+rows*h-.06)*c
            P=[(u,a,zS(a)),(u,b,zS(b)),(u,b,zS(b)+.11),(u,a,zS(a)+.11)]
            m.poly(P,'metal',BLK);m.poly(P[::-1],'metal',BLK)

# ------------------------------------------------------------ porch and what stands on and under it
def chair(m,u,v,turn=0):
    f=Mesh();c=CHAIR
    f.box(-.3,.3,-.3,.22,.3,.36,'paint',c,'')
    for x in (-.24,-.12,0,.12,.24):
        top=1.02-abs(x)*.6
        f.poly([(x-.05,.2,.34),(x+.05,.2,.34),(x+.05,.42,top),(x-.05,.42,top)],'paint',c)
        f.poly([(x-.05,.42,top),(x+.05,.42,top),(x+.05,.2,.34),(x-.05,.2,.34)],'paint',shade(c,.85))
    for s in (-1,1):
        f.box(s*.3-.07,s*.3+.07,-.34,.34,.56,.6,'paint',c,'')
        f.box(s*.3-.035,s*.3+.035,-.3,-.23,0,.56,'paint',c,'du');f.box(s*.3-.035,s*.3+.035,.2,.3,0,.34,'paint',c,'du')
    m.add(f,at=(u,v,.05),yaw=turn)

def porch(m,lod):
    top,bot=3.34,2.92
    zones=((PU0,Ra,PV0,VS),(Ra,B1,PV0,VB),(B1,PU1,PV0,VS))
    for u0,u1,v0,v1 in zones:
        m.poly([(u0,v0,top),(u1,v0,top),(u1,v1,top+.02),(u0,v1,top+.02)],'roof_membrane',MEM)
        if lod:continue
        m.poly([(u0,v1,bot+.08),(u1,v1,bot+.08),(u1,v0+.3,bot+.08),(u0,v0+.3,bot+.08)],'wood',CEIL)
        x=u0+.2
        while x<u1-.05:                                                          # beaded boards of the ceiling
            m.poly([(x,v1,bot+.076),(x+.02,v1,bot+.076),(x+.02,v0+.3,bot+.076),(x,v0+.3,bot+.076)],'wood','#8a6440');x+=.24
    for k,(a,b) in enumerate((((PU0,PV0),(PU1,PV0)),((PU1,PV0),(PU1,VS)),((PU0,VS),(PU0,PV0)))):
        def fn(f,L,k=k):
            x0,x1=(0,L) if k==0 else (.3,L) if k==1 else (0,L-.3)
            bx(f,x0,x1,-.3,0,bot-.02,top-.02,RED,'wood','')
            if not lod:bx(f,x0,x1,0,.09,top-.15,top-.04,REDT,'metal','b');bx(f,x0,x1,0,.012,top-.02,top+.02,BLK,'metal','b')
        face(m,a,b,fn)
    for u in (PU0+.12,-10.7,-7.25,-4.0,-1.55,PU1-.12):
        m.box(u-.12,u+.12,PV0+.08,PV0+.32,0,bot,'wood',RED,'du')
        if not lod:m.box(u-.135,u+.135,PV0+.065,PV0+.335,.05,.14,'wood',REDT,'d')
    if lod:
        m.box(PU0,PU1,PV0,VS,-.5,.05,'concrete',CONC,'db');return
    m.box(PU0-.05,PU1+.25,PV0-.1,VS,-.6,.05,'concrete',CONC,'d')
    m.box(-13.95,-12.3,PV0-1.3,PV0-.1,-.6,.015,'concrete',CONC,'d')             # walk to the door
    m.box(-12.7,-11.5,-10.45,-9.65,.05,.065,'paint',BLK,'d')                    # door mat
    for x in (-11.4,-8.0,-4.5,-.6):m.box(x-.1,x+.1,-11.85,-11.65,bot+.03,bot+.075,'lit_glass','#ffe4ad','u')
    for u,a in ((-10.05,.12),(-8.85,-.12),(-6.3,.1),(-3.35,-.1),(-2.2,.15)):chair(m,u,-11.55,a)
    m.tube((-7.55,-11.55,.05),(-7.55,-11.55,.7),.03,n=5,slot='metal',color=BLK);m.tube((-7.55,-11.55,.68),(-7.55,-11.55,.72),.32,n=10,slot='metal',color=BLK)
    # porch swing under the east end
    m.box(-.85,.95,-10.7,-10.2,.5,.56,'wood',WOOD,'')
    for i in range(10):m.box(-.82+i*.19,-.74+i*.19,-10.22,-10.18,.56,1.05,'wood',WOOD,'d')
    m.box(-.85,.95,-10.23,-10.17,1.02,1.1,'wood',WOOD,'')
    for u in (-.84,.94):
        m.box(u-.04,u+.04,-10.72,-10.2,.75,.8,'wood',WOOD,'')
        for v in (-10.68,-10.22):m.tube((u,v,.56),(u,-10.45,bot+.07),.012,n=4,slot='metal',color=BLK,caps=False)
    m.box(-13.75,-13.62,VS-.3,VS-.04,1.2,1.55,'metal','#9da0a2','')             # intercom and notice beside the door
    m.tube((-12.1,-9.45,2.6),(-12.1,-9.45,2.42),.06,.12,n=8,slot='metal',color=BLK)
    # the standing letters on their rail, each lamp below
    v=-12.62
    for z in (3.5,3.86):m.tube((-10.7,v+.06,z),(-.75,v+.06,z),.018,n=4,slot='metal',color=BLK)
    for i in range(7):
        x=-10.5+i*1.58;m.tube((x,v+.06,top),(x,v+.06,3.88),.022,n=5,slot='metal',color=BLK)
        m.tube((x,v-.1,top+.14),(x,v-.14,top+.02),.035,.085,n=8,slot='metal',color=BLK);m.tube((x,v+.05,top+.05),(x,v-.1,top+.14),.018,n=4,slot='metal',color=BLK)
    for i,ch in enumerate('FAMILY PRACTICE'):                                      # widely spaced, as the real ones stand
        if ch!=' ':letters(m,ch,-10.35+i*.66,v-.01,3.43,.44,yaw=0,depth=.04,color=SILVER,lod=lod)

def lamp_post(m,u,v,arm,lod):
    m.tube((u,v,-.3),(u,v,4.35),.07,n=8 if not lod else 4,slot='metal',color=BLK)
    if lod:return
    m.tube((u,v,-.35),(u,v,.18),.24,n=10,slot='concrete',color=CONC)
    m.tube((u,v,4.25),(u+arm,v,4.25),.04,n=6,slot='metal',color=BLK)
    m.tube((u+arm,v,4.27),(u+arm,v,4.05),.07,n=8,slot='metal',color=BLK)
    m.tube((u+arm,v,4.07),(u+arm,v,3.74),.1,.27,n=10,slot='metal',color=BLK)

def fence(m,pts):
    for a,b in zip(pts,pts[1:]):
        def fn(f,L):
            for z in (.18,.92):bx(f,.06,L-.06,-.02,.02,z,z+.09,FENCE,'wood','')
            x=.2
            while x<L-.15:bx(f,x-.035,x+.035,.02,.045,.05,1.08,FENCE,'wood','d');x+=.2
            n=int(L/2.2)+1
            for i in range(1,n):bx(f,i*L/n-.06,i*L/n+.06,-.06,.06,-.4,1.18,FENCE,'wood','d')
        face(m,a,b,fn)
    for u,v in pts:m.box(u-.065,u+.065,v-.065,v+.065,-.4,1.2,'wood',FENCE,'d')

def west_things(m,lod):
    # the red flat canopy over the side door, the cabinets beside the gable
    m.box(-16.3,U0,-3.9,-.5,2.5,2.62,'wood',RED,'r')
    m.box(-16.33,U0,-3.93,-.47,2.62,2.68,'roof_membrane',MEM,'rd')
    for v in (-3.75,-.65):m.box(-16.15,-15.95,v-.1,v+.1,-.4,2.5,'wood',RED,'du')
    for u0,u1,v0,v1,h in ((-15.75,-14.7,.6,3.4,2.1),(-14.6,-13.3,4.65,6.3,1.9),(-13.0,-11.9,4.65,6.3,1.9)):
        m.box(u0,u1,v0,v1,-.3,h,'metal',CAB,'d')
        if lod:continue
        m.box(u0-.06,u1+.06,v0-.06,v1+.06,h,h+.07,'metal',shade(CAB,.85),'')
        for i in range(1,3):
            v=v0+(v1-v0)*i/3;m.box(u0-.008,u0,v-.012,v+.012,.15,h-.15,'metal',BLK,'r')
    if lod:return
    m.box(-16.4,U0,-3.9,-.5,-.6,-.01,'concrete',CONC,'d')
    fence(m,[(-14.15,-10.6),(-18.6,-10.6),(-18.6,-4.4),(-18.6,3.2),(-16.0,3.2)])

def draw(m,b,lod,pieces):
    # ---------------- south front (x runs east from p0)
    X=lambda u,u0:u-u0
    a=U0;ops=[door(X(-12.1,a),1.0,2.35),win(X(-12.0,a),1.1,4.05,5.35)]
    wallface(m,(U0,VS),(Ra,VS),zS(VS)-.1,lod,ops,corner=(0,))
    a=Ra                                                                        # the red bay
    ops=[win(X(u,a),w,.95,2.35) for u,w in ((-9.66,1.2),(-8.06,1.15),(-6.36,.9),(-5.03,1.1),(-3.64,1.05),(-2.25,1.0))]
    ops+=[win(X(u,a),1.05,4.05,5.42,trim=REDT,blind=bl) for u,bl in ((-8.0,.62),(-5.95,.5),(-3.97,.35))]
    for o in ops[:6]:o['trim']=REDT
    wallface(m,(Ra,VB),(B1,VB),zD(VB)-.1,lod,ops,RED,'board_batten',bat=True)
    side=lambda v0,v1:[(0,zD(v0)-.1),(abs(v1-v0),zD(v1)-.1)]
    wallface(m,(Ra,VS),(Ra,VB),side(VS,VB),lod,[win(.85,.55,4.05,5.4,1,trim=REDT)],RED,'board_batten',corner=(),bat=True,base=False)
    wallface(m,(B1,VB),(B1,VS),side(VB,VS),lod,[],RED,'board_batten',corner=(),bat=True,base=False)
    a=B1;ops=[win(X(.1,a),.62,4.5,5.15,1),win(X(1.75,a),.62,4.5,5.15,1,trim=RED),win(X(.0,a),.55,1.55,2.15,1,trim=RED),
        win(X(3.7,a),1.15,4.05,5.35),win(X(6.4,a),1.15,4.05,5.35),win(X(9.2,a),.62,4.45,5.15,1,trim=RED),win(X(12.6,a),1.15,4.05,5.35),
        win(X(2.75,a),.62,1.3,2.15,1),win(X(5.2,a),1.15,.95,2.3),win(X(8.2,a),.8,1.0,2.25,1,trim=RED),win(X(11.0,a),1.15,.95,2.3),win(X(13.6,a),1.15,.95,2.3)]
    wallface(m,(B1,VS),(U1,VS),zS(VS)-.1,lod,ops,corner=(1,))
    # ---------------- west gable (x runs south, from the north corner)
    Xw=lambda v:VE-v;L=VE-VS
    prof=[(0,zN(VE)-.1),(Xw(RV),zN(RV)-.1),(L,zS(VS)-.1)]
    ops=[win(Xw(3.0),.55,3.9,5.2,1),win(Xw(1.4),.5,4.5,5.0,1,trim=RED),win(Xw(-5.6),.72,3.95,5.45,1,trim=RED),win(Xw(-6.5),.62,3.95,5.45,1,trim=RED),
         door(Xw(-2.3),1.05,2.25),win(Xw(-4.3),.45,1.35,2.05,1,trim=RED),win(Xw(-7.2),1.1,.9,2.35),win(Xw(1.5),.9,.95,2.3)]
    def apex(f,L):
        z=7.55;x0=Xw((z-8.42)/(-N));x1=Xw((z-12.32)/T)
        f.poly([(x0,-.012,z),(x1,-.012,z),(Xw(RV),-.012,zN(RV)-.12)],'board_batten',shade(SID,.94))
        bx(f,x0,x1,0,.05,z-.07,z+.06,BRT,'wood')
        x=x0+.3
        while x<x1-.2:
            v=VE-x;t=(zN(v) if v>RV else zS(v))-.16
            if t-z>.12:bx(f,x-.025,x+.025,.012,.035,z+.06,t,BRT,'paint','bdu')
            x+=.3
    wallface(m,(U0,VE),(U0,VS),prof,lod,ops,extra=apex)
    # ---------------- north side (invented)
    L=Ra-U0;wallface(m,(Ra,VE),(U0,VE),zN(VE)-.1,lod,[win(1.4,1.1,4.0,5.3),win(1.4,1.1,.95,2.3)],corner=(1,))
    wallface(m,(Ra,VR),(Ra,VE),[(0,zR(VR)-.1),(VR-VE,zR(VE)-.1)],lod,[win(2.2,1.1,4.0,5.3),win(2.2,1.1,.95,2.3)],corner=(0,))
    L=Rb-Ra;ops=[win(x,1.15,4.0,5.25) for x in (1.3,3.8,6.1,8.6)]+[win(x,1.15,.95,2.3) for x in (1.3,3.8,8.6)]+[door(6.1,1.05,2.2,BRT,'#4a403c',z0=-.08)]
    wallface(m,(Rb,VR),(Ra,VR),zR(VR)-.1,lod,ops)
    wallface(m,(Rb,VM),(Rb,VR),[(0,zR(VM)-.1),(VR-VM,zR(VR)-.1)],lod,[],corner=(1,))
    L=E-Rb;ops=[win(L-x,1.15,.95,2.3) for x in (1.5,4.2,6.9,12.3)]+[win(L-9.0,.62,1.5,2.2,1),door(L-10.4,1.05,2.2,RED,REDT,z0=-.08)]
    wallface(m,(E,VM),(Rb,VM),zN(VM)-.1,lod,ops,corner=(0,))
    wallface(m,(E,VE),(E,VM),[(0,zN(VE)-.1),(VM-VE,zN(VM)-.1)],lod,[win(1.3,.62,1.4,2.2,1)],corner=(1,))
    wallface(m,(U1,VE),(E,VE),zN(VE)-.1,lod,[win(1.3,1.1,4.0,5.3)],corner=(0,))
    # ---------------- east gable (x runs north, from the south corner; invented)
    Xe=lambda v:v-VS;L=VE-VS
    prof=[(0,zS(VS)-.1),(Xe(RV),zS(RV)-.1),(L,zN(VE)-.1)]
    ops=[win(Xe(v),1.15,4.05,5.35) for v in (-7.2,-3.1,1.2)]+[win(Xe(v),1.15,.95,2.3) for v in (-7.2,1.2)]+[door(Xe(-2.6),1.05,2.2,z0=-.1),win(Xe(RV),.6,7.3,8.0,1,trim=RED)]
    def hood(f,L):
        x=Xe(-2.6)
        bx(f,x-.85,x+.85,0,.9,2.55,2.66,RED,'wood','');bx(f,x-.88,x+.88,0,.93,2.66,2.71,MEM,'roof_membrane','')
        for s in (-.72,.72):f.tube((x+s,0,2.1),(x+s,-.65,2.55),.035,n=4,slot='wood',color=RED)
        bx(f,x-.8,x+.8,0,1.1,-.5,-.11,CONC,'concrete','bd')
        bx(f,Xe(1.2)+1.0,Xe(1.2)+1.4,0,.14,.9,1.5,'#a8abab','metal')                # meter
    wallface(m,(U1,VS),(U1,VE),prof,lod,ops,extra=hood)
    roofs(m,lod);solar(m,lod);porch(m,lod);west_things(m,lod)
    lamp_post(m,-3.0,-13.7,.0001 if lod else -.45,lod);lamp_post(m,-15.0,-11.6,.45,lod)
    if lod:return
    # steps and pads at the north doors
    for u in (Rb-6.1,Rb+10.4):
        v=VR if u<Rb else VM
        m.box(u-.8,u+.8,v,v+1.0,-.6,-.085,'concrete',CONC,'d')
    # downpipes, vents on the north slopes
    for u,v,z in ((U0+.05,VS-.1,zS(VS)-.2),(U1-.05,VS-.1,zS(VS)-.2),(E-.05,VM+.1,zN(VM)-.15)):
        m.tube((u,v,-.15),(u,v,z),.045,n=6,slot='metal',color=BRT)
    for u,v,z in ((-5.6,2.2,zR),(1.5,.5,zN),(12.9,-.6,zN)):
        m.tube((u,v,z(v)-.05),(u,v,z(v)+.45),.11,n=8,slot='metal',color='#d5d6d2')
    # parking signs before the porch
    for u,plate in ((-11.6,'#2c5a9a'),(-6.6,'#2c5a9a'),(-1.2,'#d9d9d2')):
        m.tube((u,-13.8,-.3),(u,-13.8,1.75),.03,n=5,slot='metal',color='#3f5a46')
        m.box(u-.17,u+.17,-13.85,-13.82,1.25,1.75,'paint','#e3e3dc','')
        m.box(u-.11,u+.11,-13.86,-13.851,1.34,1.6,'paint',plate,'b')
draw.angle=6.5
build=turned(draw)
