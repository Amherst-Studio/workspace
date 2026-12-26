"""Things of the bookshop and the library."""
import math,random
from lib import prop,Mesh,Sheet,shade,mix,shelf_z,PROPS
from core import P,bend,shelf,books,book_stack,open_book,hands
@prop()
def bookcase(m,w=1.0,h=2.1,d=.28,n=6,wood='#6b4526',seed=1,full=(1,1,1,1,1,1),step=1.5,sign=None,top=False):
    """A bookcase with its books, one model. sign: name in the room's sheet, over the top."""
    shelf(m,w,h,d,n,wood)
    for i,z in enumerate(shelf_z(h,n)):
        if full[i%len(full)]:q=Mesh();books(q,w-.06,(h-.08)/n-.03,d-.06,seed*10+i,full[i%len(full)],True,step);m.add(q,(0,-.005,z))
    if sign:a=(w-.1);k=min(a,.16*Sheet('sign').ratio(sign));m.box(-k/2-.01,k/2+.01,-d/2-.03,-d/2-.015,h+.03,h+.03+k/Sheet('sign').ratio(sign)+.02,'grain',shade(wood,.8));m.quad(-k/2,k/2,h+.04,h+.04+k/Sheet('sign').ratio(sign),-d/2-.0345,'sign','#ffffff',Sheet('sign')[sign])
    if top:
        for i in range(3):q=Mesh();book_stack(q,3+i,seed+i);m.add(q,(-w/2+.2+i*.3,0,h+.03))
@prop()
def book_table(m,w=1.6,d=.95,wood='#7d5231',seed=1,h=.76):
    """Display table: covers up, in piles and on little stands."""
    r=random.Random(seed);m.box(-w/2,w/2,-d/2,d/2,h-.04,h,'grain',wood,'',.006);m.box(-w/2+.1,w/2-.1,-d/2+.1,d/2-.1,.18,.21,'grain',shade(wood,.9))
    for a in(-1,1):
        for b in(-1,1):m.box(a*(w/2-.07)-.03,a*(w/2-.07)+.03,b*(d/2-.07)-.03,b*(d/2-.07)+.03,0,h-.04,'grain',shade(wood,.85),'u')
    s=P();C=s.like('cover_');nx,ny=int(w/.23),int(d/.29)
    for i in range(nx):
        for j in range(ny):
            x,y=-w/2+w*(i+.5)/nx,-d/2+d*(j+.5)/ny;u=s[r.choice(C)];q=Mesh()
            if j==ny-1 and i%2==0:q.quad(-.08,.08,0,.23,-.012,'print','#ffffff',u);q.box(-.08,.08,-.011,.012,0,.23,'leaf','#ded3ba','f');m.add(q,(x,y,h),r.uniform(-8,8),1,-14)
            else:t=r.choice((.03,.06,.09,.12));q.box(-.08,.08,-.115,.115,0,t,'leaf','#ded3ba','ud');q.flat(-.08,.08,-.115,.115,t,'print','#ffffff',u);m.add(q,(x,y,h),r.uniform(-7,7))
    for i in range(3):q=Mesh();book_stack(q,4,seed+i);m.add(q,(-w/2+.35+i*.42,0,.21))
@prop(solid=[(-.25,.25,-.25,.25,0,.75)])
def chess(m,wood='#4a2f1c'):
    """Small table with a game left in the middle."""
    m.lathe([(0,.68),(.27,.68),(.285,.69),(.28,.705),(0,.705)],18,(0,0),'grain',wood);m.lathe([(.2,0),(.2,.02),(.05,.06),(.03,.3),(.045,.5),(.09,.68)],12,(0,0),'grain',wood);c=.044;m.box(-c*4.4,c*4.4,-c*4.4,c*4.4,.705,.72,'grain','#5a3a22','d')
    for i in range(8):
        for j in range(8):m.flat(-4*c+i*c,-3*c+i*c,-4*c+j*c,-3*c+j*c,.7245,'grain',['#d8bf94','#5a3420'][(i+j)%2])
    for i,j,k,w in((0,0,2,1),(4,0,4,1),(6,1,1,1),(5,1,1,1),(7,2,1,1),(3,3,1,1),(2,2,3,1),(1,1,1,1),(4,4,1,0),(3,5,3,0),(4,7,4,0),(0,6,1,0),(1,6,1,0),(6,6,1,0),(7,7,2,0),(5,3,5,0)):
        x,y=(i-3.5)*c,(j-3.5)*c;co=['#33221a','#e6d6b0'][w];h=[0,.035,.042,.05,.07,.062][k];m.lathe([(.015,.7245),(.013,.732),(.006,.74),(.006+.002*(k>2),.7245+h*.7),(.011,.7245+h*.82),(.008,.7245+h),(0,.7245+h+.004)],6,(x,y),'gloss',co)
@prop(solid=[(-.15,.15,-.15,.15,0,.3)])
def bucket(m):
    m.lathe([(0,.004),(.11,.004),(.145,.27),(.15,.275),(.14,.27),(.108,.05)],14,(0,0),'metal','#9aa3a3');m.lathe([(.122,.11),(0,.11)],14,(0,0),'chrome','#6f8488');m.pipe(bend([(-.145,0,.27),(-.12,-.09,.2),(0,-.15,.16),(.12,-.09,.2),(.145,0,.27)],2),.004,4,'metal','#77716a')
@prop(solid=[(-.25,.25,-.05,.35,0,2.2)])
def rolling_ladder(m,h=2.4,wood='#8a5a34'):
    """Library ladder leaning at a rail; its back is where the shelf is."""
    for a in(-1,1):m.box(-.001,.001,0,.001,0,.001,'grain',wood);m.tube((a*.2,-.32,.04),(a*.2,.2,h),.02,.02,4,'grain',wood);m.lathe([(0,0),(.035,.0),(.035,.05),(0,.05)],8,(a*.2,-.32),'metal','#2b2a2a')
    for i in range(7):t=(i+1)/8;m.box(-.19,.19,-.32+.52*t-.045,-.32+.52*t+.045,h*t-.012,h*t+.012,'grain',shade(wood,1.1))
@prop(solid=())
def globe(m,r=.16):
    m.lathe([(.12,0),(.12,.015),(.03,.03),(.015,.09)],12,(0,0),'grain','#4a2f1c');n=14;z0=.09+r;pr=[(r*math.sin(math.pi*i/8),z0-r*math.cos(math.pi*i/8)) for i in range(9)];m.lathe(pr,n,(0,0),'gloss','#4f7f8c');R=random.Random(4)
    for i in range(16):
        a,b=R.uniform(0,6.28),R.uniform(-.9,1.1);k=R.uniform(.02,.05);q=lambda da,db:(1.012*r*math.cos(b+db)*math.cos(a+da),1.012*r*math.cos(b+db)*math.sin(a+da),z0+1.012*r*math.sin(b+db));e=k/r;m.poly([q(-e,-e*.7),q(e,-e),q(e*.8,e),q(-e*.7,e*.8)],'leaf',R.choice(['#b99a5a','#7a8a4a','#c9b07a']))
    m.pipe([(r*1.1*math.sin(a),0,z0-r*1.1*math.cos(a)) for a in [i*math.pi/8 for i in range(9)]],.006,4,'metal','#a8833f')
@prop(solid=())
def cat(m,color='#4a4238'):
    """The shop's cat, asleep, facing left."""
    m.lathe([(0,.0),(.13,.01),(.17,.05),(.15,.1),(.08,.13),(0,.135)],14,(0,0),'weave',color);m.lathe([(0,.03),(.05,.035),(.065,.07),(.045,.11),(0,.12)],10,(-.13,-.08),'weave',shade(color,1.12))
    for a in(-.035,.03):m.poly([(-.13+a-.018,-.09,.105),(-.13+a+.018,-.09,.105),(-.13+a,-.085,.145)],'weave',color);m.poly([(-.13+a+.018,-.088,.105),(-.13+a-.018,-.088,.105),(-.13+a,-.083,.145)],'weave',shade(color,.8))
    m.pipe(bend([(.15,.02,.05),(.16,-.09,.035),(.06,-.17,.03),(-.05,-.17,.03)],3),.018,6,'weave',shade(color,.85))
# ---- library
@prop()
def reading_table(m,L=2.6,d=1.15,wood='#6b3f22',lamps=2):
    """Oak table with green lamps in the middle."""
    m.box(-L/2,L/2,-d/2,d/2,.72,.765,'grain',wood,'',.01);m.box(-L/2+.12,L/2-.12,-d/2+.1,d/2-.1,.62,.72,'grain',shade(wood,.85),'u')
    for a in(-1,1):
        x=a*(L/2-.35);m.box(x-.05,x+.05,-d/2+.16,d/2-.16,.05,.62,'grain',shade(wood,.9),'ud');m.box(x-.09,x+.09,-d/2+.08,d/2-.08,0,.06,'grain',wood,'d',.008)
    m.box(-L/2+.4,L/2-.4,-.03,.03,.2,.28,'grain',shade(wood,.9),'lr')
    for i in range(lamps):
        x=-L/2+L*(i+.5)/lamps;m.lathe([(.1,.765),(.1,.78),(.03,.8),(.013,.83),(.013,1.12)],12,(x,0),'metal','#a8833f')
        m.run([(-.13,1.1),(-.09,1.17),(0,1.2),(.09,1.17),(.13,1.1),(.12,1.1),(.085,1.16),(0,1.188),(-.085,1.16),(-.12,1.1)],x-.24,x+.24,'gloss','#2f6b4a');m.box(x-.18,x+.18,-.025,.025,1.125,1.15,'glow','#ffe0ac')
@prop(seats=((0,0,.46,0),),solid=[(-.28,.28,-.26,.28,0,.9)])
def oak_chair(m,wood='#6b3f22',pad=None):
    """Library armchair."""
    m.box(-.24,.24,-.23,.22,.42,.455,'grain',wood,'',.008)
    if pad:m.box(-.21,.21,-.2,.18,.455,.485,'weave',pad,'d',.012)
    for a in(-1,1):
        x=a*.235;m.box(x-.02,x+.02,-.22,-.18,0,.66,'grain',wood);m.tube((x,.24,0),(x,.2,.46),.024,.024,4,'grain',wood,'a');m.tube((x,.2,.46),(x,.28,.9),.024,.02,4,'grain',wood);m.box(x-.035,x+.035,-.25,.24,.66,.69,'grain',shade(wood,1.08),'',.008)
    for i in range(5):x=-.16+.08*i;m.tube((x,.2,.46),(x,.268,.84),.011,.011,4,'grain',wood,'')
    m.box(-.24,.24,.25,.285,.83,.92,'grain',wood,'',.008)
@prop()
def fireplace(m,w=1.9,h=1.3,d=.5,wood='#5a3620',stone='#8f8574',lit=True):
    """Hearth with a wooden mantel; its back at +Y stands at the wall."""
    a=.5;m.box(-w/2,-a,-d/2,d/2,0,h,'grain',wood,'br');m.box(a,w/2,-d/2,d/2,0,h,'grain',wood,'bl');m.box(-a,a,-d/2,d/2,.85,h,'grain',wood,'blr');m.box(-w/2-.1,w/2+.1,-d/2-.1,d/2,h,h+.07,'grain',shade(wood,1.1),'',.012);m.box(-w/2-.04,w/2+.04,-d/2-.04,d/2,h-.06,h,'grain',wood,'u')
    for q in((-a-.13,-a,0,.98),(a,a+.13,0,.98),(-a,a,.85,.98)):m.box(q[0],q[1],-d/2-.02,-d/2,q[2],q[3],'plaster',stone,'b')
    f='#2a2421';m.quad(-a,a,.03,.85,d/2-.06,'brick',f);m.poly([(-a,d/2-.06,.03),(-a,-d/2,.03),(-a,-d/2,.85),(-a,d/2-.06,.85)][::-1],'brick',f);m.poly([(a,-d/2,.03),(a,d/2-.06,.03),(a,d/2-.06,.85),(a,-d/2,.85)][::-1],'brick',f);m.box(-w/2+.05,w/2-.05,-d/2-.42,d/2-.06,0,.03,'plaster',stone,'d')
    for i in range(3):m.tube((-.27+.05*i,-.06+.09*i,.12+.05*(i%2)),(.27-.04*i,-.02+.06*i,.13+.05*(i%2)),.045,.04,8,'grain','#3a241a')
    for x in(-.25,.25):m.box(x-.012,x+.012,-.16,.12,.05,.08,'metal','#1c1b1b');m.tube((x,-.17,.03),(x,-.17,.3),.012,.012,6,'metal','#1c1b1b')
    if lit:
        r=random.Random(2)
        for i in range(11):                                                                  # tongues: red outside, yellow at the heart
            x,y=-.22+.044*i+r.uniform(-.015,.015),r.uniform(-.07,.07);H_=r.uniform(.2,.44)*(1-abs(x)*1.3);b=r.uniform(-.05,.05)
            for g,(c,ws,hs) in enumerate((('#8a3c02',1,1),('#b06a06',.68,.74),('#d8a838',.38,.46))):
                E=[(x+b*math.sin(3.1*t)*t,.046*ws*(1-t)**.7*(1+1.2*t),.1+H_*hs*t) for t in(0,.22,.45,.7,1)];yy=y-.006*g
                for (p,u,z),(p2,u2,z2) in zip(E,E[1:]):Q=[(p-u,yy,z),(p+u,yy,z),(p2+u2,yy,z2),(p2-u2,yy,z2)];m.poly(Q if u2>1e-6 else Q[:3],'glow',c)
        m.box(-.24,.24,-.08,.08,.05,.09,'glow','#8a3602','d')
@prop()
def desk(m,L=2.4,d=.8,h=1.05,wood='#6b3f22',top='#8a5a34'):
    """High wooden desk; the public stands at -Y."""
    m.box(-L/2,L/2,-d/2+.06,-d/2+.1,.0,h-.04,'grain',wood);m.box(-L/2,-L/2+.04,-d/2+.1,d/2,0,h-.04,'grain',wood);m.box(L/2-.04,L/2,-d/2+.1,d/2,0,h-.04,'grain',wood);m.box(-L/2-.03,L/2+.03,-d/2,-d/2+.42,h-.04,h,'grain',top,'',.01);m.box(-L/2+.04,L/2-.04,-d/2+.1,d/2,.72,.755,'grain',top,'lr');m.box(-L/2-.01,L/2+.01,-d/2+.045,-d/2+.06,0,.14,'grain',shade(wood,.8),'b')
    n=max(2,round(L/.6))
    for i in range(n):
        a,b=-L/2+L*i/n+.06,-L/2+L*(i+1)/n-.06
        for q in((a,b,.2,.23),(a,b,h-.16,h-.13),(a,a+.03,.23,h-.16),(b-.03,b,.23,h-.16)):m.box(q[0],q[1],-d/2+.045,-d/2+.06,q[2],q[3],'grain',shade(wood,1.15),'b')
@prop()
def card_catalog(m,w=1.0,h=1.2,d=.45,nx=5,nz=7,wood='#7a4a28'):
    m.box(-w/2,w/2,-d/2,d/2,.25,h,'grain',wood,'',.01)
    for a in(-1,1):
        for b in(-1,1):m.box(a*(w/2-.05)-.025,a*(w/2-.05)+.025,b*(d/2-.05)-.025,b*(d/2-.05)+.025,0,.25,'grain',shade(wood,.85),'u')
    for i in range(nx):
        for j in range(nz):
            x0,x1,z0,z1=-w/2+.02+(w-.04)*i/nx+.006,-w/2+.02+(w-.04)*(i+1)/nx-.006,.27+(h-.3)*j/nz+.006,.27+(h-.3)*(j+1)/nz-.006;o=.12 if (i,j)==(3,4) else .008;m.box(x0,x1,-d/2-o,-d/2,z0,z1,'grain',shade(wood,1.12),'b');x=(x0+x1)/2;m.quad(x-.035,x+.035,(z0+z1)/2,(z0+z1)/2+.03,-d/2-o-.0045,'leaf','#e6dcc0');m.box(x-.012,x+.012,-d/2-o-.02,-d/2-o,z0+.02,z0+.032,'metal','#a8833f','b')
@prop(solid=())
def jigsaw(m,w=.75):
    """The town as a jigsaw, one piece missing."""
    u=P()['map'];h=w/P().ratio('map');nx,ny=12,9
    for i in range(nx):
        for j in range(ny):
            if (i,j)==(7,5) or (i>9 and j>6):continue
            a,b=i/nx,(i+1)/nx;c,e=j/ny,(j+1)/ny;g=.0009;m.flat(-w/2+w*a+g,-w/2+w*b-g,-h/2+h*c+g,-h/2+h*e-g,.004,'print','#ffffff',(u[0]+(u[2]-u[0])*a,u[1]+(u[3]-u[1])*c,u[0]+(u[2]-u[0])*b,u[1]+(u[3]-u[1])*e))
    for i,(x,y,t) in enumerate(((.42,.2,20),(.45,.27,70),(.41,.31,130),(.47,.17,200),(.44,.12,310))):m.flat(x-.03,x+.03,y-.03,y+.03,.004,'print','#ffffff',(u[0]+(u[2]-u[0])*(10+i%2)/nx,u[1]+(u[3]-u[1])*7/ny,u[0]+(u[2]-u[0])*(11+i%2)/nx,u[1]+(u[3]-u[1])*8/ny),t)
@prop(solid=())
def chandelier(m,r=.55,n=8,metal='#6a5230'):
    """Ring of lamps hanging from z=0; its bulbs at -1.1."""
    m.tube((0,0,-.95),(0,0,0),.008,.008,5,'metal',metal);m.lathe([(r-.02,-1.18),(r+.02,-1.18),(r+.02,-1.13),(r-.02,-1.13),(r-.02,-1.18)],24,(0,0),'metal',metal,False)
    for i in range(n):
        a=2*math.pi*i/n;c,s=math.cos(a),math.sin(a)
        if i%2==0:m.tube((c*r,s*r,-1.13),(0,0,-.8),.006,.006,4,'metal',metal,'')
        m.lathe([(.03,-1.13),(.03,-1.1),(.02,-1.1)],8,(c*r,s*r),'metal',metal);m.lathe([(.02,-1.1),(.045,-1.07),(.05,-1.03),(.03,-.985),(0,-.975)],8,(c*r,s*r),'glow','#ffdca6')
@prop(solid=None)
def cart(m,wood='#7a4a28',seed=3):
    """Book cart, half shelved."""
    for a in(-1,1):m.box(a*.4-.015,a*.4+.015,-.2,.2,.12,1.0,'grain',wood);[m.tube((a*.36,b*.16-.012,.05),(a*.36,b*.16+.012,.05),.05,.05,8,'metal','#2b2a2a') for b in(-1,1)]
    for i,z in enumerate((.2,.55,.9)):m.box(-.385,.385,-.19,.19,z-.02,z,'grain',shade(wood,1.1),'lr');q=Mesh();books(q,.74,.27,.18,seed+i,(1,.75,.4)[i]);m.add(q,(0,-.05,z))
@prop(solid=())
def book_line(m,L=4.0,n=7,seed=3):
    """Wet books drying on a washing line, held by pegs. The line's ends are at z=0."""
    r=random.Random(seed);sag=lambda t:-.16*(1-(2*t-1)**2);pts=[(-L/2+L*i/12,0,sag(i/12)) for i in range(13)];m.pipe(pts,.003,3,'leaf','#d8d2c2');s=P();C=s.like('cover_')
    for i in range(n):
        t=(i+.7)/(n+.4);x=-L/2+L*t;z=sag(t);u=s[C[(i*5)%len(C)]];q=Mesh();g=r.uniform(.05,.1);h=.24
        for a in(-1,1):Q=[(-.085,0,0),(-.085,a*g,-h),(.085,a*g,-h),(.085,0,0)];Q=Q if a<0 else Q[::-1];q.poly(Q,'print','#ffffff',[(u[0],u[3]),(u[0],u[1]),(u[2],u[1]),(u[2],u[3])] if a<0 else [(u[2],u[3]),(u[2],u[1]),(u[0],u[1]),(u[0],u[3])])
        for k in range(5):y=g*(-.7+.35*k);q.poly([(-.08,0,-.004),(-.08,y,-h+.012),(.08,y,-h+.012),(.08,0,-.004)],'leaf','#e6dcc4');q.poly([(-.08,0,-.004),(-.08,y,-h+.012),(.08,y,-h+.012),(.08,0,-.004)][::-1],'leaf','#d6cbb0')
        for x_ in(-.05,.05):q.box(x_-.006,x_+.006,-.012,.012,-.035,.03,'grain','#c9a86a')
        m.add(q,(x,0,z),r.uniform(-14,14))
@prop(solid=None)
def window_ledge(m,w=2.6,d=.5,h=.56,wood='#5d3a22',seed=1,cat_=False):
    """Low platform in a shop window: books on stands look at the street, their backs at the shop. Its street side is -Y."""
    r=random.Random(seed);m.box(-w/2,w/2,-d/2,d/2,h-.03,h,'grain',wood,'',.004);m.box(-w/2,w/2,d/2-.03,d/2,0,h-.03,'grain',shade(wood,.9),'du');C=P().like('cover_');n=int(w/.3)
    for i in range(n):
        x=-w/2+w*(i+.5)/n
        if cat_ and abs(x-w*.2)<.32:continue
        if r.random()<.72:q=Mesh();q.quad(-.085,.085,0,.24,-.014,'print','#ffffff',P()[r.choice(C)]);q.box(-.085,.085,-.0135,.014,0,.24,'leaf','#7a4a34','f');m.add(q,(x,-.08+r.uniform(-.05,.05),h),r.uniform(-12,12),1,-13)
        else:q=Mesh();book_stack(q,4,seed+i);m.add(q,(x,0,h),90)
@prop()
def gap_shelf(m,w=.8,wood='#5a3620'):
    """A small oak case of its own: one row of books with a gap of exactly one book, and a card in it."""
    m.box(-w/2,w/2,-.14,.14,0,.9,'grain',wood,'',.008)
    for q in((-w/2,-w/2+.03,.9,1.3),(w/2-.03,w/2,.9,1.3)):m.box(q[0],q[1],-.14,.14,q[2],q[3],'grain',wood,'d')
    m.box(-w/2-.02,w/2+.02,-.16,.14,1.3,1.34,'grain',shade(wood,1.1),'',.006);m.box(-w/2+.03,w/2-.03,.12,.14,.9,1.3,'grain',shade(wood,.8),'')
    for a,b,sd in((-w/2+.035,-.02,5),(.04,w/2-.035,8)):q=Mesh();books(q,b-a,.29,.2,sd,1,False);m.add(q,((a+b)/2,0,.901))
    m.quad(-.016,.036,.93,1.04,.02,'sign','#ffffff',Sheet('sign')['gap']);k=.3;m.quad(-k/2,k/2,.62,.62+k/Sheet('sign').ratio('held'),-.1455,'sign','#ffffff',Sheet('sign')['held'])
@prop(solid=[(-.24,.24,-.15,.15,0,2.1)])
def tall_clock(m,wood='#4a2a18',t=(4,41)):
    m.box(-.24,.24,-.14,.14,0,.45,'grain',wood,'',.01);m.box(-.17,.17,-.1,.12,.45,1.55,'grain',wood,'du');m.box(-.23,.23,-.14,.14,1.55,2.05,'grain',wood,'',.01);m.run([(-.16,2.05),(.15,2.05),(.15,2.09),(-.16,2.09)],-.26,.26,'grain',shade(wood,1.1));m.box(-.1,.1,-.115,-.1,.6,1.42,'paint','#1c1512','b');m.tube((0,-.12,.8),(0,-.128,.8),.055,.055,14,'metal','#c9a24a');m.box(-.004,.004,-.124,-.118,.85,1.38,'metal','#c9a24a')
    n=20;u=P()['clock'];Q=[(math.cos(2*math.pi*i/n),math.sin(2*math.pi*i/n)) for i in range(n)];m.poly([(.17*a,-.1455,1.8+.17*b) for a,b in Q],'print','#ffffff',False,[(u[0]+(u[2]-u[0])*(.5+a*.49),u[1]+(u[3]-u[1])*(.5+b*.49)) for a,b in Q])
    hands(m,.17,-.148,t,1.8)
@prop(solid=())
def beam(m,L=6,w=.28,h=.24,wood='#5a3620'):
    """Ceiling beam, top at z=0."""
    m.box(-L/2,L/2,-w/2,w/2,-h,0,'grain',wood,'ulr');[m.box(-L/2,L/2,a*(w/2+.03)-.03,a*(w/2+.03)+.03,-.09,0,'grain',shade(wood,1.1),'ulr') for a in(-1,1)]
