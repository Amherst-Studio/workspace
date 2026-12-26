"""9  W.E.B. Du Bois Library, toa-15029: a study floor high in the tower, reached by lift. The name is real; the floor is invented. Street doors, windows and their heights are measured on the outer model."""
import sys,os,math;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));from lib import *;sys.path.insert(0,H+'/tex')
from ink import Pack,note,plaque
OAK,STEEL,CREAM='#a87a48','#8f9290','#ddd6c4'
def signs():
    p=Pack('sign_tower',1024,512,back='#3a3a38');p.add('name',plaque(620,80,'#2f3a40',[('W.E.B. DU BOIS LIBRARY','serif',42,'#ecdcb0')]));p.add('floor',plaque(120,72,'#15130f',[('20','black',54,'#ff9a4a')],seed=2))
    p.add('quiet',plaque(330,110,'#2f3a40',[('QUIET FLOOR','serif',38,'#f0ece0'),('thinking may be audible','serifi',22,'#ecdcb0')],seed=3));p.add('house',note(230,110,'#f2e08a',['MY HOUSE.','LIGHT IS ON.','WHO IS IN IT?'],15,'#7a1f1c',4));p.add('live',note(230,150,'#f2e9c8',['CARREL 12:','OCCUPIED.','SINCE OCTOBER.','MAIL BELOW.'],14,'#24425a',5))
    p.add('thesis',note(360,170,'#eef0ec',['THESIS: 97 PERCENT','(97 SINCE MAY)','TO DO: THE END'],20,'#23467a',6));p.add('chain',note(230,90,'#e8e4da',['CHAPTER 3,','BUT CHEERFUL.'],15,'#7a1f1c',7))
    for i,t in enumerate(('Rivers','Rope and Knots','Small Machines','The Moon','Owls','Everything Else')):p.add(f'sec_{i}',plaque(200,46,'#e6dcc0',[(t,'serif',25,'#2f3a40')],seed=10+i))
    p.save()
def build():
    signs();b=building('toa-15029');hd=73.6;a=math.radians(hd);f=np.array([math.sin(a),math.cos(a)]);rt=np.array([math.cos(a),-math.sin(a)]);P0=np.array([-20.66,9.92]);P1=np.array([-13.5,-14.4]);v=-.795;d=np.array([math.cos(math.radians(106.4)),math.sin(math.radians(106.4))]);n=-f;pt=n*17.0+d*v;o,_=frame(b,tuple(pt),hd)
    def out(ang,dist,u,h,name):A=math.radians(ang);q=np.array([-math.sin(A),math.cos(A)])*dist+np.array([math.cos(A),math.sin(A)])*u;m=frame(b,tuple(q),h)[0];return dict(name=name,x=m[0],y=m[1],heading=h,floor=.16,width=.75)
    r=Room('tower','W.E.B. Du Bois Library, study floor','toa-15029',o,hd,[(-8.3,.9),(5.1,.9),(5.1,9.8),(-8.3,9.8)],2.95,floor=61.5,seed=91,kind='library',sign='W.E.B. Du Bois Library (real name, from the map)',sound='carpet, very quiet, wind on the glass, pages',hours=[[0,24]],wear=1.3,
        access=dict(way='lift',why='The room lies high in the tower: fade at the street door, a ride, and the lift doors open here.',measured='street doors, window places and window heights are measured on the model of this repository; the game has a hand-made original here, so compare on the build machine'),sun=235)
    r.info['entry']=[out(16.4,18.5,-2.0,163.6,'north'),out(106.4,-15.7,1.53,253.6,'east')];X=(-6.7,-3.35,0,3.35);r.info['outer_windows']=[dict(x=x,width=1.1,z0=.75,z1=2.65,glass=.5) for x in X]
    r.info['door']=dict(width=1.1,height=2.1,wall=0,at=[2.35,9.8,-1]);F=r.wall(0,.9);B=r.wall(-2,9.8);L=r.wall(-8.3,5);R=r.wall(5.1,5)
    for x in X:r.window(F,F.u(x),1.12,.78,2.62,.38,(1,0),'#7a7a70',case=0,stool=.12)
    r.shell(('plaster',CREAM),('weave','#5d625a','#565b55'),('plaster','#e6e0d0'),('#3a3a38',.12),None,None,cell=.6)
    # ---- the lifts
    for x in(2.35,4.05):r.hang('lift_door',B,B.u(x),0,name='floor')
    r.hang('picture',B,B.u(-.35),2.35,name='name',sheet='sign',w=2.2,f=.02,frame='#2f3a40');r.hang('picture',B,B.u(.95),1.62,name='quiet',sheet='sign',w=.72,f=.015,frame='#2f3a40');r.hang('clock',B,B.u(3.2),2.52,r=.15,t=(1,53))
    # ---- the stacks
    V=[dict(seed=11),dict(seed=12,full=(1,1,.8,1,1,.9))];k=0
    for x in(-6.55,-4.35):
        for i in range(4):
            for s in(-1,1):r.put('bookcase',x+s*.15,4.75+i*1.02,90*s,h=2.15,wood='#6a5a44',step=2.2,**V[k%2]);k+=1
    for i in range(4):r.put('bookcase',-8.14,4.75+i*1.02,90,h=2.15,wood='#6a5a44',step=2.2,**V[i%2])
    for i in range(3):r.put('bookcase',-2.2+.0+i*1.02,9.64,0,h=2.15,wood='#6a5a44',step=2.2,**V[i%2])
    for i,x in enumerate((-6.55,-4.35)):q=Mesh();q.box(-.31,.31,-.012,0,0,2.17,'grain','#6a5a44','b');r.m.add(q,(x,4.232,0),0);r.put('picture',x,4.218,0,1.62,name=f'sec_{i*2}',sheet='sign',w=.46,f=.01,frame='#3a3a38')
    r.put('stool',-5.45,7.0,20);r.put('cart',-3.35,7.4,90);r.put('paper_chain',-5.45,4.45,0,2.62,L=2.2,n=30,sag=.22);r.put('paper_chain',-3.0,4.45,0,2.62,L=2.6,n=34,sag=.3);
    r.put('paper',-4.35,4.215,0,1.38,name='chain',sheet='sign',w=.26,tilt=-3);r.story('Somebody has turned Chapter 3 into a paper chain between the shelves: more cheerful that way.',-4.35,4.45,2.5)
    # ---- carrels between the windows
    for j,x in enumerate((-5.02,-1.67,1.67)):
        for s in(-1,1):r.put('carrel',x+s*.482,1.29,180,wood=OAK);(j,s)!=(1,1) and r.put('plain_chair',x+s*.482+r.rng.uniform(-.04,.04),1.95+(.2 if (j+s)%2 else 0),r.rng.uniform(-12,12),wood='#8a5a34')
    z=.742;r.put('laptop',-1.67-.482,1.33,0,z) ;r.put('cup',-1.9,1.42,20,z);r.put('book_stack',-1.2,1.18,10,z,n=5,seed=3);r.put('open_book',1.2,1.42,0,z);r.put('book_stack',2.35,1.2,70,z,n=6,seed=5);r.put('cup',2.0,1.45,80,z,color='#3f6f73')
    # carrel 12: somebody lives there
    r.put('laptop',-5.5,1.33,4,z);r.put('mug_row',-5.5,1.12,0,1.122,n=5);r.put('jar',-4.75,1.15,0,1.122,h=.13,r=.05,fill='#d9a03a');r.put('plant',-4.42,1.12,0,1.122,.22,h=1.0,seed=4,solid=False);r.put('book_stack',-4.75,1.2,30,z,n=7,seed=6);r.put('open_book',-4.5,1.42,-10,z);r.put('cup_tower',-5.2,1.15,0,1.122,n=5)
    r.put('sleeping_bag',-7.45,2.35,2);r.put('crate',-6.72,1.25,0);r.put('table_lamp',-6.72,1.25,170,.262);r.put('mat',-5.02,2.65,0,w=1.2,d=.6,color='#6a4a3a');r.put('paper',-4.045,1.6,90,1.0,name='live',sheet='sign',w=.24);r.hang('paper',L,L.u(2.6),1.75,name='poster_kazoo',w=.42);r.hang('paper',L,L.u(3.2),1.6,name='poster_owls',w=.36,tilt=-3);r.hang('picture',L,L.u(1.75),1.5,name='light_4',w=.4,f=.02)
    r.story('Carrel 12 is lived in: a sleeping bag, a lamp, a plant, five cups and a door mat.',-5.4,1.6,1.0)
    # ---- by the windows
    r.hang('paper',F,F.u(.26),1.55,-.355,name='house',sheet='sign',w=.3,tilt=-4);r.story('A note on the glass points at one of the lights in the valley: my house. The light is on. Who is in it?',.26,.6,1.55);r.put('armchair',3.75,1.95,148,cloth='#8a4a2a');r.put('round_table',4.7,1.5,0,r=.24,h=.5,top='#6b3f22');r.put('cup',4.68,1.45,0,.5);r.put('plant',4.7,2.75,0,h=1.2,seed=8,pot='#8a6a34')
    r.put('rug',-1.85,5.15,0,w=2.3,d=1.7,color='#7a3a2a');r.put('armchair',-2.45,5.75,18,cloth='#4c6152');r.put('armchair',-1.25,5.75,-16,cloth='#7a5a34');r.put('round_table',-1.85,4.95,0,r=.3,h=.46,top='#6b3f22');r.put('book_stack',-1.95,5.02,30,.46,n=4,seed=12);r.put('cup',-1.7,4.88,0,.46,color='#a8442c')
    # ---- the long table
    r.put('reading_table',1.35,5.3,0,L=2.5,wood=OAK)
    for i in range(3):
        for s in(-1,1):
            if (i,s)!=(1,-1):r.put('oak_chair',.48+i*.87,5.3+s*(.8+(.12 if i==2 else 0)),(0 if s>0 else 180)+r.rng.uniform(-9,9),wood='#7a5230')
    r.put('open_book',.55,5.02,180,.766);r.put('laptop',2.2,5.58,0,.766);r.put('book_stack',1.0,5.6,15,.766,n=6,seed=7);r.put('book_stack',2.35,5.0,60,.766,n=4,seed=9);r.put('flat_paper',1.4,5.05,170,.766,name='mag_1',w=.18);r.put('cup',1.72,5.0,30,.766,saucer=False)
    r.hang('picture',R,R.u(6.0),1.35,name='thesis',sheet='sign',w=1.7,f=.03,frame='#8f9290');r.story('On the board: thesis 97 percent, and it has been 97 since May. Still to do: the end.',5.0,6.0,1.7)
    r.hang('picture',R,R.u(3.9),1.4,name='hill_2',w=1.1,f=.04,frame='#6a5a44');r.hang('picture',R,R.u(7.9),1.45,name='map',w=.95,f=.03,frame='#6a5a44');r.put('bin_',4.8,8.9,0,color='#4a4a48');r.put('coat_rack',4.7,4.75,60);
    for q,x,y,w in(('scuff',1.35,4.2,1.2),('stain',-.4,7.9,.35),('stain',-3.4,3.3,.25)):r.decal(q,x,y,w,w*(1.4 if q=='path' else 1),z=.004+.0015*(q!='path'))
    r.shadows()
    # ---- light
    for i,(x,y) in enumerate(((-5.45,6.6),(-1.5,7.3),(2.4,7.6),(-1.6,3.1))):r.put('tube_light',x,y,90 if i!=0 else 0,2.95,L=1.5,color='#ffeccc');r.light(x,y,2.78,3100,(1150,1150,1150,800)[i],.4,7,i in(1,),of='tube light')
    r.light(1.35,5.3,1.5,2600,700,.35,5,True,of='the lamps of the long table');r.light(-5.02,1.75,1.3,2600,330,.25,3.5,of='carrel lamps');r.light(1.67,1.75,1.3,2600,330,.25,3.5,of='carrel lamps');r.light(-6.72,1.45,.75,2400,230,.07,3.5,of='lamp on the crate')
    r.info['spawn']=dict(x=2.35,y=8.9,yaw=0);r.spot('stand',-5.45,5.6,-90,does='browse');r.spot('stand',-3.35,5.3,90,does='browse');r.spot('stand',-7.3,6.6,90,does='browse');r.spot('stand',0,1.75,0,does='look out')
    r.act('look',0,1.7,0,'the valley, all the way to the hills');r.act('read',4.2,6.35,-90,'the board with the thesis');r.act('sit',-1.15,2.05,0,'an hour of quiet study; time passes');r.act('talk',-5.02,2.6,0,'whoever lives in carrel 12');r.act('ride',2.35,9.2,180,'the lift down to the street');r.act('take',-3.3,6.4,90,'a book on knots',item='book')
    r.view('lift',(2.9,9.0,1.64),(-1.6,2.2,1.1),82);r.view('window',(.75,3.1,1.6),(-.55,.4,1.35),66);r.view('carrel',(-2.6,3.9,1.6),(-6.6,1.2,.8),74);r.view('stacks',(3.9,3.4,1.62),(-4.6,6.6,1.2),74);return r
if __name__=='__main__':build().save()
