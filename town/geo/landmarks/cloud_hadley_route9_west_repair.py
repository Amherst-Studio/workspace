"""The former auto repair garage of 1930 on Russell Street, just west of Esselon Cafe (ma-109526_899545): a front block under a dark roof with a raised
flat false front, two dormers and a lower lean-to to the east, and behind it a shop block under a low light metal roof. LOOKS UNPROVEN.

FOUND (newspaper reports, text only: gazettenet.com/Esselon-project-in-Hadley-finally-gets-OK-42668381 and
 amherstbulletin.com/Parking-by-Esselon-customers-at-edge-of-Hadley-Common-to-end-27387076): a former auto service garage beside the cafe, used for
 storage from 2018, approved in 2021 for reuse with ambulance bays, coffee roasting and overflow parking. No picture of its walls was found.
MEASURED (public laser scan): front ridge 9.06 m, both slopes .52, eaves 4.2 m; lean-to and cross gable on one plane .478, ridge 7.1 m; false front
 7.35 m; dormers 2.8 m wide, ridges 7.9 m; rear block eaves 4.1 and 4.2 m, ridge 4.86 m. Walls at the scan's place (0.6 m south of the outline).
SEEN (state aerials of 2021 and 2025): roof colours, vent pipes, the walk along the front, gravel lot with concrete wheel stops.
INVENTED: every wall, its colour and material, all doors, garage doors, windows, lamps, meters, pipes and the blank sign.
SEAT: 0, the ground beside the walls is 0 to .2 m under the model's floor.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_hadley_route9_west_common import *

NAME='cloud_hadley_route9_west_repair';IDS=['ma-109526_899545'];A=13.25;SEAT={'ma-109526_899545':0.}
WAL='#c6c0ae';SHOP='#aeaa9d';TR='#5d5248';RF='#515257';RL='#b7bbba';FR='#d8d5ca';DOOR='#b9bab3';BASE='#88847a'
GL=('#2b363b','#3f4a4d','#2f3a3d','#26313a','#5c605a')
WU,EU,VS,VN=-15.0,9.35,-5.3,12.7                  # walls of the front block
RU0,RU1,RV0,RV1=-3.7,14.75,-15.65,.45             # walls of the rear block
FA,FB=.5,6.2;FZ=7.35                              # the raised false front
DORM=(-11.9,-4.9)

def draw(m,b,lod,pieces):
    R=[(u+.25,v-.7) for u,v in uv(b['ring'],A)];g=ground(IDS[0],R,0.)
    H=dict(slot='roof_asphalt',color=RF,trim=TR,thick=.2)
    front=[(0,-.52,11.0),(0,.52,7.12)];lean=[(-.478,0,8.65),(.45,0,5.75)]
    mw=Body((-15.12,FA,-5.65,13.12),front,**H);mc=Body((FA,3.55,-5.65,12.25),front,**H)
    ea=Body((-1.3,9.6,RV1-.025,12.25),lean,**H);ew=Body((-1.3,FA,12.25,13.12),lean,**H);ee=Body((FB,9.6,12.25,13.12),lean,**H)
    rear=Body([(-3.95,.65),(-3.95,-11.9),(-1.7,-15.95),(15.0,-15.95),(15.0,.65)],[(.092,0,4.1),(-.11,0,5.77)],slot='metal',color=RL,trim=FR,thick=.16)
    D=[Body((c-1.4,c+1.4,5.7,11.15),[(.5,0,7.9-.5*c),(-.5,0,7.9+.5*c)],**H) for c in DORM]
    for d in D+[mw,mc]:d.cheek=('clapboard',WAL)
    Z=[('front',(FA,FB,12.2,VN),FZ-.16,dict(par=.16))]
    Z+=[(f'd{i}',(c-1.2,c+1.2,6.0,11.0),0,dict(bodies=[D[i],mw])) for i,c in enumerate(DORM)]
    Z+=[('main',(WU,3.4,VS,VN),0,dict(bodies=[mw,mc,ea,ew,rear])),('east',(3.4,EU,RV1,VN),0,dict(bodies=[ea,ee,mc])),
        ('rear',(RU0,RU1,RV0,VS),0,dict(bodies=[rear,mw,mc])),('rearn',(3.4,RU1,VS,RV1),0,dict(bodies=[rear,mc]))]
    ring=[(WU,VN),(WU,VS),(RU0,VS),(RU0,-11.8),(-1.55,RV0),(RU1,RV0),(RU1,RV1),(EU,RV1),(EU,VN)]
    ZZ=tile(ring,Z,('rest',0,dict(open=True,bodies=[mw])))

    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);n=z['name'];o=[]
        def win(t,w,z0,z1,v=1,h=1,**kw):
            x=X(t)
            if x-w/2>.2 and x+w/2<L-.2:o.append(shop(x,w,z0,z1,v,h,FR,glass=GL[int(abs(t*3+z0))%5],sill=False,depth=.14,**kw))
        def dr(t,glass=False,leaf='#4c5a58',w=1.0):
            x=X(t)
            if x-w/2>.15 and x+w/2<L-.15:o.append(door(x,max(f_g(t),.03),w,2.14,leaf,FR,glass))
        def gar(t,w=3.0,h=3.0,light=1):
            x=X(t)
            if x-w/2>.2 and x+w/2<L-.2:o.append(dict(roll(x,w,.03,.03+h,DOOR,5,light),nostep=True))
        def f_g(t):return (g(t,p0[1]) if s in 'NS' else g(p0[0],t))+.04
        col,slot,base=WAL,'clapboard',(.32,'concrete',BASE)
        if n in('rear','rearn') or (n=='main' and s in 'NS' and abs(p0[1]-VS)<.1):col,slot,base=SHOP,'block',(.25,'concrete',BASE)
        if n in('main','east') and L>1.2:
            if s=='N':                                             # Route 9: shop windows, office door, one big door under the false front
                win(-1.5,2.0,.95,2.55,2,1);win(7.8,1.7,.95,2.5,2,1)
                for t in (-12.9,-9.8,-6.7):win(t,2.0,.95,2.55,2,1)
                dr(-4.15,True)
            elif s=='W':                                           # the gable end towards the lot: two bays
                gar(8.2);gar(3.6);dr(.4)
                win(10.9,1.1,1.1,2.4);win(-2.6,1.8,1.1,2.4,2)
                win(5.4,1.0,5.35,6.55);win(2.0,1.0,5.35,6.55)
            elif s=='E' and n=='east':
                for t in (2.4,5.9,9.6):win(t,1.3,1.15,2.45)
                dr(11.6)
            elif s=='S' and p0[1]<0:
                win(-12.2,1.4,1.1,2.4);win(-7.4,1.4,1.1,2.4);dr(-9.8)
        if n=='front' and s=='N':gar(2.45,3.2,3.0);dr(5.25,True)
        if n in('rear','rearn') and L>1.2:
            if s=='W' and p0[0]<0:gar(-8.4);dr(-11.0)
            elif s=='S' and L>6:
                for t in (1.2,5.4,9.6):win(t,1.3,1.35,2.45,1,0)
                dr(12.9)
            elif s=='E':
                gar(-10.9);dr(-7.2)
                for t in (-13.9,-4.4,-1.6):win(t,1.3,1.35,2.45,1,0)
            elif s=='N':
                gar(12.0,2.9,2.9)
        if n.startswith('d'):
            col,slot,base=WAL,'clapboard',None
            if s=='N':o.append(shop(L/2,1.0,6.0,7.05,1,0,FR,glass=GL[1],sill=False,depth=.1))

        def dress(f,L,o):
            if lod or L<.5:return
            for w in o:
                if w.get('roll'):
                    x0,x1,z1=w['x0'],w['x1'],w['z1']
                    casing(f,w,TR,.14,.05)
                    for x in (x0+.01,x1-.06):bx(f,x,x+.05,-.155,-.02,w['z0'],z1-.02,'#7e8284','metal','')       # tracks
                    q(f,x0+.05,x1-.05,w['z0']+.004,w['z0']+.09,-.145,'#4b4a46','metal')                          # bottom seal
                    zg=f.g((x0+x1)/2,.5)
                    bx(f,x0-.15,x1+.15,0,.9,zg-.4,max(zg+.025,w['z0']-.012),'#7d7a72','concrete','bd')           # worn apron
                    for x in (x0-.32,x1+.32):
                        if .25<x<L-.25:bollard(f,x,.35,f.g(x,.35),'#b79a3a')
                    lamp(f,(x0+x1)/2,z1+.42)
                elif w.get('door'):
                    casing(f,w,FR,.09,.04);x=w['x1']+.4
                    if x<L-.3 and n!='front':lamp(f,x,2.1)
                elif not n.startswith('d'):casing(f,w,FR,.1,.035)
                else:casing(f,w,TR,.08,.035)
            if n.startswith('d'):return
            top=min(at(f.top,.08),at(f.top,L-.08,False));gr=nb is None
            if gr:
                splash(f,o,col,slot,.24)
                for w in o:
                    if not w.get('door') and w['z0']<3:streaks(f,w['x0'],w['x1'],w['z0']-.1,col,slot,int(w['x0']*7)+3,2)
            if slot=='clapboard':corner_boards(f,0 if gr else at(f.low,L/2),top-.05,TR,.15,.035)
            if not gr:return
            if s=='N' and n in('main','east') and L>5:
                for x in (.28,L-.28):spout(f,x,3.95,TR)
            if s=='E' and n in('rear','rearn') and L>6:
                meter(f,X(-5.6),n=2);gas(f,X(-6.3) if X(-6.3)>.4 else .5)
                for x in (.3,L-.3):spout(f,x,3.9,FR)
            if s=='S' and n=='rear' and L>6:
                condenser(f,X(3.3));hood(f,X(7.6),2.6);spout(f,.44,3.9,FR);spout(f,L-.3,3.9,FR)
            if s=='W' and n in('rear','rearn') and L>3:hood(f,X(-6.0),2.9)
        return dict(color=col,slot=slot,ops=o,base=base,extra=dress)
    B=stand(m,ZZ,lod,-1.0,look,cope=TR,g=g)
    # the blank sign on the false front
    q_=(FA+FB)/2
    m.box(q_-2.2,q_+2.2,VN+.012,VN+.09,5.15,6.55,'wood',TR,'')
    m.box(q_-2.06,q_+2.06,VN+.09,VN+.102,5.28,6.42,'paint','#cdc9bb','')
    if lod:return
    # coping of the false front, gooseneck lamps over the sign
    m.box(FA-.1,FB+.1,12.12,VN+.1,FZ+.004,FZ+.1,'wood',TR,'d')
    for u in (q_-1.4,q_+1.4):
        for a,c in (((u,VN,6.95),(u,VN+.45,7.05)),((u,VN+.45,7.05),(u,VN+.55,6.82))):m.tube(a,c,.025,n=5,slot='metal',color=IRON,caps=False)
        m.tube((u,VN+.55,6.84),(u,VN+.55,6.68),.04,.14,8,'metal',IRON)
    # gutters, ridge caps, vent pipes and the seams of the metal roof
    for u0,u1 in ((-15.1,FA-.02),):m.box(u0,u1,13.12,13.22,4.02,4.16,'metal',FR,'')
    m.box(-15.1,3.5,-5.75,-5.65,4.04,4.18,'metal',FR,'')
    m.box(-15.12,3.55,3.62,3.84,9.04,9.11,'roof_asphalt',shade(RF,.88),'d')
    m.box(8.18,8.36,-15.95,.6,4.855,4.91,'metal',shade(RL,.9),'d')
    for u,v,h in ((-.5,6.85,.45),(-12.4,1.0,.35),(1.5,-2.5,.95),(5.75,-8.75,.75)):vents(m,B,[(u,v)],h,.11 if h>.6 else .07,'#a9adae')
    u=-3.3
    while u<14.8:
        if abs(u-8.27)>.5:
            z=min(4.1+.092*u,5.77-.11*u)
            v1=.62 if u>3.7 else -5.7
            v0=-15.93 if u>-1.68 else -11.9-(u+3.95)*1.8+.03
            m.box(u-.018,u+.018,v0,v1,z-.02,z+.035,'metal',shade(RL,.93),'d')
        u+=.95
    # the walk along Route 9, wheel stops on the gravel beside the lot
    for k in range(9):
        u=-17.2+k*2.95;m.box(u,u+2.93,13.95,14.6,-.6,g(u+1.4,VN)+.09,'concrete','#aca89d' if k%3 else '#a29e93','d')
    for v in (-2.6,.5,3.6,6.7,9.8):
        z=g(WU,v);m.box(-17.9,-17.62,v-.9,v+.9,z-.3,z+.16,'concrete','#bdbab0','d')

draw.angle=A
build=turned(draw)
