"""Lumber yard and hardware store north of College Street, Amherst (toa-9205): one very wide low steel building with a flat-roofed shop front.

READ (OpenStreetMap; business listings, text only): a lumber yard with hardware and home supplies. No page describes the building.
MEASURED (2015 public laser scan): the big gable, 30.5 m wide and 61.5 m long, ridge 9.5 m, eaves 4.5 m; the flat roof of the shop
 along the south-west, rising from 4.0 m in the west to 4.5 m in the east; three units on it; two canopies 4 m high across
 the north end and one 3.6 m high on the west side.
MEASURED (record): the outline, built 1972.
INFERRED: a steel frame in ten bays with metal walls; the customers' door is in the flat-roofed south part, which looks to the street.
INVENTED: the colours, all doors, roll-up doors and windows, the green band, lamps, meters, downspouts, bollards, and the lumber
 on the racks under the canopies. There is no sign on the model.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_downtown_2_common import *

NAME='cloud_downtown_2_lumber';IDS=['toa-9205'];A=-2.35
SEAT={'toa-9205':-.23}   # the model keeps the heights of the scan; the game ground here is that much lower
WAL='#b7bab0';GRN='#3f5a4b';RF='#8d938f';SHOP='#a39279';TR='#e0ded3';CON='#99968d';ROL='#d6d4ca'
G0={0:[.05,.03,.02,-.01,.0,-.01,-.04,.03],1:[.03,-.07],2:[-.07,-.09,-.09,-.13,-.22],3:[-.22,-.25],4:[-.25,-.43],5:[-.43,-.37,-.32,-.31],
 6:[-.31,-.1],7:[-.1,-.13,-.18,-.49],8:[-.49,-.43,-.41,-.38,-.34,-.3,-.25,-.21,-.19,-.18,-.18,-.17,-.14],9:[-.14,-.09,.08,.12,.26,.24,.05]}
RU,RZ,SL=1.45,9.5,.326                          # ridge, its height, slope
LOW=(.027,0,4.5)                                # the shop's roof

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(R,G0,-.23)
    main=Body([(-10.3,-28.2),(17.0,-28.2),(17.0,33.9),(-14.15,33.9),(-14.15,-3.3),(-10.3,-3.3)],[(SL,0,RZ-SL*RU),(-SL,0,RZ+SL*RU)],'roof_seam',RF,GRN,.26)
    shop=Body([(-17.5,-2.85),(-17.5,-27.0),(-18.65,-27.0),(-18.65,-34.87),(-.17,-34.87),(-.17,-27.85),(-9.95,-27.85),(-9.95,-2.85)],[LOW],'roof_membrane',TAR,GRN,.3)
    Z=tile(R,[('main',[(-10,-28),(17,-28),(17,34),(-14,34),(-14,-3.01),(-10,-3.01)],0,dict(bodies=[main]))],('shop',0,dict(bodies=[shop])))
    win=lambda x,z0,z1,w,bars=(1,0):W(x,w,z0,z1,bars=bars,frame=TR,depth=.1,sill=False,head=None,case=TR)
    def look(z,nb,L,s,p0,p1):
        n=z['name'];o=[];X=along(s,p0);G=lambda x:max(g(p0[0]+(p1[0]-p0[0])*t/L,p0[1]+(p1[1]-p0[1])*t/L) for t in (x-1.2,x,x+1.2))
        D=lambda x,w=1.0,leaf=GRN,h=2.15:W(x,w,G(x)+.06,G(x)+.06+h,door=True,solid=w<1.3,bars=(0,0),frame=TR,leaf=leaf,depth=.12,case=TR,nostep=False)
        RL=lambda x,w=3.6,h=3.3,**k:roll(x,w,G(x)+.03,G(x)+.03+h,ROL,case=GRN,**k)
        if L<1:return dict(color=WAL if n=='main' else SHOP,slot='metal_panel' if n=='main' else 'board_batten')
        if n=='main' and nb is None:
            if s=='E':                                                   # ten bays of 6.15 m, south to north
                B_=[L*(i+.5)/10 for i in range(10)]
                for i,c in enumerate(B_):
                    if i in(1,4,5,8):o.append(RL(c,light=1 if i in(4,5) else None))
                    elif i in(0,3,7):o+=[win(c-1.35,1.5,2.75,1.7),win(c+1.35,1.5,2.75,1.7)]
                    elif i in(2,6):o+=[D(c-1.4),win(c+1.0,1.5,2.75,1.7)]
                    else:o+=[win(c-1.3,1.5,2.75,1.7),D(c+1.2)]
            elif s=='N':
                o=[RL(X(RU-3.0),4.4,4.2),RL(X(RU+3.0),4.4,4.2),win(X(RU-3.0),5.7,6.7,3.4,(3,0)),win(X(RU+3.0),5.7,6.7,3.4,(3,0)),D(X(-3.4)),RL(X(-8.0),3.6,2.9),RL(X(11.2),3.6,2.9),win(X(-12.3),1.3,2.5,1.5),win(X(15.4),1.3,2.5,1.3)]+[win(X(RU+t),4.7,5.5,2.6,(2,0)) for t in (-7.4,7.4)]
            elif s=='S':
                o=[win(X(u),.75,2.75,2.7,(2,1)) for u in (2.4,5.9)]+[D(X(8.9),1.9,'#5b6a62',2.3)]+[win(X(u),.75,2.75,2.7,(2,1)) for u in (11.9,)]+[D(X(15.2))]+[win(X(u),6.0,7.0,2.6,(2,0)) for u in (3.05,7.1)]+[win(X(u),3.9,4.8,2.6,(2,0)) for u in (3.05,7.1,11.2)]
            elif s=='W':                                                 # north to south
                o=[RL(X(4.6),3.6,2.95),RL(X(16.5),light=1),RL(X(28.6)),D(X(11.6)),D(X(22.0))]+[win(X(v),2.4,3.5,2.8,(2,0)) for v in (9.0,13.3,19.8,24.4,32.0)]+[win(X(v),1.4,2.6,1.6) for v in (.9,-1.5)]
        elif n=='main':
            if s=='W':o=[win(x,4.72,5.32,2.0,(1,0)) for x in bays(L,6,.6)]
            elif s=='S':o=[win(X(u),5.0,5.9 if u<-7 else 6.6,1.8) for u in (-7.6,-4.6,-1.9)]
        elif n=='shop':
            if s=='S':o=[win(X(u),.75,2.75,2.4,(2,1)) for u in (-16.6,-13.4,-5.9,-2.6)]+[W(X(-9.6),2.6,G(X(-9.6))+.05,2.6,door=True,frame=TR,leaf='#59615c',depth=.3,case=TR)]
            elif s=='E':o=[win(L*.3,.9,2.7,2.0,(1,1)),win(L*.72,.9,2.7,2.0,(1,1))]
            elif s=='W' and L>20:o=[win(X(v),1.3,2.6,1.6) for v in (-5.2,-8.4,-14.4,-17.6,-25.4)]+[D(X(-11.4)),RL(X(-21.6),2.8,2.5)]
            elif s=='W':o=[win(X(v),1.3,2.6,1.6) for v in (-29.2,-32.4)]
            elif s=='N':o=[D(L*.68),win(L*.3,1.3,2.6,1.4)]
        def dress(f,L,o):
            if lod:return
            if nb is None and n=='shop':                                 # the green band under the shop's roof
                a,c=f.ends;t=min(at(f.top,0),at(f.top,L,False));bx(f,a,c,0,.1,3.05,t-.34,GRN,'metal_panel','b');bx(f,a,c,0,.14,2.97,3.05,TR,'metal','')
                for u in ((-16.6,-13.4,-5.9,-2.6) if s=='S' else ()):bx(f,X(u)-.55,X(u)+.55,.1,.42,2.86,2.95,IRON,'metal','')
            if n=='main' and nb is None:
                if s in 'EW':                                            # frames show as flat posts, every second one has a downspout
                    k=10 if s=='E' else 6
                    for i in range(k+1):
                        x=min(max(L*i/k,.12),L-.12);bx(f,x-.09,x+.09,0,.07,f.g(x)-.3,at(f.top,x,x<L/2)-.26,shade(WAL,.86),'metal_panel','bdu')
                        if i%2==1:spout(f,x+.02,4.2,GRN)
                    if s=='E':meter(f,X(-8.4),n=2);lamp(f,L*.15+2.2,2.95);lamp(f,L*.45+3.0,2.95);louvre(f,L*.95,1.0,3.0,3.6)
                    else:condenser(f,X(14.0));lamp(f,X(18.9),2.9);hood(f,X(25.6),2.0)
                else:
                    louvre(f,X(RU),1.5,7.7,8.7)
                    for u in (-13.7,-8.75,-3.6,6.5,11.6,16.5):
                        x=X(u)
                        if .05<x<L-.05 and not any(v['x0']-.2<x<v['x1']+.2 for v in o):bx(f,x-.09,x+.09,0,.06,f.g(x)-.3,at(f.top,x)-.3,shade(WAL,.86),'metal_panel','bdu')
                    if s=='N':
                        for u in (-3.4,6.9):lamp(f,X(u)+(.9 if u<0 else 0),2.7 if u<0 else 4.6)
                    else:
                        lamp(f,X(14.3),2.4);x=X(7.2);bx(f,x-6.2,x+6.2,0,1.15,3.05,3.2,GRN,'metal','')
                        for t in (-6,-2,2,6):f.tube((x+t,-1.1,3.2),(x+t,-.02,3.75),.025,n=5,slot='metal',color=IRON,caps=False)
            if n=='shop' and s=='S':
                x=X(-9.6);bx(f,x-1.9,x+1.9,0,1.5,2.78,2.95,GRN,'metal','')
                for t in (-1.7,1.7):f.tube((x+t,-1.38,f.g(x,1.4)-.2),(x+t,-1.38,2.78),.06,n=7,slot='metal',color=TR,caps=False)
                for t in (-3.2,3.2):f.tube((x+t,-1.4,f.g(x,1.4)-.2),(x+t,-1.4,f.g(x,1.4)+.95),.09,n=8,slot='metal',color='#c9a63c')
                bin_(f,x+2.4,.5,f.g(x+2.4))
            if n=='shop' and s=='W' and L>20:meter(f,X(-23.7));condenser(f,X(-7.0));hood(f,X(-12.7),2.4);lamp(f,X(-10.5),2.4);spout(f,X(-19.4),2.95,TR);spout(f,L-.3,2.95,TR)
            if n=='shop' and s=='N':lamp(f,L*.5,2.3)
        return dict(color=WAL if n=='main' else SHOP,slot='metal_panel' if n=='main' else 'board_batten',ops=o,base=(.55,'concrete',CON),extra=dress)
    B=stand(m,Z,lod,-1.4,look,g=g)
    for u,v,z,w,d,h in ((-13.6,-21.8,4.13,1.7,1.7,1.2),(-11.2,-19.2,4.2,1.5,1.7,1.5),(-6.3,-30.8,4.33,1.7,1.9,1.1)):plant(m,u,v,z,w,d,h,lod)
    CAN=((-13.7,-1.1),(7.3,14.7))
    for a,c in CAN:
        m.poly([(a,33.56,4.12),(c,33.56,4.12),(c,35.4,3.9),(a,35.4,3.9)],'roof_seam',RF);m.poly([(a,35.4,3.74),(c,35.4,3.74),(c,33.56,3.96),(a,33.56,3.96)],'metal',GRN)
        m.poly([(c,35.4,3.74),(a,35.4,3.74),(a,35.4,3.9),(c,35.4,3.9)],'metal',GRN)
        for u,k in ((a,1),(c,0)):P=[(u,33.56,3.96),(u,35.4,3.74),(u,35.4,3.9),(u,33.56,4.12)];m.poly(P[::-1] if k else P,'metal',GRN)
    m.poly([(-15.9,2.4,3.5),(-13.78,2.4,3.75),(-13.78,6.9,3.75),(-15.9,6.9,3.5)][::1],'roof_seam',RF);m.poly([(-15.9,6.9,3.38),(-13.78,6.9,3.62),(-13.78,2.4,3.62),(-15.9,2.4,3.38)],'metal',GRN)
    m.poly([(-15.9,6.9,3.38),(-15.9,2.4,3.38),(-15.9,2.4,3.5),(-15.9,6.9,3.5)],'metal',GRN)
    if lod:return
    for v in (2.5,6.8):m.box(-15.85,-15.73,v-.06,v+.06,-.6,3.4,'metal',GRN,'du')
    for a,c in CAN:
        n=max(2,round((c-a)/3))
        for i in range(n+1):u=a+.1+(c-a-.2)*i/n;m.box(u-.06,u+.06,35.2,35.32,-.6,3.76,'metal',GRN,'du')
    for i,(u0,u1) in enumerate(((-13.4,-10.3),(-5.7,-4.4),(-2.6,-1.3),(7.5,9.2),(13.2,14.5))):      # lumber, left clear in front of the doors
        z=g((u0+u1)/2,34)-.3
        for k in range(4):
            zz=max(z,0)+.35+k*.62;m.box(u0,u1,33.72+.05*(k%2),35.0,zz,zz+.5,'wood',('#d9c8a2','#cdb98f','#ddceab','#d2bf98')[(k+i)%4],'');m.box(u0+.1,u0+.2,33.75,35.05,zz-.12,zz,'wood','#8a7350','du');m.box(u1-.2,u1-.1,33.75,35.05,zz-.12,zz,'wood','#8a7350','du')
    for v in (-22,-12,-2,8,18,28):z=RZ;m.tube((RU,v,z-.12),(RU,v,z+.42),.22,n=10,slot='metal',color='#a3a8a5');m.tube((RU,v,z+.42),(RU,v,z+.6),.33,.08,n=10,slot='metal',color='#a3a8a5')
draw.angle=A
build=turned(draw)
