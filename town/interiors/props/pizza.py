"""Things of the pizza counter; booth, ladder, cooler, neon and boxes serve diner and store too."""
import math,random,sys
from lib import prop,Mesh,Sheet,shade,mix,H
from core import P,bend
sys.path.insert(0,H+'/tex')
def pie(m,x,y,z,r=.2,seed=1,slices=8,gone=0,stand=False,n=16):
    """A pizza: crust, cheese, things on it. gone: slices already sold."""
    q=random.Random(seed);k=2*math.pi/n;m.lathe([(0,z),(r*1.12,z+.002),(r*1.12,z+.006),(0,z+.004)],n,(x,y),'metal','#b9bcbc');top=n-round(gone*n/slices)
    m.lathe([(r*.86,z+.012),(r*.97,z+.007),(r,z+.02),(r*.95,z+.03),(r*.86,z+.02)],top,(x,y),'leaf','#b9793a',True,(0,360*top/n));m.lathe([(r*.88,z+.021),(0,z+.021)],top,(x,y),'leaf',q.choice(['#e0a63c','#d98f35','#e6bd66']),False,(0,360*top/n))
    c=q.choice(['#9a2a1c','#9a2a1c','#3f5a2a','#f0e6c8','#7a5a3a'])
    for i in range(int(14*top/n)):a=q.uniform(.15,k*top-.15);e=r*.74*math.sqrt(q.random())+.01;m.lathe([(r*.085,z+.0225),(r*.075,z+.0265),(0,z+.0268)],6,(x+e*math.cos(a),y+e*math.sin(a)),'leaf',shade(c,q.uniform(.85,1.15)))
@prop(solid=())
def pizza(m,r=.2,seed=1,gone=0):pie(m,0,0,0,r,seed,gone=gone)
@prop()
def pie_case(m,w=2.2,d=.6,h=.42,flag=True):
    """Glass case with whole pies; one slice in it is reserved."""
    m.box(-w/2,w/2,-d/2,d/2,0,.045,'metal','#b9bcbc','',.004);m.box(-w/2,w/2,-d/2+.12,d/2,h-.02,h,'metal','#b9bcbc','',.004)
    for i in range(4):x=-w/2+(w-.02)*i/3;m.box(x,x+.02,d/2-.02,d/2,.045,h-.02,'metal','#b9bcbc','ud');m.tube((x+.01,-d/2+.01,.045),(x+.01,-d/2+.13,h-.02),.008,.008,4,'metal','#b9bcbc','')
    m.poly([(-w/2,-d/2+.008,.045),(w/2,-d/2+.008,.045),(w/2,-d/2+.125,h-.02),(-w/2,-d/2+.125,h-.02)],'pane','#e4ecea');m.box(-w/2+.05,w/2-.05,-d/2+.16,-d/2+.2,h-.035,h-.022,'glow','#ffd9a0')
    n=int(w/.52)
    for i in range(n):pie(m,-w/2+w*(i+.5)/n,.02,.048,.215,seed=i+1,gone=(0,3,5,2,7)[i%5])
    if flag:x=-w/2+w*4.5/n if n>4 else -w/2+w*(n-.5)/n;m.tube((x+.09,.07,.07),(x+.09,.07,.24),.0025,.0025,4,'grain','#c9a86a');m.quad(x+.09,x+.21,.17,.23,.07,'sign','#ffffff',Sheet('sign')['reserved'])
@prop()
def deck_oven(m,w=1.5,d=1.0):
    """Two decks; the upper door stands open and the fire shows. Front at -Y."""
    st='#a9acac'
    for x in(-w/2+.05,w/2-.05):
        for y in(-d/2+.08,d/2-.08):m.box(x-.03,x+.03,y-.03,y+.03,0,.45,'metal','#2b2a2a','ud')
    m.box(-w/2,w/2,-d/2+.05,d/2,.45,.98,'metal',st,'',.008);m.box(-w/2,w/2,.1,d/2,1.0,1.53,'metal',st,'lr')
    for a,b in((-w/2,-w/2+.05),(w/2-.05,w/2)):m.box(a,b,-d/2+.05,d/2,1.0,1.53,'metal',st,'')
    m.box(-w/2+.05,w/2-.05,-d/2+.05,.1,1.0,1.1,'metal',st,'lrb');m.box(-w/2+.05,w/2-.05,-d/2+.05,.1,1.38,1.53,'metal',st,'lrb');a,b=-w/2+.05,w/2-.05
    m.quad(a,b,1.1,1.38,.095,'glow','#7a2408');m.poly([(a,-d/2+.06,1.1005),(b,-d/2+.06,1.1005),(b,.1,1.1005),(a,.1,1.1005)],'brick','#8a5a44');m.box(a+.05,b-.05,.06,.09,1.12,1.15,'glow','#ff8a2a')
    for u,v,z0,z1 in((-w/2+.08,w/2-.3,.6,.86),):m.box(u,v,-d/2+.02,-d/2+.05,z0,z1,'metal',shade(st,.8),'b',.006);m.pipe([(u+.1,-d/2+.02,z1-.05),(u+.1,-d/2-.05,z1-.05),(v-.1,-d/2-.05,z1-.05),(v-.1,-d/2+.02,z1-.05)],.012,6,'metal','#2b2a2a')
    q=Mesh();q.box(-w/2+.08,w/2-.3,-.03,0,0,.27,'metal',shade(st,.75),'',.006);m.add(q,(0,-d/2+.05,1.09),0,1,84)
    for z in(.7,1.26):
        for i in range(2):m.tube((w/2-.15,-d/2+.05,z+i*.1-.03),(w/2-.15,-d/2+.015,z+i*.1-.03),.028,.024,10,'paint',['#22201e','#a83a2c'][i])
    pie(m,-.35,-.15,1.105,.2,3);pie(m,.18,-.12,1.105,.2,2);m.box(-.35,.35,-.1,d/2,1.53,1.9,'metal',shade(st,.9),'d');m.tube((0,.2,1.9),(0,.2,3.4),.13,.13,12,'metal',shade(st,.85),'')
@prop(solid=[(-.32,.32,-.55,.55,0,1.9)])
def ladder(m,wood='#b98a4a',h=2.0):
    """Step ladder that has stood here for a while: somebody hung a coat hanger and put a plant on it."""
    for a in(-1,1):m.box(-.012,.012,-.03,.03,0,.01,'grain',wood);m.tube((a*.29,-.5,0),(a*.2,-.05,h),.022,.02,4,'grain',wood);m.tube((a*.27,.5,0),(a*.2,.05,h-.05),.018,.018,4,'grain',shade(wood,.9))
    for i in range(6):t=(i+1)/7;w=.29-.09*t;y=-.5+.45*t;m.box(-w,w,y-.05,y+.06,h*t-.02,h*t,'grain',shade(wood,1.05))
    m.box(-.24,.24,-.13,.13,h,h+.025,'grain',wood,'',.005);m.box(-.23,.23,.3,.32,h*.38,h*.38+.04,'grain',wood)
@prop()
def pizza_boxes(m,n=14,name='box',w=.42):
    r=random.Random(n);u=Sheet('sign')[name]
    for i in range(n):q=Mesh();q.box(-w/2,w/2,-w/2,w/2,0,.043,'leaf','#cbb48a','du' if i<n-1 else 'du');q.flat(-w/2,w/2,-w/2,w/2,.043,'sign' if i==n-1 else 'leaf','#ffffff' if i==n-1 else '#b39c74',u if i==n-1 else None);m.add(q,(r.uniform(-.012,.012),r.uniform(-.012,.012),i*.045),r.uniform(-2.5,2.5))
@prop(solid=None)
def booth(m,w=1.15,vinyl='#8a2a22',wood='#4a2f1c',h=1.15):
    """One bench of a booth, the sitter looks to -Y."""
    m.box(-w/2,w/2,-.24,.2,.0,.34,'paint',wood,'u');m.box(-w/2+.01,w/2-.01,-.26,.14,.34,.46,'weave' if vinyl[1]=='~' else 'gloss',vinyl,'d',.035);m.box(-w/2,w/2,.2,.27,0,h,'grain',wood,'',.008)
    n=5
    for i in range(n):a=-w/2+.015+(w-.03)*i/n;q=Mesh();q.box(a,a+(w-.03)/n,0,.075,0,h-.56,'gloss',vinyl,'b',.022);m.add(q,(0,.13,.47),0,1,-4)
    return dict(seats=[(-w/4,-.03,.46,0),(w/4,-.03,.46,0)])
@prop()
def cooler(m,w=.72,d=.62,h=1.85,color='#a83a2c',seed=1):
    """Glass-door cooler with drinks."""
    r=random.Random(seed);m.box(-w/2,w/2,.25,d/2,0,h,'gloss',color,'f')
    for a,b in((-w/2,-w/2+.035),(w/2-.035,w/2)):m.box(a,b,-d/2,.25,0,h,'gloss',color,'b')
    m.box(-w/2+.035,w/2-.035,-d/2,.25,0,.22,'gloss',shade(color,.7),'lrb');m.box(-w/2+.035,w/2-.035,-d/2,.25,h-.22,h,'gloss',color,'lrb');m.quad(-w/2+.035,w/2-.035,.22,h-.22,.249,'paint','#d8dcd8');m.quad(-w/2+.035,w/2-.035,.22,h-.22,-d/2+.03,'pane','#e4ecea');m.box(-w/2+.05,-w/2+.065,-d/2+.06,-d/2+.075,.25,h-.25,'glow','#e8f0ea','ud');m.pipe([(w/2-.07,-d/2+.03,.8),(w/2-.07,-d/2-.03,.82),(w/2-.07,-d/2-.03,1.18),(w/2-.07,-d/2+.03,1.2)],.008,5,'chrome','#c9cccc')
    s=P();L=['label_11','label_14','label_15','label_06'];C=['#5a2a1c','#d8c23a','#7fa6b8','#8a2f22']
    for k in range(4):
        z=.24+k*(h-.5)/4;m.box(-w/2+.035,w/2-.035,-d/2+.06,.24,z-.012,z,'metal','#b9bcbc','lr')
        for i in range(8):
            if r.random()<.12:continue
            x=-w/2+.09+i*(w-.18)/7;c=(k+i//4)%4;m.lathe([(.03,z),(.031,z+.12),(.011,z+.18),(.012,z+.2),(0,z+.2)],7,(x,-d/2+.13),'gloss',C[c]);m.quad(x-.024,x+.024,z+.03,z+.1,-d/2+.0985,'print','#ffffff',s[L[c]])
@prop(solid=())
def neon(m,text='SLICES',h=.22,color='#ff6a4a',r=.007):
    """Letters of bent glass tube on a frame, foot at z=0."""
    from ink import G,curve
    k=h/6;W=len(text)*5.4*k;x=-W/2+.7*k
    for c in text:
        for st in G.get(c,'').split('|'):
            if st:
                Q=[(int(q[0]),int(q[1])) for q in st.strip('~').split()];Q=[tuple(p) for p in curve(Q,3)] if st[0]=='~' and len(Q)>2 else Q;m.pipe([(x+a*k,-.03,h-b*k) for a,b in Q],r,4,'glow',color)
        x+=5.4*k
    for z in(.12*h,.88*h):m.tube((-W/2,-.012,z),(W/2,-.012,z),.004,.004,4,'metal','#2b2a2a')
@prop(solid=())
def plates(m,n=20,cols=7,step=.27,seed=2):
    """Paper plates drawn on by customers, taped to the wall."""
    r=random.Random(seed);s=Sheet('sign');N=s.like('plate_')
    for i in range(n):
        x=(i%cols-(cols-1)/2)*step+r.uniform(-.02,.02);z=-(i//cols)*step+r.uniform(-.02,.02);R=.115;u=s[N[i%len(N)]];g=r.uniform(-.3,.3);k=14;Q=[(math.cos(2*math.pi*j/k),math.sin(2*math.pi*j/k)) for j in range(k)]
        m.poly([(x+R*(a*math.cos(g)-b*math.sin(g)),-.012,z+R*(a*math.sin(g)+b*math.cos(g))) for a,b in Q],'sign','#ffffff',False,[(u[0]+(u[2]-u[0])*(.5+.48*a),u[1]+(u[3]-u[1])*(.5+.48*b)) for a,b in Q]);m.quad(x-.03,x+.03,z+R-.015,z+R+.012,-.016,'leaf','#d9cfae')
@prop(solid=())
def shaker(m,fill='#8a2f22'):m.lathe([(0,.002),(.026,.002),(.026,.06),(0,.06)],8,(0,0),'leaf',fill);m.lathe([(.03,0),(.032,.085)],9,(0,0),'pane','#e4ecea');m.lathe([(.033,.083),(.033,.1),(.02,.118),(0,.12)],9,(0,0),'metal','#c9cccc')
@prop(solid=())
def napkins(m):m.box(-.055,.055,-.05,.05,0,.14,'chrome','#c9cccc','',.008);m.quad(-.035,.035,.02,.12,-.0545,'leaf','#efeadf')
@prop(solid=())
def peel(m,wood='#b98a4a',L=1.5):
    """Pizza shovel leaning; hang it on a wall at its foot."""
    m.box(-.017,.017,-.03,-.012,0,L-.4,'grain',wood);P_=[(-.17,L-.42),(-.1,L-.46),(.1,L-.46),(.17,L-.42),(.17,L-.08),(.1,L),(-.1,L),(-.17,L-.08)];m.poly([(x,-.03,z) for x,z in P_],'grain',wood)
    for (a,b),(c,d) in zip(P_,P_[1:]+P_[:1]):m.poly([(a,-.012,b),(c,-.012,d),(c,-.03,d),(a,-.03,b)],'grain',shade(wood,.8))
@prop()
def dough_rack(m,w=.55,d=.65,n=9):
    for x in(-w/2,w/2-.025):
        for y in(-d/2,d/2-.025):m.box(x,x+.025,y,y+.025,.06,1.7,'metal','#a9acac')
    for i in range(n):
        z=.2+i*.165;m.box(-w/2+.025,w/2-.025,-d/2+.01,d/2-.01,z,z+.012,'metal','#c9cccc');m.box(-w/2+.025,w/2-.025,-d/2+.01,-d/2+.02,z+.012,z+.05,'metal','#c9cccc','d')
        if i%3!=2:
            for k in range(2):m.lathe([(.07,z+.012),(.075,z+.04),(.04,z+.07),(0,z+.075)],8,(-.12+.24*k,-.14),'leaf','#eadfc4')
@prop()
def mixer(m):
    """Big dough mixer."""
    c='#c9c7bd';m.box(-.28,.28,-.3,.38,0,.12,'gloss',c,'',.03);m.box(-.16,.16,.1,.36,.12,1.15,'gloss',c,'d',.04);m.box(-.17,.17,-.34,.36,1.0,1.36,'gloss',c,'',.06);m.lathe([(.05,.34),(.17,.38),(.24,.55),(.25,.82),(.235,.82),(.22,.56),(0,.42)],16,(0,-.12),'chrome','#c9cccc');m.tube((0,-.12,.55),(0,-.12,1.0),.02,.03,8,'metal','#8a8d8d');m.tube((.17,.1,1.18),(.23,.1,1.18),.03,.03,8,'metal','#a83a2c')
@prop(solid=None)
def sack(m,label='label_12',color='#d9ccae',h=.66,lie=False,sheet='print'):
    """Filled paper sack: a cushion below, flat and sewn at the top. The front is at -Y."""
    n=16;R=[(.185,.10,0),(.232,.148,.05),(.242,.166,.18),(.236,.158,.36),(.226,.112,.5),(.222,.045,.59),(.226,.010,.615),(.226,.008,h)];q=Mesh()
    def at(i,k):
        a,d,z=R[k];t=2*math.pi*i/n;c,s=math.cos(t),math.sin(t);e=.62;w=.012*math.sin(3*t+k*1.7)*(0<k<5);return (math.copysign(abs(c)**e,c)*(a+w),math.copysign(abs(s)**e,s)*(d+w),z*h/.66)
    for k in range(len(R)-1):
        for i in range(n):q.poly([at(i,k),at(i+1,k),at(i+1,k+1),at(i,k+1)],'weave',color if k<6 else shade(color,.72),k<6)
    U=(P() if sheet=='print' else Sheet(sheet))[label];q.poly([(-.125,-.186,.13),(.125,-.186,.13),(.125,-.176,.41),(-.125,-.176,.41)],'print' if sheet=='print' else 'sign','#ffffff',[(U[0],U[1]),(U[2],U[1]),(U[2],U[3]),(U[0],U[3])]);m.add(q,(0,0,0) if not lie else (0,.3,.16),0,1,0 if not lie else 90)
@prop(solid=())
def slip_rail(m,w=.9,n=7):
    m.box(-w/2,w/2,-.03,0,0,.03,'metal','#b9bcbc','b');r=random.Random(7)
    for i in range(n):x=-w/2+.07+i*(w-.14)/(n-1);l=r.uniform(.1,.19);m.quad(x-.04,x+.04,-l,.004,-.0335,'leaf','#f2ecd8');[m.quad(x-.03,x+.01+r.uniform(0,.018),-.03-.02*k,-.026-.02*k,-.038,'leaf','#6a665e') for k in range(int(l/.025))]
