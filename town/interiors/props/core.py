"""Furniture every room uses. Models face -Y (their front), stand on z=0, metres. Colours are options, so that one maker serves many rooms."""
import math,random
import numpy as np
from lib import prop,Mesh,Sheet,shade,mix,H,shelf_z
P=lambda:Sheet('print')
def bend(P,n=4):
    """Smooth line through points."""
    Q=[tuple(2*a-b for a,b in zip(P[0],P[1]))]+list(P)+[tuple(2*a-b for a,b in zip(P[-1],P[-2]))];o=[]
    for a,b,c,d in zip(Q,Q[1:],Q[2:],Q[3:]):
        for k in range(n):t=k/n;o.append(tuple(.5*(2*q+(r-p)*t+(2*p-5*q+4*r-s)*t*t+(3*q-p-3*r+s)*t**3) for p,q,r,s in zip(a,b,c,d)))
    return o+[P[-1]]
def leg4(m,x,y,z,r,co,slot='grain',splay=.03,r1=None):
    for a in(-1,1):
        for b in(-1,1):m.tube((a*(x+splay),b*(y+splay),0),(a*x,b*y,z),r1 or r*.75,r,6,slot,co,'a')
# ---- seats: the sitter looks to -Y
@prop(seats=((0,0,.45,0),))
def chair(m,wood='#6b4526',seat=None):
    """Bentwood cafe chair."""
    m.lathe([(0,.425),(.19,.425),(.205,.437),(.2,.452),(0,.455)],14,(0,0),'grain',seat or shade(wood,1.1));m.lathe([(.175,.395),(.19,.395),(.19,.425),(.175,.425)],14,(0,0),'grain',wood)
    for a in(-1,1):m.tube((a*.17,-.17,0),(a*.14,-.14,.42),.013,.017,6,'grain',wood,'a')
    arc=[(-.17,.20,0),(-.155,.165,.43),(-.165,.2,.7),(-.115,.228,.85),(0,.235,.89),(.115,.228,.85),(.165,.2,.7),(.155,.165,.43),(.17,.20,0)];m.pipe(bend(arc,2),.0145,5,'grain',wood)
    m.pipe(bend([(-.085,.17,.45),(-.095,.205,.66),(-.06,.215,.76),(0,.22,.79),(.06,.215,.76),(.095,.205,.66),(.085,.17,.45)],2),.010,4,'grain',wood);m.lathe([(.158,.205),(.17,.205),(.17,.217),(.158,.217)],14,(0,0),'grain',wood)
@prop(seats=((0,0,.46,0),))
def plain_chair(m,wood='#7a5230',seat=None):
    """Straight wooden chair with slats, as in halls and kitchens."""
    m.box(-.21,.21,-.21,.2,.43,.46,'grain',seat or wood,'',.006)
    for a in(-1,1):m.box(a*.19-.018,a*.19+.018,-.2,-.165,0,.43,'grain',wood,'u');m.tube((a*.185,.22,0),(a*.185,.185,.45),.019,.02,6,'grain',wood,'a');m.tube((a*.185,.185,.45),(a*.185,.255,.92),.02,.014,6,'grain',wood)
    for z,h in((.62,.05),(.73,.05),(.845,.075)):y=.185+(z+h/2-.45)*.149;m.box(-.18,.18,y-.009,y+.009,z,z+h,'grain',wood)
    m.box(-.18,.18,-.19,-.172,.2,.225,'grain',wood,'lr');[m.box(a*.19-.01,a*.19+.01,-.17,.19,.16,.185,'grain',wood,'fb') for a in(-1,1)]
@prop(seats=((0,0,.74,0),),solid=[(-.2,.2,-.2,.2,0,.76)])
def stool(m,wood='#6b4526',metal='#2b2a2a',plate=False):
    m.lathe([(0,.7),(.165,.7),(.18,.715),(.175,.74),(0,.745)],14,(0,0),'grain',wood);leg4(m,.1,.1,.7,.012,metal,'metal',.09,.011)
    m.lathe([(.16,.245),(.172,.245),(.172,.257),(.16,.257)],14,(0,0),'metal',metal)
    if plate:m.box(-.04,.04,-.186,-.172,.712,.732,'metal','#c9a24a')
@prop(seats=((0,-.03,.44,0),),solid=[(-.4,.4,-.38,.42,0,.8)])
def armchair(m,cloth='#5c6b4a',legs='#3d2718'):
    c=cloth;soft(m,-.35,.35,-.33,.34,.14,.33,.04,c);soft(m,-.255,.255,-.39,.2,.31,.475,.06,shade(c,1.1),puff=.018,dent=.045);t=Mesh();soft(t,-.33,.33,0,.18,0,.63,.075,c,puff=.015);m.add(t,(0,.2,.28),0,1,-13)
    t=Mesh();soft(t,-.245,.245,-.01,.12,0,.42,.055,shade(c,1.08),puff=.025);m.add(t,(0,.12,.44),0,1,-13)
    for a in(-1,1):
        soft(m,a*.325-.085,a*.325+.085,-.37,.32,.15,.60,.075,c)
        for y in(-.29,.3):m.tube((a*.31,y,0),(a*.29,y,.15),.015,.022,6,'grain',legs,'a')
    soft(m,.262,.39,-.32,-.04,.585,.611,.02,'#b9925a',skip='d')                     # a worn arm, patched
def soft(m,x0,x1,y0,y1,z0,z1,r,color,slot='weave',puff=0,dent=0,skip='d'):
    """Stuffed box: round edges, faces that swell by `puff`, a hollow of `dent` where somebody sits."""
    lo,hi=np.array([x0,y0,z0]),np.array([x1,y1,z1]);r=min(r,*((hi-lo)*.49));mid=puff or dent;no={dict(l=(0,0),r=(0,1),f=(1,0),b=(1,1),d=(2,0),u=(2,1))[k] for k in skip}
    def at(q):
        q=np.array(q);k=np.clip(q,lo+r,hi-r);d=q-k;L=np.linalg.norm(d);return k+d*(r/L if L>1e-9 else 0)
    for ax in range(3):
        a,b=[(1,2),(2,0),(0,1)][ax];A=[lo[a],lo[a]+r]+([(lo[a]+hi[a])/2] if mid else [])+[hi[a]-r,hi[a]];B=[lo[b],lo[b]+r]+([(lo[b]+hi[b])/2] if mid else [])+[hi[b]-r,hi[b]]
        for k in(0,1):
            if (ax,k) in no:continue
            G={}
            for i,u in enumerate(A):
                for j,v in enumerate(B):
                    q=[0,0,0];q[ax]=(lo,hi)[k][ax];q[a]=u;q[b]=v;p=at(q);w=1.0 if mid and i==2 and j==2 else .55 if mid and 0<i<4 and 0<j<4 and (i==2 or j==2) else 0
                    p[ax]+=(puff*(1 if k else -1)-(dent if (ax,k)==(2,1) else 0))*w;G[i,j]=p
            for i in range(len(A)-1):
                for j in range(len(B)-1):Q=[G[i,j],G[i+1,j],G[i+1,j+1],G[i,j+1]];m.poly(Q if k else Q[::-1],slot,color,True)
@prop(solid=None)
def bench(m,L=1.6,wood='#6b4526',back=True,cushion=None):
    """Wall bench; seats every .55 m."""
    m.box(-L/2,L/2,-.22,.22,.4,.44,'grain',wood,'',.008);n=max(2,round(L/1.1)+1)
    for i in range(n):x=-L/2+.08+(L-.16)*i/(n-1);m.box(x-.025,x+.025,-.19,.2,0,.4,'grain',shade(wood,.9),'u')
    m.box(-L/2+.05,L/2-.05,-.15,-.12,.3,.4,'grain',shade(wood,.9),'u')
    if back:m.box(-L/2,L/2,.19,.225,.44,.98,'grain',wood,'d',.008);m.box(-L/2-.0,L/2+.0,.17,.24,.98,1.02,'grain',shade(wood,1.1),'',.008)
    if cushion:m.box(-L/2+.02,L/2-.02,-.21,.185,.44,.5,'weave',cushion,'d',.02)
    k=max(1,int(L/.6));return dict(seats=[(-L/2+L*(i+.5)/k,-.02,.5 if cushion else .45,0) for i in range(k)])
# ---- tables
@prop()
def round_table(m,r=.34,top='#8a5a34',foot='#26262a',h=.74,stone=False):
    m.lathe([(0,h-.03),(r-.01,h-.03),(r,h-.02),(r,h-.006),(r-.008,h),(0,h)],22,(0,0),'gloss' if stone else 'grain',top);m.lathe([(.22,0),(.225,.014),(.06,.04),(.032,.08),(.028,h-.1),(.09,h-.03)],12,(0,0),'metal',foot)
@prop()
def table(m,w=1.2,d=.7,h=.75,top='#7d5231',leg='#5a3a22',t=.035,apron=True,square=.055):
    m.box(-w/2,w/2,-d/2,d/2,h-t,h,'grain',top,'',.006);q=square/2
    for a in(-1,1):
        for b in(-1,1):x,y=a*(w/2-.07),b*(d/2-.07);m.box(x-q,x+q,y-q,y+q,0,h-t,'grain',leg,'u')
    if apron:
        for b in(-1,1):m.box(-w/2+.09,w/2-.09,b*(d/2-.06)-.011,b*(d/2-.06)+.011,h-t-.09,h-t,'grain',leg,'ulr');x=b*(w/2-.06);m.box(x-.011,x+.011,-d/2+.09,d/2-.09,h-t-.09,h-t,'grain',leg,'ufb')
# ---- counters and shelves
@prop()
def counter(m,L=2.0,d=.62,h=.95,body='#4a5f55',top='#8a5a34',panel=.5,kick='#2a2624',stone=False,ends='lr'):
    """Counter run: customers at -Y, open shelves for the staff at +Y."""
    m.box(-L/2,L/2,-d/2+.05,d/2,.1,.16,'paint',shade(body,.8));m.box(-L/2,L/2,-d/2+.09,-d/2+.11,0,.1,'paint',kick,'ud');m.box(-L/2,L/2,-d/2+.05,-d/2+.075,.16,h-.04,'paint',body,'d')
    n=max(1,round(L/panel))
    for i in range(n):
        a,b=-L/2+L*i/n+.05,-L/2+L*(i+1)/n-.05;z0,z1,y=.2,h-.11,-d/2+.05
        for q in((a,b,z0,z0+.022),(a,b,z1-.022,z1),(a,a+.022,z0+.022,z1-.022),(b-.022,b,z0+.022,z1-.022)):m.box(q[0],q[1],y-.012,y,q[2],q[3],'paint',shade(body,1.12),'b')
    for x in(-L/2,L/2-.03):m.box(x,x+.03,-d/2+.075,d/2,.16,h-.04,'paint',body,'df')
    m.box(-L/2+.03,L/2-.03,-d/2+.075,d/2-.03,.5,.525,'grain','#7a5a3a','lrf');m.box(-L/2-.0,L/2+.0,-d/2,d/2+.02,h-.04,h,'gloss' if stone else 'grain',top,'',.008)
@prop()
def shelf(m,w=1.0,h=2.0,d=.3,n=5,wood='#6b4526',back=True,plinth=.08):
    """Open bookcase / store shelf. Boards at shelf_z(h,n,plinth)."""
    for a in(-1,1):m.box(min(a*w/2,a*(w/2-.025)),max(a*w/2,a*(w/2-.025)),-d/2,d/2,0,h,'grain',wood,'d')
    for z in shelf_z(h,n,plinth):m.box(-w/2+.025,w/2-.025,-d/2+.004,d/2-(.012 if back else 0),z-.022,z,'grain',shade(wood,1.08),'lr'+('b' if back else ''))
    m.box(-w/2+.025,w/2-.025,-d/2+.02,-d/2+.035,0,plinth-.022,'grain',shade(wood,.85),'lrbud');m.box(-w/2-.015,w/2+.015,-d/2-.02,d/2,h,h+.03,'grain',wood,'',.006)
    if back:m.quad(-w/2+.025,w/2-.025,plinth,h,d/2-.012,'grain',shade(wood,.72))
@prop(solid=())
def wall_shelf(m,w=1.0,d=.22,wood='#6b4526',iron='#2b2a2a',t=.028):
    m.box(-w/2,w/2,-d,0,-t,0,'grain',wood,'',.004);k=max(2,round(w/.9)+1)
    for i in range(k):x=-w/2+.12+(w-.24)*i/(k-1);m.box(x-.012,x+.012,-.006,0,-.2,-t,'metal',iron,'bu');m.box(x-.012,x+.012,-d+.03,-.006,-t-.006,-t,'metal',iron,'u');m.pipe([(x,-.006,-.18),(x,-d*.55,-.07),(x,-d+.04,-t-.004)],.005,5,'metal',iron)
@prop(solid=())
def books(m,w=.9,h=.27,d=.19,seed=1,full=1.0,lean=True,step=1):
    """A row of books standing from left to right on z=0, backs to -Y. Two or three faces a book: cheap enough for whole walls."""
    r=random.Random(seed);s=P();S=s.like('spine_');x=-w/2;end=-w/2+w*full
    while x<end-.018:
        t=r.uniform(.018,.05)*step;t=min(t,end-x);z=h*r.uniform(.66,.98);y=-d/2+r.uniform(0,.03);k=r.choice(S);u=s[k];m.quad(x+.0006,x+t-.0006,0,z,y,'print','#ffffff',u)
        m.poly([(x+.0006,y,z),(x+t-.0006,y,z),(x+t-.0006,d/2,z),(x+.0006,d/2,z)],'leaf','#ded3ba');cu=(u[0]+.002,u[1]+.01,u[0]+.004,u[1]+.03);m.poly([(x+t-.0006,y,0),(x+t-.0006,d/2,0),(x+t-.0006,d/2,z),(x+t-.0006,y,z)],'print','#e8e8e8',[(cu[0],cu[1])]*4)
        if full<1:m.poly([(x,d/2,0),(x,y,0),(x,y,z),(x,d/2,z)],'print','#e8e8e8',[(cu[0],cu[1])]*4)
        x+=t
        if lean and r.random()<.06 and x<end-.2:x+=.03
@prop(solid=())
def book_stack(m,n=4,seed=1):
    r=random.Random(seed);s=P();S=s.like('spine_');z=0
    for i in range(n):
        t=r.uniform(.02,.045);w,d=r.uniform(.2,.25),r.uniform(.14,.18);q=Mesh();u=s[r.choice(S)];c=s[r.choice(s.like('cover_'))]
        q.poly([(-w/2,-d/2,0),(w/2,-d/2,0),(w/2,-d/2,t),(-w/2,-d/2,t)],'print','#ffffff',[(u[0],u[3]),(u[0],u[1]),(u[2],u[1]),(u[2],u[3])]);q.box(-w/2,w/2,-d/2+.002,d/2,.002,t-.002,'leaf','#ded3ba','fud');q.flat(-w/2,w/2,-d/2,d/2,t,'print','#ffffff',c);m.add(q,(0,0,z),r.uniform(-16,16));z+=t+.0005
@prop(solid=())
def open_book(m):
    s=P()
    for a in(-1,1):m.poly([(0,-.11,.012),(.15,-.11,.02),(.15,.11,.02),(0,.11,.012)] if a>0 else [(-.15,-.11,.02),(0,-.11,.012),(0,.11,.012),(-.15,.11,.02)],'leaf','#efe6d0')
    m.box(-.155,.155,-.115,.115,0,.01,'leaf','#6e2f2a')
    for a in(-1,1):
        for k in range(8):y=.085-k*.022;x0=.02 if a>0 else -.135;m.flat(x0,x0+.115-(k*13%5)*.008,y-.003,y+.003,.0225,'leaf','#a79c88')
# ---- light
@prop(solid=())
def pendant(m,drop=.9,shade_='#3d4a44',inner='#f0e2c0',r=.17,bulb='#ffd9a0'):
    """Hangs from z=0 downwards; the bulb is at -drop."""
    m.tube((0,0,-drop+.14),(0,0,0),.004,.004,4,'metal','#1d1d1d','');m.lathe([(.05,-.025),(.05,0)],10,(0,0),'metal',shade_);z=-drop
    m.lathe([(r,z),(r*.86,z+.07),(.05,z+.13),(.03,z+.17),(0,z+.175)],16,(0,0),'gloss',shade_);m.lathe([(.03,z+.125),(.05,z+.12),(r*.84,z+.066),(r-.004,z)][::1][::-1][::-1],16,(0,0),'paint',inner)
    m.lathe([(0,z-.012),(.022,z-.004),(.031,z+.02),(.02,z+.05),(.013,z+.08)],10,(0,0),'glow',bulb)
@prop(solid=())
def sconce(m,metal='#8a6a34',bulb='#ffd9a0'):
    m.box(-.045,.045,-.018,0,-.08,.08,'metal',metal,'b',.006);m.pipe([(0,-.018,-.03),(0,-.09,-.05),(0,-.12,0)],.007,6,'metal',metal);m.lathe([(.035,.0),(.075,.11)],12,(0,-.12),'paint','#efe0c0');m.lathe([(.072,.11),(.032,.0)],12,(0,-.12),'glow',bulb)
@prop(solid=())
def table_lamp(m,shade_='#2f6b4a',metal='#a8833f',bulb='#ffe0ac'):
    """Reading lamp with a glass roof."""
    m.lathe([(.085,0),(.085,.012),(.03,.03),(.012,.05),(.012,.3)],12,(0,0),'metal',metal);y=.055;m.pipe([(0,0,.3),(0,-.02,.34),(0,-.04,.33)],.007,5,'metal',metal)
    m.run([(-y-.04,.30),(-y-.02,.345),(0,.36),(y-.02,.345),(y,.30),(y-.004,.30),(y-.024,.34),(0,.354),(-y-.018,.34),(-y-.036,.30)],-.14,.14,'gloss',shade_,smooth=False);m.box(-.11,.11,-.05,.0,.315,.33,'glow',bulb)
# ---- small things
@prop(solid=())
def cup(m,color='#e8e0cc',saucer=True,coffee='#3a2010'):
    z=0
    if saucer:m.lathe([(.03,0),(.07,.01),(.068,.014),(.03,.006),(0,.006)],12,(0,0),'gloss',color);z=.007
    m.lathe([(.022,z),(.036,z+.03),(.04,z+.062),(.037,z+.062),(.034,z+.05)],10,(0,0),'gloss',color);m.lathe([(.0355,z+.05),(0,z+.05)],10,(0,0),'gloss',coffee);m.pipe([(.036,0,z+.05),(.058,0,z+.045),(.055,0,z+.02),(.033,0,z+.018)],.004,5,'gloss',color)
@prop(solid=())
def mug_row(m,n=5,colors='mix',hang=False):
    C=['#e8e0cc','#a8442c','#3f6f73','#d9a03a','#4a5a3a','#8a7f9a'];step=.105
    for i in range(n):x=(i-(n-1)/2)*step;c=C[(i*3+1)%6] if colors=='mix' else colors;m.lathe([(0,0),(.034,0),(.039,.01),(.039,.088),(.035,.088),(.035,.02),(0,.02)],10,(x,0),'gloss',c);m.pipe([(x,-.037,.07),(x,-.066,.062),(x,-.066,.03),(x,-.037,.02)],.0045,4,'gloss',c)
@prop(solid=())
def jar(m,h=.2,r=.065,fill='#c98a3a',lid='#8a5a34',label=None,level=.7):
    m.lathe([(0,.004),(r*.93,.004),(r*.93,h*level),(0,h*level)],10,(0,0),'leaf',fill);m.lathe([(r,0),(r,h),(r*.8,h+.015)],12,(0,0),'pane','#e4ecea');m.lathe([(r*.86,h+.012),(r*.86,h+.04),(0,h+.045)],12,(0,0),'grain',lid)
    if label:m.quad(-.035,.035,h*.2,h*.2+.08,-r-.003,'print','#ffffff',P()[label])
@prop(solid=())
def bag(m,label='label_00',h=.24,w=.12,color=None):
    """Paper or foil bag with a printed front."""
    d=.07;co=color or {'label_00':'#2e2a33','label_01':'#8c4a2a','label_02':'#4a6a5a','label_03':'#a9a48f'}.get(label,'#c9b48a');m.poly([(-w/2,-d/2,0),(w/2,-d/2,0),(w/2,-.012,h),(-w/2,-.012,h)],'leaf',co);m.poly([(w/2,d/2,0),(-w/2,d/2,0),(-w/2,.012,h),(w/2,.012,h)],'leaf',co)
    m.poly([(w/2,-d/2,0),(w/2,d/2,0),(w/2,.012,h),(w/2,-.012,h)],'leaf',co);m.poly([(-w/2,d/2,0),(-w/2,-d/2,0),(-w/2,-.012,h),(-w/2,.012,h)],'leaf',co);m.box(-w/2,w/2,-.014,.014,h-.0,h+.02,'leaf',shade(co,.85),'d')
    k=.16;y=lambda z:-d/2+(d/2-.012)*z/h-.0015;m.poly([(-.044,y(.05),.05),(.044,y(.05),.05),(.044,y(k),k),(-.044,y(k),k)],'print','#ffffff',[(P()[label][i],P()[label][j]) for i,j in((0,1),(2,1),(2,3),(0,3))])
@prop(solid=())
def can(m,label='label_08',r=.036,h=.11,top='#b9bcbc'):
    u=P()[label];n=10;L=[(r*math.sin(2*math.pi*i/n),-r*math.cos(2*math.pi*i/n)) for i in range(n+1)]
    for i in range(n):a,b=L[i],L[i+1];q=lambda t:u[0]+(u[2]-u[0])*((t/n*2+.5)%1.0001);u0=u[0]+(u[2]-u[0])*(((i*2)%n)/n);u1=u0+(u[2]-u[0])*2/n;m.poly([(*a,.004),(*b,.004),(*b,h-.004),(*a,h-.004)],'print','#ffffff',[(u0,u[1]),(u1,u[1]),(u1,u[3]),(u0,u[3])])
    m.lathe([(r,h-.004),(r*.93,h),(0,h-.002)],n,(0,0),'metal',top)
@prop(solid=())
def picture(m,name='light_0',w=.5,frame='#5a3a22',f=.03,sheet='print',mat=0,nail=False,back=False):
    """Framed picture, back at y=0, foot at z=0. back: closed behind, for one that stands free."""
    h=w/Sheet(sheet).ratio(name);W,H_=w+2*(f+mat),h+2*(f+mat);a,b=-W/2,W/2
    for q in((a,b,0,f),(a,b,H_-f,H_),(a,a+f,f,H_-f),(b-f,b,f,H_-f)):m.box(q[0],q[1],-.026,0,q[2],q[3],'grain',frame,'b')
    if back:m.box(a+f,b-f,-.006,-.003,f,H_-f,'grain',shade(frame,.8),'f')
    if mat:m.quad(a+f,b-f,f,H_-f,-.010,'leaf','#ece4d0')
    m.quad(-w/2,w/2,f+mat,f+mat+h,-.0145,sheet if sheet=='print' else 'sign','#ffffff',Sheet(sheet)[name])
@prop(solid=())
def paper(m,name='poster_owls',w=.3,sheet='print',tilt=0,tape=True,back=False):
    """Sheet of paper on a wall, pinned or taped. back: folded card that stands free, blank behind."""
    h=w/Sheet(sheet).ratio(name);q=Mesh();q.quad(-w/2,w/2,-h/2,h/2,-.004,'print' if sheet=='print' else 'sign','#ffffff',Sheet(sheet)[name])
    if back:q.box(-w/2,w/2,-.002,0,-h/2,h/2,'leaf','#e4d9a8','f')
    if tape:
        for a in(-1,1):q.quad(a*w*.42-.025,a*w*.42+.025,h/2-.014,h/2+.012,-.0085,'leaf','#d9cfae')
    c,s=math.cos(math.radians(tilt)),math.sin(math.radians(tilt));q.v=[(x*c-z*s,y,x*s+z*c) for x,y,z in q.v];m.add(q)
@prop(solid=())
def flat_paper(m,name='news',w=.3,sheet='print'):h=w/Sheet(sheet).ratio(name);m.box(-w/2,w/2,-h/2,h/2,0,.004,'leaf','#ded6c2','ud');m.flat(-w/2,w/2,-h/2,h/2,.004,'print' if sheet=='print' else 'sign','#ffffff',Sheet(sheet)[name])
def hands(m,r,y,t,z=0):
    """Clock hands for the time t=(hour, minute) on a face of radius r."""
    for a,l,w,o in(((t[0]%12+t[1]/60)/12,.5,.055,0),(t[1]/60,.76,.035,.002)):
        a*=2*math.pi;c,d=math.sin(a),math.cos(a);m.poly([(r*(c*u-d*v),y-o,z+r*(d*u+c*v)) for u,v in((-.12,w),(-.12,-w),(l,-w*.5),(l,w*.5))][::-1],'paint','#1f1c18')
@prop(solid=())
def clock(m,r=.17,rim='#2b2a2a',t=(10,8)):
    m.box(-r*.7,r*.7,-.01,0,-r*.7,r*.7,'paint',rim,'b');n=20;Q=[(math.cos(2*math.pi*i/n),math.sin(2*math.pi*i/n)) for i in range(n)];u=P()['clock']
    m.poly([(r*a,-.03,r*b) for a,b in Q],'print','#ffffff',[(u[0]+(u[2]-u[0])*(.5+a*.49),u[1]+(u[3]-u[1])*(.5+b*.49)) for a,b in Q]);hands(m,r,-.032,t)
    for (a,b),(c,d) in zip(Q,Q[1:]+Q[:1]):
        m.poly([(r*1.08*a,0,r*1.08*b),(r*1.08*c,0,r*1.08*d),(r*1.08*c,-.04,r*1.08*d),(r*1.08*a,-.04,r*1.08*b)],'metal',rim,True);m.poly([(r*1.08*a,-.04,r*1.08*b),(r*1.08*c,-.04,r*1.08*d),(r*c,-.036,r*d),(r*a,-.036,r*b)],'metal',rim)
@prop(solid=[(-.17,.17,-.17,.17,0,.8)])
def plant(m,h=.9,pot='#a8573a',leaf='#4a6b3a',seed=1,n=22,hang=False):
    r=random.Random(seed);m.lathe([(.09,0),(.13,.2),(.14,.2),(.14,.235),(.118,.235),(.115,.2),(0,.2)],12,(0,0),'paint',pot)
    for i in range(n):
        a=r.uniform(0,6.28);k=r.uniform(.35,1);l=h*.62*k;b=r.uniform(.15,.75);z0=.2;w=r.uniform(.022,.05);co=shade(leaf,r.uniform(.75,1.3));pts=[]
        for t in(0,.35,.7,1):q=l*t;z=z0+q*math.cos(b*(1+t*(2.4 if hang else .8)));rr=.03+q*math.sin(b*(1+t*.6))*.8;pts.append((rr*math.cos(a),rr*math.sin(a),z,w*(.35,1,.9,.05)[(0,.35,.7,1).index(t)]))
        for p,q in zip(pts,pts[1:]):
            dx,dy=-math.sin(a),math.cos(a);A=[(p[0]-dx*p[3],p[1]-dy*p[3],p[2]),(p[0]+dx*p[3],p[1]+dy*p[3],p[2]),(q[0]+dx*q[3],q[1]+dy*q[3],q[2]),(q[0]-dx*q[3],q[1]-dy*q[3],q[2])];m.poly(A,'leaf',co);m.poly(A[::-1],'leaf',shade(co,.8))
@prop(solid=())
def rug(m,w=2,d=1.4,color='#8a3a2c',edge='#d8c49a'):
    m.box(-w/2,w/2,-d/2,d/2,0,.008,'weave',edge,'d');m.flat(-w/2+.07,w/2-.07,-d/2+.07,d/2-.07,.0125,'weave',color)
    for i in range(3):k=.2+.1*i;m.flat(-w/2+k,w/2-k,-d/2+k,d/2-k,.0125+.0045*(i+1),'weave',[edge,mix(color,'#1c1c2a',.45),color][i])
@prop(solid=None)
def bin_(m,color='#4a4a48',h=.62,r=.17):
    m.lathe([(0,0),(r*.86,0),(r,h),(r*.93,h),(r*.84,.05)],14,(0,0),'metal',color);m.lathe([(r*1.0,h),(r*1.03,h+.02),(r*.6,h+.075),(r*.55,h+.05)],14,(0,0),'paint',shade(color,.8))
@prop(solid=None)
def coat_rack(m,wood='#4a2f1c'):
    m.lathe([(.05,.05),(.026,.12),(.022,1.6),(.03,1.66),(0,1.72)],8,(0,0),'grain',wood)
    for i in range(4):
        a=i*math.pi/2+.4;c,s=math.cos(a),math.sin(a);m.pipe([(c*.03,s*.03,.12),(c*.17,s*.17,.06),(c*.25,s*.25,.012)],.015,5,'grain',wood);m.pipe([(c*.02,s*.02,1.5),(c*.12,s*.12,1.54),(c*.17,s*.17,1.64)],.01,5,'grain',wood)
    coat(m,(math.cos(.4)*.15,math.sin(.4)*.15,1.6),'#3f4f66',1.0,23);coat(m,(math.cos(.4+math.pi)*.15,math.sin(.4+math.pi)*.15,1.6),'#8a3a2c',.8,203)
def coat(m,at,color,k=1,yaw=0):
    """Hangs from its collar: narrow shoulders, folds that deepen towards the hem, sleeves that bend a little."""
    q=Mesh();R=[(.035,.03,.015,0),(.075,.05,-.025,.02),(.175,.06,-.085,.03),(.165,.075,-.30,.10),(.16,.085,-.58*k,.20),(.20,.115,-.98*k,.30)];n=16;ph=sum(map(ord,color))%7
    def f(i,g):A,B,Z,w=g;t=2*math.pi*i/n;e=1+w*(math.sin(5*t+ph)*.6+math.sin(3*t+1.3*ph)*.4);return (A*math.cos(t)*e,B*math.sin(t)*e-.02*(Z<-.1),Z+(.012*math.sin(3*t+ph) if Z<-.9*k else 0))
    for a,b in zip(R,R[1:]):
        for i in range(n):q.poly([f(i,b),f(i+1,b),f(i+1,a),f(i,a)],'weave',color,True)
    for s in(-1,1):q.pipe([(s*.135,-.005,-.09),(s*.205,-.02,-.22),(s*.215,-.045,-.42*k),(s*.185,-.085,-.62*k)],.047,7,'weave',shade(color,.93))
    q.pipe([(-.07,.02,.0),(-.055,-.05,-.03),(0,-.066,-.085),(.055,-.05,-.03),(.07,.02,.0)],.014,5,'weave',shade(color,.8))            # collar
    for i in range(3):z=-.2-.17*i*k;q.tube((.012,-.088-.01*i,z),(.012,-.102-.012*i,z),.011,.011,6,'paint','#1d1a18','b')
    m.add(q,at,yaw)

@prop(solid=())
def bulbs(m,L=2.2,n=14,sag=.05,color='#ffce86',wire='#22302a'):
    """String of small lamps hanging between two nails at z=0."""
    pts=[(-L/2+L*i/n,-.03,-sag*(1-(2*((i*3)%n)/n-1)**2)) for i in range(n+1)];m.pipe(pts,.0025,3,'metal',wire)
    for x,y,z in pts[1:-1]:m.lathe([(.007,z-.012),(.007,z)],5,(x,y),'metal',wire);m.lathe([(0,z-.048),(.012,z-.036),(.007,z-.012)],6,(x,y),'glow',color)
@prop(solid=())
def mat(m,w=1.3,d=.75,color='#4a4038'):m.box(-w/2,w/2,-d/2,d/2,0,.008,'weave',color,'d')

@prop(solid=())
def tube_light(m,L=1.2,n=2,color='#f4f2e2'):
    """Ceiling light, top at z=0."""
    m.box(-.09,.09,-L/2,L/2,-.05,0,'paint','#d8d6cc','u');[m.tube((x,-L/2+.03,-.07),(x,L/2-.03,-.07),.014,.014,6,'glow',color) for x in((-.045,.045) if n==2 else (0,))]
