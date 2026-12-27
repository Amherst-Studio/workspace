"""7  Diner on Northampton Road, toa-16782. Name and room are invented; door and windows are measured on the outer model."""
import sys,os,math;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));from lib import *;sys.path.insert(0,H+'/tex')
from ink import Pack,note,plaque,prices
RED,CREAM,TEAL='#9a2a22','#e8dcc0','#4f7f7c'
def signs():
    p=Pack('sign_diner',1024,512,back='#7d1f18');p.add('name',plaque(520,96,'#7d1f18',[('THE SECOND EGG','black',58,'#f7e9c4')],rim='#f0c46a'))
    p.add('menu_a',prices(420,190,'#1f2a2c','BREAKFAST, ANY HOUR',[('Two eggs','4.50'),('One egg, lonely','2.00'),('Stack of five','6.00'),('Hash, do not ask','5.50')],size=21));p.add('menu_b',prices(420,190,'#1f2a2c','NOT BREAKFAST',[('Soup','4.00'),('Grilled cheese','5.00'),('Pie','3.75'),('Pie, second','3.00')],size=21,seed=2))
    p.add('days',plaque(250,130,'#e8e4da',[('DAYS SINCE THE LAST','sans',19),('BROKEN PLATE','sans',19),('0','black',52,'#b5281f')],rim='#23467a',seed=3));p.add('stool',note(230,110,'#f2e9c8',['THIS ONE SQUEAKS.','IT IS PART OF','THE MUSIC.'],15,'#24425a',4));p.add('egg',note(230,120,'#f2e08a',['ORDER 1: ONE EGG','ORDER 2: THE OTHER','- SAME MAN, 31 YEARS'],12,'#7a1f1c',5))
    p.add('juke',note(230,90,'#e8e4da',['PLAYS B7 WHATEVER','YOU PRESS. ENJOY B7.'],13,'#23262e',6));p.add('rest',plaque(170,54,'#23467a',[('REST ROOM','sans',25,'#f0ece0')],seed=7));p.add('open',plaque(220,90,'#23467a',[('ALWAYS OPEN','black',26,'#f0ece0'),('except Tuesdays, 3 to 4','serifi',18,'#f0c46a')],seed=8));p.save()
def build():
    signs();b=building('toa-16782');hd=326.0;a=math.radians(hd);f=(math.sin(a),math.cos(a));rt=(math.cos(a),-math.sin(a));u0,dep=-4.22,-10.76;o,_=frame(b,(rt[0]*u0+f[0]*dep,rt[1]*u0+f[1]*dep),hd)
    r=Room('diner','The Second Egg','toa-16782',o,hd,[(-8.75,.3),(9.6,.3),(9.6,7.7),(-8.75,7.7)],2.75,floor=.5,seed=71,kind='diner',sign='The Second Egg (invented)',sound='medium room, plates, a jukebox, a griddle',hours=[[0,24]],wear=1.3,
        access=dict(way='fade',why='The outer model has a painted-on double door here and no opening.',measured='door, windows and floor height are measured on the outer model'),sun=235)
    r.info['door']=dict(width=1.88,height=2.28,wall=.3);F=r.wall(0,.3);L=r.wall(-8.75,4);R=r.wall(9.6,4);fr='#4a3a30'
    r.door(F,F.u(0),1.88,2.28,'glass',.3,fr,'#7a2f28',2,floor='#77716a')
    for x in(-7.33,-3.57,3.95,7.71):r.window(F,F.u(x),2.16,.76,2.45,.17,(2,0),fr,stool=.1)
    r.shell(('plaster',CREAM),('tile','#e0d8c2','#7a2a24'),('tin','#e6dcc2'),('#5a2a22',.14),('tile',TEAL,1.0,'#b9bcbc'),('#b9bcbc',.08),cell=.42)
    p=r.partition(-8.75,5.95,9.6,5.95,.12,('plaster',CREAM),('paint','#dcdccb'),('#5a2a22',.14),('tile','#e6dcc2',1.95,'#b9bcbc'));x=lambda X:p.u(X,5.95)
    p.holes.append(tuple(sorted((x(-1.1),x(1.2))))+(1.12,1.72));h=p.holes[-1];q=Mesh();q.box(h[0]-.05,h[1]+.05,-.22,.18,1.08,1.12,'metal','#b9bcbc','',.004);[q.box(a_,a_+.05,-.02,.14,1.12,1.72,'metal','#b9bcbc','du') for a_ in(h[0]-.05,h[1])];q.box(h[0]-.05,h[1]+.05,-.02,.14,1.72,1.78,'metal','#b9bcbc');p.add(q)
    r.door(p,x(6.6),.9,2.05,'open',.12,'#b9bcbc',floor='#77716a');r.shell2(p)
    # ---- booths under the windows
    foods=['eggs','stack','crumbs'];n=0
    for c in(-7.72,-5.82,-3.92,-2.02,2.05,3.95,5.85,7.75):
        r.put('booth',c-.68,.94,90,w=1.2,vinyl=RED);r.put('booth',c+.68,.94,-90,w=1.2,vinyl=RED);r.put('table',c,.94,90,w=1.16,d=.64,top='#d8cfb4',leg='#8a8c8c');r.put('table_set',c,.5,180,.75)
        if n%2==0:r.put('plate',c-.16,1.0+.1*(n%3),0,.75,food=foods[n//2%3]);r.put('cup',c-.02,1.3,50*n,.75,color='#e8e0cc')
        if n%4==0:r.put('plate',c+.18,.92,0,.75,food=foods[(n//2+1)%3])
        n+=1
    # ---- the counter
    r.put('diner_counter',-.35,3.95,0,L=8.05,body=RED)
    for i in range(12):r.put('diner_stool',-4.0+i*.66,3.42,0,seat=True,**(dict(patch='#c9c4b0') if i==8 else {}))
    r.put('till',-3.95,3.95,0,.98);r.put('cake_dome',-3.25,4.05,0,.98);r.put('cake_dome',-2.85,4.0,40,.98,kind='cake');r.put('cake_dome',3.1,4.02,10,.98)
    for X in(-1.4,.55,2.4):r.put('table_set',X,3.95,0,.98)
    r.put('plate',-.72,3.8,0,.98,food='eggs');r.put('cup',-.45,3.78,10,.98);r.put('plate',1.25,3.8,0,.98,food='stack');r.put('cup',1.52,3.8,70,.98);r.put('flat_paper',-.05,3.82,6,.98,name='news',w=.3);r.put('cup',1.92,3.8,120,.98);r.put('open_book',2.75,3.84,0,.98)
    r.hang('paper',p,x(3.05),1.62,name='egg',sheet='sign',w=.3,tilt=2);r.story('Two orders hang by the hatch: one egg, and the other one. The same man, for 31 years.',3.0,5.9,1.6);r.put('paper',1.3,3.636,0,.7,name='stool',sheet='sign',w=.22);r.story('The ninth stool has a patch on it and a note: it squeaks, and that is part of the music.',1.28,3.4,.77)
    # ---- behind it
    r.put('griddle',2.75,5.52,0,w=1.6);r.hang('hood',p,x(2.75),1.98,w=1.8,d=.85,h=.6)
    for c,l in((.05,3.6),(-2.65,1.7),(4.55,1.8)):r.put('counter',c,5.64,0,L=l,d=.58,h=.92,body='#b9bcbc',top='#c9cccc',stone=True)
    r.put('coffee_pots',-3.0,5.6,0,.92);r.put('coffee_pots',-2.35,5.6,0,.92);r.put('mug_row',-1.25,5.5,0,.92,n=6);r.put('cup_tower',4.1,5.62,0,.92,n=12);r.put('bag',4.75,5.62,0,.92,label='label_01')
    r.put('cooler',-4.05,5.6,0,color='#b9bcbc',seed=4);r.put('drinks',-5.4,5.6,0);r.hang('wall_shelf',p,x(-2.65),1.55,w=1.6,d=.22,wood='#8a8c8c');r.hang('mug_row',p,x(-3.0),1.55,.12,n=6);r.hang('mug_row',p,x(-2.25),1.55,.12,n=5)
    for i in range(3):r.put('plate',-.55+i*.42,5.98,0,1.121,food=['stack','eggs','crumbs'][i])
    r.hang('menu_board',p,x(-.62),1.86,name='menu_a',w=1.42,frame='#8a8c8c');r.hang('menu_board',p,x(.92),1.86,name='menu_b',w=1.42,frame='#8a8c8c');r.hang('picture',p,x(-3.6),2.05,name='name',sheet='sign',w=1.75,f=.02,frame='#b9bcbc')
    r.hang('paper',p,x(4.6),1.55,name='days',sheet='sign',w=.4);r.story('Days since the last broken plate: 0. The figure is on a hook, and the hook is well worn.',4.6,5.9,1.6);r.hang('clock',p,x(5.55),2.15,r=.18,t=(3,2));r.hang('picture',p,x(6.6),2.22,name='rest',sheet='sign',w=.42,f=.01)
    # ---- kitchen strip behind the hatch
    r.put('stove',-.6,7.35,0);r.put('counter',.9,7.36,0,L=2.1,d=.6,h=.9,body='#c9c4b0',top='#b9bcbc',stone=True);r.put('fridge',2.7,7.3,0,h=1.85);r.put('shelf',-2.3,7.5,0,w=1.6,h=1.9,d=.34,n=5,wood='#8a8c8c');r.put('sack',-3.6,7.3,10);r.put('sack',-4.15,7.35,-14,label='label_04',lie=True)
    for i in range(6):r.put('can',.1+i*.16,7.4,0,.9,label=['label_08','label_09'][i%2],r=.06,h=.15)
    # ---- the ends of the room
    r.put('jukebox',-8.42,3.25,90);r.hang('paper',L,L.u(4.0),1.5,name='juke',sheet='sign',w=.3,tilt=-3);r.story('The jukebox plays B7 whatever one presses.',-8.4,3.3,1.0);r.put('round_table',-7.35,4.55,0,r=.42,stone=True,top='#d8cfb4');r.put('chair',-7.35,3.85,176);r.put('chair',-6.65,4.7,-96);r.put('cup',-7.25,4.6,30,.74)
    r.put('round_table',7.7,3.9,0,r=.42,stone=True,top='#d8cfb4');r.put('chair',8.4,3.85,-88);r.put('chair',7.7,3.2,184);r.put('chair',7.05,4.05,98);r.put('table_set',7.72,3.95,0,.74);r.put('coat_rack',9.15,5.45,20);r.put('plant',9.2,2.35,0,h=1.15,seed=3,n=16,pot='#4f7f7c')
    for i,(y,w_,nm) in enumerate(((2.6,.62,'hill_0'),(3.5,.5,'light_1'),(4.3,.62,'hill_2'))):r.hang('picture',R,R.u(y),1.4+.1*(i%2),name=nm,w=w_,f=.03,frame='#8a8c8c')
    r.hang('picture',L,L.u(2.3),1.45,name='map',w=.7,f=.03,frame='#8a8c8c');r.hang('paper',L,L.u(4.9),1.6,name='poster_dance',w=.32,tilt=2);r.put('neon',3.95,.42,0,1.75,text='EGGS',h=.3,color='#ff8a4a');r.put('neon',-3.57,.42,0,1.75,text='OPEN',h=.28,color='#7ad8c0');r.put('mat',0,1.0,0,w=1.8,d=1.0)
    r.shadows()
    # ---- light: eight lamps over the booths, shared by four lights; the counter; the hatch
    for c in(-7.72,-5.82,-3.92,-2.02,2.05,3.95,5.85,7.75):r.put('pendant',c,.98,0,2.75,drop=.98,shade_=TEAL,r=.16)
    for X in(-3.3,-1.1,1.1,3.3):r.put('pendant',X,3.95,0,2.75,drop=.75,shade_=RED,r=.15)
    for i,X in enumerate((-6.77,-2.97,3.0,6.8)):r.light(X,1.1,1.72,2600,900,.3,6,i==2,of='two pendants over the booths')
    for i,X in enumerate((-2.2,2.2)):r.light(X,3.9,1.95,2700,1100,.35,6,i==0,of='two pendants over the counter')
    r.light(.1,6.85,2.4,3000,800,.2,4,of='kitchen lamp');r.light(-8.0,3.25,1.1,2100,260,.2,4,of='jukebox',color=[1,.68,.36]);r.put('tube_light',.1,6.85,90,2.74)
    r.info['spawn']=dict(x=0,y=1.25,yaw=180);r.spot('stand',-3.95,4.75,0,'staff',does='till');r.spot('stand',2.75,4.75,180,'staff',does='cook');r.spot('stand',-2.6,4.75,180,'staff',does='coffee');r.spot('stand',-4.55,3.1,-145,does='order')
    r.act('buy',-4.55,3.1,-145,'breakfast at any hour',goods=[['two eggs',4.5],['one egg, lonely',2],['stack of five',6],['coffee',2],['pie',3.75]]);r.act('play',-7.7,3.25,90,'B7 on the jukebox');r.act('talk',-1.05,2.85,180,'whoever sits at the counter');r.act('read',4.6,4.9,180,'the plate counter')
    r.view('door',(-.6,1.0,1.64),(3.2,5.6,1.2),80);r.view('counter',(-5.0,2.6,1.6),(1.2,4.6,1.2),72);r.view('booths',(.4,3.0,1.62),(-7.2,1.2,1.0),74);r.view('juke',(-3.2,2.5,1.58),(-8.7,3.7,1.1),66);return r
if __name__=='__main__':build().save()
