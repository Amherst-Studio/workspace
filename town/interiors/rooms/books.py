"""3  Amherst Books, Main Street, in toa-9583. The name is on the map; the room is invented. The outer model is a hand-made original that is not here."""
import sys,os,math;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));from lib import *;sys.path.insert(0,H+'/tex')
from ink import Pack,paper,hand,text;from PIL import ImageDraw
GREEN,CREAM,WOOD,DARK='#6d8470','#e2d8bf','#6b4526','#4a2f1c'
SECT=['FICTION','MAPS & LIARS','TRUE, MOSTLY','COOKERY','POETRY (BE BRAVE)','WEATHER','LOCAL GHOSTS','BOATS']
def signs():
    p=Pack('sign_books',1024,512,back='#4a3a2a')
    for i,t in enumerate(SECT):im=paper(330,54,'#e6dcc0',i,4);d=ImageDraw.Draw(im);d.rectangle([4,4,325,49],outline='#6e2f2a',width=2);text(d,165,28,t,'serif',30,'#3a2418',fit=300);p.add(f'sec_{i}',im)
    im=paper(560,60,'#6e2f2a',20,5);d=ImageDraw.Draw(im);text(d,280,31,'BOOKS PEOPLE PRETEND TO HAVE READ','serif',28,'#f0e2bc',fit=530);p.add('pretend',im)
    im=paper(220,120,'#f2e9c8',21,4);d=ImageDraw.Draw(im);[hand(d,110,12+i*27,t,s,'#23262e',2,i,'c') for i,(t,s) in enumerate((('DO NOT TOUCH.',17),('IT IS HIS MOVE',15),('SINCE 9 SEPT',14),('HE IS THINKING.',13)))];p.add('chess',im)
    im=paper(220,92,'#dfe6dc',22,4);d=ImageDraw.Draw(im);[hand(d,110,12+i*27,t,14,'#24425a',2,i,'c') for i,t in enumerate(('DAMP, 40% OFF.','VERY DAMP: FREE,','BRING A TOWEL'))];p.add('damp',im)
    im=paper(250,120,'#f0d6c0',23,4);d=ImageDraw.Draw(im);[hand(d,125,12+i*27,t,14,'#7a1f1c',2,i,'c') for i,t in enumerate(('THE CAT IS NOT','FOR SALE. SHE HAS','PRICED SEVERAL','CUSTOMERS.'))];p.add('cat',im)
    im=paper(300,76,'#27433a',24,5);d=ImageDraw.Draw(im);text(d,150,38,'AMHERST BOOKS','serif',34,'#ece0c2',fit=276);p.add('name',im);p.save()
def build():
    signs();b=building('toa-9583');P0,P1=b['ring'][15],b['ring'][16];L=math.dist(P0,P1);t=((P1[0]-P0[0])/L,(P1[1]-P0[1])/L);U=12.842;head=(math.degrees(math.atan2(-t[1],t[0])))%360;o,_=frame(b,(P0[0]+t[0]*U,P0[1]+t[1]*U),head)
    r=Room('books','Amherst Books','toa-9583',o,round(head,2),[(-3.84,.25),(7.96,.25),(7.96,7.3),(3.3,7.3),(3.3,12.4),(-3.84,12.4)],3.7,floor=0,seed=33,kind='bookshop',sign='Amherst Books (real name, from the map)',sound='small room, soft, full of paper',hours=[[10,20]],
        access=dict(way='fade',why='The building is a hand-made original that is not in this repository; its door must be compared on the build machine.'),sun=200)
    r.info['door']=dict(width=1.14,height=2.3,wall=.25);F=r.wall(0,.25);W=r.wall(-3.84,6);K=r.wall(0,12.4);R1=r.wall(7.96,4);R2=r.wall(3.3,10);J=r.wall(6,7.3);fr='#33463d'
    r.door(F,F.u(0),1.14,3.1,'glass',.25,fr,'#2b3f37',1,floor='#6d5a44',transom=.8);r.window(F,F.u(-2.2),2.7,.6,3.1,.13,(2,1),fr,sill=False);r.window(F,F.u(4.25),6.7,.6,3.1,.13,(5,1),fr,sill=False)
    r.shell(('plaster',GREEN),('boards','#6f4a2c'),('tin','#e0d8c0'),(DARK,.18),None,('#e0d8c0',.12),turn=True,looks={W.i:dict(wall=('brick','#8f5341'))})
    # ---- cases round the walls: six different ones, repeated
    V=[dict(seed=1,full=(1,1,.92,1,1,.6)),dict(seed=2,full=(1,1,1,.8,1,1)),dict(seed=3,full=(.9,1,1,1,.7,1)),dict(seed=4,full=(1,1,.55,1,1,1))];n=[0]
    def case(x,y,yaw,**k):n[0]+=1;v=V[(n[0]*7+n[0]//4)%4];r.put('bookcase',x,y,yaw,h=2.35,wood=WOOD,**v)
    def label(w,u,i,z=2.42):r.hang('picture',w,u,z,.27,name=f'sec_{i}' if isinstance(i,int) else i,sheet='sign',w=.62 if isinstance(i,int) else 1.35,f=.012,frame=DARK)
    for i in range(8):case(-3.69,4.55+i*1.02,90)
    for i in range(6):case(-2.75+i*1.03,12.25,0)
    for i in range(4):case(3.15,8.0+i*1.02,-90)
    for i in range(4):case(4.0+i*1.03,7.15,0)
    for i in range(5):case(7.81,1.75+i*1.03,-90)
    label(W,W.u(5.05),0);label(W,W.u(8.1),1);label(K,K.u(-1.7),2);label(K,K.u(1.4),4);label(R2,R2.u(9.5),6);label(J,J.u(4.5),3);label(R1,R1.u(3.8),'pretend');label(J,J.u(6.6),5)
    r.story('One bay is headed "Books people pretend to have read". It is the tidiest in the shop.',7.8,3.8,2.5)
    r.put('rolling_ladder',-3.18,7.6,90,h=2.5);r.m.tube((-3.5,4.05,2.3),(-3.5,12.1,2.3),.014,.014,6,'metal','#a8833f')
    for x in(.35,3.2):
        for y in(4.45,5.47):
            for a in(-1,1):r.put('bookcase',x+a*.145,y,a*90,h=1.25,n=3,wood=WOOD,seed=7,full=(1,.9,1))
        r.put('book_stack',x-.05,4.3,30,1.28,n=4,seed=int(x));r.put('book_stack',x+.04,5.6,-20,1.28,n=6,seed=int(x)+4)
    r.put('globe',.35,4.95,0,1.28);r.put('table_lamp',3.2,4.9,-90,1.28)
    # ---- windows, tables, till
    r.put('window_ledge',-2.2,.55,0,w=2.9,d=.52,seed=1);r.put('window_ledge',4.25,.55,0,w=6.7,d=.52,seed=2,cat_=True);r.put('cat',5.6,.56,200,.56);pass
    r.put('book_table',2.2,2.35,4,seed=1);r.put('book_table',5.0,2.45,-3,seed=2)
    r.put('counter',-2.45,2.55,90,L=2.0,d=.6,h=1.0,body='#33463d',top='#6b4526');r.put('till',-2.45,2.1,90,1.0);r.put('book_stack',-2.42,2.75,100,1.0,n=5,seed=9);r.put('book_stack',-2.5,3.2,70,1.0,n=7,seed=12);r.put('jar',-2.3,1.78,0,1.0,h=.1,r=.04,fill='#33302a',lid='#c9a24a')
    r.put('stool',-3.3,2.4,90);r.hang('wall_shelf',W,W.u(2.5),1.35,w=1.8,d=.24,wood=WOOD);r.hang('books',W,W.u(2.75),1.35,.12,w=1.2,seed=77,full=.8);r.hang('mug_row',W,W.u(1.85),1.35,.12,n=3);r.hang('picture',W,W.u(2.5),2.0,name='name',sheet='sign',w=1.25);r.hang('paper',W,W.u(3.65),1.6,name='poster_tuba',w=.3);r.hang('paper',W,W.u(1.25),1.65,name='cat',sheet='sign',w=.34,tilt=-2)
    # ---- the game, the corner, the drip
    r.put('rug',5.75,5.1,0,w=2.6,d=1.9,color='#2f4a5a');r.put('chess',5.7,5.1,8);r.put('armchair',4.75,5.15,100,cloth='#7a3f2c');r.put('plain_chair',6.55,5.05,-84);r.put('stool',6.55,6.2,20);r.put('picture',6.55,6.1,-24,.745,name='chess',sheet='sign',w=.26,f=.014,back=True)
    r.story('A chess game stands in the middle of the shop. Do not touch, it is his move, since 9 September.',5.7,5.1,.8)
    r.put('bucket',-.5,9.35,30);r.put('book_line',-.2,10.35,0,2.25);r.decal('stain',-.5,9.35,1.1);r.m.poly([(-.95,8.9,3.695),(-.95,9.8,3.695),(-.05,9.8,3.695),(-.05,8.9,3.695)],'decal','#ffffff',[(Sheet('decal')['stain'][i],Sheet('decal')['stain'][j]) for i,j in((0,1),(0,3),(2,3),(2,1))])
    r.m.tube((-2.2,10.35,2.25),(-3.5,10.35,2.3),.003,.003,3,'leaf','#d8d2c2','');r.m.tube((1.8,10.35,2.25),(3.0,10.35,2.35),.003,.003,3,'leaf','#d8d2c2','')
    r.put('armchair',1.9,11.35,-28,cloth='#4a5a6a');r.put('round_table',.95,11.6,0,r=.25,h=.52,top=DARK);r.put('table_lamp',.95,11.62,0,.52);r.put('cup',1.08,11.45,40,.52);r.put('rug',1.5,10.9,-8,w=2.0,d=1.4)
    r.put('table',-.6,8.0,0,w=1.3,d=.6,top=WOOD,leg=DARK);r.put('picture',-.95,7.95,8,.752,name='damp',sheet='sign',w=.24,f=.012,back=True);r.put('open_book',-.45,7.95,10,.75);r.put('open_book',-.15,8.05,-20,.75);r.put('book_stack',-.68,8.1,15,.75,n=3,seed=21)
    r.story('A bucket under a drip; a whole set of novels dries on a washing line. Damp books are 40 percent off.',-.3,10.2,2)
    for x,y,k,s in((2.55,9.4,8,3),(2.6,11.0,6,8),(-3.3,3.72,9,5),(1.35,6.2,5,6),(4.2,6.75,7,7),(-3.05,11.9,8,2),(7.3,6.8,9,4),(-1.1,6.3,4,9),(-.95,6.05,6,11)):r.put('book_stack',x,y,r.rng.uniform(0,180),n=k,seed=s);r.block(x-.13,x+.13,y-.1,y+.1,0,.03*k,'pile')
    r.put('mat',0,.75,0,w=1.0,d=.6);r.put('coat_rack',-1.25,1.25,0) ;r.put('plant',-1.1,11.85,0,h=1.1,seed=8,pot='#3f6f73')
    r.hang('picture',W,W.u(2.5),2.75,name='map',w=.8) ;r.hang('clock',J,J.u(5.55),3.0,.0,t=(3, 33))
    for q,X,Y,w in(('path',0,1.6,1.4),('path',1.0,3.5,1.6),('path',-1.5,5.4,1.5),('path',-1.6,8.0,1.5),('scuff',.3,1.4,1.3),('scuff',-1.4,4.0,1.2),('scuff',4.0,3.9,1.2)):r.decal(q,X,Y,w,w*(1.4 if q=='path' else 1),z=.004+.0015*(q!='path'))
    r.smear(W,W.u(1.0),.18,1.1,.5);r.shadows()
    # ---- light
    for i,(X,Y,z) in enumerate(((2.2,2.4,2.35),(5.0,2.5,2.35),(-1.9,2.7,2.25),(5.7,5.1,1.85),(-1.4,6.0,2.5),(-1.0,8.7,2.55))):r.put('pendant',X,Y,0,3.7,drop=round(3.7-z,2),shade_='#e6dcc0' if i!=3 else '#6e2f2a',r=.2);r.light(X,Y,z-.06,2700,[1300,1300,1000,900,1500,1500][i],.06,6.5,i in(0,3),of='pendant')
    r.light(1.0,11.5,.98,2500,650,.08,5,of='table lamp');r.light(3.35,4.85,1.75,2500,260,.08,3.5,of='table lamp')
    r.info['spawn']=dict(x=0,y=1.05,yaw=180);r.spot('stand',-3.1,1.95,-90,'staff',does='till');r.spot('stand',-1.75,2.2,90,does='order');r.spot('stand',2.2,1.55,180,does='browse');r.spot('stand',5.0,3.35,0,does='browse');r.spot('stand',-2.9,6.0,90,does='browse');r.spot('stand',7.1,3.5,-90,does='browse')
    r.act('buy',-1.75,2.5,90,'books and town maps',goods=[['a novel, dry',9],['a novel, damp',5],['town map',4],['postcard',1]]);r.act('read',-2.9,8.1,90,'a book from the shelf; time passes');r.act('look',5.6,4.35,180,'the chess game; the pieces stay where they are');r.act('take',-.6,7.4,180,'a very damp book, free',item='damp novel');r.act('look',4.9,1.35,-70,'the cat in the window');r.act('talk',-1.75,1.9,90,'whoever stands at the till')
    r.view('door',(.25,.7,1.64),(1.0,8.4,1.2),76);r.view('window',(6.95,6.45,1.62),(1.6,.6,1.15),72);r.view('drip',(-1.75,6.6,1.6),(.6,11.6,1.35),74);r.view('till',(1.3,3.7,1.6),(-3.6,2.1,1.35),70);return r
if __name__=='__main__':build().save()
