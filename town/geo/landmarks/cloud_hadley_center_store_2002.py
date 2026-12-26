"""Cumberland Farms, Russell Street (Route 9), Hadley (ma-109803_899575): the white convenience store of about 2002 behind its fuel canopy.

FOUND: Cumberland Farms, filling station and shop (OpenStreetMap, ways at this position, brand "Cumberland Farms"; a photograph
 "Cumberland Farms on Route 9, Hadley, MA", April 2003, on gassigns.org, page cumberland.htm; news reports of November 2026 on a
 store incident on Russell Street, boston.com). The fuel canopy north of the shop has no record of its own and is not modelled.
SEEN (the 2003 photograph, through the canopy's columns): white front, a gabled porch over the entrance on white square columns
 (paired at its left end), a white sign band with blue lettering, glazed entrance in the middle, grey-green shingle roof, a white
 cupola on the ridge. The 2026 interior photograph: large white-framed shop windows. Aerials of 2021 and 2025: roof shape, the two
 gablets on the south slope, the row of machines behind a parapet on the south, the walk and parking in front.
MEASURED (2015 public laser scan): main roof (eaves 4.1 and 4.45, ridge 8.9, slope .665), cross gable over the entrance (ridge 8.17,
 slope .675), the two gablets (ridge 6.75), cupola (top about 11.7), the low south deck and its machines.
INFERRED: wall lines .3 m inside the roof edges, column places, window sizes.
INVENTED: window places, both end walls, the whole south side, meters, vents, freezer, bottle cage, bollards, bins, gutters.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_hadley_center_common import *

NAME='cloud_hadley_center_store_2002';IDS=['ma-109803_899575'];A=4.85;SEAT={'ma-109803_899575':0.}
WHT='#e0e1db';TRM='#eeece4';TR2='#cfd0ca';RF='#666e68';DECK='#8b8c88';CONC='#aaa79e';IRON='#2a2d30';BLUE='#23498f';RED='#8f2b24'
GL=('#26343b','#33434b','#202e34','#3a4a52')

UW,UE,VS,VN,VA=-10.55,11.15,-8.0,5.4,-10.95       # walls
K=.665                                              # main slope
PC,PK,PU0,PU1,PV=3.57,.675,-1.75,8.85,7.45          # porch gable: ridge line, slope, walls, front
DV=((-3.75),(3.85))                                 # gablets
CU,CV=3.3,-1.55

def bodies():
    k=dict(slot='roof_asphalt',color=RF,trim=TRM,thick=.2)
    main=Body((UW-.3,UE+.3,VS-.25,5.75),[(0,-K,7.93),(0,K,9.93)],**k)
    porch=Body((PU0-.25,PU1+.25,-.7,7.75),[(PK,0,8.17-PK*PC),(-PK,0,8.17+PK*PC)],**k)
    g=[Body((u-1.3,u+1.3,VS-.2,-4.3),[(.65,0,6.75-.65*u),(-.65,0,6.75+.65*u)],**k) for u in DV]
    return main,porch,g

def plate(f,x,z,w=.3,h=.4,color='#c9cac4'):bx(f,x-w/2,x+w/2,0,.09,z,z+h,color,'metal','b')

def win(x,z0,z1,w,n=2,h=2,i=0):return shop(x,w,z0,z1,n,h,TRM,glass=GL[i%4],depth=.14)

def pane_door(f,o):
    """The white frame and push bar of a glazed shop door."""
    a,b,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];c=(a+b)/2
    for x0,x1,c0,c1 in ((a,b,z0,z0+.22),(a,a+.09,z0+.22,z1),(b-.09,b,z0+.22,z1),(c-.07,c+.07,z0+.22,z1),(a+.09,b-.09,z1-.11,z1)):q(f,x0,x1,c0,c1,-.11,TRM,'metal')
    for x0,x1 in ((a+.14,c-.12),(c+.12,b-.14)):bx(f,x0,x1,-.11,-.06,1.02,1.08,'#8d9194','metal','b')

def units(m,lod):
    for i,(u,w) in enumerate(((-9.3,1.0),(-6.4,1.5),(-3.9,1.0),(-1.3,.9),(1.2,1.0),(3.6,1.4),(5.2,.8),(6.8,.9),(9.0,1.2))):
        v=-9.5;h=1.2 if w>1.2 else 1.05
        m.box(u-w/2,u+w/2,v-.55,v+.55,3.88,3.9+h,'metal_panel','#b9bbb5' if i%3 else '#a9aca8','d')
        if lod:continue
        m.tube((u,v,3.9+h),(u,v,3.96+h),min(.36,w*.36),n=10,slot='metal',color='#565b5c')
        m.box(u-w*.35,u+w*.35,v-.57,v-.55,4.15,3.75+h,'metal','#6c7173','')
        m.tube((u+w/2,v+.3,4.2),(u+w/2+.25,v+.3,4.2),.035,n=5,slot='metal',color='#d5d3ca',caps=False)

def cupola_(m,lod):
    u,v=CU,CV
    def b(h,z0,z1,color=TRM,skip='d',slot='wood'):m.box(u-h,u+h,v-h,v+h,z0,z1,slot,color,skip)
    b(.98,8.1,9.55,WHT,'du','clapboard');b(1.08,9.55,9.72,TRM,'');b(.82,9.72,11.0,WHT);b(1.0,11.0,11.18,TRM,'')
    e=1.04;P=[(u-e,v-e,11.18),(u+e,v-e,11.18),(u+e,v+e,11.18),(u-e,v+e,11.18)];top=(u,v,11.85)
    for i in range(4):m.poly([P[i],P[(i+1)%4],top],'roof_seam','#565d60')
    if lod:return
    m.tube((u,v,11.75),(u,v,12.6),.025,n=5,slot='metal',color=IRON,caps=False)
    m.lathe([(0,11.93),(.1,12.02),(0,12.11)],6,(u,v),'metal','#6b6347',False)
    m.tube((u-.45,v,12.4),(u+.42,v,12.4),.018,n=4,slot='metal',color=IRON,caps=False)
    m.poly([(u-.45,v,12.3),(u-.22,v,12.4),(u-.45,v,12.52)],'metal',IRON);m.poly([(u-.45,v,12.52),(u-.22,v,12.4),(u-.45,v,12.3)],'metal',IRON)
    h=.82
    for a,c in (((u-h,v-h),(u+h,v-h)),((u+h,v-h),(u+h,v+h)),((u+h,v+h),(u-h,v+h)),((u-h,v+h),(u-h,v-h))):
        def fn(f,L):
            q(f,.3,L-.3,9.92,10.85,.006,'#8f928f','wood')
            for i in range(7):
                z=9.94+i*.128;f.poly([(L-.31,-.008,z+.08),(.31,-.008,z+.08),(.31,-.045,z),(L-.31,-.045,z)],'wood',TRM)
            for x0,x1,z0,z1 in ((.22,.3,9.86,10.93),(L-.3,L-.22,9.86,10.93),(.3,L-.3,9.84,9.92),(.3,L-.3,10.85,10.95)):bx(f,x0,x1,0,.055,z0,z1,TRM,'wood','b')
            for x in (0,L-.11):bx(f,x,x+.11,0,.03,9.72,11.0,TRM,'wood','b')
        face(m,a,c,fn)

def porch_(m,lod):
    zr=lambda u:min(PK*(u-PC)+8.17,-PK*(u-PC)+8.17)
    a,b=PU0-.12,PU1+.12;z0,z1=3.2,4.34
    # sign band round three sides and the white ceiling
    m.box(a,b,PV-.3,PV,z0,z1,'wood',WHT,'')
    for u0,u1 in ((a,a+.3),(b-.3,b)):m.box(u0,u1,VN+.002,PV-.3,z0,z1-.01,'wood',WHT,'')
    m.poly([(a+.3,VN,z0+.2),(a+.3,PV-.3,z0+.2),(b-.3,PV-.3,z0+.2),(b-.3,VN,z0+.2)],'wood',TR2)
    # the pediment
    P=[(PU0,PV-.04,z1),(PU0,PV-.04,zr(PU0)-.19),(PC,PV-.04,zr(PC)-.19),(PU1,PV-.04,zr(PU1)-.19),(PU1,PV-.04,z1)]
    m.poly(P,'clapboard',WHT)
    if not lod:m.poly([(x,y-.12,z) for x,y,z in P[::-1]],'wood',TR2)
    for u in (PU0+.2,PU0+.66,PU1-.66,PU1-.2):
        m.box(u-.14,u+.14,PV-.36,PV-.08,-.3,z0,'wood',TRM,'du')
        if lod:continue
        m.box(u-.18,u+.18,PV-.4,PV-.04,-.2,.22,'wood',TRM,'d');m.box(u-.175,u+.175,PV-.395,PV-.045,z0-.18,z0-.004,'wood',TR2,'')
    if lod:
        letters(m,'Cumberland Farms',PC,PV,3.5,.55,math.pi,.02,'paint',BLUE,'sans',lod);return
    m.box(a-.07,b+.07,PV-.02,PV+.09,z1-.1,z1+.07,'wood',TRM,'');m.box(a-.04,b+.04,PV,PV+.05,z0,z0+.09,'wood',TRM,'')
    letters(m,'Cumberland Farms',PC,PV+.004,3.55,.56,math.pi,.035,'paint',BLUE,'sans',lod)
    # rake boards
    for p,r in ((PU0-.05,PC),(PC,PU1+.05)):
        za,zb=zr(p)-.19,zr(r)-.19
        m.poly([(r,PV+.03,zb-.2),(p,PV+.03,za-.2),(p,PV+.03,za),(r,PV+.03,zb)],'wood',TRM)
        m.poly([(p,PV+.03,za-.2),(r,PV+.03,zb-.2),(r,PV-.04,zb-.2),(p,PV-.04,za-.2)],'wood',TR2)
    # half round louvre in the pediment
    def fn(f,L):
        c=L/2;r=.72;z=5.55;S=[(c+r*math.cos(math.pi*i/12),z+r*math.sin(math.pi*i/12)) for i in range(13)]
        f.poly([(x,-.01,w) for x,w in [(c-r,z)]+S[::-1][1:]],'wood','#7f8584')
        for (x0,w0),(x1,w1) in zip(S,S[1:]):
            o=lambda x,w,k:(c+(x-c)*k,z+(w-z)*k)
            f.poly([(a_,-.035,c_) for a_,c_ in (o(x0,w0,1.13),o(x1,w1,1.13),(x1,w1),(x0,w0))][::-1],'wood',TRM)
        bx(f,c-r-.14,c+r+.14,0,.07,z-.1,z,TRM,'wood','b')
        for i in range(1,5):q(f,c-r*math.sqrt(1-(i/5.2)**2),c+r*math.sqrt(1-(i/5.2)**2),z+i*.13,z+i*.13+.045,.025,TRM,'wood')
    face(m,(PC+1.2,PV-.04),(PC-1.2,PV-.04),fn)
    # lamps in the ceiling
    for u in (PC-2.6,PC,PC+2.6):m.box(u-.16,u+.16,6.3,6.62,z0+.15,z0+.195,'lit_glass','#e6dfbc','u')

def front(m,g,lod):
    """Walk before the door and what stands on it."""
    m.box(UW-.5,UE+.2,VN,8.3,-.7,.012,'concrete',CONC,'d')
    if lod:return
    for u in (-9.4,-7.2,-5.0,-2.8,.3,6.9,9.7):
        m.tube((u,8.55,-.45),(u,8.55,.92),.085,n=8,slot='metal',color='#c9a53a')
    # ice freezer
    m.box(-10.2,-8.2,5.46,6.2,.012,1.85,'metal_panel','#dfe3e4','d')
    for u in (-9.72,-8.72):m.box(u-.42,u+.42,6.2,6.23,.35,1.6,'metal_panel','#c9d2d6','');m.box(u+.26,u+.3,6.23,6.27,.85,1.25,'metal',IRON,'')
    letters(m,'ICE',-9.22,6.23,1.62,.19,math.pi,.008,'paint',BLUE,'sans',lod)
    # cage of gas bottles
    u0,u1,v0,v1=-3.5,-2.2,5.46,6.1
    for u in (u0,u1,(u0+u1)/2):
        for v in (v0,v1):m.box(u-.02,u+.02,v-.02,v+.02,.012,1.743,'metal','#a9aeb0','d')
    for z in (.1,.9,1.72):
        m.box(u0,u1,v1-.015,v1+.015,z,z+.035,'metal','#a9aeb0','')
        for u in (u0,u1):m.box(u-.015,u+.015,v0,v1,z,z+.035,'metal','#a9aeb0','')
    for i in range(1,13):u=u0+(u1-u0)*i/13;m.box(u-.006,u+.006,v1-.006,v1+.006,.093,1.714,'metal','#a9aeb0','')
    for z in (.12,.92):
        for i in range(3):
            u=u0+.24+i*.41;m.tube((u,5.77,z),(u,5.77,z+.42),.15,n=9,slot='metal',color='#d6d8d4');m.tube((u,5.77,z+.42),(u,5.77,z+.54),.07,n=7,slot='metal',color='#d6d8d4')
    # bin and air freshly invented box by the door
    for u,c in ((PC-1.75,'#3d4a44'),(PC+1.75,'#3d4a44')):m.tube((u,6.0,.012),(u,6.0,.98),.27,n=10,slot='metal',color=c);m.tube((u,6.0,.98),(u,6.0,1.08),.3,.17,10,'metal','#2c3531')
    m.box(5.9,6.45,7.55,7.95,.012,1.05,'metal_panel',RED,'d');m.box(5.95,6.4,7.95,7.97,.45,.95,'glass',GL[0],'')

def draw(m,b,lod,pieces):
    gr=ground(IDS[0],uv(b['ring'],A),0.)
    main,porch,gab=bodies()
    def Z(name,u0,u1,v0,v1,bod,deck=0,**o):
        return dict(name=name,poly=shp.geometry.polygon.orient(box(u0,v0,u1,v1)),deck=deck,top=.4,roof=True,o=dict(bodies=bod,**o))
    zones=[Z('shop',UW,UE,VS,VN,[main,porch]+gab),Z('porch',PU0,PU1,VN,PV,[porch],open=True),
           Z('rear',UW,UE,VA,VS,[],deck=3.9,par=.28,decks=('roof_membrane',DECK))]
    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);n=z['name'];o=[]
        lo=min(p0[1],p1[1]) if s in 'EW' else min(p0[0],p1[0]);hi=lo+L
        inside=lambda c,w:lo+w/2+.12<c<hi-w/2-.12
        if n=='shop':
            if s=='N':
                o=[win(X(c),.6,2.85,1.7,2,2,i) for i,c in enumerate((-6.9,-5.0)) if inside(c,1.7)]
                o+=[win(X(c),.6,2.85,1.5,2,2,i) for i,c in enumerate((-.6,1.1,6.0,7.7)) if inside(c,1.5)]
                o+=[win(X(c),.9,2.85,1.3,2,2,3) for c in (10.0,) if inside(c,1.3)]
                if inside(PC,2.0):
                    o+=[dict(door(X(PC),.02,1.9,2.3,TRM,TRM,True,nostep=True),set='door'),win(X(PC),2.45,2.95,1.9,4,1,1)]
            elif s=='E':o=[win(X(c),.8,2.85,1.6,2,2,i) for i,c in enumerate((1.4,3.6)) if inside(c,1.6)]
            elif s=='W':
                o=[win(X(2.8),1.0,2.6,1.2,2,2,2)] if inside(2.8,1.2) else []
                if inside(-5.4,1.0):o+=[dict(door(X(-5.4),.02,1.0,2.12,'#c6c8c2',TRM,False,nostep=True),set='side')]
        elif n=='rear':
            if s=='S':
                o=[dict(door(X(c),.02,1.0,2.12,'#8d938f',TRM,False,nostep=True),set='side') for c in (-6.0,5.0) if inside(c,1.0)]
        def dress(f,L,o):
            a,b_=f.ends
            if lod:return
            band(f,o,-.05,.32,'#8f8d86',.03,'concrete',a,b_)
            splash(f,o,WHT,'clapboard',.42,.008)
            corner_boards(f,.32,min(at(f.top,0),at(f.top,L,False))-.05,TRM,.17,.035)
            for w in o:
                if w.get('set')=='door':pane_door(f,w);casing(f,w,TRM,.12,.04);continue
                casing(f,w,TRM,.09,.035)
                if w.get('set')=='side':bx(f,w['x1']-.14,w['x1']-.08,-.2,-.1,.98,1.1,'#8d9194','metal','b');pack(f,(w['x0']+w['x1'])/2,2.5)
            if s=='N' and n=='shop':
                for x in (-9.0,):
                    if lo+.3<x<hi-.3:pack(f,X(x),3.0)
                if lo<UW+.1:spout(f,L-.22,color=TRM)
                if hi>UE-.1:spout(f,.22,color=TRM)
            if s in 'EW' and n=='shop' and L>6:
                c=X(-1.3)
                louvre(f,c,.9,5.6,6.7)
                band(f,o,3.75,3.93,TRM,.048,'wood',a+.21,b_-.21)
                if s=='E':plate(f,X(-3.0),1.2);streaks(f,X(1.2),X(4.0),.75,WHT,'clapboard',5,3);pack(f,X(-4.0),2.9)
                else:meter(f,X(.2),n=2);gas(f,X(-1.6));streaks(f,X(-1.8),X(-.8),5.55,WHT,'clapboard',9,3)
            if s=='S' and n=='rear':
                for x in (-9.9,.4,10.4):spout(f,X(x),3.8,TRM)
                if lo<-2<hi:meter(f,X(-2.6),n=3);gas(f,X(1.8));hood(f,X(8.0),2.6);hood(f,X(-8.4),2.6)
                streaks(f,X(-4.0),X(-1.0),3.85,WHT,'clapboard',3,4);streaks(f,X(6.0),X(8.0),2.55,WHT,'clapboard',4,3)
            if s=='S' and n=='shop':
                for c in DV:
                    if inside(c,1.0):louvre(f,X(c),.55,4.75,5.55)
        return dict(color=WHT,slot='clapboard',ops=o,extra=dress)
    stand(m,zones,lod,-.7,look,cope=TRM,g=gr)
    porch_(m,lod);cupola_(m,lod);units(m,lod);front(m,gr,lod)
    if lod:return
    # the main eave goes on under the porch gable's overhang
    for u0,u1 in ((PU0-.251,PU0+.02),(PU1-.02,PU1+.251)):
        z=lambda v:7.93-K*v-.012
        va,vb=((7.93-(8.17-PK*abs(u-PC)))/K-.03 for u in (u0,u1))                # up to where the two roofs cross
        m.poly([(u0,5.75,z(5.75)),(u0,va,z(va)),(u1,vb,z(vb)),(u1,5.75,z(5.75))][::-1],'roof_asphalt',RF)
        m.poly([(u1,5.75,z(5.75)-.2),(u0,5.75,z(5.75)-.2),(u0,5.75,z(5.75)),(u1,5.75,z(5.75))],'wood',TRM)
        m.poly([(u0,5.75,z(5.75)-.2),(u0,5.4,z(5.4)-.2),(u1,5.4,z(5.4)-.2),(u1,5.75,z(5.75)-.2)],'wood',TRM)
    for u,s_ in ((PU0-.25,-1),(PU1+.25,1)):            # and closes the small wedge the porch eave leaves open there
        pz=8.17-PK*abs(u-PC);va,vb=(7.93-pz)/K,(7.93-pz+.2)/K
        P=[(u-s_*.003,va,pz),(u-s_*.003,vb+.02,pz),(u-s_*.003,vb+.02,pz-.21)]
        m.poly(P,'wood',TRM);m.poly(P[::-1],'wood',TRM)
    # ridge caps, gutters along both eaves, roof vents
    ridgecap(m,UW-.27,CU-1.1,-1.5,8.93,K,RF,.2);ridgecap(m,CU+1.1,UE+.27,-1.5,8.93,K,RF,.2)
    zn=7.93-K*5.75
    gutter(m,UW-.3,PU0-.13,5.75,zn-.03,1,TRM);gutter(m,PU1+.13,UE+.3,5.75,zn-.03,1,TRM)
    zs=9.93+K*(VS-.25)
    for u0,u1 in ((UW-.3,DV[0]-1.32),(DV[0]+1.32,DV[1]-1.32),(DV[1]+1.32,UE+.3)):gutter(m,u0,u1,VS-.25,zs-.03,-1,TRM)
    for u,v in ((-7.5,.6),(-4.6,1.2),(9.4,-3.0)):
        z=min(7.93-K*v,9.93+K*v);m.tube((u,v,z-.15),(u,v,z+.45),.07,n=7,slot='metal',color='#6f7274')
    # rail of the parapet's screen on the south
    for i in range(12):u=UW+.15+(UE-UW-.3)*i/11;m.box(u-.03,u+.03,VA+.1,VA+.16,4.1,4.35,'metal',TR2,'d')
    m.box(UW+.1,UE-.1,VA+.1,VA+.16,4.35,4.41,'metal',TR2,'')

draw.angle=A
build=turned(draw)
