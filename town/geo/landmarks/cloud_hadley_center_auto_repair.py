"""Auto body shop on Railroad Street, Hadley (ma-109969_899785): a front-gabled office wing, a long tall shop under a tan metal roof
and a lower grey-roofed wing to the east. LOOKS UNPROVEN: no picture of any wall was found.

FOUND: the record says auto repair, 1986. Business directories (BBB, Nextdoor, Birdeye, Yellow Pages) list an auto body shop,
 named after a person, on this street at this spot: collision repair and painting. The name is left out; the sign says the trade.
SEEN (state aerials of 2021 and 2025, from above only): brown shingles on the west wing, tan metal on the main roof, grey on the
 east wing (brown in 2021), a small hatch south of the main ridge, small pieces along the north eave, a unit on the east roof, cars
 parked nose-in along the north front and a paved lot to the road.
MEASURED (public laser scan of 2015): west wing gable along v, ridge 7.35 m, slopes .48; main gable along u, ridge 7.47 m, slopes
 .333, eaves 5.0 m; east wing ridge 5.78 m, slopes .38 north and .41 south, eaves 4.5 and 2.9 m; wall lines.
INVENTED: every wall, its colour and material, all overhead doors, man doors, windows, both signs, canopy, lamps, meters, pipes,
 condensers, bollards, tyre stack and gutters.
SEAT: 0, the ground file is within .15 m of the floor.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_hadley_center_common import *

NAME='cloud_hadley_center_auto_repair';IDS=['ma-109969_899785'];A=15.6;SEAT={'ma-109969_899785':0.}
WAL='#c9c6b8';OFF='#cbc8ba';TR='#54433a';BASE='#85827a';DOOR='#cfd0ca';FR='#dcd9ce'
RFW='#6f5549';RFM='#c3b48f';RFE='#696d70'
GL=('#263137','#34424a','#2b383b','#222c33')

WU,WE,CE,EU=-15.05,-7.35,7.1,19.75          # wall lines: west end, wing's east side, main east gable, east end
VS,VN,VW,ES,EN=-8.5,5.6,9.35,-4.7,5.15      # main south and north, wing front, east wing south and north
WC=-11.15                                   # wing ridge

def bodies():
    wing=Body((-15.3,-7.1,-1.575,9.6),[(.48,0,7.35-.48*WC),(-.48,0,7.35+.48*WC)],slot='roof_asphalt',color=RFW,trim=TR,thick=.2)
    main=Body((-15.3,7.35,-8.75,5.9),[(0,.333,8.0),(0,-.333,6.95)],slot='metal_panel',color=RFM,trim=TR,thick=.18)
    east=Body((7.105,20.0,-5.05,5.4),[(0,-.38,5.78+.38*1.9),(0,.41,5.78-.41*1.9)],slot='roof_asphalt',color=RFE,trim=TR,thick=.2)
    return main,wing,east

# ------------------------------------------------------------ details
def sash(f,o):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];w=x1-x0
    for p,r,c,d in ((x0,x0+.05,z0,z1),(x1-.05,x1,z0,z1),(x0+.05,x1-.05,z0,z0+.06),(x0+.05,x1-.05,z1-.05,z1)):q(f,p,r,c,d,-.085,FR,'metal')
    if w>1.3:q(f,(x0+x1)/2-.03,(x0+x1)/2+.03,z0+.06,z1-.05,-.087,FR,'metal')
    q(f,x0+.05,x1-.05,(z0+z1)/2-.022,(z0+z1)/2+.022,-.09,FR,'metal')

def glassdoor(f,o):
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1']
    for p,r,c,d in ((x0,x0+.1,z0,z1),(x1-.1,x1,z0,z1),(x0+.1,x1-.1,z0,z0+.26),(x0+.1,x1-.1,z1-.1,z1),(x0+.1,x1-.1,z0+1.0,z0+1.09)):q(f,p,r,c,d,-.15,FR,'metal')
    bx(f,x1-.19,x1-.13,-.15,-.09,z0+.92,z0+1.28,'#9a9d9c','metal','b')

def steeldoor(f,o):
    bx(f,o['x1']-.18,o['x1']-.08,-.14,-.06,o['z0']+.98,o['z0']+1.07,'#8d8f88','metal','b')
    q(f,o['x0']+.04,o['x1']-.04,o['z0']+.02,o['z0']+.3,-.135,'#77776f','metal')

def overhead(f,L,w):
    x0,x1,z0,z1=w['x0'],w['x1'],w['z0'],w['z1']
    casing(f,w,TR,.14,.05)
    for x in (x0+.01,x1-.06):bx(f,x,x+.05,-.155,-.02,z0,z1-.02,'#7e8284','metal','')
    q(f,x0+.05,x1-.05,z0+.004,z0+.09,-.145,'#45443f','metal')
    zg=f.g((x0+x1)/2,.5)
    bx(f,x0-.12,x1+.12,0,1.0,zg-.4,max(zg+.045,z0-.012),'#76736b','concrete','bd')
    # black scuffs where the tyres roll in, grease at the foot of the door
    for x in (x0+.65,x1-1.05):q(f,x,x+.4,z0+.09,z0+.2,-.143,shade(DOOR,.72),'metal_panel')

def gooselamp(f,x,z):
    for a,b in (((x,0,z),(x,-.32,z+.12)),((x,-.32,z+.12),(x,-.46,z-.04))):f.tube(a,b,.022,n=5,slot='metal',color=IRON,caps=False)
    f.tube((x,-.46,z-.04),(x,-.46,z-.16),.05,.15,8,'metal',IRON)

def signboard(f,x,z0,w,h,lines,lod,ink='#efe9d8',ground_='#283a58'):
    """A plain painted board with upright letters; lines: (text, cap height, height of the baseline above z0)."""
    bx(f,x-w/2-.07,x+w/2+.07,0,.055,z0-.07,z0+h+.07,FR,'wood','b');q(f,x-w/2,x+w/2,z0,z0+h,.062,ground_,'paint')
    for t,c,dz in lines:letters(f,t,x,-.064,z0+dz,c,0,.012,'paint',ink,'sans',lod)

def tyres(m,u,v,z,n):
    for i in range(n):
        du=.03*((i*7)%3-1)
        m.lathe([(.17,z+i*.22),(.33,z+i*.22+.01),(.36,z+i*.22+.1),(.33,z+i*.22+.2),(.17,z+i*.22+.21)],10,(u+du,v),'paint','#232426',False)

# ------------------------------------------------------------ the model
def draw(m,b,lod,pieces):
    g=ground(IDS[0],uv(b['ring'],A),0.)
    main,wing,east=bodies()
    def Z(name,u0,u1,v0,v1,bod):return dict(name=name,poly=shp.geometry.polygon.orient(box(u0,v0,u1,v1)),deck=0,top=.4,roof=True,o=dict(bodies=bod))
    zones=[Z('core',WU,CE,VS,VN,[main,wing]),Z('wing',WU,WE,VN,VW,[wing]),Z('east',CE,EU,ES,EN,[east])]

    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);n=z['name'];o=[]
        lo=min(p0[1],p1[1]) if s in 'EW' else min(p0[0],p1[0]);hi=lo+L
        fits=lambda c,w:lo+w/2+.16<c<hi-w/2-.16
        def win(c,w=1.2,z0=1.0,z1=2.4,i=0):
            if fits(c,w):o.append(dict(shop(X(c),w,z0,z1,0,0,FR,glass=GL[i%4],depth=.12),set='win'))
        def man(c,glass=False,leaf='#5b4a40'):
            if fits(c,1.0):o.append(dict(door(X(c),.03,1.0,2.12,leaf,FR,glass),set='glassdoor' if glass else 'steel'))
        def bay(c,w,h):
            if fits(c,w):o.append(dict(roll(X(c),w,.03,h,DOOR,max(6,round(h/.55)),2),nostep=True))
        nb_in=nb is not None
        if n=='wing':
            if s=='N':                                             # the office front towards the road
                man(-9.0,True);win(-10.85,1.5,.95,2.4,1);win(-13.35,1.6,.95,2.4,0)
                win(-12.6,1.15,3.25,4.4,2);win(-9.7,1.15,3.25,4.4,3)
            elif s=='W':win(7.5,1.2,1.0,2.4);win(7.5,1.1,3.2,4.3,1)
            elif s=='E':win(7.45,1.2,1.0,2.4,2);win(7.45,1.1,3.2,4.3)
        elif n=='core':
            if s=='N':
                if lo>-7.5:                                        # three tall doors of the body shop
                    bay(-4.75,3.5,3.75);bay(-.15,3.5,3.75);bay(4.45,3.5,3.75);man(-7.0)
            elif s=='W':
                if not nb_in:
                    man(-6.3);win(-3.1,1.3,1.1,2.4,1);win(.6,1.3,1.1,2.4);win(3.6,1.3,1.1,2.4,2)
                    win(-3.1,1.0,3.3,4.3,3);win(3.6,1.0,3.3,4.3,1)
            elif s=='S':
                man(-12.9);man(2.0)
                for i,c in enumerate((-9.8,-5.6,-1.4)):win(c,1.5,2.4,3.3,i)
                bay(5.0,3.0,3.2)
            elif s=='E' and not nb_in:
                win(-6.6,1.1,1.2,2.4,1)
        elif n=='east':
            if s=='N':bay(10.35,3.1,3.2);bay(14.45,3.1,3.2);man(17.9);
            elif s=='E':man(3.0);win(-.4,1.4,1.1,2.3,2);win(.9,.9,3.5,4.3)
            elif s=='S':
                man(8.4)
                for i,c in enumerate((11.4,15.0,18.2)):win(c,1.1,1.25,2.15,i)
        col,slot=(OFF,'clapboard') if n=='wing' or (n=='core' and s=='W') else (WAL,'metal_panel')

        def dress(f,L,o):
            if lod:
                if n=='wing' and s=='N':
                    zz=5.32;q(f,X(WC)-1.75,X(WC)+1.75,zz,zz+.8,.03,'#283a58','paint')
                return
            a,e=f.ends;out=nb is None;top=min(at(f.top,.1),at(f.top,L-.1,False))
            for w in o:
                k=w.get('set')
                if w.get('roll'):overhead(f,L,w)
                elif k=='win':sash(f,w);casing(f,w,FR if slot=='clapboard' else TR,.09,.04)
                elif k=='glassdoor':glassdoor(f,w);casing(f,w,FR,.11,.045)
                elif k=='steel':steeldoor(f,w);casing(f,w,TR,.09,.04)
            if out:
                splash(f,o,col,slot,.42,.008)
                for w in o:
                    if not w.get('door') and w['z0']>.7:streaks(f,w['x0'],w['x1'],w['z0']-.1,col,slot,int(w['x0']*13)+len(n),2,d=.016)
            if slot=='clapboard':corner_boards(f,0 if out else at(f.low,L/2),top-.05,TR,.15,.038)
            else:
                joints(f,o,.92,.1 if out else at(f.low,L/2)+.05,top-.03,shade(col,.9),.028)
                corner_boards(f,0 if out else at(f.low,L/2),top-.05,TR,.13,.044,'metal')
            if not out:return
            if n=='wing' and s=='N':
                signboard(f,X(WC),5.32,3.5,.8,[('AUTO BODY',.46,.17)],lod)
                # small gabled hood over the office door
                c=X(-9.0);x0,x1=c-.85,c+.85
                awning(f,x0,x1,2.95,.95,.3,RFW,'roof_asphalt')
                for x in (x0+.06,x1-.06):f.tube((x,-.02,2.2),(x,-.7,2.55),.03,n=5,slot='metal',color=IRON,caps=False)
                gooselamp(f,X(WC),6.45);lamp(f,X(-7.95),2.05)
                signboard(f,X(-10.85),2.58,1.15,.3,[('OFFICE',.17,.065)],lod,'#283a58','#e4e0d2')
                spout(f,.25,None,TR);spout(f,L-.25,None,TR)
            if n=='wing' and s in 'EW' and s=='E':meter(f,X(8.55),n=1);hood(f,X(6.35),2.7)
            if n=='core' and s=='N' and L>10:
                signboard(f,X(-.15),4.17,6.4,.5,[('COLLISION REPAIR  PAINTING',.27,.115)],lod)
                for c in (-2.45,2.15):pack(f,X(c),3.95)
                for c in (-6.45,-3.02,-1.88,1.58,2.72,6.18):
                    if a+.15<X(c)<e-.15:bollard(f,X(c),.3,f.g(X(c),.3),'#b79a3a')
                lamp(f,X(-6.25),2.15);hood(f,X(6.7),2.4);spout(f,L-.0-.28 if X(6.75)>L/2 else .28,None,TR)
            if n=='core' and s=='W' and L>8:
                meter(f,X(-7.6),n=2);condenser(f,X(2.1));hood(f,X(5.0),2.9);lamp(f,X(-5.45),2.2)
                for c in (-8.2,5.2):
                    if a+.2<X(c)<e-.2:spout(f,X(c),None,TR)
            if n=='core' and s=='S' and L>10:
                for c in (-11.9,3.05):lamp(f,X(c),2.45)
                # exhaust duct of the paint booth and the compressor's pipes
                x=X(-3.6);bx(f,x-.3,x+.3,0,.5,1.4,at(f.top,x)-.32,'#9ea4a5','metal','')
                for k in (2.1,2.9,3.7):bx(f,x-.33,x+.33,.012,.53,k,k+.05,'#7d8384','metal','b')
                gas(f,X(-7.7));meter(f,X(-14.2),n=1);condenser(f,X(.1))
                for c in (-14.75,6.85):spout(f,X(c),None,TR)
            if n=='east' and s=='N' and L>8:
                for c in (12.4,16.45):lamp(f,X(c),2.9)
                for c in (8.55,8.75+3.55,16.3):
                    if a+.15<X(c)<e-.15:bollard(f,X(c),.3,f.g(X(c),.3),'#b79a3a')
                spout(f,.25,None,TR);hood(f,X(18.95),2.3)
            if n=='east' and s=='E' and L>6:
                lamp(f,X(1.9),2.2);meter(f,X(-2.9),n=1);gas(f,X(4.3))
            if n=='east' and s=='S' and L>8:
                condenser(f,X(13.2));hood(f,X(9.9),1.9);lamp(f,X(9.45),2.25)
                for c in (7.5,19.5):
                    if a+.2<X(c)<e-.2:spout(f,X(c),None,TR)
        return dict(color=col,slot=slot,ops=o,base=(.24,'concrete',BASE),extra=dress)
    B=stand(m,zones,lod,-.7,look,cope=TR,g=g)
    # unit on the east roof, the hatch south of the main ridge, the vent on the wing roof
    z=height(B,16.0,-2.6)
    m.box(15.0,17.0,-3.1,-2.1,z-.35,z+.5,'metal_panel','#8f9391','d')
    if lod:return
    for u in (15.5,16.5):m.tube((u,-2.6,z+.5),(u,-2.6,z+.56),.32,n=10,slot='metal',color='#565a5b')
    zh=height(B,-2.0,-2.4);m.box(-2.38,-1.62,-2.4,-1.7,zh-.1,height(B,-2.0,-1.7)+.1,'paint','#e7e6de','d')
    vents(m,B,[(-12.0,3.6)],.42,.09,'#a9adae');vents(m,B,[(-3.6,-6.2)],.7,.16,'#9ea4a5');vents(m,B,[(2.6,-4.0),(11.5,-1.0)],.35,.06)
    ridgecap(m,-10.6,7.3,-1.575,7.475,.333,shade(RFM,.9),.2,'metal_panel')
    # raised seams of the metal roof
    u=-6.6
    while u<7.1:
        for v0,v1 in ((-8.73,-1.8),(-1.35,5.88)):
            za,zb=main.z(u,v0),main.z(u,v1)
            P=[(u-.018,v0,za+.028),(u+.018,v0,za+.028),(u+.018,v1,zb+.028),(u-.018,v1,zb+.028)];m.poly(P,'metal_panel',shade(RFM,.9))
        u+=.92
    u=-14.8
    while u<-6.7:
        P=[(u-.018,-8.73,main.z(u,-8.73)+.028),(u+.018,-8.73,main.z(u,-8.73)+.028)]
        v1=-1.8-max(0,(main.z(u,-1.8)-wing.z(u,-1.8)))*0
        P+=[(u+.018,-5.6,main.z(u,-5.6)+.028),(u-.018,-5.6,main.z(u,-5.6)+.028)];m.poly(P,'metal_panel',shade(RFM,.9))
        u+=.92
    # small snow stops along the north eave
    for i in range(8):
        u=-5.6+i*1.55;z=main.z(u,5.45)
        m.box(u-.09,u+.09,5.38,5.5,z-.02,z+.09,'metal','#8b857a','d')
    # gutters
    gutter(m,-7.08,7.35,5.9,main.z(0,5.9)-.02,1,TR,.12,.13)
    gutter(m,-15.3,7.35,-8.75,main.z(0,-8.75)-.02,-1,TR,.12,.13)
    gutter(m,7.37,20.0,5.4,east.z(10,5.4)-.02,1,TR,.12,.13)
    gutter(m,7.37,20.0,-5.05,east.z(10,-5.05)-.02,-1,TR,.12,.13)
    for u,s in ((-15.3,-1),(-7.1,1)):
        z=wing.z(u,5.0);m.box(min(u+s*.004,u+s*.11),max(u+s*.004,u+s*.11),5.95,9.6,z-.15,z-.02,'metal',TR,'')
    # the paved lot along the road front (parked cars in the aerials); pale joints and patches
    X=[-15.05,-11.2,-7.35,-3.7,0.,3.55,7.1,10.3,13.5,16.6,19.75]
    for i,(a,c) in enumerate(zip(X,X[1:])):
        v0=VW if c<=WE+.01 else VN if c<=CE+.01 else EN;v1=10.95
        top=lambda u,v:(u,v,g(u,v)+.03)
        col=('#66645f','#6b6964','#61605c')[i%3]
        Y=[v0+(v1-v0)*k/6 for k in range(7)]
        for p,r in zip(Y,Y[1:]):m.poly([top(a,p),top(c,p),top(c,r),top(a,r)],'concrete',col)
        m.poly([top(c,v1),top(a,v1),(a,v1,g(a,v1)-.35),(c,v1,g(c,v1)-.35)],'concrete',col)
    for u,s_ in ((X[0],-1),(X[-1],1)):
        v0=VW if s_<0 else EN;z=g(u,v0)+.03;P=[(u,v0,z-.35),(u,10.95,z-.35),(u,10.95,z),(u,v0,z)];m.poly(P if s_>0 else P[::-1],'concrete','#66645f')
    # tyres stacked by the far bay door
    tyres(m,19.1,5.75,g(19.1,EN)+.0,5);tyres(m,-14.4,-9.1,g(-14.4,VS),3)

draw.angle=A
build=turned(draw)
