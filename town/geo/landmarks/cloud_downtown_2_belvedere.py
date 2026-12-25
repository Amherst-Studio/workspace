"""House of about 1880 on North Pleasant Street, Amherst, now shops and offices (toa-10028): cross gables, a square lookout on the ridge
and a porch around the street corner that ends in a pavilion.

READ: only the record (about 1880, 2.5 floors, professional building and shops). No page describes the building.
MEASURED (2015 public laser scan): the main roof, ridge 11.3 m, eaves 7 m; the lower west part, ridge 10.4 m; two cross gables 9.7 m high; the lookout, walls to
 13.5 m and top 14.9 m; the porch roof from 3.4 to 4.3 m along the south and east; the pavilion at the corner, top 5.5 m; the two-storey
 bay at the north-east; the chimney; a roof at 6.9 m outside the west wall, on the deck of the record.
MEASURED (record): the outline and that deck.
INFERRED: shop doors under the porch towards the street and the south; the west roof covers a back porch of two floors.
INVENTED: board siding and all colours, windows, doors, porch posts and rails, steps, brackets, basement windows,
 back door, lamps, meters, downspouts, condenser and vents. There is no sign on the model.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_downtown_2_common import *

NAME='cloud_downtown_2_belvedere';IDS=['toa-10028'];A=3.5
CO='#d9cfae';SH='#8c6a4a';TR='#e6e1d2';AC='#3f5548';RF='#54534f';ST='#9b9488';FLR='#7d7f7c'
G0={0:[.34,.36],1:[.36,.38],2:[.38,.35],3:[.35,.06],4:[.06,-.16],5:[-.16,-.22],6:[-.22,-.66],7:[-.66,-.64],8:[-.64,-.93],9:[-.93,-.89],
 10:[-.89,-1.35],11:[-1.35,-.99,-.12],12:[-.12,.01,.11,.23,.34]}

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(R,G0,0)
    H=dict(slot='roof_asphalt',color=RF,trim=TR,thick=.22);K=.955
    e=Body((-5.75,8.28,-3.0,7.0),[S_(2.35,11.3,K),N_(2.35,11.3,K)],**H)
    w=Body((-11.55,-5.40,-2.75,5.5),[S_(1.70,10.42,.91),N_(1.70,10.42,.91)],**H)
    cen=Body((-2.5,4.1,-3.42,7.78),[W_(.78,9.68,K),E_(.78,9.68,K)],**H)
    wg=Body((-11.55,-6.30,-2.75,5.5),[W_(-9.30,9.66,K),E_(-9.30,9.66,K)],**H)
    cup=Body((-1.45,2.95,.45,4.25),[W_(-1.05,13.42,.8),E_(2.55,13.42,.8),S_(.85,13.42,.93),N_(3.85,13.42,.93)],**H)
    ne=Body((7.95,10.5,2.7,6.25),[E_(10.17,6.15,.27)],**H)
    hs=[(-11.3,-2.35),(-5.5,-2.35),(-5.5,-2.60),(-2.05,-2.60),(-2.05,-3.05),(3.62,-3.05),(3.62,-2.60),(7.93,-2.60),(7.93,3.0),(10.3,3.0),(10.3,5.95),(7.93,5.95),(7.93,8),(-11.3,8)]
    HP=Polygon(hs);out=lambda p:(p if hasattr(p,'exterior') else box(p[0],p[2],p[1],p[3])).difference(HP)
    cx,cy=9.45,-3.72;oct_=Polygon([(cx+3.1/math.cos(math.pi/8)*math.cos(math.pi/8+k*math.pi/4),cy+3.1/math.cos(math.pi/8)*math.sin(math.pi/8+k*math.pi/4)) for k in range(8)])
    por=Body(out(Polygon([(-11.5,-6.65),(10.5,-6.65),(10.5,3.0),(7.9,3.0),(7.9,-2.4),(-11.5,-2.3)])),[S_(-6.3,3.42,.235),E_(10.17,3.48,.34)],**{**H,'thick':.16})
    pav=Body(out(oct_),[(-.75*math.cos(k*math.pi/4),-.75*math.sin(k*math.pi/4),5.55+.75*(math.cos(k*math.pi/4)*cx+math.sin(k*math.pi/4)*cy)) for k in range(8)],**{**H,'thick':.16})
    for x in (e,w,cen,wg):x.cheek=('clapboard',CO)
    hb=[e,w,cen,wg]
    Z=tile(R,[('cup',(-1.05,2.55,.85,3.85),0,dict(bodies=[cup])),('ne',(7.93,10.3,3.0,5.95),0,dict(bodies=[ne])),('back',(7.93,10.3,5.95,8),0,dict(void=True)),
              ('w',[(-11.3,-2.35),(-5.5,-2.35),(-5.5,8),(-11.3,8)],0,dict(bodies=hb)),('e',[(-5.5,-2.60),(-2.05,-2.60),(-2.05,-3.05),(3.62,-3.05),(3.62,-2.60),(7.93,-2.60),(7.93,8),(-5.5,8)],0,dict(bodies=hb))],
           ('porch',0,dict(open=True,bodies=[por,pav])))
    pz=[z['poly'] for z in Z if z['name']=='porch'][0];pz=max(parts(pz),key=lambda p:p.area) if hasattr(pz,'geoms') else pz
    F0=.62
    def look(z,nb,L,s,p0,p1):
        n=z['name'];o=[];X=along(s,p0);nn=nb['name'] if nb else None;under=nn in('porch','back')
        G=lambda x:max(g(p0[0]+(p1[0]-p0[0])*t/L,p0[1]+(p1[1]-p0[1])*t/L) for t in (x-.7,x,x+.7))
        win=lambda x,z0,z1,w=.98,bars=(1,1),**k:W(x,w,z0,z1,bars=bars,frame=TR,depth=.09,sill=False,head=None,case=TR,**k)
        dr=lambda x,z0,w=1.0,h=2.15,leaf=AC,**k:W(x,w,z0,z0+h,door=True,frame=TR,leaf=leaf,bars=(0,0),depth=.12,head=None,case=TR,**k)
        shop=lambda x,w=1.9:W(x,w,F0+.55,F0+2.35,bars=(2,0),frame=TR,depth=.1,sill=False,head=None,case=TR)
        lows=lambda xs:[W(x,.85,G(x)+.3,min(G(x)+.75,.2),bars=(1,0),frame=TR,depth=.08,sill=False,head=None) for x in xs if G(x)<-.45]
        if n=='cup':o=[W(L*k,.72,11.95,13.05,bars=(1,1),frame=TR,depth=.08,sill=False,head=None,case=TR) for k in ((.2,.5,.8) if L>3.3 else (.27,.73))]
        elif nb is not None and not under:return dict(color=CO,slot='clapboard')
        elif n=='ne':
            hi=[win(L*k,4.35,5.6 if s!='E' else 5.55,.9) for k in ((.27,.73) if L>2.5 else (.5,))]
            o=hi+([shop(L/2,2.0)] if s=='E' else [win(L/2,1.35,2.85,.9)])
            if s=='S':o=hi+[dr(L/2,F0+.02,.92,nostep=True)]
        elif s=='S':
            if n=='w':o=[dr(X(-10.1),F0+.02,nostep=True),shop(X(-7.6),2.1)]+[win(X(u),4.65,6.15) for u in (-10.1,-7.3)]+[win(X(-9.3),7.5,8.6,.85)]
            elif L>5:o=[dr(X(.78),F0+.02,1.7,2.3,nostep=True),win(X(-1.15),1.3,2.9,.9),win(X(2.75),1.3,2.9,.9)]+[win(X(u),4.65,6.15) for u in (-1.0,.78,2.56)]+[win(X(.78),7.35,8.6,1.0)]
            elif L>4:o=[shop(X(5.9),2.3)]+[win(X(u),4.65,6.15) for u in (4.9,6.8)]
            elif L>2:o=[dr(X(-4.6),F0+.02,nostep=True),win(X(-3.0),1.3,2.9,.9)]+[win(X(u),4.65,6.15,.95) for u in (-4.7,-3.05)]
        elif s=='E' and L>4:
            o=[dr(X(.35),F0+.02,1.7,2.3,nostep=True),shop(X(-1.6),1.6),win(X(2.05),1.3,2.9,.95)] if under else []
            o+=[win(X(v),4.75,6.3) for v in (-1.35,.75,2.35 if L>5 else 2.2)]+[win(X(2.35),7.9,9.3,.95)]*(L>7)+[win(X(1.6),8.0,9.3,.95)]*(L<7)
        elif s=='W' and n=='w':o=[dr(X(1.9),F0+.02,.95,nostep=True),dr(X(1.9),3.82,.95,2.1,nostep=True),win(X(-.9),1.35,2.85),win(X(4.2),1.35,2.85),win(X(-.6),4.65,6.0),win(X(3.9),4.65,6.0),win(X(1.7),7.75,9.1)]+lows([X(-1.2),X(4.0)])
        elif s=='N':
            if L>5.5:
                if n=='e':o=[win(X(u),z0,z1) for u in (-1.0,.8,2.6) for z0,z1 in ((1.35,2.95),(4.65,6.15))]+[win(X(.8),7.35,8.6,1.0)]+lows([X(-.9)])
                else:o=[win(X(u),z0,z1) for u in (-10.2,-8.4) for z0,z1 in ((1.35,2.95),(4.65,6.15))]+[win(X(-9.3),7.5,8.6,.85),win(X(-6.5),4.65,6.15,.9),win(X(-6.5),1.35,2.95,.9)]+lows([X(-9.9),X(-8.0)])
            elif n=='e' and L>3.5:o=[dr(X(6.4),max(G(X(6.4))+.5,.3),.95,leaf='#6a4a38'),win(X(4.75),1.35,2.95,.95)]+[win(X(u),4.65,6.15,.95) for u in (4.75,6.75)]
            elif n=='e' and L>2:o=[win(L/2,1.35,2.95,1.0),win(L/2,4.65,6.15,1.0)]+lows([L/2])
        elif L>1 and n=='e':o=[win(L/2,4.65,6.15,.6,(0,1))]
        def dress(f,L,o):
            if lod:return
            trimmed(f,L,o,TR,F0-.02 if under else .5)
            hi=max(h for _,h in f.top[0]);a,c=f.ends
            if n in 'ew' and L>1.6:                                       # band between the floors, a shingled gable above the eaves
                zb=3.95 if not under else 4.45
                cut=sorted((q_['x0']-.13,q_['x1']+.13) for q_ in o if q_['z0']<zb+.15 and q_['z1']>zb-.15);x=a+.14
                for q0,q1 in cut+[(c-.14,c-.14)]:
                    if q0-x>.06:bx(f,x,q0,0,.035,zb-.09,zb+.09,TR,'wood','')
                    x=max(x,q1)
            if n in 'ew' and nb is None:
                if s=='N' and L>5.5 and n=='w':spout(f,L-.35,color=TR,z1=6.9);meter(f,X(-7.35),n=2)
                if s=='N' and n=='e' and L<5 and L>3.5:lamp(f,X(6.4)-.85,2.6);condenser(f,X(4.7));spout(f,L-.3,color=TR)
                if s=='N' and n=='e' and L>5.5:hood(f,X(1.7),1.1);spout(f,L-.3,color=TR,z1=6.7)
            if under and L>2:
                d=next((q_ for q_ in o if q_.get('door')),None)
                if d:lamp(f,d['x1']+.42,2.75)
        return dict(color=CO,slot='clapboard',ops=o,base=(.34,'stone',ST),extra=dress)
    B=stand(m,Z,lod,-2.4,look,g=g)
    if lod:
        for u,v in ((-11.0,-6.1),(-4,-6.1),(3.5,-6.1),(10.0,2.8),(12.0,-4.3)):m.box(u-.12,u+.12,v-.12,v+.12,-.4,3.4,'wood',TR,'du')
        flat(m,pz,F0,'wood',FLR);return
    # the porch: floor, posts, beams, rails, steps
    C=list(shp.geometry.polygon.orient(pz.buffer(-.02,join_style=2)).exterior.coords);floor(m,C[:-1],F0,-1.4,FLR,'wood','#8c8779')
    rim=[(-11.02,-6.12),(10.72,-6.06),(12.12,-4.27),(11.53,-2.53),(9.98,-1.74),(9.98,2.9)]
    top=lambda u,v:3.2
    P=[(-11.02,-2.55)]+[(-11.02+ (21.74*k/8),-6.12+.06*k/8) for k in range(9)]+rim[2:5]+[(9.98,.0-.75),(9.98,1.45),(9.98,2.85)]
    posts(m,P,F0,3.18,.085,TR)
    path=[(-11.02,-2.55)]+rim[:1]+rim[1:]
    for a,c in zip(path,path[1:]):
        f=Mesh();L=math.dist(a,c);bx(f,-.08,L+.08,-.08,.08,3.0,3.24,TR,'wood');m.add(f,at=(a[0],a[1],0),yaw=math.atan2(c[1]-a[1],c[0]-a[0]))
    gap=[((-1.0,-6.6),(2.5,-5.5)),((9.5,-.9),(10.5,1.6))]
    for a,c in zip(P,P[1:]):
        mu,mv=(a[0]+c[0])/2,(a[1]+c[1])/2
        if any(q0[0]<mu<q1[0] and q0[1]<mv<q1[1] for q0,q1 in gap):continue
        balustrade(m,a,c,F0,.86,TR,.17)
    for u,v in P:                                                          # small brackets
        for t in (-1,1):
            if abs(v+6.1)<.1 and -11.1<u+t*.4<10.8:m.poly([(u+t*.09,v-.025,3.0),(u+t*.42,v-.025,3.0),(u+t*.09,v-.025,2.62)][::-t],'wood',TR);m.poly([(u+t*.09,v+.025,3.0),(u+t*.42,v+.025,3.0),(u+t*.09,v+.025,2.62)][::t],'wood',TR)
    flight(m,(-.55,-6.34),(2.2,-6.34),F0,min(g(0,-7),g(2,-7)),rail=None)
    flight(m,(10.2,-.6),(10.2,1.3),F0,g(10.4,.5),rail=None)
    # the back porch of two floors on the west side
    x0,x1,y0,y1=-13.4,-11.25,-1.85,3.9
    for z in (F0,3.8):m.box(x0,x1,y0,y1,z-.18,z,'wood','#8a7d69','')
    m.poly([(x0-.25,y0-.25,6.82),(x1,y0-.25,6.95),(x1,y1+.25,6.95),(x0-.25,y1+.25,6.82)],'roof_membrane',TAR);m.poly([(x0-.25,y1+.25,6.64),(x1,y1+.25,6.64),(x1,y0-.25,6.64),(x0-.25,y0-.25,6.64)],'wood',TR)
    m.box(x0-.25,x1,y0-.25,y1+.25,6.64,6.819,'wood',TR,'du')
    for u,v in ((x0+.1,y0+.1),(x0+.1,(y0+y1)/2),(x0+.1,y1-.1)):m.box(u-.07,u+.07,v-.07,v+.07,g(-11.3,v)-1.0,6.64,'wood',TR,'du')
    for z in (F0,3.8):
        balustrade(m,(x0+.1,y1-.1),(x0+.1,y0+.1),z,.95,TR,.17);balustrade(m,(x1-.02,y1-.1),(x0+.1,y1-.1),z,.95,TR,.17)
        if z>3:balustrade(m,(x0+.1,y0+.1),(x1-.02,y0+.1),z,.95,TR,.17)
    flight(m,(-13.0,y0),(-11.6,y0),F0,g(-11.3,y0-1.2),color='#8a7d69',slot='wood',rail=TR)
    m.box(-13.3,-12.1,3.0,3.75,g(-11.3,3.4)-.3,g(-11.3,3.4)+1.05,'wood','#6f6453','d')
    stack(m,3.35,-1.75,7.2,11.45,.62,.62,color='#8a4f3f');vents(m,B,((-6.8,3.0),(5.6,3.9)))
    m.tube((.75,2.35,14.75),(.75,2.35,15.7),.045,.02,8,'metal','#6b6a66')
draw.angle=A
build=turned(draw)
