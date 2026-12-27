"""The one-storey truck garage of 1960 on Railroad Street, Hadley, just south of Russell Street (ma-110037_899808), now a contractor's yard:
a low gable under black membrane whose steeper east slope is light metal, a raised false front to the road, a long flat beam canopy along the
road side running on past the east wall, a lower shop at the back, a flat step-out on the west and a small shed on the east. LOOKS UNPROVEN.

FOUND: the record says "Truck Terminal", 1960, storage and distribution. No page or picture found that ties a business name to this building.
MEASURED (public laser scan): west slope 6.70+.109u, east slope 10.43-.458u (ridge 7.4 m, eaves 5.35 and 4.2 m); rear shop ridge 6.1 m; step-out
 5.2 to 5.45 m; east shed 3.0 to 4.0 m, rising north; false front up to 7.5 m, ending square at u 12.6; canopy 4.5 to 4.85 m, out to v 19;
 the slanted west half of the road wall.
SEEN (state aerials of 2021 and 2025): black roof strips, light east slope and ridge cap, white canopy and parapet, yard to the west and south.
INVENTED: every wall with its colour and material, all doors, windows, lamps, meters, pipes, canopy posts, bollards, aprons and the blank sign.
SEAT: 0, the ground beside the walls is 0 to .2 m under the model's floor.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_hadley_route9_west_common import *
from letters import signband

NAME='cloud_hadley_route9_west_garage';IDS=['ma-110037_899808'];A=3.9;SEAT={'ma-110037_899808':0.}
WAL='#cbc5b4';SHOP='#bbb6a6';UP='#dcdad1';TR='#56585a';FR='#d6d4ca';DOOR='#c3c4bd';BASE='#7d7a72';RF='#3b3d42';RL='#b9bfc1';CAN='#dddbd2'
GL=('#2b363b','#3f4a4d','#2f3a3d','#26313a','#5c605a')
W,E,VN,VS,VB=-12.35,13.6,17.8,-13.1,-22.3
NW=(W,15.45);NK=(2.9,VN)                                # the slanted half of the road wall
TOP=[(2.9,7.18),(6.6,7.52),(12.6,7.06)]     # the false front, (u, height)

def draw(m,b,lod,pieces):
    g=ground(IDS[0],uv(b['ring'],A),0.)
    H=dict(slot='roof_membrane',color=RF,trim=TR,thick=.2)
    west=(.109,0,6.70)
    main=Body([(W-.12,VS),(.55,VS),(.55,VS-.1),(E+.12,VS-.1),(E+.12,VN+.02),(NK[0]-.6,VN+.02),(W-.12,NW[1]+.1)],[west,(-.458,0,10.43)],**H)
    back=Body((W-.12,.55,VB-.12,VS+.02),[west,(-.115,0,5.57)],**H)
    step=Body((-18.5,W+.02,-16.0,-6.82),[(.04,0,5.96)],**H)
    shed=Body((E,17.55,8.0,VN+.12),[(0,.11,2.13)],slot='metal',color='#4a4c50',trim=TR,thick=.14)
    Z=[('main',[(W,VS),(E,VS),(E,VN),NK,NW],0,dict(bodies=[main])),('back',(W,.5,VB,VS),0,dict(bodies=[back])),
       ('step',(-18.38,W,-15.9,-6.93),0,dict(bodies=[step])),('shed',(E,17.45,8.06,VN),0,dict(bodies=[shed]))]
    ring=[(E,VS),(E,8.06),(17.45,8.06),(17.45,VN),NK,NW,(W,-6.93),(-18.38,-6.93),(-18.38,-15.9),(W,-15.9),(W,VB),(.5,VB),(.5,VS)]
    ZZ=tile(ring,Z,('rest',0,dict(open=True,bodies=[main])))

    def look(z,nb,L,s,p0,p1):
        n=z['name'];o=[];col,slot=WAL,'block'
        if n in('back','step'):col=SHOP
        ux,uy=(p1[0]-p0[0])/L,(p1[1]-p0[1])/L
        def X(t):                                           # building coordinate -> x along this wall
            return (t-p0[0])/ux if abs(ux)>abs(uy) else (t-p0[1])/uy
        def fit(x,w):return x-w/2>.22 and x+w/2<L-.22
        def win(t,w=1.5,z0=1.3,z1=2.5,v=2,h=1):
            if fit(X(t),w):o.append(shop(X(t),w,z0,z1,v,h,FR,glass=GL[int(abs(t*3))%5],sill=False,depth=.14))
        def dr(t,glass=False,leaf='#55646a'):
            if fit(X(t),1.0):o.append(door(X(t),.03,1.0,2.14,leaf,FR,glass))
        def gar(t,w=3.8,h=3.9,leaf=DOOR,light=1):
            if fit(X(t),w):o.append(dict(roll(X(t),w,.03,.03+h,leaf,7,light),nostep=True))
        w_,s_,e_,n_=uy<-.9,ux>.9,uy>.9,ux<-.9               # which way the wall looks
        if n=='main':
            if n_ and p0[0]>3:                               # road front under the canopy
                dr(5.0,True,'#3f4a50');win(4.05,.5,.35,2.17,1,2);win(7.0,1.4);win(9.2,1.4);win(11.8,1.4)
            elif n_ or (uy<-.05 and ux<-.9):                 # the slanted half of the road front
                gar(-7.3,3.6,3.8);win(-.9,1.6);win(1.3,1.6);dr(-3.4,True)
                win(-11.0,1.1,2.7,3.6,1,0)
            elif w_:                                         # the yard side: three truck doors
                gar(10.3);gar(4.9);gar(-.6,4.2,4.0);dr(-4.6);win(13.8,1.0,2.6,3.5,1,0)
            elif s_:
                gar(4.0,4.0,4.0);gar(9.6,3.8,3.8);dr(1.4)
            elif e_:
                for t in (-10.0,-5.2,-.4,4.4):win(t,1.2,2.2,3.1,2,0)
        elif n=='back':
            if s_:gar(-8.6,4.0,4.0);win(-3.4,1.4,1.4,2.5);dr(-1.4)
            elif w_:
                for t in (-20.4,-17.9):win(t,1.2,1.5,2.5,2,0)
            elif e_:
                dr(-20.4);win(-17.0,1.4,1.5,2.5)
        elif n=='step':
            if w_:win(-13.4,1.6,1.1,2.4,2,1);win(-10.0,1.6,1.1,2.4,2,1)
            elif s_:dr(-16.9,True);win(-14.2,1.2,1.1,2.4)
            elif n_:win(-15.4,1.6,1.1,2.4,2,1)
        elif n=='shed':
            col,slot=UP,'metal_panel'
            if s_ and L>3:gar(15.55,2.6,2.4,light=None)
            elif e_:dr(15.4)

        def dress(f,L,o):
            if lod or L<.5:return
            for w in o:
                x0,x1,z1=w['x0'],w['x1'],w['z1']
                if w.get('roll'):
                    casing(f,w,TR,.14,.05)
                    for x in (x0+.01,x1-.06):bx(f,x,x+.05,-.155,-.02,w['z0'],z1-.02,'#7e8284','metal','')       # tracks
                    q(f,x0+.05,x1-.05,w['z0']+.004,w['z0']+.09,-.145,'#3f3e3a','metal')                          # bottom seal
                    zg=f.g((x0+x1)/2,.5)
                    bx(f,x0-.15,x1+.15,0,1.3,zg-.4,max(zg+.025,w['z0']-.012),'#8a877e','concrete','bd')          # apron
                    for x in (x0-.34,x1+.34):
                        if .25<x<L-.25:bollard(f,x,.4,f.g(x,.4),'#c2a036')
                    if z1+.95<at(f.top,(x0+x1)/2) and n!='shed':lamp(f,(x0+x1)/2,z1+.4)
                    for x in (x0+.3,x1-.3):streaks(f,x-.3,x+.3,.95,col,slot,int(x*11)%97,1,.008)
                elif w.get('door'):
                    casing(f,w,FR,.09,.04)
                    bx(f,x1-.2,x1-.12,-.12,-.06,w['z0']+.95,w['z0']+1.1,'#3c3d3e','metal','')                   # handle
                    if x1+.45<L-.25 and n!='shed':lamp(f,x1+.4,2.25)
                else:
                    casing(f,w,FR,.09,.04);streaks(f,x0,x1,w['z0']-.1,col,slot,int(x0*7)+3,2)
            top=min(at(f.top,.08),at(f.top,L-.08,False));gr=nb is None
            if not gr:return
            splash(f,o,col,slot,.3)
            if slot=='block' and top>3:                                            # block piers between the bays
                edges=sorted((w['x0'],w['x1']) for w in o)
                for a,c in zip(edges,edges[1:]):
                    if c[0]-a[1]>1.25:
                        x=(a[1]+c[0])/2
                        piersto(f,o,[x],.36,f.g(x)-.3,shade(col,.95),.07,'block')
            if n=='main' and s=='W' and L>12:
                meter(f,.9,n=1);gas(f,1.7)
                for x in (.3,L-.35):spout(f,x,at(f.top,x)-.12,FR)
            if n=='main' and s=='E' and L>12:
                for x in (.35,L*.5,L-.35):spout(f,x,3.95,TR)
                hood(f,X(-7.6),2.6);meter(f,X(1.8),n=2)
            if n=='main' and s=='S':hood(f,L-.6,3.4)
            if n=='back' and s=='S' and L>8:condenser(f,X(-5.0));spout(f,.3,5.0,FR)
            if n=='back' and s=='E' and L>5:hood(f,X(-15.0),3.2,.3)
        base=(.22,'concrete',BASE) if slot=='block' else (.18,'concrete',BASE)
        return dict(color=col,slot=slot,ops=o,base=base,extra=dress)
    B=stand(m,ZZ,lod,-1.0,look,cope=TR,g=g)

    # ---- the false front on the road gable
    za=lambda u:min(main.z(u,VN-.05),7.6)-.25
    def ztop(u):
        for (a,p),(c,r) in zip(TOP,TOP[1:]):
            if a<=u<=c:return p+(r-p)*(u-a)/(c-a)
    U=sorted({p[0] for p in TOP}|{6.58})
    v0,v1=VN-.3,VN+.06
    for a,c in zip(U,U[1:]):
        fa,fc=za(a),za(c);ta,tc=ztop(a),ztop(c)
        m.poly([(c,v1,4.8),(a,v1,4.8),(a,v1,ta),(c,v1,tc)],'metal_panel',UP)
        m.poly([(a,v0,fa),(c,v0,fc),(c,v0,tc),(a,v0,ta)],'metal_panel',shade(UP,.9))
        m.poly([(a,v0,ta),(c,v0,tc),(c,v1+.05,tc),(a,v1+.05,ta)],'metal','#8d9192')
        m.poly([(a,v1+.05,ta-.09),(a,v1+.05,ta),(c,v1+.05,tc),(c,v1+.05,tc-.09)][::-1],'metal','#8d9192')
        m.poly([(a,v1,ta-.09),(c,v1,tc-.09),(c,v1+.05,tc-.09),(a,v1+.05,ta-.09)],'metal','#7d8182')
    for u,s in ((TOP[0][0],-1),(TOP[-1][0],1)):                           # the two ends: over the roof, and in front of the wall
        for p,r_,z in ((v0,VN,za(u)),(VN,v1,4.8)):
            P=[(u,p,z),(u,r_,z),(u,r_,ztop(u)),(u,p,ztop(u))];m.poly(P if s>0 else P[::-1],'metal_panel',UP)
    # ---- the canopy along the road, on past the east wall on posts
    a,c=2.9,23.27;yi,yo=VN-.01,19.05;zi,zo=4.86,4.52
    top=[(c,yi,zi),(a,yi,zi),(a,yo,zo),(c,yo,zo)];m.poly(top,'metal',CAN)
    m.poly([(a,yi,4.3),(c,yi,4.3),(c,yo,4.22),(a,yo,4.22)],'metal',shade(CAN,.82))
    m.poly([(c,yo,4.22),(c,yo,zo),(a,yo,zo),(a,yo,4.22)],'metal',CAN)
    for u,s in ((a,-1),(c,1)):
        P=[(u,yi,4.3),(u,yo,4.22),(u,yo,zo),(u,yi,zi)];m.poly(P if s>0 else P[::-1],'metal',shade(CAN,.93))
    m.poly([(E,yi,4.3),(c,yi,4.3),(c,yi,zi),(E,yi,zi)],'metal',shade(CAN,.9))
    for u in (19.9,23.0):
        z=g(min(u,17),VN)
        m.box(u-.2,u+.2,18.55,18.95,z-.4,z+.12,'concrete','#a5a197','d');m.box(u-.09,u+.09,18.66,18.84,z+.12,4.24,'metal','#8c9092','')
    # the office door: its plate and the walk under the canopy
    if not lod:signband(m,'OFFICE',4.35,5.65,VN,2.42,2.72,yaw=math.pi,color='#efece2',band='#3c464b',proud=.05,margin=.1)
    for k in range(6):
        u=2.95+k*1.77;z=g(u+.9,VN)
        m.box(u,u+1.75,VN+.01,VN+1.25,z-.4,z+.035,'concrete','#aca89d' if k%2 else '#a19d92','d')
    # the blank sign on the false front
    m.box(4.1,9.9,VN+.065,VN+.11,5.35,6.55,'metal',TR,'');m.box(4.24,9.76,VN+.11,VN+.122,5.47,6.43,'paint','#cac7b9','')
    if lod:return
    for u in (5.4,8.6):
        for p,r in (((u,VN+.06,6.95),(u,VN+.55,6.98)),((u,VN+.55,6.98),(u,VN+.62,6.8))):m.tube(p,r,.025,n=5,slot='metal',color=IRON,caps=False)
        m.tube((u,VN+.62,6.83),(u,VN+.62,6.66),.04,.14,8,'metal',IRON)
    for k in range(9):                                                    # soffit lamps and fascia joints
        u=4.2+k*2.3
        m.box(u-.012,u+.012,19.06,19.072,4.23,4.51,'metal',shade(CAN,.75),'')
        if k%3==1:m.box(u-.2,u+.2,18.2,18.5,4.19,4.262,'lit_glass','#e8dcae','u')
    # ---- roofs: light metal east slope, seams of the black membrane, ridge cap, gutters, pipes
    ze=lambda u:10.43-.458*u
    u0=6.58
    m.poly([(E+.12,VS+.02,ze(E+.12)+.015),(E+.12,VN-.3,ze(E+.12)+.015),(u0,VN-.3,ze(u0)+.015),(u0,VS+.02,ze(u0)+.015)],'metal',RL)
    for k in range(1,26):
        v=VS+k*1.2
        if v<VN-.45:m.poly([(E+.1,v,ze(E+.1)+.035),(E+.1,v+.04,ze(E+.1)+.035),(u0+.1,v+.04,ze(u0+.1)+.035),(u0+.1,v,ze(u0+.1)+.035)],'metal',shade(RL,.86))
    m.box(u0-.12,u0+.12,VS,VN-.31,ze(u0)-.04,ze(u0)+.075,'metal','#d9dcdb','d')
    zw=lambda u:6.70+.109*u
    u=W+1.5
    while u<u0-.6:
        vn=min(VN-.35,NW[1]+(u-W)*(VN-NW[1])/(NK[0]-W)-.12);vs=VS+.05
        if u<.3:vs=VS+.05
        m.poly([(u,vs,zw(u)+.02),(u+.07,vs,zw(u+.07)+.02),(u+.07,vn,zw(u+.07)+.02),(u,vn,zw(u)+.02)],'roof_membrane','#6c7075')
        zb=lambda x:min(zw(x),5.57-.115*x)
        if u<0:m.poly([(u,VB+.02,zb(u)+.02),(u+.07,VB+.02,zb(u+.07)+.02),(u+.07,VS-.05,zb(u+.07)+.02),(u,VS-.05,zb(u)+.02)],'roof_membrane','#6c7075')
        u+=2.3
    m.box(E+.12,E+.24,VS,8.0,4.0,4.15,'metal',TR,'')
    m.box(17.55,17.66,8.0,VN,2.92,3.02,'metal',TR,'')
    for u,v,h,r in ((-10.3,-7.0,.9,.16),(-11.2,-7.6,.45,.07),(1.0,3.0,.35,.09),(10.0,-4.0,.4,.1)):vents(m,B,[(u,v)],h,r,'#a9adae')
    m.box(-9.9,-9.2,-8.4,-7.7,zw(-9.9)-.05,zw(-9.2)+.3,'metal','#8f9496','d')
    # electric service mast at the yard corner of the road front
    m.tube((-12.42,13.0,2.2),(-12.42,13.0,6.2),.04,n=6,slot='metal',color='#8b9092')

draw.angle=A
build=turned(draw)
