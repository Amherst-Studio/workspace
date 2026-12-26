"""The plaza building with Tandem Bagel Co. at its north end, Russell Street (Route 9), Hadley (ma-111000_899719).

MEASURED  Footprint ring and the 2015 laser scan, in a frame turned 15 degrees: long roof ridge 8.72 at pitch .42, west eave near 5;
          east side cut by cross roofs (ridges 6.4, valleys 5.36, about 7.7 m apart) with a level piece at the north-east; four
          rounded dormers in the valleys; two boxes on the ridge; lean-to porch roof (about 4.2 to 3.15) across the north end with a
          gable over the door (4.65); low flat wing at the south-west corner.
FOUND     Looked at only, no pixel used: the cafe's own pictures of the north end (joe.coffee page): pale blue clapboards, white rake
          boards, the sign board "CAFE & BAKERY / TANDEM / Bagel Co." with a lamp on each side below it, porch on slim white posts,
          white entrance gable over white French doors, rows of small-paned windows. MassGIS aerials 2021 and 2025: dark grey roof,
          cross roofs, two walks with canopies on the east side. A 2019 newspaper report puts the cafe in the former Sears store.
INFERRED  The front is the north end toward Route 9; the other tenants enter from the east.
MADE UP   Every door and window on the east, south and west sides, their canopies' posts, the dormer windows, units and the planters.
"""
import math,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_hadley_route9_middle_safety import turned,face,q,bx,gwall,windows,holes_of,doorway,slab,band,downpipe_,lamp
from letters import sign

NAME='cloud_hadley_route9_middle_bagel';IDS=['ma-111000_899719']
SID='#c0ccd1';SID2='#b9c5ca';TRIM='#dcddd8';ROOF='#5f6062';DARK='#4b4d50';CONC='#9b988f';FOOT=-1.1
RED='#8c2f37';TEAL='#1f7580';CREAM='#e4e3da'
UC,ZR,K=-5.3,8.72,.42
def zm(u):return ZR-K*abs(u-UC)
UW,UE,VN,VS=-13.7,14.2,17.7,-20.9
ZHI,ZLO=6.4,5.36
RIDGES=[-17.25,-9.5,-1.8,5.9,13.6];VALS=[VS,-13.35,-5.65,2.05,9.75]
def uint(z):return UC+(ZR-z)/K

def wall(m,p0,p1,top,wins,lod,doors=(),color=SID,extra=None,corners=True,pipes=()):
    def fn(f,L):
        out=top(L) if callable(top) else [(L,top),(0,top)]
        gwall(f,[(0,FOOT),(L,FOOT),*out],color,holes_of(wins)+[(x-w/2,x+w/2,0,z) for x,w,z,n in doors])
        windows(f,color,wins,lod,trim=TRIM,frame=TRIM,depth=.12)
        for x,w,z,n in doors:doorway(f,x,w,0,z,lod,.18,frame=TRIM,leaves=n,trim=TRIM,color=color)
        if extra:extra(f,L)
        if lod:return
        t=.2
        for a,b in sorted([(x-w/2-.14,x+w/2+.14) for x,w,z,n in doors])+[(L-.2,L)]:
            if a-t>.1:bx(f,t,a,0,.035,FOOT,.16,CONC,'concrete','b')
            t=max(t,b)
        if corners:
            bx(f,0,.16,0,.045,FOOT,out[-1][1]-.02,TRIM,'wood','b');bx(f,L-.16,L,0,.045,FOOT,out[0][1]-.02,TRIM,'wood','b')
        for x,z in pipes:downpipe_(f,x,z)
    face(m,p0,p1,fn)

def pane(x,z0=.75,z1=2.15,w=.98):return (x,w,z0,z1,2,2)

def north(m,lod):
    """The cafe front."""
    c=UE-UC                                             # x of the ridge along this wall
    def top(L):
        return [(L,zm(UW)),(c,ZR-.04),(UE-uint(6.34),6.3),(UE-9.0,6.3),(0,ZLO-.04)]
    offs=[2.15,3.35,4.55,5.75,6.95,8.15]
    wins=[pane(c+s*o) for o in offs for s in (1,-1) if .7<c+s*o<L_N-.6]+[pane(c-o) for o in (9.35,10.55,11.75,12.95,14.15,15.35,16.55,17.75) if c-o>.7]
    def ex(f,L):
        # sign board
        x0,x1,z0,z1=c-1.65,c+1.65,5.02,6.42
        bx(f,x0,x1,0,.07,z0,z1,TEAL,'paint','b');q(f,x0+.07,x1-.07,z0+.07,z1-.07,.078,CREAM,'paint')
        sign(f,'CAFE & BAKERY',c,-.086,6.04,.17,0,.008,'paint','#2c3b45',lod=lod)
        sign(f,'TANDEM',c,-.086,5.45,.5,0,.012,'paint',RED,lod=lod)
        sign(f,'Bagel Co.',c+.15,-.104,5.14,.27,0,.008,'paint',TEAL,style='serif',lod=lod)
        if lod:return
        for l in (-.975,0):                             # glazing bars of the two French doors
            for k in (1,2):bx(f,c+l+.09+k*.265-.012,c+l+.09+k*.265+.012,-.18,-.165,.25,2.04,TRIM,'wood','b')
            for z in (.62,1.33,1.69):bx(f,c+l+.09,c+l+.885,-.18,-.168,z-.012,z+.012,TRIM,'wood','b')
        for x in (c-1.15,c+1.15):
            bx(f,x-.11,x+.11,0,.14,4.74,4.87,'#2e3032','metal','b');q(f,x-.07,x+.07,4.73,4.74,.141,'#e8e2c4','paint')
        for s in (-1.45,1.45):bx(f,c+s-.14,c+s+.14,0,.04,1.25,1.6,'#8d3a34' if s>0 else '#3a3d40','paint','b')
    wall(m,(UE,VN),(UW,VN),top,wins,lod,doors=[(c,1.95,2.2,2)],extra=ex)
    # porch roof across the end, its posts and walk
    z1,z0,v1=4.22,3.13,21.45
    slab(m,[(UW-.15,VN,z1),(UE+.15,VN,z1),(UE+.15,v1,z0),(UW-.15,v1,z0)],'roof_asphalt',ROOF,.12,TRIM,lod)
    band(m,(UW-.15,v1,z0),(UE+.15,v1,z0),.2);band(m,(UW-.15,VN,z1),(UW-.15,v1,z0),.18);band(m,(UE+.15,v1,z0),(UE+.15,VN,z1),.18)
    # gable over the door
    a,b,zg,ze,vg=UC-3.65,UC+3.65,4.65,3.14,21.85
    slab(m,[(a,VN,ze),(UC,VN,zg),(UC,vg,zg),(a,vg,ze)],'roof_asphalt',ROOF,.1,TRIM,lod)
    slab(m,[(UC,VN,zg),(b,VN,ze),(b,vg,ze),(UC,vg,zg)],'roof_asphalt',ROOF,.1,TRIM,lod)
    m.poly([(b-.15,vg-.12,ze-.1),(a+.15,vg-.12,ze-.1),(UC,vg-.12,zg-.11)],'clapboard',CREAM)
    if lod:
        for u in (UC-3.15,UC+3.15):m.box(u-.07,u+.07,21.15,21.29,0,3.05,'wood',TRIM,'du')
        return
    band(m,(a,vg,ze),(UC,vg,zg),.22);band(m,(UC,vg,zg),(b,vg,ze),.22)
    m.box(a+.15,b-.15,vg-.2,vg-.06,ze-.36,ze-.1,'wood',TRIM,'')
    m.box(UW,UC-3.6,21.14,21.3,2.82,3.02,'wood',TRIM,'');m.box(UC+3.6,UE,21.14,21.3,2.82,3.02,'wood',TRIM,'')
    for o in (3.15,6.35,9.5,12.65,15.8,19.0):
        for u in ((UC+o,) if o>8.4 else (UC+o,UC-o)):
            if UW+.2<u<UE-.1:
                top_z=ze-.36 if o<3.6 else 2.82
                m.box(u-.07,u+.07,21.15,21.29,-.6,top_z,'wood',TRIM,'du');m.box(u-.11,u+.11,21.11,21.33,0,.14,'wood',TRIM,'d')
    m.box(UW,UE,VN,21.4,-.6,.025,'concrete',CONC,'d')
    m.box(UC-2.0,UC+2.0,21.4,23.2,-.6,.018,'concrete',CONC,'d')
    for s in (-1.35,1.35):
        m.tube((UC+s,VN+.4,.02),(UC+s,VN+.4,.45),.24,n=10,slot='paint',color='#5a3f30');m.tube((UC+s,VN+.4,.45),(UC+s,VN+.4,.62),.3,n=8,slot='paint',color='#4d6b3a')
    for u in (3.2,6.8):
        m.tube((u,19.6,.02),(u,19.6,.72),.035,n=5,slot='metal',color='#2f3235',caps=False);m.tube((u,19.6,.72),(u,19.6,.75),.4,n=10,slot='metal',color='#2f3235')
        for s in (-.65,.65):
            m.box(u+s-.2,u+s+.2,19.4,19.8,.43,.47,'metal','#2f3235','');x=u+s+(.16 if s>0 else -.2)
            m.box(x,x+.04,19.4,19.8,.47,.92,'metal','#2f3235','')
            for dx in (-.17,.17):
                for dy in (-.17,.17):m.tube((u+s+dx,19.6+dy,0),(u+s+dx,19.6+dy,.43),.016,n=4,slot='metal',color='#2f3235',caps=False)
L_N=UE-UW

def south(m,lod):
    def top(L):return [(L,ZLO+.04),(uint(ZLO+.04)-UW,ZLO+.04),(UC-UW,ZR-.04),(0,zm(UW))]
    wins=[pane(x) for x in (2.4,5.0,10.4,13.0,18.6,21.2,23.8)]+[pane(x,3.3,4.5) for x in (2.4,5.0,7.6,10.4,13.0)]
    wall(m,(UW,VS),(UE,VS),top,wins,lod,doors=[(7.8,1.8,2.3,2),(16.0,1.1,2.3,1)],color=SID2)

def east(m,lod):
    def top(L):
        pts=[(0,ZLO+.04)]
        for i,r in enumerate(RIDGES):
            pts.append((r-VS,ZHI-.04))
            pts.append(((VALS[i+1] if i<4 else VN)-VS,ZLO-.04))
        return pts[::-1]
    wins=[];doors=[]
    for r in RIDGES:
        x=r-VS
        wins+=[pane(x-1.45,3.35,4.65,1.1),pane(x+1.45,3.35,4.65,1.1),pane(x-1.7,.8,2.3,1.5),pane(x+1.7,.8,2.3,1.5)]
        doors.append((x,1.05,2.3,1))
    wall(m,(UE,VS),(UE,VN),top,wins,lod,doors=doors,color=SID2,corners=True,pipes=[(VALS[i]-VS,ZLO-.15) for i in (1,2,3,4)])
    for v in (-5.65,9.75):
        slab(m,[(UE,v-1.6,3.05),(UE+2.3,v-1.6,2.8),(UE+2.3,v+1.6,2.8),(UE,v+1.6,3.05)],'roof_asphalt',DARK,.12,TRIM,lod)
        for s in (-1.45,1.45):m.box(UE+2.05,UE+2.19,v+s-.07,v+s+.07,-.6,2.68,'wood',TRIM,'du')
        if not lod:m.box(UE,UE+3.4,v-1.0,v+1.0,-.6,.02,'concrete',CONC,'d')

def west(m,lod):
    L=VN+15.5
    wins=[pane(x,3.2,4.4) for x in (3.0,7.0,19.0,23.0,29.0)]+[pane(x) for x in (2.0,4.4,6.8,27.0,29.4)]
    wall(m,(UW,VN),(UW,-15.5),zm(UW),wins,lod,doors=[(11.0,1.1,2.3,1),(16.0,1.9,2.5,2),(24.0,1.1,2.3,1)],pipes=[(.45,4.7),(20.5,4.7),(L-.4,4.7)])
    wall(m,(UW,-15.5),(-17.5,-15.5),4.6,[],lod)
    wall(m,(-17.5,-15.5),(-17.5,VS),4.6,[pane(2.7,.9,2.2)],lod)
    wall(m,(-17.5,VS),(UW,VS),4.6,[],lod,doors=[(1.9,1.1,2.3,1)])
    m.poly([(-17.5,VS,4.55),(UW,VS,4.55),(UW,-15.5,4.55),(-17.5,-15.5,4.55)],'roof_membrane','#6d6b68')
    # steps down to the lower ground on the back and at the corner
    for v in (6.7,1.7,-6.3):m.box(UW-.9,UW,v-1.1,v+1.1,-.7,.012,'concrete',CONC,'d')
    m.box(-16.5,-14.7,VS-.9,VS,-.7,-.24,'concrete',CONC,'d');m.box(-16.5,-14.7,VS-.45,VS,-.24,.012,'concrete',CONC,'d')
    if lod:return
    for a,b in (((UW,-15.5),(-17.5,-15.5)),((-17.5,-15.5),(-17.5,VS)),((-17.5,VS),(UW,VS))):
        face(m,a,b,lambda f,L:bx(f,0,L,-.2,.05,4.6,4.72,TRIM,'metal',''))
    for v in (-8.0,-3.0,6.0):
        m.box(UW-1.35,UW-.35,v-.6,v+.6,-.3,1.05,'metal_panel','#a3a6a1','d');m.tube((UW-.85,v,1.05),(UW-.85,v,1.1),.36,n=10,slot='metal',color='#54585a')

def roofs(m,lod):
    s='roof_asphalt'
    a,b=VS-.25,VN+.25
    # west slope
    uw=UW-.45
    slab(m,[(uw,a,zm(uw)),(UC,a,ZR),(UC,b,ZR),(uw,b,zm(uw))],s,ROOF,.13,TRIM,lod)
    band(m,(uw,b,zm(uw)),(uw,a,zm(uw)),.2)
    # east slope down to the zigzag of the cross roofs
    zig=[(uint(ZLO),a,ZLO)]
    for i,r in enumerate(RIDGES):
        zig.append((uint(ZHI),r,ZHI))
        zig.append((uint(ZLO),VALS[i+1],ZLO) if i<4 else (uint(6.34),VN,6.34))
    for p,qq in zip(zig,zig[1:]):
        m.poly([(UC,p[1],ZR),p,qq,(UC,qq[1],ZR)],s,ROOF)
    m.poly([(UC,VN,ZR),(uint(6.34),VN,6.34),(uint(6.34),b,6.34),(UC,b,ZR)],s,ROOF)
    ue=UE+.3
    for i,r in enumerate(RIDGES):
        vs=a if i==0 else VALS[i];vn=VALS[i+1] if i<4 else VN
        slab(m,[(uint(ZLO),vs,ZLO),(ue,vs,ZLO),(ue,r,ZHI),(uint(ZHI),r,ZHI)],s,ROOF,.1,TRIM,lod)
        if i<4:
            slab(m,[(uint(ZHI),r,ZHI),(ue,r,ZHI),(ue,vn,ZLO),(uint(ZLO),vn,ZLO)],s,ROOF,.1,TRIM,lod)
            band(m,(ue,vs,ZLO),(ue,r,ZHI),.18);band(m,(ue,r,ZHI),(ue,vn,ZLO),.18)
        else:
            # the level piece at the north-east corner and the fall to the corner
            vt=VN+.05
            m.poly([(uint(ZHI),r,ZHI),(9.0,r,ZHI),(9.0,vt,6.34),(uint(6.34),vt,6.34)],s,ROOF)
            m.poly([(9.0,r,ZHI),(ue,r,ZHI),(9.0,vt,6.34)],s,ROOF)
            m.poly([(ue,r,ZHI),(ue,vt,ZLO),(9.0,vt,6.34)],s,ROOF)
            band(m,(ue,vs,ZLO),(ue,r,ZHI),.18);band(m,(ue,r,ZHI),(ue,vt,ZLO),.18)
            band(m,(ue,vt,ZLO),(9.0,vt,6.34),.18);band(m,(9.0,vt,6.34),(uint(6.34),vt,6.34),.18)
    # rake boards of the two gable ends
    for v,o in ((b,1),(a,-1)):
        p=[(uw,v,zm(uw)),(UC,v,ZR)]
        e=(uint(6.34),v,6.34) if o>0 else (uint(ZLO),v,ZLO)
        if o>0:band(m,p[1],p[0],.3);band(m,e,p[1],.3)
        else:band(m,p[0],p[1],.3);band(m,p[1],e,.3)
    if not lod:m.tube((UC,a+.15,ZR-.05),(UC,b-.15,ZR-.05),.09,n=4,slot=s,color=DARK,caps=False)
    for v in (-9.9,5.2):
        m.box(UC-.55,UC+.55,v-.8,v+.8,8.3,10.05,'clapboard',SID2,'d')
        if not lod:m.box(UC-.65,UC+.65,v-.9,v+.9,10.05,10.14,'metal','#6a6d70','')
    dormers(m,lod)

def dormers(m,lod):
    n=2 if lod else 6;uf,hw=.9,1.2
    for vc in VALS[1:]:
        arc=[(vc-hw*math.cos(math.pi*i/n),7.72+.55*math.sin(math.pi*i/n)) for i in range(n+1)]
        back=lambda z:uint(z)
        for (va,za),(vb,zb) in zip(arc,arc[1:]):
            m.poly([(uf+.12,va,za),(uf+.12,vb,zb),(back(zb),vb,zb),(back(za),va,za)][::-1],'metal','#8d9092')
        base=zm(uf)-.05
        m.poly([(uf,vc-hw,base),(uf,vc+hw,base),*[(uf,v,z) for v,z in arc[::-1]]],'clapboard',CREAM)
        for s in (-1,1):
            P=[(uf,vc+s*hw,base),(uf,vc+s*hw,7.72),(back(7.72),vc+s*hw,7.72)]
            m.poly(P if s<0 else P[::-1],'clapboard',CREAM)
        if not lod:m.poly([(uf+.01,vc-.5,6.55),(uf+.01,vc+.5,6.55),(uf+.01,vc+.5,7.5),(uf+.01,vc-.5,7.5)],'glass','#2c3940')

def draw(m,b,lod,pieces):north(m,lod);south(m,lod);east(m,lod);west(m,lod);roofs(m,lod)
draw.angle=15.0
build=turned(draw)
