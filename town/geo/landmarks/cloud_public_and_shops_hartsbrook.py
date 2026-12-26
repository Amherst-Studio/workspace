"""The Hartsbrook School, Bay Road, Hadley: the long lower-school house beside the car park (ma-112211_898131).

FOUND: the school's own map calls the long building beside the car park "Elementary School, Hartsbrook Hall" (hartsbrook.org, dismissal map);
 the campus architects are Charles Rose Architects, the builder's page shows three photographs of this building (integbuild.com,
 institutional design-build) and two of the school's aerials show it from the west, south and east (hartsbrook.org).
MEASURED (2015 public laser scan, frame turned 17 degrees): one tilted white roof that falls .31 per metre to the east over the whole upper
 mass, folded into flat facets on the west half (ridge heights 7.8 to 10.4 m); the second-floor wing on the west under a flat roof at 7.0 m with a
 bent west wall; the broad low roof at 4.15 m all round; the south porch roof that rises towards its south-west tip (6 m); the one-storey room at
 the north end.
SEEN: sage horizontal siding, pale frames with uneven mullions, the ribbon of windows upstairs on the west with its angled ends, glass entrance
 wall and doors, round porch posts, red paving, wooden benches, the upper windows and classroom doors on the east, grilles, downpipes, the sign.
INFERRED: floor heights, the exact places and widths of the openings (taken from photographs in perspective).
MADE UP: the windows of the north end room, lamps, meters, the lettering on the sign, soffit colour.
SEAT: 0; the ground file lies within .31 m of the floor. 2015 and 2024 scans both give match .96.
"""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_hadley_center_common import *
from cloud_route9_2_common import shop,door,band,free
from letters import sign as letters
import shapely as SH
from shapely.geometry import Polygon
from shapely.ops import split as cut_,unary_union
from shapely.geometry import LineString

NAME='cloud_public_and_shops_hartsbrook';IDS=['ma-112211_898131'];A=17.0;SEAT={'ma-112211_898131':0.}
SID='#b4c0ae';TR='#d1dacd';FR='#dcded8';EDGE='#e4e6e2';RF='#d6dadb';DECK='#c9cdce';SOF='#e6e2d0';BASE_='#8d8a80'
POST='#dddfdc';BRICK='#8e5347';WOOD='#8a5a34';SIGN='#24524f';GRILL='#7f9380'
GL=('#2a363c','#38474d','#2f3b40','#222d33','#46545a')

HIGH=[(-1.7,-22.4),(1.2,-23.4),(8.6,-22.3),(8.6,25.6),(-1.7,25.6)]
MID=[(-1.7,-20.3),(-5.2,-19.6),(-6.5,-15.0),(-8.0,-3.0),(-7.4,14.5),(-6.9,18.0),(-4.6,21.6),(-4.5,24.8),(-1.7,24.8)]
NORTH=[(-1.0,25.6),(7.8,25.6),(7.3,32.2),(-.9,33.5)]
PORCH=[(-8.3,-31.0),(8.1,-32.7),(8.1,-22.0),(10.1,-20.8),(10.8,-5.0),(10.7,4.0),(9.9,20.0),(9.6,26.2),(-7.3,27.4),(-7.9,22.0),
       (-8.25,18.0),(-8.8,12.0),(-9.5,5.0),(-10.0,-1.0),(-10.1,-3.0),(-9.3,-12.0),(-8.6,-15.0),(-8.4,-21.5)]
PT=4.14;TH=.36
Q=(-.167,-.235,-2.49)                                    # the porch roof that lifts towards the south-west
def pz(u,v):return max(PT,Q[0]*u+Q[1]*v+Q[2])

def ground_(id_,ring):
    p=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'scan','ground-public-and-shops.txt');s=open(p).read().split(f'## {id_}\n')[1].split('## ')[0]
    up=float(s.split('raised ')[1].split()[0])
    return slope(ring,{int(l.split()[1]):(lambda h:h if len(h)>1 else h*2)([float(x)+up for x in l.split(': ')[1].split()]) for l in s.splitlines() if l.startswith('edge ')})

def porch(m,lod):
    """The low roof round the house: top, soffit and fascia, cut along the fold of the lifted corner."""
    house=unary_union([Polygon(HIGH),Polygon(MID),Polygon(NORTH)])
    P=Polygon(PORCH).difference(house.buffer(.004,join_style=2))
    u0,u1=-14.,14.;f=lambda u:(PT-Q[2]-Q[0]*u)/Q[1]
    fold=LineString([(u0,f(u0)),(u1,f(u1))])
    for g in parts(P):
        for h in cut_(g,fold).geoms:
            for t in SH.constrained_delaunay_triangles(h.simplify(.004)).geoms:
                if t.area<1e-4:continue
                C=list(SH.geometry.polygon.orient(t).exterior.coords)[:-1]
                m.poly([(u,v,pz(u,v)) for u,v in C],'roof_membrane',DECK)
                if not lod:m.poly([(u,v,pz(u,v)-TH) for u,v in C[::-1]],'paint',SOF)
        g=SH.geometry.polygon.orient(g);edge=Polygon(PORCH).exterior
        for r in (g.exterior,*g.interiors):
            C=list(r.coords)
            for a,b in zip(C,C[1:]):
                if edge.distance(SH.geometry.Point((a[0]+b[0])/2,(a[1]+b[1])/2))>.02 or math.dist(a,b)<.03:continue
                k=fold.intersection(LineString([a,b]));S_=[a,b] if k.is_empty or k.geom_type!='Point' else [a,(k.x,k.y),b]
                for c,d in zip(S_,S_[1:]):
                    L=math.dist(c,d)
                    if L<.03:continue
                    nx,ny=(d[1]-c[1])/L,-(d[0]-c[0])/L
                    m.poly([(*c,pz(*c)-TH),(*d,pz(*d)-TH),(*d,pz(*d)),(*c,pz(*c))],'wood',SID)
                    if lod:continue
                    for z0,z1,e,col,sl in ((-.075,.025,.035,EDGE,'metal'),(-TH-.012,-TH+.05,.018,TR,'wood')):     # drip edge and lower bead
                        o=lambda p,z:(p[0]+nx*e,p[1]+ny*e,pz(*p)+z)
                        m.poly([o(c,z0),o(d,z0),o(d,z1),o(c,z1)],sl,col)
                        m.poly([o(c,z1),o(d,z1),(*d,pz(*d)+z1),(*c,pz(*c)+z1)],sl,col)
                        m.poly([(*c,pz(*c)+z0),(*d,pz(*d)+z0),o(d,z0),o(c,z0)],sl,col)

def panes(f,o,V,H=()):
    """Uneven mullions in an opening made with bars (0,0). V: fractions of the width; H: (column, fraction of the height)."""
    x0,x1,z0,z1=o['x0'],o['x1'],o['z0'],o['z1'];d=-o['depth']+.045;X=[0,*V,1]
    for t in V:x=x0+(x1-x0)*t;bx(f,x-.03,x+.03,d-.04,d,z0+.05,z1-.05,FR,'wood','bdu')
    for i,t in H:
        a,b=x0+(x1-x0)*X[i],x0+(x1-x0)*X[i+1];z=z0+(z1-z0)*t
        bx(f,a+(.031 if i else .09),b-(.031 if i<len(V) else .09),d-.035,d-.005,z-.026,z+.026,FR,'wood','blr')

def draw(m,b,lod,pieces):
    R=uv(b['ring'],A);g=ground_(IDS[0],R)
    H=dict(slot='roof_seam',color=RF,trim=TR,thick=.24)
    over=lambda P,d=.22:Polygon(P).buffer(d,join_style=2)
    E=(-.31,0,10.06)
    hb=lambda v0,v1,planes:Body(over(HIGH).intersection(Polygon([(-5,v0),(12,v0),(12,v1),(-5,v1)])),planes,**H)
    nA=hb(-2.0,26.0,[(0,.036,8.86),E,(.14,-.2,12.81)])
    nB=hb(-16.0,-1.0,[(-.11,.033,9.424),E,(0,-.25,8.57)])
    nC=hb(-24.0,-14.0,[E,(0,-.2,5.9)])
    bod=[nA,nB,nC]
    wing=Body(Polygon(MID).buffer(.3,join_style=2).intersection(Polygon([(-12,-25),(-1.7,-25),(-1.7,30),(-12,30)])),[(.02,0,7.04)],**H)
    low=Body(over(NORTH,.3).intersection(Polygon([(-5,25.6),(12,25.6),(12,36),(-5,36)])),[(0,0,4.15)],'roof_membrane',DECK,trim=TR,thick=.3)
    ZZ=tile(unary_union([Polygon(HIGH),Polygon(MID),Polygon(NORTH)]).buffer(.001,join_style=2).simplify(.005).exterior.coords[:-1],
            [('high',HIGH,0,dict(bodies=bod)),('wing',MID,0,dict(bodies=[wing])),('north',NORTH,0,dict(bodies=[low]))],('rest',0,dict(open=True,bodies=[low])))

    def look(z,nb,L,s,p0,p1):
        n=z['name'];o=[];deco=[]
        du,dv=p1[0]-p0[0],p1[1]-p0[1];mu,mv=(p0[0]+p1[0])/2,(p0[1]+p1[1])/2
        def Xv(v):return (v-p0[1])/dv*L
        def Xu(u):return (u-p0[0])/du*L
        def win(x,w,z0,z1,V=(),Hh=(),k=0,**kw):
            w_=shop(x,w,z0,z1,0,0,FR,glass=GL[k%5],depth=.13,**kw);o.append(w_);deco.append((w_,V,Hh))
        def dr(x,w=1.0,z1=3.05,k=0,leaf='#c6c9c4'):o.append(dict(door(x,.1,w,z1-.1,leaf,FR,True,nostep=True),glass=GL[k%5]))
        def grp(x,w,z0,z1,kind,k=0):                                   # the four mullion patterns seen on the building
            V,Hh=[((.17,.62,.81),((0,.62),(2,.36))),((.3,.55,.78),((0,.4),(1,.4),(3,.6))),((.22,.48,.74),((1,.34),(3,.34),(0,.7))),((.4,.6,.8),((0,.36),(2,.64),(3,.36)))][kind%4]
            win(x,w,z0,z1,V,Hh,k)
        wing_w=n=='wing' and du*dv!=0 or n=='wing' and abs(dv)>abs(du) and mu<-4
        if n=='wing' and abs(dv)>abs(du) and mu<-4:
            if -13<mv<-5:                                                # south run of the ribbon
                a,bb=Xv(-3.35),Xv(-14.65);k=4;w=(bb-a)/k
                for i in range(k):grp(a+w*(i+.5),w-.1,4.75,6.45,(1,2,0,3)[i],i)
                for i,v in enumerate((-5.2,-8.6,-12.4)):grp(Xv(v),2.9,.75,3.45,i+1,i+2)
            elif -5<mv<12:                                               # north run
                a,bb=Xv(3.2),Xv(-2.7);w=(bb-a)/2
                for i in range(2):grp(a+w*(i+.5),w-.1,4.75,6.45,(2,0)[i],i+1)
                grp(Xv(.3),3.6,.75,3.45,3,1);grp(Xv(6.2),2.2,.75,3.45,0,3)
                win(Xv(11.0),2.2,4.75,6.45,(.3,.65),((0,.4),(2,.6)),2)    # the single window upstairs, north of the ribbon
                dr(Xv(11.0),1.9,3.05,1)                                   # second entrance with narrow lights beside it
                for t in (-1.45,1.45):win(Xv(11.0+t),.6,.45,3.05,(),(),3)
            elif -19<mv<-15:                                             # angled south end: glass upstairs and down
                grp(L/2,L-.9,4.75,6.45,1,2)
                dr(L*.62,1.9,3.45,1);win(L*.2,L*.32,.45,3.45,(.5,),((0,.72),(1,.72)),0)
            elif mv>17:                                                  # angled north end
                if L>3:grp(L/2,L-1.1,4.6,6.2,2,4);grp(L/2,L-1.4,.9,3.1,1,2)
            elif 14<mv<18:pass
        elif n=='wing' and mv<-19:                                      # south face beside the entrance
            if L>2.4:win(L/2,L-.8,.45,3.45,(.33,.66),((0,.72),(1,.72),(2,.72)),1);win(L/2,L-1.2,4.75,6.45,(.5,),((0,.4),),3)
        elif n=='wing' and mv>24:
            if L>2:win(L/2,1.2,1.2,2.6,(.5,),(),2)
        elif n=='high' and s=='E' and mu>7:                             # classroom side
            win(Xv(-19.3),3.3,4.75,6.75,(.17,.62,.81),((0,.62),(2,.36),(2,.66)),0)
            win(Xv(-14.5),.75,4.75,6.75,(),(),2)
            for i,(v,w) in enumerate(((-9.6,2.9),(-2.4,2.6),(4.8,2.3),(12.0,2.3),(19.2,2.3))):grp(Xv(v),w,4.85,6.6,i+1,i)
            for i,(v,w) in enumerate(((-19.4,3.2),(-9.4,2.6),(12.2,2.3),(19.0,2.0))):grp(Xv(v),w,.9,3.35,i,i+1)
            win(Xv(1.4),5.4,.9,3.35,(.12,.3,.44,.58,.7,.86),((0,.66),(2,.3),(4,.3),(6,.66)),2)
            for i,v in enumerate((-16.8,-13.6,-7.3,-2.3,7.4,9.9,16.9,23.0)):dr(Xv(v),.9,3.05,i)
        elif n=='high' and s=='E' and mv<-19:                           # ground corner seen under the porch roof
            pass
        elif n=='high' and s=='W' and mv<-19.5:
            if L>1.6:dr(L/2,1.0,2.35,3)
        elif n=='north':
            if s=='N':
                win(Xu(5.2),1.8,1.0,2.6,(.5,),((0,.4),),1);win(Xu(2.4),1.8,1.0,2.6,(.5,),((1,.4),),3);dr(Xu(.2),.95,2.3,0,'#9fb29c')
            elif s=='E':win(Xv(28.8),1.8,1.0,2.6,(.35,),((0,.4),),2)
            elif s=='W' and L>3:win(Xv(30.0),1.5,1.0,2.6,(.5,),(),4)
        o=[w for w in o if w['x0']>.14 and w['x1']<L-.14]
        def dress(f,L,ops):
            if lod or L<.5:return
            have=[id(w) for w in ops];foot=at(f.low,L/2)<.2
            for w,V,Hh in deco:
                if any(w is x or (w['x0']==x['x0'] and w['z0']==x['z0']) for x in ops):
                    panes(f,w,V,Hh);casing(f,w,FR,.06,.028)
            for w in ops:
                if w.get('door'):
                    c=(w['x0']+w['x1'])/2;bx(f,c-.01,c+.01,-.17,-.12,w['z0'],w['z0']+2.2,FR,'metal','b')
                    bx(f,c+.1,c+.14,-.17,-.1,w['z0']+.95,w['z0']+1.25,'#9a9d9c','metal','b')
            corner_(f,L,ops,foot)
            if foot:
                band(f,ops,-.3,.14,BASE_,.02,'concrete')
                for x0,x1 in free(f,ops,f.ends[0]+.3,f.ends[1]-.3,.14,.7,.16):      # soft dirt along the foot
                    if x1-x0>.6:q(f,x0,x1,.14,.3,.008,shade(SID,.9),'clapboard')
            if n=='high' and s=='E' and mu>7:
                for v in (-19.4,-9.4,-5.6,1.4,3.6,12.2,19.0):grille(f,Xv(v),.45,.9,.28,GRILL)
                for v in (-15.4,-5.9,8.6,21.6):spout(f,Xv(v),3.72,'#bcc6b8',.2)
                for v in (-19.6,-9.6,-.6,6.6,13.2,19.6):bench(f,Xv(v),2.2 if v<15 else 1.5,L)
                for v in (-12.0,5.6,21.0):lamp(f,Xv(v),2.55)
            if n=='wing' and abs(dv)>abs(du) and mu<-4:
                if -13<mv<-5:
                    for v in (-6.9,-10.5):bench(f,Xv(v),2.0,L)
                if -5<mv<12:
                    spout(f,Xv(8.6),3.72,'#bcc6b8',.2)
                    splitunit(f,Xv(6.9),5.0)
                    bench(f,Xv(.3),3.0,L)
                    for v in (-.8,1.4):grille(f,Xv(v),.45,.8,.25,GRILL)
            if n=='wing' and mv>24 and L>2:meter(f,L-.5,n=1)
            if n=='high' and s=='S' and L>5:
                splitunit(f,L*.36,4.75)                                  # on the gable above the porch roof
                for k in (0,1):bench(f,L*(.3+.42*k),2.2,L)
            if n=='high' and s=='W' and nb is not None and nb['name']=='wing' and L>20:
                for v in (3.0,-12.0):hood_(f,f.ends[0]+abs(v-p0[1]),7.55)
            if n=='north' and s=='N':lamp(f,Xu(.2)+.85,2.3);streaks(f,Xu(5.2)-.7,Xu(5.2)+.7,.98,SID,'clapboard',9,2)
        return dict(color=SID,slot='clapboard',ops=o,base=None,extra=dress)

    def corner_(f,L,ops,foot):
        a,e=f.ends;w=.11
        for x0,x1,fr_,same,right in ((a+.002,a+w,a<.05,f.seam[0],True),(e-w,e-.002,L-e<.05,f.seam[1],False)):
            if not fr_ or same or L<1.2:continue
            z0=max(.0,max(at(f.low,x0),at(f.low,x1,False)))+.01;z1=min(at(f.top,x0),at(f.top,x1,False))-.04
            if z1-z0>.6 and not any(o['x0']<x1+.02 and o['x1']>x0-.02 for o in ops):bx(f,x0,x1,0,.028,z0,z1,TR,'wood','bdu')

    B=stand(m,ZZ,lod,-1.0,look,cope=TR,g=g)
    porch(m,lod)
    # ---- porch posts
    for u,v,r in ((-7.7,-30.4,.085),(-.6,-31.2,.095),(7.3,-31.9,.085),(-7.9,-22.6,.08),(1.0,-27.0,.085)):
        z=min(g(u,v),0.);top=pz(u,v)-TH+.02
        m.tube((u,v,z-.3),(u,v,top),r,r,8 if not lod else 5,'paint',POST,caps=False)
        if not lod:m.tube((u,v,z-.2),(u,v,z+.1),r*1.9,r*1.9,8,'concrete','#9b988e')
    # ---- the freestanding school sign by the porch
    su,sv=-9.6,-27.2;z=min(g(su,sv),0.)
    for dv in (-.72,.72):m.box(su-.05,su+.05,sv+dv-.05,sv+dv+.05,z-.4,z+1.95,'paint','#1d403e','d')
    m.box(su-.035,su+.035,sv-.67,sv+.67,z+.8,z+1.85,'paint',SIGN,'')
    if not lod:
        m.box(su-.045,su+.045,sv-.55,sv+.55,z+1.86,z+1.93,'paint',SIGN,'')
        for sg in (-1,1):
            x=su+sg*.036;yaw=sg*math.pi/2
            letters(m,'THE HARTSBROOK',x,sv,z+1.63,.105,yaw,.008,'paint','#eef0ea','sans',lod)
            letters(m,'SCHOOL',x,sv,z+1.47,.105,yaw,.008,'paint','#eef0ea','sans',lod)
            for k,w in enumerate((.95,.7,.85,.6)):
                zz=z+1.3-.12*k;m.box(min(x,x+sg*.004),max(x,x+sg*.004),sv-.5,sv-.5+w,zz,zz+.035,'paint','#b9ccc4','')
    # ---- red brick paving under the porch and along both long sides
    pave=Polygon(PORCH).difference(unary_union([Polygon(HIGH),Polygon(MID),Polygon(NORTH)]).buffer(.012,join_style=2)).difference(Polygon([(-20,23),(20,23),(20,40),(-20,40)]))
    def slab(poly,z,color,slot):
        for h in parts(poly):
            for t in SH.constrained_delaunay_triangles(h.simplify(.02)).geoms:
                if t.area<1e-3:continue
                C=list(SH.geometry.polygon.orient(t).exterior.coords)[:-1]
                m.poly([(u,v,g(u,v)*0+max(g(u,v),-.3)+z) for u,v in C],slot,color)
            h=SH.geometry.polygon.orient(h)
            C=list(h.segmentize(3.0).exterior.coords)
            if lod:continue
            for a,c in zip(C,C[1:]):
                za,zc=max(g(*a),-.3)+z,max(g(*c),-.3)+z
                m.poly([(*a,za-.45),(*c,zc-.45),(*c,zc),(*a,za)],slot,shade(color,.85))
    if not lod:
        slab(pave.segmentize(2.5),.05,BRICK,'brick')
    # ---- step at the north door (the ground is .2 m under the floor there)
    m.box(-.45,.85,33.3,34.35,-.7,-.04,'concrete','#a5a197','d')
    # ---- on the roofs: the flue box on the north room, a few small vents
    m.box(.3,1.2,30.2,31.1,4.0,5.35,'metal_panel','#c9ccc9','d')
    if not lod:
        m.box(.22,1.28,30.12,31.18,5.36,5.46,'metal','#aeb2b0','')
        m.box(.5,1.0,30.4,30.9,5.46,5.62,'metal','#8d9192','d')
        vents(m,B,[(4.0,12.0),(4.6,-6.0),(3.2,19.0)],.34,.07,'#c2c5c4')
        for u,v in ((-4.0,-8.0),(-3.6,13.0)):
            zr=7.04+.02*u;m.box(u-.3,u+.3,v-.4,v+.4,zr-.05,zr+.28,'metal_panel','#c4c7c6','d')
        # standing seams of the metal roof
        for k in range(32):
            v=-21.0+k*1.45
            pts=[(u,v,max((bb.z(u,v) for bb in B if bb in bod and bb.poly.contains(SH.geometry.Point(u,v))),default=None)) for u in [-1.8+i*.42 for i in range(26)]]
            for a,c in zip(pts,pts[1:]):
                if a[2] is None or c[2] is None:continue
                m.poly([(a[0],v-.022,a[2]+.016),(c[0],v-.022,c[2]+.016),(c[0],v+.022,c[2]+.016),(a[0],v+.022,a[2]+.016)],'metal','#c3c8ca')

def bench(f,x,w,L):
    """Thick plank seat on two blocks against the wall."""
    x0,x1=max(x-w/2,.15),min(x+w/2,L-.15)
    if x1-x0<.8:return
    z=f.g((x0+x1)/2,.4)
    bx(f,x0,x1,.06,.5,z+.34,z+.47,WOOD,'wood','')
    for a in (x0+.2,x1-.36):bx(f,a,a+.16,.1,.44,z-.2,z+.34,shade(WOOD,.7),'wood','du')

def grille(f,x,z,w,h,color):
    bx(f,x-w/2,x+w/2,0,.035,z,z+h,color,'metal','b')
    for k in range(1,4):q(f,x-w/2+.04,x+w/2-.04,z+h*k/4-.012,z+h*k/4+.012,.048,shade(color,.7),'metal')

def lamp(f,x,z):
    bx(f,x-.07,x+.07,0,.1,z-.14,z+.12,'#5c6160','metal','b');bx(f,x-.05,x+.05,.02,.09,z-.19,z-.142,'#e9dfbb','glass','u')

def hood_(f,x,z):
    bx(f,x-.22,x+.22,0,.2,z,z+.3,'#b9bdbb','metal','b')

def splitunit(f,x,z):
    """Outdoor unit of a heat pump on two brackets, with its line cover."""
    bx(f,x-.42,x+.42,.04,.38,z,z+.62,'#d4d5cf','metal_panel','');f.tube((x-.12,-.385,z+.31),(x-.12,-.4,z+.31),.22,n=10,slot='metal',color='#6a6f70')
    for a in (x-.3,x+.26):bx(f,a,a+.04,0,.36,z-.05,z-.002,'#777b7a','metal','b')
    bx(f,x+.44,x+.5,0,.06,z-.6,z+.45,'#d4d5cf','metal','b')

draw.angle=A
build=turned(draw)
