"""Black Walnut Inn, North Amherst: the brick Cowles House (1821), its rear wing, the long link and the 1870s Stick Style barn.

MEASURED (laser scan of 2015): barn ridge 10.45 m over a 14.4 m span; link ridge 7.85 m; rear wing ridge 9.7 m; brick house ridge 9.6 m
running north-south with a hipped north end; cupola 2.5 m square with its spire at 15.9 m; ground falling 2 m towards the west.
FOUND: the National Register nomination of the North Amherst Center Historic District (Federal brick house of 1821 with a fanlight,
granite foundation and lintels, an older frame house behind it, barns of 1876); the inn's own pages (blackwalnutinn.com: connected barn, Stick Style, cupola,
slate) and their photograph from the east: red brick five bays with black shutters, white lintels, fanlight over black double doors, the
board naming the inn, two end chimneys, white barn with black trim, sliding doors with pointed arches and crosses, double pointed window,
attic window, collar tie, hooded small door, cupola with pointed louvres, arched ground-floor bays in the link. MassGIS aerial 2025:
grey roofs, solar panels on the barn's south slope.
INFERRED: depth and heights of window rows from the photograph's proportions; the lean-to porch behind the house from the scan.
MADE UP: the whole north side towards Meadow Street, the barn's west end, most of the link's doors and windows east of the barn.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_north_amherst_homes_common import *
from letters import sign

NAME,IDS='cloud_north_amherst_long_house',['toa-5197']
ANGLE=6.1
SEAT={'toa-5197':0.25}

BRICK='#c06e52';WHITE='#e3e1d8';BLACK='#26282b';SLATE='#73777b';ROOF='#7a7c7d';GRAN='#a9a69e';PANEL='#27313f';GLASSD='#2a353c'

def draw(m,lod):
    def vu(u,pts,face_,c,slot='paint'):
        """Polygon in the plane u = const, looking towards face_ (+1 east, -1 west)."""
        P=[(u,v,z) for v,z in pts];n=sum(P[i][1]*P[(i+1)%len(P)][2]-P[(i+1)%len(P)][1]*P[i][2] for i in range(len(P)))
        m.poly(P if (n>0)==(face_>0) else P[::-1],slot,c)
    def on(a,b):
        """Wall frame from a to b: P(x,out,z)."""
        L=math.dist(a,b);dx,dy=(b[0]-a[0])/L,(b[1]-a[1])/L
        return lambda x,o,z:(a[0]+dx*x+dy*o,a[1]+dy*x-dx*o,z)
    def panel(F,x0,x1,z0,z1,o,c,slot='paint'):
        m.poly([F(x0,o,z0),F(x1,o,z0),F(x1,o,z1),F(x0,o,z1)],slot,c)
    def bar(F,xa,za,xb,zb,o,w,c=BLACK,t=.035):
        plank(m,F(xa,o,za),F(xb,o,zb),t,w,c) if abs(za-zb)<1e-6 else plank(m,F(xa,o,za),F(xb,o,zb),w,w,c)
    def wl(a,b,top,ops=(),c=WHITE,foot=-.6,slot='clapboard',cor=(False,False),trim=WHITE):
        wall(m,a,b,foot,top,c,ops,lod,slot,corners=cor,trim=trim)
    def W(x,w,z0,z1,cols=2,**k):return O(x,w,z0,z1,cols=cols,rows=k.pop('rows',1),trim=k.pop('trim',WHITE),glass=GLASSD,**k)
    # ======================================================== the barn
    bz=lambda v:10.45-.66*abs(v+3.1)
    u0,u1=-32.4,-9.7;vs,vn=-10.35,4.0
    under=lambda v:bz(v)-.17
    for ua,ub,ft in ((u0,-21.0,-2.3),(-21.0,u1,-1.4)):
        L=ub-ua
        ops=[W(x-ua,.34,1.15,2.55,1,trim=BLACK) for x in (-18.0,-16.6,-15.2,-13.8,-12.4) if ua+.6<x<ub-.6]
        ops+=[W(x-ua,.9,.6,2.0,trim=BLACK) for x in (-29.5,-25.5) if ua+.6<x<ub-.6]
        wl((ua,vs),(ub,vs),under(vs),ops,foot=ft,slot='board_batten',cor=(ua==u0,ub==u1),trim=BLACK)
    wl((-11.4,vn),(-21.0,vn),under(vn),[W(x,.9,1.4,2.7,trim=BLACK) for x in (1.8,5.0,8.0)],foot=-1.4,slot='board_batten',trim=BLACK)
    wl((-21.0,vn),(u0,vn),under(vn),[W(x,.9,1.4,2.7,trim=BLACK) for x in (3.0,8.0)],foot=-2.3,slot='board_batten',cor=(False,True),trim=BLACK)
    L=vn-vs;apex=-3.1-vs
    T=[(0,under(vs)),(apex,under(-3.1)),(L,under(vn))]
    wl((u1,vs),(u1,vn),T,foot=-1.0,slot='board_batten',cor=(True,False),trim=BLACK)
    TW=[(0,under(vn)),(vn+3.1,under(-3.1)),(L,under(vs))]
    wl((u0,vn),(u0,vs),TW,[W(4.0,1.0,2.0,3.4,trim=BLACK),W(10.0,1.0,2.0,3.4,trim=BLACK),W(7.1,1.2,6.2,7.6,trim=BLACK)],
       foot=-2.3,slot='board_batten',cor=(True,True),trim=BLACK)
    for a,b,e in ((vs-.45,-3.1,(0,3,1)),(-3.1,vn+.45,(2,1,3))):
        roof(m,[(u0-.5,a,bz(a)),(u1+.55,a,bz(a)),(u1+.55,b,bz(b)),(u0-.5,b,bz(b))],ROOF,(0,1,3) if a<-3.1-1 else (1,2,3),lod,t=.2,trim=BLACK,under='#c9c7bf')
    # ------------------------------ the east front of the barn
    E=on((u1,vs),(u1,vn));X=lambda v:v-vs
    def eq(v0,v1,z0,z1,o,c,slot='paint'):panel(E,X(v0),X(v1),z0,z1,o,c,slot)
    def eb(va,za,vb,zb,o=.068,w=.13,c=BLACK):
        plank(m,E(X(va),o,za),E(X(vb),o,zb),w if abs(va-vb)<1e-6 else .07,.07 if abs(va-vb)<1e-6 else w,c)
    # sliding doors, the left half a little open
    eq(-6.0,-2.0,.45,4.35,.025,WHITE)
    eq(-4.45,-3.75,.45,4.35,.04,'#15161a')
    if not lod:
        for va,vb in ((-6.0,-4.45),(-3.75,-2.0)):
            for v in (va+.06,(va+vb)/2,vb-.06):eb(v,.45,v,4.35,.07,.12)
            for z in (.52,1.5,2.0,4.28):eb(va,z,vb,z,.085,.12)
            for a,b in ((va+.06,(va+vb)/2),((va+vb)/2,vb-.06)):
                eb(a,.55,b,1.45,.068,.08);eb(a,1.45,b,.55,.079,.08)
                c=(a+b)/2;w=(b-a)/2
                for s in (-1,1):
                    P=[(c+s*w,3.3),(c+s*w*.8,3.75),(c+s*w*.45,4.05),(c,4.24)]
                    for p,q_ in zip(P,P[1:]):eb(p[0],p[1],q_[0],q_[1],.065,.08)
        eq(-6.15,-1.85,4.4,5.05,.03,BLACK)
        for va,vb in ((-5.9,-4.15),(-3.85,-2.1)):eq(va,vb,4.52,4.95,.045,GLASSD,'glass')
    eq(-4.25,-2.2,5.95,7.7,.03,BLACK)
    if not lod:
        for va,vb in ((-4.15,-3.28),(-3.17,-2.3)):
            c=(va+vb)/2
            vu(u1+.045,[(va,6.05),(vb,6.05),(vb,7.15),(c,7.55),(va,7.15)],1,GLASSD,'glass')
            eb(c,6.05,c,7.45,.07,.04);eb(va,6.6,vb,6.6,.085,.04)
        eq(-4.45,-2.0,7.78,7.9,.14,BLACK)
        for i in range(10):
            v=-4.4+i*.25;vu(u1+.135,[(v,7.78),(v+.2,7.78),(v+.1,7.62)],1,WHITE)
    eq(-3.75,-2.55,8.6,9.55,.04,'#17181c')
    eb(-3.15,8.6,-3.15,9.55,.07,.07)
    # collar tie, king post, struts and the sawtooth belt
    h=(under(-3.1)-8.5)/.66
    eb(-3.1-h,8.45,-3.1+h,8.45,.14,.16);eb(-3.1,8.45,-3.1,under(-3.1),.16,.14)
    for s in (-1,1):
        v=-3.1+s*4.3;eb(v,under(v)-.9,v+s*.5,under(v+s*.5)-.02,.12,.14)
    eb(vs+.02,5.82,-6.6,5.82,.05,.13);eb(-1.4,5.82,-1.05,5.82,.05,.13)
    if not lod:
        for i in range(int((-6.6-vs)/.22)):
            v=vs+.1+i*.22;vu(u1+.04,[(v,5.75),(v+.18,5.75),(v+.09,5.6)],1,BLACK)
    # hood over the big door
    m.poly([(u1,-6.55,5.62),(u1+.7,-6.55,5.2),(u1+.7,-1.45,5.2),(u1,-1.45,5.62)],'roof_asphalt',ROOF)
    m.poly([(u1,-6.55,5.56),(u1,-1.45,5.56),(u1+.7,-1.45,5.12),(u1+.7,-6.55,5.12)],'paint',BLACK)
    m.poly([(u1+.7,-6.55,5.12),(u1+.7,-1.45,5.12),(u1+.7,-1.45,5.2),(u1+.7,-6.55,5.2)],'paint',BLACK)
    for v,s in ((-6.55,-1),(-1.45,1)):cheek=[(u1,v,5.56),(u1+.7,v,5.12),(u1+.7,v,5.2),(u1,v,5.62)];m.poly(cheek if s<0 else cheek[::-1],'paint',BLACK)
    # small door with a cross below, its own hood, and the ramp
    eq(-10.05,-8.7,.4,3.4,.025,BLACK);eq(-9.9,-8.85,1.45,3.25,.04,WHITE)
    if not lod:
        eb(-9.9,.55,-8.85,1.3,.05,.09,WHITE);eb(-9.9,1.3,-8.85,.55,.065,.09,WHITE)
        eq(-10.2,-8.55,3.48,3.62,.16,BLACK)
        for i in range(6):
            v=-10.15+i*.26;vu(u1+.155,[(v,3.48),(v+.2,3.48),(v+.1,3.33)],1,WHITE)
        m.box(u1+.08,u1+.12,-9.02,-8.96,1.5,1.62,'metal','#54565a')
        m.box(u1+.085,u1+.14,-4.6,-4.52,1.6,1.85,'metal','#54565a')
        lamp(m,u1-.012,-8.0,3.3,1,0)
    m.poly([(u1+.1,-5.0,.44),(u1+1.5,-5.0,.12),(u1+1.5,-3.2,.12),(u1+.1,-3.2,.44)],'wood','#77736c')
    for v in (-5.0,-3.2):
        P=[(u1+.1,v,.05),(u1+1.5,v,.05),(u1+1.5,v,.12),(u1+.1,v,.44)];m.poly(P if v<-4 else P[::-1],'paint',BLACK)
    m.poly([(u1+1.5,-5.0,.05),(u1+1.5,-3.2,.05),(u1+1.5,-3.2,.12),(u1+1.5,-5.0,.12)],'paint',BLACK)
    # west end trim (made up to match)
    Wf=on((u0,vn),(u0,vs))
    if not lod:plank(m,Wf(.02,.05,5.82),Wf(vn-vs-.02,.05,5.82),.07,.13,BLACK)
    # ------------------------------ cupola
    cu,cv=-21.25,-3.1
    def sq(h,z):return [(cu-h,cv-h,z),(cu+h,cv-h,z),(cu+h,cv+h,z),(cu-h,cv+h,z)]
    def ring(h0,z0,h1,z1,c,slot='paint'):
        a,b=sq(h0,z0),sq(h1,z1)
        for i in range(4):
            j=(i+1)%4;m.poly([a[i],a[j],b[j],b[i]],slot,c)
    ring(1.32,9.4,1.32,11.0,'#d3d0c6');ring(1.32,11.0,1.45,11.0,WHITE);ring(1.45,11.0,1.45,11.2,WHITE);ring(1.45,11.2,1.15,11.2,WHITE)
    ring(1.15,11.2,1.15,13.0,WHITE)
    ring(1.15,13.0,1.3,13.0,WHITE);ring(1.3,13.0,1.3,13.28,'#7c4a3c');ring(1.3,13.28,1.55,13.28,WHITE);ring(1.55,13.28,1.55,13.4,BLACK)
    ring(1.55,13.4,1.0,14.1,'#b4aea2','roof_asphalt');ring(1.0,14.1,.84,14.35,'#96705f','roof_asphalt');ring(.84,14.35,.02,15.55,'#b4aea2','roof_asphalt')
    m.tube((cu,cv,15.45),(cu,cv,16.0),.05,.015,6,'metal',BLACK)
    if not lod:
        for dx,dy in ((1,0),(0,1),(-1,0),(0,-1)):
            def C(t,o,z):return (cu+dx*(1.15+o)-dy*t,cv+dy*(1.15+o)+dx*t,z)
            for t in (-.68,0,.68):
                m.poly([C(t-.25,.02,11.45),C(t+.25,.02,11.45),C(t+.25,.02,12.4),C(t,.02,12.85),C(t-.25,.02,12.4)],'paint','#4b4d4e' if t else GLASSD)
                for k in range(6):
                    z=11.55+k*.16
                    if t:plank(m,C(t-.23,.04,z),C(t+.23,.04,z),.03,.05,WHITE)
                if not t:plank(m,C(0,.04,11.45),C(0,.04,12.75),.03,.03,WHITE);plank(m,C(-.24,.045,12.1),C(.24,.045,12.1),.03,.03,WHITE)
            for k in range(9):
                t=-1.2+k*.3
                m.poly([C(t-.1,.17,13.27),C(t,.17,13.02),C(t+.1,.17,13.27)],'paint',BLACK)
    # ------------------------------ solar panels on the barn's south slope
    for r_ in range(4):
        a=-9.6+r_*1.4;b=a+1.3
        n=8 if not lod else 1;w=8.1/n
        for i in range(n):
            x=-18.5+i*w;y=x+w-(.04 if not lod else 0)
            m.poly([(x,a,bz(a)+.1),(y,a,bz(a)+.1),(y,b,bz(b)+.1),(x,b,bz(b)+.1)],'glass',PANEL)
    # ======================================================== the link
    lz=lambda v:7.85-.57*abs(v-3.2)
    roof(m,[(-9.7,-1.4,lz(-1.4)),(21.3,-1.4,lz(-1.4)),(21.3,3.2,7.85),(-9.7,3.2,7.85)],ROOF,(0,),lod,trim=WHITE)
    roof(m,[(-9.7,3.2,7.85),(8.3,3.2,7.85),(8.3,6.8,lz(6.8)),(-9.7,6.8,lz(6.8))],ROOF,(2,),lod,trim=WHITE)
    roof(m,[(8.3,3.2,7.85),(21.3,3.2,7.85),(21.3,7.9,lz(7.9)),(8.3,7.9,lz(7.9))],ROOF,(2,3),lod,trim=WHITE)
    roof(m,[(-11.6,3.2,7.85),(-9.7,3.2,7.85),(-9.7,6.8,lz(6.8)),(-11.6,6.8,lz(6.8))],ROOF,(2,3),lod,trim=WHITE)
    # the link's west end above the barn roof, and the house's back wall above the link roof
    roof(m,[(-11.6,1.95,lz(1.95)),(-9.7,1.95,lz(1.95)),(-9.7,3.2,7.85),(-11.6,3.2,7.85)],ROOF,(3,),lod,trim=WHITE)
    vu(-11.4,[(1.95,6.75),(3.2,7.68),(4.0,lz(4.0)-.17),(4.0,5.5)],-1,WHITE,'clapboard')
    vu(27.6,[(-1.0,5.2),(.42,6.0),(.42,7.03),(-1.0,7.03)],-1,BRICK,'brick')
    # south face: arched ground bays by the barn, then windows and doors; the wing's south face carries on in one plane
    a=(u1,-1.0);L=27.6-u1;X=lambda u:u-u1
    top=[(0,lz(-1)-.17),(L,lz(-1)-.17)]
    ops=[W(X(u),1.0,3.35,4.65,trim='#9a978c',lights=2) for u in (-7.7,-4.9,-1.8,1.6,5.0,8.4,11.8,15.2,18.6)]
    ops+=[W(X(u),1.3,.95,2.5,trim=WHITE,lights=2) for u in (-7.5,-4.7,2.0,7.8,13.6,18.6)]
    ops+=[O(X(u),1.05,.55,2.7,'door',leaf=c,trim=WHITE) for u,c in ((-1.7,'#4a4d50'),(5.0,'#5c2f27'),(11.0,'#4a4d50'),(16.2,'#4a4d50'))]
    ops+=[W(X(25.0),1.0,.95,2.5),O(X(23.2),1.05,.55,2.7,'door',leaf='#4a4d50',trim=WHITE)]
    wl(a,(27.6,-1.0),top,ops,foot=-.8)
    if not lod:
        for u in (-7.5,-4.7):
            P=[(u-1.15,1.9),(u-1.0,2.45),(u-.65,2.8),(u,2.98),(u+.65,2.8),(u+1.0,2.45),(u+1.15,1.9)]
            for p,q_ in zip(P,P[1:]):plank(m,(p[0],-1.07,p[1]),(q_[0],-1.07,q_[1]),.11,.11,WHITE)
        for u,c in ((-1.7,0),(5.0,0),(11.0,0),(16.2,0),(23.2,0)):
            m.box(u-.75,u+.75,-1.6,-1.03,-.3,.55,'concrete',GRAN,'d')
            lamp(m,u+.95,-.99,2.5,0,-1)
    # north faces (made up)
    for a,b,ft in (((8.3,6.4),(-11.4,6.4),-.9),((21.3,7.5),(8.3,7.5),-.7)):
        v=a[1];L=a[0]-b[0];n=int(L//3.2)
        ops=[W(L*(i+.5)/n,1.0,z0,z0+1.3,lights=1) for i in range(n) for z0 in (1.2,3.55)]
        wl(a,b,lz(v)-.17,ops,foot=ft)
    wl((8.3,7.5),(8.3,6.4),[(0,lz(7.5)-.17),(1.1,lz(6.4)-.17)],foot=-.8)
    wl((-11.4,6.4),(-11.4,4.0),[(0,lz(6.4)-.17),(2.4,lz(4.0)-.17)],foot=-1.2)
    # ======================================================== the rear wing (white, two storeys)
    wz=lambda v:9.65-.69*abs(v-3.7)
    roof(m,[(21.0,0.0,wz(0.0)),(27.6,0.0,wz(0.0)),(31.8,3.7,9.65),(21.0,3.7,9.65)],ROOF,(0,3),lod,trim=WHITE)
    roof(m,[(21.0,3.7,9.65),(31.8,3.7,9.65),(27.6,8.3,wz(8.3)),(21.0,8.3,wz(8.3))],ROOF,(2,3),lod,trim=WHITE)
    roof(m,[(21.3,-1.4,lz(-1.4)),(27.6,-1.4,lz(-1.4)),(27.6,.42,lz(.42)),(21.3,.42,lz(.42))],ROOF,(0,),lod,trim=WHITE)
    wl((21.3,.4),(27.6,.4),wz(.4)-.17,foot=lz(.4)-.25)
    vu(21.3,[(.4,lz(.4)-.2),(3.2,7.8),(7.5,lz(7.5)-.2),(7.9,wz(7.9)-.17),(3.7,9.48),(.4,wz(.4)-.17)],-1,WHITE,'clapboard')
    wl((21.3,7.9),(21.3,7.5),wz(7.9)-.17,foot=-.7)
    wl((27.6,7.9),(21.3,7.9),wz(7.9)-.17,[W(x,1.0,z0,z0+1.4) for x in (1.6,4.6) for z0 in (1.3,4.3)],foot=-.6,cor=(False,True))
    # ======================================================== the brick house
    v0,v1,uw,ue=-5.9,7.9,27.6,36.0;um=31.8;EV=7.05
    hz=lambda u:9.6-.6*abs(u-um)
    for a,b,ops in (
        ((ue,v0),(ue,v1),[W(x,1.0,1.85,3.35,lights=1,cols=3,rows=2) for x in (1.5,4.2,9.6,12.3)]+[W(x,1.0,4.85,6.45,cols=3,rows=2) for x in (1.5,4.2,6.9,9.6,12.3)]+[O(6.9,1.5,1.05,3.2,'door',leaf=BLACK,trim=WHITE)]),
        ((uw,v0),(ue,v0),[W(u-uw,.95,z0,z1,cols=3,rows=2) for u in (28.9,34.1) for z0,z1 in ((1.85,3.35),(4.85,6.45))]),
        ((ue,v1),(uw,v1),[W(x,1.0,z0,z1,cols=3,rows=2) for x in (2.0,6.2) for z0,z1 in ((1.85,3.35),(4.85,6.45))]),
        ((uw,-1.0),(uw,v0),[W(2.4,.95,4.85,6.45,cols=3,rows=2),O(2.4,1.0,1.05,3.2,'door',leaf='#4a4d50',trim=WHITE)])):
        wl(a,b,EV-.02,ops,BRICK,foot=-.2,slot='brick')
        F=on(a,b);L=math.dist(a,b)
        if not lod:
            for o in ops:
                x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1']
                if o['kind']=='win':                                   # flared white lintel, stone sill
                    m.poly([F(x0-.1,.075,z1+.13),F(x1+.1,.075,z1+.13),F(x1+.2,.075,z1+.4),F(x0-.2,.075,z1+.4)],'concrete','#e6e3da')
                    m.poly([F(x0-.2,0,z1+.4),F(x0-.2,.075,z1+.4),F(x1+.2,.075,z1+.4),F(x1+.2,0,z1+.4)],'concrete','#e6e3da')
                    if a==(ue,v0) or a==(uw,v0):
                        for xa,xb in ((x0-.57,x0-.12),(x1+.12,x1+.57)):   # louvred shutters
                            if xa<.05 or xb>L-.05:continue
                            panel(F,xa,xb,z0,z1,.035,'#1d1f21')
                            k=z0+.12
                            while k<z1-.06:plank(m,F(xa+.06,.05,k),F(xb-.06,.05,k),.02,.035,'#34373a');k+=.09
            # granite foundation and the cornice under the eaves
            plank(m,F(.03,.052,.95),F(L-.03,.052,.95),.09,.22,GRAN) if a!=(ue,v0) else (plank(m,F(.03,.052,.95),F(5.72,.052,.95),.09,.22,GRAN),plank(m,F(8.08,.052,.95),F(L-.03,.052,.95),.09,.22,GRAN))
        plank(m,F(-.09,.115,EV-.14),F(L+.09,.115,EV-.14),.2,.24,WHITE)
    # roof: two long slopes, gable to the south, hip to the north
    o=.42;ze=hz(ue+o)
    roof(m,[(ue+o,v0-.35,ze),(ue+o,v1+o,ze),(um,v1-4.2,9.6),(um,v0-.35,9.6)],SLATE,(0,3),lod,trim=WHITE)
    roof(m,[(uw-o,v1+o,hz(uw-o)),(uw-o,v0-.35,hz(uw-o)),(um,v0-.35,9.6),(um,v1-4.2,9.6)],SLATE,(0,1),lod,trim=WHITE)
    roof(m,[(ue+o,v1+o,ze),(uw-o,v1+o,hz(uw-o)),(um,v1-4.2,9.6)],SLATE,(0,),lod,trim=WHITE)
    m.poly([(uw,v0,EV-.02),(ue,v0,EV-.02),(um,v0,9.42)],'brick',BRICK)
    plank(m,(uw-.3,v0-.155,EV-.04),(ue+.3,v0-.155,EV-.04),.28,.14,WHITE)
    if not lod:
        m.box(um-.38,um+.38,v0-.05,v0-.02,7.55,8.75,'paint','#1d1f21','b')
        for k in range(9):m.box(um-.3,um+.3,v0-.075,v0-.05,7.66+k*.11,7.71+k*.11,'paint','#3a3d40','b')
    for v,top in ((-5.25,11.45),(3.6,11.2)):
        m.box(um-.36,um+.36,v-.45,v+.45,9.0,top,'brick',BRICK,'d');m.box(um-.42,um+.42,v-.51,v+.51,top,top+.12,'brick','#8c4534','d')
        m.tube((um,v,top+.12),(um,v,top+.42),.14,.12,8,'metal','#3b3d40')
    # front door: fanlight in a round arch, two leaves, granite step, lanterns, the inn's board, downpipes
    dv=1.0;n=10
    arch=lambda rx,rz:[(dv+rx*math.cos(math.pi*i/n),3.35+rz*math.sin(math.pi*i/n)) for i in range(n+1)]
    vu(ue+.03,arch(.74,.6),1,GLASSD,'glass')
    A,B=arch(.76,.62),arch(1.0,.84)
    for i in range(n):vu(ue+.095,[A[i],B[i],B[i+1],A[i+1]],1,WHITE)
    m.box(ue,ue+.09,dv-.86,dv+.86,3.22,3.34,'paint',WHITE,'l')
    for s in (-1,1):m.box(ue,ue+.085,dv+s*.94-.07,dv+s*.94+.07,1.05,3.34,'paint',WHITE,'l')
    if not lod:
        for i in range(1,6):
            t=math.pi*i/6;plank(m,(ue+.05,dv,3.36),(ue+.05,dv+.72*math.cos(t),3.35+.58*math.sin(t)),.022,.022,WHITE)
        m.box(ue-.11,ue-.07,dv-.02,dv+.02,1.07,3.19,'paint','#0f1011','l')
        m.box(ue-.11,ue-.04,dv-.14,dv-.08,2.02,2.08,'metal','#b8a675','l')
        for s in (-1,1):lamp(m,ue-.012,dv+s*1.45,2.7,1,0)
    m.box(ue+.02,ue+.9,dv-1.1,dv+1.1,-.1,.82,'concrete',GRAN,'l')
    m.box(ue+.9,ue+1.25,dv-1.1,dv+1.1,-.1,.66,'concrete',GRAN,'l')
    m.box(ue,ue+.07,dv-1.25,dv+1.25,4.27,4.66,'paint','#ebe8dc','l')
    sign(m,'BLACK WALNUT INN',ue+.072,dv,4.39,.16,yaw=math.pi/2,depth=.012,color='#1b1c1e',style='serif',lod=lod)
    if not lod:
        for v in (v0+.2,v1-.2):
            m.tube((ue+.14,v,.5),(ue+.14,v,EV-.3),.05,.05,6,'paint',WHITE);plank(m,(ue+.14,v,EV-.3),(ue+.38,v,EV-.05),.08,.08,WHITE)
    # lean-to porch at the back of the house
    roof(m,[(25.45,-6.25,3.55),(27.58,-6.25,4.5),(27.58,-1.02,4.5),(25.45,-1.02,3.55)],ROOF,(0,3),lod,trim=WHITE)
    m.box(25.6,27.58,-5.9,-1.02,.8,1.02,'wood','#8b7a68','')
    m.box(25.66,27.5,-5.82,-1.1,-.3,.79,'paint','#8f8a7e','du')
    for v in (-5.75,-3.45,-1.2):m.box(25.64,25.8,v-.08,v+.08,1.02,3.45,'paint',WHITE,'d')
    for i in range(3):m.box(25.3-i*.3,25.6-i*.3,-4.2,-2.6,-.3,.84-i*.2,'wood','#8b7a68','d')

build=turn(draw,ANGLE)
