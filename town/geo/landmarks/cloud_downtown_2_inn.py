"""Queen Anne inn on Northampton Road, Amherst (toa-17021): a tall house with a gable on every side, a long rear wing and a small gabled entry porch.

READ (tourism listing; text only): an 1880 Queen Anne Victorian that takes guests.
MEASURED (2015 public laser scan): main ridge 12.7 m, its northern part 12.1 m, eaves 7.4 m; west gable 10.3 m; east gable 10.0 m, whose sides run
 down to one floor; rear wing ridge 10.75 m with a hipped end and two dormers at 10.1 m; the entry porch 5.0 m and the low porch
 beside it 3.7 to 4.6 m; five chimneys, 10.9 to 12.8 m.
MEASURED (record): the outline of the walls and porches; the ground, which falls 1.4 m to the south-west corner.
INFERRED: the front door is under the gabled porch, on the road side; two full floors under the eaves.
INVENTED: colours, siding and shingles, every window and door, porch posts and rails, steps, gable trim, cellar windows, meters, downspouts,
 condensers. Trees cover part of the south end in the scan.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cloud_downtown_2_common import *

NAME='cloud_downtown_2_inn';IDS=['toa-17021'];A=34.59
SEAT={'toa-17021':-.22}   # the model keeps the heights of the scan; the game ground here is that much lower
CO='#93a39a';SH='#b3a78c';TR='#ebe6d8';DR='#6d2f2c';RF='#54524f';BR='#87594b';FLR='#7e8580'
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
    def look(z,nb,L,s,p0,p1):
        n=z['name'];o=[];X=along(s,p0);nn=nb['name'] if nb else None;por=nn=='porch';attic=[]
        G=lambda x:max(g(p0[0]+(p1[0]-p0[0])*t/L,p0[1]+(p1[1]-p0[1])*t/L) for t in (x-.7,x,x+.7))
        win=lambda x,z0,z1,w=.92,bars=(1,1):W(x,w,z0,z1,bars=bars,frame=TR,depth=.09,sill=False,head=None,case=TR)
        dr=lambda x,z0,w=.95,h=2.12,leaf=DR,**k:W(x,w,z0,z0+h,door=True,frame=TR,leaf=leaf,bars=(0,0),depth=.12,head=None,case=TR,**k)
        two=lambda us,lo=True,hi=True:[win(X(u),a,c) for u in us for a,c in ([(1.2,2.95)] if lo else [])+([(4.5,6.15)] if hi else [])]
        low=lambda us:[W(X(u),.8,G(X(u))+.28,min(G(X(u))+.72,.2),bars=(1,0),frame=TR,depth=.08,sill=False,head=None) for u in us if G(X(u))<-.4]
        if n in('dw','de'):
            if nb is not None and nn in('dw','de'):return None
            if (n=='dw' and s=='W') or (n=='de' and s=='E'):
                rf=(10.75-.84*2.95) if n=='dw' else (10.75-.87*3.15);o=[win(L/2,rf+.28,9.45,.78)]
            return dict(color=SH,slot='wall_shingle',ops=o,extra=None)
        if nn in('dw','de'):return None
        if n=='main' and nn=='sk':
            if L<4:return dict(color=SH,slot='wall_shingle')
            o=[win(X(u),8.55,10.1,.86) for u in (-.95,.3,1.55)];attic=[(X(.3),12.1,.8)]
            return dict(color=SH,slot='wall_shingle',ops=o,extra=lambda f,L,o:None if lod else trimmed(f,L,o,TR,-9,False))
        if n=='sk' and nn=='main':return None
        if n=='main' and nn=='eg':
            if L>8:o=[win(X(-3.35),5.15,6.6)]
            return dict(color=CO,slot='clapboard',ops=o,extra=lambda f,L,o:None if lod else trimmed(f,L,o,TR,-9,False))
        if nb is not None and not por:return dict(color=CO,slot='clapboard')
        if n=='sk':
            if s=='N':
                if not por:o=two((-5.35,-3.35))
                else:
                    if X(.3)>.8 and X(.3)<L-.8:
                        o=[W(X(.3),1.5,F0+.02,F0+2.65,door=True,frame=TR,leaf=DR,bars=(0,0),depth=.12,head=None,case=TR,nostep=True),win(X(-1.35),1.25,2.9,.8),win(X(1.95),1.25,2.9,.8),win(X(.3),5.4,6.55,1.1)]
                    if .6<X(4.1)<L-.6:o+=[win(X(4.1),1.25,2.9),win(X(4.1),4.85,6.35)]
            elif L>.75 and not por:o=[]
        elif n=='main':
            if s=='W':o=two((7.0,) if p0[1]>0 else (-2.5,-4.5))+low((-4.5,))
            elif s=='S':o=two(((p0[0]+p1[0])/2,))+(low((-5.8,)) if p0[0]<0 else [])
            elif s=='E' and L>1.5:o=[dr(X(-6.2),max(G(X(-6.2))+.18,F0)),win(X(-6.2),4.5,6.15)]
        elif n=='wing':
            if s=='W':
                us=(-7.0,-9.0,-11.0,-12.7);o=two(us,False)+two(us[:1]+us[2:])+[]
                o=two(us,False)+two((-7.0,-11.0,-12.7),True,False)+[dr(X(-9.0),F0)]+low((-7.0,-11.0,-12.7))
            elif s=='S' and L>4:o=two((-3.7,-1.0,1.7),False)+two((-3.7,1.7),True,False)+[dr(X(-1.0),F0,1.5,2.2)]+low((-3.7,1.7))
            elif s=='E':o=two((-12.3,-10.4,-8.6))+low((-12.3,-10.4))
        elif n=='wg':
            if s=='W':o=two((4.35,2.1,-.15))+[win(X(2.3),7.55,8.9,.95)];attic=[(X(2.3),10.3,.85)]
            else:o=two((-7.3,)) if s=='N' else [win(L/2,1.2,2.95,.8),win(L/2,4.5,6.1,.8)]
        elif n=='eg':
            if s=='E':
                o=[win(X(v),1.2,2.85) for v in (-3.1,-1.1,5.0,7.2)]+[win(X(v),1.2,2.85,.7) for v in (2.2,3.1,4.0)][:3]+[win(X(v),4.5,6.1) for v in (.75,2.35,3.85,5.45)]+[win(X(3.1),7.35,8.65,.95)]+low((-3.1,-1.1));attic=[(X(3.1),10.0,.88)]
            elif s=='S':o=[win(L/2,1.0,2.35,.85)]
            elif s=='N' and L>1.2:o=[dr(L/2,F0+.02,.9,nostep=True)]
        o=[x for x in o if .12<x['x0'] and x['x1']<L-.12]
        def dress(f,L,o):
            if lod:return
            trimmed(f,L,o,TR,.52);a,c=f.ends
            if L>1.3 and n!='eg':bx(f,a,c,0,.05,3.72,3.9,TR,'wood','b')
            if n=='eg' and s=='E':bx(f,X(-2.3),X(8.0),0,.05,3.72,3.9,TR,'wood','b')
            for x,zr,k in attic:                                            # collar and king post in the gables
                h=1.05;w=h/k-.3;bx(f,x-w,x+w,.02,.14,zr-h-.34,zr-h-.2,TR,'wood','');bx(f,x-.06,x+.06,.03,.13,zr-h-.2,zr-.28,TR,'wood','')
            if s=='W' and n=='wing':spout(f,.35,color=TR);meter(f,X(-9.95),n=2);lamp(f,X(-9.0)+.78,2.5)
            if s=='E' and n=='wing':spout(f,.4,color=TR);condenser(f,X(-9.5));hood(f,X(-9.5),3.3)
            if s=='S' and n=='wing' and L>4:lamp(f,X(-1.0)+1.05,2.5)
            if s=='E' and n=='eg':condenser(f,X(.45));spout(f,L-.35,z1=3.9,color=TR)
            if s=='E' and n=='main' and L>1.5:lamp(f,X(-6.2)+.75,2.5);spout(f,.3,color=TR)
            if s=='W' and n=='main':spout(f,L-.35,color=TR)
            if n=='sk' and por and .8<X(.3)<L-.8:lamp(f,X(.3)+1.02,2.45)
        return dict(color=CO,slot='clapboard',ops=o,base=(.42,'brick',BR),extra=dress)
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
    for r_,y,c in ((.34,.04,TR),(.23,.065,shade(SH,.55))):m.poly([(.32-r_*math.cos(k*math.pi/8),11.6+y,4.12+r_*math.sin(k*math.pi/8)) for k in range(16)],'wood',c)
    for a,c in zip(P[1:],P[2:]):
        for q0,k in ((a,1),(c,-1)):
            for h in (0,1):T=[(q0[0]+k*d_,n1,z_) for d_,z_ in ((.1,3.3),(.5,3.3),(.28,3.18),(.14,3.0),(.1,2.75))];m.poly(T if h else T[::-1],'wood',TR)
    flight(m,(1.3,11.77),(-.7,11.77),F0,g(.3,12.6),rail=IRON)
    for u,v,zt_,w_,d in ((2.65,1.0,12.95,.62,.95),(1.8,-1.8,12.85,.62,.8),(-4.2,-.1,12.1,.62,.95),(-5.85,6.8,11.35,.6,.9),(1.8,-10.4,11.1,.6,.75)):stack(m,u,v,height(B,u,v)-.5,zt_,w_,d,color='#8d5546',pots=2)
    vents(m,B,((-3.0,3.6),(3.6,6.4),(-2.6,-11.0)))
draw.angle=A
build=turned(draw)
