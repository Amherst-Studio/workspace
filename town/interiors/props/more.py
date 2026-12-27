"""Things of the shop, the barber, the diner, the dining hall, the study floor and the garage."""
import math,random
import numpy as np
from lib import prop,Mesh,Sheet,shade,mix,shelf_z
from core import P,soft,hands,bend,books
S=lambda:Sheet('sign')
CO=['#2e2a33','#8c4a2a','#4a6a5a','#a9a48f','#c9a86a','#d9a03a','#8a2f22','#5f7a3a','#b5382a','#5a3a2a','#23384a','#5a2a1c','#e4dcc8','#6a7a32','#d8c23a','#7fa6b8']      # grounds of label_00 .. label_15
OIL=['#23467a','#d8a62a','#3a3a38','#a82a20']      # grounds of oil_0 .. oil_3 on the garage's own sheet
ST,DK='#b9bcbc','#2b2a2a'
def pic(m,x0,x1,z0,z1,y,name,sheet='print'):m.quad(x0,x1,z0,z1,y,sheet,'#ffffff',Sheet(sheet)[name])
def row(m,x0,x1,y,z,h,r,d=.2,gaps_=.08,only=None):
    """Goods on a shelf, fronts at y looking to -Y: runs of the same thing, some sold out, some pushed back."""
    x=x0
    while x<x1-.06:
        k=r.randrange(4) if only=='oil' else r.choice(only) if only else r.randrange(16);w=r.uniform(.075,.15);t=h*r.uniform(.55,.95);n=r.randint(1,4);can=r.random()<.3
        if can:w=.075;t=min(h*.9,.115)
        for i in range(n):
            if x+w>x1:break
            if r.random()>gaps_:
                q=y+(r.uniform(.03,.1) if r.random()<.14 else r.uniform(0,.012));c=OIL[k] if only=='oil' else CO[k]
                if can:
                    for s in range(2 if t*2<h and r.random()<.7 else 1):
                        a=[(x+w/2+w*.46*math.sin(v),q+w*.46-w*.46*math.cos(v)) for v in(-1.5,-.5,.5,1.5)];u=(S()[f'oil_{k}'] if only=='oil' else P()[f'label_{k:02d}']);Z=z+s*t
                        for j in range(3):m.poly([(*a[j],Z),(*a[j+1],Z),(*a[j+1],Z+t-.004),(*a[j],Z+t-.004)],'sign' if only=='oil' else 'print','#ffffff',[(u[0]+(u[2]-u[0])*e,f) for e,f in((j/3,u[1]),((j+1)/3,u[1]),((j+1)/3,u[3]),(j/3,u[3]))])
                        m.poly([(x+w*(.5+.44*math.sin(v)),q+w*(.46-.44*math.cos(v)),Z+t-.004) for v in np.arange(6)*math.pi/3],'metal',ST)
                else:m.box(x+.002,x+w-.002,q,min(q+d,y+d),z,z+t,'leaf',c,'fbd');pic(m,x+.002,x+w-.002,z,z+t,q,*((f'oil_{k}','sign') if only=='oil' else (f'label_{k:02d}',)))
            x+=w
        x+=r.uniform(.0,.03)
# ---------------------------------------------------------------- the shop
@prop()
def gondola(m,L=2.4,h=1.42,d=.8,seed=1,color='#d8d4c8',sides=2):
    """Shop shelving, goods on both long sides."""
    r=random.Random(seed);m.box(-L/2,L/2,-.02,.02,.1,h,'paint',color,'d');m.box(-L/2,L/2,-d/2+.03,d/2-.03 if sides>1 else .02,0,.1,'paint',shade(color,.55),'du')
    for a in(-1,1):m.box(a*L/2-.02,a*L/2+.02,-d/2+.02,d/2-.02 if sides>1 else .02,0,h,'paint',shade(color,.9),'d')
    for s in range(sides):
        q=Mesh()
        for i,z in enumerate((.1,.44,.76,1.07)):
            e=-d/2+(.0,.04,.07,.1)[i];q.box(-L/2+.02,L/2-.02,e,0,z,z+.022,'paint',color,'lrb');q.quad(-L/2+.02,L/2-.02,z-.012,z+.03,e-.004,'paint','#b5382a' if i%2 else '#c9b46a');row(q,-L/2+.03,L/2-.03,e+.02,z+.022,(.3,.28,.27,.27)[i],r)
        m.add(q,(0,0,0),180*s)
@prop()
def wall_goods(m,w=1.2,h=1.9,d=.36,n=5,seed=1,wood='#d8d4c8',only=None):
    """The same against a wall."""
    r=random.Random(seed);m.box(-w/2,w/2,.34-.02,.34,0,h,'paint',shade(wood,.92),'bd');[m.box(a*w/2-.015,a*w/2+.015,.34-d,.34,0,h,'paint',wood,'bd') for a in(-1,1)]
    for i in range(n):z=.08+(h-.1)*i/n;m.box(-w/2,w/2,.34-d,.33,z,z+.022,'paint',wood,'lrb');row(m,-w/2+.03,w/2-.03,.36-d,z+.022,(h-.1)/n-.05,r,only=only)
@prop()
def ice_chest(m,w=1.3,d=.7,color='#e4e8e6'):
    m.box(-w/2,w/2,-d/2,d/2,.06,.86,'gloss',color,'u',.02);m.box(-w/2+.04,w/2-.04,-d/2+.04,d/2-.04,0,.06,'paint',DK,'ud');m.box(-w/2+.05,w/2-.05,-d/2+.05,d/2-.05,.5,.52,'paint','#cfe0e4','lrfbd');r=random.Random(5)
    for a in(-1,1):m.box(-w/2,w/2,a*(d/2-.025)-.025,a*(d/2-.025)+.025,.86,.9,'metal',ST,'d');m.box(a*(w/2-.025)-.025,a*(w/2-.025)+.025,-d/2+.05,d/2-.05,.86,.9,'metal',ST,'dfb')
    m.poly([(-w/2+.05,-d/2+.05,.88),(w/2-.05,-d/2+.05,.88),(w/2-.05,d/2-.05,.88),(-w/2+.05,d/2-.05,.88)],'pane','#e4ecea')
    for i in range(24):x,y=r.uniform(-w/2+.14,w/2-.14),r.uniform(-d/2+.12,d/2-.12);m.box(x-.06,x+.06,y-.03,y+.03,.52,.58+.03*r.random(),'leaf',r.choice(['#b5382a','#7fa6b8','#d9a03a','#e4dcc8','#5f7a3a']),'d')
    pic(m,-.2,.2,.2,.66,-d/2-.002,'label_15')
@prop(solid=())
def airpots(m,n=3):
    """Pump flasks with coffee, cups beside them."""
    for i in range(n):x=(i-(n-1)/2)*.2;m.lathe([(.075,0),(.075,.27),(.055,.31),(.055,.35),(0,.355)],12,(x,0),'chrome','#c9cccc');m.box(x-.02,x+.02,-.12,-.04,.29,.325,'paint',DK);m.quad(x-.04,x+.04,.1,.19,-.0765,'print','#ffffff',P()[f'label_0{(0,2,3)[i%3]}'])
@prop(solid=())
def hotdogs(m,w=.5,n=5):
    m.box(-w/2,w/2,-.2,.2,0,.1,'metal',ST,'d',.01)
    for i in range(8):m.tube((-w/2+.02,-.16+i*.045,.125),(w/2-.02,-.16+i*.045,.125),.016,.016,7,'chrome','#c9cccc')
    for i in range(n):y=-.137+i*.045;x=((i*37)%11-5)*.012;m.pipe([(x-.09,y,.148),(x-.075,y,.155),(x+.075,y,.155),(x+.09,y,.148)],.015,6,'leaf',('#8a3f22','#9a4a2a','#6a2f1a')[i%3])
    for a in(-1,1):m.box(a*(w/2)-.004,a*(w/2)+.004,-.2,.2,.1,.34,'pane','#e4ecea','d')
    m.poly([(-w/2,-.2,.34),(w/2,-.2,.34),(w/2,.2,.4),(-w/2,.2,.4)],'pane','#e4ecea')
@prop()
def news_rack(m,w=.5):
    for a in(-1,1):m.pipe([(a*w/2,-.2,0),(a*w/2,-.14,.6),(a*w/2,.12,1.1),(a*w/2,.16,0)],.01,5,'metal',DK)
    for i in range(3):
        z=.16+i*.31;y=-.17+i*.09;m.tube((-w/2,y,z),(w/2,y,z),.008,.008,5,'metal',DK);q=Mesh()
        for x,n in(((-.115,'news'),(.115,'news')) if i==0 else ((-.12,f'mag_{i}'),(.12,f'mag_{i+1}'))):q.box(x-.1,x+.1,0,.03,0,.28,'leaf','#ded6c2','d');pic(q,x-.1,x+.1,0,.28,-.001,n)
        m.add(q,(0,y+.02,z+.01),0,1,-16)
# ---------------------------------------------------------------- the barber
@prop(seats=((0,-.04,.6,0),),solid=[(-.36,.36,-.62,.4,0,1.2)])
def barber_chair(m,leather='#7a241d'):
    c=leather;m.lathe([(.3,0),(.3,.03),(.26,.05),(.09,.08),(.07,.12),(.07,.44)],20,(0,0),'chrome','#c9cccc');m.box(-.25,.25,-.26,.24,.42,.48,'metal','#d8d4c8','',.012);soft(m,-.25,.25,-.29,.2,.47,.61,.05,c,'paint',puff=.015,dent=.03)
    t=Mesh();soft(t,-.24,.24,0,.11,0,.56,.05,c,'paint',puff=.025);soft(t,-.13,.13,.01,.09,.62,.80,.035,c,'paint',puff=.01);[t.tube((a,.05,.5),(a,.05,.68),.009,.009,6,'chrome','#c9cccc') for a in(-.07,.07)];m.add(t,(0,.17,.6),0,1,-10)
    for a in(-1,1):
        m.pipe([(a*.29,.2,.5),(a*.31,.18,.76),(a*.31,-.2,.76),(a*.29,-.24,.5)],.014,7,'chrome','#c9cccc');soft(m,a*.31-.04,a*.31+.04,-.2,.16,.765,.81,.02,c,'paint');m.pipe([(a*.14,-.24,.46),(a*.15,-.4,.32),(a*.15,-.5,.18)],.012,6,'chrome','#c9cccc')
    q=Mesh();q.box(-.2,.2,-.09,.09,-.012,.012,'metal',ST,'',.005);[q.box(-.18,.18,y-.006,y+.006,.012,.018,'metal','#8a8c8c','d') for y in(-.05,0,.05)];m.add(q,(0,-.5,.17),0,1,-20);m.tube((.08,.1,.3),(.36,.22,.38),.01,.01,6,'chrome','#c9cccc')
@prop(solid=())
def mirror(m,w=.9,h=1.1,frame='#4a2f1c',bulbs=False):
    """Mirror: a smooth metal face. In the game it needs a probe of the room, or screen space reflection."""
    f=.05;[m.box(*q,-.035,0,*z,'grain',frame,'b',.008) for q,z in(((-w/2-f,w/2+f),(-f,0)),((-w/2-f,w/2+f),(h,h+f)),((-w/2-f,-w/2),(0,h)),((w/2,w/2+f),(0,h)))];m.quad(-w/2,w/2,0,h,-.012,'mirror','#e4e8e8')
@prop(solid=())
def bottles(m,n=8,seed=1,w=.8):
    r=random.Random(seed)
    for i in range(n):
        x=-w/2+w*(i+.5)/n+r.uniform(-.012,.012);y=r.uniform(-.03,.03);R=r.uniform(.022,.034);h=r.uniform(.11,.2);c=r.choice(['#3f6f73','#a8442c','#d8c890','#5f7a3a','#23384a','#c98a3a','#e4e0d4']);m.lathe([(R,0),(R,h*.66),(R*.35,h*.82),(R*.4,h),(0,h)],8,(x,y),'gloss',c)
        if R>.026:m.quad(x-.018,x+.018,h*.2,h*.52,y-R-.001,'print','#ffffff',P()[f'label_{r.randrange(16):02d}'])
@prop(solid=())
def comb_jar(m):
    m.lathe([(.04,0),(.04,.17),(.042,.175)],10,(0,0),'pane','#7fb0c0');m.lathe([(0,.01),(.037,.01),(.037,.13),(0,.13)],10,(0,0),'gloss','#3f86a0');[m.box(-.02+i*.013,-.012+i*.013,-.015+.01*(i%2),-.011+.01*(i%2),.02,.24-.015*(i%3),'paint',('#1d1a18','#7a2a1c','#d8c890','#1d1a18')[i],'d') for i in range(4)]
@prop(solid=())
def pole(m,h=.75,r=.075):
    """The striped pole, back at y=0."""
    n=12;k=14;y0=-.15;C=['#f0ece0','#b5281f','#f0ece0','#23467a'];m.box(-.03,.03,-.09,0,h*.2,h*.24,'metal',ST);m.box(-.03,.03,-.09,0,h*.76,h*.8,'metal',ST)
    for i in range(n):
        for j in range(k):
            f=lambda i,j:(r*math.cos(2*math.pi*(i+j*.5)/n),y0+r*math.sin(2*math.pi*(i+j*.5)/n),h*.14+h*.72*j/k);m.poly([f(i,j),f(i+1,j),f(i+1,j+1),f(i,j+1)],'gloss',C[i//(n//4)%4],True)
    m.lathe([(0,0),(r*.7,.02),(r*1.25,h*.09),(r*1.25,h*.14),(r,h*.145)],n,(0,y0),'chrome','#d0d2d2');m.lathe([(r,h*.86),(r*1.25,h*.86),(r*1.25,h*.91),(r*.7,h*.98),(0,h)],n,(0,y0),'chrome','#d0d2d2')
@prop(solid=())
def towels(m,n=6,seed=1):
    r=random.Random(seed)
    for i in range(n):soft(m,-.15+r.uniform(-.01,.01),.15+r.uniform(-.01,.01),-.11,.11,i*.042,i*.042+.044,.02,r.choice(['#e8e2d2','#dcd6c4','#c9d2cc','#b5564a']))
# ---------------------------------------------------------------- the diner
@prop(seats=((0,0,.75,0),),solid=[(-.19,.19,-.19,.19,0,.77)])
def diner_stool(m,vinyl='#8a2a22',patch=None):
    m.lathe([(.19,0),(.19,.012),(.06,.045),(.03,.07),(.028,.66),(.15,.69)],10,(0,0),'chrome','#c9cccc');m.lathe([(.165,.67),(.178,.68),(.178,.705)],12,(0,0),'chrome','#d0d2d2');m.lathe([(.178,.705),(.182,.73),(.165,.755),(.09,.766),(0,.766)],12,(0,0),'gloss',vinyl)
    if patch:m.box(-.05,.06,-.018,.018,.766,.769,'paint',patch,'d')
@prop()
def diner_counter(m,L=4.0,d=.62,h=.98,body='#8a2a22',top='#d8cfb4'):
    """Counter with a ribbed steel front; the guests sit at -Y."""
    m.box(-L/2,L/2,-d/2+.16,-d/2+.2,0,h-.05,'paint',body,'ud');m.box(-L/2,L/2,-d/2+.2,d/2,.08,.12,'paint',shade(body,.6));[m.box(a*L/2-.02,a*L/2+.02,-d/2+.16,d/2,0,h-.05,'paint',body,'ud') for a in(-1,1)];m.box(-L/2,L/2,-d/2+.2,d/2-.04,.5,.52,'paint',shade(body,.7),'lr')
    n=int(L/.11)
    for i in range(n):x=-L/2+L*(i+.5)/n;m.box(x-.028,x+.028,-d/2+.145,-d/2+.16,.34,h-.12,'metal',ST,'bud')
    m.tube((-L/2,-d/2+.06,.2),(L/2,-d/2+.06,.2),.018,.018,7,'chrome','#c9cccc')
    for i in range(max(2,int(L/1.2))):x=-L/2+.2+(L-.4)*i/(max(2,int(L/1.2))-1);m.tube((x,-d/2+.06,.2),(x,-d/2+.16,.2),.012,.012,6,'chrome','#c9cccc')
    m.box(-L/2-.02,L/2+.02,-d/2,d/2,h-.045,h-.004,'chrome','#c9cccc','u');m.box(-L/2-.012,L/2+.012,-d/2+.008,d/2-.008,h-.004,h,'gloss',top,'d')
@prop()
def griddle(m,w=1.5,d=.75):
    m.box(-w/2,w/2,-d/2,d/2,.1,.86,'metal',ST,'u',.01);m.box(-w/2+.05,w/2-.05,-d/2+.05,d/2-.05,0,.1,'paint',DK,'ud');m.box(-w/2,w/2,-d/2,d/2-.02,.86,.9,'metal','#3a3836','d');m.box(-w/2,w/2,d/2-.02,d/2,.86,1.12,'metal',ST,'d');[m.tube((x,-d/2,.78),(x,-d/2-.03,.78),.022,.02,8,'paint','#1d1a18') for x in np.linspace(-w/2+.15,w/2-.15,5)]
    m.box(-w/2+.1,w/2-.1,-d/2-.004,-d/2,.22,.6,'metal',shade(ST,.85),'b');m.tube((-w/2+.2,-d/2-.04,.62),(w/2-.2,-d/2-.04,.62),.011,.011,6,'chrome','#c9cccc');r=random.Random(3)
    for i in range(7):x,y=-w/2+.2+i*.17,r.uniform(-.18,.16);R=r.uniform(.05,.075);m.lathe([(R,.9),(R*.96,.912),(0,.914)],9,(x,y),'leaf',('#c98a3a','#b5742a','#d9a04a')[i%3])
    m.box(-w/2+1.28,-w/2+1.36,-.2,-.04,.905,.908,'metal','#c9cccc');m.box(-w/2+1.31,-w/2+1.33,-.34,-.2,.91,.925,'grain','#4a2f1c')
@prop(solid=())
def hood(m,w=1.9,d=.95,h=.55):
    """Extractor hood, foot at z=0."""
    m.poly([(-w/2,-d,0),(w/2,-d,0),(w/2,-d,.12),(-w/2,-d,.12)],'metal',ST);m.poly([(-w/2,-d,.12),(w/2,-d,.12),(w/2*.8,-.3,h),(-w/2*.8,-.3,h)],'metal',ST)
    for a in(-1,1):Q=[(a*w/2,-d,0),(a*w/2,0,0),(a*w/2*.8,0,h),(a*w/2*.8,-.3,h),(a*w/2,-d,.12)];m.poly(Q if a>0 else Q[::-1],'metal',ST)
    m.poly([(-w/2,0,.01),(w/2,0,.01),(w/2,-d,.01),(-w/2,-d,.01)],'metal','#55544f');m.box(-.3,.3,-d*.6,-d*.5,-.006,.01,'glow','#ffe0ac','u')
@prop(solid=())
def coffee_pots(m,n=2):
    m.box(-.1*n,.1*n,-.17,.17,0,.07,'metal',ST,'d',.008);m.box(-.1*n,.1*n,.05,.17,.07,.42,'metal',ST,'d',.008);m.box(-.1*n,.1*n,-.13,.05,.33,.42,'metal',ST,'',.008)
    for i in range(n):x=(i-(n-1)/2)*.2;m.lathe([(.05,.075),(.075,.1),(.07,.17),(.045,.21),(.048,.24)],12,(x,-.06),'pane','#dfe8e6');m.lathe([(0,.08),(.048,.08),(.072,.1),(.07,.15),(0,.15)],12,(x,-.06),'gloss','#24140c');m.pipe([(x,-.11,.22),(x,-.17,.21),(x,-.17,.12),(x,-.13,.11)],.009,5,'paint',('#1d1a18','#c96a1a')[i%2])
@prop(solid=())
def cake_dome(m,kind='pie',seed=1):
    m.lathe([(.05,0),(.05,.01),(.015,.03),(.015,.08),(.14,.095),(.14,.1),(0,.1)],16,(0,0),'gloss','#e8e4da')
    if kind=='pie':m.lathe([(.09,.1),(.12,.135),(.115,.145),(.1,.138),(0,.15)],16,(0,0),'leaf','#c98a4a',arc=(40,360));m.poly([(0,0,.1),(.115*math.cos(.7),.115*math.sin(.7),.1),(.115*math.cos(.7),.115*math.sin(.7),.142),(0,0,.15)],'leaf','#8a2f22');m.poly([(0,0,.1),(0,0,.15),(.115,0,.142),(.115,0,.1)],'leaf','#8a2f22')
    else:m.lathe([(.1,.1),(.1,.19),(.095,.2),(0,.2)],16,(0,0),'leaf','#5a2f1c',arc=(50,360));m.poly([(0,0,.1),(.1*math.cos(.87),.1*math.sin(.87),.1),(.1*math.cos(.87),.1*math.sin(.87),.2),(0,0,.2)],'leaf','#e0b080');m.poly([(0,0,.1),(0,0,.2),(.1,0,.2),(.1,0,.1)],'leaf','#e0b080')
    m.lathe([(.13,.1),(.13,.2),(.1,.255),(.02,.275),(0,.275)],16,(0,0),'pane','#e8f0ee');m.lathe([(0,.27),(.014,.28),(.014,.295),(0,.305)],8,(0,0),'gloss','#e8f0ee')
@prop()
def jukebox(m,wood='#6b2f1c'):
    """Round-topped music box with light tubes."""
    arc=lambda R,z0,n=12:[(-R,z0)]+[(-R*math.cos(math.pi*i/n),.95+R*math.sin(math.pi*i/n)) for i in range(n+1)]+[(R,z0)];A=arc(.42,.0);n=len(A)
    m.poly([(x,-.26,z) for x,z in A[::-1]],'grain',wood);[m.poly([(A[i][0],-.26,A[i][1]),(A[i+1][0],-.26,A[i+1][1]),(A[i+1][0],.26,A[i+1][1]),(A[i][0],.26,A[i][1])],'grain',shade(wood,.85),True) for i in range(n-1)]
    m.pipe([(x,-.27,z) for x,z in arc(.375,.14)],.022,7,'glow','#ff9a3a');m.pipe([(x,-.27,z) for x,z in arc(.32,.14)],.014,6,'glow','#7ad0b0');B=arc(.29,.72);m.poly([(x,-.265,z) for x,z in B[::-1]],'glow','#ffdfa0')
    for i in range(5):m.box(-.24,.24,-.272,-.266,.76+i*.055,.8+i*.055,'leaf',('#efe6d0','#e0cfa8')[i%2],'b')
    m.lathe([(0,0),(.11,.004),(.11,.0)],14,(0,0),'gloss','#1d1a18');m.box(-.27,.27,-.3,-.26,.6,.68,'chrome','#c9cccc','b',.01);[m.box(-.24+i*.05,-.21+i*.05,-.308,-.3,.625,.655,'paint',('#b5382a','#efe6d0')[i%2],'b') for i in range(10)]
    for i in range(9):m.box(-.26+i*.06,-.225+i*.06,-.275,-.26,.16,.56,'metal','#a8833f','b')
@prop(solid=())
def table_set(m,seed=1):
    """Napkins, two bottles and the menu, as they stand on every table."""
    m.box(-.05,.05,-.04,.04,0,.13,'chrome','#c9cccc','d',.008);[m.lathe([(.026,0),(.026,.1),(.01,.14),(.007,.17),(0,.17)],8,(x,.02),'gloss',c) for x,c in((.09,'#b5281f'),(.15,'#d9b03a'))];q=Mesh();q.box(-.06,.06,-.002,.002,0,.2,'leaf','#efe6d0','d');pic(q,-.055,.055,.01,.19,-.003,'poster_dance');m.add(q,(-.13,.02,0),0,1,-8)
@prop(solid=())
def plate(m,food='eggs',seed=1):
    m.lathe([(.06,0),(.115,.014),(.12,.018),(.075,.009),(0,.009)],12,(0,0),'gloss','#ece8dc');r=random.Random(seed)
    if food=='eggs':
        for a in(-1,1):m.lathe([(.034,.01),(.028,.015),(0,.016)],7,(a*.036,.02),'gloss','#f4f0e4');m.lathe([(.013,.015),(.009,.024),(0,.026)],6,(a*.036,.02),'gloss','#e8a02a')
        m.box(-.07,.06,-.06,-.035,.01,.016,'leaf','#7a2f1c');m.box(-.06,.07,-.085,-.062,.01,.016,'leaf','#8a3a22')
    elif food=='stack':
        for i in range(5):m.lathe([(.068,.01+i*.014),(.07,.017+i*.014),(.066,.023+i*.014),(0,.024+i*.014)],9,(r.uniform(-.006,.006),r.uniform(-.006,.006)),'leaf',('#c98a3a','#d9a04a')[i%2])
        m.box(-.014,.014,-.014,.014,.08,.092,'gloss','#f0d88a')
    else:
        for i in range(9):x,y=r.uniform(-.06,.06),r.uniform(-.06,.06);m.box(x-.008,x+.008,y-.006,y+.006,.01,.016,'leaf','#b5742a')
# ---------------------------------------------------------------- the dining hall
@prop(seats=((0,0,.45,0),),solid=[(-.22,.22,-.22,.24,0,.85)])
def hall_chair(m,color='#b5702c'):
    """Light: about seventy triangles, since there are many."""
    for a in(-1,1):m.tube((a*.2,-.2,0),(a*.17,-.17,.44),.012,.012,4,'metal','#8a8c8c','');m.tube((a*.2,.23,0),(a*.18,.17,.44),.012,.012,4,'metal','#8a8c8c','');m.tube((a*.18,.18,.44),(a*.17,.24,.78),.011,.011,4,'metal','#8a8c8c','')
    m.box(-.21,.21,-.2,.19,.435,.455,'grain',color,'');q=Mesh();q.box(-.2,.2,-.008,.008,0,.22,'grain',color);m.add(q,(0,.205,.6),0,1,-10)
@prop()
def hall_table(m,L=1.8,d=.8,top='#c9b28a'):
    m.box(-L/2,L/2,-d/2,d/2,.715,.745,'grain',top,'',.006)
    for a in(-1,1):m.box(a*(L/2-.25)-.03,a*(L/2-.25)+.03,-.03,.03,.04,.715,'metal','#5a5c5c','ud');m.box(a*(L/2-.25)-.03,a*(L/2-.25)+.03,-d/2+.08,d/2-.08,0,.04,'metal','#5a5c5c','d')
FOOD=[('#c9742a',.03),('#8a9a3a',.02),('#e4d8a0',.03),('#a8442c',.02),('#6a3a1c',.035),('#d9b04a',.02)]
@prop()
def serving(m,L=3.2,d=.85,seed=1,body='#7a2a26'):
    """Hot counter: pans under glass, warm lamps above, a rail for the trays at -Y."""
    r=random.Random(seed);m.box(-L/2,L/2,-d/2+.22,d/2,.0,.88,'paint',body,'du');m.box(-L/2,L/2,-d/2+.2,d/2,.86,.9,'metal',ST,'d');[m.box(x-.035,x+.035,-d/2+.205,-d/2+.22,.1,.78,'grain','#8a5a34','bud') for x in np.linspace(-L/2+.08,L/2-.08,int(L/.16))];[m.tube((-L/2,-d/2+y,.84),(L/2,-d/2+y,.84),.012,.012,6,'chrome','#c9cccc') for y in(.03,.09,.15)]
    for i in range(3):x=-L/2+.15+(L-.3)*i/2;m.box(x-.015,x+.015,-d/2+.02,-d/2+.22,.8,.83,'metal',ST)
    n=int(L/.4)
    for i in range(n):
        x=-L/2+L*(i+.5)/n;c,b=FOOD[(i+seed)%6];m.box(x-.17,x+.17,-.08,.34,.9,.915,'chrome','#c9cccc','d')
        for j in range(4):
            for k in range(3):X,Y=x-.12+.08*j,.0+.11*k;h=b*r.uniform(.4,1.5);m.poly([(X-.045,Y-.06,.918),(X+.045,Y-.06,.918),(X+.03*r.uniform(-1,1),Y,.92+h)],'leaf',shade(c,1.08));m.poly([(X+.045,Y-.06,.918),(X+.045,Y+.06,.918),(X,Y,.92+h)],'leaf',c);m.poly([(X-.045,Y+.06,.918),(X-.045,Y-.06,.918),(X,Y,.92+h)],'leaf',shade(c,.9))
        m.pipe([(x+.1,.2,.93),(x+.12,.05,1.0),(x+.13,-.06,1.02)],.007,5,'chrome','#c9cccc')
    for a in(-1,1):m.pipe([(a*(L/2-.05),.32,.9),(a*(L/2-.05),.32,1.36),(a*(L/2-.05),-.08,1.42)],.014,6,'chrome','#c9cccc')
    m.poly([(-L/2+.05,-.2,1.08),(L/2-.05,-.2,1.08),(L/2-.05,-.05,1.42),(-L/2+.05,-.05,1.42)],'pane','#e4ecea');m.box(-L/2+.03,L/2-.03,-.06,.3,1.42,1.45,'metal',ST);[m.box(x-.12,x+.12,.05,.13,1.405,1.42,'glow','#ffb060','u') for x in np.linspace(-L/2+.4,L/2-.4,max(2,n//2))]
@prop()
def salad_bar(m,L=2.2,d=1.1):
    r=random.Random(9);m.box(-L/2+.1,L/2-.1,-d/2+.15,d/2-.15,0,.8,'grain','#8a5a34','du');m.box(-L/2,L/2,-d/2,d/2,.8,.86,'metal',ST,'',.01);C=['#5f7a3a','#b5382a','#d9b04a','#7a9a4a','#c9742a','#e4dcc8','#4a5a2a','#8a2f4a','#a8b04a','#6a3a1c']
    for i in range(10):
        x,y=-L/2+.27+(i%5)*(L-.54)/4,(-.2,.2)[i//5];m.lathe([(.13,.862),(.15,.9),(.14,.9),(.12,.87)],12,(x,y),'gloss','#23201e')
        for k in range(12):a,q=r.uniform(0,6.3),r.uniform(0,.1);X,Y=x+q*math.cos(a),y+q*math.sin(a);u=r.uniform(.02,.04);z=.885+r.uniform(0,.035);m.poly([(X-u,Y-u*.5,z),(X+u,Y-u*.6,z+.006),(X+u*.2,Y+u,z+.014)],'leaf',shade(C[i],r.uniform(.8,1.25)))
    for a in(-1,1):m.tube((a*(L/2-.06),0,.86),(a*(L/2-.06),0,1.45),.016,.016,8,'chrome','#c9cccc')
    for b in(-1,1):Q=[(-L/2+.05,b*.42,1.22),(L/2-.05,b*.42,1.22),(L/2-.05,0,1.45),(-L/2+.05,0,1.45)];m.poly(Q if b<0 else Q[::-1],'pane','#e4ecea')
    m.box(-L/2+.05,L/2-.05,-.05,.05,1.44,1.48,'metal',ST);m.box(-L/2+.1,L/2-.1,-.02,.02,1.43,1.44,'glow','#ffe6b8','u')
@prop()
def tray_cart(m,n=18,w=.5):
    m.box(-w/2,w/2,-.2,.2,.06,.8,'metal',ST,'u');[m.box(-w/2+.02,w/2-.02,-.18,.18,.8+i*.011,.808+i*.011,'paint',('#a8442c','#3f6f73','#7a5230')[(i*7//5)%3],'d') for i in range(n)]
@prop(solid=())
def bowl_tower(m,n=31,r=.075):
    """Bowls stacked far too high; leans."""
    x=y=0
    for i in range(n):x+=.0012*math.sin(i*.5+1);y+=.0011*math.cos(i*.37);z=i*.026;m.lathe([(r*.5,z),(r*.86,z+.03),(r,z+.052),(r*.93,z+.052)],10,(x,y),'gloss',('#ece8dc','#c9d2cc','#ece8dc','#d8b890')[i%4])
@prop()
def drinks(m,w=1.4,d=.6):
    m.box(-w/2,w/2,-d/2,d/2,0,.86,'paint','#4a4a48','u');m.box(-w/2,w/2,-d/2,d/2,.86,.9,'metal',ST,'d');m.box(-w/2+.05,w/2-.05,-.02,d/2-.02,.9,1.62,'metal',ST,'d',.012);m.quad(-w/2+.1,w/2-.1,1.28,1.55,-.024,'glow','#c98a4a')
    for i in range(6):x=-w/2+.2+i*(w-.4)/5;m.box(x-.035,x+.035,-.09,-.02,1.08,1.2,'paint',DK);m.quad(x-.06,x+.06,1.31,1.46,-.028,'print','#ffffff',P()[f'label_{(6,11,14,15,10,7)[i]:02d}'])
    m.box(-w/2+.1,w/2-.1,-.2,-.02,.9,.915,'metal','#6a6c6c','d')
@prop(solid=())
def banner(m,w=1.0,h=2.2,color='#7a2a26',name=None,stripe='#e8dcc0'):
    """Cloth hanging from a rod, top at z=0, seen from both sides."""
    n=6;f=lambda i,z:.018*math.sin(i*2.2)*(-z/h+.2);m.tube((-w/2-.06,0,0),(w/2+.06,0,0),.014,.014,6,'grain','#5a3a22')
    for i in range(n):
        a,b=-w/2+w*i/n,-w/2+w*(i+1)/n
        for z0,z1,c in((-h,-h*.9,stripe),(-h*.9,-h*.08,color),(-h*.08,0,stripe)):Q=[(a,f(i,z0),z0),(b,f(i+1,z0),z0),(b,f(i+1,z1),z1),(a,f(i,z1),z1)];m.poly(Q,'weave',c,True);m.poly([(x,y+.003,z) for x,y,z in Q][::-1],'weave',shade(c,.85),True)
    if name:k=w*.8/S().ratio(name);[q for q in(m.quad(-w*.4,w*.4,-h*.5-k/2,-h*.5+k/2,-.026,'sign','#ffffff',S()[name]),)]
@prop()
def column(m,w=.5,h=3.2,color='#cfc6ae',foot='#7a2a26'):
    m.box(-w/2,w/2,-w/2,w/2,1.1,h,'plaster',color,'ud');m.box(-w/2-.012,w/2+.012,-w/2-.012,w/2+.012,0,1.1,'grain',foot,'d',.01)
@prop(solid=())
def party(m,n=5,seed=2):
    """Paper hats, a cake nobody has cut, paper streamers."""
    r=random.Random(seed);C=['#b5382a','#3f6f73','#d9a03a','#6a4a7a','#5f7a3a']
    for i in range(n):a=2*math.pi*i/n+.4;m.lathe([(.055,0),(0,.15)],9,(.62*math.cos(a),.26*math.sin(a)),'leaf',C[i%5]);m.lathe([(0,.14),(.012,.15),(0,.165)],6,(.62*math.cos(a),.26*math.sin(a)),'leaf','#ece4d0')
    m.lathe([(.15,0),(.15,.008),(0,.008)],16,(0,0),'gloss','#ece8dc');m.lathe([(.12,.008),(.12,.09),(.11,.1),(0,.1)],16,(0,0),'leaf','#ecd8d0');[m.tube((.075*math.cos(k*.9),.075*math.sin(k*.9),.1),(.075*math.cos(k*.9),.075*math.sin(k*.9),.15),.004,.004,5,'leaf',C[k%5]) for k in range(7)]
    for i in range(26):x,y,t=r.uniform(-.8,.8),r.uniform(-.34,.34),r.uniform(0,3);m.poly([(x-.014*math.cos(t),y-.014*math.sin(t),.002),(x+.014*math.sin(t),y-.014*math.cos(t),.002),(x+.014*math.cos(t),y+.014*math.sin(t),.002),(x-.014*math.sin(t),y+.014*math.cos(t),.002)],'leaf',C[i%5])
# ---------------------------------------------------------------- the study floor
@prop()
def carrel(m,w=.95,d=.68,wood='#9a7040',lamp=True):
    """Study desk with side walls; the reader looks to +Y, so turn it by 180 to face a wall behind it."""
    for a in(-1,1):m.box(a*w/2-.014,a*w/2+.014,-d/2,d/2,0,1.28,'grain',wood,'d',.004)
    m.box(-w/2,w/2,d/2-.02,d/2,.3,1.28,'grain',shade(wood,.92),'dlr');m.box(-w/2+.014,w/2-.014,-d/2+.06,d/2-.02,.715,.74,'grain',shade(wood,1.08),'lrb');m.box(-w/2+.014,w/2-.014,d/2-.24,d/2-.02,1.1,1.12,'grain',wood,'lrb')
    if lamp:m.box(-w*.3,w*.3,d/2-.2,d/2-.13,1.075,1.1,'paint','#d8d6cc','u');m.quad(-w*.28,w*.28,1.074,1.0745,d/2-.2,'glow','#ffe6b8');m.poly([(-w*.28,d/2-.14,1.0745),(w*.28,d/2-.14,1.0745),(w*.28,d/2-.19,1.0745),(-w*.28,d/2-.19,1.0745)],'glow','#ffe6b8')
@prop(solid=())
def laptop(m,color='#a9abab'):
    m.box(-.155,.155,-.11,.11,0,.014,'metal',color,'d',.004);m.box(-.135,.135,-.03,.09,.014,.0155,'paint','#23211f','d');q=Mesh();q.box(-.155,.155,0,.008,0,.21,'metal',color);q.quad(-.145,.145,.012,.2,-.0015,'glow','#a8b8c0');m.add(q,(0,.11,.012),0,1,-14)
@prop(solid=())
def sleeping_bag(m,color='#3f5a6a'):
    soft(m,-.36,.36,-.95,.95,.0,.2,.09,color,'weave',puff=.05);soft(m,-.25,.25,.62,1.0,.16,.3,.06,'#d8d0bc','weave',puff=.03,dent=.02);soft(m,-.38,.38,-.15,.4,.17,.27,.045,shade(color,1.35),'weave',puff=.02)
@prop(solid=())
def paper_chain(m,L=3.0,n=44,sag=.35):
    C=['#f4efe0','#ece2c8','#f4efe0','#e0b050','#f0e8d4'];k=6
    for i in range(n):
        t=(i+.5)/n;x=-L/2+L*t;z=-4*sag*t*(1-t);r=L/n*.72
        for j in range(k):
            a,b=2*math.pi*j/k,2*math.pi*(j+1)/k;q=(lambda v,s:(x+r*math.cos(v),s*.012,z+r*math.sin(v))) if i%2 else (lambda v,s:(x+r*math.cos(v),r*math.sin(v),z+s*.012));Q=[q(a,-1),q(b,-1),q(b,1),q(a,1)];m.poly(Q,'leaf',C[(i*3)%5]);m.poly(Q[::-1],'leaf',C[(i*3)%5])
@prop(solid=())
def lift_door(m,w=1.1,h=2.1,steel='#a9aaa6',name=None):
    """Lift doors in a steel frame, back at y=0; one button lit."""
    [m.box(*q,-.05,0,*z,'metal',shade(steel,.8),'b',.006) for q,z in(((-w/2-.12,-w/2),(0,h)),((w/2,w/2+.12),(0,h)),((-w/2-.12,w/2+.12),(h,h+.14)))];[m.box(a,b,-.012,0,0,h,'metal',steel,'bd') for a,b in((-w/2,-.003),(.003,w/2))];m.box(w/2+.24,w/2+.34,-.014,0,.98,1.2,'metal',ST,'b');m.tube((w/2+.29,-.014,1.13),(w/2+.29,-.022,1.13),.016,.016,9,'glow','#ffb050');m.tube((w/2+.29,-.014,1.05),(w/2+.29,-.02,1.05),.016,.016,9,'paint','#d8d4c8');m.box(-.12,.12,-.056,-.05,h+.03,h+.11,'paint','#15130f','b')
    if name:pic(m,-.1,.1,h+.035,h+.105,-.058,name,'sign')
# ---------------------------------------------------------------- the garage
@prop(solid=())
def tyre(m,r=.31,w=.2,rim=None):
    """Lying tyre, foot at z=0."""
    m.lathe([(r*.62,.02),(r*.92,0),(r,w*.2),(r,w*.8),(r*.92,w),(r*.62,w-.02),(r*.58,w*.5),(r*.62,.02)],16,(0,0),'leaf','#1f1e1d')
    if rim:m.lathe([(r*.6,w*.8),(r*.5,w*.62),(r*.2,w*.72),(0,w*.74)],12,(0,0),'metal',rim)
@prop(solid=[(-1.55,-1.2,-.25,.25,0,2.9),(1.2,1.55,-.25,.25,0,2.9)])
def post_lift(m,z=1.15,h=2.9,color='#c9962a',note=None):
    """Two-post car lift; its arms stand at z. The middle is free for a car, or for something else."""
    for a in(-1,1):
        x=a*1.38;m.box(x-.14,x+.14,-.13,.13,.03,h,'paint',color,'d',.01);m.box(x-.22,x+.22,-.28,.28,0,.03,'metal','#5a5c5c','d');m.box(x-a*.14-.03,x-a*.14+.03,-.09,.09,.1,h-.1,'metal','#3a3a38','b');m.box(x-a*.2-.07,x-a*.2+.07,-.16,.16,z-.32,z+.18,'metal','#6a6c6c','',.01)
        for y in(-1,1):m.tube((x-a*.24,y*.1,z-.08),(x-a*.72,y*.78,z-.08),.04,.035,7,'metal','#4a4c4c');m.lathe([(.06,z-.08),(.06,z-.01),(0,z-.01)],10,(x-a*.72,y*.78),'leaf','#1f1e1d')
        note and m.quad(x-.12,x+.12,1.42,1.42+.24/S().ratio(note),-.134,'sign','#ffffff',S()[note])
    m.box(-1.5,1.5,-.06,.06,h,h+.08,'paint',shade(color,.9),'',.01);m.pipe([(1.55,0,.4),(1.62,0,.9),(1.55,0,1.3)],.012,5,'leaf','#1f1e1d');m.box(1.5,1.62,-.09,.09,1.3,1.6,'paint','#8a2a22','',.01)
@prop(solid=[(-.55,.55,-2.1,2.1,-.28,.5)])
def canoe(m,L=4.2,w=.82,h=.36,color='#2f5a4a',inside='#b98a52',wheels=True):
    """A canoe on four bicycle wheels, keel along Y, foot of the hull at z=0."""
    n=12;R=[]
    for i in range(n+1):
        t=2*i/n-1;k=max(.015,(1-abs(t)**2.2));B=w/2*k**.85;z0=.16*abs(t)**5;z1=h+.14*abs(t)**3.2;R.append([(t*L/2,x*B,z0+(z1-z0)*zz) for x,zz in((-1,1),(-.98,.55),(-.72,.14),(0,0),(.72,.14),(.98,.55),(1,1))])
    f=lambda p,s=1,o=0:(math.copysign(max(0,abs(p[1])-.012*o),p[1]),p[0]*(1-.004*o),p[2]+.012*o*(abs(p[1])<w*.46))
    for A,B in zip(R,R[1:]):
        for j in range(6):Q=[f(A[j]),f(B[j]),f(B[j+1]),f(A[j+1])];m.poly(Q[::-1],'gloss',color if 0<j<5 else shade(color,1.05),True);q=[f(A[j],.955,1),f(B[j],.955,1),f(B[j+1],.955,1),f(A[j+1],.955,1)];m.poly(q[1:]+q[:1],'grain',inside,True)
    for s in(0,6):m.pipe([f(r[s]) for r in R],.014,5,'grain','#8a5a34')
    for y in(-.95,.95):m.box(-w/2*.74,w/2*.74,y-.11,y+.11,h-.07,h-.05,'grain','#a87a48')
    if wheels:
        for y in(-1.1,1.1):
            m.tube((-w/2-.14,y,-.02),(w/2+.14,y,-.02),.013,.013,6,'metal','#6a6c6c')
            for a in(-1,1):
                x=a*(w/2+.1);c=[(x,y+.24*math.cos(t),-.02+.24*math.sin(t)) for t in np.linspace(0,2*math.pi,17)];m.pipe(c,.017,5,'leaf','#1f1e1d')
                for t in np.arange(6)*math.pi/3:m.tube((x,y,-.02),(x,y+.23*math.cos(t),-.02+.23*math.sin(t)),.003,.003,3,'chrome','#c9cccc','')
@prop()
def tool_chest(m,w=.75,d=.45,h=1.05,color='#a82a20'):
    m.box(-w/2,w/2,-d/2,d/2,.12,h,'gloss',color,'',.008);[m.lathe([(0,0),(.04,.0),(.05,.05),(.04,.1),(0,.1)],8,(a*(w/2-.08),b*(d/2-.08)),'leaf','#1f1e1d') for a in(-1,1) for b in(-1,1)];z=.17
    for i,k in enumerate((.2,.16,.13,.1,.1,.08)):
        o=.09 if i==4 else 0;m.box(-w/2+.025,w/2-.025,-d/2-.008-o,-d/2,z,z+k-.012,'gloss',shade(color,1.06),'b' if not o else '');m.box(-w/2+.1,w/2-.1,-d/2-.026-o,-d/2-.008-o,z+k-.04,z+k-.025,'chrome','#c9cccc','b')
        if o:m.box(-w/2+.04,w/2-.04,-d/2-o+.01,-d/2,z+k-.02,z+k-.011,'metal','#8a8c8c','d')
        z+=k
    m.box(-w/2+.02,w/2-.02,-d/2+.02,d/2-.02,h,h+.006,'leaf','#23211f','d');r=random.Random(4)
    for i in range(6):x,y,t=r.uniform(-.25,.25),r.uniform(-.12,.12),r.uniform(0,3);l=r.uniform(.07,.13);m.tube((x-l*math.cos(t),y-l*math.sin(t),h+.016),(x+l*math.cos(t),y+l*math.sin(t),h+.016),.008,.006,5,'chrome','#c9cccc')
@prop()
def workbench(m,w=2.2,d=.7,h=.92,wood='#8a6238'):
    m.box(-w/2,w/2,-d/2,d/2,h-.06,h,'grain',wood,'',.008)
    for a in(-1,1):
        for b in(-1,1):m.box(a*(w/2-.08)-.045,a*(w/2-.08)+.045,b*(d/2-.08)-.045,b*(d/2-.08)+.045,0,h-.06,'grain',shade(wood,.8),'ud')
    m.box(-w/2+.05,w/2-.05,-d/2+.1,d/2-.05,.28,.31,'grain',shade(wood,.85),'');x=-w/2+.3
    m.box(x-.09,x+.09,-d/2+.0,-d/2+.2,h,h+.05,'metal','#3f5a6a','d',.008);m.box(x-.075,x+.075,-d/2+.02,-d/2+.07,h+.05,h+.15,'metal','#3f5a6a','d',.006);m.box(x-.075,x+.075,-d/2-.05,-d/2-.0,h+.03,h+.15,'metal','#3f5a6a','',.006);m.tube((x-.09,-d/2-.1,h+.06),(x+.09,-d/2-.1,h+.06),.007,.007,5,'chrome','#c9cccc');m.tube((x,-d/2-.1,h+.06),(x,-d/2,h+.06),.012,.012,6,'chrome','#c9cccc');r=random.Random(8)
    for i in range(5):m.lathe([(.05,.31),(.05,.31+.1+.05*r.random()),(.044,.44),(0,.44)],9,(-w/2+.3+i*.34,.02*r.randint(-3,3)),'metal',r.choice(['#7a2a22','#3f5a6a','#b98a2a','#5a5c58']))
@prop(solid=())
def pegboard(m,w=2.0,h=.9,seed=2):
    """Tools on a board, with painted outlines; one place is empty."""
    m.box(-w/2,w/2,-.012,0,0,h,'grain','#b99a68','b');r=random.Random(seed);n=11
    for i in range(n):
        x=-w/2+.12+i*(w-.24)/(n-1);z=h-.12;l=.18+.03*(i%6);C='#9a9c9c';o=i==7
        if o:m.box(x-.03,x+.03,-.0135,-.012,z-l-.02,z+.02,'paint','#8a2a22','b');m.box(x-.075,x+.075,-.0135,-.012,z-.03,z+.03,'paint','#8a2a22','b');continue
        if i%4==0:m.box(x-.012,x+.012,-.03,-.014,z-l,z,'metal',C);m.lathe([(0,0),(.026,0),(.026,.012),(0,.012)],8,(x,0),'metal',C);m.box(x-.03,x+.03,-.03,-.014,z-.01,z+.04,'metal',C);m.box(x-.026,x+.026,-.03,-.014,z-l-.04,z-l,'metal',C)
        elif i%4==1:m.tube((x,-.03,z-l),(x,-.03,z-.08),.005,.005,5,'chrome',C);m.tube((x,-.03,z-.08),(x,-.03,z+.03),.015,.012,7,'gloss',('#b5281f','#d9a03a')[i%8//4])
        elif i%4==2:m.tube((x,-.03,z-l-.06),(x,-.03,z),.013,.011,6,'grain','#a87a48');m.box(x-.06,x+.05,-.048,-.014,z,z+.04,'metal','#6a6c6c')
        else:
            for a in(-1,1):m.pipe([(x+a*.004,-.025,z+.03),(x+a*.016,-.025,z-.03),(x+a*.02,-.025,z-l)],.007,5,'gloss','#a82a20')
    for i in range(6):x=-w/2+.15+i*.33;m.lathe([(.035,.05),(.04,.13),(.037,.13),(.032,.06)],8,(x,-.055),'gloss',('#3f6f73','#a8442c','#c9a24a')[i%3])
@prop(solid=())
def hubcaps(m,n=19,cols=5,step=.36,seed=3):
    """None of them match."""
    r=random.Random(seed)
    for i in range(n):
        R=r.uniform(.12,.165);x,z=(i%cols-(cols-1)/2)*step+r.uniform(-.02,.02),-(i//cols)*step+r.uniform(-.02,.02);k=r.choice([0,5,6,8]);q=Mesh();q.lathe([(R,0),(R*.95,.022),(R*.62,.016),(R*.22,.036),(0,.044)],11,(0,0),'chrome',r.choice(['#c9cccc','#b9bab4','#a8a498','#d4d4cc']));[q.box(R*.44*math.cos(t)-.012,R*.44*math.cos(t)+.012,R*.44*math.sin(t)-.012,R*.44*math.sin(t)+.012,.018,.022,'paint','#23211f','d') for t in np.arange(k)*2*math.pi/max(k,1)]
        m.add(q,(x,0,z),0,1,90)
@prop()
def drum(m,color='#3f5a6a',h=.88,r=.29,label=None):
    m.lathe([(r,0),(r,h*.32),(r*1.03,h*.335),(r,h*.35),(r,h*.65),(r*1.03,h*.665),(r,h*.68),(r,h),(r*.95,h),(r*.95,h-.02),(0,h-.02)],16,(0,0),'metal',color);m.lathe([(r+.002,h*.42),(r+.002,h*.6)],16,(0,0),'paint','#d8d0b8');label and m.quad(-.13,.13,h*.43,h*.59,-r-.006,'sign','#ffffff',S()[label])
@prop()
def compressor(m,color='#8a2a22'):
    q=Mesh();q.lathe([(0,-.45),(.12,-.42),(.17,-.36),(.17,.36),(.12,.42),(0,.45)],14,(0,0),'gloss',color);m.add(q,(0,0,.3),90,1,90);[m.box(x-.02,x+.02,-.14,.14,0,.18,'metal',DK) for x in(-.28,.28)];m.box(-.2,.05,-.1,.1,.47,.64,'metal','#3a3a38','',.01);m.lathe([(0,.46),(.09,.46),(.09,.66),(0,.66)],10,(.2,0),'metal','#6a6c6c');m.pipe([(.2,0,.66),(.05,-.05,.74),(-.1,0,.64)],.01,5,'chrome','#c9cccc')
@prop(solid=())
def roller_door(m,w=3.0,h=2.8,color='#a9a498'):
    n=16;[m.poly([(-w/2,-.012 if k else -.03,h*(i+k*.5)/n),(w/2,-.012 if k else -.03,h*(i+k*.5)/n),(w/2,-.03 if k else -.012,h*(i+k*.5+.5)/n),(-w/2,-.03 if k else -.012,h*(i+k*.5+.5)/n)],'metal',color) for i in range(n) for k in(0,1)];[m.box(a*(w/2+.05)-.05,a*(w/2+.05)+.05,-.09,0,0,h+.1,'metal','#5a5c58','bd') for a in(-1,1)];m.box(-w/2-.1,w/2+.1,-.36,0,h,h+.36,'metal',shade(color,.85),'b',.03);m.box(-.12,.12,-.05,-.02,.5,.54,'metal',DK)
@prop(solid=())
def radio(m,color='#a8442c'):
    m.box(-.15,.15,-.05,.05,0,.18,'gloss',color,'d',.012);m.lathe([(0,0),(.055,0),(.055,.004),(0,.004)],12,(0,0),'paint','#23211f');q=Mesh();q.lathe([(.058,0),(.058,.008),(0,.004)],14,(0,0),'metal','#3a3a38');m.add(q,(-.07,-.05,.09),0,1,90);m.quad(.0,.13,.1,.15,-.0515,'glow','#ffcf7a');m.tube((.05,-.05,.05),(.05,-.065,.05),.014,.014,8,'chrome','#c9cccc');m.tube((.1,-.05,.05),(.1,-.065,.05),.014,.014,8,'chrome','#c9cccc');m.tube((.12,.03,.18),(.28,.05,.5),.003,.002,4,'chrome','#c9cccc')
@prop(solid=())
def dog_bed(m,color='#6a4a3a'):
    c=[(.36*math.cos(t),.27*math.sin(t),.07) for t in np.linspace(0,2*math.pi,15)];m.pipe(c,.075,8,'weave',color);m.lathe([(.33,.045),(.2,.05),(0,.035)],14,(0,0),'weave',shade(color,1.5));m.tube((-.1,-.04,.08),(.08,.03,.08),.012,.012,6,'leaf','#ece4d0')
