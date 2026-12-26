"""The North Amherst School (toa-5266, about 1870): a brick schoolhouse on a raised basement under a slate roof with clipped
gable ends and a gable over the entrance porch, facing east, with a long flat-roofed brick rear part to the west. Town
property; it housed the Amherst Survival Center and later a Head Start programme.

FOUND (web): https://www.digitalamherst.org/items/show/869 (postcard about 1910, "The School House, North Amherst": red
brick, white stone lintels and sills, belt course over basement windows, slate roof, round window in the front gable,
porch with a hip roof on posts, steep flight of steps, louvred ventilator);
https://www.amherstindy.org/2022/05/27/finance-committee-discusses-disposition-of-towns-surplus-buildings/ (town uses
the building for Head Start and storage).
MEASURED (public laser scan): front roof ridge 11.05 m, slope .73, eaves 6.75 m, clipped ends from 9.9 m, front gable
ridge 9.25 m, rear flat roof 6.5 to 6.8 m, porch roof 5.3 to 6.2 m, ventilator 12.6 m, chimneys, west door canopy 4.5 m.
SEEN (state aerials 2019 to 2025): pale grey slate, white flat roof, steps east of the porch, ramp along the south wall.
INFERRED: the front windows follow the postcard (two tall ones and two basement ones each side of the porch).
MADE UP: all windows of the south, north and west walls, the rear part's walls, west iron stair, ramp length, lamps,
meters, pipes, today's paint. No sign: no source shows one.
SEAT: -0.30, the scanned ground lies 0.3 m above the ground file.
"""
import os,sys,re,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_route9_2_common import *

NAME='cloud_north_amherst_school';IDS=['toa-5266'];A=8.9;SEAT={'toa-5266':-0.30}
BR='#935a48';BR2='#8a5442';ST='#c6c0b0';RF='#75777a';TR='#d3cfc2';FR='#d6d3c8';DK='#4a443d';DOOR_='#5a4033'
GL=('#2b363b','#384448','#2f3a3d','#26313a','#4c545a')
UW,UF,UE,UP=-11.45,-1.24,10.6,10.75;FS,FN=-10.79,10.45;RS,RN=-10.1,10.45;PV=3.8;FL=1.95

def gfile(ring):
    p=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'scan','ground-north-amherst.txt');s=open(p).read().split(f'## {IDS[0]}\n')[1].split('## ')[0]
    return slope(ring,{int(k):[float(x) for x in r.split()] for k,r in re.findall(r'edge (\d+) .*?: (.*)',s)},SEAT[IDS[0]])

TABLES=()
def painted(m):m.f=[(i,'paint' if s=='wood' and c not in TABLES else s,c,sm) for i,s,c,sm in m.f]

def draw(m,b,lod,pieces):
    g=gfile(uv(b['ring'],A))
    H=dict(slot='roof_slate',color=RF,trim=TR,thick=.2)
    front=Body((UF-.36,11.0,FS-.24,FN+.25),[(.727,0,7.597),(-.727,0,14.503),(0,.65,9.9-.65*FS),(0,-.65,9.9+.65*FN)],**H)
    gab=Body((4.9,11.05,-PV-.25,PV+.25),[(0,.65,9.25),(0,-.65,9.25)],**H)
    rear=Body((UW-.15,-1.2,RS-.15,RN+.15),[(.033,0,6.87)],slot='roof_membrane',color='#cfcec8',trim=TR,thick=.24)
    for body in (front,gab,rear):body.cheek=('brick',BR)
    Z=[('front',(UF,UE,FS,FN),0,dict(bodies=[front,gab,rear])),('pav',(UE,UP,-PV,PV),0,dict(bodies=[front,gab]))]
    ring=[(UW,RS),(UF,RS),(UF,FS),(UE,FS),(UE,-PV),(UP,-PV),(UP,PV),(UE,PV),(UE,FN),(UF,FN),(UW,RN)]

    def look(z,nb_,L,s,p0,p1):
        X=along(s,p0);o=[];n=z['name']
        gz=lambda t:g(t,p0[1]) if s in 'NS' else g(p0[0],t)
        def win(t,w,z0,z1,bars=(1,3),head='flat'):
            x=X(t)
            if x-w/2>.22 and x+w/2<L-.22 and z0>gz(t)+.18:o.append(W(x,w,z0,z1,bars=bars,frame=FR,glass=GL[int(abs(t*3+z0))%5],sill=True,head=head,depth=.18))
        def pair(t,w=1.1,base=True):
            win(t,w,2.95,5.6)
            if base:win(t,w,.55,1.5,(2,1))
        def dr(t,z0,glass=False,w=1.05,h=2.2):
            x=X(t)
            if x-w/2>.15 and x+w/2<L-.15:o.append(dict(door(x,z0,w,h,DOOR_,FR,glass),nostep=True))
        if n=='pav' and s=='E':
            dr(0,FL,False,1.9,2.55)
        elif n=='front' and s=='E':
            for t in (-9.0,-6.0,6.0,9.0):pair(t)
        elif n=='front' and s in 'SN' and p0[0]>UF-.1:
            for t in (1.2,4.7,8.2):pair(t)
        elif n=='rest':
            if s=='S':
                for t in (-9.6,-4.8,-2.6):pair(t,1.15)
                dr(-7.2,max(gz(-7.2)+.45,.45));win(-7.2,1.15,2.95,5.6)
            elif s=='N':
                for t in (-9.4,-6.9,-4.4):pair(t,1.15)
                dr(-2.4,gz(-2.4)+.08)
            elif s=='W':
                dr(0,FL)
                for t in (-7.6,-5.0,5.0,7.6):pair(t,1.15)
        def ex(f,L,ops):
            if lod:return
            a,e=f.ends
            if nb_ is None:
                band(f,ops,1.86,2.06,ST,.05,'concrete')
                for x0,x1 in free(f,ops,a+.003,e-.003,-.5,.45):bx(f,x0,x1,0,.04,-.55,.34,'#77615a','brick','bd')
                for o_ in ops:
                    if o_.get('door'):
                        c=(o_['x0']+o_['x1'])/2;w=o_['x1']-o_['x0']
                        bx(f,c-w/2-.14,c+w/2+.14,0,.09,o_['z1']+.01,o_['z1']+.2,ST,'concrete','b')
                        if w>1.5:
                            bx(f,c-w/2,c+w/2,-.15,-.1,o_['z1']-.5,o_['z1']-.42,FR,'paint','b');bx(f,c-.03,c+.03,-.15,-.09,o_['z0'],o_['z1'],FR,'paint','b')
                        else:pack(f,c,o_['z1']+.3)
                if s in 'NS' and L>8:
                    for x in (a+.35,e-.35):
                        if not any(o_['x0']<x+.2 and o_['x1']>x-.2 for o_ in ops):spout(f,x,at(f.top,x)-.3,DK)
                if s=='N' and n=='rest':meter(f,X(-10.7),None,2);gas(f,X(-3.4)) if 1<X(-3.4)<L-1 else None
        return dict(color=BR if n!='rest' else BR2,slot='brick',ops=o,extra=ex)
    stand(m,tile(ring,Z,('rest',0,dict(bodies=[rear,front]))),lod,-.6,look,g=g)

    # ---- front gable: round window, corbelled brick under the rakes
    def disk(z0,r,d,color,slot,n=16):
        m.poly([(UP+d,r*math.cos(t),z0+r*math.sin(t)) for t in [2*math.pi*i/n for i in range(n)]],slot,color)
    disk(7.7,.62,.04,ST,'concrete');disk(7.7,.47,.06,'#26313a','glass')
    if not lod:
        m.box(UP+.05,UP+.09,-.025,.025,7.24,8.16,'paint',FR,'l');m.box(UP+.05,UP+.085,-.46,.46,7.675,7.725,'paint',FR,'l')
        for sg in (-1,1):
            for i in range(12):
                v=sg*(.28+i*.29);zz=9.25-.65*abs(v)-.46
                m.box(UP,UP+.07,v-.09,v+.09,zz-.02,zz+.14,'brick',BR2,'l')
    # ---- porch: deck on brick piers, four pairs of posts, hip roof
    PU,PS,PN=12.55,-2.6,2.4
    m.box(UP,PU,PS,PN,FL-.2,FL-.01,'paint',ST,'l')
    for v in (PS+.2,PN-.2):m.box(PU-.45,PU-.05,v-.2,v+.2,g(UP,v)-.4,FL-.2,'brick',BR,'du')
    if not lod:
        for k in range(17):
            v=PS+.55+k*.24
            if v<PN-.45:m.box(PU-.1,PU-.06,v,v+.07,g(UP,v)-.1,FL-.2,'paint','#8d897f','du')
    for u,v in ((PU-.14,PS+.14),(PU-.14,-1.75),(PU-.14,1.55),(PU-.14,PN-.14),(UP+.12,PS+.14),(UP+.12,PN-.14)):
        m.box(u-.08,u+.08,v-.08,v+.08,FL-.01,4.98,'paint',FR,'du')
        if not lod:
            for z0,z1 in ((FL,FL+.16),(4.72,4.8)):m.box(u-.11,u+.11,v-.11,v+.11,z0,z1,'paint',FR,'')
    lo,hi,e=5.3,6.22,.28
    a,b_,c,d=(PU+e,PS-e,lo),(PU+e,PN+e,lo),(UP,PN-.5,hi),(UP,PS+.5,hi)
    m.poly([a,b_,c,d],'roof_slate',RF)
    m.poly([(UP,PS-e,lo),a,d],'roof_slate',RF);m.poly([b_,(UP,PN+e,lo),c],'roof_slate',RF)
    m.box(UP,PU+e-.02,PS-e+.02,PN+e-.02,4.98,5.28,'paint',TR,'l')
    # railing of the deck beside the steps
    SV=1.55
    if not lod:
        for p,r in (((PU-.14,PS+.14),(PU-.14,-1.82)),((PU-.14,1.62),(PU-.14,PN-.14)),((UP+.12,PS+.14),(PU-.14,PS+.14)),((PU-.14,PN-.14),(UP+.12,PN-.14))):
            balustrade(m,p,r,FL,.9,FR,.16,'paint')
    # steps down to the walk
    zg=g(UE,0);nst=10;rise=(FL-zg)/nst;tread=.31
    for i in range(nst):
        u0=PU+i*tread;top=FL-(i+1)*rise if i<nst-1 else zg+.04
        m.box(u0,u0+tread,-SV,SV,zg-.5,max(top,zg+.04),'concrete','#aaa69b' if i%2 else '#a19d92','dl')
    UB=PU+nst*tread
    for v in (-SV-.1,SV+.1):
        s_=1 if v>0 else -1
        for h_,t_ in ((.95,.09),(.14,.07)):
            y0,y1=v-.04,v+.04
            P=[(PU,FL+h_),(UB,zg+rise+h_)]
            m.poly([(P[0][0],y0,P[0][1]),(P[1][0],y0,P[1][1]),(P[1][0],y0,P[1][1]+t_),(P[0][0],y0,P[0][1]+t_)],'paint',FR)
            m.poly([(P[1][0],y1,P[1][1]),(P[0][0],y1,P[0][1]),(P[0][0],y1,P[0][1]+t_),(P[1][0],y1,P[1][1]+t_)],'paint',FR)
            m.poly([(P[0][0],y0,P[0][1]+t_),(P[1][0],y0,P[1][1]+t_),(P[1][0],y1,P[1][1]+t_),(P[0][0],y1,P[0][1]+t_)],'paint',FR)
        if not lod:
            for k in range(1,19):
                u=PU+k*(UB-PU)/19;zz=FL-(u-PU)/(UB-PU)*(FL-zg-rise)
                m.box(u-.022,u+.022,v-.022,v+.022,zz+.2,zz+.96,'paint',FR,'du')
        for u,zz in ((PU+.02,FL),(UB,zg+rise)):m.box(u-.09,u+.09,v-.09,v+.09,zz-rise-.3,zz+1.15,'paint',FR,'d')
    # two door lamps
    if not lod:
        for v in (-1.4,1.4):m.box(UP,UP+.18,v-.11,v+.11,3.7,4.05,'metal','#35332f','l');m.box(UP+.18,UP+.19,v-.07,v+.07,3.75,3.95,'lit_glass','#e8dcae','l')
    # ---- ventilator, chimneys
    m.box(4.15,5.35,-.7,.7,10.5,12.05,'paint','#b9ad90','d')
    P=[(4.0,-.85,12.05),(5.5,-.85,12.05),(5.5,.85,12.05),(4.0,.85,12.05)];apex=(4.75,0,12.65)
    for i in range(4):m.poly([P[i],P[(i+1)%4],apex],'roof_slate',RF)
    m.poly(P[::-1],'paint',TR)
    if not lod:
        for k in range(5):
            zz=11.25+k*.14;m.box(5.35,5.38,-.5,.5,zz,zz+.07,'paint',DK,'l');m.box(4.12,4.15,-.5,.5,zz,zz+.07,'paint',DK,'r')
    stack(m,.8,3.2,7.8,11.8,.9,.7,lod,'#8a4f3f',2)
    stack(m,-4.1,1.7,6.5,8.8,.8,.8,lod,'#8a4f3f',1)
    if lod:return
    for u,v in ((-8.8,8.2),(-5.5,3.0),(3.0,-6.5)):m.tube((u,v,6.5 if u<0 else 9.6),(u,v,(6.5 if u<0 else 9.6)+.75),.09,n=8,slot='metal',color='#8f9290')
    hatch(m,-4.6,-2.2,6.68)
    unit(m,-8.2,-5.4,6.6,1.5,1.2,.75,lod)
    # ---- west: door canopy, iron landing and stair from the upper floor
    m.box(-13.2,UW,-1.05,1.05,4.4,4.55,'metal','#6d6f70','r')
    for v in (-.95,.95):m.tube((-13.1,v,4.42),(UW-.02,v,3.7),.03,n=5,slot='metal',color=IRON,caps=False)
    m.box(-12.75,UW,-.95,.95,FL-.1,FL-.01,'metal','#55585a','r')
    for u,v in ((-12.68,.85),(-12.68,-.85)):m.tube((u,v,g(UW,v)-.3),(u,v,FL-.1),.05,n=6,slot='metal',color=IRON,caps=False)
    for p,r in (((-12.7,.9),(UW-.05,.9)),((-12.7,-.9),(-12.7,.9))):balustrade(m,p,r,FL,.95,IRON,.14,'metal')
    zg=g(UW,-4);nst=11;rise=(FL-zg)/nst
    for i in range(nst):
        v1=-.95-i*.27;zz=FL-(i+1)*rise
        m.box(-12.72,-11.75,v1-.27,v1,zz-.04,zz+.01,'metal','#55585a','')
    for u in (-12.74,-11.73):
        v1=-.95-nst*.27
        for h_ in (-.12,.95):m.tube((u,-.95,FL+h_),(u,v1,zg+h_),.035,n=6,slot='metal',color=IRON,caps=False)
        m.tube((u,v1,zg-.3),(u,v1,zg+.95),.035,n=6,slot='metal',color=IRON,caps=False)
    # ---- ramp up to the south door
    zd=max(g(-7.2,RS)+.45,.45);z0=g(-10.6,RS)+.03
    def slab_(u0,u1,za,zb):
        y0,y1=RS-1.45,RS-.02
        m.poly([(u0,y0,za),(u1,y0,zb),(u1,y1,zb),(u0,y1,za)],'concrete','#aaa69b')
        m.poly([(u0,y0,-.6),(u1,y0,-.6),(u1,y0,zb),(u0,y0,za)],'concrete','#8f8b81')
    slab_(-10.9,-7.9,z0,zd);slab_(-7.9,-6.4,zd,zd)
    m.poly([(-6.4,RS-1.45,-.6),(-6.4,RS-.02,-.6),(-6.4,RS-.02,zd),(-6.4,RS-1.45,zd)],'concrete','#8f8b81')
    for p,r in (((-10.9,z0),(-7.9,zd)),((-7.9,zd),(-6.45,zd))):
        m.tube((p[0],RS-1.4,p[1]+.92),(r[0],RS-1.4,r[1]+.92),.028,n=6,slot='metal',color=IRON,caps=False)
    for u,zz in ((-10.85,z0),(-9.4,(z0+zd)/2),(-7.9,zd),(-6.45,zd)):m.tube((u,RS-1.4,zz-.05),(u,RS-1.4,zz+.92),.024,n=6,slot='metal',color=IRON,caps=False)

draw.angle=A
def finished(m,b,lod,pieces):draw(m,b,lod,pieces);painted(m)
finished.angle=draw.angle
build=turned(finished)
