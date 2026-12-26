"""Hampton Inn Hadley-Amherst, Hadley (ma-108876_899221): a three-storey hotel under a brown hipped roof with a drive-in canopy on the west.

FOUND (photographs on hotel booking pages, hotelplanner.com and aaa.com, looked at only; the newest ones with cherry blossom, year not stated):
 brick ground floor, beige boards on the two upper floors, white upright pilasters every two rooms, dark windows with a grille under each, a narrow
 pedimented bay behind the canopy with the name in red, a hipped canopy on square white columns on brick piers with a white cupola and "12' Clearance"
 on its north face, brick wall with dark glass doors under it, a grey deck with a rail beside the brick.
MEASURED (public laser scan): main hipped roof, eaves 10.1 m, ridge 14.1 m, slope .42; hipped end pieces north and south (ridge 13.05); the cross
 gable over the entrance bay (13.15); the canopy 14.1 m square, eaves 5.35 m; flat link 4.0 m; the low deck at the south end.
MEASURED (record): the outline. The scan stands about 2.75 m east and .9 m south of it at this building; the model follows the scan.
INFERRED: rooms 3.95 m apart, 14 on each long side; three floors; deck door.
INVENTED: the whole east side, the end faces, back door, meters, vents, machines, lamps, ramp rail. Read the name in plain serif letters (the real one
 is a script), no logo.
SEAT: 0, the model keeps the heights of the scan; the ground beside the walls is .0 to .6 m under it.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_hadley_route9_west_common import *

NAME='cloud_hadley_route9_west_hampton';IDS=['ma-108876_899221'];A=3.54;SEAT={'ma-108876_899221':0.}
SID='#ccc3ac';BRK='#8f5644';TR='#e8e5db';RF='#67574d';CAS='#ae9d80';FR='#35342f';GRL='#45433e';RED='#9c1f2e'
GL=('#2e3b41','#46545a','#303a3c','#29333a','#6d7168')
WU,EU,VS,VN=-4.15,14.5,-27.6,27.6            # walls of the long body
PU,PE,PN,PS=-1.6,11.85,33.2,-34.2            # walls of the two end pieces
BU,BS,BN=-4.6,-4.8,3.8;BC=(BS+BN)/2          # the entrance bay
K=.42;EV=10.1;MID=(-4.45+14.8)/2
SILL=(.8,4.15,7.1);WH=1.95;ROOM=(VN-VS)/14

def draw(m,b,lod,pieces):
    R=[(u+2.75,v-.9) for u,v in uv(b['ring'],A)];g=ground(IDS[0],R,0.)
    H=dict(slot='roof_asphalt',color=RF,trim=TR,thick=.24)
    main=Body((-4.45,14.8,-28.0,28.0),[W_(-4.45,EV,K),E_(14.8,EV,K),S_(-28.0,EV,K),N_(28.0,EV,K)],**H)
    north=Body((-1.9,12.15,18.0,33.5),[W_(-1.9,EV,K),E_(12.15,EV,K),N_(33.5,EV,K)],**H)
    south=Body((-1.9,12.15,-34.55,-18.0),[W_(-1.9,EV,K),E_(12.15,EV,K),S_(-34.55,EV,K)],**H)
    bay=Body((-4.98,3.2,BC-4.6,BC+4.6),[S_(BC-4.6,11.22,K),N_(BC+4.6,11.22,K)],**H);bay.cheek=('clapboard',SID)
    Z=[('bay',(BU,WU,BS,BN),0,dict(bodies=[bay])),('main',(WU,EU,VS,VN),0,dict(bodies=[main,north,south,bay])),
       ('north',(PU,PE,VN,PN),0,dict(bodies=[north])),('south',(PU,PE,PS,VS),0,dict(bodies=[south]))]
    ring=[(PU,PS),(PE,PS),(PE,VS),(EU,VS),(EU,VN),(PE,VN),(PE,PN),(PU,PN),(PU,VN),(WU,VN),(WU,BN),(BU,BN),(BU,BS),(WU,BS),(WU,VS),(PU,VS)]
    ZZ=tile(ring,Z,('rest',0,dict(open=True,bodies=[main])))

    def look(z,nb,L,s,p0,p1):
        X=along(s,p0);n=z['name'];o=[];win=[]
        lo=min(p0[1],p1[1]) if s in 'EW' else min(p0[0],p1[0]);hi=lo+L
        def room(t,fl=(0,1,2),w=1.38,k0=0):
            for k in fl:
                x=X(t)
                if x-w/2<.2 or x+w/2>L-.2:continue
                i=int(abs(t*7+k*3+k0))%5
                o.append(shop(x,w,SILL[k]+.46,SILL[k]+WH,1,2,FR,glass=GL[i],sill=False,depth=.13,room=k))
        def glazed(t,w,z0,z1,v=1,h=1,**kw):o.append(shop(X(t),w,z0,z1,v,h,FR,glass=GL[0],sill=False,depth=.16,**kw))
        front=None
        if n=='main':
            if s=='W' and L>3:
                for i in range(14):
                    t=VS+ROOM*(i+.5)
                    if t<lo or t>hi:continue
                    if -7.2<t<6.0:room(t,(1,2))
                    else:room(t)
                if lo<BS<hi+.1:glazed(-6.1,1.4,.75,2.75)
                if lo-.1<BN<hi:glazed(5.0,1.5,.75,2.75)
            elif s=='E':
                for i in range(14):room(VS+ROOM*(i+.5),(1,2) if i==7 else (0,1,2))
                o.append(door(X(VS+ROOM*7.5),.0,1.05,2.2,'#4f4a44',TR,True))
        elif n=='bay':
            if s=='W':
                front=1
                for t in (BC-2.05,BC+2.05):room(t,(1,2))
                glazed(BC+2.2,2.5,0.,2.85,3,1,door=True,nostep=True)
                glazed(BC-.55,1.9,.75,2.75);glazed(BC-3.0,1.9,.75,2.75)
        elif n in('north','south'):
            sg=1 if n=='north' else -1;a0=VN if sg>0 else PS
            if s in 'EW' and L>3:
                for t in (a0+1.5,a0+L-1.6) if L>5 else ((lo+hi)/2,):room(t)
            elif s=='N' and n=='north':
                for t in (.55,9.7):room(t)
                for k in (1,2):room(5.1,(k,),1.1)
                o.append(door(X(5.1),.0,1.0,2.15,'#4f4a44',TR,True))
            elif s=='S' and n=='south':
                for t in (.55,4.0):room(t)
                for t in (7.8,):room(t,(1,2))
                room(10.3,(1,2),1.1)
                o.append(door(X(7.8),.9,1.0,2.15,'#4f4a44',TR,True,nostep=True))
        def dress(f,L,o):
            if L<.5:return
            top=min(at(f.top,.06),at(f.top,L-.06,False))
            if lod:return
            for w in o:
                if w.get('room') is None:
                    if not w.get('door'):casing(f,w,TR,.08,.03)
                    continue
                x0,x1,z0,z1=w['x0'],w['x1'],w['z0']-.46,w['z1'];brick=w['room']==0;c=TR if brick else CAS;sl='wood'
                bx(f,x0+.03,x1-.03,0,.04,z0,w['z0']-.03,GRL,'metal','b')
                for j in range(3):q(f,x0+.09,x1-.09,z0+.09+j*.11,z0+.12+j*.11,.046,'#2c2b28','metal')
                for a,e_ in ((x0-.09,x0),(x1,x1+.09)):bx(f,a,e_,0,.05,z0,z1,c,sl,'bdu')
                bx(f,x0-.11,x1+.11,0,.065,z1,z1+.11,c,sl,'b');bx(f,x0-.11,x1+.11,0,.07,z0-.08,z0,c,sl,'b')
            splash(f,o,BRK,'brick',.2)
            tall=top>8
            if not tall:return
            # thin white course where brick meets boards
            band(f,o,3.62,3.78,TR,.045,'wood')
            # frieze under the eaves (the bay has a pediment instead)
            if not front:band(f,o,min(top,at(f.top,L/2))-.34,min(top,at(f.top,L/2))-.04,TR,.035,'wood',x0=0,x1=L)
            P=[]
            if n=='main' and s in 'EW':P=[VS+.17]+[VS+2*ROOM*i for i in range(1,7)]+[VN-.17]+[BS-.35,BN+.35]*(s=='W')
            if s=='W' and n=='main':P=[VS+.17,VS+2*ROOM,VS+4*ROOM,BN+.3,VN-4*ROOM,VN-2*ROOM,VN-.17,BS-.3]
            elif s=='E' and n=='main':P=[VS+.17]+[VS+2*ROOM*i for i in range(1,7)]+[VN-.17]
            elif n=='bay' and s=='W':P=[BS+.2,BN-.2]
            elif n in('north','south'):P=[lo+.17,hi-.17]
            for t in P:
                x=X(t);z1=min(at(f.top,max(.01,x-.16)) if x>.17 else at(f.top,.01),at(f.top,min(L-.01,x+.16)))-.3
                if .12<x<L-.12 and not any(w['x0']<x+.2 and w['x1']>x-.2 and w['z1']>3.8 for w in o):bx(f,x-.15,x+.15,0,.09,3.78,z1,TR,'wood','bu')
            if n=='bay' and s=='W':
                bx(f,0,L,0,.14,10.78,10.94,TR,'wood','b');bx(f,0,L,0,.09,10.66,10.78,TR,'wood','b')
                for x in (L*.5-2.05,L*.5+2.05):streaks(f,x-.6,x+.6,SILL[1]-.1,SID,'clapboard',int(x*10),2)
            if n=='main' and s=='E':
                for x in (1.6,L-1.6):spout(f,x,9.75,TR)
                for i in (1,4,9,12):streaks(f,X(VS+ROOM*(i+.5))-.6,X(VS+ROOM*(i+.5))+.6,SILL[1]-.1,SID,'clapboard',i,3)
                meter(f,X(VS+1.2),n=3);gas(f,X(VS+4*ROOM))
                for t in (-12.0,-8.0,12.0,16.0):
                    x=X(t);z=f.g(x,.7);bx(f,x-.5,x+.5,.25,1.15,z-.5,z+.06,'#9d9a92','concrete','b');bx(f,x-.42,x+.42,.3,1.1,z+.061,z+.86,'#a9aca8','metal_panel','d');f.tube((x,-.7,z+.86),(x,-.7,z+.92),.3,n=10,slot='metal',color='#5f6362')
                for t in (-3.9,7.9):hood(f,X(t),2.6)
                lamp(f,X(VS+ROOM*7.5)+.95,2.3);pack(f,X(20.0),3.1);pack(f,X(-20.0),3.1)
            if n=='main' and s=='W' and L>8:
                spout(f,.55 if p0[1]>0 else L-.55,9.75,TR)
                for t in [t for t in (-21.7,13.75) if .7<X(t)<L-.7]:streaks(f,X(t)-.6,X(t)+.6,SILL[1]-.1,SID,'clapboard',int(abs(t)),3)
            if n=='north' and s=='N':lamp(f,X(5.1)+.9,2.3)
            if s in 'NS' and L<3:spout(f,L/2,9.7,TR)
        return dict(color=SID,slot='clapboard',ops=o,base=(3.7,'brick',BRK),extra=dress)
    B=stand(m,ZZ,lod,-1.0,look,cope=TR,g=g)

    # close the narrow gap under each side eave of the cross gable, beside the bay
    for a,c in ((BN+.011,BC+4.596),(BC-4.596,BS-.011)):m.box(-4.462,WU+.032,a,c,10.12,11.19,'clapboard',SID,'u')
    # ---- the drive-in canopy
    cu0,cu1,cv0,cv1=-20.35,-6.25,-7.6,6.45;e0,e1,f0,f1=cu0+.42,cu1-.3,cv0+.42,cv1-.42
    can=Body((cu0,cu1,cv0,cv1),[W_(cu0,5.35,K),E_(cu1,5.35,K),S_(cv0,5.35,K),N_(cv1,5.35,K)],**H)
    roof(m,[can],lod,soffit=False)
    for x0,x1,y0,y1 in ((e0,e1,f0,f0+.4),(e0,e1,f1-.4,f1),(e0,e0+.4,f0+.4,f1-.4),(e1-.4,e1,f0+.4,f1-.4)):m.box(x0,x1,y0,y1,3.66,5.16,'wood',TR,'u')
    m.poly([(e0+.4,f0+.4,3.9),(e0+.4,f1-.4,3.9),(e1-.4,f1-.4,3.9),(e1-.4,f0+.4,3.9)],'wood','#d9d4c4')
    for x0,x1,y0,y1 in ((cu0,cu1,cv0,f0),(cu0,cu1,f1,cv1),(cu0,e0,f0,f1),(e1,cu1,f0,f1)):m.poly([(x0,y0,5.14),(x0,y1,5.14),(x1,y1,5.14),(x1,y0,5.14)],'wood',shade(TR,.93))
    # link to the building, a flat roof
    m.box(e1+.001,WU-.001,f0+.02,f1-.02,3.66,4.0,'wood',TR,'r')
    m.poly([(e1,f0+.02,4.012),(WU,f0+.02,4.012),(WU,f1-.02,4.012),(e1,f1-.02,4.012)],'roof_membrane',TAR)
    cols=[(u,v) for u in (e0+.4,e0+1.75) for v in (f0+.4,f1-.4)]+[(u,v) for u in (-7.9,) for v in (f0+.4,f1-.4)]+[(BU-1.15,v) for v in (f0+.4,f1-.4)]
    for u,v in cols:
        z0=g(min(u,WU),v)-.4
        m.box(u-.4,u+.4,v-.4,v+.4,z0,1.1,'brick',BRK,'d');m.box(u-.45,u+.45,v-.45,v+.45,1.1,1.24,'wood',TR,'d')
        m.box(u-.27,u+.27,v-.27,v+.27,1.24,3.66,'wood',TR,'du')
        if not lod:
            m.box(u-.33,u+.33,v-.33,v+.33,1.24,1.4,'wood',TR,'d');m.box(u-.33,u+.33,v-.33,v+.33,3.45,3.659,'wood',TR,'u')
    cupola(m,-13.3,-.58,7.7,9.05,1.15,TR,'#55504b',lod,.34)
    if not lod:
        m.box(-14.0,-12.6,-1.28,.12,9.02,9.09,'wood',TR,'')
        for u,v in ((u,v) for u in (-17,-13.3,-9.6) for v in (-3.8,2.6)):m.box(u-.14,u+.14,v-.14,v+.14,3.86,3.899,'lit_glass','#e8dfb8','u')
        for a,e_,y in ((e0,e1,f1+.011),(e0,e1,f0-.011)):
            letters(m,"12' Clearance",-13.3,y,4.25,.27,math.pi if y>0 else 0,.02,'paint','#34343a','sans',lod)
        for y0,y1 in ((f0-.06,f0),(f1,f1+.06)):m.box(e0-.06,e1,y0,y1,5.0,5.14,'wood',TR,'')
        m.box(e0-.06,e0,f0,f1,5.0,5.14,'wood',TR,'')
        # drive paving under the canopy, benches and a waste bin by the doors
        for p in ((-7.0,-3.4),(-7.0,-5.2)):
            z=g(WU,p[1])
            m.box(-5.3,-4.85,p[1]-.8,p[1]+.8,z+.42,z+.49,'wood','#6b4e35','');m.box(-4.92,-4.86,p[1]-.8,p[1]+.8,z+.55,z+.9,'wood','#6b4e35','')
            for t in (-.7,.7):m.box(-5.25,-4.9,p[1]+t-.04,p[1]+t+.04,z-.3,z+.42,'metal',IRON,'du')
            break
        m.tube((-5.2,4.6,g(WU,4.6)-.2),(-5.2,4.6,g(WU,4.6)+1.0),.28,n=8,slot='metal',color='#3c3a36')
    letters(m,'Hampton Inn',BU,BC,9.66,.82,-math.pi/2,.07,'paint',RED,'serif',lod)
    # ---- the deck at the south end
    du0,du1,dv0=5.5,10.3,-37.3
    m.box(du0,du1,dv0,PS-.001,.72,.9,'wood','#8d8a84','n')
    m.box(du0+.05,du1-.05,dv0+.05,PS-.02,-1.0,.72,'wood','#6f6a62','ud')
    if lod:return
    for a,c,e in (((du0+.07,dv0+.07),(du1-.07,dv0+.07),(1,1)),((du0+.07,PS),(du0+.07,dv0+.11),(1,0)),((du1-.07,dv0+.11),(du1-.07,PS),(0,1))):
        rail(m,a,c,.9,.98,'#6d5647',.22,1.9,e)
    # table, chairs and a closed umbrella
    m.tube((7.1,-36.0,.9),(7.1,-36.0,3.1),.03,n=6,slot='metal',color='#8b8d8c');m.tube((7.1,-36.0,1.62),(7.1,-36.0,1.67),.5,n=10,slot='metal',color='#9a9c99')
    m.tube((7.1,-36.0,2.1),(7.1,-36.0,3.0),.14,.04,8,'paint','#d9d5c8')
    for dx in (-.85,.85):
        m.box(7.1+dx-.25,7.1+dx+.25,-36.25,-35.75,1.3,1.36,'metal','#9a9c99','');m.box(7.1+dx*1.3-.03,7.1+dx*1.3+.03,-36.25,-35.75,1.36,1.85,'metal','#9a9c99','')
        for t in (-.22,.22):m.box(7.1+dx+t-.02,7.1+dx+t+.02,-36.02,-35.98,.9,1.3,'metal','#77797a','du')
    # ---- ramp rail and lamp post in front of the north wing
    for a,c in (((-6.3,15.0),(-6.3,10.6)),((-6.3,10.6),(-6.3,7.2))):rail(m,a,c,g(WU,11),.95,'#2f3132',.3,2.2,(1,int(c[1]<8)),'metal')
    for v,u in ((11.8,-7.0),):
        z=g(WU,v);m.tube((u,v,z-.3),(u,v,z+3.3),.07,n=8,slot='metal',color=IRON)
        m.box(u-.2,u+.2,v-.2,v+.2,z+3.3,z+3.75,'lit_glass','#e8dcae','');m.box(u-.26,u+.26,v-.26,v+.26,z+3.75,z+3.86,'metal',IRON,'')
    # ---- pipes and caps on the back slope
    for u,v,h in ((11.0,17.4,.5),(9.3,7.6,.6),(12.6,-13.2,.5),(11.5,-23.0,.35),(10.8,26.0,.35)):
        vents(m,B,[(u,v)],h,.09,'#8d9090');z=height(B,u,v)+h;m.box(u-.2,u+.2,v-.2,v+.2,z,z+.12,'metal','#cfd0cc','')

draw.angle=A
build=turned(draw)
