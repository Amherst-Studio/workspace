"""5  Night shop on Triangle Street, toa-10088. Name and room are invented; there is no outer model here, the door lies on the surveyed outline."""
import sys,os,math;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));from lib import *;sys.path.insert(0,H+'/tex')
from ink import Pack,note,plaque,prices
RED,WHITE,BLUE='#a8342a','#dcd8cc','#2f4a6a'
def signs():
    p=Pack('sign_store',1024,512,back='#2f4a6a');p.add('name',plaque(540,100,'#23385a',[('THE LONG NIGHT','black',56,'#f0c46a'),('open until it is not','serifi',22,'#f0ece0')],rim='#f0c46a'))
    p.add('goose',note(260,150,'#f2e08a',['GOOSE FOOD','ONE BAG PER GOOSE.','HE KNOWS IF YOU TAKE','TWO.'],14,'#7a1f1c',2));p.add('bag',plaque(170,190,'#e8dcb8',[('GOOSE','black',40,'#2f5a4a'),('FOOD','black',40,'#2f5a4a'),('for one','serifi',22,'#7a1f1c'),('goose','serifi',22,'#7a1f1c')],rim='#2f5a4a',seed=14));p.add('coffee',prices(330,190,'#23211f','HOT THINGS',[('Cocoa','2.00'),('Coffee, fresh','1.75'),('Coffee, brave','0.50'),('Sausage, turning','2.50')],size=20))
    for i,l in enumerate((['I OWE 1 COCOA','- M.'],['I OWE 2 COCOAS','- STILL M.'],['PAID! (HALF)','- M.'],['BATTERIES, 4.','IT WAS DARK. - O.'],['ONE SMILE. PAID','IN FULL. - ?'],['7 DOUGHNUTS.','NO REGRETS. - D.'])):p.add(f'iou_{i}',note(180,80,['#f2e9c8','#dfe6dc','#f0d6c0','#e8e4da','#e6dcea','#f2e08a'][i],l,12,['#24425a','#7a1f1c','#23262e'][i%3],i+3))
    p.add('iou',plaque(300,54,'#d8c49a',[('THE WALL OF TRUST','serif',28,'#4a2f1c')],seed=9));p.add('batt',plaque(200,60,'#a8342a',[('BATTERIES? ASK','black',24,'#f0ece0')],seed=10));p.add('wet',plaque(130,190,'#e8c22a',[('WET','black',40,'#1d1a18'),('since','serifi',22,'#1d1a18'),('nine','serifi',22,'#1d1a18')],seed=11));p.add('cat',note(210,80,'#e8e4da',['THE CAT IS NOT','ON OFFER.'],14,'#23262e',12));p.save()
def build():
    signs();b=building('toa-10088');P0,P1=(-10.11,-14.64),(3.16,-16.4);Ln=math.dist(P0,P1);t=((P1[0]-P0[0])/Ln,(P1[1]-P0[1])/Ln);hd=math.degrees(math.atan2(-t[1],t[0]))%360;u=9.75;o,_=frame(b,(P0[0]+t[0]*u,P0[1]+t[1]*u),hd)
    r=Room('store','The Long Night','toa-10088',o,round(hd,2),[(-8.1,.25),(3.1,.25),(3.1,9.3),(-8.1,9.3)],3.0,floor=.1,seed=51,kind='shop',sign='The Long Night (invented)',sound='hum of the coolers, a small radio, the door bell',hours=[[0,24]],wear=1.5,
        access=dict(way='fade',why='There is no outer model of this building in the repository; the door lies on the surveyed outline.'),sun=140)
    r.info['door']=dict(width=1.7,height=2.3,wall=.25);F=r.wall(0,.25);L=r.wall(-8.1,4);B=r.wall(-3,9.3);R=r.wall(3.1,4);fr='#8a8c8c'
    r.door(F,F.u(0),1.7,2.75,'glass',.25,fr,'#5a5c5e',2,floor='#77756c',transom=.42)
    for x in(-6.0,-2.85):r.window(F,F.u(x),2.8,.55,2.75,.14,(1,1),fr,stool=.1)
    r.shell(('plaster','#d8d2c0'),('tile','#d4cfc0','#b9b4a4'),('plaster','#dedacb'),('#4a4a48',.12),('paint','#c9c4b2',1.0,RED),None,cell=.45)
    for w in r.walls:                                                                                                                     # a stripe all round
        for a,c in gaps(0,w.L,[(h[0]-.1,h[1]+.1) for h in w.holes if h[3]>2.4]):q=Mesh();q.quad(a,c,2.42,2.62,-.004,'paint',RED);q.quad(a,c,2.62,2.68,-.004,'paint','#d9a03a');w.add(q)
    # ---- shelves in the middle, goods on the left, cold drinks at the back
    for j,y in enumerate((3.15,4.95,6.75)):
        for i,x in enumerate((-5.95,-3.5)):r.put('gondola',x,y,180*((i+j)%2),L=2.4,seed=1+(i+j)%2)
    for i in range(5):r.put('wall_goods',-7.76,2.2+i*1.23,90,w=1.2,h=1.95,seed=1+i%2)
    for i in range(6):r.put('cooler',-7.68+i*.74,8.97,0,seed=1+i%2,color=BLUE)
    r.put('ice_chest',-5.9,.72,180);r.put('news_rack',-1.35,.85,170);r.put('crate',-3.4,.62,186,.0);r.put('crate',-2.9,.6,176,.0,fill='');r.put('crate',-3.4,.62,180,.262)
    # goose food at the end of the middle shelf
    for i,(y,z,l) in enumerate(((4.64,0,'#b8935e'),(5.26,0,'#a9845a'))):r.put('sack',-1.95,y,90+4*i,z,label='bag',sheet='sign',color=l)
    q=Mesh();q.quad(-.24,.24,0,.277,0,'sign','#ffffff',Sheet('sign')['goose']);q.box(-.25,.25,.002,.01,-.01,.287,'grain','#8a5a34');r.m.add(q,(-2.27,4.95,.98),90);r.story('Goose food has its own place, and a rule: one bag per goose. He knows.',-2.0,4.95,1.1)
    # ---- the counter
    r.put('counter',1.25,3.1,-90,L=2.6,d=.62,h=1.0,body=BLUE,top='#c9b98f');r.put('till',1.2,2.6,-90,1.0);r.put('jar',1.1,3.15,0,1.0,h=.22,r=.07,fill='#b5382a',level=.8,lid='#c9cccc');r.put('jar',1.1,3.33,0,1.0,h=.22,r=.07,fill='#d9a03a',level=.45,lid='#c9cccc');r.put('flat_paper',1.28,3.72,-84,1.0,name='news',w=.34);r.put('cat',1.3,3.75,-70,1.004,color='#3f3a36');r.put('paper',.925,3.72,-90,.75,name='cat',sheet='sign',w=.24)
    r.put('stool',2.1,3.55,-70,wood='#7a5230');r.put('open_book',1.4,2.25,-96,1.0);r.put('cup',1.38,2.0,30,1.0,color='#3f6f73')
    for i,(sd,only) in enumerate(((3,None),(5,[14,15,8,6]),(3,None))):r.put('wall_goods',2.76,1.75+i*1.23,-90,w=1.2,h=1.95,seed=sd,wood='#8a6238',only=only)
    r.hang('paper',R,R.u(3.0),2.2,name='batt',sheet='sign',w=.62);r.hang('picture',R,R.u(6.6),2.02,name='name',sheet='sign',w=1.6,f=.02,frame='#8a8c8c');r.hang('clock',R,R.u(5.0),2.2,r=.17,t=(11,52))
    # ---- hot things
    r.put('counter',1.55,8.95,0,L=2.8,d=.62,h=.92,body='#c9c4b2',top='#b9bcbc',stone=True);r.put('airpots',.75,9.05,0,.92);r.put('hotdogs',1.55,9.0,0,.92);r.put('coffee_pots',2.35,9.02,0,.92);r.put('cup_tower',.32,9.05,0,.92,n=14);r.put('cup_tower',.42,8.95,0,.92,n=9);r.put('napkins',2.78,9.0,0,.92)
    r.hang('menu_board',B,B.u(1.55),1.55,name='coffee',w=1.1,frame='#8a8c8c');r.put('bin_',2.75,8.1,0,color='#4a4a48',h=.75,r=.2);r.put('round_table',2.35,6.75,0,r=.34,stone=True,top='#d8cfb4');r.put('chair',2.3,6.1,178);r.put('chair',1.68,6.9,104);r.put('cup',2.4,6.7,20,.74,saucer=False);r.put('flat_paper',2.25,6.9,40,.74,name='mag_3',w=.18)
    # ---- the wall of trust
    r.hang('paper',F,F.u(2.0),2.13,name='iou',sheet='sign',w=.8)
    for i in range(6):r.hang('paper',F,F.u(1.55+.42*(i%3))+r.rng.uniform(-.03,.03),1.82-.3*(i//3),name=f'iou_{i}',sheet='sign',w=.34,tilt=r.rng.uniform(-6,6))
    r.story('The wall of trust: notes from people who will pay later. M. has paid, half.',2.0,.3,1.7)
    # ---- wet floor
    q=Mesh()
    for s in(0,180):e=Mesh();e.poly([(-.14,-.17,0),(.14,-.17,0),(.11,-.01,.56),(-.11,-.01,.56)],'paint','#e8c22a');k=Sheet('sign')['wet'];e.poly([(-.11,-.147,.09),(.11,-.147,.09),(.092,-.035,.48),(-.092,-.035,.48)],'sign','#ffffff',[(k[0],k[1]),(k[2],k[1]),(k[2],k[3]),(k[0],k[3])]);q.add(e,(0,0,0),s)
    r.m.add(q,(-1.0,7.3,0),25);r.block(-1.17,-.83,7.13,7.47,0,.56,'wet floor sign');r.put('bucket',-.55,7.85,0);r.m.tube((-.55,7.85,.05),(-.2,8.3,1.35),.013,.013,6,'grain','#a87a48');r.decal('dirt',-.9,7.7,1.5,z=.005);r.story('A sign says the floor has been wet since nine. The bucket is still waiting.',-1.0,7.3,.5)
    r.hang('paper',L,L.u(1.1),1.6,name='poster_owls',w=.36,tilt=1);r.hang('paper',B,B.u(-2.75),1.55,name='poster_kazoo',w=.34,tilt=-2);r.hang('paper',B,B.u(-2.35),1.6,name='note_5',w=.22,tilt=4);r.hang('paper',B,B.u(-.5),1.75,name='poster_table',w=.38);r.put('neon',-2.85,.4,0,2.05,text='OPEN',h=.4,color='#ff6a4a',r=.009,solid=False);r.put('neon',-6.0,.4,0,2.05,text='COCOA',h=.36,color='#7ad8c0',r=.008,solid=False);r.put('mat',0,1.0,0,w=1.8,d=1.1);r.put('plant',2.75,.7,0,h=.8,seed=9)
    r.shadows()
    # ---- light: tubes, warmer than most; lamps at the counter and the hot things
    for i,(x,y) in enumerate(((-5.9,2.2),(-2.6,2.2),(-5.9,5.85),(-2.6,5.85),(-4.3,8.0),(.9,6.3))):r.put('tube_light',x,y,90,2.99,L=1.5,color='#fff2d4');r.light(x,y,2.84,3400,1050,.4,7,i in(1,2),of='tube light')
    for y in(2.4,3.7):r.put('pendant',1.2,y,0,3.0,drop=.95,shade_=RED,r=.17)
    r.light(1.2,3.05,1.98,2600,800,.3,5,of='two pendants over the counter');r.light(1.55,8.75,2.3,2600,480,.1,4,of='lamp over the hot counter');r.put('pendant',1.55,8.75,0,3.0,drop=.62,shade_=BLUE,r=.15)
    r.info['spawn']=dict(x=0,y=1.25,yaw=180);r.spot('stand',2.05,2.7,90,'staff',does='till');r.spot('stand',.62,2.65,-90,does='order');r.spot('stand',-4.7,8.15,180,does='browse');r.spot('stand',-4.7,4.05,0,does='browse');r.spot('stand',-4.7,5.85,180,does='browse')
    r.act('buy',.62,2.6,-90,'what one needs at night',goods=[['cocoa',2],['batteries',4],['goose food',3],['doughnut',1.5],['newspaper',1]]);r.act('take',-1.2,4.95,90,'goose food; one bag',item='goose food');r.act('pour',1.2,8.3,180,'a hot cocoa from the flask, paid at the counter',goods=[['cocoa',2]]);r.act('read',2.0,1.0,0,'the wall of trust');r.act('look',.6,3.75,-90,'the cat on the newspapers')
    r.view('door',(.35,.9,1.64),(-3.6,7.6,1.15),78);r.view('counter',(-1.1,5.3,1.6),(2.2,2.1,1.2),72);r.view('aisle',(-7.0,4.05,1.6),(-.4,4.7,1.0),76);r.view('hot',(-.3,5.6,1.6),(1.7,9.2,1.15),70);return r
if __name__=='__main__':build().save()
