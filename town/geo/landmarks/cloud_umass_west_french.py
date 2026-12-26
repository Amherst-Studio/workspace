"""French Hall, UMass Amherst (toa-10742; the record calls it "French Hall Greenhouses", but the outline is the hall itself):
a two-storey Georgian Revival brick hall of 1909 to 1918 with a broad hip roof, a pediment over the door and a low east wing.

MEASURED (2015 public laser scan): hip roof with ridge at 14.2 m and eaves at about 10.5 m, three hip dormers on the east
 slope and one on the south, two ventilators to 15 m, the pediment gable to the west, the east wing's hip roof (5.3 to
 7.3 m), the small gabled porch on the east side.
MEASURED (record): outline.
FOUND (The Historic Campus of UMass Amherst, ArcGIS story map, photograph "French Hall, 1918" from Special Collections and
 University Archives; University of Massachusetts Amherst Libraries, YouMass wiki pages on French Hall and its greenhouses,
 read as search-result text; MassGIS aerials 2019 to 2025): brick, window groups of two and three sashes, cream panels
 between the storeys, stair windows with two small windows below, pediment with modillions over the middle, door with a
 curved pediment, steps, stone water table over a basement with windows, broad eaves, downpipes; the greenhouses are a
 separate range east of the hall, joined to it by the one-storey brick wing.
INFERRED: heights and places scaled from the 1918 photograph, the north end after the south end.
MADE UP: the colours (the photograph is black and white), the east side's windows and doors, lamps, rails.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mesh import Mesh
from old_campus_common import face,q,bx,offset,turned

NAME='cloud_umass_west_french';IDS=['toa-10742'];SEAT={'toa-10742':-.72}
BRICK='#99584a';BRICK2='#905244';TRIM='#d6d1c1';TRIM2='#c6c0b0';STONE='#aaa596';GRANITE='#8c8880';SLATE='#6b6668';SLATE2='#625e61'
GL=('#2c3a41','#36474f','#304048','#42525a');DOORC='#3f4a42';IRON='#2b2d2e';PIPE='#56595a';CONC='#a39e93'
UW,UE,VS,VN=-9.26,5.97,-21.24,18.15
VC=-1.55;PV0,PV1=VC-3.8,VC+3.8;UP=UW-.28
EZ=10.55;K=.47;RZ=14.15
G=(2.4,5.2);U=(6.7,9.55);BASE=1.9

def reveal(f,x0,x1,z0,z1,dp,slot,col):
    for p in ([(x0,dp,z1),(x1,dp,z1),(x1,0,z1),(x0,0,z1)],[(x0,0,z0),(x1,0,z0),(x1,dp,z0),(x0,dp,z0)],
              [(x0,dp,z0),(x0,dp,z1),(x0,0,z1),(x0,0,z0)],[(x1,0,z0),(x1,0,z1),(x1,dp,z1),(x1,dp,z0)]):f.poly(p,slot,col)

def sash(f,x0,x1,z0,z1,d):
    zm=(z0+z1)/2
    for a,b,c,e in ((x0,x0+.055,z0,z1),(x1-.055,x1,z0,z1),(x0+.055,x1-.055,z1-.055,z1),(x0+.055,x1-.055,z0,z0+.075),(x0+.055,x1-.055,zm-.03,zm+.03)):
        q(f,a,b,c,e,d,TRIM,'paint')
    for c,e in ((z0+.075,zm-.03),(zm+.03,z1-.055)):
        for i in (1,2):t=x0+(x1-x0)*i/3;q(f,t-.011,t+.011,c,e,d-.006,TRIM,'paint')
        t=(c+e)/2;q(f,x0+.055,x1-.055,t-.011,t+.011,d-.002,TRIM,'paint')

def window(f,o,col):
    """A group of n sashes between timber mullions, glass .18 behind the brick."""
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];n=o.get('n',1);dp=.18;h=int(abs(x0*7+z0*3))
    reveal(f,x0,x1,z0,z1,dp,'brick','#844b3f')
    w=(x1-x0)/n
    for i in range(n):
        a,b=x0+i*w,x0+(i+1)*w;q(f,a,b,z0,z1,-dp,GL[(h+i)%4],'glass')
        sash(f,a+(.05 if i else 0),b-(.05 if i<n-1 else 0),z0,z1,-dp+.025)
        if i:q(f,a-.05,a+.05,z0,z1,-dp+.06,TRIM,'paint')
    bx(f,x0-.08,x1+.08,0,.09,z0-.14,z0,STONE,'stone','b');q(f,x0-.05,x1+.05,z1,z1+.24,.015,'#874a3d')
    bx(f,(x0+x1)/2-.09,(x0+x1)/2+.09,0,.04,z1,z1+.26,STONE,'stone','b')

def door(f,o,col):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];dp=.3;zt=z0+2.12
    reveal(f,x0,x1,z0,z1,dp,'paint',TRIM2);q(f,x0,x1,z0,z1,-dp,'#1e2427','glass')
    n=2 if x1-x0>1.3 else 1;w=(x1-x0)/n;d=-dp+.05
    for i in range(n):
        a,b=x0+i*w+.012,x0+(i+1)*w-.012;s,t=a+.12,b-.12
        for c,e,g,h in ((a,s,z0+.02,zt),(t,b,z0+.02,zt),(s,t,z0+.02,z0+.95),(s,t,zt-.15,zt)):q(f,c,e,g,h,d,DOORC,'paint')
        q(f,s,t,z0+.95,zt-.15,d-.025,'#465458','glass');q(f,s+.04,t-.04,z0+.2,z0+.8,d+.012,'#4b574e','paint')
        m_=(s+t)/2;q(f,m_-.012,m_+.012,z0+.95,zt-.15,d-.012,DOORC,'paint')
        for z in (z0+1.3,z0+1.65):q(f,s,t,z-.012,z+.012,d-.008,DOORC,'paint')
        k=b-.09 if (i==0 and n==2) else a+.06
        bx(f,k,k+.035,d+.04,d+.075,z0+.95,z0+1.2,'#a89460','metal','')
        for z in (z0+.97,z0+1.16):bx(f,k,k+.035,d,d+.04,z,z+.03,'#a89460','metal','bf')
    if z1-zt>.2:
        q(f,x0,x1,zt,zt+.1,d+.02,TRIM,'paint');q(f,x0+.06,x1-.06,zt+.1,z1-.06,d-.02,GL[1],'glass')
        for i in range(1,6):t=x0+(x1-x0)*i/6;q(f,t-.012,t+.012,zt+.1,z1-.06,d,TRIM,'paint')

def wall(f,L,z0,z1,ops,lod,col=BRICK,slot='brick'):
    ops=[o for o in ops if o['z0']>z0 and o['x0']>.01 and o['x1']<L-.01 and o['z1']<z1]
    if lod:
        q(f,0,L,z0,z1,0,col,slot)
        for o in ops:q(f,o['x0'],o['x1'],o['z0'],o['z1'],.03,DOORC if o.get('door') else GL[0],'paint' if o.get('door') else 'glass')
        return
    cuts=sorted({0,L,*[o['x0'] for o in ops],*[o['x1'] for o in ops]})
    for a,b in zip(cuts,cuts[1:]):
        if b-a<.002:continue
        z=z0
        for o in sorted((o for o in ops if o['x0']<a+.001 and o['x1']>b-.001),key=lambda o:o['z0']):
            q(f,a,b,z,o['z0'],0,col,slot);z=max(z,o['z1'])
        q(f,a,b,z,z1,0,col,slot)
    for o in ops:(door if o.get('door') else window)(f,o,col)

def W(x,w,z0,z1,**k):return dict(x0=x-w/2,x1=x+w/2,z0=z0,z1=z1,**k)

def group(x,w,n):
    """A full bay: basement window, ground floor group, upper group."""
    return [W(x,w,*G,n=n),W(x,w,*U,n=n),W(x,min(w,1.9),.45,1.3,n=2)]

def panels(f,x,w):
    for s in (-1,1):
        a,b=sorted((x+s*.12,x+s*(w/2-.05)));bx(f,a,b,0,.035,5.72,6.34,TRIM2,'stone','b')

def base(f,a,e,lod,z0=-.6):
    """Water table of granite and its stone cap, from x=a to e."""
    if lod:return
    bx(f,a,e,0,.07,BASE,BASE+.2,STONE,'stone','b')

def lamp(f,x,z,d=.22):
    bx(f,x-.035,x+.035,0,d-.1,z+.2,z+.24,IRON,'metal','b')
    bx(f,x-.09,x+.09,d-.11,d+.07,z-.1,z+.18,'#e8dfb8','lit_glass','');bx(f,x-.12,x+.12,d-.14,d+.1,z+.18,z+.26,IRON,'metal','')

def downpipe(f,x,z0,z1):
    f.tube((x,-.11,z0),(x,-.11,z1-.35),.06,n=6,slot='metal',color=PIPE,caps=False)
    f.tube((x,-.11,z1-.35),(x,-.45,z1),.06,n=6,slot='metal',color=PIPE,caps=False)

def rail(m,pts,h=.95):
    for j,(a,b) in enumerate(zip(pts,pts[1:])):
        for k in (h,h*.55):m.tube((a[0],a[1],a[2]+k),(b[0],b[1],b[2]+k),.026,n=4,slot='metal',color=IRON,caps=False)
        n=max(1,round(math.dist(a[:2],b[:2])/1.1))
        for i in range(1 if j else 0,n+1):
            t=i/n;p=[a[c]+(b[c]-a[c])*t for c in range(3)];m.tube(p,(p[0],p[1],p[2]+h+.02),.03,n=4,slot='metal',color=IRON)

def up(m,pts,slot,col,dirn=(0,0,1)):
    n=[0,0,0]
    for i in range(len(pts)):
        a,b=pts[i],pts[(i+1)%len(pts)]
        n[0]+=a[1]*b[2]-a[2]*b[1];n[1]+=a[2]*b[0]-a[0]*b[2];n[2]+=a[0]*b[1]-a[1]*b[0]
    m.poly(pts if sum(x*y for x,y in zip(n,dirn))>0 else pts[::-1],slot,col)

def walls(m,lod):
    def run(p0,p1,fn):face(m,p0,p1,fn)
    zt=10.5
    # south end and north end: three window groups
    def end(f,L,flip):
        c=[(2.75,2.3,2),(L/2,3.3,3),(L-2.75,2.3,2)]
        wall(f,L,-.6,zt,[o for x,w,n in c for o in group(x,w,n)],lod)
        base(f,0,L,lod)
        if lod:return
        for x,w,n in c:panels(f,x,w)
        for x in (.22,L-.22):downpipe(f,x,-.1,10.1)
    for p0,p1 in (((UW,VS),(UE,VS)),((UE,VN),(UW,VN))):run(p0,p1,lambda f,L:end(f,L,0))
    # west front, in two halves; x = v_high - v
    for hi,lo,sg in ((VN,PV1,1),(PV0,VS,-1)):
        def fn(f,L,hi=hi,sg=sg):
            ops=[];xs=[]
            for off,w,n in ((6.55,3.0,3),(16.15,3.0,3)):
                x=hi-(VC+sg*off);ops+=group(x,w,n);xs.append((x,w))
            x=hi-(VC+sg*11.3)
            ops+=[W(x,2.0,5.75,9.55,n=2),W(x-.55,.62,2.55,4.2),W(x+.55,.62,2.55,4.2),W(x,1.6,.45,1.3,n=2)]
            wall(f,L,-.6,zt,ops,lod);base(f,0,L,lod)
            if lod:return
            for x,w in xs:panels(f,x,w)
            downpipe(f,L-.22 if hi!=VN else .22,-.1,10.1)
        run((UW,hi),(UW,lo),fn)
    def pav(f,L):
        x=L/2
        ops=[W(x,1.7,BASE+.05,4.85,door=True),W(x,2.0,6.75,9.45,n=2),W(x-2.3,.55,2.5,4.4),W(x+2.3,.55,2.5,4.4)]
        wall(f,L,-.6,zt,ops,lod);
        for a,e in ((0,x-1.55),(x+1.55,L)):base(f,a,e,lod)
        for s in (.2,L-.2):
            if not lod:downpipe(f,s,-.1,10.1)
        if lod:q(f,x-1.4,x+1.4,4.9,5.7,.25,TRIM,'paint');return
        for s in (-1,1):
            c=x+s*1.17;bx(f,c-.2,c+.2,0,.16,BASE,4.95,TRIM,'paint','bd');bx(f,c-.25,c+.25,0,.2,BASE,BASE+.3,STONE,'stone','bd')
            bx(f,c-.25,c+.25,0,.22,4.95,5.1,TRIM2,'paint','b')
        bx(f,x-1.45,x+1.45,0,.2,5.1,5.4,TRIM,'paint','b')
        # the curved, broken pediment with an urn in the gap
        for s in (-1,1):
            pts=[(x+s*(1.6-1.28*math.sin(math.pi/2*i/6)),5.4+.55*(1-math.cos(math.pi/2*i/6))+.06*math.sin(math.pi*i/6)) for i in range(7)]
            for (ax,az),(cx,cz) in zip(pts,pts[1:]):
                A=[(ax,-.34,az),(cx,-.34,cz),(cx,-.34,cz+.18),(ax,-.34,az+.18)];up(f,A,'paint',TRIM,(0,-1,0))
                up(f,[(ax,-.34,az+.18),(cx,-.34,cz+.18),(cx,0,cz+.18),(ax,0,az+.18)],'paint',TRIM2)
                up(f,[(ax,-.34,az),(cx,-.34,cz),(cx,0,cz),(ax,0,az)],'paint',TRIM2,(0,0,-1))
            up(f,[(pts[-1][0],-.34,pts[-1][1]),(pts[-1][0],0,pts[-1][1]),(pts[-1][0],0,pts[-1][1]+.18),(pts[-1][0],-.34,pts[-1][1]+.18)],'paint',TRIM2,(-s,0,0))
        f.lathe([(.13,5.42),(.06,5.52),(.17,5.72),(.07,5.86),(.04,5.95),(0,6.02)],n=10,center=(x,-.12),slot='paint',color=TRIM)
        lamp(f,x-1.85,3.7);lamp(f,x+1.85,3.7)
    run((UP,PV1),(UP,PV0),pav)
    for v,s in ((PV1,1),(PV0,-1)):
        p0,p1=((UW,v),(UP,v)) if s>0 else ((UP,v),(UW,v))
        run(p0,p1,lambda f,L:q(f,0,L,-.6,zt,0,BRICK2))
    # east side; x = v - VS
    def east(f,L):
        ops=[]
        for v,w,n in ((-17.6,2.9,3),(-6.2,2.1,2),(-1.5,2.1,2),(3.2,2.9,3)):ops+=group(v-VS,w,n)
        ops+=[W(-13.9-VS,1.0,2.4,5.2),W(-11.1-VS,2.0,*U,n=2),W(-13.9-VS,1.0,*U),W(-11.1-VS,1.0,3.3,5.2)]
        for v in (10.2,12.8,15.4):ops.append(W(v-VS,1.0,7.9,9.55))
        wall(f,L,-.6,zt,ops,lod,BRICK2)
        base(f,0,-12.78-VS,lod);base(f,-9.48-VS,8.02-VS,lod)
        if not lod:
            for v in (-20.9,-8.9,7.7):downpipe(f,v-VS,-.1,10.1)
    run((UE,VS),(UE,VN),east)

def frieze(m,lod):
    O=[(UW,VS),(UE,VS),(UE,VN),(UW,VN),(UW,PV1),(UP,PV1),(UP,PV0),(UW,PV0)]
    prof=[(0,9.9),(.06,9.92),(.07,10.1),(.14,10.14)] if not lod else [(0,9.9),(.1,10.1)]
    for (d0,a),(d1,b) in zip(prof,prof[1:]):
        P,Q=offset(O,d0),offset(O,d1)
        for i in range(len(O)):
            j=(i+1)%len(O);m.poly([(*P[i],a),(*P[j],a),(*Q[j],b),(*Q[i],b)],'paint',TRIM)
    if lod:return
    for p0,p1 in (((UW,VS),(UE,VS)),((UE,VS),(UE,VN)),((UE,VN),(UW,VN)),((UW,VN),(UW,PV1)),((UP,PV1),(UP,PV0)),((UW,PV0),(UW,VS))):
        def fn(f,L):
            n=int(L/.55)
            for i in range(n):
                x=(L-n*.55)/2+.55*i+.19;bx(f,x,x+.17,.13,.42,10.12,10.26,TRIM2,'paint','bu')
        face(m,p0,p1,fn)

def roof(m,lod):
    o=.74;ze=EZ-o*K;u0,u1,v0,v1=UW-o,UE+o,VS-o,VN+o;uc=(UW+UE)/2;h=(UE-UW)/2
    P,Qv=(uc,VS+h,RZ),(uc,VN-h,RZ);A,B,C,D=(u0,v0,ze),(u1,v0,ze),(u1,v1,ze),(u0,v1,ze)
    up(m,[A,B,P],'roof_slate',SLATE2);up(m,[B,C,Qv,P],'roof_slate',SLATE);up(m,[C,D,Qv],'roof_slate',SLATE2);up(m,[D,A,P,Qv],'roof_slate',SLATE)
    E=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)];I=[(UW+.01,VS+.01),(UE-.01,VS+.01),(UE-.01,VN-.01),(UW+.01,VN-.01)]
    for i in range(4):
        j=(i+1)%4
        m.poly([(*E[i],ze-.16),(*E[j],ze-.16),(*E[j],ze),(*E[i],ze)],'paint',TRIM)
        m.poly([(*E[j],ze-.16),(*E[i],ze-.16),(*I[i],ze-.02),(*I[j],ze-.02)],'paint',TRIM)
    if not lod:
        for a,b in ((P,Qv),(A,P),(B,P),(C,Qv),(D,Qv)):
            m.tube((a[0],a[1],a[2]+.03),(b[0],b[1],b[2]+.03),.075,n=5,slot='metal',color='#7a7d7e')
    # pediment over the middle of the front, its roof running back into the main slope
    za=11.95;zb=10.45;ov=.5;x=UP-.35;run=lambda z:UW+(z-EZ)/K
    y0,y1=PV0-ov,PV1+ov
    up(m,[(x,y0,zb-.05),(x,VC,za),(run(za),VC,za),(run(zb),y0,zb-.05)],'roof_slate',SLATE,(0,-.3,1))
    up(m,[(x,VC,za),(x,y1,zb-.05),(run(zb),y1,zb-.05),(run(za),VC,za)],'roof_slate',SLATE,(0,.3,1))
    up(m,[(UP,PV0,10.3),(UP,PV1,10.3),(UP,VC,za-.2)],'brick',BRICK,(-1,0,0))
    for a,b in (((y0,zb-.05),(VC,za)),((VC,za),(y1,zb-.05))):      # raking cornice
        up(m,[(x,a[0],a[1]-.28),(x,b[0],b[1]-.28),(x,b[0],b[1]),(x,a[0],a[1])],'paint',TRIM,(-1,0,0))
        up(m,[(x,a[0],a[1]-.28),(x,b[0],b[1]-.28),(UP,b[0],b[1]-.28),(UP,a[0],a[1]-.28)],'paint',TRIM2,(0,0,-1))
        if not lod:
            for i in range(1,8):
                t=i/8;y=a[0]+(b[0]-a[0])*t;z=a[1]+(b[1]-a[1])*t
                if PV0+.2<y<PV1-.2:m.box(x+.06,UP-.001,y-.08,y+.08,z-.46,z-.3,'paint',TRIM2,'r')
    m.box(x,UP+.02,PV0-.35,PV1+.35,10.1,10.34,'paint',TRIM,'r')

def dormer(m,lod,c,half,face_at,axis,sign,top):
    """Hip dormer. axis 'u': on the east slope, front wall at u=face_at; axis 'v': on the south slope, at v=face_at."""
    if axis=='u':P=lambda d,t,z:(d,t,z);roofz=lambda d:EZ+K*(UE-d);back=lambda z:UE-(z-EZ)/K;dirn=(1,0,0)
    else:P=lambda d,t,z:(t,d,z);roofz=lambda d:EZ+K*(d-VS);back=lambda z:VS+(z-EZ)/K;dirn=(0,-1,0)
    zf=roofz(face_at);ze=top-.6;zb=zf-.15
    up(m,[P(face_at,c-half,zb),P(face_at,c+half,zb),P(face_at,c+half,ze),P(face_at,c-half,ze)],'paint',TRIM,dirn)
    for t,s in ((c-half,-1),(c+half,1)):
        up(m,[P(face_at,t,zb),P(back(ze),t,ze),P(face_at,t,ze)],'roof_slate',SLATE2,(0,s,0) if axis=='u' else (s,0,0))
    fw=face_at+sign*.25;o=half+.22;a,b=P(fw,c-o,ze),P(fw,c+o,ze);k=P(face_at-sign*.55,c,top);kb=P(back(top),c,top)
    ba,bb=P(back(ze),c-o,ze),P(back(ze),c+o,ze)
    up(m,[a,b,k],'roof_slate',SLATE);up(m,[a,k,kb,ba],'roof_slate',SLATE);up(m,[b,bb,kb,k],'roof_slate',SLATE)
    up(m,[P(fw,c-o,ze-.13),P(fw,c+o,ze-.13),P(fw,c+o,ze),P(fw,c-o,ze)],'paint',TRIM,dirn)
    for t,s in ((c-o,-1),(c+o,1)):
        up(m,[P(fw,t,ze-.13),P(back(ze),t,ze-.13),P(back(ze),t,ze),P(fw,t,ze)],'paint',TRIM,(0,s,0) if axis=='u' else (s,0,0))
    up(m,[P(fw,c-o,ze-.13),P(fw,c+o,ze-.13),P(face_at-sign*.05,c+o,ze-.13),P(face_at-sign*.05,c-o,ze-.13)],'paint',TRIM2,(0,0,-1))
    if lod:return
    for s in (-1,1):
        t=c+s*half*.46;d=face_at+sign*.02;w=half*.36;z0,z1=max(zf+.12,ze-.85),ze-.18
        up(m,[P(d,t-w,z0),P(d,t+w,z0),P(d,t+w,z1),P(d,t-w,z1)],'glass',GL[1],dirn)
        d2=face_at+sign*.04
        for x0,x1,y0,y1 in ((t-w,t-w+.06,z0,z1),(t+w-.06,t+w,z0,z1),(t-w,t+w,z1-.06,z1),(t-w,t+w,z0,z0+.07),(t-.012,t+.012,z0,z1),(t-w,t+w,(z0+z1)/2-.015,(z0+z1)/2+.015)):
            up(m,[P(d2,x0,y0),P(d2,x1,y0),P(d2,x1,y1),P(d2,x0,y1)],'paint',TRIM,dirn)
            d2+=.001

def vent(m,lod,v):
    u=(UW+UE)/2+1.75
    m.box(u-.7,u+.7,v-.7,v+.7,12.9,14.6,'metal','#7b8588','d')
    if not lod:
        for i in range(5):
            z=13.8+i*.14
            for a in (-1,1):m.box(u+a*.7,u+a*.73,v-.55,v+.55,z,z+.06,'metal','#3d4446','l' if a>0 else 'r')
    ap=(u,v,15.0);c=[(u-.86,v-.86,14.6),(u+.86,v-.86,14.6),(u+.86,v+.86,14.6),(u-.86,v+.86,14.6)]
    for i in range(4):up(m,[c[i],c[(i+1)%4],ap],'metal','#66696b')
    up(m,c,'metal','#55585a',(0,0,-1))

def wing(m,lod):
    """One-storey brick wing on the east side, to the greenhouses."""
    u0,u1,v0,v1=UE,15.1,8.02,17.38;ze=5.25;zr=7.3
    def fn(f,L,xs,door_at=None):
        ops=[W(x,1.0,2.3,4.3) for x in xs]+[W(x,.9,.45,1.3) for x in xs]
        if door_at:ops=[o for o in ops if abs((o['x0']+o['x1'])/2-door_at)>1]+[W(door_at,1.1,.05,2.6,door=True)]
        wall(f,L,-.6,ze,ops,lod);base(f,0,L if not door_at else door_at-.66,lod)
        if door_at:base(f,door_at+.66,L,lod)
        if not lod:bx(f,0,L,0,.06,ze-.3,ze-.06,TRIM,'paint','blr')
    face(m,(u0,v0),(u1,v0),lambda f,L:fn(f,L,(1.8,4.6,7.4)))
    face(m,(u1,v0),(u1,v1),lambda f,L:fn(f,L,(2.0,7.4),L/2))
    face(m,(u1,v1),(u0,v1),lambda f,L:fn(f,L,(1.8,4.6,7.4)))
    o=.3;zo=ze-.07;run=(zr-ze)/.56
    a,b,c,d=(u0,v0-o,zo),(u1+o,v0-o,zo),(u1+o,v1+o,zo),(u0,v1+o,zo)
    e,f_,g,h=(u0,v0+run,zr),(u1-4.0,v0+run,zr),(u1-4.0,v1-run,zr),(u0,v1-run,zr)
    up(m,[a,b,f_,e],'roof_slate',SLATE);up(m,[b,c,g,f_],'roof_slate',SLATE2);up(m,[c,d,h,g],'roof_slate',SLATE);up(m,[e,f_,g,h],'roof_membrane','#5f5d60')
    for p,q_,n in ((a,b,(0,-1,0)),(b,c,(1,0,0)),(c,d,(0,1,0))):
        up(m,[(p[0],p[1],zo-.15),(q_[0],q_[1],zo-.15),q_,p],'paint',TRIM,n)
    up(m,[(u0,v0-o,zo-.15),(u1+o,v0-o,zo-.15),(u1+o,v1+o,zo-.15),(u0,v1+o,zo-.15)],'paint',TRIM2,(0,0,-1))
    if not lod:
        for u,v in ((8.5,11.2),(8.5,14.0)):m.box(u-.3,u+.3,v-.3,v+.3,zr,zr+.25,'metal','#8a8f90','d')
        m.box(u1+.01,u1+1.2,(v0+v1)/2-.9,(v0+v1)/2+.9,-.6,.05,'concrete',CONC,'d')

def porch(m,lod):
    u0,u1,v0,v1=UE,9.93,-12.78,-9.48;ze=2.3;zr=2.85;vc=(v0+v1)/2
    for p0,p1 in (((u0,v0),(u1,v0)),((u1,v1),(u0,v1))):
        face(m,p0,p1,lambda f,L:wall(f,L,-.6,ze,[W(L/2,.8,.95,1.85)],lod))
    def end(f,L):
        wall(f,L,-.6,ze,[W(L/2,1.0,.05,2.2,door=True)],lod)
        f.poly([(0,0,ze),(L,0,ze),(L/2,0,zr)],'brick',BRICK)
        if not lod:lamp(f,L/2+1.0,1.75)
    face(m,(u1,v0),(u1,v1),end)
    for a,b,n in ((v0-.2,vc,-1),(vc,v1+.2,1)):
        za,zb=(ze-.05,zr+.04) if n<0 else (zr+.04,ze-.05)
        up(m,[(u0,a,za),(u1+.2,a,za),(u1+.2,b,zb),(u0,b,zb)],'roof_slate',SLATE)
        up(m,[(u1+.2,a,za-.12),(u1+.2,b,zb-.12),(u1+.2,b,zb),(u1+.2,a,za)],'paint',TRIM,(1,0,0))
        up(m,[(u0,a,za-.12),(u1+.2,a,za-.12),(u1+.2,b,zb-.12),(u0,b,zb-.12)],'paint',TRIM2,(0,0,-1))
    if not lod:m.box(u1+.01,u1+.9,vc-.8,vc+.8,-.6,.05,'concrete',CONC,'d')

def steps(m,lod):
    z=BASE+.05;n=11;h=z/n;x=UP-1.2
    m.box(x,UP-.01,VC-2.0,VC+2.0,-.6,z,'stone',GRANITE,'d')
    for i in range(1,n):
        m.box(x-.3*i,x-.3*(i-1),VC-1.7,VC+1.7,-.4,z-h*i,'stone',STONE if i%2 else '#a19c8e','d')
    for s in (-1,1):
        a,b=sorted((VC+s*1.7,VC+s*2.15))
        m.box(x-1.35,x,a,b,-.5,1.35,'stone',GRANITE,'d');m.box(x-1.43,x+.001,a-.05,b+.05,1.35,1.5,'stone',STONE,'')
        m.box(x-3.1,x-1.35,a,b,-.5,.55,'stone',GRANITE,'d');m.box(x-3.18,x-1.36,a-.05,b+.05,.55,.68,'stone',STONE,'')
    if lod:return
    for s in (-1,1):
        v=VC+s*1.55
        rail(m,[(UP-.15,v,z),(x,v,z),(x-3.0,v,h)])

def draw(m,b,lod,pieces):
    walls(m,lod);frieze(m,lod);roof(m,lod)
    for v in (-7.75,-1.5,4.75):dormer(m,lod,v,1.15,4.0,'u',1,13.1)
    dormer(m,lod,-1.75,1.2,-19.1,'v',-1,13.25)
    for v in (-12.0,8.75):vent(m,lod,v)
    wing(m,lod);porch(m,lod);steps(m,lod)

draw.angle=1.66
build=turned(draw)
