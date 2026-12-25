"""Queen Anne inn on Northampton Road, Amherst (toa-17021): a tall house with a gable on every side, a long rear wing and a small gabled entry porch.

READ (tourism listing; text only): an 1880 Queen Anne Victorian that takes guests.
MEASURED (2015 public laser scan): main ridge 12.7 m, its northern part 12.1 m, eaves 7.4 m; west gable 10.3 m; east gable 10.0 m, whose sides run
 down to one floor; rear wing ridge 10.75 m with a hipped end and two dormers at 10.1 m; the entry porch 5.0 m and the low porch
 beside it 3.7 to 4.6 m; five chimneys, 10.9 to 12.8 m.
MEASURED (record): the outline of the walls and porches; the ground, which falls 1.4 m to the south-west corner.
SEEN on the picture of the county's visitor page (taken from the north-west, some years old; every feature with its source:
 records/facts/amherst-inn-1880.json): cream boards below and cream shingles above, grey-taupe trim, a band with teeth between the floors and
 another under the eaves; dark red brackets in the gables; stick-work on the north gable; three small panes in the west gable; a broad brick
 chimney outside the west wall with an arched window in it; a small balcony between chimney and west gable; one window and a pair of windows
 on the upper floor of the north side; the gabled entry porch; grey roof.
INFERRED: the front door is under the gabled porch; the same colours, bands and brackets on the sides that no picture shows.
GUESSED: windows and doors of the south and east sides, steps, meters, downspouts, condensers, brick of the foundation. A tall wooden screen on
 the west side in the picture is left out: the aerial of 2025 does not show it. Trees cover part of the south end in the scan.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_downtown_2_common import *
from cloud_route9_2_common import band,free

NAME='cloud_downtown_2_inn';IDS=['toa-17021'];A=34.59
SEAT={'toa-17021':-.22}   # the model keeps the heights of the scan; the game ground here is that much lower
CO='#dad5c8';SH='#d4cec0';TR='#aaa596';DR='#6d2f2c';RF='#6f7174';BR='#7d5548';RED='#7e3128';CHB='#7a4639';FLR='#7e8580'
G0={0:[-.36,-.29],1:[-.29,-.15],2:[-.15,-.16],3:[-.16,.11,.17,.16],4:[.16,.16],5:[.16,.12],6:[.12,.03],7:[.03,.09],8:[.09,-.06],9:[-.06,-.08],
 10:[-.08,-.16],11:[-.16,-.43],12:[-.43,-.35],13:[-.35,-.89],14:[-.89,-.77],15:[-.77,-1.29],16:[-1.29,-.49],17:[-.49,-.36]}
RU=-.55;F0=.58                                   # main ridge; porch floor

def draw(m,b,lod,pieces):
    R=square(uv(b['ring'],A));g=slope(R,G0,-.22)
    H=dict(slot='roof_asphalt',color=RF,trim=TR,thick=.22)
    wb=Body((-6.95,RU,-5.98,7.5),[W_(RU,12.7,.88),S_(-5.61,7.38,.8),N_(5.4,11.4,1.1)],**H)
    eb=Body([(-3.6,-7.95),(5.77,-7.95),(5.77,7.5),(RU,7.5),(RU,1.1),(-3.6,1.1)],[E_(RU,12.7,.88),W_(RU,12.7,1.6),S_(-7.58,7.4,.82),N_(5.4,11.4,1.1)],**H)
    nb_=Body((-6.95,5.77,3.5,9.32),[W_(.3,12.1,.68),E_(.3,11.93,.88)],**H)
    sk=Body((-6.95,5.77,8.8,10.2),[N_(9.86,7.44,.42),W_(-6.56,7.43,.68),E_(5.41,7.43,.88)],**H)
    wi=Body((-5.38,3.36,-13.95,-2.5),[W_(-.9,10.75,.84),E_(-.9,10.75,.87),S_(-13.4,7.45,1.25)],**H)
    wg=Body((-8.42,-1.2,-1.8,6.0),[S_(2.3,10.3,.8),N_(2.3,10.3,.95)],**H)
    eg=Body((2.2,7.62,-5.2,9.15),[S_(3.1,10.0,.88),N_(3.1,10.0,.92)],**H)
    dw=Body((-4.1,-1.3,-9.72,-7.48),[S_(-8.6,10.1,.75),N_(-8.6,10.1,.75)],**{**H,'thick':.16})
    de=Body((-.6,2.5,-8.92,-6.68),[S_(-7.8,10.1,.75),N_(-7.8,10.1,.75)],**{**H,'thick':.16})
    house=Polygon([(-6.48,0),(7.30,0),(7.30,8.9),(5.41,8.9),(5.41,9.86),(-6.48,9.86)])
    ep=Body(box(-2.5,8.5,3.08,12.05).difference(house),[W_(.32,5.0,.55),E_(.32,5.0,.55)],**{**H,'thick':.18})
    ne=Body(box(2.3,8.5,7.6,11.13).difference(house),[N_(10.84,3.72,.42),E_(7.3,3.72,.8)],**{**H,'thick':.16})
    hb=[wb,eb,nb_,wg,wi]
    Z=tile(R,[('dw',(-3.85,-1.5,-9.45,-7.75),0,dict(bodies=[dw,wi])),('de',(-.4,2.25,-8.65,-6.95),0,dict(bodies=[de,wi])),
              ('wing',(-5.05,3.0,-13.7,-5.61),0,dict(bodies=[wi,wb,eb])),('main',(-6.56,5.41,-7.7,9.0),0,dict(bodies=hb)),
              ('wg',(-8.2,-6.56,-1.5,5.7),0,dict(bodies=[wg,wb])),('eg',(5.41,7.4,-4.95,8.9),0,dict(bodies=[eg])),
              ('sk',(-6.56,5.41,9.0,9.86),0,dict(bodies=[sk]))],
           ('porch',0,dict(open=True,bodies=[ep,ne])))
    def brk(f,x,zr,k,D):                                                   # red brackets under the edge of a gable roof
        for d in D:
            for e in (-1,1):kk=k[e>0] if isinstance(k,tuple) else k;bx(f,x+e*d-.09,x+e*d+.09,0,.3,zr-kk*d-.58,zr-kk*d-.32,RED,'wood','b')
    def teeth(f,o,z0,z1,d=.05):                                            # band with a row of teeth below
        for a,c in free(f,o,f.ends[0]+.022,f.ends[1]-.022,z0-.12,z1):
            bx(f,a,c,0,d,z0,z1,TR,'wood','b');n_=int((c-a)/.24)
            for i in range(n_):x=a+(i+.5)*(c-a)/n_;f.poly([(x-.06,-d+.01,z0),(x,-d+.01,z0-.12),(x+.06,-d+.01,z0)],'wood',TR)
    def look(z,nb,L,s,p0,p1):
        n=z['name'];o=[];X=along(s,p0);nn=nb['name'] if nb else None;por=nn=='porch';attic=[]
        G=lambda x:max(g(p0[0]+(p1[0]-p0[0])*t/L,p0[1]+(p1[1]-p0[1])*t/L) for t in (x-.7,x,x+.7))
        win=lambda x,z0,z1,w=.92,bars=(0,1):W(x,w,z0,z1,bars=bars,frame=TR,depth=.09,sill=False,head=None,case=TR)
        dr=lambda x,z0,w=.95,h=2.12,leaf=DR,**k:W(x,w,z0,z0+h,door=True,frame=TR,leaf=leaf,bars=(0,0),depth=.12,head=None,case=TR,**k)
        two=lambda us,lo=True,hi=True:[win(X(u),a,c) for u in us for a,c in ([(1.2,2.95)] if lo else [])+([(4.5,6.15)] if hi else [])]
        if n in('dw','de'):
            if nb is not None and nn in('dw','de'):return None
            if (n=='dw' and s=='W') or (n=='de' and s=='E'):
                rf=(10.75-.84*2.95) if n=='dw' else (10.75-.87*3.15);o=[win(L/2,rf+.28,9.45,.78)]
            return dict(color=SH,slot='wall_shingle',ops=o,extra=None)
        if nn in('dw','de'):return None
        if n=='main' and nn=='sk':
            if L<4:return dict(color=SH,slot='wall_shingle')
            o=[win(X(u),8.45,9.95,.8) for u in (-.55,1.15)]
            def sticks(f,L,o):
                if lod:return
                x0=X(.3);hs=lambda d:12.1-(.68 if d>0 else .88)*abs(d)
                for z0 in (8.2,10.12):
                    w=12.1-z0-.45
                    for p_,q_ in free(f,o,x0-w/.88,x0+w/.68,z0,z0+.13):bx(f,p_,q_,0,.05,z0,z0+.13,TR,'wood','b')
                for d in (-3.2,-2.2,-1.45,0,1.45,2.2,3.2):
                    for a,c in ((8.33,10.12),(10.25,hs(d)-.42)):
                        c=min(c,hs(d)-.42)
                        if c-a>.25:bx(f,x0+d-.05,x0+d+.05,0,.045,a,c,TR,'wood','b')
                brk(f,x0,12.1,(.88,.68),(1.3,2.5,3.7))
            return dict(color='#e6e1d3',slot='wall_shingle',ops=o,extra=sticks)
        if n=='sk' and nn=='main':return None
        if n=='main' and nn=='eg':
            if L>8:o=[win(X(-3.35),5.15,6.6)]
            return dict(color=CO,slot='clapboard',ops=o,extra=lambda f,L,o:None if lod else trimmed(f,L,o,TR,-9,False))
        if nb is not None and not por:return dict(color=CO,slot='clapboard')
        if n=='sk':
            if s=='N':
                if not por:o=two((-4.1,))
                else:
                    if X(.3)>.8 and X(.3)<L-.8:
                        o=[W(X(.3),1.5,F0+.02,F0+2.65,door=True,frame=TR,leaf=DR,bars=(0,0),depth=.12,head=None,case=TR,nostep=True),win(X(-1.35),1.25,2.9,.8),win(X(1.95),1.25,2.9,.8),*[win(X(u),4.75,6.2,.8) for u in (.68,1.76)]]
                    if .6<X(4.1)<L-.6:o+=[win(X(4.1),1.25,2.9),win(X(4.1),4.85,6.35)]
            elif L>.75 and not por:o=[]
        elif n=='main':
            if s=='W':o=[win(X(8.5),4.5,6.15,.72)] if p0[1]>0 else two((-2.5,-4.5))
            elif s=='S':o=two(((p0[0]+p1[0])/2,))
            elif s=='E' and L>1.5:o=[dr(X(-6.2),max(G(X(-6.2))+.18,F0)),win(X(-6.2),4.5,6.15)]
        elif n=='wing':
            if s=='W':
                us=(-7.0,-9.0,-11.0,-12.7);o=two(us,False)+two(us[:1]+us[2:])+[]
                o=two(us,False)+two((-7.0,-11.0,-12.7),True,False)+[dr(X(-9.0),F0)]
            elif s=='S' and L>4:o=two((-3.7,-1.0,1.7),False)+two((-3.7,1.7),True,False)+[dr(X(-1.0),F0,1.5,2.2)]
            elif s=='E':o=two((-12.3,-10.4,-8.6))
        elif n=='wg':
            if s=='W':o=two((4.55,-.35),False)+[win(X(4.55),1.2,2.95),win(X(1.9),1.2,2.95,1.5,(1,1)),W(X(2.3),1.6,7.75,8.55,bars=(2,0),frame=RED,depth=.09,sill=False,head=None,case=TR)];attic=[(X(2.3),10.3,(.95,.8))]
            else:o=two((-7.3,)) if s=='S' else [win(L/2,1.2,2.95,.8),W(L/2,.8,4.18,6.15,door=True,frame=TR,leaf=TR,bars=(0,1),depth=.1,head=None,case=TR,nostep=True)]
        elif n=='eg':
            if s=='E':
                o=[win(X(v),1.2,2.85) for v in (-3.1,-1.1,5.0,7.2)]+[win(X(v),1.2,2.85,.7) for v in (2.2,3.1,4.0)][:3]+[win(X(v),4.5,6.1) for v in (.75,2.35,3.85,5.45)]+[win(X(3.1),7.35,8.65,.95)];attic=[(X(3.1),10.0,.88)]
            elif s=='S':o=[win(L/2,1.0,2.35,.85)]
            elif s=='N' and L>1.2:o=[dr(L/2,F0+.02,.9,nostep=True)]
        o=[x for x in o if .12<x['x0'] and x['x1']<L-.12]
        def dress(f,L,o):
            if lod:return
            a,c=f.ends;mid=s=='W' and (n=='sk' or n=='main' and p0[1]>0)          # one wall cut in two by the roofs: a board only at the corner
            trimmed(f,L,o,TR,.52,not mid)
            if mid and n=='sk':bx(f,a+.002,a+.13,0,.03,.52,7.0,TR,'wood','bdu')
            band(f,o,-2.0,.36,BR,.02,'brick')
            big=n!='eg' and (L>1.0 or mid)
            if big:teeth(f,o,3.72,3.98)
            if n=='eg' and s=='E':teeth(f,o,3.72,3.98)
            if big and min(at(f.top,x) for x in (.05,L/2,L-.05))>7.0:teeth(f,o,6.5,6.86,.04)
            for x,zr,k in attic:brk(f,x,zr,k,(1.0,2.1,3.2))
            if s=='W' and n=='wing':spout(f,.35,color=TR);meter(f,X(-9.95),n=2);lamp(f,X(-9.0)+.78,2.5)
            if s=='E' and n=='wing':spout(f,.4,color=TR);condenser(f,X(-9.5));hood(f,X(-9.5),3.3)
            if s=='S' and n=='wing' and L>4:lamp(f,X(-1.0)+1.05,2.5)
            if s=='E' and n=='eg':condenser(f,X(.45));spout(f,L-.35,z1=3.9,color=TR)
            if s=='E' and n=='main' and L>1.5:lamp(f,X(-6.2)+.75,2.5);spout(f,.3,color=TR)
            if s=='W' and n=='main':spout(f,L-.35,color=TR)
            if n=='sk' and por and .8<X(.3)<L-.8:lamp(f,X(.3)+1.02,2.45)
        return dict(color=SH if n!='eg' else CO,slot='wall_shingle' if n!='eg' else 'clapboard',ops=o,base=(3.74,'clapboard',CO) if n!='eg' else None,extra=dress)
    B=stand(m,Z,lod,-2.1,look,g=g)
    pz=[p for z in Z if z['name']=='porch' for p in parts(z['poly'])]
    if lod:
        for u,v in ((-2.0,11.55),(2.6,11.55),(7.1,10.65),(5.0,10.65)):m.box(u-.12,u+.12,v-.12,v+.12,-.6,3.7,'wood',TR,'du')
        for p in pz:flat(m,p,F0,'wood',FLR)
        return
    for p in pz:floor(m,list(shp.geometry.polygon.orient(p.buffer(-.02,join_style=2)).exterior.coords)[:-1],F0,-1.0,FLR,'wood','#8a867b')
    n1,n2=11.56,10.65
    P=[(-2.0,10.02),(-2.0,n1),(-.75,n1),(1.35,n1),(2.58,n1)];Q=[(4.15,n2),(5.7,n2),(7.12,n2),(7.12,9.05)]
    posts(m,P+Q,F0,3.55,.1,TR)
    for a,c in (((-2.0,9.86),(-2.0,n1)),((-2.0,n1),(2.58,n1)),((2.58,n1),(2.58,n2)),((2.58,n2),(7.12,n2)),((7.12,n2),(7.12,8.9))):
        f=Mesh();L=math.dist(a,c);k=.08 if abs(c[0]-a[0])<.1 else -.08;bx(f,k,L-k,-.08,.08,3.3,3.55,TR,'wood','');m.add(f,at=(a[0],a[1],0),yaw=math.atan2(c[1]-a[1],c[0]-a[0]))
    for a,c in ((P[0],P[1]),(P[1],P[2]),(P[3],P[4]),((2.58,n2),Q[0]),*zip(Q,Q[1:])):balustrade(m,a,c,F0,.86,TR,.16)
    # little gable over the entry
    m.poly([(2.6,11.6,3.5),(-2.0,11.6,3.5),(.32,11.6,4.79)],'wall_shingle',SH)
    for e in (-1,1):m.box(.32+e*1.3-.08,.32+e*1.3+.08,11.6,11.9,3.72,3.94,'wood',RED,'')
    for a,c in zip(P[1:],P[2:]):
        for q0,k in ((a,1),(c,-1)):
            for h in (0,1):T=[(q0[0]+k*d_,n1,z_) for d_,z_ in ((.1,3.3),(.5,3.3),(.28,3.18),(.14,3.0),(.1,2.75))];m.poly(T if h else T[::-1],'wood',TR)
    flight(m,(1.3,11.77),(-.7,11.77),F0,g(.3,12.6),rail=IRON)
    for u,v,zt_,w_,d in ((2.65,1.0,12.95,.62,.95),(1.8,-1.8,12.85,.62,.8),(-4.2,-.1,12.1,.62,.95),(1.8,-10.4,11.1,.6,.75)):stack(m,u,v,height(B,u,v)-.5,zt_,w_,d,color='#8d5546',pots=2)
    # ---- broad chimney outside the west wall, with an arched window in it
    y=6.95;u1=-6.4;Tz=[(-1.4,.78,-7.0),(5.5,.78,-7.0),(6.5,.52,-6.94),(10.75,.52,-6.94),(10.95,.6,-7.0),(11.35,.6,-7.0)]
    for (z0,h0,a0),(z1,h1,a1) in zip(Tz,Tz[1:]):
        p=lambda a,h,z:[(a,y-h,z),(u1 if z<7 else u1+.1,y-h,z),(u1 if z<7 else u1+.1,y+h,z),(a,y+h,z)]
        A0,A1=p(a0,h0,z0),p(a1,h1,z1)
        for i in range(4):
            if z1<7 and i==1:continue
            m.poly([A0[i],A0[(i+1)%4],A1[(i+1)%4],A1[i]],'brick',CHB)
    m.poly(p(-7.0,.6,11.35),'concrete',STONE2)
    ar=[(y+.42*math.cos(t*math.pi/8),2.45+.42*math.sin(t*math.pi/8)) for t in range(9)]
    for g_,x_,c_,sl in ((1.22,-7.02,shade(CHB,.8),'brick'),(1.0,-7.035,TR,'wood'),(.84,-7.05,'#33434a','glass')):
        m.poly([(x_,y+.42*g_,1.7-.75*g_)]+[(x_,y+(a-y)*g_,2.45+(b_-2.45)*g_) for a,b_ in ar]+[(x_,y-.42*g_,1.7-.75*g_)],sl,c_)
    # ---- balcony between chimney and gable
    m.box(-8.15,-6.5,5.7,6.15,3.98,4.12,'wood',TR,'f' if 0 else '')
    balustrade(m,(-8.1,6.1),(-7.05,6.1),4.12,.75,TR,.14);balustrade(m,(-8.1,6.1),(-8.1,5.75),4.12,.75,TR,.14)
    for u in (-8.0,-7.2):m.poly([(u,5.72,3.3),(u,6.1,3.98),(u,5.72,3.98)],'wood',TR);m.poly([(u,5.72,3.98),(u,6.1,3.98),(u,5.72,3.3)],'wood',TR)
    vents(m,B,((-3.0,3.6),(3.6,6.4),(-2.6,-11.0)))
draw.angle=A
build=turned(draw)
