"""4  Jones Library, Amity Street, toa-9631: a reading room behind the main door. The name is real; the room is invented. The outer model is a hand-made original that is not here."""
import sys,os,math;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));from lib import *;sys.path.insert(0,H+'/tex')
from ink import Pack,paper,hand,text;from PIL import ImageDraw
OAK,DARK,PLASTER,CREAM='#6b3f22','#4a2a18','#c9c6a4','#ece4cf'
def signs():
    p=Pack('sign_library',1024,512,back='#4a3a2a')
    im=paper(110,220,'#f2e9c8',1,3);d=ImageDraw.Draw(im);[hand(d,55,16+i*40,t,17,'#24425a',2,i,'c') for i,t in enumerate(('OUT','SINCE','14 OCT','1987','STILL'))];p.add('gap',im)
    im=paper(420,150,'#e6dcc0',2,4);d=ImageDraw.Draw(im);d.rectangle([5,5,414,144],outline='#6e2f2a',width=3);text(d,210,36,'WE KEEP ITS PLACE','serif',32,'#3a2418');text(d,210,78,'One book is still out. It is missed.','serifi',22,'#3a2418');text(d,210,112,'There is no fine. There is a chair.','serifi',22,'#3a2418');p.add('held',im)
    im=paper(330,120,'#ece4cf',3,4);d=ImageDraw.Draw(im);d.rectangle([5,5,324,114],outline='#3a2418',width=3);text(d,165,46,'SILENCE','serif',50,'#3a2418');d.line([(50,50),(280,42)],fill='#77736c',width=4);hand(d,165,84,'QUIET IS ENOUGH',17,'#6a665e',2,1,'c');p.add('silence',im)
    im=paper(300,110,'#dfe6dc',4,4);d=ImageDraw.Draw(im);[hand(d,150,12+i*31,t,16,'#7a1f1c',2,i,'c') for i,t in enumerate(('ONE PIECE MISSING.','IT IS THE LIBRARY.','PLEASE LOOK DOWN.'))];p.add('piece',im)
    im=paper(420,70,'#4a2a18',5,5);d=ImageDraw.Draw(im);text(d,210,36,'JONES LIBRARY','serif',42,'#ecd9a4',fit=390);p.add('name',im)
    im=paper(420,60,'#e6dcc0',6,4);d=ImageDraw.Draw(im);text(d,210,31,'READING ROOM','serif',34,'#3a2418');p.add('room',im)
    for i,t in enumerate(('History','Letters','The Valley','Travel','Science','Novels A-M','Novels N-Z')):im=paper(190,44,'#e6dcc0',10+i,4);d=ImageDraw.Draw(im);text(d,95,22,t,'serif',25,'#3a2418',fit=175);p.add(f'sec_{i}',im)
    p.save()
def build():
    signs();b=building('toa-9631');P0,P1=(-4.04,-23.37),(5.79,-22.7);L=math.dist(P0,P1);t=((P1[0]-P0[0])/L,(P1[1]-P0[1])/L);head=math.degrees(math.atan2(-t[1],t[0]))%360;o,_=frame(b,((P0[0]+P1[0])/2,(P0[1]+P1[1])/2),head)
    r=Room('library','Jones Library, reading room','toa-9631',o,round(head,2),[(-6.2,.35),(6.2,.35),(6.2,9.35),(-6.2,9.35)],4.3,floor=.9,seed=44,kind='library',sign='Jones Library (real name, from the map)',sound='hall, soft: carpet, books, a clock, a fire',hours=[[9,20]],
        access=dict(way='fade',why='The building is a hand-made original that is not in this repository; its door must be compared on the build machine.'),sun=195)
    r.info['door']=dict(width=1.7,height=2.9,wall=.35);F=r.wall(0,.35);W=r.wall(-6.2,5);K=r.wall(0,9.35);R=r.wall(6.2,5)
    r.door(F,F.u(0),1.7,3.1,'glass',.35,OAK,DARK,2,floor='#77716a',transom=.6,case=.14)
    for x in(-3.2,3.2):r.window(F,F.u(x),1.7,.95,3.45,.25,(2,3),CREAM,case=.12,stool=.2)
    r.shell(('plaster',PLASTER),('boards','#7a4f2e'),('plaster','#eee7d6'),(DARK,.2),('grain',OAK,1.05,'#7a4a2a'),(CREAM,.16),turn=True)
    for w in r.walls:                                                                          # raised oak panels
        for a,b_ in gaps(0,w.L,[(h[0]-.16,h[1]+.16) for h in w.holes if h[2]<1.0]):
            n=max(1,round((b_-a)/.8))
            for i in range(n):x0,x1=a+(b_-a)*i/n+.08,a+(b_-a)*(i+1)/n-.08;q=Mesh();[q.box(u0,u1,-.016,0,z0,z1,'grain','#7e4c2b','b') for u0,u1,z0,z1 in((x0,x1,.28,.32),(x0,x1,.9,.94),(x0,x0+.04,.32,.9),(x1-.04,x1,.32,.9))];w.add(q)
    for y in(2.6,4.85,7.1):r.put('beam',0,y,0,4.3,L=12.4)
    for x in(-3.1,3.1):r.put('beam',x,4.85,90,4.299,L=9.0,w=.2,h=.18)
    V=[dict(seed=1),dict(seed=2,full=(1,1,.85,1,1,1)),dict(seed=3,full=(1,.9,1,1,1,.7)),dict(seed=4,full=(1,1,1,.6,1,1))];n=[0]
    def case(x,y,yaw):n[0]+=1;r.put('bookcase',x,y,yaw,h=2.45,wood='#5a3620',**V[(n[0]*3+n[0]//4)%4])
    for i in range(11):case(-5.15+i*1.03,9.19,0)
    for i in range(5):case(6.04,3.95+i*1.03,-90)
    for i,x in enumerate((-4.1,-1.05,2.0,4.6)):r.hang('picture',K,K.u(x),2.53,.27,name=f'sec_{i}',sheet='sign',w=.46,f=.012,frame=DARK)
    r.hang('picture',R,R.u(5.0),2.53,.27,name='sec_5',sheet='sign',w=.46,f=.012,frame=DARK);r.hang('picture',R,R.u(7.05),2.53,.27,name='sec_6',sheet='sign',w=.46,f=.012,frame=DARK)
    r.put('rolling_ladder',2.5,8.66,0,h=2.6);r.m.tube((-5.6,8.98,2.4),(5.6,8.98,2.4),.015,.015,6,'metal','#a8833f')
    for x,k,w in((-3.6,'hill_0',1.25),(-1.2,'light_3',1.05),(1.2,'light_5',1.05),(3.6,'map',1.1)):r.hang('picture',K,K.u(x),2.98,name=k,w=w,f=.06,frame='#7a5a2a')
    # ---- the fire and its circle
    r.put('fireplace',-5.95,5.0,90,w=2.0,h=1.3);r.hang('picture',W,W.u(5.0),1.85,name='hill_1',w=1.35,f=.08,frame='#8a6a34');r.put('clock',-5.97,4.35,90,1.56,r=.12,t=(4, 38));r.put('jar',-5.95,5.65,0,1.37,h=.22,r=.07,fill='#b5672f');r.put('book_stack',-5.93,5.3,80,1.37,n=3,seed=4)
    r.put('rug',-3.95,5.0,90,w=3.3,d=2.3,color='#7a2f28');r.put('armchair',-3.75,3.85,150,cloth='#4c6152');r.put('armchair',-3.7,6.1,30,cloth='#7a3f2c');r.put('armchair',-2.75,5.0,-90,cloth='#8a5a34');r.put('round_table',-3.9,4.98,0,r=.3,h=.48,top=DARK);r.put('cup',-3.98,5.08,60,.48);r.put('open_book',-3.8,4.9,70,.48)
    r.put('sconce',*W.at(W.u(3.55)),W.yaw,2.1);r.put('sconce',*W.at(W.u(6.45)),W.yaw,2.1);r.put('bucket',-5.8,3.75,0) ;r.put('crate',-5.85,6.45,90,fill='')
    # ---- tables
    for j,y in enumerate((4.1,7.05)):
        r.put('reading_table',1.9,y,0,L=2.5,wood=OAK)
        for i in range(3):
            for a in(-1,1):
                if (j,i,a)==(0,2,-1):continue
                pull=.1 if (i+j+a)%3==0 else 0;r.put('oak_chair',1.03+i*.87,y+a*(.8+pull),(0 if a>0 else 180)+r.rng.uniform(-7,7)*(1+2*(pull>0)),wood=OAK)
    r.put('open_book',1.1,3.8,180,.766);r.put('book_stack',1.45,3.78,20,.766,n=5,seed=3);r.put('open_book',2.75,7.35,0,.766);r.put('flat_paper',2.0,6.72,180,.766,name='news',w=.3);r.put('book_stack',.85,7.4,70,.766,n=3,seed=9);r.put('flat_paper',2.6,3.8,190,.766,name='mag_2',w=.18);r.put('book_stack',2.95,6.75,10,.766,n=6,seed=14)
    # ---- desk by the door, the kept place, the jigsaw
    r.put('desk',3.5,1.5,-90,L=1.9,wood=OAK) ;r.put('till',3.68,2.0,-90,.755,solid=False) ;r.put('book_stack',3.36,.95,30,1.05,n=6,seed=5);r.put('table_lamp',3.4,1.6,-90,1.05);r.put('stool',4.4,1.2,-90,wood=OAK);r.put('cart',5.55,2.35,90)
    r.put('card_catalog',5.8,1.1,-90);r.put('globe',5.85,1.1,0,1.2)
    r.put('gap_shelf',-1.75,.56,180);r.story('A small case with one row of books and a gap of exactly one. The card says how long it has been waiting.',-1.75,.6,1.05)
    r.put('table',-4.75,1.95,90,w=1.35,d=.95,top=OAK,leg=DARK);r.put('jigsaw',-4.75,1.85,90,.75);r.put('plain_chair',-3.95,1.75,-96,wood=OAK);r.put('plain_chair',-5.55,2.1,86,wood=OAK);r.put('picture',-4.62,2.5,62,.752,name='piece',sheet='sign',w=.24,f=.01,back=True)
    u=Sheet('print')['map'];nx,ny=12,9;m=Mesh();m.flat(-.032,.032,-.032,.032,.0065,'print','#ffffff',(u[0]+(u[2]-u[0])*7/nx,u[1]+(u[3]-u[1])*5/ny,u[0]+(u[2]-u[0])*8/nx,u[1]+(u[3]-u[1])*6/ny),30);r.m.add(m,(.95,4.3,0));r.story('A jigsaw of the town lacks one piece; it lies under the first reading table.',.95,4.3,.01)
    r.hang('picture',F,F.u(1.62),1.75,name='silence',sheet='sign',w=.55,f=.02);r.story('SILENCE, says the sign. Somebody has corrected it in pencil: quiet is enough.',1.6,.4,1.8)
    r.hang('picture',F,F.u(0),3.45,name='name',sheet='sign',w=1.7,f=.04,frame=DARK);r.put('tall_clock',-5.95,8.05,90,t=(4,41));r.put('coat_rack',-5.75,.8,0);r.put('plant',5.8,3.05,0,h=1.15,seed=5,pot='#8a6a34');r.put('plant',-5.75,7.35,0,h=1.0,seed=6,pot='#3f6f73');r.hang('picture',W,W.u(2.15),1.6,name='light_2',w=.7,f=.05,frame='#7a5a2a')
    for y,z,k,w,t in((1.95,1.75,'poster_dance',.36,1),(2.42,1.7,'poster_table',.34,-2),(2.85,1.78,'poster_kazoo',.34,1),(1.55,1.55,'note_5',.2,-3),(2.2,1.27,'note_4',.2,2)):r.hang('paper',R,R.u(y),z,name=k,w=w,tilt=t)
    r.put('mat',0,.95,0,w=1.7,d=.9);r.put('rug',-.15,3.1,90,w=3.0,d=1.3,color='#3a4f5a');r.put('chandelier',-1.2,6.0,0,4.12,r=.6) ;r.put('chandelier',1.9,5.55,0,4.12,r=.6)
    for q,x,y,w in(('path',0,1.9,1.5),('path',-.2,5.4,1.5),('path',-.2,7.7,1.5),('path',1.9,8.25,1.3),('scuff',.1,1.9,1.3),('scuff',2.0,5.6,1.2),('scuff',-.6,6.6,1.2),('stain',4.6,8.2,.3)):r.decal(q,x,y,w,w*(1.4 if q=='path' else 1),z=.004+.0015*(q!='path'))
    r.smear(W,W.u(5.0),1.37,1.5,.5,'grime');r.shadows()
    # ---- light
    r.light(-1.2,6.0,3.0,2700,2400,.5,8,True,of='chandelier');r.light(1.9,5.55,3.0,2700,2400,.5,8,False,of='chandelier')
    for x,y in((1.9,4.1),(1.9,7.05)):r.light(x,y,1.5,2600,650,.35,4,of='the two green lamps of one table')
    r.light(-5.35,5.0,.5,1900,900,.2,5,True,of='fire',color=[1,.55,.22]);r.light(-5.75,3.55,2.35,2500,420,.08,4,of='sconce');r.light(-5.75,6.45,2.35,2500,420,.08,4,of='sconce');r.light(3.3,1.6,1.65,2600,480,.1,4,of='desk lamp')
    r.info['spawn']=dict(x=0,y=1.3,yaw=180);r.spot('stand',4.3,2.0,90,'staff',does='desk') ;r.spot('stand',2.75,1.75,-90,does='desk');r.spot('stand',-.6,8.55,180,does='browse');r.spot('stand',3.7,8.55,180,does='browse');r.spot('stand',5.2,5.6,-90,does='browse');r.spot('stand',-1.75,1.25,0,does='read')
    r.act('return',2.75,1.95,-90,"a book at the desk; this is where Hattie's book goes back",activity='overdue');r.act('read',-1.75,1.25,0,'the card in the gap');r.act('place',-1.6,1.3,0,'the missing book in its gap',activity='overdue');r.act('read',5.2,6.0,-90,'a book from the shelf; time passes');r.act('take',.1,4.9,-90,'the missing piece of the jigsaw, under the table',item='jigsaw piece');r.act('place',-4.0,2.6,45,'the last piece of the town');r.act('look',-4.75,5.0,90,'the fire');r.act('talk',2.75,1.45,-90,'whoever sits at the desk')
    r.view('door',(-.55,.85,1.66),(1.3,8.6,1.45),78);r.view('fire',(-.3,2.6,1.6),(-5.6,5.6,1.35),72);r.view('tables',(-1.2,8.3,1.64),(3.6,2.9,1.15),76);r.view('desk',(-3.5,2.45,1.6),(1.3,.75,1.25),78);return r
if __name__=='__main__':build().save()
