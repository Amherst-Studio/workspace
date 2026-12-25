"""10  Repair garage on South Whitney Street, toa-9264. Name and room are invented; door and windows are measured on the outer model."""
import sys,os,math;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));from lib import *;sys.path.insert(0,H+'/tex')
from ink import Pack,note,plaque,prices
RED,GREY,CREAM='#a82a20','#8f9088','#d8d0b8'
def signs():
    p=Pack('sign_garage',1024,512,back='#3a3a38');p.add('name',plaque(520,110,'#23467a',[('THE PATIENT WRENCH','black',50,'#f0ece0'),('repairs, paint, second opinions','serifi',26,'#f0c46a')],rim='#f0ece0'))
    p.add('prices',prices(420,250,'#23211f','WHAT IT COSTS',[('Paint, any colour','40'),('Paint, that green','60'),('Dents out','25'),('Dents in','ask nobody'),('Looking under it','free')],size=22))
    p.add('job',note(250,170,'#f2e9c8',['JOB 214. CANOE.','WANTS WHEELS.','WHEELS: YES','BRAKES: ?'],17,'#23262e',2));p.add('caps',plaque(330,80,'#e6dcc0',[('19 FOUND, 0 ALIKE','black',34,'#8a2a22'),('still looking for the pairs','serifi',20)],seed=3))
    p.add('hammer',note(210,120,'#f2e08a',['WHO HAS IT?','- NOT ME','- NOR ME','- IT IS IN THE CAR'],13,'#1f3f7a',4));p.add('dog',note(230,90,'#e8e4da',['THE DOG IS THE MANAGER.','HE IS AT LUNCH.'],13,'#7a1f1c',5))
    p.add('hands',plaque(300,110,'#d9b03a',[('MIND YOUR HEAD','black',34,'#1d1a18'),('the lift does not mind it','serifi',22,'#1d1a18')],rim='#1d1a18',seed=6));[p.add(f'oil_{i}',plaque(80,104,c,[(a,'black',20,k),(b_,'serifi',14,k)],seed=20+i)) for i,(c,a,b_,k) in enumerate((('#23467a','OIL','thick','#f0ece0'),('#d8a62a','OIL','thin','#1d1a18'),('#3a3a38','BOLTS','mostly','#f0c46a'),('#a82a20','PAINT','that green','#f0ece0')))];p.add('bay',plaque(180,110,'#d8d0b8',[('BAY 1','black',44,'#23467a'),('yours, if you like','serifi',20)],seed=7));p.save()
def build():
    signs();b=building('toa-9264');h=277.18;a=math.radians(h);rt=(math.cos(a),-math.sin(a));u0=9.49;o,_=frame(b,(22.02+rt[0]*u0,6.115+rt[1]*u0),h)
    r=Room('garage','The Patient Wrench','toa-9264',o,h,[(-9.1,.3),(2.1,.3),(2.1,10.3),(-9.1,10.3)],3.9,floor=.16,seed=101,kind='garage',sign='The Patient Wrench (invented)',sound='large hard room, compressor now and then, a radio',hours=[[8,18]],wear=1.6,
        access=dict(way='fade',why='The outer model has a painted-on door here and no opening.',measured='door, windows and floor height are measured on the outer model'),sun=190,bay=dict(x=-6.9,y=5.3,yaw=0,length=5.2,width=2.6,note="free floor for the player's car; the game sets it there"))
    r.info['door']=dict(width=.98,height=2.14,wall=.3);F=r.wall(0,.3);L=r.wall(-9.1,5);B=r.wall(-3,10.3);R=r.wall(2.1,5);fr='#5a6a70'
    r.door(F,F.u(0),.98,2.14,'glass',.3,fr,'#3f5a6a',1,floor='#77756c')
    for x in(-7.28,-3.64):r.window(F,F.u(x),2.3,.96,2.52,.18,(1,1),'#c9c8bc',stool=.16)
    r.shell(('concrete',CREAM),('concrete',GREY),('paint','#b9b6a8'),('#4a4a48',.12),('paint','#5f7a78',1.25,'#3f5553'),None,cell=.8)
    for x in(-5.6,-2.0):r.m.box(x-.09,x+.09,.3,10.3,3.62,3.9,'metal','#6a5a4a','ufb')                                                     # steel beams
    r.put('column',-5.6,10.1,0,w=.24,h=3.62,color='#8a8a80',foot='#c9962a')
    # ---- the lift with something that is not a car, and the free bay
    r.put('post_lift',-3.35,5.2,0,note='hands');r.put('canoe',-3.35,5.2,0,1.27);r.hang('paper',F,F.u(-5.46),1.75,name='bay',sheet='sign',w=.42);q=Mesh();q.quad(-.17,.17,0,.23,0,'sign','#ffffff',Sheet('sign')['job']);r.m.add(q,(-4.73,5.06,1.62),0)
    r.story('A canoe stands on the car lift. It has four bicycle wheels already; the job card asks about brakes.',-3.35,5.2,1.5)
    for x in(-8.25,-5.55):r.m.flat(x-.05,x+.05,2.7,7.9,.003,'paint','#c9a23a')
    r.m.flat(-8.25,-5.55,7.85,7.95,.0032,'paint','#c9a23a')
    for n,x,y,w in(('stain',-6.9,4.4,.9),('stain',-6.4,6.1,.5),('dirt',-6.9,5.6,2.2),('dirt',-3.3,5.2,2.6),('stain',-2.7,6.4,.7),('path',-1.0,3.4,1.6),('scuff',-6.9,3.2,1.8),('scuff',-7.2,6.9,1.8),('dirt',-1.7,9.2,1.6)):r.decal(n,x,y,w,w*(1.3 if n=='dirt' else 1),z=.0044+.0004*(n=='scuff'))
    # ---- back wall: bench, board, chest, the big door to the yard
    r.put('workbench',-1.75,9.93,0,w=2.3);r.hang('pegboard',B,B.u(-1.75),1.3,w=2.2);r.hang('paper',B,B.u(-1.38),1.62,.016,name='hammer',sheet='sign',w=.2,tilt=4);r.story('Tools hang inside painted outlines. The hammer is missing, and four people have left their opinion about it.',-1.4,10.2,1.7)
    r.put('tool_chest',.05,10.03,0);r.put('radio',-1.0,10.0,-12,.92);r.put('table_lamp',-2.55,10.0,20,.92,shade_='#3a3a38');r.put('jar',-1.9,10.05,0,.92,h=.13,r=.05,fill='#8a8c8c');r.put('jar',-1.77,10.08,0,.92,h=.13,r=.05,fill='#b98a3a');r.put('cup',-1.35,9.8,40,.92,color='#a8442c',saucer=False)
    r.hang('roller_door',B,B.u(-7.35),0,w=2.7,h=2.75);r.put('compressor',-4.7,9.95,0);r.put('drum',-3.9,9.95,0,label='oil_0');r.put('drum',-3.26,9.92,0,color='#8a2a22',label='oil_1')
    # ---- left: hub caps and tyres
    r.hang('hubcaps',L,L.u(5.2),2.95);r.hang('paper',L,L.u(5.2),1.62,name='caps',sheet='sign',w=.62);r.story('Nineteen lost hub caps on the wall, no two alike.',-9.0,5.2,2.4)
    for i,(x,y,n) in enumerate(((-8.72,1.1,4),(-8.72,1.8,3),(-8.72,2.5,5),(1.74,9.65,4),(1.72,8.95,2))):
        for k in range(n):r.put('tyre',x+r.rng.uniform(-.02,.02),y+r.rng.uniform(-.02,.02),r.rng.uniform(0,90),k*.2)
        r.block(x-.31,x+.31,y-.31,y+.31,0,.2*n,'tyres')
    # ---- right: the desk, the keys, oil on shelves
    r.put('counter',1.0,2.75,-90,L=2.0,d=.6,h=1.0,body='#5f7a78',top='#8a6238',ends='lr');r.put('till',1.0,2.25,-90,1.0);r.put('book_stack',1.02,3.35,70,1.0,n=5,seed=7);r.put('flat_paper',.95,2.85,-80,1.0,name='news',w=.28);r.put('stool',1.72,2.9,-90,wood='#7a5230');r.put('airpots',1.9,4.05,-90,.9,n=1)
    r.put('counter',1.86,4.2,-90,L=.8,d=.44,h=.9,body='#5f7a78',top='#8a6238');r.put('cup_tower',1.86,4.42,0,.9,n=9)
    for i in range(3):r.put('wall_goods',1.74,5.4+i*1.22,-90,w=1.2,h=1.9,d=.34,seed=4+i%2,wood='#8a8c88',only='oil')
    r.hang('menu_board',R,R.u(2.7),1.75,name='prices',w=1.15,frame='#3a3a38');r.hang('picture',R,R.u(4.25),2.15,name='name',sheet='sign',w=1.35,f=.02,frame='#3a3a38');r.hang('clock',R,R.u(1.2),2.35,r=.17,t=(7,14))
    r.put('plain_chair',-1.35,.78,178,wood='#3f6f73');r.put('plain_chair',-1.95,.8,184,wood='#a8442c');r.put('dog_bed',-3.55,.85,4);r.hang('paper',F,F.u(-1.65),1.6,name='dog',sheet='sign',w=.36,tilt=-2);r.put('bucket',-2.75,.7,0);r.story('A dog bed under the window with a bone in it. The dog runs the place, says the note, and is at lunch.',-3.5,.8,.1)
    r.hang('paper',L,L.u(8.35),1.75,name='poster_owls',w=.4);r.hang('paper',F,F.u(.95),1.6,name='poster_tuba',w=.3,tilt=2);r.hang('paper',F,F.u(1.4),1.5,name='poster_kazoo',w=.28,tilt=-2)
    r.put('crate',-5.0,.75,12,fill='');r.put('crate',-5.0,.76,4,.262,fill='')
    r.shadows()
    # ---- light: tubes under the beams, warm lamps at the desk and the bench
    for x,y in((-6.9,3.6),(-6.9,6.9),(-3.35,3.0),(-3.35,7.6),(-.3,5.8)):
        r.put('tube_light',x,y,90,3.3,color='#fff0cc');[r.m.tube((x+e,y,3.3),(x+e,y,3.9),.004,.004,4,'metal','#2b2a2a','') for e in(-.5,.5)];r.light(x,y,3.12,3500,1500,.35,8,(x,y) in((-6.9,3.6),(-3.35,7.6)),of='tube light')
    r.put('pendant',1.0,2.75,0,3.9,drop=1.75,shade_='#2f6b4a',r=.2);r.light(1.0,2.75,2.05,2600,750,.06,5,of='pendant over the desk');r.light(-2.45,9.85,1.4,2600,420,.08,4,of='bench lamp')
    r.info['spawn']=dict(x=-.1,y=1.15,yaw=180);r.spot('stand',1.62,2.35,90,'staff',does='till');r.spot('stand',-1.75,9.2,180,'staff',does='bench');r.spot('stand',-4.95,3.9,-130,'staff',does='look at the canoe');r.spot('stand',.38,2.5,-90,does='order')
    r.act('buy',.38,2.25,-90,"paint and repair for the player's car",goods=[['paint, any colour',40],['paint, that green',60],['dents out',25]],service='car');r.act('read',-3.35,2.6,180,'the job card of the canoe');r.act('look',-7.9,2.7,120,'nineteen hub caps');r.act('talk',.38,2.95,-90,'whoever minds the desk');r.act('take',-2.6,1.45,0,'the bone; the dog will know',item='bone')
    r.view('door',(1.3,1.2,1.66),(-4.4,7.4,1.3),78);r.view('lift',(-7.4,1.6,1.6),(-2.6,6.6,1.4),72);r.view('bench',(-4.6,7.7,1.62),(-.3,10.1,1.25),72);r.view('desk',(-2.0,7.7,1.62),(1.35,2.6,1.25),74);return r
if __name__=='__main__':build().save()
