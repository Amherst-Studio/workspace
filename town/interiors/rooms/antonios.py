"""2  Antonio's Pizza, North Pleasant Street, toa-9591. The name is on the map; the room is invented. Fade placement for the south entrance of the #417 candidate only."""
import sys,os,math,random;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));from lib import *;sys.path.insert(0,H+'/tex')
from ink import Pack,paper,hand,text;from PIL import ImageDraw
RED,CREAM,TILE='#8a2a20','#e6d3a4','#e9e4d6'
def doodle(d,k,c):
    L=lambda *p,w=5:d.line([(65+x,65+y) for x,y in p],fill=c,width=w,joint='curve');E=lambda x,y,r,f=None:d.ellipse([65+x-r,65+y-r,65+x+r,65+y+r],outline=c,fill=f,width=4)
    if k==0:E(0,0,34);E(-12,-8,3,c);E(12,-8,3,c);d.arc([45,55,85,92],20,160,fill=c,width=4)
    elif k==1:L((-26,-24),(26,-24),(0,34),(-26,-24));E(-6,-8,5,c);E(9,-10,4,c);E(1,8,4,c)
    elif k==2:E(0,8,22);L((-20,-4),(-20,-30),(-6,-13));L((20,-4),(20,-30),(6,-13));E(-8,4,2,c);E(8,4,2,c);L((-34,10),(-14,13),w=2);L((34,10),(14,13),w=2)
    elif k==3:E(0,0,15);[L((22*math.cos(a),22*math.sin(a)),(36*math.cos(a),36*math.sin(a))) for a in [i*.785 for i in range(8)]]
    elif k==4:L((-25,30),(-25,-4),(0,-28),(25,-4),(25,30),(-25,30));L((-6,30),(-6,10),(7,10),(7,30))
    elif k==5:E(-6,12,18);L((8,4),(16,-24),(26,-28),(36,-22));L((-10,30),(-10,42));L((0,30),(0,42))
    elif k==6:L(*[(32*(1 if i%2==0 else .42)*math.sin(i*.628),-32*(1 if i%2==0 else .42)*math.cos(i*.628)) for i in range(11)])
    elif k==7:L(*[((i*.7)*math.cos(i*.4),(i*.7)*math.sin(i*.4)) for i in range(50)],w=4)
    elif k==8:hand(d,65,46,'I ATE 6',19,c,3,1,'c');hand(d,65,74,'REGRETS: 0',13,c,2,1,'c')
    elif k==9:hand(d,65,50,'MARRY ME',17,c,3,1,'c');hand(d,65,76,'(PIZZA)',14,c,2,1,'c')
    elif k==10:L((-5,34),(-5,-10),(-24,0));L((-5,-10),(14,2));E(-5,-22,11);L((-5,34),(-18,44));L((-5,34),(8,44))
    else:E(0,4,26);E(0,4,10);L((26,4),(26,-34))
def signs():
    p=Pack('sign_antonios',1024,512,back='#23211f');C=['#24425a','#a83a2c','#2f5a3a','#33302a','#6a3a7a','#b5672f']
    for i in range(12):im,d=p.new(f'plate_{i:02d}',130,130,'#efeadc');d.ellipse([3,3,127,127],outline='#cfc8b4',width=3);d.ellipse([15,15,115,115],outline='#ddd6c4',width=2);doodle(d,i,C[(i*5)%6])
    im=paper(560,250,'#7d1f18',1,5);d=ImageDraw.Draw(im);text(d,280,36,'PIZZA BY THE SLICE','serif',40,'#f7e9c4')
    for i,(a,b) in enumerate((('Cheese','3.00'),('Pepperoni','3.50'),('Mushroom & regret','3.50'),('Potato. Trust us.','4.00'),('Yesterday, half price','1.50'))):text(d,30,82+i*33,a,'book',25,'#f7e9c4','lm');text(d,530,82+i*33,b,'serif',25,'#f0c46a','rm')
    p.add('menu',im)
    im=paper(210,210,'#cbb48a',2,5);d=ImageDraw.Draw(im);d.ellipse([20,30,190,200],outline='#8a2a20',width=6);text(d,105,98,"HOT",'black',50,'#8a2a20');text(d,105,142,'probably','serifi',26,'#8a2a20');p.add('box',im)
    im=paper(150,70,'#f2e9c8',3,4);d=ImageDraw.Draw(im);hand(d,75,12,'RESERVED',17,'#a83a2c',None,1,'c');hand(d,75,42,'DO NOT ASK',12,'#24425a',2,1,'c');p.add('reserved',im)
    im=paper(210,120,'#f2e08a',4,5);d=ImageDraw.Draw(im);[hand(d,105,12+i*27,t,15 if i else 17,'#23262e',2,i,'c') for i,t in enumerate(('BULB: TOMORROW','- AUG 3','STILL TOMORROW','- NOV 11'))];p.add('bulb',im)
    im=paper(240,90,'#e8e4da',5,4);d=ImageDraw.Draw(im);hand(d,120,16,'DRAW ON YOUR PLATE.',16,'#24425a',None,1,'c');hand(d,120,50,'WE KEEP THE GOOD ONES.',13,'#a83a2c',2,1,'c');p.add('draw',im)
    im=paper(220,64,'#efeadc',6,4);d=ImageDraw.Draw(im);hand(d,110,10,'STAFF AND FLOUR',16,'#33302a',None,1,'c');hand(d,110,38,'ONLY',16,'#33302a',None,1,'c');p.add('staff',im);p.save()
def build():
    signs();b=building('toa-9591')
    a,c=np.array(b['ring'])[[3,0]]
    along=(c-a)/np.linalg.norm(c-a)
    heading=round(math.degrees(math.atan2(-along[1],along[0])),6)
    o,_=frame(b,c-.905*along,heading)
    # Return the south wall around the neighbouring fire escape and pipe.
    plan=[(-3.17,1.27),(-.49,1.27),(-.49,.75),(.65,.75),(.65,6.6),(.30,6.6),(.30,8.3),(.04,8.3),(.04,8.91),(.65,8.91),(.65,13.4),(-3.17,13.4)]
    r=Room('antonios',"Antonio's Pizza",'toa-9591',o,heading,plan,3.35,floor=.02,seed=22,kind='pizza counter',sign="Antonio's Pizza (real name, from the map)",sound='small room, hard walls, oven fan',hours=[[11,24],[0,2]],
        access=dict(way='disabled', proposed_way='fade', enabled=False,
                    why='Keep closed until the south entrance, seated floor, collision and return point agree in game.'),sun=235)
    r.info['door']=dict(width=.85,height=2.2,wall=.75);E=r.wall(0,.75);W=r.wall(-1.82,1.27);N=r.wall(.65,5);S=r.wall(-3.17,5);fr='#3a2a24'
    r.door(E,E.u(0),.85,2.45,'glass',.13,fr,fr,1,case=.04,floor='#77716a',transom=.25);r.window(W,W.u(-1.82),2.3,.36,2.45,.07,(0,0),fr,stool=.05)
    r.shell(('plaster',CREAM),('tile','#d9d2bf','#4a2620'),('tin','#cfc4a6'),(RED,.14),('tile',TILE,1.5,RED),None,cell=.32,floor_uv=1)
    for w in(N,S,E,W):                                                                            # a red line in the tiles
        for a,b_ in gaps(0,w.L,[(h[0]-.1,h[1]+.1) for h in w.holes if h[2]<1.3]):q=Mesh();q.quad(a,b_,1.2,1.35,-.0045,'tile',RED);w.add(q)
    p=r.partition(-3.17,9.6,.65,9.6,.12,('plaster',CREAM),('paint','#dcdccb'),(RED,.14),('tile',TILE,1.5,RED));
    x=lambda X:p.u(-X,9.6);p.holes.append(tuple(sorted((x(1.35),x(2.85))))+(1.1,1.95));h=p.holes[-1];q=Mesh();q.box(h[0]-.05,h[1]+.05,-.12,.16,1.06,1.1,'metal','#b9bcbc','',.004);[q.box(a,a+.05,-.02,.14,1.1,1.95,'paint',fr,'du') for a in(h[0]-.05,h[1])];q.box(h[0]-.05,h[1]+.05,-.02,.14,1.95,2.02,'paint',fr);p.add(q)
    r.door(p,x(.1),.85,2.05,'open',.12,fr,floor='#77716a');r.shell2(p)
    # ---- counter on the left, oven at its end
    cx=1.72;r.put('counter',-cx,3.25,90,L=3.5,d=.66,h=.92,body=RED,top='#c9c3b4',stone=True,kick='#22201e');r.put('pie_case',-cx,2.95,90,.92,w=2.7,d=.58);r.put('till',-cx,4.62,90,.92);r.put('jar',-(cx - 0.18),4.88,0,.92,h=.18,r=.06,fill='#b98a3a',level=.2,lid='#c9cccc')
    r.put('counter',-2.93,2.7,90,L=2.3,d=.44,h=.9,body='#c9c4b0',top='#b9bcbc',stone=True);r.put('deck_oven',-2.4,6.45,0,scale=.98);r.put('cooler',-2.83,8.05,90,seed=3)
    for i,(y,n) in enumerate(((1.85,16),(2.32,11),(2.78,19))):r.put('pizza_boxes',-2.94,y,90,.9,n=n)
    r.put('can',-2.9,3.25,0,.9,label='label_08',r=.075,h=.17);r.put('can',-2.92,3.43,0,.9,label='label_08',r=.075,h=.17);r.put('can',-2.91,3.34,0,1.072,label='label_08',r=.075,h=.17);r.put('jar',-2.9,3.66,0,.9,h=.22,fill='#3f5a2a')
    r.hang('menu_board',S,S.u(2.55),2.0,name='menu',w=2.1,frame=fr);r.hang('peel',S,S.u(4.3),1.0);r.hang('peel',S,S.u(4.72),.85,L=1.7);r.hang('slip_rail',S,S.u(3.55),1.78,w=.8)
    # ---- guests on the right
    r.hang('wall_shelf',N,N.u(3.1),1.08,w=2.6,d=.3,wood='#7a5230',t=.04);r.block(.35,.65,1.8,4.4,1.0,1.08,'ledge')
    for y in(2.15,2.95,3.75):r.put('stool',0.02,y,-(90 + r.rng.uniform(-9, 9)),wood='#6b4526')
    for y,k in((2.4,0),(3.5,1)):r.put('napkins',0.5,y,-90,1.08);r.put('shaker',0.46,y+.16,0,1.08);r.put('shaker',0.5,y+.25,0,1.08,fill='#d8c890')
    r.put('pizza',0.48,3.0,0,1.082,r=.12,seed=4,gone=3)
    for y0,bx in ((4.93,.03),(6.89,-.56)):
        r.put('booth',bx,y0-.0,-180,w=1.15,vinyl=RED);r.put('booth',bx,y0+1.36,0,w=1.15,vinyl=RED);r.put('table',bx,y0+.68,0,w=1.12,d=.62,top='#c9b98f',leg='#3a2a24')
        r.put('napkins',bx+.435,y0+.68,-90,.75);r.put('shaker',bx+.435,y0+.55,0,.75);r.put('shaker',bx+.435,y0+.8,0,.75,fill='#d8c890')
    r.put('pizza',-.10,5.59,0,.752,r=.19,seed=2,gone=2);r.put('cup',-.34,5.78,-20,.75,color='#a8442c',saucer=False);r.put('flat_paper',-.68,7.57,-80,.75,name='news',w=.26)
    # the ladder, where a table should be
    r.put('ladder',-2.38,9.02,90);r.put('plant',-2.38,9.02,0,2.03,h=.5,seed=6,scale=.6,n=14,hang=True);r.put('pendant',-2.38,9.02,0,3.35,drop=.62,shade_=RED,bulb='#4a4640');r.hang('paper',p,x(.98),1.72,name='bulb',sheet='sign',w=.27,tilt=-4)
    r.story('A step ladder stands under a dead bulb where a table should be. The note says tomorrow, twice, since August. A plant has moved in.',-2.38,9.02,2.1)
    r.hang('plates',S,S.u(6.9),2.75,n=36,cols=12,step=.255);r.hang('paper',N,N.u(5.15),2.05,name='draw',sheet='sign',w=.42,tilt=2);r.story('Paper plates drawn on by customers, 36 of them; one is a proposal, to a pizza.',-3.1,6.9,2.5)
    r.story("One slice in the case carries a flag: reserved, do not ask. Behind the counter nobody will say for whom.",-1.7,1.85,1.0)
    r.put('neon',-1.82,1.34,0,2.2,text='SLICES',h=.3,solid=False);r.hang('paper',S,S.u(5.35),1.95,name='poster_owls',w=.3,tilt=2);r.hang('paper',p,x(.98),2.0,name='poster_kazoo',w=.26,tilt=-2)
    r.hang('clock',S,S.u(1.49),2.5,r=.16,t=(12, 47));r.hang('paper',p,x(2.1),2.24,name='staff',sheet='sign',w=.42);r.put('bin_',-.90,1.61,0,color='#4a4a48',h=.75)
    r.put('mat',0,1.18,0,w=1.0,d=.7,color='#33302c')
    # ---- back room
    r.put('mixer',-2.65,12.75,0) ;r.put('dough_rack',-2.75,11.3,90);r.put('table',-0.9,12.95,0,w=1.8,d=.72,h=.9,top='#d9c9a4',leg='#8a8d8d');r.put('sink',0.36,11.7,-90,w=.8,d=.52)
    for i,(X,Y) in enumerate(((1.95,10.05),(2.45,10.02),(2.95,10.05))):r.put('sack',-X,Y,-(170 + i * 9),0)
    r.put('sack',-2.2,10.03,-176,.665);r.put('can',-0.4,12.9,0,.9,label='label_08',r=.075,h=.17);r.put('can',-0.58,12.98,0,.9,label='label_13',r=.06,h=.2);r.put('pizza',-1.1,12.9,0,.902,r=.2,seed=5)
    # ---- wear
    for n,X,Y,w in(('path',.5,2.08,1.),('path',.65,3.2,1.4),('path',.75,5,1.4),('scuff',.4,2.3,1.1),('stain',.9,4.4,.3),('grime',2.33,4,.5),('scuff',.9,7.2,1.0),('stain',1.1,7.6,.4)):r.decal(n,-X,Y,w,w*(1.5 if n=='path' else 1),z=.004+.0015*(n!='path'))
    r.smear(N,N.u(4.9),.14,1.0,.35);r.smear(p,x(.9),.14,.7,.35);r.smear(S,S.u(7.35),.14,.7,.35);r.shadows(.03)
    # ---- light
    for i,(X,Y) in enumerate(((1.55,2.1),(1.55,3.7),(-.05,3.0),(-.03,5.61),(.56,7.57))):r.put('pendant',-X,Y,0,3.35,drop=[1.25,1.25,1.2,1.5,1.5][i],shade_='#d8cba4' if i<3 else RED);r.light(-X,Y,[2.04,2.04,2.09,1.79,1.79][i],2700,[700,700,420,460,460][i],.05,5,i==0 or i==3,of='pendant')
    r.light(-2.35,5.75,1.28,1900,420,.25,3.5,of='oven mouth',color=[1,.52,.2]);r.light(-1.82,1.42,2.35,1900,170,.3,3,of='neon',color=[1,.42,.3]);r.put('tube_light',-1.3,11.6,0,3.35);r.light(-1.3,11.6,3.2,4000,1100,.3,6,of='tube light')
    r.info['spawn']=dict(x=0,y=1.16,yaw=180);r.spot('stand',-2.37,4.4,-90,'staff',does='till');r.spot('stand',-2.4,5.35,-180,'staff',does='oven');r.spot('stand',-0.95,12.2,-180,'staff',does='dough');r.spot('stand',-1.02,4.65,90,does='order');r.spot('stand',-0.9,3.6,60,does='queue');r.spot('stand',-0.85,2.6,60,does='queue')
    r.act('buy',-1.02,4.4,90,'a slice, a whole pie, a drink',goods=[['cheese slice',3],['pepperoni slice',3.5],['potato slice',4],['yesterday',1.5],['soda',2]]);r.act('read',-1.39,6.8,90,'the wall of plates');r.act('draw',-0.8,5.0,-90,'a plate of your own',item='paper plate');r.act('read',-.9,8.97,-180,'the note on the bulb');r.act('look',-.94,2.18,90,'the reserved slice');r.act('take',-2.12,7.8,90,'a drink from the cooler',item='soda')
    r.view('door',(0,1.12,1.64),(-1.15,6.4,1.3),76);r.view('counter',(-0.1,5.05,1.6),(-2.2,1.6,1.3),72);r.view('booths',(-1.05,4.55,1.62),(0.1,8.6,1.45),74);r.view('ladder',(-0.95,5.75,1.6),(-1.35,9.5,1.45),76);return r
if __name__=='__main__':build().save()
