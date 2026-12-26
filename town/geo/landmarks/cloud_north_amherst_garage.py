"""North Amherst Motors on Sunderland Road (toa-5450, service shop of 1929): a gabled front building whose street end is a
tan stucco wall with a stepped parapet, dark copings, the white name board and two glazed overhead doors; behind it a low
gabled link and a wide workshop under a pale metal roof.

FOUND (web): https://northamherstmotors.com (repair business; the site refuses automated reading);
https://www.loc8nearme.com/massachusetts/amherst/north-amherst-motors/4187288/ (photograph of the street front: stucco,
stepped parapet, name board with its three lines, two sectional doors with panes, a pair of windows, a small plaque).
MEASURED (public laser scan): front roof ridge 8.6 m, its slopes and the flat end falling to 3.9 m, link ridge 5.75 m,
workshop roof 4.45 to 5.0 m.
SEEN (state aerials 2019 to 2025): front and link roofs re-covered dark grey between 2023 and 2025 (brown before), pale
workshop roof with strips of skylights, roof units at its north end, cars all round.
INFERRED: the street front is two planes about 1 m apart (the lower copings and the window seen above them); widths of board, doors and windows read from the photograph (about 162 px a metre).
MADE UP: every other wall and opening, the office door, workshop doors, lamps, meters, pipes. The drawing of two cars on
the board is left out. No planting.
SEAT: -0.19, the scanned ground lies 0.19 m above the ground file.
"""
import os,sys,re,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_route9_2_common import *
from letters import sign as letters

NAME='cloud_north_amherst_garage';IDS=['toa-5450'];A=10.9;SEAT={'toa-5450':-0.19}
ST='#c2b790';ST2='#b5aa85';CAP='#48413d';RF='#4c4e52';PALE='#8f9391';TR='#4e4743';DOORC='#625a53';FR='#57504a'
GL=('#2b363b','#384448','#2f3a3d','#26313a','#4c545a')
RU0,RU1,RV0,RV1,RV2=-18.98,2.69,-12.95,17.82,20.89
FU0,FU1,FV0,FV1=9.95,22.04,-18.06,7.96

def gfile(ring):
    p=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'scan','ground-north-amherst.txt');s=open(p).read().split(f'## {IDS[0]}\n')[1].split('## ')[0]
    return slope(ring,{int(k):[float(x) for x in r.split()] for k,r in re.findall(r'edge (\d+) .*?: (.*)',s)},SEAT[IDS[0]])

def sectional(x,w,z0,z1,leaf,lod,wicket=False,cols=4,glazed=(1,2,3),rows=4):
    """A sectional door as an opening 18 cm deep whose back is the glass; leafed() draws the door 2 cm in front of it."""
    o=dict(x0=x-w/2,x1=x+w/2,z0=z0,z1=z1,depth=.18,sill=False,head=None,bars=(0,0),frame=leaf,glass='#313e43',leaf=leaf,
           sect=(cols,rows,glazed),wicket=wicket,nostep=True)
    if lod:o.update(door=True,solid=True)
    return o
def leafed(f,o,dp=.16):
    """The door leaf of sectional() with a hole and a thin frame at every pane."""
    cols,rows,glazed=o['sect'];col=o['leaf'];x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];w=(x1-x0)/cols;h=(z1-z0)/rows
    def cell(a,b,c,d,holes):
        """Leaf between a..b and c..d, open at the holes (p,r) side by side."""
        if not holes:q(f,a,b,c,d,-dp,col,'paint');return
        zl,zh=c+.09,d-(.11 if d>z1-.01 else .09)
        q(f,a,b,c,zl,-dp,col,'paint');q(f,a,b,zh,d,-dp,col,'paint');at_=a
        for p,r in holes:
            q(f,at_,p,zl,zh,-dp,col,'paint');at_=r
            for u0,u1,v0,v1 in ((p-.022,p,zl-.022,zh+.022),(r,r+.022,zl-.022,zh+.022),(p,r,zl-.022,zl),(p,r,zh,zh+.022)):
                bx(f,u0,u1,-dp,-dp+.008,v0,v1,shade(col,1.18),'metal','b')
        q(f,at_,b,zl,zh,-dp,col,'paint')
    for i in range(cols):
        a,b=x0+i*w,x0+(i+1)*w;pl=a+(.11 if i==0 else .06);pr=b-(.11 if i==cols-1 else .06)
        for r in range(rows):
            holes=[] if r not in glazed else [(pl,pr)]
            if o['wicket'] and i==0 and r in glazed[:-1]:holes=[(pl,a+.25*w),(a+.42*w,pr-.06)]
            cell(a,b,z0+r*h,z0+(r+1)*h,holes)
    for r in range(1,rows):
        bx(f,x0+(w if o['wicket'] else .1),x1-.1,-dp,-dp+.006,z0+r*h-.012,z0+r*h+.012,shade(col,.75),'metal','b')
    if o['wicket']:                                             # the walk-through door in the first column
        a,b=x0+.32*w,x0+w-.02;top=z0+glazed[-1]*h
        for u0,u1,v0,v1 in ((a,a+.04,z0+.03,top),(b-.04,b,z0+.03,top),(a+.04,b-.04,top-.04,top),(a+.04,b-.04,z0+.03,z0+.07)):
            bx(f,u0,u1,-dp,-dp+.02,v0,v1,shade(col,.8),'metal','b')
        bx(f,b-.11,b-.07,-dp,-dp+.05,z0+1.0,z0+1.14,IRON,'metal','b')
    bx(f,(x0+x1)/2-.12,(x0+x1)/2+.12,-dp,-dp+.05,z0+.14,z0+.2,IRON,'metal','b')

# the street front is two planes (north is +v): a low stepped gable, and 1 m behind it on the south side the taller wall
FRONT=[(FV0,-10.7,4.3),(-10.7,-9.65,4.9),(-9.65,-7.65,5.68),(-7.65,-2.8,7.0),(-2.8,-.3,6.25),(-.3,2.0,5.45),(2.0,FV1,4.75)]
REAR=[(FV0,-16.8,7.0),(-16.8,-15.0,7.55),(-15.0,-13.0,8.1),(-13.0,-9.2,8.65),(-9.2,-7.2,8.15),(-7.2,-5.2,7.65)]
VM,BACK,LEDGE=-5.2,FU1-1.0,4.0
def roofz(v):
    return min(8.6+.31*(v+11),8.6-.36*(v+11)) if v<0 else max(8.6-.36*(v+11),4.7-.1*v)

def painted(m):m.f=[(i,'paint' if s=='wood' else s,c,sm) for i,s,c,sm in m.f]

def draw(m,b,lod,pieces):
    g=gfile(uv(b['ring'],A))
    front=Body((FU0-.16,BACK,FV0-.25,.0),[(0,.31,12.01),(0,-.36,4.64)],slot='roof_asphalt',color=RF,trim=CAP,thick=.18)
    tail=Body((FU0-.16,FU1-.02,-3.0,FV1+.16),[(0,-.1,4.7)],slot='roof_membrane',color='#b4b3ae',trim=CAP,thick=.18)
    link=Body((2.55,FU0,-8.0,5.4),[(0,.30,6.65),(0,-.35,4.7)],slot='roof_asphalt',color=RF,trim=CAP,thick=.16)
    low=Body((2.55,FU0,-13.12,-6.0),[(0,.04,4.93)],slot='roof_asphalt',color=RF,trim=CAP,thick=.16)
    shop_=Body([(RU0-.16,RV0-.16),(RU1+.16,RV0-.16),(RU1+.16,RV1+.16),(-10.37,RV1+.16),(-10.37,RV2+.16),(RU0-.16,RV2+.16)],[(0,.038,4.944),(0,-.038,5.096)],slot='roof_membrane',color=PALE,trim='#d6d6d0',thick=.2)
    nose=Body((BACK,FU1-.02,VM,.0),front.planes,slot='roof_asphalt',color=RF,trim=CAP,thick=.18)
    ledge=Body((BACK-.3,FU1-.02,FV0-.02,VM),[(0,0,LEDGE)],slot='roof_membrane',color='#8b8c88',trim=CAP,thick=.1)
    for body in (front,nose,ledge,tail,link,low,shop_):body.cheek=('stucco',ST2)
    for body in (front,nose,ledge):body.cheek=('stucco',ST)
    Z=[('shop',(RU0-.1,RU1,RV0,RV2+.1),0,dict(bodies=[shop_])),
       ('front',(FU0,FU1,FV0,FV1),0,dict(bodies=[front,nose,ledge,tail,link,low])),
       ('link',(RU1,FU0,-12.96,6),0,dict(bodies=[link,low,shop_,front]))]
    ring=[(FU0,-12.96),(FU0,FV0),(FU1,FV0),(FU1,FV1),(FU0,FV1),(FU0,5.23),(8.47,5.23),(8.47,2.76),(4.47,2.76),(4.47,5.14),(RU1,5.14),(RU1,RV1),(-10.53,RV1),(-10.53,RV2),(RU0,RV2),(RU0,RV0),(RU1,RV0),(RU1,-12.96)]

    def look(z,nb_,L,s,p0,p1):
        X=along(s,p0);o=[];n=z['name']
        gz=lambda t:g(t,p0[1]) if s in 'NS' else g(p0[0],t)
        def win(t,w,z0,z1,bars=(2,1)):
            x=X(t)
            if x-w/2>.2 and x+w/2<L-.2:o.append(shop(x,w,z0,z1,*bars,FR,glass=GL[int(abs(t*3+z0))%5],sill=False,depth=.14,case=TR))
        def dr(t,glass=False,w=1.05,h=2.15):
            x=X(t)
            if x-w/2>.15 and x+w/2<L-.15:o.append(dict(door(x,gz(t)+.06,w,h,DOORC,FR,glass),nostep=False))
        def gar(t,w,h,pane=True,leaf=DOORC,wicket=False):
            x=X(t)
            if x-w/2>.2 and x+w/2<L-.2:o.append(sectional(x,w,gz(t)+.03,gz(t)+.03+h,leaf,lod,wicket) if pane else dict(roll(x,w,gz(t)+.03,gz(t)+.03+h,leaf,0),nostep=True))
        if n=='front' and s=='E':return None
        street=n=='street'
        if street:
            win(-10.45,1.7,1.2,2.4,(1,0));gar(-5.15,3.15,3.05);gar(-.55,3.5,3.15,wicket=True);win(-15.6,1.55,1.15,2.45);dr(-13.3,True);dr(5.6);win(3.4,1.2,1.2,2.4)
        elif n=='front' and s=='S':
            for t in (11.8,14.6,19.2):win(t,1.4,1.1,2.4)
            for t in (12.4,16.4,20.0):win(t,1.1,3.7,4.9)
        elif n=='front' and s=='N':
            gar(13.2,3.0,3.0,False);gar(17.2,3.0,3.0,False);dr(20.4)
        elif n=='shop' and s=='S':
            gar(-13.6,3.6,3.3);gar(-7.6,3.6,3.3);dr(-2.9);win(.6,1.4,1.2,2.4);win(-17.2,1.4,1.2,2.4)
        elif n=='shop' and s=='N':
            gar(-6.6,3.6,3.3,False);gar(-1.3,3.6,3.3,False);dr(-14.8);win(-17.0,1.2,1.4,2.4);win(1.0,1.0,1.4,2.4)
        elif n=='shop' and s=='W':
            for t in (-9.5,-4.0,1.5,7.0,12.5,18.0):win(t,1.5,1.8,2.9)
        elif n=='shop' and s=='E':
            gar(11.4,3.4,3.2,False);dr(15.6);win(-9.0,1.3,1.3,2.4)
        elif n=='link' and s=='S':
            gar(6.6,3.2,3.0)
        elif n=='link' and s=='N':dr(6.4)

        def ex(f,L,ops):
            if lod:return
            a,e=f.ends
            for o_ in ops:
                x0,x1,z0,z1=o_['x0'],o_['x1'],o_['z0'],o_['z1'];c=(x0+x1)/2
                if o_.get('roll') or o_.get('sect'):
                    bx(f,x0-.14,x0-.004,0,.05,z0,z1+.004,TR,'paint','bd');bx(f,x1+.004,x1+.14,0,.05,z0,z1+.004,TR,'paint','bd');bx(f,x0-.14,x1+.14,0,.06,z1+.008,z1+.16,TR,'paint','b')
                    if o_.get('sect'):leafed(f,o_)
                elif o_.get('door'):
                    pack(f,c,z1+.25)
            if nb_ is None:
                if not street:
                    for x in (a+.45,e-.45):
                        if L>6 and not any(o_['x0']<x+.2 and o_['x1']>x-.2 for o_ in ops):spout(f,x,at(f.top,x)-.25,CAP)
                    for o_ in ops:
                        if o_.get('roll') or o_.get('sect'):
                            for x in (o_['x0']-.3,o_['x1']+.3):
                                if a+.2<x<e-.2:bollard(f,x,.4)
                if n=='shop' and s=='N':meter(f,X(-11.5),None,2);gas(f,X(-12.6))
                if n=='shop' and s=='W':
                    for t in (-1.2,4.5,15.0):hx=X(t);bx(f,hx-.3,hx+.3,0,.18,3.3,3.8,'#9c9e99','metal','b')
        base=(.24,'concrete','#8b877d') if nb_ is None else None
        if street:return o,ex,base
        k=dict(color=ST if n=='front' else ST2,slot='stucco',ops=o,base=base,extra=ex)
        return k
    stand(m,tile(ring,Z,('rest',0,dict(bodies=[shop_,link,low]))),lod,-.55,look,g=g)

    # the street wall with its stepped top; no roof reaches it, so it is drawn here
    o,ex,base=look(dict(name='street'),None,FV1-FV0,'E',(FU1,FV0),(FU1,FV1))
    def fn(f,L):
        top=[[(max(0,v0-FV0),t),(min(L,v1-FV0),t)] for v0,v1,t in FRONT]
        f.ends=(0,L);f.top=top;f.low=[[(0,-.6),(L,-.6)]];f.seam=(False,False);f.g=lambda x,d=.3:g(FU1+d,FV0+x)
        op=upwall(f,f.low,top,ST,o,lod,'stucco',base)
        ex(f,L,op)
        if lod:return
        for d_ in op:
            if d_.get('door') and not d_.get('nostep'):stoop(f,d_)
        # name board
        xa,xb=-8.8-FV0,-1.55-FV0
        bx(f,xa,xb,0,.07,4.25,5.62,'#e6e4dc','paint','b')
        tx=(xa+xb)/2
        for txt,zz,h,col in (('NORTH AMHERST MOTORS',5.05,.38,'#93262a'),('COLLISION & MECHANICAL REPAIR',4.68,.22,'#26272a'),('AUTO & TRUCK RENTAL',4.37,.2,'#26272a')):
            cap=min(h,(xb-xa-.7)/max(1e-6,letters(Mesh(),txt,0,0,0,1.0,lod=1)))
            letters(f,txt,tx,-.07,zz,cap,0,.012,'paint',col)
        bx(f,-3.3-FV0,-2.75-FV0,0,.03,1.85,2.45,'#dedcd4','paint','b');q(f,-3.2-FV0,-2.85-FV0,2.0,2.35,.034,'#2f5c9a','paint')
    face(m,(FU1,FV0),(FU1,FV1),fn)
    # ---- the parapets above the roofs: backs, risers and copings of the two planes
    def parapet(U0,U1,steps,under,face_):
        """under(v): where the back of the parapet starts; face_: draw the front of this plane here too."""
        for i,(v0,v1,t) in enumerate(steps):
            peak=[(U0,-11.0,under(-11.0))] if v0<-11<v1 else []
            m.poly([(U0,v1,under(v1)),*peak,(U0,v0,under(v0)),(U0,v0,t),(U0,v1,t)],'stucco',ST2)
            if face_:                                    # from the roof up; below it the cheek of the roof is the wall
                top=[(U1,-11.0,roofz(-11.0))] if v0<-11<v1 else []
                m.poly([(U1,v0,roofz(v0)),*top,(U1,v1,roofz(v1)),(U1,v1,t),(U1,v0,t)],'stucco',ST)
            if not lod:m.box(U0-.06,U1+.09,v0,v1,t+.002,t+.17,'paint',CAP,'d')
            else:m.poly([(U0,v0,t),(U1,v0,t),(U1,v1,t),(U0,v1,t)],'paint',CAP)
            if not i:continue
            p=steps[i-1][2]
            if t>p:m.poly([(U0,v0,p),(U1,v0,p),(U1,v0,t),(U0,v0,t)],'stucco',ST)
            else:m.poly([(U1,v0,t),(U0,v0,t),(U0,v0,p),(U1,v0,p)],'stucco',ST)
    parapet(FU1-.3,FU1,FRONT,lambda v:(roofz(v)-.25 if v>VM else LEDGE-.1),False)
    parapet(BACK-.3,BACK,REAR,lambda v:roofz(v)-.25,True)
    for U0,U1,v,z,t,flip in ((BACK-.3,BACK,FV0,roofz(FV0)-.25,REAR[0][2],False),(BACK-.3,BACK,VM,roofz(VM)-.25,REAR[-1][2],True),
                             (FU1-.3,FU1,FV1,roofz(FV1)-.2,FRONT[-1][2],True),(FU1-.3,FU1,FV0,LEDGE-.1,FRONT[0][2],False)):
        P=[(U0,v,z),(U1,v,z),(U1,v,t),(U0,v,t)];m.poly(P[::-1] if flip else P,'stucco',ST)
    def upper(f,L):                                       # the upper window in the tall wall, seen over the low front
        a=-11.0-FV0
        bx(f,a-.55,a+.55,0,.03,4.75,5.9,TR,'paint','b');q(f,a-.45,a+.45,4.85,5.8,.035,GL[1],'glass')
        bx(f,a-.025,a+.025,.036,.046,4.85,5.8,TR,'paint','b')
    face(m,(BACK,FV0),(BACK,VM),upper)
    # ---- roofs: skylight strips and units on the workshop, vent pipes
    zf=lambda u,v:5.02-.038*abs(v-2)
    for u0 in (-15.6,-13.9,-10.0,-8.5,-4.6,-3.0):
        for v0,v1 in ((-8.4,-6.2),(9.2,11.6)):
            if lod:continue
            m.poly([(u0,v0,zf(0,v0)+.04),(u0+.6,v0,zf(0,v0)+.04),(u0+.6,v1,zf(0,v1)+.04),(u0,v1,zf(0,v1)+.04)],'metal','#dadfdc')
    unit(m,-16.6,18.0,4.45,2.2,1.6,1.0,lod);unit(m,-4.0,15.4,4.55,2.0,1.7,1.1,lod)
    if lod:painted(m);return
    pipes(m,[(-8.6,2.6),(-7.9,4.0),(-9.6,-3.2)],4.9,.6)
    fan(m,-12.0,6.0,4.82);hatch(m,16.0,3.5,4.33)
    unit(m,13.0,-1.6,4.9,1.0,.8,.6,lod)

    painted(m)
draw.angle=A
build=turned(draw)
