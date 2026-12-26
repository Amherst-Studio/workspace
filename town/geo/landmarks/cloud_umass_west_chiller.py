"""North Chiller Plant, UMass Amherst (ma-115061_905395): a slanted-ended block of 2017 with a glazed base under silver
insulated metal panels cut by narrow channel-glass slots, and cooling towers with big fans standing out of its open roof.

MEASURED (USGS 3DEP 2024 public laser scan, tile 18TYM702696; the building did not exist in the 2015 scan): plan (about
 1.5 m south-west of the record's outline), screen wall 11.85 m, roof decks, cooling towers to 18.2 m, fan stacks to
 20 m, the small winter tower.
FOUND (published photographs and plans on umass.edu planning-design-construction, buildingenclosureonline.com,
 informedinfrastructure.com, nerej.com; MassGIS aerials 2019 to 2025): west side and north end, the base glazing that
 gets lower towards the south, slot places, vehicle door with its glass canopy, yellow stair behind the glass, open
 frame and louvred casing of the towers, fans, railings.
INFERRED: heights of the glazing and joints scaled from the photographs; fan places from the aerials.
MADE UP: the east side and south end (slots and glazing copied from the other sides), colours, the tints in the glass that
 stand for the pipes behind it (the game's glass is opaque), roof details.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mesh import Mesh
from old_campus_common import face,q,bx,offset,turned

NAME='cloud_umass_west_chiller';IDS=['ma-115061_905395'];SEAT={'ma-115061_905395':0.0}
PANEL=('#b3b7b8','#aeb3b4','#b8bcbc');JOINT='#8a9092';CAP='#a7abac';CHAN='#455e5c';FRAME='#454c50'
GL=('#4a626c','#526b74','#455a63','#587078');PIPES=('#4c6a58','#40627c','#596a70','#6d6d4e')
LOUV='#8d9395';STEEL='#70767a';FAN='#cbccc6';DARK='#2e3437';YELLOW='#c2a23c';CONC='#9b988f';ROOF='#85888a'
BL,BR,TR,TL=(-9.65,-17.41),(6.75,-24.70),(6.75,16.10),(-9.65,23.39)
H=11.85;JZ=7.4;Z0=.22

def up(m,pts,slot,col,dirn=(0,0,1)):
    n=[0,0,0]
    for i in range(len(pts)):
        a,b=pts[i],pts[(i+1)%len(pts)]
        n[0]+=a[1]*b[2]-a[2]*b[1];n[1]+=a[2]*b[0]-a[0]*b[2];n[2]+=a[0]*b[1]-a[1]*b[0]
    m.poly(pts if sum(x*y for x,y in zip(n,dirn))>0 else pts[::-1],slot,col)

def panel(f,x0,x1,z0a,z0b,z1,d,col,slot):
    f.poly([(x0,-d,z0a),(x1,-d,z0b),(x1,-d,z1),(x0,-d,z1)],slot,col)

def side(f,L,lod,ha,hb,slots,door=None,stair=None):
    """ha, hb: height of the glazed base at x=0 and x=L. slots: (x, tiers) with tiers 'u', 'l' or 'ul'."""
    base=lambda x:ha+(hb-ha)*x/L
    cuts=sorted({0,L,*[c for x,t in slots for c in (x-.17,x+.17)]})
    for a,b in zip(cuts,cuts[1:]):
        mid=(a+b)/2;slot=next((t for x,t in slots if abs(x-mid)<.1),None)
        n=1 if slot or lod else max(1,round((b-a)/1.15));w=(b-a)/n
        for i in range(n):
            x0,x1=a+i*w,a+(i+1)*w;col=PANEL[int(x0*1.7)%3] if not lod else PANEL[0]
            for tier,lo0,lo1,hi in (('l',base(x0),base(x1),JZ),('u',JZ,JZ,H)):
                if slot and tier in slot:
                    d=0 if lod else -.1
                    panel(f,x0,x1,lo0,lo1,hi,d if not lod else .02,CHAN,'glass')
                    if not lod:
                        f.poly([(x0,0,lo0),(x0,.1,lo0),(x0,.1,hi),(x0,0,hi)],'metal',JOINT)
                        f.poly([(x1,.1,lo1),(x1,0,lo1),(x1,0,hi),(x1,.1,hi)],'metal',JOINT)
                        f.poly([(x0,0,lo0),(x1,0,lo1),(x1,.1,lo1),(x0,.1,lo0)],'metal',JOINT)
                else:panel(f,x0,x1,lo0,lo1,hi,0,col,'metal_panel')
            if i and not lod:
                q(f,x0-.012,x0+.012,max(base(x0-.012),base(x0+.012))+.02,JZ-.04,.012,JOINT,'metal')
                q(f,x0-.012,x0+.012,JZ+.04,H-.02,.012,JOINT,'metal')
    if not lod:
        q(f,0,L,JZ-.03,JZ+.03,.02,JOINT,'metal')
        bx(f,0,L,-.1,.05,H-.02,H+.07,CAP,'metal','lr')
    # soffit under the panels and the glazing set back .18
    dp=.18;gaps=[door] if door else []
    n=max(1,round(L/1.45));w=L/n
    xs=sorted({0,L,*[i*w for i in range(1,n) if not any(g[0]-.3<i*w<g[1]+.3 for g in gaps)],*[c for g in gaps for c in g]})
    for i,(a,b) in enumerate(zip(xs,xs[1:])):
        if door and a>=door[0]-.01 and b<=door[1]+.01:continue
        za,zb=base(a),base(b)
        col=GL[(i*3)%4]
        low=min(za,zb)-.25
        if lod:panel(f,a,b,-.8,-.8,0,0,CONC,'concrete')
        if lod:f.poly([(a,0,0),(b,0,0),(b,0,zb),(a,0,za)],'glass',col);continue
        f.poly([(a,dp,Z0),(b,dp,Z0),(b,dp,zb),(a,dp,za)],'glass',col)
        # pipes and machines seen through the glass: narrow uprights and a few low teal shapes
        for k,(t,wd,zk) in enumerate(((.22,.16,1.0),(.66,.11,.72))):
            if (i*7+k*3)%5<3:
                x=a+(b-a)*t;q(f,x,x+wd,Z0,Z0+(low-Z0)*zk*(1,.8,.93)[(i+k)%3],-dp+.012,PIPES[(i+k)%4],'glass')
        if i%3==1:q(f,a+.1,b-.1,Z0+.15,min(1.5,low),-dp+.02,'#3f6c68','glass')
        if low>2.6 and i%4<2:q(f,a,b,2.6,2.78,-dp+.026,PIPES[i%2],'glass')
        f.poly([(a,dp,za),(b,dp,zb),(b,0,zb),(a,0,za)],'metal',FRAME)
    if lod:return
    for x in xs:
        x0,x1=max(x-.035,0),min(x+.035,L);bx(f,x0,x1,-dp+.001,-.07,Z0,base(x)-.06,FRAME,'metal','b')
    for a,b in zip(xs,xs[1:]):
        if door and a>=door[0]-.01 and b<=door[1]+.01:continue
        for z in (2.35,):
            if min(base(a),base(b))>z+.5:bx(f,a+.035,b-.035,-dp+.001,-.11,z-.03,z+.03,FRAME,'metal','blr')
        bx(f,a,b,-dp-.02,.02,-.8,Z0,CONC,'concrete','d')
    if stair:
        x0,x1=stair;x1=min(x1,x0+3.6);d=-dp+.02;z=Z0+.05;flip=False
        top=min(base(x0),base(x1))-.15
        while z+1.5<top+.2:
            d+=.016;z1=min(z+1.45,top);xa,xb=(x1,x0+.5) if flip else (x0+.5,x1-.0)
            for dz,th,dd in ((0,.26,0),(1.0,.05,.012)):
                pts=[(xa,-d-dd,z+dz),(xb,-d-dd,z1+dz),(xb,-d-dd,z1+dz+th),(xa,-d-dd,z+dz+th)]
                if max(z,z1)+dz+th<top+.1:f.poly(pts if xb>xa else pts[::-1],'paint',YELLOW)
            for k in range(5):
                t=k/4;x=xa+(xb-xa)*t;zz=z+(z1-z)*t
                if zz+1.05<top:q(f,x-.02,x+.02,zz+.26,zz+1.0,d+.005,YELLOW,'paint')
            lo,hi=(xb,xb+.5) if xb>xa else (xb-.5,xb)
            q(f,max(x0,lo),min(x1,hi),z1,z1+.26,d+.02,YELLOW,'paint')
            z=z1;flip=not flip
    if door:
        x0,x1=door;top=base((x0+x1)/2)-.35;deep=2.6
        for p in ([(x0+.012,0,-.8),(x0+.012,deep,-.8),(x0+.012,deep,top),(x0+.012,0,top)],[(x1-.012,deep,-.8),(x1-.012,0,-.8),(x1-.012,0,top),(x1-.012,deep,top)]):f.poly(p,'metal',STEEL)
        f.poly([(x0,deep,top),(x1,deep,top),(x1,0,top),(x0,0,top)],'metal',DARK)
        f.poly([(x0,0,.02),(x1,0,.02),(x1,deep,.02),(x0,deep,.02)],'concrete','#7e7e7a')
        q(f,x0,x1,.02,top,-deep,DARK,'metal')
        f.poly([(x0,0,top),(x1,0,top),(x1,0,base(x1)),(x0,0,base(x0))],'metal',FRAME)
        for k,(c,x) in enumerate((('#3f6d55',.12),('#35628a',.2),('#35628a',.55),('#3f6d55',.66),('#35628a',.9))):
            xx=x0+(x1-x0)*x;f.tube((xx,deep-.35,.02),(xx,deep-.35,top-.05),.19,n=8,slot='paint',color=c,caps=False)
        f.tube((x0,deep-.7,3.2),(x1,deep-.7,3.2),.17,n=8,slot='paint',color='#3f6d55',caps=False)
        f.tube((x0+.4,.5,top-.35),(x0+.4,deep-.1,top-.35),.11,n=6,slot='paint',color=YELLOW,caps=False)
        f.tube((x1-2.9,deep-.85,.95),(x1-.5,deep-.85,.95),.6,n=12,slot='paint',color='#3f6c68')
        for xx in (x1-2.6,x1-.9):bx(f,xx,xx+.3,.5-deep,1.2-deep,.02,.5,'#33514e','paint','d')
        for k in range(3):f.tube((x0+1.0+k*.62,deep-1.1,.02),(x0+1.0+k*.62,deep-1.1,.95),.28,n=10,slot='paint',color='#2f5a8c')
        for xx in (x0-.25,x0+.25,x1-.25,x1+.25):f.tube((xx,-.55,-.3),(xx,-.55,1.05),.1,n=8,slot='paint',color=YELLOW)
        # glass canopy on steel arms
        a,b=x0-.6,x1+.6;zc=top+.12;D=1.9
        for p,col in (([(a,-D,zc+.34),(b,-D,zc+.34),(b,0,zc+.12),(a,0,zc+.12)],GL[3]),([(a,0,zc+.08),(b,0,zc+.08),(b,-D,zc+.3),(a,-D,zc+.3)],GL[1])):f.poly(p,'glass',col)
        f.tube((a,-D,zc+.32),(b,-D,zc+.32),.07,n=6,slot='metal',color=CAP)
        n=6
        for i in range(n+1):
            xx=a+(b-a)*i/n
            f.tube((xx,-.02,zc+.06),(xx,-D,zc+.3),.05,n=4,slot='metal',color=CAP,caps=False)
            if i in (0,n):f.tube((xx,-D*.85,zc+.34),(xx,-.02,zc+1.2),.025,n=4,slot='metal',color=STEEL,caps=False)
        bx(f,x1+.55,x1+.8,.001,.09,1.2,1.75,'#8a3b34','paint','b')

def walls(m,lod):
    W=16.04
    def west(f,L):
        s=[(L*t,'ul') for t in (.058,.276,.372,.435,.594,.691,.751,.909)]
        side(f,L,lod,4.6,2.0,s,stair=(1.0,4.6))
    face(m,TL,BL,west)
    def north(f,L):
        s=[(L*.13,'ul'),(L*.33,'ul'),(L*.47,'ul'),(L*.86,'ul')]
        side(f,L,lod,4.6,4.6,s,door=(3.6,11.0),stair=(12.0,L-.6))
    face(m,TR,TL,north)
    def east(f,L):
        s=[(L*t,'ul') for t in (.09,.24,.41,.55,.73,.87)]
        side(f,L,lod,2.0,4.6,s)
    face(m,BR,TR,east)
    def south(f,L):
        side(f,L,lod,2.0,2.0,[(L*.16,'ul'),(L*.55,'u'),(L*.68,'ul'),(L*.87,'l')])
    face(m,BL,BR,south)

def roof(m,lod):
    O=[BL,BR,TR,TL]
    I=[(-8.75,-16.8),(5.45,-23.13),(5.45,15.63),(-8.75,21.95)]           # the screen wall is thick: ledges inside its face
    up(m,[(*p,8.8) for p in I],'roof_membrane',ROOF)
    for i in range(4):                                             # inner face of the screen wall
        a,b=I[i],I[(i+1)%4];d=(b[0]-a[0],b[1]-a[1])
        up(m,[(*a,8.8),(*b,8.8),(*b,H),(*a,H)],'metal_panel','#9da2a4',(-d[1],d[0],0))
        up(m,[(*O[i],H),(*O[(i+1)%4],H),(*b,H),(*a,H)],'metal',CAP)       # top of the thick screen wall
    # raised equipment deck, 11.2, with a low pit near the south end
    S=lambda u:-16.8-(u+8.75)*.445                               # inner face of the south and north walls
    N=lambda u:21.95-(u+8.75)*.445
    parts=([(-7.4,S(-7.4)),(-4.0,S(-4.0)),(-4.0,N(-4.0)),(-7.4,N(-7.4))],
           [(-4.0,-17.8),(.5,-17.8),(.5,17.0),(-4.0,17.0)],
           [(.5,S(.5)),(1.5,S(1.5)),(1.5,17.0),(.5,17.0)],
           [(1.5,S(1.5)),(5.05,S(5.05)),(5.05,N(5.05)),(1.5,N(1.5))])
    for D in parts:
        up(m,[(*p,11.2) for p in D],'roof_membrane','#94979a')
    ring=[(-7.4,S(-7.4)),(-4.0,S(-4.0)),(-4.0,-17.8),(.5,-17.8),(.5,S(.5)),(5.05,S(5.05)),(5.05,N(5.05)),(1.5,N(1.5)),(1.5,17.0),(-4.0,17.0),(-4.0,N(-4.0)),(-7.4,N(-7.4))]
    for a,b in zip(ring,ring[1:]+ring[:1]):
        d=(b[0]-a[0],b[1]-a[1])
        up(m,[(*a,8.8),(*b,8.8),(*b,11.2),(*a,11.2)],'metal',STEEL,(d[1],-d[0],0))
    if lod:return
    for x0,x1,y0,y1,h in ((-4.6,-2.2,11.6,14.0,.5),(0,2.6,10.2,11.6,.35),(1.2,3.4,13.0,14.6,.75)):
        m.box(x0,x1,y0,y1,11.2,11.2+h,'metal','#b4b6b2','d')
    for k in range(9):                                             # grating bars beside the towers
        x=-7.15+k*.14;m.box(x,x+.06,-15.6,9.0,11.2,11.26,'metal',STEEL,'d')

def rail(m,pts,z):
    for a,b in zip(pts,pts[1:]):
        for h in (1.1,.6):m.tube((*a,z+h),(*b,z+h),.035,n=4,slot='metal',color=CAP,caps=False)
        n=max(1,round(math.dist(a,b)/1.4))
        for i in range(n):
            p=(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n);m.tube((*p,z),(*p,z+1.12),.035,n=4,slot='metal',color=CAP,caps=False)

def fan(m,lod,x,y,r,z0,z1):
    n=10 if lod else 24
    m.lathe([(r*(1.22 if r>2 else 1.0),z0),(r*1.04,z0+(z1-z0)*.7),(r*.98,z1)],n=n,center=(x,y),slot='metal',color='#aeb2b0')
    ring=lambda rr,z:[(x+rr*math.cos(2*math.pi*i/n),y+rr*math.sin(2*math.pi*i/n),z) for i in range(n)]
    up(m,ring(r*.9,z1-.4),'metal',DARK)
    if lod:return
    m.lathe([(r*.98,z1),(r*1.03,z1+.08),(r*.93,z1+.08),(r*.9,z1-.4)],n=n,center=(x,y),slot='metal',color=CAP)
    for i in range(9):
        a=2*math.pi*i/9
        P=lambda rr,da,dz:(x+rr*math.cos(a+da),y+rr*math.sin(a+da),z1-.3+dz)
        up(m,[P(r*.18,-.3,-.05),P(r*.86,-.17,-.09),P(r*.86,.17,.09),P(r*.18,.3,.05)],'metal',FAN)
    m.lathe([(r*.2,z1-.45),(r*.17,z1-.12),(0,z1-.05)],n=12,center=(x,y),slot='metal',color=FAN)

def towers(m,lod):
    u0,u1,v0,v1=-5.7,3.5,-16.4,8.4
    zl,zt=13.4,18.55
    m.box(u0+.5,u1-.5,v0+.4,v1-.4,11.2,zl,'metal',DARK,'du')       # shadowed basin under the casing
    m.box(u0,u1,v0,-1.6,zl,zt,'metal',LOUV,'');m.box(u0,u1,1.0,v1,zl,zt,'metal',LOUV,'')
    m.box(u0,-2.2,-1.6,1.0,zl,zt,'metal',LOUV,'fb');m.box(.6,u1,-1.6,1.0,zl,zt,'metal',LOUV,'fb')
    m.box(-2.2,.6,-1.6,1.0,zl,17.4,'metal',DARK,'lrfbd')
    for y in (4.9,-5.2,-12.5):
        fan(m,lod,-1.3,y,3.05,zt,19.95)
    m.box(-6.5,u0-.02,v0,v1,13.05,13.2,'metal',STEEL,'')            # walkway along the casing
    if not lod:rail(m,[(-6.45,v0+.05),(-6.45,v1-.05)],13.2)
    # winter tower at the south end
    m.box(.9,4.6,-20.4,-17.2,11.2,12.3,'metal',DARK,'du');m.box(.7,4.9,-20.9,-17.1,12.3,15.25,'metal',LOUV,'')
    fan(m,lod,2.75,-19.0,1.45,15.28,15.75)
    if lod:return
    ys=[v0+(v1-v0)*i/8 for i in range(9)]
    for x in (u0+.06,u1-.06):                                      # open steel frame
        for i,y in enumerate(ys):
            m.tube((x,y,11.2),(x,y,zl),.09,n=4,slot='metal',color=STEEL,caps=False)
            if i<8:m.tube((x,y,11.25),(x,ys[i+1],zl-.05),.05,n=4,slot='metal',color=STEEL,caps=False) if i%2==0 else m.tube((x,y,zl-.05),(x,ys[i+1],11.25),.05,n=4,slot='metal',color=STEEL,caps=False)
    z=zl+.2
    while z<zt-.15:                                                # louvre blades
        for x0,x1 in ((u0-.07,u0),(u1,u1+.07)):m.box(x0,x1,v0+.05,v1-.05,z,z+.09,'metal','#a2a8aa','')
        for y0,y1 in ((v0-.07,v0),(v1,v1+.07)):m.box(u0+.05,u1-.05,y0,y1,z,z+.09,'metal','#a2a8aa','')
        z+=.26
    for y in (-.9,-9.2):
        for x0,x1 in ((u0-.09,u0+.01),(u1-.01,u1+.09)):m.box(x0,x1,y-.12,y+.12,zl,zt,'metal',STEEL,'')
    rail(m,[(u0+.1,v0+.1),(u1-.1,v0+.1),(u1-.1,v1-.1),(u0+.1,v1-.1),(u0+.1,v0+.1)],zt)
    for x0,x1 in ((-4.6,-3.4),(1.4,2.6)):m.box(x0,x1,-1.5,-.2,zt,zt+.7,'metal','#9a9e9c','d')
    for dx in (-.25,.25):m.tube((u1+.14,v1-2+dx,11.2),(u1+.14,v1-2+dx,zt+1.1),.035,n=4,slot='metal',color=YELLOW,caps=False)
    z=11.5
    while z<zt+1:m.tube((u1+.14,v1-2.25,z),(u1+.14,v1-1.75,z),.02,n=4,slot='metal',color=YELLOW,caps=False);z+=.35

def draw(m,b,lod,pieces):
    walls(m,lod);roof(m,lod);towers(m,lod)

draw.angle=24.0
build=turned(draw)
