"""Things of the cafe; most of them serve other rooms too."""
import math,random
from lib import prop,Mesh,Sheet,shade,mix
from core import P,jar
@prop(solid=[(-.38,.38,-.26,.28,0,.46)])
def espresso(m,body='#a83a2c',steel='#c9cccc'):
    """Two-group machine. Its working side is +Y here (staff), its back with the badge shows to the customer at -Y."""
    m.box(-.36,.36,-.24,.2,.09,.4,'chrome',steel,'',.02);m.box(-.38,.38,-.255,-.235,.12,.42,'gloss',body,'',.01);m.box(-.38,-.355,-.24,.22,.12,.42,'gloss',body,'',.01);m.box(.355,.38,-.24,.22,.12,.42,'gloss',body,'',.01)
    m.box(-.34,.34,.02,.27,.05,.085,'chrome',steel,'',.008);[m.tube((x,y,0),(x,y,.09),.02,.02,8,'metal','#2b2a2a') for x in(-.3,.3) for y in(-.18,.2)]
    for x in(-.17,.17):
        m.tube((x,.25,.27),(x,.25,.34),.04,.04,12,'chrome',steel);m.box(x-.035,x+.035,.18,.25,.3,.36,'chrome',steel);m.tube((x,.25,.235),(x,.25,.27),.034,.036,12,'metal','#8a8d8d');m.tube((x,.28,.255),(x,.42,.235),.011,.015,8,'grain','#2b1a10')
    for x in(-.32,.32):m.pipe([(x,.21,.36),(x,.27,.33),(x*1.04,.29,.18)],.006,6,'chrome',steel);m.lathe([(.02,.375),(.024,.39),(.02,.405)],8,(x,.23),'grain','#2b1a10')
    m.pipe([(-.34,-.2,.43),(-.34,-.2,.455),(.34,-.2,.455),(.34,-.2,.43)],.006,6,'chrome',steel);m.pipe([(-.34,.16,.43),(-.34,.16,.455),(.34,.16,.455),(.34,.16,.43)],.006,6,'chrome',steel)
    for i in range(6):
        for j in range(3):
            x,y=-.27+i*.108,-.12+j*.1;m.lathe([(.034,.402),(.038,.46),(.034,.46),(.03,.41)],9,(x,y),'gloss',['#e8e0cc','#a8442c','#3f6f73'][(i*2+j)%3])
    m.lathe([(0,.24),(.05,.24)],16,(0,0),'metal','#c9a24a');m.quad(-.1,.1,.22,.33,-.2595,'metal','#c9a24a')
@prop()
def grinder(m,color='#2b2a2a'):
    m.box(-.075,.075,-.1,.1,0,.04,'metal',color,'',.008);m.box(-.06,.06,-.075,.05,.04,.3,'metal',color,'',.012);m.tube((0,.05,.17),(0,.11,.15),.014,.012,8,'metal','#8a8d8d');m.lathe([(.03,.3),(.045,.32),(.085,.46),(.085,.47),(0,.475)],12,(0,-.01),'pane','#cfd6d0');m.lathe([(0,.315),(.043,.32),(.074,.42),(0,.425)],10,(0,-.01),'leaf','#3a2010')
@prop()
def pastry_case(m,w=.95,d=.5,h=.5,wood='#5a3a22',seed=2,flag=False):
    """Glass case for a counter top, filled."""
    r=random.Random(seed);m.box(-w/2,w/2,-d/2,d/2,0,.05,'grain',wood,'',.006);m.box(-w/2,w/2,-d/2+.08,d/2,h-.02,h,'grain',wood,'',.004)
    for x in(-w/2,w/2-.018):m.box(x,x+.018,d/2-.018,d/2,.05,h-.02,'grain',wood,'ud');m.box(x,x+.018,-d/2+.08,-d/2+.098,.05,h-.02,'grain',wood,'ud')
    m.poly([(-w/2,-d/2+.005,.05),(w/2,-d/2+.005,.05),(w/2,-d/2+.085,h-.02),(-w/2,-d/2+.085,h-.02)],'pane','#e4ecea');m.box(-w/2+.02,w/2-.02,-d/2+.13,d/2-.03,.255,.262,'pane','#e4ecea')
    for z,y0,n in((.055,-.13,5),(.267,-.07,4)):
        for i in range(n):
            x=-w/2+.12+(w-.24)*i/(n-1);k=(i*3+int(z*20))%5;y=y0+.08;m.lathe([(.05,z),(.082,z+.012),(.078,z+.014),(0,z+.008)],12,(x,y),'gloss','#ece6d6')
            for j in range(3):pastry(m,k,x+(-.034,.034,0)[j],y+(-.025,-.02,.04)[j],z+.014,r)
    if flag:m.tube((.2,-.1,.06),(.2,-.1,.17),.002,.002,4,'grain','#c9a86a');m.quad(.2,.27,.135,.17,-.1,'leaf','#a83a2c')
def pastry(m,k,x,y,z,r):
    if k==0:                                                                      # croissant
        for i in range(5):a=-1.1+i*.55;m.lathe([(0,z),(.016-.004*abs(i-2),z+.006),(.017-.004*abs(i-2),z+.02),(0,z+.032-.004*abs(i-2))],7,(x+.034*math.sin(a),y+.03*math.cos(a)-.02),'leaf',['#c9853a','#b87430'][i%2])
    elif k==1:m.lathe([(.02,z),(.028,z+.03),(.036,z+.035),(.03,z+.05),(0,z+.058)],9,(x,y),'leaf','#8a5228')   # muffin
    elif k==2:m.lathe([(.035,z),(.038,z+.008),(.028,z+.014),(0,z+.015)],10,(x,y),'leaf','#b5793c');[m.lathe([(.006,z+.013),(0,z+.019)],5,(x+.018*math.cos(q*2.1),y+.018*math.sin(q*2.1)),'leaf','#33190c') for q in range(3)]
    elif k==3:m.lathe([(.014,z+.008),(.024,z),(.037,z+.008),(.037,z+.02),(.025,z+.028),(.014,z+.02)],10,(x,y),'leaf','#a8622c')   # cider doughnut
    else:m.box(x-.028,x+.028,y-.022,y+.022,z,z+.035,'leaf','#5a2f1a','',.006);m.box(x-.027,x+.027,y-.021,y+.021,z+.034,z+.04,'leaf','#f0e2c4','d')
@prop()
def till(m):
    """Tablet on a stand with a tip jar's worth of dents."""
    m.box(-.09,.09,-.07,.07,0,.012,'metal','#2b2a2a','',.004);m.tube((0,.02,.012),(0,0,.12),.012,.012,8,'metal','#2b2a2a');q=Mesh();q.box(-.125,.125,-.006,.006,0,.17,'paint','#e4e2dc','',.004);m.add(q,(0,.02,.1),180,1,-22)
    q=Mesh();q.quad(-.112,.112,.012,.158,-.0095,'glow','#8fa6a0');m.add(q,(0,.02,.1),180,1,-22)
@prop(solid=())
def cup_tower(m,n=12,color='#e8e0cc'):
    for i in range(n):z=i*.013;m.lathe([(.028,z),(.04,z+.1),(.042,z+.1),(.042,z+.106)] if i==n-1 else [(.0385,z+.087),(.04,z+.1)],10,(0,0),'leaf',color)
    m.lathe([(.042,n*.013+.093),(0,n*.013+.093)],10,(0,0),'leaf',shade(color,.7))
@prop()
def sink(m,w=.9,d=.55,steel='#b9bcbc'):
    m.box(-w/2,w/2,-d/2,d/2,.0,.9,'paint','#d8d2c2','u');a,b,c,e=-.2,.2,-.18,.14;t=.9
    for q in((-w/2,w/2,-d/2,c),(-w/2,w/2,e,d/2),(-w/2,a,c,e),(b,w/2,c,e)):m.box(q[0],q[1],q[2],q[3],t,t+.03,'metal',steel,'d')
    m.poly([(a,c,t-.17),(b,c,t-.17),(b,e,t-.17),(a,e,t-.17)],'metal',shade(steel,.8))
    for Q in([(a,c),(a,e)],[(a,e),(b,e)],[(b,e),(b,c)],[(b,c),(a,c)]):m.poly([(*Q[1],t-.17),(*Q[0],t-.17),(*Q[0],t+.03),(*Q[1],t+.03)][::-1],'metal',shade(steel,.9))
    m.pipe([(0,.2,t+.03),(0,.2,t+.27),(0,.14,t+.32),(0,.06,t+.27)],.012,8,'chrome',steel);m.box(-.09,.09,.18,.22,t+.03,t+.06,'chrome',steel)
@prop()
def fridge(m,w=.7,d=.68,h=1.85,color='#e4e0d4'):
    m.box(-w/2,w/2,-d/2+.05,d/2,.06,h,'gloss',color,'',.02);m.box(-w/2,w/2,-d/2,-d/2+.045,.09,h*.66,'gloss',color,'',.015);m.box(-w/2,w/2,-d/2,-d/2+.045,h*.67,h-.005,'gloss',color,'',.015)
    for z0,z1 in((h*.4,h*.62),(h*.7,h*.85)):m.pipe([(-w/2+.07,-d/2,z0),(-w/2+.07,-d/2-.04,z0+.02),(-w/2+.07,-d/2-.04,z1-.02),(-w/2+.07,-d/2,z1)],.008,6,'chrome','#c9cccc')
@prop()
def stove(m,w=.76,d=.65):
    m.box(-w/2,w/2,-d/2+.03,d/2,.08,.9,'gloss','#d8d6d0','',.01);m.box(-w/2,w/2,-d/2,d/2,.9,.925,'metal','#2b2a2a','',.005);m.box(-w/2+.05,w/2-.05,-d/2+.005,-d/2+.03,.2,.68,'gloss','#22201e');m.pipe([(-.26,-d/2+.01,.74),(-.26,-d/2-.035,.74),(.26,-d/2-.035,.74),(.26,-d/2+.01,.74)],.008,6,'chrome','#c9cccc')
    for i in range(5):m.tube((-.28+i*.14,-d/2+.03,.83),(-.28+i*.14,-d/2,.83),.02,.017,10,'metal','#2b2a2a')
    for a in(-1,1):
        for b in(-1,1):m.lathe([(.05,.925),(.09,.94),(.085,.945),(.045,.93)],10,(a*.19,b*.15),'metal','#1c1b1b')
    m.lathe([(.09,.946),(.12,.955),(.12,1.1),(.115,1.1),(.112,.96),(0,.958)],14,(-.19,.15),'metal','#a8442c');m.lathe([(.116,1.05),(0,1.05)],12,(-.19,.15),'leaf','#9a5a24')
@prop(solid=())
def glove_board(m,w=1.15,h=.95,n=41,seed=4):
    """Cork board with lost single gloves, pinned in pairs that do not match."""
    r=random.Random(seed);C=['#a83a2c','#3f6f73','#d9a03a','#4a5a3a','#6a4a7a','#e4dcc8','#33302e','#b5672f','#5f86a8','#c98a9a'];m.box(-w/2,w/2,-.02,0,0,h,'leaf','#b08a58','b')
    for q in((-w/2-.03,w/2+.03,-.03,0),(-w/2-.03,w/2+.03,h,h+.03),(-w/2-.03,-w/2,0,h),(w/2,w/2+.03,0,h)):m.box(q[0],q[1],-.032,0,q[2],q[3],'grain','#5a3a22','b')
    cols=9
    for i in range(n):
        x=-w/2+.1+(w-.2)*((i%cols)+(.18 if i%2==0 else -.18)*.4)/(cols-1);z=h-.17-(i//cols)*.17;q=Mesh();c=C[(i*7+i//3)%10];s=1 if i%2 else -1;a=.026
        pts=[(-a,-.05),(a,-.05),(a,-.012),(a*1.1,.0),(a*1.02,.045),(a*.75,.052),(a*.55,.05),(a*.4,.06),(a*.1,.062),(-a*.1,.058),(-a*.35,.062),(-a*.6,.055),(-a*.95,.05),(-a*1.1,.0)] if i%4 else [(-a,-.05),(a,-.05),(a*1.15,.0),(a*1.0,.045),(a*.5,.06),(-a*.5,.06),(-a*1.0,.045),(-a*1.15,.0)]
        P_=[(s*p[0],0,p[1]) for p in pts][::s];th=[(a*1.0,0,-.02),(a*1.95,0,.008),(a*1.8,0,.026),(a*1.02,0,.014)];th=[(s*p[0],0,p[2]) for p in th][::s]
        for Q in(P_,th):
            q.poly([(p[0],-.013,p[2]) for p in Q],'weave',c)
            for j in range(len(Q)):p,t=Q[j],Q[(j+1)%len(Q)];q.poly([(p[0],0,p[2]),(t[0],0,t[2]),(t[0],-.013,t[2]),(p[0],-.013,p[2])],'weave',shade(c,.8))
        q.quad(-a*1.02,a*1.02,-.052,-.032,-.0175,'weave',shade(c,.6 if i%3 else 1.35));q.box(-.004,.004,-.02,-.013,.03,.038,'gloss','#d8d2c2')
        g=r.uniform(-.22,.22);co,si=math.cos(g),math.sin(g);q.v=[(X*co-Z*si,Y,X*si+Z*co) for X,Y,Z in q.v];m.add(q,(x,-.02,z))
@prop(solid=[(-.3,.3,-.3,.3,0,1.6)])
def easel(m,picture='light_4',w=.62,wood='#8a6238'):
    """A painter's easel with an unfinished canvas."""
    for a in(-1,1):m.tube((a*.27,-.16,0),(a*.05,.0,1.62),.014,.012,6,'grain',wood)
    m.tube((0,.3,0),(0,.02,1.5),.014,.012,6,'grain',wood);m.box(-.33,.33,-.16,-.06,.72,.745,'grain',wood);h=w/P().ratio(picture);q=Mesh();q.box(-w/2,w/2,0,.022,0,h,'weave','#ece6d6','',0);u=P()[picture];q.quad(-w/2+.004,w/2-.004,.004,h-.004,-.004,'print','#ffffff',u);q.quad(-w/2+.004,-w/2+w*.36,.004,h*.52,-.0085,'weave','#ece6d6');m.add(q,(0,-.12,.748),0,1,-5)
    for i,c in enumerate(('#a83a2c','#e8c04a','#24425a','#ece4d4')):m.tube((-.2+i*.07,-.13,.752),(-.17+i*.07,-.09,.752),.008,.01,6,'leaf',c)
@prop(solid=())
def menu_board(m,name='menu',w=1.6,sheet='sign',frame='#5a3a22'):
    h=w/Sheet(sheet).ratio(name);m.box(-w/2-.04,w/2+.04,-.02,0,-.04,h+.04,'grain',frame,'b',.006);m.quad(-w/2,w/2,0,h,-.0245,'sign','#ffffff',Sheet(sheet)[name])
@prop(solid=())
def goose_poster(m,w=.32,sheet='sign'):h=w/Sheet(sheet).ratio('goose');m.quad(-w/2,w/2,0,h,-.004,'sign','#ffffff',Sheet(sheet)['goose'])
@prop(solid=[(-.21,.21,-.15,.15,0,.26)])
def crate(m,wood='#a07a48',fill='apples',w=.42,d=.3,h=.24):
    for y in(-d/2,d/2-.012):
        for k in range(3):m.box(-w/2,w/2,y,y+.012,.012+k*h/3,h/3*(k+1)-.008,'grain',shade(wood,(.95,1.05,1)[k]))
    for x in(-w/2,w/2-.018):m.box(x,x+.018,-d/2+.012,d/2-.012,0,h-.008,'grain',wood)
    m.box(-w/2+.02,w/2-.02,-d/2+.012,d/2-.012,0,.012,'grain',wood);r=random.Random(3)
    if fill=='apples':
        for i in range(5):
            for j in range(4):x,y,z=-w/2+.06+i*.075,-d/2+.05+j*.066,h-.075+r.uniform(0,.03);m.lathe([(0,z),(.03,z+.012),(.036,z+.035),(.024,z+.062),(0,z+.056)],7,(x,y),'gloss',['#a82c22','#b8452a','#c98a2a','#8a9a3a'][r.randrange(4)])
