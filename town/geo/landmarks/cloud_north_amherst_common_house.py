"""Common house of Cherry Hill Cohousing (until 2022 Pioneer Valley Cohousing), North Amherst, 1994.

MEASURED (laser scan of 2015): main ridge 9.5 m at 26 degrees; the lower east part (ridge 7.85 m); the two cross wings (ridge 7.85 m,
35 degrees) to north and south; the octagonal pavilion at the north-west corner (eaves about 4.4 m, peak 7.3 m); ground falling about
2.3 m from the east terrace to the west side; chimney near the west end.
FOUND (photographs, only looked at): the architects' pages (marykrausarchitect.com/projects/pioneer-valley-cohousing/ and
facdarchitects.com/project/pioneer-valley/): red roofs, cream clapboard, white rake boards, sage green window trim and belt course,
timber brackets in the gables, red boards over main-floor windows; the north wing's gable end; west gable painted red with two five-sided windows above two pairs of windows; the raised octagonal porch
with posts, rail and pointed roof; the entrance porch with cedar shingles in its gable, timber posts, rails, broad steps and an open
corner, and a higher gable with a round window behind it. MassGIS aerial 2025: red-brown roof, solar panels on the south slope.
INFERRED: that the entrance porch in the photograph is the east end (roof forms, terrace, the higher gable to its left); floor height.
MADE UP: the south side with its deck, the small north porch and its door, sizes of openings, the lattice under the pavilion, lamps.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_north_amherst_homes_common import *
from shapely.geometry import box

NAME,IDS='cloud_north_amherst_common_house',['toa-5765']
ANGLE=16.2
SEAT={'toa-5765':0.27}

CREAM='#d6d3c6';ROOF='#84524a';WHITE='#e0ded4';SAGE='#8d9b86';CEDAR='#a86c45';REDW='#8a3237';TIMBER='#644232';DECK='#8b7a68'
STEEL='#3a3f45';BRICK='#8c4b3c';PANEL='#27313f';FF=1.55;FOOT=-2.6;LOW=-.4

def draw(m,lod):
    def W(x,w,z0,z1,**k):return O(x,w,z0,z1,trim=SAGE,cols=k.pop('cols',2),rows=k.pop('rows',2),**k)
    pair=lambda x,z0=2.35,z1=3.95,w=2.0:W(x,w,z0,z1,lights=2)
    def walls(a,b,top,ops=(),c=CREAM,foot=FOOT,cor=(False,False),slot='clapboard'):
        wall(m,a,b,foot,top,c,ops,lod,slot,corners=cor,trim=WHITE)
        if lod:return
        L=math.dist(a,b);dx,dy=(b[0]-a[0])/L,(b[1]-a[1])/L
        for o in ops:                                                  # the red board over the main floor's windows
            if o['kind']=='win' and 3.5<o['z1']<4.0:
                x0,x1=o['x0']-.08,o['x1']+.08;z=o['z1']+.16
                plank(m,(a[0]+dx*x0+dy*.03,a[1]+dy*x0-dx*.03,z),(a[0]+dx*x1+dy*.03,a[1]+dy*x1-dx*.03,z),.05,.09,REDW)
    def vface(u,pts,face_,c,slot='clapboard'):
        P=[(u,v,z) for v,z in pts];n=sum(P[i][1]*P[(i+1)%len(P)][2]-P[(i+1)%len(P)][1]*P[i][2] for i in range(len(P)))
        m.poly(P if (n>0)==(face_>0) else P[::-1],slot,c)
    def brace(u,v,z,du,dv,size=.9):
        """Curved timber bracket under an overhang: from the wall at (u,v) out by (du,dv), its top at z."""
        if lod:return
        P=[(u,v,z-size*1.15),(u+du*.45,v+dv*.45,z-size*.72),(u+du*.8,v+dv*.8,z-size*.32),(u+du,v+dv,z-.06)]
        for a,b in zip(P,P[1:]):plank(m,a,b,.085,.11,SAGE)
        plank(m,(u,v,z-.08),(u+du,v+dv,z-.08),.12,.13,SAGE);plank(m,(u,v,z-size*1.3),(u,v,z-.02),.16,.09,SAGE)
    def rail(a,b,z,n_=None):
        L=math.dist(a,b)
        if lod:
            plank(m,(*a,z+.95),(*b,z+.95),.07,.09,TIMBER);return
        plank(m,(*a,z+.96),(*b,z+.96),.09,.08,TIMBER);plank(m,(*a,z+.14),(*b,z+.14),.06,.07,TIMBER)
        n=max(1,int(L/.16))
        for i in range(n+1):
            t=i/n;x=a[0]+(b[0]-a[0])*t;y=a[1]+(b[1]-a[1])*t;w=.055 if i in(0,n) else .022
            m.box(x-w,x+w,y-w,y+w,z+(0 if i in(0,n) else .18),z+(1.06 if i in(0,n) else .92),'paint',TIMBER,'d')
    # ------------------------------------------------ main roof and walls
    mz=lambda v:9.5-.5*abs(v+1.5)
    u0,u1=-15.55,9.65
    roof(m,[(u0,-1.5,9.5),(u1,-1.5,9.5),(u1,6.95,mz(6.95)),(u0,6.95,mz(6.95))],ROOF,(1,2,3),lod,trim=WHITE)
    roof(m,[(u0,-10.15,mz(-10.15)),(u1,-10.15,mz(-10.15)),(u1,-1.5,9.5),(u0,-1.5,9.5)],ROOF,(0,1,3),lod,trim=WHITE)
    under=lambda v:mz(v)-.17
    # west gable end: two pairs of windows and a small one below, two five-sided windows above
    top=[(0,under(6.6)),(8.1,under(-1.5)),(15.9,under(-9.3))];X=lambda v:6.6-v
    ops=[pair(X(2.5),w=1.8),pair(X(-4.1),w=1.8),pair(X(-7.75),2.6,3.75,1.55),
         W(X(-7.9),1.0,-.55,.45),W(X(-1.2),1.0,-.55,.45),O(X(3.9),1.1,-1.6,.55,'door',leaf='#5d6b58',trim=SAGE)]
    walls((-14.9,6.6),(-14.9,-9.3),top,ops,cor=(True,True))
    for v,s in ((2.5,1),(-4.1,-1)):                                   # five-sided windows
        w=1.15;z0,zs,zp=5.05,5.85,6.45
        P=[(v+w,z0),(v+w,zs),(v+.15*s,zp),(v-w,zs),(v-w,z0)]
        vface(-14.93,P,-1,'#34434c','glass')
        if not lod:
            for (a,za),(b,zb) in zip(P,P[1:]+P[:1]):plank(m,(-14.95,a,za),(-14.95,b,zb),.11,.11,SAGE)
            plank(m,(-14.945,v,z0),(-14.945,v,zs+.4),.04,.04,SAGE)
    hi=(under(-1.5)-6.85)/.5
    vface(-14.925,[(-1.5+hi,6.85),(-1.5,under(-1.5)),(-1.5-hi,6.85)],-1,REDW,'board_batten')
    plank(m,(-14.96,-1.5+hi+.1,6.82),(-14.96,-1.5-hi-.1,6.82),.08,.16,SAGE)
    for v in (1.5,-4.5):brace(-14.95,v,under(v),-.55,0,1.05)
    brace(-14.95,6.45,under(6.45),-.55,0,.9);brace(-14.95,-9.15,under(-9.15),-.55,0,.9)
    # north wall of the main part and its small porch beside the wing
    walls((-.8,6.6),(-10.5,6.6),5.22,[pair(2.0),O(5.0,1.9,FF,FF+2.45,'door',leaf='#7a4c33',trim=SAGE,side=.35),pair(8.0)],foot=LOW-.3)
    walls((-10.5,6.6),(-14.9,6.6),5.22,[pair(2.2)],cor=(False,True))
    roof(m,[(-7.6,6.6,4.95),(-7.6,8.3,4.45),(-.75,8.3,4.45),(-.75,6.6,4.95)],ROOF,(0,1),lod,trim=WHITE)
    m.box(-7.4,-.82,6.62,8.3,FF-.2,FF-.01,'wood',DECK,'')
    for u in (-7.3,-4.2,-.95):
        m.box(u-.09,u+.09,8.08,8.26,LOW-.6,4.28,'paint',TIMBER,'d')
    rail((-7.3,8.17),(-4.3,8.17),FF);rail((-4.1,8.17),(-2.4,8.17),FF)
    for i in range(7):                                                 # steps down to the north
        m.box(-2.25,-1.0,8.32+i*.29,8.61+i*.29,LOW-.6,FF-(i+1)*.2,'wood',DECK,'d')
    # south wall
    walls((-14.9,-9.3),(-.5,-9.3),5.42,[pair(2.0),pair(5.2),O(9.6,1.9,FF,FF+2.3,'french',trim=SAGE,lights=2,cols=2),pair(12.6),
          W(2.0,1.0,.2,1.0),W(5.2,1.0,.2,1.0)],foot=LOW-1.2,cor=(False,False))
    # ------------------------------------------------ cross wings, ridge along v
    wz=lambda u:7.85-.7*abs(u-4.2)
    for ua,ub,v_end,v_in,v_roof,face_ in ((-.8,9.2,10.9,6.6,1.5,1),(-.5,9.2,-12.9,-9.3,-4.0,-1)):
        oh=v_end+face_*(.6 if face_>0 else .03);a,b=sorted((v_roof,oh))
        roof(m,[(-1.6,a,wz(-1.6)),(4.2,a,7.85),(4.2,b,7.85),(-1.6,b,wz(-1.6))],ROOF,(0,2,3) if face_<0 else (2,3),lod,trim=WHITE)
        roof(m,[(4.2,a,7.85),(10.0,a,wz(10.0)),(10.0,b,wz(10.0)),(4.2,b,7.85)],ROOF,(0,1,2) if face_<0 else (1,2),lod,trim=WHITE)
        w=ub-ua;xr=ub-4.2 if face_>0 else 4.2-ua
        T=[(0,wz(ub if face_>0 else ua)-.17),(xr,7.68),(w,wz(ua if face_>0 else ub)-.17)]
        ends=((ub,v_end),(ua,v_end)) if face_>0 else ((ua,v_end),(ub,v_end))
        walls(*ends,T,[pair(2.6),pair(w-2.6),W(2.6,1.0,.35,1.2),W(w-2.6,1.0,.35,1.2),*([O(xr,.7,5.4,6.1,'louvre',trim=SAGE)] if face_<0 else [])],
              foot=LOW-1.0,cor=(True,True))
        if not lod:
            z=4.45;h=(7.68-z)/.7-.05;h=min(h,w/2-.1)
            plank(m,(4.2-h,v_end+face_*.05,z),(4.2+h,v_end+face_*.05,z),.08,.14,SAGE)
        for u in (ua+1.6,4.2,ub-1.6):brace(u,v_end+face_*.11,wz(u)-.17,0,face_*(.5 if face_>0 else .06),.95)
    # sides of the wings
    walls((-.8,10.9),(-.8,6.6),wz(-.8)-.17,[pair(2.0,w=1.7)],foot=LOW-.8,cor=(False,False))
    walls((9.2,8.9),(9.2,10.9),wz(9.2)-.17,foot=LOW)
    walls((-.5,-9.3),(-.5,-12.9),wz(-.5)-.17,[pair(1.8,w=1.7)],foot=LOW-.8)
    walls((9.2,-12.9),(9.2,-9.3),wz(9.2)-.17,[pair(1.8,w=1.7)],foot=LOW)
    # the main walls seen above the wing roofs, and the short return at the south-east corner
    def tri(v,face_,pts):
        P=[(u,v,z) for u,z in pts];n=sum(P[i][0]*P[(i+1)%3][2]-P[(i+1)%3][0]*P[i][2] for i in range(3))
        m.poly(P if (n>0)==(face_<0) else P[::-1],'clapboard',CREAM)
    for v,face_,t in ((-9.3,-1,5.42),(6.6,1,5.25)):
        d=(7.85-t)/.7
        for s,u in ((1,9.25),(-1,-.5 if v<0 else -.8)):tri(v,face_,[(4.2+s*d,t),(u,wz(u)-.02),(u,t)])
    m.poly([(9.2,-9.3,LOW),(9.25,-9.3,LOW),(9.25,-9.3,wz(9.25)-.05),(9.2,-9.3,wz(9.2)-.05)],'clapboard',CREAM)
    # ------------------------------------------------ the higher gable over the east part
    ez=lambda v:7.85-.5*abs(v-1.6)
    vface(9.25,[(-5.42,ez(-5.4)-.3),(1.6,7.5),(6.6,ez(6.6)-.3),(6.6,under(6.6)),(-1.5,under(-1.5)),(-5.42,under(-5.42))],1,CREAM)
    walls((9.25,-9.3),(9.25,-5.42),[(0,under(-9.3)),(3.88,under(-5.42))],[pair(1.9,w=1.6)],foot=LOW)
    hi=(under(-1.5)-7.75)/.5
    vface(9.28,[(-1.5-hi,7.75),(-1.5+hi,7.75),(-1.5,under(-1.5))],1,CEDAR,'wall_shingle')
    plank(m,(9.31,-1.5-hi-.3,7.7),(9.31,-1.5+hi+.3,7.7),.07,.15,SAGE)
    n=14;r=.42                                                          # round window
    for rr,d,sl,c in ((r+.11,9.31,'paint',SAGE),(r,9.34,'glass','#34434c')):
        vface(d,[(-3.4+rr*math.cos(2*math.pi*i/n),7.0+rr*math.sin(2*math.pi*i/n)) for i in range(n)],1,c,sl)
    brace(9.32,-1.5,under(-1.5),.32,0,1.25)
    for v in (1.2,-4.2):brace(9.3,v,under(v),.33,0,.8)
    # ------------------------------------------------ lower east part and the entrance porch
    roof(m,[(9.27,1.6,7.85),(17.85,1.6,7.85),(17.85,9.3,ez(9.3)),(9.27,9.3,ez(9.3))],ROOF,(1,2),lod,trim=WHITE)
    roof(m,[(9.27,-5.95,ez(-5.95)),(17.85,-5.95,ez(-5.95)),(17.85,1.6,7.85),(9.27,1.6,7.85)],ROOF,(0,1),lod,trim=WHITE)
    walls((11.3,8.9),(9.2,8.9),ez(8.9)-.17,foot=LOW,cor=(True,False))
    walls((14.3,6.0),(11.3,6.0),ez(6.0)-.17,[pair(1.5,w=1.7)],foot=LOW,cor=(True,False))
    walls((11.3,6.0),(11.3,8.9),[(0,ez(6.0)-.17),(2.9,ez(8.9)-.17)],[W(1.45,1.0,FF+.7,FF+2.3,cols=2)],foot=LOW)
    walls((9.25,-5.4),(14.3,-5.4),ez(-5.4)-.17,[pair(2.5)],foot=LOW,cor=(False,True))
    Y=lambda v:v+5.4
    walls((14.3,-5.4),(14.3,6.0),[(0,ez(-5.4)-.17),(7.0,ez(1.6)-.17),(11.4,ez(6.0)-.17)],
          [pair(Y(-3.0),FF+.7,FF+2.3),O(Y(.4),1.15,FF,FF+2.45,'door',leaf='#7a4c33',trim=SAGE,transom=.36,tn=3),W(Y(1.65),.75,FF+.7,FF+2.3,cols=2),pair(Y(3.9),FF+.7,FF+2.3)],cor=(True,True))
    m.box(11.33,14.33,6.02,8.9,FF-.245,FF-.005,'wood',DECK,'')
    for u,v in ((11.45,8.75),(14.35,8.75)):
        m.box(u-.09,u+.09,v-.09,v+.09,FF,3.98,'paint',TIMBER,'d');m.box(u-.11,u+.11,v-.11,v+.11,LOW-.3,FF-.25,'paint',TIMBER,'du')
    if not lod:
        for v in (-5.15,-.45,2.25,5.75):m.box(14.31,14.39,v-.1,v+.1,FF,4.0,'paint',SAGE,'')
    m.box(14.33,17.3,-5.4,8.9,FF-.24,FF,'wood',DECK,'')
    if not lod:
        for v in (-.3,1.1):
            lamp(m,14.31,v+ (-.55 if v<0 else .55),FF+1.9,1,0)
    posts=(-5.2,-2.25,1.6,5.2,8.7)
    for v in posts:
        m.box(17.02,17.22,v-.1,v+.1,FF,4.0,'paint',TIMBER,'d')
        m.box(17.0,17.24,v-.12,v+.12,LOW-.3,FF-.25,'paint',TIMBER,'du')
        if not lod:
            for s in (-1,1):
                if -5.3<v+s*.6<8.8:plank(m,(17.12,v+s*.08,3.35),(17.12,v+s*.62,3.95),.09,.1,TIMBER)
    m.box(16.98,17.26,-5.45,8.95,3.92,4.14,'paint',SAGE,'')
    for v in (-5.3,8.8):m.box(14.32,16.97,v-.1,v+.1,3.93,4.13,'paint',SAGE,'')
    # cedar shingles in the porch gable
    hb=(ez(1.6)-.17-4.14)/.5
    vface(17.12,[(1.6-hb+.01,4.14),(1.6+hb-.01,4.14),(1.6,ez(1.6)-.17)],1,CEDAR,'wall_shingle')
    vface(17.06,[(1.6+hb-.01,4.14),(1.6-hb+.01,4.14),(1.6,ez(1.6)-.17)],-1,'#b8b09a')
    for v in (-.6,3.8):brace(17.15,v,ez(v)-.17,.6,0,1.0)
    brace(17.15,-4.9,ez(-4.9)-.17,.55,0,.75);brace(17.15,8.3,ez(8.3)-.17,.55,0,.75)
    # rails, and broad steps to the terrace
    rail((17.14,-5.2),(17.14,-2.3),FF);rail((17.14,5.25),(17.14,8.7),FF)
    rail((14.45,-5.3),(17.0,-5.3),FF);rail((14.55,8.8),(16.95,8.8),FF);rail((11.65,8.8),(14.15,8.8),FF)
    for i in range(4):
        m.box(17.3+i*.31,17.61+i*.31,-2.15,5.1,.2,FF-(i+1)*.17,'wood',DECK if i%2 else '#968572','d')
    for v in (-2.15,1.6,5.1):
        if not lod:
            plank(m,(17.25,v,FF+.92),(18.45,v,FF+.28),.07,.07,TIMBER);m.box(18.4,18.52,v-.06,v+.06,.2,FF+.3,'paint',TIMBER,'d')
    # ------------------------------------------------ octagonal porch at the north-west corner
    cu,cv=-14.8,7.15
    def oct_(ap):
        R=ap/math.cos(math.pi/8);return [(cu+R*math.cos(math.pi/8+i*math.pi/4),cv+R*math.sin(math.pi/8+i*math.pi/4)) for i in range(8)]
    E=oct_(4.75);apex=(cu,cv,7.35)
    for i in range(8):
        a,b=E[i],E[(i+1)%8];m.poly([(*a,4.35),(*b,4.35),apex],'roof_asphalt',ROOF)
        m.poly([(*b,4.2),(*a,4.2),(cu,cv,7.18)],'paint','#c9c6bb')
        m.poly([(*a,4.2),(*b,4.2),(*b,4.35),(*a,4.35)],'paint',WHITE)
    m.tube((cu,cv,7.2),(cu,cv,7.55),.3,.3,8,'metal','#dcdcd6');m.tube((cu,cv,7.55),(cu,cv,7.68),.42,.06,8,'metal','#dcdcd6')
    house=box(-14.9,-12,12,6.6)
    deck_=Polygon(oct_(4.3)).difference(house)
    F=list(deck_.simplify(.01).exterior.coords)[:-1]
    if not Polygon(F).exterior.is_ccw:F=F[::-1]
    m.poly([(x,y,FF) for x,y in F],'wood',DECK)
    P=oct_(4.18);B=oct_(4.3)
    for i in range(8):
        a,b=B[i],B[(i+1)%8];mid=((a[0]+b[0])/2,(a[1]+b[1])/2)
        if house.contains(Point(mid)):continue
        m.poly([(*a,FF-.28),(*b,FF-.28),(*b,FF),(*a,FF)],'paint',TIMBER)
        a_,b_=P[i],P[(i+1)%8];k_=.2/math.dist(a_,b_);rail((a_[0]+(b_[0]-a_[0])*k_,a_[1]+(b_[1]-a_[1])*k_),(b_[0]+(a_[0]-b_[0])*k_,b_[1]+(a_[1]-b_[1])*k_),FF)
        plank(m,(*P[i],4.06),(*P[(i+1)%8],4.06),.14,.2,TIMBER)
        if not lod:                                                    # lattice under the floor
            for k in range(1,int((FF+1.6)/.5)):
                z=-1.75+k*.5
                if z<FF-.32:plank(m,(*P[i],z),(*P[(i+1)%8],z),.03,.05,'#6f6458')
            n=int(math.dist(P[i],P[(i+1)%8])/.5)
            for k in range(1,n):
                t=k/n;x=P[i][0]+(P[(i+1)%8][0]-P[i][0])*t;y=P[i][1]+(P[(i+1)%8][1]-P[i][1])*t
                m.box(x-.022,x+.022,y-.022,y+.022,FOOT+.5,FF-.29,'paint','#6f6458','du')
    for p in P:
        if house.contains(Point(p)):continue
        m.box(p[0]-.1,p[0]+.1,p[1]-.1,p[1]+.1,FOOT+.3,4.2,'paint',TIMBER,'d')
    # ------------------------------------------------ belt course, chimney, vents, panels, south deck
    def belt(a,b,z=4.3):
        d=math.atan2(b[1]-a[1],b[0]-a[0]);nx,ny=math.sin(d)*.035,-math.cos(d)*.035
        plank(m,(a[0]+nx,a[1]+ny,z),(b[0]+nx,b[1]+ny,z),.06,.13,SAGE)
    belt((-14.9,6.5),(-14.9,-9.2));belt((-14.7,-9.3),(-.6,-9.3),4.6)
    m.box(-12.75,-11.95,-1.85,-1.15,8.6,10.75,'brick',BRICK,'d');m.box(-12.83,-11.87,-1.93,-1.07,10.75,10.9,'concrete','#8f8a80','')
    for u,v in ((-10.2,2.6),(-7.4,4.4)):
        z=mz(v);m.tube((u,v,z-.1),(u,v,z+.45),.17,.17,8,'metal','#cfd0cc');m.tube((u,v,z+.45),(u,v,z+.72),.3,.14,8,'metal','#e2e2dd')
    for r_ in range(3):                                                 # solar panels of the south slope
        va=-8.9+r_*1.75;vb=va+1.6
        for i in range(12 if not lod else 1):
            w=(13.0/12) if not lod else 13.0;a=-14.3+i*w;b=a+w-(.04 if not lod else 0)
            m.poly([(a,va,mz(va)+.1),(b,va,mz(va)+.1),(b,vb,mz(vb)+.1),(a,vb,mz(vb)+.1)],'glass',PANEL)
            if not lod:
                plank(m,(a,va,mz(va)+.07),(b,va,mz(va)+.07),.05,.05,'#9aa0a4')
    deck(m,-7.4,-.55,-11.6,-9.33,FF-.02,LOW-1.0,'#8b7a68',step=False,lod=lod,skirt='#9a9284')
    rail((-7.3,-11.52),(-2.4,-11.52),FF);rail((-7.3,-11.28),(-7.3,-9.4),FF)
    for i in range(7):
        m.box(-2.2+i*0,-.8,-11.9-i*.29,-11.62-i*.29,LOW-.7,FF-(i+1)*.21,'wood',DECK,'d')

from shapely.geometry import Point,Polygon
build=turn(draw,ANGLE)
