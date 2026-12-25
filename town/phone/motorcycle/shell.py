"""Wheels, tank, seat, mudguards, rear lights of the motorcycle (Triumph Bonneville T100, 865 cc, 2012 colours).
Shapes from published sizes and measured proportions. x right, y forward, z up, metres, origin on the ground midway between the axles."""
import numpy as np, sys, os, json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from meshlib import *
import textures as TX
from scipy.interpolate import PchipInterpolator as Pc
WB=1.493;YF,YR=WB/2,-WB/2;RF,RR=.331,.320
RAKE=np.radians(28);SAX=V3(0,-np.sin(RAKE),np.cos(RAKE));SP=V3(0,YF+.110,0)        # steering axis, point on the ground
FA,RA=V3(0,YF,RF),V3(0,YR,RR);PIV=V3(0,-.300,.318)                                  # axles, swinging-arm pivot
fy=lambda z:YF-(z-RF)*np.tan(RAKE)                                                   # y of a fork leg at height z
RED,CREAM='#9e0818','#e9e2cd';CHR,POL,CAST,STEEL,BLK,MAT,RUB='#d2d4d7','#d6d6d4','#a2a4a5','#b4b6b7','#141516','#191a1b','#1b1b1c'
WHITE='#ffffff'
def dup(p,k=1.):q=dict(p);return q
def setuv(p,name,f):
    V=p['V'][p['F']].reshape(-1,3);a,b=f(V);u,v=TX.uv(name,a,b);p['uv']=np.stack([u,v],-1).reshape(-1,3,2);return p
# ---------------------------------------------------------------- wheels
def wheel(k,c,R,bead,w,rimw,lace,hubr,front):
    d=(1,0,0);L=k.lod;h=R-bead;W=w/2
    pr=[(bead+.004,rimw*.86),(bead+.022,W*.93),(bead+h*.50,W),(bead+h*.76,W*.92),(bead+h*.945,W*.56),(R,0)]
    if L:pr=[pr[0],pr[2],pr[4],pr[5]]
    P=[(r,x) for r,x in pr]+[(r,-x) for r,x in pr[-2::-1]];m=len(P);N=36 if not L else 12;half=len(pr)-1;tread=(3 if not L else 2)
    sh=pr[-tread][1] if not L else pr[-2][1];reg='treadF' if front else 'treadR'
    def uvg(i,j):
        if i==m-1:
            z=TX.uv('white',.5,.5);return [z]*4
        (r0,x0),(r1,x1)=P[i],P[i+1]
        if half-tread+1<=i<half+tread-1:                                              # running surface
            q=6 if L else 4;a0=(j%q)/q;a1=min(1.,a0+1/q);b0,b1=.5-x0/(2*sh),.5-x1/(2*sh);return [TX.uv(reg,a0,b0),TX.uv(reg,a1,b0),TX.uv(reg,a1,b1),TX.uv(reg,a0,b1)]
        top=pr[half-tread+1][0];lo=pr[0][0];f=lambda r:(r-lo)/(top-lo);H=N/2;a0=(j%H)/H;a1=a0+1/H
        if x0+x1>0:a0,a1=1-a0,1-a1
        return [TX.uv('side',a0,f(r0)),TX.uv('side',a1,f(r0)),TX.uv('side',a1,f(r1)),TX.uv('side',a0,f(r1))]
    k.ring(P,c,d,'rubber',WHITE,n=N,uvg=uvg,a0=-np.pi/2,smooth=50,name='tyre',exact=True)
    b=bead;q=rimw
    rp=[(b+.0145,q+.002),(b+.0125,q+.0060),(b-.001,q-.002),(b-.008,q*.64),(b-.0172,q*.36)]
    if L:rp=[rp[0],rp[4]]
    rp=rp+[(r,-x) for r,x in rp[::-1]]+[(b+.002,0)]
    k.ring(rp,c,d,'chrome',CHR,n=N,a0=-np.pi/2,smooth=35,name='rim',exact=True)
    n=lace;hw=.034 if front else .040;ri=b-.0165;rn=1 if not L else 6
    for i in range(0,n,rn):
        a=2*np.pi*i/n+.02;s=1 if (i//rn)%2==0 else -1;t=1 if (i//rn//2)%2==0 else -1;ha=a+t*np.radians(58)
        E=lambda r,g,x:c+V3(x,r*np.cos(g),r*np.sin(g))
        A=E(hubr-.007,ha,s*(hw+t*.0025));B=E(ri+.002,a,s*.009);e=unit(A-B)
        k.tube([A,B],.0019 if not L else .0026,'steel','#c9cbcc',n=3,name='spoke',caps=(0,0))
        if not L:k.tube([B,B+e*.017],.0034,'steel','#b9bbbb',n=3,name='nipple',caps=(0,1))
def front_wheel(k):
    k.part='wheel_front';c=FA;wheel(k,c,RF,.2413,.100,.034,36,.064,True);d=(1,0,0);L=k.lod
    k.lathe([(.029,-.052),(.031,-.040),(.063,-.038),(.063,-.030),(.040,-.026),(.033,-.012),(.033,.012),(.040,.026),(.063,.030),(.063,.038),(.034,.041),(.028,.052)],c,d,'cast',CAST,n=24,name='hub')
    if not L:
        for i in range(18):a=2*np.pi*i/18+.1;[k.lathe([(.0036,-.001),(0,.0026)],c+V3(s*.038,.055*np.cos(a),.055*np.sin(a)),(s,0,0),'steel','#cfd0d0',n=4,name='spoke head',closed=False) for s in(1,-1)]
        disc(k,c,-.0675,.155,.118,.0045,20,8,.100)
        k.lathe([(.040,0),(.070,.004),(.100,.0075),(.103,.0075),(.103,.0115),(.066,.009),(.040,.006)],c+V3(-.066,0,0),(1,0,0),'cast','#b5b7b7',n=24,closed=False,name='carrier')['closed']=False
    else:k.ring([(.155,-.002),(.155,.002),(.085,.002),(.085,-.002)],c+V3(-.066,0,0),d,'steel','#a9abac',n=16,name='disc')
def disc(k,c,x,ro,ri,t,holes,slots,rc):
    from shapely.geometry import Point,LineString
    g=Point(0,0).buffer(ro,quad_segs=8).difference(Point(0,0).buffer(rc,quad_segs=4))
    for i in range(holes):
        a=2*np.pi*i/holes;r=ro-(.010 if i%2 else .022);g=g.difference(Polygon([(r*np.cos(a)+.0042*np.cos(b),r*np.sin(a)+.0042*np.sin(b)) for b in np.arange(4)*2*np.pi/4+a]))
    for i in range(slots):
        a=2*np.pi*(i+.5)/slots;q=LineString([((ro-.034-.017*u)*np.cos(a+(u-.5)*.40),(ro-.034-.017*u)*np.sin(a+(u-.5)*.40)) for u in(0,.5,1)]).buffer(.0052,quad_segs=1);g=g.difference(q)
    k.plate(g,-t/2,t/2,lambda a,b,h:c+V3(x+h,a,b),'steel','#b3b4b4',smooth=30,name='brake disc')
def rear_wheel(k):
    k.part='wheel_rear';c=RA;wheel(k,c,RR,.2159,.130,.047,36,.070,False);d=(1,0,0);L=k.lod
    k.lathe([(.015,-.070),(.050,-.068),(.070,-.045),(.069,-.037),(.042,-.030),(.042,.030),(.069,.037),(.070,.045),(.030,.060)],c,d,'cast','#8d8f90',n=24,name='rear hub')
    # sprocket, 43 teeth, left; disc right
    r=.1085;T=20
    if not L:
        pt=[]
        for i in range(T):
            for a,q in((0,r-.004),(.5,r+.0045)):g=2*np.pi*(i+a)/T;pt.append((q*np.cos(g),q*np.sin(g)))
        from shapely.geometry import Point
        g=Polygon(pt).difference(Point(0,0).buffer(.050,quad_segs=5))
        for i in range(6):a=i*np.pi/3;g=g.difference(Point(.078*np.cos(a),.078*np.sin(a)).buffer(.012,quad_segs=1))
        k.plate(g,-.003,.003,lambda a,b,h:c+V3(-.090+h,a,b),'steel','#8f9192',smooth=20,name='sprocket');disc(k,c,.0785,.1275,.095,.0045,0,0,.078)
        for i in range(6):a=i*np.pi/3+.5;k.bolt(c+V3(-.093,.062*np.cos(a),.062*np.sin(a)),(-1,0,0),.007,.006)
        k.lathe([(.040,0),(.078,.002),(.080,.006),(.040,.008)],c+V3(.074,0,0),(1,0,0),'cast','#a4a6a6',n=18,name='rear carrier',closed=False)['closed']=False
    else:
        k.ring([(r,-.003),(r,.003),(.05,.003),(.05,-.003)],c+V3(-.09,0,0),d,'steel','#8f9192',n=14);k.ring([(.1275,-.002),(.1275,.002),(.05,.002),(.05,-.002)],c+V3(.0785,0,0),d,'steel','#a9abac',n=14)
# ---------------------------------------------------------------- tank
ty=[-.198,-.186,-.160,-.12,-.07,0,.07,.14,.20,.255,.295,.322,.338,.345]
top=Pc([-.198,-.186,-.160,-.12,-.07,0,.07,.14,.20,.255,.295,.322,.338,.345],[.770,.806,.848,.890,.925,.955,.972,.977,.971,.955,.931,.903,.874,.850])
bot=Pc([-.198,-.186,-.160,-.10,.20,.255,.295,.322,.338,.345],[.742,.728,.721,.7195,.7195,.7215,.731,.749,.772,.795])
wid=Pc([-.198,-.186,-.160,-.12,-.07,0,.07,.14,.20,.255,.295,.322,.338,.345],[.040,.066,.084,.097,.109,.124,.138,.1455,.1455,.139,.126,.106,.080,.052])
SEC=np.array([(0,0),(.62,0),(.93,.003),(.975,.022),(.988,.055),(1.,.18),(1.,.34),(.985,.50),(.945,.64),(.865,.765),(.735,.868),(.55,.942),(.30,.986),(0,1.)])
def tank_x(y,z):
    b,t=bot(y),top(y);v=np.clip((z-b)/(t-b),0,1);return wid(y)*np.interp(v,SEC[4:,1],SEC[4:,0])
def tank(k):
    k.part='body';L=k.lod;Y=ty if not L else [ty[i] for i in(0,2,5,8,11,13)];S=SEC if not L else SEC[[0,2,6,9,11,13]]
    if not L:Y=sorted(set(ty+[-.095,-.035,.035,.228]))
    O=[]
    for y in Y:
        h=np.array([(wid(y)*a,bot(y)+(top(y)-bot(y))*b) for a,b in S]);O.append([(a,y,b) for a,b in h]+[(-a,y,b) for a,b in h[-2:0:-1]])
    p=k.grid(O,'paint',WHITE,smooth=70,name='tank');q=TX.TANK;setuv(p,'tank',lambda V:((V[:,1]-q[0])/(q[1]-q[0]),(V[:,2]-q[2])/(q[3]-q[2])))
    # seam lip along the bottom
    if not L:
        for s in(1,-1):k.tube([(s*(wid(y)*.965+.001),y,bot(y)+.004) for y in np.linspace(-.186,.30,9)],.0035,'paint',RED,n=5,name='tank seam')
    c=V3(0,.152,float(top(.152))-.004);n=unit(V3(0,-(top(.17)-top(.134))/.036,1))
    k.lathe([(.040,0),(.040,.006),(.0385,.009),(.0375,.0135),(.034,.0165),(.012,.0185),(0,.0187)] if not L else [(.039,0),(.037,.015),(0,.0187)],c,n,'chrome',CHR,n=28,name='filler cap')
    if not L:k.ring([(.046,0),(.046,.0045),(.0395,.007),(.0395,0)],c,n,'chrome',CHR,n=28,name='cap ring')
    pad=[(-.170,.747),(-.166,.772),(-.140,.803),(-.110,.826),(-.070,.848),(-.028,.861),(.006,.864),(.030,.855),(.043,.835),(.045,.808),(.037,.782),(.018,.760),(-.012,.747),(-.075,.741),(-.140,.738)]
    lp=resample(spline(pad,4,True),26 if not L else 8);mid=V3(-.05,.796)
    for s in(1,-1):
        O=[];U=[]
        for f,h in((1.,-.002),(1.,.0045),(.955,.0078),(.52,.0072),(.02,.007)) if not L else((1.,-.001),(.95,.007),(.02,.007)):
            r=[mid+(q-mid)*f for q in lp];O.append([(s*(tank_x(a,b)+h),a,b) for a,b in r]);U.append([TX.uv('pad',(a+.172)/.22,(b-.737)/.129) for a,b in r])
        k.grid(O,'rubber',WHITE,caps=(0,1),closed=False,uvg=U,smooth=45,name='knee pad')['F']
        flipside(k,s)
        badge(k,s)
def flipside(k,s):
    """Open skin on side s: make it look outward."""
    p=k.P[-1];V,F=p['V'],p['F'];n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]).sum(0)
    if n[0]*s<0:p['F']=F[:,::-1];p['uv']=None if p['uv'] is None else p['uv'][:,::-1]
def badge(k,s):
    """Winged badge: name plate with a swept bar on top. Coordinates (along, up) seen from its own side; front on the right side is to the right."""
    c=V3(.187,.8345);L=k.lod
    X=lambda a,b,h:(lambda a,b:V3(s*(tank_x(c[0]+(a if s>0 else -a),c[1]+b)+h),c[0]+(a if s>0 else -a),c[1]+b))(a*1.10,b*1.16)
    pl=[(-.066,.017),(-.064,.006),(-.0665,.004),(-.064,-.006),(-.066,-.008),(-.063,-.0215),(0,-.0225),(.063,-.0215),(.066,-.008),(.064,-.006),(.0665,.004),(.064,.006),(.066,.017)] if not L else [(-.066,.017),(-.063,-.0215),(.063,-.0215),(.066,.017)]
    from shapely.geometry import Polygon as Pg
    if L:pl=pl
    def slab(P,h0,h1,name,uvn=None,nx=6):
        g=Pg(P);V=[];F=[];n=len(P);e=np.array(P)
        # split along the length so that it follows the tank
        xs=np.linspace(e[:,0].min(),e[:,0].max(),(nx if not L else 2)+1);ups=[];los=[]
        from shapely.geometry import LineString as Ls
        for x in xs:
            q=g.intersection(Ls([(np.clip(x,xs[0]+1e-5,xs[-1]-1e-5),-1),(np.clip(x,xs[0]+1e-5,xs[-1]-1e-5),1)]));los.append(q.bounds[1]);ups.append(q.bounds[3])
        O=[]
        for x,a,b in zip(xs,los,ups):
            m=(a+b)/2;w=(b-a)/2;O.append([X(x,a,h0),X(x,a+min(.0015,w*.5),h1),X(x,m,h1),X(x,b-min(.0015,w*.5),h1),X(x,b,h0)])
        return k.grid(O,'chrome',CHR,smooth=28,name=name)
    p=slab(pl,-.004,.0048,'badge plate')
    if not L:
        O=[[X(x,z,.0056) for x in np.linspace(-.063,.063,9)] for z in np.linspace(-.0205,.0150,3)];U=[[TX.uv('badge',i/8,j/2) for i in range(9)] for j in range(3)]
        k.grid(O,'chrome',WHITE,wrap=False,closed=False,uvg=U,name='decal badge name');flipside(k,s)
    wing=[(-.092,.0225),(-.066,.0165),(0,.0155),(.066,.0165),(.092,.0225),(.080,.0262),(.045,.031),(.018,.0365),(-.012,.037),(-.045,.031),(-.080,.0262)]
    slab(wing,-.004,.0095,'badge wing',nx=10)
# ---------------------------------------------------------------- seat
sy=[-.182,-.20,-.24,-.30,-.38,-.47,-.55,-.63,-.72,-.80,-.86,-.895,-.912]
s_top=Pc(sy[::-1],[.776,.794,.798,.788,.7745,.7745,.783,.795,.801,.802,.797,.782,.755][::-1]);s_bot=Pc(sy[::-1],[.728,.720,.713,.706,.703,.703,.706,.710,.714,.717,.720,.726,.735][::-1])
s_w=Pc(sy[::-1],[.070,.082,.095,.112,.130,.137,.134,.130,.127,.122,.112,.095,.060][::-1])
def seat(k):
    k.part='body';L=k.lod;Y=sy if not L else sy[::2]
    if not L:Y=sorted(set(sy+[-.34,-.425,-.51]))[::-1]
    S=[(0,0),(.80,0),(.93,.05),(.985,.22),(1.0,.50),(.99,.72),(.955,.86),(.88,.945),(.74,.985),(.45,1.0),(0,1.02)] if not L else [(0,0),(.95,.03),(1,.6),(.88,.95),(0,1.02)]
    O=[];U=[]
    for y in Y:
        b,t,w=s_bot(y),s_top(y),s_w(y);h=[(w*a,b+(t-b)*v) for a,v in S];O.append([(a,y,z) for a,z in h]+[(-a,y,z) for a,z in h[-2:0:-1]])
        f=(y+.915)/.74;u=[.5+.5*np.sign(a)*min(1,abs(a)*.80/max(1e-6,1)+max(0,(.86-v))*.35) if v>.3 else (1.) for a,v in S];U.append([TX.uv('seat',f,q) for q in u]+[TX.uv('seat',f,1-q) for q in u[-2:0:-1]])
    k.grid(O,'seat',WHITE,uvg=U,smooth=60,name='seat')
    P=[(s_w(y)*.957+.0004,y,s_bot(y)+(s_top(y)-s_bot(y))*.862) for y in Y]  # runs along a row of seat corners;P=P+[(-a,b,c) for a,b,c in P[::-1]]
    k.tube(P,.0030,'rubber','#d9d6cc',n=5,lim=.5,name='piping')
    # base pan and chrome strip
    k.grid([[(x,y,z) for x,z in((s_w(y)*.9,s_bot(y)+.002),(-s_w(y)*.9,s_bot(y)+.002),(-s_w(y)*.9,s_bot(y)-.012),(s_w(y)*.9,s_bot(y)-.012))] for y in(-.20,-.30,-.47,-.72,-.86,-.90)],'blackmatt',MAT,smooth=20,name='seat pan')
    # backrest: pad on two chrome uprights
    c=V3(0,-.930,.938);a=np.radians(9);up=V3(0,-np.sin(a),np.cos(a));fw=V3(0,np.cos(a),np.sin(a));lp=[]
    Q=[(.150,.030),(.146,.049),(.122,.058),(.06,.062),(0,.063)];Q=Q+[(-x,z) for x,z in Q[-2::-1]]+[(-.150,-.032),(-.140,-.049),(-.10,-.055),(0,-.057),(.10,-.055),(.140,-.049),(.150,-.032)]
    if L:Q=Q[::3]
    O=[[c+fw*h+V3(x*f,0,0)+up*z*f for x,z in Q] for f,h in((.80,-.034),(.97,-.029),(1.,-.012),(1.,.010),(.955,.025),(.78,.033))]
    p=k.grid(O,'seat',WHITE,smooth=60,name='backrest');setuv(p,'seat',lambda V:(.03+(V[:,0]+.15)/.30*.36,.18+(V[:,2]-.85)/.17*.6))
    if not L:k.tube([c+fw*.0245+V3(x*.962,0,0)+up*z*.962 for x,z in Q]+[c+fw*.0245+V3(Q[0][0]*.962,0,0)+up*Q[0][1]*.962],.0022,'rubber','#26272a',n=4,name='pad piping')
    for s in(1,-1):
        k.tube(fillet([(s*.128,-.780,.688),(s*.128,-.895,.690),(s*.108,-.945,.800),(s*.104,-.950,.900)],[.05,.08],5),.0075,'chrome',CHR,n=8,name='backrest upright')
        k.tube(fillet([(s*.138,-.560,.676),(s*.145,-.640,.674),(s*.146,-.925,.688),(s*.146,-.935,.612),(s*.150,-.795,.548),(s*.152,-.700,.500)],[.05,.045,.040,.10],6),.0085,'chrome',CHR,n=8,name='grab rail')
        k.bolt((s*.152,-.62,.674),(s,0,0),.008,.007);k.bolt((s*.160,-.702,.502),(s,0,0),.008,.006)
    k.tube(fillet([(.146,-.915,.688),(.110,-.965,.693),(-.110,-.965,.693),(-.146,-.915,.688)],.03,5),.0085,'chrome',CHR,n=8,name='grab rail rear')
# ---------------------------------------------------------------- mudguards
def guard(k,c,R,angs,rc,re,w,color,lip=.004,n=22,name='mudguard',lod_n=8):
    """Curved sheet with thickness: rc(a), re(a) radius at the crown and at the edge, w(a) half width."""
    L=k.lod;A=np.linspace(*np.radians(angs),n if not L else lod_n);O=[];q=np.array([-1,-.93,-.62,0,.62,.93,1]) if not L else np.linspace(-1,1,3);t=.0025
    for a in A:
        C,E,W=rc(a),re(a),w(a);o=[];i=[]
        for v in q:
            g=abs(v);r=E+(C-E)*(1-g**2.6)**.55 if g<1 else E;x=W*np.sign(v)*(1-(1-g)**1.35)
            o.append(c+V3(x,r*np.cos(a),r*np.sin(a)));r2=r-t;x2=x*(1-t/W);i.append(c+V3(x2,r2*np.cos(a),r2*np.sin(a)))
        O.append(o+i[::-1])
    return k.grid(O,'paint',color,smooth=55,name=name)
def front_guard(k):
    k.part='fork';D=np.degrees;rc=lambda a:.3635;end=lambda a:np.clip(min(D(a)-57,199-D(a))/9,0,1)
    guard(k,FA,RF,(57,199),rc,lambda a:.3635-(.012+.031*end(a)**.6),lambda a:.030+.031*end(a)**.5,RED,n=20)
    # bright stays: one loop over the front, one round the back
    r=.0042;E=lambda ang,x,q:FA+V3(x,q*np.cos(np.radians(ang)),q*np.sin(np.radians(ang)))
    P=[(.076,.712,.470)];P=[(.0805,.716,.482),(.071,.800,.655),(.052,.812,.690),(0,.8155,.7005)];P=P+[(-a,b,c) for a,b,c in P[-2::-1]]
    k.tube(fillet(P,[.03,.03,.09,.03,.03],2),r,'chrome',CHR,n=6,name='front stay')
    P=[(.0805,.706,.327),(.070,.400,.322),(.050,.377,.322),(0,.3720,.322)];P=P+[(-a,b,c) for a,b,c in P[-2::-1]]
    k.tube(fillet(P,[.03,.03,.09,.03,.03],2),r,'chrome',CHR,n=6,name='rear stay')
    if not k.lod:
        for s in(1,-1):
            for y,z in((.716,.482),(.706,.327)):k.lathe([(.0085,-.003),(.0085,.004),(0,.004)],(s*.0805,y,z),(s,0,0),'chrome',CHR,n=10,name='stay eye');k.bolt((s*.0845,y,z),(s,0,0),.0055,.005);k.box((s*.082,(y+fy(z))/2,z+.006),(.012,abs(y-fy(z))+.01,.016),'black',BLK,name='stay lug')
        for s in(1,-1):k.bolt(E(144,s*.034,.361),unit(E(144,s*.034,1)-E(144,0,.4)),.006,.004);k.bolt(E(178,s*.034,.361),(0,-1,0),.006,.004)
def rear_guard(k):
    k.part='body';D=np.degrees
    rc=lambda a:float(np.interp(D(a),[58,90,110,125,140,150,160,166.5],[.402,.410,.424,.434,.436,.424,.410,.402]))
    re=lambda a:float(np.interp(D(a),[58,90,110,125,140,150,160,166.5],[.352,.350,.348,.346,.338,.340,.356,.385]))
    w=lambda a:float(np.interp(D(a),[58,140,155,162,166.5],[.080,.086,.082,.066,.036]))
    guard(k,RA,RR,(58,166.5),rc,re,w,RED,n=17,name='rear mudguard')
    if not k.lod:
        # pressed rib for the lamp bracket, both sides
        for s in(1,-1):
            for h,l in((.004,.030),):
                M=lambda a,b,q:RA+V3(s*(.0805+q),0,0)+(.400+b)*V3(0,np.cos(np.radians(134+a)),np.sin(np.radians(134+a)))
                k.dome([(a*7.5,b*.017) for a,b in((-1,0),(-.8,.8),(0,1),(.8,.8),(1,0),(.8,-.8),(0,-1),(-.8,-.8))],[(1,-.006),(.94,.003),(.5,.0045),(0,.005)],M,'paint',RED,name='guard rib')
def rear_lights(k):
    k.part='body';L=k.lod
    k.grid([[(x*w,y,z) for x,y,z in((1,a,b),(-1,a,b),(-1,c,d),(1,c,d))] for w,a,b,c,d in((.034,-.985,.712,-1.045,.655),(.030,-1.000,.735,-1.050,.690),(.024,-1.010,.752,-1.052,.715))],'chrome',CHR,smooth=25,name='lamp bracket')
    k.lathe([(0,0),(.016,.004),(.031,.016),(.039,.036),(.0425,.060),(.0425,.066)],(0,-1.004,.742),(0,-1,.02),'chrome',CHR,n=20,name='tail lamp shell')
    k.lathe([(.0425,0),(.0415,.012),(.036,.026),(.024,.036),(.010,.040),(0,.0405)],(0,-1.070,.7433),(0,-1,.02),'red_lens',WHITE,n=20,name='tail lens');lensuv(k.P[-1],'red',0)
    n=unit(V3(0,-1,.42));u=unit(V3(0,.42,1));c=V3(0,-1.094,.596)                      # number plate, its board and lamp
    M=lambda a,b,h:c+V3(-a,0,0)+u*b+n*h
    k.plate([(-.092,-.056),(.092,-.056),(.092,.056),(-.092,.056)],-.006,-.0022,M,'blackmatt',MAT,name='plate board')
    p=k.plate([(-.089,-.051),(-.086,-.0535),(.086,-.0535),(.089,-.051),(.089,.051),(.086,.0535),(-.086,.0535),(-.089,.051)],-.002,0,M,'plate','#eeeeea',name='plate');setuv(p,'plate',lambda V:(.5+V[:,0]/.178,((V-c)@u)/.107+.5))
    k.box((0,-1.056,.650),(.05,.07,.012),'blackmatt',MAT,name='plate arm')
    k.lathe([(.026,0),(.026,.012),(.0235,.016)],RA+V3(0,.4025*np.cos(np.radians(162)),.4025*np.sin(np.radians(162))),(0,-1,.12),'chrome',CHR,n=18,name='reflector back')
    k.lathe([(.0232,.0162),(.0225,.019),(0,.0195)],RA+V3(0,.4025*np.cos(np.radians(162)),.4025*np.sin(np.radians(162))),(0,-1,.12),'red_lens',WHITE,n=18,closed=False,name='rear reflector');lensuv(k.P[-1],'red',0)
    for s in(1,-1):indicator(k,V3(s*.158,-1.000,.640),-1);k.tube([(s*.030,-1.022,.655),(s*.070,-1.026,.648),(s*.158,-1.035,.640)],.0065,'black',BLK,n=7,name='indicator stalk')
def lensuv(p,name,ax):
    V=p['V'];lo,hi=V.min(0),V.max(0);setuv(p,name,lambda Q:((Q[:,0]-lo[0])/(hi[0]-lo[0]),(Q[:,2]-lo[2])/(hi[2]-lo[2])))
def indicator(k,o,d):
    e=(0,d,0)
    k.lathe([(0,0),(.012,.004),(.0235,.020),(.0315,.044),(.034,.077)],o,e,'chrome',CHR,n=15,name='indicator shell')
    k.lathe([(.0335,.0772),(.0325,.085),(.0235,.100),(0,.1085)],o,e,'amber',WHITE,n=15,name='indicator lens');lensuv(k.P[-1],'amber',0)
