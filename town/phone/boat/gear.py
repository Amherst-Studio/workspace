"""Outboard motor (about 6 hp, 15 inch shaft, invented name), oars, paddle, petrol can. The motor is drawn down and straight ahead."""
from hull import *
YS=-2.250;SHAFT=V3(0,YS,.45);TILTP=V3(0,-2.176,.470);HUB=V3(0,-2.478,-.150);TIL=V3(.035,-2.178,.655);GRIP=V3(.035,-1.905,.695);TD=unit(V3(0,.473,.069))
DARK,GREY='#141517','#2b2d30'
def sup(z,hw,yf,yb,n,e=2.6):
    c=(yf+yb)/2;r=(yf-yb)/2;t=np.arange(n)*2*np.pi/n+np.pi/n;f=lambda v:np.sign(v)*np.abs(v)**(2/e);return [(hw*f(np.cos(a)),c+r*f(np.sin(a)),z) for a in t]
def motor(k):
    L=k.lod
    # clamp on the transom
    k.part='hull'
    if L<2:
        yt=lambda z:YA+(.53-z)*TILT
        for s in(1,-1):
            q=[(yt(.47)-.036,.485),(yt(.47)+.055,.478),(yt(.42)+.062,.40),(yt(.33)+.058,.335),(yt(.33)+.040,.335),(yt(.385)+.036,NOTCH+.004),(yt(.385)-.008,NOTCH+.004),(yt(.24)-.010,.235),(yt(.24)-.036,.235)]
            k.plate(q,.066,.082,lambda a,b,h,s=s:V3(s*h,a,b),'black',DARK,bevel=.003 if not L else 0,name='clamp arm')
            if not L:
                p=V3(s*.074,yt(.36)+.038,.360);k.tube([p,p+[0,.060,0]],.0065,'steel','#a9aaa8',n=6,name='clamp screw');k.tube([p+[-.030,.060,0],p+[.030,.060,0]],.0055,'black',DARK,n=5,name='clamp handle');k.lathe([(.016,0),(.016,.005),(0,.006)],p,(0,-1,0),'steel','#a9aaa8',n=9,name='clamp pad')
        k.tube([TILTP-[.088,0,0],TILTP+[.088,0,0]],.011,'steel','#8f9192',n=8 if not L else 4,name='tilt tube')
    k.part='motor_tilt'
    if L<2:
        k.tube([V3(0,YS+.004,.575),V3(0,YS+.004,.215)],.026,'black',DARK,n=9 if not L else 5,name='swivel tube');k.box((0,-2.205,.470),(.112,.070,.050),'black',DARK,bevel=.008,name='swivel head')
        if not L:k.box((0,-2.215,.275),(.040,.050,.060),'black',DARK,bevel=.006,name='trim stop')
    # cowl: a smooth egg on a flat seam
    k.part='motor';n=20 if not L else 10 if L==1 else 5
    Z=[(.606,.100,-2.205,-2.490),(.630,.128,-2.190,-2.525),(.690,.140,-2.180,-2.556),(.780,.1435,-2.181,-2.566),(.860,.139,-2.196,-2.558),(.915,.125,-2.224,-2.534),(.950,.100,-2.262,-2.496),(.968,.062,-2.312,-2.444),(.972,.004,-2.37,-2.385)]
    Z=Z if not L else [Z[i] for i in((0,2,4,6,8) if L==1 else (0,2,6))];p=k.grid([sup(z,a,b,c,n) for z,a,b,c in Z],'cowl',DARK,smooth=60,name='cowl')
    if L<2:
        k.grid([sup(z,a,b,c,n) for z,a,b,c in((.560,.066,-2.19,-2.40),(.590,.108,-2.196,-2.500),(.604,.110,-2.194,-2.503))],'black','#0f1011',smooth=40,name='lower cowl')
    if not L:
        k.grid([sup(z,a,b,c,n) for z,a,b,c in((.6655,.1392,-2.1795,-2.5505),(.669,.1415,-2.177,-2.553),(.6725,.1402,-2.1786,-2.5535))],'black','#050506',caps=(1,1),name='cowl seam')
        # name on both sides and a warning label, laid on the cowl
        from scipy.interpolate import interp1d
        hz=[z for z,*_ in Z];fa=interp1d(hz,[a for _,a,_,_ in Z]);f1=interp1d(hz,[a for _,_,a,_ in Z]);f2=interp1d(hz,[a for *_,a in Z])
        X=lambda y,z:float(fa(z))*(1-min(.999,abs((y-(f1(z)+f2(z))/2)/((f1(z)-f2(z))/2)))**2.6)**(1/2.6)+.0032
        for s in(1,-1):
            for reg,ya,yb,za,zb,nn in(('cowl',-2.265,-2.500,.790,.900,12),('label',-2.225,-2.285,.700,.768,4)):
                O=[[(s*X(y,z),y,z) for y in np.linspace(ya,yb,nn+1)] for z in np.linspace(za,zb,3)];U=[[TX.uv(reg,(i/nn) if s<0 else 1-i/nn,j/2) for i in range(nn+1)] for j in range(3)];k.grid(O,'cowl',WHITE,wrap=False,closed=False,uvg=U,smooth=70,name='decal '+reg);out(k,s)
    # leg, plate, gear case, skeg
    G=[(.575,.056,-2.196,-2.380),(.44,.044,-2.206,-2.350),(.20,.028,-2.208,-2.332),(.0,.023,-2.206,-2.336),(-.09,.021,-2.204,-2.338),(-.150,.019,-2.206,-2.340)];G=G if not L else G[::2]+[G[-1]] if L==1 else [G[0],(-.175,.017,-2.206,-2.470)]
    k.grid([sup(z,a,b,c,12 if not L else 6 if L==1 else 4,1.8) for z,a,b,c in G],'black',DARK,smooth=50,name='leg')
    if L<2:
        k.plate([(.022,-2.196),(.060,-2.245),(.085,-2.32),(.088,-2.470),(.070,-2.500),(-.070,-2.500),(-.088,-2.470),(-.085,-2.32),(-.060,-2.245),(-.022,-2.196)],-.006,.002,lambda a,b,h:V3(a,b,-.020+h),'black',DARK,name='plate over the propeller')
    if L<2:k.lathe([(0,0),(.012,.006),(.024,.026),(.031,.060),(.033,.110),(.032,.200),(.027,.265),(0,.266)],(0,-2.186,-.150),(0,-1,0),'black',DARK,n=12,name='gear case')
    if L<2:k.plate([(-2.215,-.165),(-2.345,-.172),(-2.392,-.300),(-2.325,-.314)],-.0045,.0045,lambda a,b,h:V3(h,a,b),'black',DARK,name='skeg')
    if not L:
        k.box((0,-2.352,.005),(.012,.050,.040),'steel','#8f9190',name='anode');k.tube([(0,-2.345,-.020),(0,-2.345,.02)],.004,'steel','#777',n=4,name='water pick-up') if 0 else None
        k.lathe([(.024,0),(.024,.018),(.016,.024),(.016,.030),(0,.031)],V3(.10,-2.185,.640),(.25,1,0),'black','#8e1414',n=10,name='stop button');k.lathe([(.013,0),(.013,.014),(0,.015)],V3(-.075,-2.186,.632),(0,1,0),'black','#232527',n=8,name='choke knob')
        R0=V3(.10,-2.155,.640);w=np.linspace(0,1,40);k.tube(R0+np.stack([.030+.050*w+.009*np.cos(w*50),.012+.012*np.sin(w*50),-.030-.10*w],1),.0022,'rubber','#c5201c',n=3,lim=8,name='stop cord')
        k.box((-.110,-2.225,.640),(.020,.050,.022),'black','#26282a',bevel=.004,name='gear shift');k.box((0,-2.183,.735),(.090,.012,.030),'black','#26282a',bevel=.004,name='starter handle');k.lathe([(.022,0),(.022,.008),(.010,.012),(0,.012)],(0,-2.35,.970),(0,0,1),'black','#1e2022',n=12,name='tank cap')
        k.lathe([(.008,0),(.008,.022),(.006,.024),(0,.024)],(-.06,-2.19,.600),(0,1,-.4),'steel','#b0b0ac',n=7,name='hose fitting')
    # tiller: folds up on its own axis
    k.part='tiller'
    if L<2:
        a=TIL;k.tube([a,a+TD*.05,a+TD*.24,a+TD*.285],[.020,.0175,.0155,.0165],'black',DARK,n=9 if not L else 4,flat=1.2,name='tiller arm')
        if not L:k.tube([a-[.034,0,0],a+[.022,0,0]],.014,'black','#232527',n=9,name='tiller joint');k.box(a+TD*.13+[0,0,.021],(.018,.07,.004),'black','#303234',name='tiller mark')
        k.part='tiller_grip';p=k.lathe([(.0175,0),(.0195,.003),(.0185,.014),(.0180,.110),(.0195,.122),(.0165,.128),(0,.128)],GRIP,TD,'rubber',WHITE,n=12,name='tiller grip');gripuv(p,GRIP,TD,.128)
    # propeller: three blades with thickness
    k.part='propeller'
    if L==2:k.lathe([(.10,-.003),(.10,.003)],HUB,(0,-1,0),'black','#24262a',n=6,name='propeller');return
    k.lathe([(.027,-.030),(.029,.0),(.026,.034),(.017,.046),(0,.050)],HUB,(0,-1,0),'black','#1d1f21',n=10,name='propeller hub')
    for b in range(3):
        O=[]
        for r,c in(((.024,.022),(.045,.040),(.070,.047),(.090,.036),(.102,.012)) if not L else((.024,.024),(.070,.047),(.100,.018))):
            be=np.arctan2(.17,2*np.pi*r);g=2*np.pi*b/3+.35*(r/.102)**2;sec=[]
            for q,h in((-1,0),(-.4,.0028),(.4,.0026),(1,0),(.4,-.0014),(-.4,-.0012)) if not L else((-1,0),(0,.003),(1,0),(0,-.001)):
                a=g+q*c*np.cos(be)/r;y=-(q*c*np.sin(be))+h*np.cos(be)*(1.3-r*6);sec.append(HUB+V3(r*np.sin(a),y,r*np.cos(a)))
            O.append(sec)
        k.grid(O,'black','#26282b',smooth=40,name='propeller blade')
def out(k,s):
    p=k.P[-1];V,F=p['V'],p['F'];n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]).sum(0)
    if n[0]*s<0:p['F']=F[:,::-1];p['uv']=p['uv'][:,::-1]
def gripuv(p,o,d,T):
    u,v,w=frame(d);setuv(p,'grip',lambda Q:(((Q-o)@w)/T,(np.arctan2((Q-o)@v,(Q-o)@u)/(2*np.pi))%1))
# ---------------------------------------------------------------- oars, 2.1 m, in their locks, blades level out to the side
LK=rail_t(np.array([(LOCK-YA)/LEN]))[0]+[-.014,0,.055]
OARD=unit(V3(1,0,-.10));OAR0=LK-OARD*.58;OARL=2.13
def oar(k,s):
    L=k.lod;k.part='oar_right' if s>0 else 'oar_left';f=V3(s,1,1);o,d=OAR0*f,OARD*f
    X=[0,.10,.13,.55,1.30,1.58];R=[.0165,.0175,.0205,.0215,.0200,.0170]
    p=k.tube([o+d*x for x in X] if L<2 else [o,o+d*1.70],R if L<2 else .02,'wood',WHITE,n=9 if not L else 4 if L==1 else 3,lim=.0,name='oar shaft');gr(p,o,d,OARL)
    u=unit(np.cross(d,(0,1,0)));u=u if u[2]>0 else -u;bl=[(1.52,.017,.017),(1.64,.045,.011),(1.80,.070,.008),(2.02,.074,.0055),(2.13,.058,.004)]
    O=[]
    for x,w,h in(bl if not L else bl[::2] if L==1 else [bl[1],bl[-1]]):
        c=o+d*x-[0,0,.10*max(0,x-1.7)**2];O.append([c+V3(0,a*w,0)+u*b*h for a,b in((-1,0),(-.45,1),(.45,1),(1,0),(.45,-1),(-.45,-1))]) if L<2 else O.append([c+V3(0,a*w,0)+u*b*h for a,b in((-1,0),(0,1),(1,0),(0,-1))])
    p=k.grid(O,'wood','#eadfcf',smooth=50,name='oar blade');gr(p,o,d,OARL)
    if L==2:return
    p=k.lathe([(.0225,.50),(.0245,.502),(.0245,.66),(.0225,.662)],o,d,'rubber','#4a3626',n=10,name='oar collar')
    if not L:
        k.tube([LK*f+V3(0,-.030*np.cos(a),.0-.030*np.sin(a)) for a in np.linspace(-.7,np.pi+.7,10)],.0055,'steel','#8f908c',n=6,lim=8,name='oarlock');k.tube([LK*f-[0,0,.030],LK*f-[0,0,.085]],.0065,'steel','#8f908c',n=6,name='oarlock pin')
def turn(k,i,o):
    for p in k.P[i:]:p['V']=o+(np.asarray(p['V'])-o)@CR.T
def gr(p,o,d,T):setuv(p,'oar',lambda Q:(((Q-o)@d)/T,((Q[:,1]-o[1])*5+(Q[:,2]-(o+0*Q)[:,2])*3)%1*.9+.05))
# ---------------------------------------------------------------- paddle: loose, black shaft, lying on the stern bench and the plank, on the left
PAD=V3(-.36,-1.56,.361)
def paddle(k):
    L=k.lod;k.part='paddle';o=PAD;d=unit(V3(-.02,1,.022));k.tube([o,o+d*1.02],.0145,'black','#16171a',n=8 if not L else 3,name='paddle shaft')
    if L<2:k.tube([o+V3(-.055,0,0)+d*.004,o+V3(.055,0,0)+d*.004],.0135,'black','#1b1c1f',n=8 if not L else 4,name='paddle handle')
    b=[(.98,.018,.013),(1.08,.062,.010),(1.24,.095,.006),(1.42,.098,.005),(1.50,.078,.004)];O=[]
    for x,w,h in(b if not L else b[::2]):c=o+d*x;O.append([c+V3(a*w,0,q*h) for a,q in((-1,0),(-.3,1),(.3,1),(1,0),(.3,-1),(-.3,-1))])
    k.grid(O,'black','#1b1c1f',smooth=50,name='paddle blade')
# ---------------------------------------------------------------- red petrol can with cap, gauge and hose stub
CR=rotm((0,0,1),np.pi-.22);CAN=V3(.03,.42,0);CAN[2]=floor(.23,.40)+.020
def can(k):
    L=k.lod;k.part='petrol_can';o=CAN;hw,hd=.185,.125
    rr=lambda a,b,r,n:[(sx*(a-r)+r*np.cos(t),sy*(b-r)+r*np.sin(t)) for sx,sy,t0 in((1,1,0),(-1,1,np.pi/2),(-1,-1,np.pi),(1,-1,1.5*np.pi)) for t in(t0+np.linspace(0,np.pi/2,n))]
    n=4 if not L else 2 if L==1 else 1
    if L==2:k.box(o+[0,0,.145],(.31,.22,.19),'plastic','#b8140e',name='can');return
    Z=[(0,.90),(.012,.985),(.09,1.),(.150,1.),(.178,.985),(.196,.93)] if not L else [(0,.95),(.15,1.),(.196,.93)]
    O=[[o+[x*f,y*(f if z<.1 else f**1.6),z] for x,y in rr(hw,hd,.040,n)] for z,f in Z];p=k.grid(O,'plastic','#ffffff',smooth=45,name='can');setuv(p,'can',lambda Q:(np.where(np.abs(Q[:,1]-o[1])>.08,.5+(Q[:,0]-o[0])/.40*np.where(Q[:,1]>o[1],-1,1),.03),np.clip((Q[:,2]-o[2])/.20,.02,.98)))
    nb=len(k.P)-1
    # raised back with the handle bridging to it
    k.box(o+[.128,0,.215],(.095,.200,.062),'plastic','#b8140e',bevel=.016,name='can shoulder');k.tube(spline([o+[.10,0,.232],o+[.03,0,.246],o+[-.035,0,.240],o+[-.062,0,.190]],4),.0145,'plastic','#b8140e',n=9 if not L else 4,lim=8,name='can handle',flat=1.2)
    c=o+[-.118,.0,.190];p=k.lathe([(.040,0),(.043,.006),(.043,.030),(.036,.036),(0,.037)],c,(0,0,1),'black',WHITE,n=16,name='can cap');setuv(p,'cap',lambda Q:((np.arctan2(Q[:,1]-c[1],Q[:,0]-c[0])/(2*np.pi))%1,(Q[:,2]-c[2])/.04))
    if L:turn(k,nb,o);return
    k.lathe([(.017,0),(.017,.012),(.013,.016),(0,.016)],c+[.004,0,.036],(0,0,1),'black','#24262a',n=10,name='can gauge');k.tube([c+[-.012,.016,.036],c+[-.012,.016,.058],c+[-.03,.030,.064]],.006,'steel','#a8a89f',n=6,name='can fitting')
    k.box(o+[-.030,-.050,.2005],(.075,.032,.002),'plastic','#c9cc4a',R=rotm((0,0,1),.2),name='can sticker')
    turn(k,nb,o);T=lambda q:o+CR@(q-o);k.part='hull';P=[T(c+[-.03,.030,.064]),T(c+[-.09,.05,.06]),V3(.37,.33,.14),V3(.485,.24,.140),V3(.505,.0,.148),V3(.500,-.40,.138),V3(.49,-1.0,.130),V3(.47,-1.30,.130),V3(.44,-1.72,.125),V3(.22,-1.90,.16),V3(.12,-2.00,.42),V3(-.02,-2.10,.575),V3(-.06,-2.168,.592)]
    k.tube(spline(P,3),.0048,'rubber','#131415',n=5,lim=6,name='petrol hose');b=V3(.504,-.20,.150);k.lathe([(.006,-.045),(.017,-.030),(.020,0),(.017,.030),(.006,.045)],b,(0,1,0),'rubber','#191a1b',n=8,name='hose bulb')
