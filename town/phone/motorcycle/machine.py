"""Engine, exhaust, frame, swinging arm, fork, bars, clocks, lamps, stand and crash bar."""
from shell import *
sx=lambda s:(lambda a,b,h:V3(s*h,a,b))
def lerp_cols(stops,ts):
    p=[a for a,_ in stops];c=np.array([hexrgb(h) for _,h in stops]);return np.stack([np.interp(ts,p,c[:,i]) for i in range(3)],1)
BOLTC=np.array([hexrgb(CHR),hexrgb(CHR),hexrgb('#4a4b4c')])
def exhaust(k):
    k.part='body';L=k.lod
    for s in(1,-1):
        P=fillet([(s*.088,.172,.573),(s*.104,.250,.5745),(s*.124,.338,.566),(s*.140,.336,.425),(s*.158,.268,.2035),(s*.163,.05,.2005),(s*.166,-.262,.2075),(s*.180,-.420,.2625)],[.10,.085,.30,.11,.5,.12],6)
        z=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
        C=lerp_cols([(0,'#46525e'),(.06,'#4f6b85'),(.105,'#3f86c6'),(.150,'#3c7fe0'),(.190,'#5a68cf'),(.225,'#8a5ab2'),(.262,'#96543f'),(.305,'#a57f55'),(.355,'#bdb193'),(.41,CHR),(2,CHR)],z)
        k.tube(P,.0215,'blued',C,n=13,lim=7.5,name='header pipe',smooth=60)
        # flange and fins at the head
        k.lathe([(.034,0),(.036,.006),(.032,.012),(.0225,.022)],(s*.0865,.170,.573),(s*.12,1,0),'blackmatt','#2a2b2c',n=14,name='header clamp')
        k.lathe([(.0216,0),(.0245,.002),(.0245,.036),(.0216,.038)],(s*.1665,-.300,.2212),unit(V3(s*.10,-1,.35)),'chrome',CHR,n=14,name='silencer sleeve')
        if not L:k.box((s*.170,-.318,.2005),(.012,.022,.018),'steel',STEEL,name='sleeve clamp');k.bolt((s*.178,-.318,.2005),(s,0,0),.006,.012)
        a=V3(s*.1775,-.402,.2560);b=V3(s*.2005,-1.076,.3055);d=unit(b-a);T=np.linalg.norm(b-a)
        pr=[(.0225,0),(.0235,.012),(.0275,.050),(.0325,.115),(.0365,.200),(.0385,.300),(.0402,.420),(.0405,.478),(.0385,.500),(.0325,.522),(.0262,.541),(.0222,.556),(.0208,.572),(.0205,T-.003),(.0198,T),(.0178,T),(.0172,T-.05),(0,T-.055)]
        if L:pr=[pr[i] for i in(0,3,6,10,14,17)];L0=k.lod;k.lod=0;k.lathe(pr,a,d,'chrome',CHR,n=7,name='silencer');k.lod=L0
        else:
            pr=[pr[i] for i in(0,1,2,3,4,5,7,8,9,10,12,14,15,16,17)];C=[hexrgb(CHR)]*12+[hexrgb('#6c6660'),hexrgb('#191817'),hexrgb('#111111')];k.lathe(pr,a,d,'chrome',np.array(C),n=20,name='silencer',smooth=35)
        # hanger to the frame
        if not L:
            k.plate([(-.545,.312),(-.505,.302),(-.470,.372),(-.485,.392),(-.510,.392)],.150,.156,sx(s),'black',BLK,name='silencer hanger');k.bolt((s*.156,-.524,.318),(s,0,0),.008,.006);k.bolt((s*.156,-.495,.380),(s,0,0),.008,.006)
            # pillion peg, folded up
            q=V3(s*.168,-.498,.352);k.box(q,(.022,.030,.030),'black',BLK,name='pillion peg joint');k.tube([q+V3(s*.004,0,.008),q+V3(s*.020,-.030,.082)],.0115,'rubber',WHITE,n=8,name='pillion peg');peguv(k.P[-1],q,V3(s*.016,-.030,.074))
    if not L:k.tube([(-.150,.02,.1985),(.150,.02,.1985)],.014,'chrome',CHR,n=8,name='balance pipe')
def peguv(p,o,d):
    D=unit(d);T=np.linalg.norm(d)*1.2;u,v,_=frame(D);setuv(p,'grip',lambda V:((np.arctan2((V-o)@v,(V-o)@u)/(2*np.pi))%1.,((V-o)@D)/T))
CLU=[(-.041,.413),(-.022,.431),(.005,.440),(.038,.444),(.072,.441),(.108,.434),(.141,.423),(.168,.401),(.188,.373),(.186,.342),(.170,.312),(.156,.290),(.138,.270),(.110,.253),(.080,.242),(.052,.242),(.030,.251),(.005,.273),(-.012,.297),(-.026,.322),(-.036,.350),(-.044,.383)]
GBX=[(-.284,.372),(-.276,.398),(-.256,.416),(-.228,.431),(-.199,.439),(-.165,.441),(-.133,.437),(-.105,.424),(-.084,.404),(-.069,.376),(-.073,.348),(-.090,.330),(-.129,.314),(-.170,.306),(-.214,.306),(-.246,.317),(-.268,.337)]
def engine(k):
    k.part='body';L=k.lod
    # crankcase, black, with the barrel shape at the front
    CC=[(-.292,.250),(-.292,.395),(-.262,.440),(-.120,.452),(-.022,.456),(.165,.456),(.212,.420),(.236,.365),(.228,.300),(.196,.245),(.150,.205),(.060,.188),(-.180,.188),(-.258,.205)]
    for s in(1,-1):k.plate(CC,-.001,.128,sx(s),'blackcast','#1d1e1f',bevel=.010 if not L else 0,name='crankcase',uvf=None);setuv(k.P[-1],'crinkle',lambda V:((V[:,1]*3)%1,(V[:,2]*3)%1)) if 0 else None
    if not L:
        for i in range(6):k.box((0,-.150+i*.042,.186),(.20,.005,.020),'blackcast','#1b1c1d',name='sump fin')
        k.lathe([(.022,0),(.022,.012),(.018,.016),(0,.016)],(0,.10,.196),(0,0,-1),'steel',STEEL,n=6,smooth=20,name='drain')
        # finned front of the case and oil filter
        k.lathe([(.034,0),(.034,.050),(.030,.058),(0,.059)],(.02,.196,.262),(0,1,-.35),'blackmatt','#202122',n=16,name='oil filter')
        k.lathe([(.022,0),(.022,.020),(.017,.022),(.016,.017),(.008,.017),(0,.018)],(.126,-.040,.292),(1,0,0),'black','#1f2021',n=18,name='oil filler')
        k.ring([(.0235,.0),(.0235,.012),(.020,.013),(.020,0)],(.130,-.040,.292),(1,0,0),'steel','#8a8c8d',n=18,name='filler ring')
    for s in(1,-1):
        cl=[(-.001 if a==0 else a,b) for a,b in CLU];x0=.126
        back=[(a+(a-.07)*.045,b+(b-.35)*.045) for a,b in CLU]
        k.dome(back,[(1,0),(1,.026),(.97,.028)] if not L else [(1,0),(1,.026),(.9,.027),(0,.027)],lambda a,b,h:V3(s*(x0+h),a,b),'blackcast','#1d1e1f',n=None if not L else 22,name='cover joint',smooth=30)
        k.dome(spline(CLU,3,True),[(1,0),(1,.026),(.980,.036),(.90,.0485),(.72,.0585),(.40,.0642),(0,.0655)],lambda a,b,h:V3(s*(x0+.022+h),a,b),'chrome',CHR,n=35,name='engine cover',smooth=60)
        k.dome(spline(GBX,2,True),[(1,0),(1,.024),(.975,.034),(.87,.046),(.62,.0535),(0,.057)],lambda a,b,h:V3(s*(x0-.004+h),a,b),'chrome',CHR,n=27,name='gearbox cover',smooth=60)
        if not L:
            for a,b in[CLU[i] for i in(0,2,4,6,8,10,12,14,16,18,20)]:
                c=np.array([.07,.35]);v=np.array([a,b]);q=v-(v-c)/np.linalg.norm(v-c)*.0005
                k.lathe([(.0088,0),(.0088,.028),(0,.0265)],(s*(x0+.022),*q),(s,0,0),'chrome',BOLTC,n=9,name='cover lug',smooth=35,closed=False);0
            for a,b in[GBX[i] for i in(2,5,8,10,14)]:
                c=np.array([-.175,.373]);v=np.array([a,b]);q=v+(c-v)/np.linalg.norm(v-c)*.004
                k.lathe([(.0088,0),(.0088,.030),(0,.0285)],(s*(x0-.004),*q),(s,0,0),'chrome',BOLTC,n=9,name='cover lug',smooth=35,closed=False);0
            # three-cornered badge: rim and face, laid on the dome
            c=np.array([.0715,.3485]);h0=x0+.022+.0610
            k.plate([(-.0275,.0190),(-.0225,.0215),(.0225,.0215),(.0275,.0190),(.0030,-.0270),(-.0030,-.0270)],h0-.006,h0+.0055,lambda a,b,h:V3(s*h,c[0]+a,c[1]+b),'chrome',CHR,bevel=.001,name='engine badge')
            q=[(-.0255,.0195),(.0255,.0195),(0,-.0265)];V=[V3(s*(h0+.0059),c[0]+(a if s>0 else -a),c[1]+b) for a,b in q];uvs=[TX.uv('tri',(a+.0315)/.063,(b+.0315)/.0630+.06) for a,b in q]
            k.raw(V,[(0,2,1)],'chrome',WHITE,uv=np.array(uvs),closed=False,name='decal engine badge');flipside(k,s)
    # cylinders: core and black fins, bright-edged head fins
    k.box((0,.0815,.505),(.262,.136,.130),'blackmatt','#131415',name='cylinder core')
    n=8 if not L else 3
    for i in range(n):
        z=.457+i*(.0745/(n-1));finplate(k,(0,.0815),(.290,.164) if i else (.270,.150),z,.0028 if not L else .006,'blackmatt','#191a1b','#232425')
    n=7 if not L else 4
    for i in range(n):
        z=.5385+i*(.0615/(n-1));finplate(k,(0,.0885),(.312,.180),z,.0036 if not L else .007,'blackmatt','#191a1b','#dadbdb',bright=True)
    k.box((0,.0885,.570),(.270,.150,.074),'blackmatt','#101112',name='head core')
    # cam box: two round lobes across the machine
    for y0,w in((.0375,.052),(.1430,.052)):
        lp=[(-w,.603),(-w,.640)]+[(w*np.cos(a),.6455+.0585*np.sin(a)) for a in np.linspace(np.pi*.97,np.pi*.03,8 if not L else 4)]+[(w,.640),(w,.603)]
        lp=[(y0+a,b) for a,b in lp];X=.138
        pr=[(-X,.50),(-X+.004,.76),(-X+.013,.91),(-X+.030,1.),(X-.030,1.),(X-.013,.91),(X-.004,.76),(X,.50)] if not L else[(-X,.6),(-X+.02,.95),(X-.02,.95),(X,.6)]
        c=np.array([y0,.640]);O=[[(x,c[0]+(a-c[0])*max(f,.02),c[1]+(b-c[1])*max(f,.02)) for a,b in lp] for x,f in pr];k.grid(O,'blackmatt','#1c1d1e',smooth=50,name='cam cover')
        if not L:
            for s in(1,-1):
                k.grid([[(s*x,y0+a*q,b) for a,b in((-.0535,.6165),(.0535,.6165),(.0535,.6205),(-.0535,.6205))] for x,q in((.0,1),(.128,1),(.1395,.80))],'blackmatt','#2a2b2c',smooth=20,name='cam cover seam')
    if not L:
        for s in(1,-1):
            k.lathe([(.0085,0),(.0085,.036),(.0065,.040),(.0065,.052),(0,.053)],(s*.105,.0905,.606),(0,0,1),'chrome',CHR,n=9,name='plug tube')
            k.tube(fillet([(s*.105,.0905,.656),(s*.105,.0905,.695),(s*.06,.06,.712),(s*.02,-.03,.716)],.03,4),.0035,'rubber',RUB,n=5,name='plug lead')
            k.tube(fillet([(s*.128,.158,.622),(s*.130,.205,.628),(s*.105,.275,.655),(s*.062,.335,.672)],.06,5),.0085,'cast','#b9babb',n=8,name='air pipe');k.ball((s*.128,.150,.621),.0125,'cast','#c4c5c6',n=8,name='air pipe union')
            k.tube(fillet([(s*.118,-.014,.545),(s*.122,-.022,.500),(s*.128,-.030,.440)],.05,4),.004,'steel','#8d8f90',n=6,name='oil pipe')
            for y in(.012,.150):k.tube([(s*.112,y,.440),(s*.112,y,.538)],.0065,'blackmatt','#1a1b1c',n=6,name='cylinder stud')
    injection(k)
def finplate(k,c,sz,z,t,slot,col,edge,bright=False):
    x,y=sz[0]/2,sz[1]/2;b=.014
    q=[(x,y-b),(x-b*.3,y-b*.3),(x-b,y),(b-x,y),(b*.3-x,y-b*.3),(-x,y-b),(-x,b-y),(b*.3-x,b*.3-y),(b-x,-y),(x-b,-y),(x-b*.3,b*.3-y),(x,b-y)] if not k.lod else[(x,y),(-x,y),(-x,-y),(x,-y)]
    q=[(c[0]+a,c[1]+d) for a,d in q];n=len(q)
    k.grid([[(a,d,h) for a,d in q] for h in(z-t/2,z+t/2)],'cast' if bright else slot,edge,caps=(0,0),closed=False,smooth=50,name='fin edge',group='fin')
    V=[(a,d,h) for h in(z-t/2,z+t/2) for a,d in q];F=[(0,j+1,j) for j in range(1,n-1)]+[(n,n+j,n+j+1) for j in range(1,n-1)];k.raw(V,F,slot,col,closed=False,name='fin face',group='fin')
def injection(k):
    """Throttle bodies dressed as carburettors, one per cylinder."""
    L=k.lod;c='#a7a9aa'
    for s in(1,-1):
        x=s*.084;z=.598
        k.lathe([(.027,.002),(.027,.010),(.0235,.013),(.0235,.050),(.026,.052),(.026,.060)],(x,-.178,z-.004),(0,1,.06),'cast',c,n=16,name='throttle body')
        k.lathe([(.0275,.001),(.0275,.030)],(x,-.118,z),(0,1,.02),'rubber','#202122',n=16,name='intake rubber')
        k.lathe([(.024,0),(.024,.020),(.021,.030),(.021,.059),(.030,.061),(.030,.068)],(x,-.089,z),(0,1,-.10),'cast',c,n=16,name='manifold')
        k.lathe([(.032,.002),(.032,.032)],(x,-.210,z-.006),(0,1,.05),'rubber','#1c1d1e',n=16,name='airbox rubber')
        k.lathe([(.022,-.028),(.022,.030),(.030,.033),(.030,.043)],(x+s*.004,-.140,z),(0,0,1),'cast',c,n=16,name='dash pot')
        k.lathe([(.030,0),(.031,.005),(.024,.013),(.0185,.017),(.0165,.027),(0,.0335)],(x+s*.004,-.140,z+.043),(0,0,1),'chrome',CHR,n=16,name='dash pot cap')
        k.box((x+s*.005,-.141,z-.045),(.050,.058,.040),'cast','#9b9d9e',bevel=.006,name='float bowl')
        if L:continue
        k.box((x+s*.004,-.141,z-.0245),(.052,.058,.006),'cast',c,name='bowl flange');k.lathe([(.007,0),(.007,.012),(.004,.014),(0,.014)],(x+s*.004,-.141,z-.062),(0,0,-1),'blackmatt','#2a2b2c',n=8,name='bowl drain')
        k.ring([(.0270,0),(.0290,.001),(.0290,.006),(.0270,.007)],(x,-.108,z),(0,1,0),'steel','#c5c6c7',n=11,name='hose clip')
        k.lathe([(.014,0),(.014,.008),(.009,.010),(.009,.017),(0,.018)],(x+s*.0225,-.137,z+.004),(s,0,0),'cast','#b6b8b9',n=10,name='throttle shaft')
        k.box((x+s*.030,-.160,z+.018),(.006,.012,.050),'steel',STEEL,name='throttle link');k.lathe([(.006,0),(.006,.010),(0,.011)],(x+s*.0225,-.118,z-.018),(s,0,0),'steel',STEEL,n=7,name='mixture screw')
    k.box((0,-.140,.620),(.13,.012,.012),'steel',STEEL,name='body link')
def rod(k,P,r,name='frame tube',n=10,rad=.05,c=BLK,slot='black',m=3):k.tube(fillet(P,rad,m),r,slot,c,n=n,name=name)
def chassis(k):
    k.part='body';L=k.lod
    axis=lambda z:V3(0,SP[1]-z*np.tan(RAKE),z)
    k.tube([axis(.790),axis(.925)],.029,'black',BLK,n=14,name='steering head')
    rod(k,[axis(.885)+V3(0,-.02,0),(0,.16,.882),(0,-.13,.752),(0,-.24,.728)],.0235,'backbone')
    for s in(1,-1):
        rod(k,[(s*.018,.415,.822),(s*.050,.362,.690),(s*.082,.262,.420),(s*.098,.205,.205),(s*.104,.10,.176),(s*.104,-.235,.176),(s*.110,-.315,.232),(s*.112,-.350,.345),(s*.112,-.420,.505),(s*.112,-.505,.640),(s*.110,-.60,.690),(s*.106,-.88,.702)],.0155,'cradle tube',10,[.10,.2,.06,.05,.06,.05,.1,.1,.08,.1])
        rod(k,[(s*.034,.372,.764),(s*.078,.235,.665),(s*.092,.198,.645)],.0125,'head brace',8);rod(k,[(s*.092,.198,.640),(s*.060,.225,.730),(s*.030,.250,.842)],.0105,'head stay',8)
        rod(k,[(s*.02,-.20,.735),(s*.102,-.30,.706),(s*.110,-.55,.690)],.014,'seat rail',8)
        k.plate([(-.338,.250),(-.262,.240),(-.246,.300),(-.268,.392),(-.322,.400),(-.352,.330)],.104,.132,sx(s),'black',BLK,bevel=.004 if not L else 0,name='pivot plate');k.lathe([(.016,0),(.016,.007),(.009,.008),(.008,.003),(0,.003)],(s*.132,-.300,.318),(s,0,0),'steel',STEEL,n=12,name='pivot bolt')
        if not L:k.bolt((s*.132,-.318,.374),(s,0,0),.0085,.007);k.bolt((s*.132,-.288,.278),(s,0,0),.0085,.007)
        # shock top mount
        k.lathe([(.013,0),(.013,.030),(.009,.032),(0,.032)],(s*.112,-.588,.672),(s,0,0),'black',BLK,n=9,name='shock top stud')
        # foot pegs
        k.plate([(-.300,.300),(-.262,.300),(-.212,.283),(-.212,.258),(-.240,.252),(-.300,.268)],.132,.142,sx(s),'black',BLK,name='peg bracket')
        q=V3(s*.150,-.232,.271);k.box(q,(.026,.034,.030),'black',BLK,bevel=.004,name='peg joint');k.tube([q+V3(s*.010,0,0),q+V3(s*.018,0,.001),q+V3(s*.098,0,.004),q+V3(s*.102,0,.004)],[.009,.0135,.0135,.010],'rubber',WHITE,n=12,name='foot peg');peguv(k.P[-1],q,V3(s*.098,0,.004))
        # side covers
        SC=[(-.356,.6655),(-.27,.669),(-.212,.6685),(-.188,.655),(-.1775,.625),(-.176,.57),(-.1795,.512),(-.196,.476),(-.232,.457),(-.275,.4525),(-.328,.467),(-.360,.500),(-.382,.555),(-.386,.61),(-.377,.648)]
        k.dome(spline(SC,3,True),[(1,-.010),(1,.006),(.988,.015),(.945,.0225),(.78,.0285),(0,.0315)],lambda a,b,h:V3(s*(.132+h),a,b),'paint',WHITE,n=34,name='side cover',smooth=60)
        q=TX.COVER;setuv(k.P[-1],'coverR' if s>0 else 'coverL',(lambda V:((V[:,1]-q[0])/(q[1]-q[0]),(V[:,2]-q[2])/(q[3]-q[2]))) if s>0 else (lambda V:((q[1]-V[:,1])/(q[1]-q[0]),(V[:,2]-q[2])/(q[3]-q[2]))))
        if not L:k.bolt((s*.150,-.322,.459),(s,0,0),.007,.005);k.plate([(-.178,.680),(-.198,.700),(-.215,.695),(-.205,.672)],.110,.114,sx(s),'steel',STEEL,name='seat tab');k.bolt((s*.114,-.196,.688),(s,0,0),.006,.004)
    k.box((0,-.275,.572),(.236,.165,.200),'blackmatt','#161718',name='airbox');k.box((0,-.44,.60),(.19,.16,.16),'blackmatt','#131415',name='battery box')
    # regulator under the head, oil cooler between the front tubes, horn
    M=lambda o,u,n:(lambda a,b,h:o+V3(a,0,0)+u*b+n*h);u=unit(V3(0,-.45,1));n=unit(V3(0,1,.45))
    k.box((0,.327,.752),(.120,.030,.105),'blackmatt','#1b1c1d',R=np.stack([V3(1,0,0),n,u],1),name='regulator')
    if not L:
        for i in range(5):k.box(V3(0,.327,.752)+n*.021+u*(-.040+i*.020),(.112,.014,.006),'blackmatt','#1f2021',R=np.stack([V3(1,0,0),n,u],1),name='regulator fin')
    u=unit(V3(0,.37,1));n=unit(V3(0,1,-.37));o=V3(0,.305,.545);p=k.box(o,(.128,.030,.150),'blackmatt',WHITE,R=np.stack([V3(1,0,0),n,u],1),name='oil cooler');setuv(p,'cooler',lambda V:((V[:,0]+.064)/.128,((V-o)@u)/.15+.5))
    h=V3(.030,.384,.660);n=unit(V3(0,1,-.12))
    k.lathe([(.020,-.030),(.030,-.026),(.036,-.010),(.0425,-.004),(.0435,.002),(.0405,.006),(.034,.007)],h,n,'blackmatt','#1a1b1c',n=20,name='horn body');k.lathe([(.034,.0055),(.033,.010),(.022,.0125),(.013,.0095),(.011,.0135),(.006,.0145),(0,.0145)],h,n,'chrome',CHR,n=20,name='horn face')
    k.box((0,.345,.676),(.10,.060,.010),'black',BLK,name='horn bracket')
    if not L:
        # brake pedal (right), gear lever (left), rear master cylinder, wiring under the tank
        k.tube(fillet([(.150,-.200,.252),(.182,-.176,.252),(.196,-.110,.262),(.198,-.050,.283)],.04,4),.0125,'polish','#bfc1c2',n=9,name='brake pedal',flat=.55);k.box((.200,-.040,.2865),(.032,.036,.012),'polish','#bfc1c2',name='brake pad')
        k.tube(fillet([(-.140,-.205,.262),(-.160,-.18,.258),(-.168,-.075,.268),(-.180,-.066,.268)],.02,4),.0065,'cast','#a9abac',n=7,name='gear lever');k.tube([(-.176,-.066,.268),(-.232,-.064,.269)],.0095,'rubber',WHITE,n=9,name='gear lever rubber');peguv(k.P[-1],V3(-.176,-.066,.268),V3(-.056,.002,.001))
        k.lathe([(.012,0),(.012,.045),(.016,.047),(.016,.075),(.013,.078),(0,.078)],(.126,-.362,.352),(0,-.30,1),'blackmatt','#202122',n=10,name='rear master cylinder')
        k.tube(fillet([(.03,-.09,.708),(.05,.02,.712),(-.03,.12,.710),(.04,.22,.700),(.03,.31,.735)],.05,4),.005,'rubber','#4a1216',n=5,name='loom');k.tube(fillet([(-.06,-.18,.62),(-.08,-.02,.700),(-.05,.20,.704),(-.03,.33,.80)],.05,4),.0045,'rubber',RUB,n=5,name='throttle cable')
        for s in(1,-1):k.tube(fillet([(s*.055,-.15,.700),(s*.095,-.06,.672),(s*.088,.0,.640)],.04,3),.010,'blackmatt','#1c1d1e',n=5,name='head steady',flat=.4)
        k.lathe([(.014,0),(.014,.03),(0,.031)],(-.10,.352,.866),(-1,0,0),'steel',STEEL,n=10,name='ignition lock');k.box((-.075,.352,.866),(.06,.02,.02),'black',BLK,name='lock bracket')
def swingarm(k):
    k.part='swingarm';L=k.lod
    for s in(1,-1):
        O=[]
        for y,z,x,h,w in((-.300,.318,.088,.044,.030),(-.36,.319,.094,.046,.030),(-.60,.320,.104,.042,.028),(-.715,.320,.106,.038,.026),(-.795,.320,.106,.036,.022))[::4 if L else 1]:
            b=.006;O.append([(s*x+a,y,z+c) for a,c in((w/2,h/2),(-w/2,h/2),(-w/2,-h/2),(w/2,-h/2))] if L else [(s*x+a,y,z+c) for a,c in((w/2,h/2-b),(w/2-b,h/2),(b-w/2,h/2),(-w/2,h/2-b),(-w/2,b-h/2),(b-w/2,-h/2),(w/2-b,-h/2),(w/2,b-h/2))])
        k.grid(O,'black',BLK,smooth=30,name='swinging arm')
        k.lathe([(.0135,0),(.0135,.010),(.0115,.012),(.006,.012),(.006,.006),(0,.006)],(s*.117,YR,RR),(s,0,0),'steel',STEEL,n=6 if not L else 6,smooth=25,name='axle nut')
        if not L:k.box((s*.118,-.800,.320),(.003,.03,.030),'steel',STEEL,name='chain adjuster');k.tube([(s*.106,-.795,.320),(s*.106,-.828,.320)],.004,'steel',STEEL,n=6,name='adjuster bolt')
        k.box((s*.124,-.716,.349),(.030,.030,.034),'black',BLK,name='shock lug')
    k.tube([(-.104,-.300,.318),(.104,-.300,.318)],.024,'black',BLK,n=12,name='pivot tube');k.tube([(-.100,-.385,.319),(.100,-.385,.319)],.020,'black',BLK,n=8,name='arm cross tube')
    k.tube([(-.106,YR,RR),(.106,YR,RR)],.0095,'steel',STEEL,n=8,name='rear axle')
    # chain guard: sheet over the upper run
    g=[(-.360,.402),(-.50,.412),(-.62,.428),(-.70,.447),(-.755,.456),(-.81,.450),(-.85,.434),(-.835,.418),(-.78,.430),(-.72,.424),(-.62,.402),(-.50,.388),(-.360,.380)]
    k.plate(g,.103,.106,sx(-1),'blackmatt','#242526',name='chain guard');U=g[:7]
    if not L:k.grid([[(x,y+dy,z+dz) for x,dy,dz in((-.106,0,0),(-.070,0,.002),(-.070,0,-.001),(-.106,0,-.003))] for y,z in U],'blackmatt','#242526',smooth=30,name='chain guard top')
    P=lambda r,a:(YR+r*np.cos(np.radians(a)),RR+r*np.sin(np.radians(a)));k.plate([P(.150,a) for a in np.linspace(84,160,9 if not L else 4)]+[P(.140,166),P(.118,164)]+[P(.102,a) for a in np.linspace(150,84,6 if not L else 3)],.088,.093,sx(1),'blackmatt','#222324',name='disc guard')
    # rear caliper and its hose
    k.box((.082,-.662,.392),(.036,.085,.052),'blackcast','#222324',bevel=.009,R=rotm((1,0,0),.35),name='rear caliper');k.box((.066,-.690,.36),(.010,.060,.060),'black',BLK,name='caliper hanger')
    if not L:k.bolt((.100,-.640,.402),(1,0,0),.007,.005);k.bolt((.100,-.684,.386),(1,0,0),.007,.005);k.tube(fillet([(.088,-.625,.402),(.110,-.55,.372),(.112,-.42,.350),(.115,-.345,.350)],.04,4),.0035,'rubber',RUB,n=5,name='rear hose')
def shocks(k):
    k.part='body';L=k.lod
    for s in(1,-1):
        a,b=V3(s*.140,-.588,.672),V3(s*.142,-.716,.352);d=unit(b-a);T=np.linalg.norm(b-a)
        for p in(a,b):k.lathe([(.0155,-.013),(.017,.009),(.012,.013),(0,.013)],p,(s,0,0),'black',BLK,n=11,name='shock eye')
        k.bolt(a+V3(s*.013,0,0),(s,0,0),.0095,.008);k.bolt(b+V3(s*.013,0,0),(s,0,0),.0095,.008)
        k.lathe([(.012,.012),(.0275,.019),(.0285,.076),(.0265,.078)],a,d,'chrome',CHR,n=18,name='shock top cover')
        k.lathe([(.017,.074),(.017,.200),(.0205,.202),(.0205,T-.022),(.012,T-.012)],a,d,'blackmatt','#1b1c1d',n=12,name='shock body')
        k.spring(a+d*.077,b-d*.050,.0245,.0038,8,'black','#26282a',n=4,per=6,name='shock spring')
        k.lathe([(.0205,0),(.030,.002),(.030,.013),(.0205,.018)],b-d*.052,d,'steel','#8e9091',n=16,name='preload ring')
def chain(k):
    k.part='swingarm';L=k.lod;x=-.090;c1,r1,c2,r2=V3(x,-.232,.322),.0475,V3(x,YR,RR),.1085
    # outline: tangents of the two sprockets
    A=np.arctan2(c2[2]-c1[2],c2[1]-c1[1]);D=np.linalg.norm(c2-c1);g=np.arccos((r1-r2)/D);P=[]
    pt=lambda c,r,a:V3(x,c[1]+r*np.cos(a),c[2]+r*np.sin(a))
    P=[pt(c1,r1,a) for a in np.linspace(A+g-2*np.pi+0,A-g,9)][::1];Q=[pt(c2,r2,a) for a in np.linspace(A-g,A+g,17)]
    up,lo=(P+Q),None;sag=[];loop=np.array(P+Q);n=104 if not L else 10
    if not L:
        s=np.linalg.norm(np.roll(loop,-1,0)-loop,axis=1);n=int(round(s.sum()/.015875/2));n+=n%2
    J=resample(loop,n);low=(J[:,2]<.30)&(J[:,1]>-.70)&(J[:,1]<-.26);J[low,2]-=.014*np.sin(np.pi*(J[low,1]+.70)/.44)
    if L:k.grid([[(p[0]+a,p[1]+b*q[0],p[2]+b*q[1]) for a,b in((.008,-.005),(.008,.005),(-.008,.005),(-.008,-.005))] for p,q in((p,unit(p[1:]-J.mean(0)[1:])) for p in J)],'steel','#5a5955',ring=True,smooth=30,name='chain');return
    for i in range(n):
        a,b=J[i],J[(i+1)%n];d=unit(b-a);u=np.cross(d,(1,0,0));w=.0085 if i%2 else .0062;h=.0062
        k.grid([[a*(1-t)+b*t+V3(p,0,0)+u*q for p,q in((w,-h),(w,h),(-w,h),(-w,-h))] for t in(-.14,1.14)],'steel','#77746c' if i%2 else '#5d5a53',smooth=15,name='chain link')
    k.lathe([(.010,-.004),(.046,-.004),(.046,.004),(.010,.004)],c1,(1,0,0),'steel','#77797a',n=18,name='front sprocket')
FOLD,DOWN=unit(V3(-.14,-1.,.02)),unit(V3(-.80,.16,-.58));SPIV=V3(-.112,.010,.186)
def sidestand(k):
    """Drawn folded; turn about its axis by the angle in the metadata to put it down."""
    k.part='sidestand';d=FOLD;p=SPIV;w=np.cross(d,np.cross(FOLD,DOWN));e=p+d*.262
    k.box(p,(.020,.034,.034),'black',BLK,name='stand joint');k.tube([p,p+d*.13,e],[.0125,.011,.0095],'black',BLK,n=8,name='stand leg')
    u=unit(np.cross(FOLD,DOWN));f=unit(rotm(u,-ANG)@V3(1,0,0));g=np.cross(d,f)
    foot=rotm(u,-ANG);G=np.stack([foot@V3(1,0,0),foot@V3(0,1,0),foot@V3(0,0,1)],1);GR=rotm((0,1,0),0)
    k.box(e,(.050,.062,.007),'black',BLK,R=G@rotm((0,1,0),LEAN),bevel=.002,name='stand foot')
    q=p+d*.16;t=G@unit(V3(-.55,.75,.18));k.tube([q,q+t*.085],.005,'black',BLK,n=6,name='stand tang')
    if not k.lod:k.tube([p+d*.02+V3(-.016,0,.004),p+d*.12+V3(-.014,0,.004)],.0055,'steel','#77797a',n=6,name='stand spring')
ANG=float(np.arccos(FOLD@DOWN));STFOOT=SPIV+DOWN*.262;LEAN=float(np.arctan2(STFOOT[2]-.0035,-STFOOT[0]))      # the foot then rests on the ground
def crashbar(k):
    k.part='crashbar'
    for s in(1,-1):
        P=[(s*.052,.386,.652),(s*.215,.380,.652),(s*.345,.352,.612),(s*.318,.290,.520),(s*.085,.262,.440)]
        k.tube(fillet(P,[.12,.055,.065],5),.0128,'chrome',CHR,n=11,lim=10,name='crash bar')
        k.lathe([(.019,-.012),(.019,.016),(.015,.019),(.013,.019)],(s*.064,.386,.652),(s,0,0),'chrome',CHR,n=12,name='crash bar clamp')
        q=V3(s*.086,.266,.436);k.box(q,(.040,.044,.050),'chrome',CHR,bevel=.008,name='crash bar lower clamp');k.bolt(q+V3(s*.020,.006,-.010),(s,0,0),.0085,.007);k.bolt(V3(s*.076,.386,.672),(s,0,0),.006,.005)
def fork(k):
    k.part='fork';L=k.lod;d=SAX
    for s in(1,-1):
        X=s*.097;at=lambda z:V3(X,fy(z),z)
        a=at(.331)
        k.lathe([(.0250,-.036),(.0265,-.030),(.0262,.10),(.0255,.255),(.0350,.293),(.0365,.327)],a,d,'black',BLK,n=18,name='fork slider')
        k.box(a+d*(-.006)+V3(s*.004,0,0),(.046,.050,.066),'black',BLK,R=np.stack([V3(1,0,0),np.cross(d,V3(1,0,0)),d],1),bevel=.007,name='axle lug')
        k.lathe([(.0125,0),(.0125,.012),(.0115,.014),(.0068,.014),(.0065,.004),(0,.004)],a+V3(s*.027,0,0),(s,0,0),'steel','#c6c3b6',n=6 if L else 12,smooth=30,name='axle end')
        # gaiter: eleven folds
        g0,g1=.327,.488;N=8;pr=[(.034,g0),(.0385,g0+.002),(.0385,g0+.010)]
        for i in range(N):
            h=g0+.012+(g1-g0-.022)*i/N;q=(g1-g0-.022)/N;pr+=[(.0345,h),(.0452-.0003*i,h+q*.5)]
        pr+=[(.0345,g1-.010),(.036,g1-.006),(.036,g1)]
        if L:pr=[(.033,g0),(.039,g0+.02),(.037,g1-.02),(.033,g1)];l0=k.lod;k.lod=0;k.lathe(pr,a,d,'rubber','#19191a',n=8,name='gaiter');k.lod=l0
        else:k.lathe(pr,a,d,'rubber','#1a1a1b',n=16,smooth=30,name='gaiter')
        k.lathe([(.030,g1-.002),(.0345,g1),(.0345,g1+.006),(.0322,g1+.012),(.0315,.701),(.0225,.705),(.0220,.724),(0,.728)],a,d,'black',BLK,n=18,name='fork shroud')
        # amber reflector in its black holder
        o=at(.468)+V3(s*.026,0,0);v=np.cross(V3(1,0,0),d)*1.;M=lambda aa,bb,h:o+v*aa+d*bb+V3(s*h,0,0);ov=[(.0125*np.cos(t),(.030 if np.sin(t)>0 else -.030)+.0125*np.sin(t)) for t in np.linspace(0,2*np.pi,13 if not L else 7)[:-1]]
        k.plate([(p*1.18,q*1.05) for p,q in ov],-.004,.0045,M,'blackmatt',MAT,name='reflector holder');p=k.plate(ov,.0045,.0085,M,'amber',WHITE,bevel=.0012 if not L else 0,name='side reflector');setuv(p,'reflex',lambda V:(((V-o)@v)/.026+.5,((V-o)@d)/.086+.5))
        # lamp ears
        k.plate([(-.020,.925),(.022,.955),(.075,.963),(.095,.950),(.096,.925),(.076,.908),(.030,.898),(-.006,.872)],0,.010,lambda b,c,h,s=s:V3(s*(.094+h+.010*np.clip((b-.03)/.06,0,1)),fy(.92)+b,c),'black',BLK,bevel=.002 if not L else 0,name='lamp ear')
        k.lathe([(.013,0),(.013,.004),(.009,.006),(0,.006)],(s*.114,fy(.92)+.078,.936),(s,0,0),'steel',STEEL,n=10,name='lamp bolt');k.bolt((s*.119,fy(.92)+.078,.936),(s,0,0),.0075,.006)
        k.lathe([(.012,0),(.012,.012),(.010,.018),(.0075,.019),(.0072,.070)],(s*.108,fy(.92)+.040,.934),(s,0,0),'chrome',CHR,n=10,name='indicator stalk');indicator(k,V3(s*.200,fy(.92)-.004,.936),1)
    # yokes
    for z,t,nm in((.952,.026,'top yoke'),(.765,.034,'lower yoke')):
        z0=z;c=V3(0,SP[1]-z*np.tan(RAKE),z);f=V3(0,fy(z),z);v=np.cross(V3(1,0,0),d);w=(f-c)@(-v);F=-v
        w=(f-c)-((f-c)@d)*d;wl=np.linalg.norm(w);F=w/wl
        sh=[(-.030,-.036),(.030,-.036),(.060,-.010),(.128,wl-.026),(.134,wl),(.126,wl+.026),(.097,wl+.036),(.066,wl+.026),(.040,wl-.006),(-.040,wl-.006),(-.066,wl+.026),(-.097,wl+.036),(-.126,wl+.026),(-.134,wl),(-.128,wl-.026),(-.060,-.010)]
        k.plate(sh,-t/2,t/2,lambda a,b,h:c+V3(a,0,0)+F*b+d*h,'black',BLK,bevel=.004 if not L else 0,name=nm)
        if not L:
            for s in(1,-1):k.bolt(c+V3(s*.076,0,0)+F*(wl-.038)*1.,unit(-F+V3(s*.3,0,0)),.007,.008)
    c=V3(0,SP[1]-.952*np.tan(RAKE),.952)+d*.013;k.lathe([(.019,0),(.019,.012),(.016,.016),(.008,.016),(.008,.008),(0,.008)],c,d,'chrome',CHR,n=6 if L else 12,smooth=30,name='steering nut')
    k.tube([V3(0,SP[1]-.75*np.tan(RAKE),.75),V3(0,SP[1]-.955*np.tan(RAKE),.955)],.016,'black',BLK,n=8,name='steering stem')
    # caliper behind the left leg
    v=np.cross(V3(1,0,0),d);o=V3(-.067,YF-.118,.372);R=np.stack([V3(1,0,0),unit(V3(0,.55,-1.)),unit(V3(0,1.,.55))],1)
    R=rotm((1,0,0),.30)
    k.box(o+V3(-.022,0,0),(.034,.050,.098),'blackcast','#232425',R=R,bevel=.010,name='caliper outer');k.box(o+V3(.020,0,0),(.024,.046,.084),'blackcast','#232425',R=R,bevel=.008,name='caliper inner');k.box(o+V3(0,-.018,0),(.060,.016,.070),'blackcast','#262728',R=R,bevel=.004,name='caliper bridge')
    k.box((-.088,YF-.070,.395),(.012,.090,.040),'black',BLK,R=rotm((1,0,0),-.35),name='caliper lug')
    if not L:
        for q in(-.024,.024):k.lathe([(.0145,0),(.0145,.005),(.011,.007),(0,.007)],o+V3(-.039,0,0)+R@V3(0,0,q),(-1,0,0),'blackcast','#303132',n=12,name='piston cover')
        k.bolt(o+V3(-.030,.045,.040),(-1,0,0),.008,.007);k.bolt(o+V3(-.030,.055,-.008),(-1,0,0),.008,.007)
        k.tube(fillet([(-.090,YF-.13,.420),(-.108,YF-.16,.50),(-.108,.53,.63),(-.060,.44,.77),(.02,.42,.90),(.10,.41,1.02),(.215,.345,1.115),(.245,.300,1.085)],[.05,.08,.1,.1,.1,.06],4),.0036,'rubber',RUB,n=6,name='brake hose')
def headlamp(k):
    k.part='fork';L=k.lod;o=V3(0,.482,.936)
    pr=[(0,0),(.022,.002),(.046,.010),(.068,.026),(.084,.050),(.0925,.080),(.0945,.098),(.1010,.103),(.1030,.112),(.1010,.122),(.0950,.1295),(.0905,.126),(.0840,.108),(.0700,.080),(.0420,.057),(0,.048)]
    if L:pr=[pr[i] for i in(0,3,5,8,11,13,15)];l0=k.lod;k.lod=0;k.lathe(pr,o,(0,1,0),'chrome',CHR,n=16,name='headlamp');k.lod=l0
    else:k.lathe(pr,o,(0,1,0),'chrome',CHR,n=27,name='headlamp',smooth=38)
    k.lathe([(.0900,.1235),(.0905,.126),(.0800,.1310),(.0560,.1360),(.0280,.1385),(0,.1392)],o,(0,1,0),'glass','#f4f6f6',n=28,name='headlamp glass',smooth=60);lensuv(k.P[-1],'lens',0)
    k.lathe([(.009,.048),(.009,.082),(.006,.088),(0,.089)],o,(0,1,0),'glass','#fff6dc',n=10,name='bulb')
    if not L:
        k.lathe([(.013,.095),(.013,.104),(.010,.108),(0,.109)],o,(0,1,0),'chrome',CHR,n=12,name='bulb shade');k.box(o+V3(0,.112,-.1015),(.014,.014,.010),'chrome',CHR,name='rim screw')
        k.lathe([(.006,0),(.006,.003),(0,.0035)],o+V3(.030,.060,.079),(0,-.35,1),'red_lens','#1c5bb0',n=8,name='high beam lamp')
CN=unit(V3(0,-.76,.65))
def clocks(k):
    k.part='fork';L=k.lod
    for s,reg in((-1,'clockS'),(1,'clockT')):
        o=V3(s*.0530,.4930,1.0330);d=CN;u=V3(1,0,0);v=np.cross(d,u)
        k.lathe([(0,0),(.034,0),(.040,.004),(.0425,.012),(.0470,.058),(.0485,.062)],o,d,'blackmatt','#1b1c1d',n=24,name='clock case',smooth=40)
        k.ring([(.0485,.060),(.0500,.062),(.0500,.070),(.0480,.0735),(.0435,.0740),(.0430,.060)] if not L else [(.050,.060),(.049,.073),(.043,.068)],o,d,'chrome',CHR,n=22,name='clock rim',smooth=40)
        n=k.seg(24,8);T=np.arange(n)*2*np.pi/n;c=o+d*.0665;p=k.raw([c+.0435*(np.cos(t)*u+np.sin(t)*v) for t in T],[(0,i,i+1) for i in range(1,n-1)],'face',WHITE,closed=False,name='clock face');setuv(p,reg,lambda V:(((V-c)@u)/.0885+.5,((V-c)@v)/.0885+.5))
        if (np.cross(p['V'][1]-p['V'][0],p['V'][2]-p['V'][0])@d)<0:p['F']=p['F'][:,::-1];p['uv']=p['uv'][:,::-1]
        if not L:
            k.part='needle_speed' if s<0 else 'needle_rev';a=np.radians(225);w=np.cos(a)*u+np.sin(a)*v;q=np.cross(d,w);b=c+d*.0022
            k.raw([b-w*.008-q*.0016,b-w*.008+q*.0016,b+w*.034+q*.0006,b+w*.034-q*.0006]+[x+d*.0010 for x in(b-w*.008-q*.0016,b-w*.008+q*.0016,b+w*.034+q*.0006,b+w*.034-q*.0006)],[(0,1,2),(0,2,3),(4,6,5),(4,7,6),(0,5,1),(0,4,5),(1,6,2),(1,5,6),(2,7,3),(2,6,7),(3,4,0),(3,7,4)],'face','#e2402c',smooth=10,name='needle');k.part='fork'
            k.lathe([(.0055,0),(.0055,.004),(.004,.005),(0,.005)],c+d*.0006,d,'blackmatt','#111111',n=10,name='needle boss')
            k.lathe([(.0432,.0705),(.0432,.0715),(0,.0722)],o,d,'glass','#f4f6f6',n=20,name='clock glass')
            for g in(.6,2.5,4.6):k.lathe([(.0035,0),(0,.0085)],o+.026*(np.cos(g)*u+np.sin(g)*v),-d,'steel',STEEL,n=5,name='clock stud')
        k.tube(fillet([o+d*.004+V3(-s*.010,0,-.002),o+V3(-s*.012,-.03,-.040),V3(s*.036,.385,.968)],.02,3),.007,'black',BLK,n=6,name='clock bracket')
    if not L:
        for x,c in((-.022,'#1d7a34'),(-.007,'#b07818'),(.008,'#1c5bb0'),(.022,'#a81f1a')):k.lathe([(.0045,0),(.0045,.003),(0,.004)],V3(x,.432,1.012),CN,'face',c,n=8,name='tell-tale')
        k.box(V3(0,.437,1.006),(.066,.026,.010),'blackmatt',MAT,R=np.stack([V3(1,0,0),np.cross(CN,V3(1,0,0)),CN],1),bevel=.002,name='tell-tale panel');k.tube(fillet([(-.05,.50,1.02),(-.06,.52,.90),(-.075,.56,.70),(-.055,.66,.45),(-.03,.735,.36)],.08,4),.003,'rubber',RUB,n=5,name='speedometer cable')
GA=V3(.215,.278,1.080);GB=V3(.365,.166,1.061);GD=unit(GB-GA)  # right grip line: from the perch to the bar end
def barpath(s):return fillet([(0,.362,1.006),(s*.062,.362,1.006),(s*.128,.346,1.082),GA*(s,1,1),GB*(s,1,1)],[.045,.06,.14],5)
def bars(k):
    k.part='fork';L=k.lod;A=barpath(-1)[::-1];B=barpath(1)
    k.tube(np.vstack([A,B[1:]]),.0111,'chrome',CHR,n=11,lim=5,name='handlebar')
    for s in(1,-1):
        k.box((s*.040,.366,.985),(.026,.036,.042),'black',BLK,name='bar clamp')
        if not L:k.bolt((s*.040,.352,1.006),(0,-.2,1),.0055,.006);k.bolt((s*.040,.380,1.006),(0,-.2,1),.0055,.006)
        a,b=GA*(s,1,1),GB*(s,1,1);d=unit(b-a);T=np.linalg.norm(b-a);G=a+d*.052
        k.part='throttle' if s>0 else 'fork';p=k.lathe([(.0125,0),(.0195,.001),(.0195,.006),(.0163,.008),(.0160,.110),(.0170,.114),(.0170,.120),(.0120,.121)],G,d,'rubber',WHITE,n=14,name='grip');peguv(p,G,d*.104)
        k.part='fork';k.lathe([(.0110,0),(.0165,.001),(.0168,.012),(.0150,.018),(.0080,.021),(0,.0215)],G+d*.1215,d,'chrome',CHR,n=14,name='bar end')
        # switch block, perch, lever, mirror
        R=np.stack([d,unit(np.cross((0,0,1),d)),np.cross(d,unit(np.cross((0,0,1),d)))],1)
        k.box(a+d*.031,(.038,.040,.048),'blackmatt','#1d1e1f',R=R,bevel=.008,name='switch block')
        f=unit(V3(s*d[1]*0+0,1,0)-d*d[1]);q=a+d*.002+f*.016;k.box(q,(.024,.040,.026),'cast','#8f9192' if s>0 else '#a7a9aa',R=R,name='lever perch')
        lv=fillet([q+f*.016+d*.006,q+f*.034+d*.040-V3(0,0,.012),q+f*.044+d*.115-V3(0,0,.034),q+f*.034+d*.168-V3(0,0,.040)],[.04,.08],4)
        k.tube(lv,np.linspace(.0072,.0050,len(lv)),'polish','#c3c5c6',n=7,name='lever',flat=.75);k.ball(lv[-1],.0085,'polish','#c3c5c6',n=8,name='lever ball')
        m0=a+d*.012+V3(0,.006,.012);C=V3(s*.335,.300,1.232);st=C+V3(-s*.006,.040,-.020)
        m0=a+d*.012+V3(0,.030,-.004);k.tube(fillet([m0,m0+V3(s*.004,.006,.018),st,C+V3(-s*.003,.030,.006),C+V3(0,.012,.002)],[.02,.016,.012],3),.0052,'chrome',CHR,n=8,name='mirror stem')
        n=unit(V3(-s*.20,-1,.08));k.lathe([(0,-.022),(.027,-.0185),(.0475,-.0075),(.0560,.0070),(.0545,.0115),(.0530,.0098)],C,n,'chrome',CHR,n=22,name='mirror shell');k.lathe([(.0532,.0088),(.0532,.0098),(0,.0100)],C,n,'mirror','#dfe5e8',n=22,name='mirror glass')
        if not L:
            k.box(a+d*.036+V3(0,0,.0245)-f*.004,(.012,.012,.006),'blackmatt','#8a1a16' if s>0 else '#2b2c2d',R=R,name='switch');k.box(a+d*.030-f*.022-V3(0,0,.004),(.016,.006,.010),'blackmatt','#303132',R=R,name='switch')
            c0=q+f*.012;end=V3(s*.055,.40,.86)
            if s<0:k.tube(fillet([c0,c0+V3(.06,.045,.0),V3(-.10,.43,1.01),V3(-.06,.41,.87),V3(-.055,.30,.72)],[.05,.08,.08],5),.0036,'rubber',RUB,n=6,name='clutch cable')
            else:
                k.lathe([(.0215,0),(.0215,.026),(.0232,.027),(.0232,.035),(.019,.038),(0,.038)],q+V3(-.012,.014,.012),(0,.06,1),'blackmatt','#1c1d1e',n=16,name='fluid reservoir')
                for e in(0,.010):k.tube(fillet([a+d*.030-V3(0,0,.022)-f*e,a+V3(-.045,.02+e,-.045),V3(.105,.40+e,1.005),V3(.050,.40,.86),V3(.03,.30,.75)],[.03,.08,.08],5),.0032,'rubber',RUB,n=6,name='throttle cable')
            k.tube(fillet([a+d*.026-V3(0,0,.024),a+V3(-s*.06,.022,-.030),V3(s*.10,.385,1.02),V3(s*.045,.395,.93)],[.03,.06],4),.0036,'rubber',RUB,n=5,name='switch wire')
            for P0 in(V3(s*.115,.3565,1.0545),):k.ring([(.0112,-.004),(.0150,-.004),(.0150,.004),(.0112,.004)],P0,unit(V3(s*.086,-.02,.08)),'blackmatt',MAT,n=6,name='cable tie')
