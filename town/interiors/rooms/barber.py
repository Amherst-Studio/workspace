"""6  Barber behind North Pleasant Street, toa-9689. Name and room are invented; the door is measured on the model of this repository, but the game has a hand-made roof on this building."""
import sys,os,math;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));from lib import *;sys.path.insert(0,H+'/tex')
from ink import Pack,note,plaque,prices
GREEN,CREAM,WOOD,OX='#2f4f48','#e4d6b8','#5a3420','#7a241d'
def signs():
    p=Pack('sign_barber',1024,512,back='#2f4f48');p.add('name',plaque(520,110,'#23403a',[('A LITTLE OFF','black',54,'#f0d08a'),('hair, beards, opinions','serifi',25,'#f0ece0')],rim='#f0d08a'))
    p.add('prices',prices(400,250,'#2a1d16','WHAT IS IT TODAY',[('A little off','12'),('A lot off','12'),('Put it back','no'),('Beard, shaped','8'),('Just sitting','free')],size=22));p.add('walt',note(230,130,'#f2e9c8',['CHAIR 3: WALT.','NO HAIR SINCE 1989.','COMES FOR THE TALK.'],13,'#24425a',2));p.add('board',plaque(330,70,'#d8c49a',[('BEFORE. WE LOST THE AFTERS.','serif',22,'#4a2f1c')],seed=3))
    from PIL import ImageDraw as D
    for i in range(10):                                                                                                                  # drawn heads, nobody in particular
        im=paper_(96,112,i);d=D.Draw(im);sk=['#d8a884','#8a5a3c','#e8c4a0','#6a4430','#c99470'][i%5];h=['#2a1c14','#8a4a22','#c9a24a','#77736c','#1d1a18'][(i*3)%5];d.rectangle([8,8,88,86],fill=['#7fa0a8','#b9a878','#a87a6a'][i%3]);d.polygon([(20,86),(34,70),(62,70),(76,86)],fill=['#5a3a4a','#3f5a6a','#7a6a3a'][i%3]);k=[(20,12,76,66),(14,18,82,72),(24,6,72,56),(16,14,80,88),(30,4,66,60)][i%5];d.ellipse(k,fill=h);d.ellipse([33,30,63,72],fill=sk)
        d.ellipse([41,46,44,50],fill='#1d1a18');d.ellipse([52,46,55,50],fill='#1d1a18');d.arc([42,52,54,62],[20,200][i%2],[160,340][i%2],fill='#5a2a1c',width=2)
        if i%3==0:
            for x in range(26,70,6):d.line([(48,34),(x,6+abs(x-48)//3)],fill=h,width=4)
        p.add(f'head_{i}',im)
    p.save()
def paper_(w,h,s):from ink import paper;return paper(w,h,'#ece8dc',s,3)
def build():
    signs();b=building('toa-9689');hd=269.19;a=math.radians(hd);f=(math.sin(a),math.cos(a));rt=(math.cos(a),-math.sin(a));u0,dep=-12.35,.745;o,_=frame(b,(18.67+rt[0]*u0+f[0]*dep,-.605+rt[1]*u0+f[1]*dep),hd)
    r=Room('barber','A Little Off','toa-9689',o,hd,[(-1.6,.25),(4.2,.25),(4.2,5.4),(-1.6,5.4)],3.1,floor=0,seed=61,kind='barber',sign='A Little Off (invented)',sound='small room, scissors, a radio, low talk',hours=[[9,18]],wear=1.5,
        access=dict(way='fade',why='The outer model has a painted-on door here and no opening.',measured='the door is measured on the model of this repository; the game has a hand-made roof here, so compare on the build machine'),sun=100)
    r.info['door']=dict(width=1.0,height=2.1,wall=.25);F=r.wall(0,.25);L=r.wall(-1.6,3);B=r.wall(1,5.4);R=r.wall(4.2,3)
    r.door(F,F.u(0),1.0,2.1,'glass',.25,WOOD,GREEN,1,floor='#77716a')
    r.shell(('plaster',CREAM),('tile','#d9d0ba','#33433e'),('tin','#dfd3b4'),(WOOD,.16),('paint',GREEN,1.05,WOOD),('#dfd3b4',.09),cell=.35)
    for w in r.walls:
        for g0,g1 in gaps(0,w.L,[(h[0]-.12,h[1]+.12) for h in w.holes if h[2]<1]):
            q=Mesh();n=int((g1-g0)/.15);[q.quad(g0+(g1-g0)*i/(n+1)-.004,g0+(g1-g0)*i/(n+1)+.004,.17,1.01,-.0045,'paint',shade(GREEN,.55)) for i in range(1,n+1)];w.add(q)
    # ---- three chairs before three mirrors on the right wall
    for i,y in enumerate((1.3,2.72,4.14)):
        r.put('barber_chair',2.55,y,-90+(0,14,-6)[i],leather=(OX,OX,'#3f4f3a')[i]);r.hang('mirror',R,R.u(y),1.16,w=.92,h=1.15,frame=WOOD);r.put('bottles',4.03,y-.2,-90,.94,n=6,w=.62,seed=1+i%2);r.put('comb_jar',3.93,y+.27,0,.94);r.put('towels',3.98,y+.68,-90,.94,n=4)
        r.decal('dirt',2.5,y-.1,1.2,z=.0046);r.decal('crumbs',2.2,y+.3,.8,color='#6a4a2a',z=.0062)
    for y in(.6,2.01,3.43,4.85):r.hang('sconce',R,R.u(y),1.78)
    r.put('counter',3.93,2.72,-90,L=4.3,d=.5,h=.94,body=WOOD,top='#8a5a34');r.put('radio',3.98,4.52,-80,.94,color='#c9a24a');r.hang('paper',R,R.u(5.12),1.5,name='walt',sheet='sign',w=.32,tilt=-3);r.story('The third chair is kept for Walt, who has had no hair since 1989 and comes for the talk.',2.6,4.14,1.0)
    # ---- those who wait
    r.hang('bench',L,L.u(2.0),0,.26,L=1.8,wood=WOOD,back=True,cushion=OX);r.put('plain_chair',-1.28,3.35,84,wood='#7a5230');r.put('armchair',-1.05,4.75,58,cloth='#6a5a34');r.put('round_table',-.75,3.85,0,r=.27,h=.5,top=WOOD);r.put('flat_paper',-.82,3.82,60,.5,name='mag_0',w=.18);r.put('flat_paper',-.7,3.92,-20,.504,name='mag_2',w=.18);r.put('cup',-.66,3.74,0,.5,color='#a8442c');r.put('chess',.15,4.98,8)
    for i in range(10):r.hang('paper',L,L.u(1.2+(i%5)*.4)+r.rng.uniform(-.02,.02),1.88-.36*(i//5),name=f'head_{i}',sheet='sign',w=.25,tilt=r.rng.uniform(-5,5))
    r.hang('picture',L,L.u(2.0),2.14,name='board',sheet='sign',w=1.0,f=.015,frame=WOOD);r.story('Ten small portraits of haircuts before. The afters are lost, says the board.',-1.5,2.0,1.7);r.story('A chess game waits by the back wall; the players only come on haircut days.',.15,4.98,.8)
    r.put('coat_rack',-1.2,.68,40);r.hang('pole',F,F.u(.95),1.35);r.hang('picture',F,F.u(2.35),1.45,name='name',sheet='sign',w=1.7,f=.03,frame=WOOD);r.put('plant',3.3,.62,0,h=.95,seed=7,pot='#a8573a')
    # ---- back wall: basin, towels, prices, a shelf of bowls
    r.put('sink',2.85,5.1,0,w=.8,d=.52);r.hang('mirror',B,B.u(2.85),1.3,w=.6,h=.7,frame=WOOD);r.hang('wall_shelf',B,B.u(1.35),1.3,w=1.4,d=.26,wood=WOOD);r.hang('wall_shelf',B,B.u(1.35),1.72,w=1.4,d=.26,wood=WOOD)
    for i,x in enumerate((.9,1.3,1.75)):r.put('towels',x,5.26,0,1.3,n=(6,4,7)[i],seed=1+i%2)
    r.put('bottles',1.1,5.27,0,1.72,n=6,w=.62,seed=1);r.put('bottles',1.72,5.27,0,1.72,n=6,w=.5,seed=2);r.hang('menu_board',B,B.u(-.55),1.5,name='prices',w=1.1,frame=WOOD);r.hang('clock',B,B.u(3.75),2.35,r=.16,t=(5,26));r.put('stool',1.45,4.95,0,wood=WOOD);r.put('bin_',2.12,5.12,0,color='#2f4f48')
    r.m.box(3.72,3.96,3.3,3.58,.94,.99,'grain','#a8442c','d',.01);r.m.box(3.74,3.94,3.53,3.59,.99,1.2,'grain','#a8442c','',.01)
    r.put('mat',0,.85,0,w=1.1,d=.8,color='#3a3a34');r.m.tube((.95,5.25,.05),(.8,5.36,1.35),.012,.012,6,'grain','#a87a48');r.m.box(.83,1.07,5.1,5.22,.02,.1,'grain','#8a6238')
    for x,y in((2.0,3.4),(1.9,2.0)):r.decal('crumbs',x,y,.7,color='#4a3020',z=.0062)
    r.shadows()
    # ---- light
    for y in(1.3,2.72,4.14):r.light(3.85,y,1.95,2500,520,.3,5,y==2.72,of='two sconces beside a mirror')
    for y in(1.7,4.0):r.put('pendant',.5,y,0,3.1,drop=.85,shade_=GREEN,r=.2);r.light(.5,y,2.18,2700,760,.06,6,y==1.7,of='pendant')
    r.light(1.9,4.95,2.4,2700,380,.1,4,of='lamp over the basin');r.put('pendant',1.9,4.95,0,3.1,drop=.6,shade_=GREEN)
    r.info['spawn']=dict(x=0,y=1.1,yaw=180);r.spot('stand',1.72,2.0,-60,'staff',does='cut hair');r.spot('stand',1.72,3.42,-60,'staff',does='cut hair')
    r.act('sit',1.6,2.72,-90,'a haircut: hair, beard, hats',service='looks',goods=[['a little off',12],['a lot off',12],['beard, shaped',8]]);r.act('read',-.25,4.5,160,'the prices');r.act('look',-.3,2.0,90,'the wall of befores');r.act('talk',1.6,4.14,-90,'Walt, if he is in');r.act('look',1.0,4.55,180,'the towel shelf, and the clock above it')
    r.view('door',(-.35,.85,1.64),(2.4,4.8,1.2),84);r.view('chairs',(.2,4.6,1.6),(3.7,1.6,1.2),76);r.view('wait',(3.0,.75,1.62),(-1.2,3.0,1.2),76);r.view('back',(.5,1.0,1.62),(1.4,5.4,1.35),76);return r
if __name__=='__main__':build().save()
