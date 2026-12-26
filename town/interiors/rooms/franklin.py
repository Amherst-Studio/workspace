"""8  Franklin Dining Commons, toa-10721. The name is real; the hall is invented. Door, glazed porch and windows are measured on the outer model."""
import sys,os,math;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));from lib import *;sys.path.insert(0,H+'/tex')
from ink import Pack,note,plaque,prices
RED,WOOD,CREAM='#7a2a26','#b98a4e','#e4d9bf'
def signs():
    p=Pack('sign_franklin',1024,512,back='#7a2a26');p.add('name',plaque(640,90,'#5f1f1c',[('FRANKLIN DINING COMMONS','serif',46,'#f0dcae')]))
    for i,(t,R) in enumerate((('THE GRILL',[('Burger','yes'),('Burger, bean','yes'),('Burger, mystery','Fridays')]),('THE POT',[('Soup of today','hot'),('Soup of yesterday','wiser'),('Stew','ask it')]),('THE GARDEN',[('Squash','plenty'),('More squash','plenty'),('Not squash','sold out')]))):p.add(f'line_{i}',prices(310,170,'#23211f',t,R,size=19,seed=i))
    p.add('tower',note(270,150,'#f2e08a',['31 BOWLS.','STANDING SINCE MONDAY.','DO NOT BREATHE HERE.','- THE COMMITTEE'],13,'#7a1f1c',4));p.add('party',note(230,110,'#f2e9c8',['HAPPY BIRTHDAY!','WE ARE HIDING.','GIVE US A MINUTE.'],13,'#24425a',5));p.add('table',note(230,90,'#e8e4da',['STATISTICS, VOL. 2:','FINALLY USEFUL.'],13,'#23262e',6));p.add('trays',plaque(200,60,'#5f1f1c',[('TRAYS','serif',34,'#f0dcae')],seed=7));p.add('cap',plaque(200,60,'#d8c49a',[('EAT SLOWLY','serif',28,'#5f1f1c')],seed=8));p.save()
def build():
    signs();b=building('toa-10721');hd=263.35;a=math.radians(hd);f=(math.sin(a),math.cos(a));rt=(math.cos(a),-math.sin(a));u0,dep=7.0,-1.1;o,_=frame(b,(25.555+rt[0]*u0+f[0]*dep,2.99+rt[1]*u0+f[1]*dep),hd)
    r=Room('franklin','Franklin Dining Commons','toa-10721',o,hd,[(-3.35,.2),(3.35,.2),(3.35,1.65),(7.7,1.65),(7.7,13.7),(-14.4,13.7),(-14.4,1.65),(-3.35,1.65)],3.25,floor=.04,seed=81,kind='dining hall',sign='Franklin Dining Commons (real name, from the map)',sound='large hall, many voices, trays, a dishwasher far off',hours=[[7,21]],wear=1.3,
        access=dict(way='fade',why='The outer model has a painted-on double door here and no opening.',measured='door, glazed porch, windows and floor height are measured on the outer model'),sun=80)
    r.info['porch']=dict(half=3.45,depth=1.7);r.info['door']=dict(width=2.3,height=2.1,wall=.2);F=r.wall(0,.2);A=r.wall(-9,1.65);C=r.wall(5.5,1.65);B=r.wall(-3,13.7);L=r.wall(-14.4,7);R=r.wall(7.7,7);fr='#4b545a'
    r.door(F,F.u(0),2.3,2.95,'glass',.2,fr,fr,2,floor='#77716a',transom=.8,case=.05)
    for x in(-2.27,2.27):r.window(F,F.u(x),1.96,.12,3.05,.12,(1,1),fr,sill=False,case=.04)
    for x in(-3.35,3.35):w=min(r.walls,key=lambda w:abs(w.L-1.45)+abs(w.a[0]-x));r.window(w,w.L/2,1.1,.12,3.05,.05,(0,1),fr,sill=False,case=.04)
    r.window(A,A.u(-12.74),2.4,.5,2.88,.2,(3,1),fr);r.window(A,A.u(-9.36),1.62,1.02,2.68,.2,(1,0),fr);r.window(C,C.u(5.92),1.62,1.02,2.68,.2,(1,0),fr)
    r.shell(('plaster',CREAM),('tile','#cbbd9d','#b9a783'),('plaster','#e9e1cd'),('#4a3428',.14),('grain',WOOD,1.1,'#7a5230'),None,cell=.8)
    p=r.partition(-14.4,12.05,7.7,12.05,.14,('tile','#e6dcc2'),('paint','#d8d4c4'),('#4a3428',.14),None);q=lambda X:p.u(X,12.05)
    r.door(p,q(5.6),.95,2.1,'solid',.14,'#7a5230',RED,floor='#77716a');r.shell2(p)
    # ---- the line: three counters, boards over them, trays at its start
    for i,x in enumerate((-7.6,-3.4,.8)):r.put('serving',x,10.1,0,L=3.2,seed=1+i%3,body=RED);r.hang('menu_board',p,q(x),1.66,name=f'line_{i}',w=1.75,frame='#7a5230')
    r.put('tray_cart',-10.2,10.0,0);r.put('tray_cart',-10.85,10.0,0);r.hang('paper',p,q(-10.5),1.75,name='trays',sheet='sign',w=.7);r.hang('picture',p,q(-3.4),2.76,name='name',sheet='sign',w=3.0,f=.03,frame='#7a5230')
    r.put('drinks',3.6,11.62,0,w=1.5);
    for x in(-9.45,-5.5,-1.3):r.put('counter',x,11.72,0,L=1.5,d=.5,h=.92,body='#b9bcbc',top='#c9cccc',stone=True);r.put('mug_row',x-.2,11.7,0,.92,n=6)
    r.put('cup_tower',-9.95,11.7,0,.92,n=14);r.put('cup_tower',-.75,11.7,0,.92,n=11)
    r.put('salad_bar',5.4,8.9,90,L=2.2)
    # ---- tables
    ch=['#b5702c','#a8622a'];n=0
    for i,x in enumerate((-12.8,-9.9,-7.0,-4.1)):
        for j,y in enumerate((3.25,5.65,8.05)):
            if (i,j)==(3,0):continue
            r.put('hall_table',x,y,0,top='#d0b68a')
            for k,(dx,s) in enumerate(((-.45,-1),(.45,-1),(-.45,1),(.45,1))):
                if (i*5+j*3+k)%11==0:continue
                r.put('hall_chair',x+dx+r.rng.uniform(-.05,.05),y+s*(.62+(.16 if (i+j*2+k)%5==0 else 0)),(180 if s<0 else 0)+r.rng.uniform(-9,9),color=ch[0])
            n+=1
    for y in(3.6,5.9):
        r.put('hall_table',5.6,y,90,top='#d0b68a')
        for k,(dy,s) in enumerate(((-.45,-1),(.45,-1),(-.45,1),(.45,1))):r.put('hall_chair',5.6+s*.62,y+dy,(90 if s<0 else -90)+r.rng.uniform(-8,8)+180*0,color=ch[0])
    T=.745;r.put('bowl_tower',-7.0,5.65,0,T);r.put('paper',-6.62,5.66,122,T+.12,name='tower',sheet='sign',w=.28,tape=False,back=True);r.story('Thirty-one bowls, stacked since Monday. The committee asks everybody not to breathe here.',-7.0,5.65,1.2)
    r.put('party',-9.9,3.25,0,T);r.put('paper',-9.25,3.05,8,T+.1,name='party',sheet='sign',w=.26,tape=False,back=True);r.story('A birthday table with five paper hats, a whole cake and nobody. The note says: we are hiding.',-9.9,3.25,.9)
    q_=Mesh();q_.box(-.11,.11,-.15,.15,0,.045,'leaf','#8a2f22','',.004);q_.box(-.105,.112,-.145,.145,.006,.039,'leaf','#e8dfc8','ud');r.m.add(q_,(5.6,5.0,0),14);q_=Mesh();r.put('paper',5.6,5.2,-90,T+.1,name='table',sheet='sign',w=.24,tape=False,back=True);r.story('One table leg stands on Statistics, Volume 2. It has never been so useful.',5.6,5.0,.05)
    pl=['eggs','stack','crumbs'];c=0
    for x,y in((-12.8,3.25),(-12.8,8.05),(-9.9,5.65),(-7.0,8.05),(-4.1,5.65),(-4.1,8.05),(-7.0,3.25)):
        r.m.flat(x-.68,x-.26,y-.34,y-.06,T+.004,'paint',['#a8442c','#3f6f73','#7a5230'][c%3]);r.put('plate',x-.5,y-.2,0,T+.006,food=pl[c%3]);r.put('cup',x-.31,y-.15,40*c,T+.006,color='#e8e0cc',saucer=False)
        if c%2:r.put('napkins',x+.1,y,0,T)
        c+=1
    r.put('laptop',-3.7,5.85,180,T);r.put('book_stack',-4.05,5.95,30,T,n=4,seed=3);r.put('open_book',-12.4,8.2,180,T);r.put('flat_paper',5.7,3.4,-90,T,name='news',w=.3);r.put('cup',5.45,3.75,10,T,saucer=False);r.put('book_stack',-9.5,5.75,70,T,n=3,seed=8)
    # ---- columns, cloth, plants, walls
    for x,y in((-8.45,4.45),(2.55,5.2),(2.7,9.3)):r.put('column',x,y,0,w=.42,h=3.25,color=CREAM,foot=WOOD)
    for x,k in((-11.35,'#7a2a26'),(-5.55,'#3f5a4f'),(-.0,'#c08a2a')):r.put('banner',x,6.8,0,3.1,w=.95,h=1.0,color=k)
    for i,(y,k,w_) in enumerate(((3.4,'hill_0',1.5),(5.7,'light_2',1.15),(7.9,'hill_2',1.5),(10.1,'map',1.2))):r.hang('picture',L,L.u(y),1.5,name=k,w=w_,f=.05,frame='#7a5230')
    for i,(y,k,w_) in enumerate(((3.2,'poster_owls',.5),(3.95,'poster_dance',.5),(4.7,'poster_kazoo',.5),(5.45,'poster_tuba',.5))):r.hang('paper',R,R.u(y),1.85,name=k,w=w_,tilt=(-1)**i)
    r.hang('picture',R,R.u(8.9),1.7,name='cap',sheet='sign',w=1.3,f=.03,frame='#7a5230')
    for y in(2.95,5.95,8.75):r.put('beam',-3.35,y,0,3.25,L=22.0)
    r.hang('clock',p,q(-5.5),2.25,r=.2,t=(12,34));r.put('coat_rack',-13.95,11.3,30);r.put('coat_rack',7.2,11.4,-20);r.put('plant',-13.85,2.2,0,h=1.35,seed=2);r.put('plant',7.15,2.2,0,h=1.25,seed=5);r.put('bin_',-12.1,11.6,0,color='#4a4a48',h=.85,r=.24);r.put('bin_',-12.7,11.6,0,color='#3f5a4f',h=.85,r=.24);
    r.put('mat',0,1.35,0,w=2.6,d=1.7,color='#3a3632');r.put('plant',-2.85,2.25,0,h=1.1,seed=7);r.put('plant',2.85,2.25,0,h=1.0,seed=9)
    for n_,x,y,w in(('path',-.2,3.4,2.0),('path',-.2,6.6,2.0),('path',-5.5,9.5,2.2),('scuff',-1.1,9.4,1.6),('path',-9.2,9.5,2.2),('scuff',-.4,5.2,1.6),('stain',-3.0,9.2,.5),('dirt',-10.5,9.5,1.6)):r.decal(n_,x,y,w,w*(1.4 if n_=='path' else 1),z=.004+.0012*(n_!='path'))
    r.shadows()
    # ---- light: big lamps low over the tables; one light stands for two of them
    for x in(-12.8,-9.9,-7.0,-4.1):
        for y in(4.45,7.45):r.put('pendant',x,y,0,3.25,drop=.85,shade_=RED,r=.3)
    for y in(4.0,7.6):r.put('pendant',0,y,0,3.25,drop=.7,shade_='#c08a2a',r=.3)
    for y in(4.7,8.9):r.put('pendant',5.5,y,0,3.25,drop=.85,shade_=RED,r=.3)
    for i,(x,y,l) in enumerate(((-11.35,4.45,2300),(-11.35,7.45,1900),(-5.55,4.45,2100),(-5.55,7.45,2100),(0,5.8,1900),(5.5,6.4,2100))):r.light(x,y,2.15,2700,l,.45,9,i in(0,3),of='two lamps over the tables')
    r.light(-5.4,10.7,2.6,2900,1700,.5,8,of='lamps of the counters');r.light(.9,10.7,2.6,2900,1500,.5,8,of='lamps of the counters')
    r.info['spawn']=dict(x=0,y=2.0,yaw=180);r.spot('stand',-7.6,11.0,0,'staff',does='till');r.spot('stand',-3.4,11.0,0,'staff',does='serve');r.spot('stand',.8,11.0,0,'staff',does='serve');r.spot('stand',-7.6,9.25,180,does='order')
    r.act('buy',-7.6,9.25,180,'a tray of something hot',goods=[['burger',6],['stew',5],['squash',3]]);r.act('take',-10.2,9.35,180,'a tray',item='tray');r.act('look',-8.3,5.65,-90,'the tower of bowls, without breathing');r.act('read',-9.9,4.45,0,'the note on the birthday table');r.act('talk',-2.75,5.65,90,'whoever eats here');r.act('pour',3.6,10.95,180,'something to drink')
    r.view('door',(.9,2.3,1.66),(-7.6,8.4,1.25),80);r.view('tables',(-13.6,9.3,1.64),(-4.4,4.0,1.1),74);r.view('line',(-11.6,8.95,1.62),(-1.0,10.9,1.25),72);r.view('tower',(-4.6,6.8,1.55),(-8.3,5.0,1.05),66);return r
if __name__=='__main__':build().save()
