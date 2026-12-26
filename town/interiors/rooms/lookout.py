"""1  The Lookout, cafe: ground floor of the yellow house toa-10028 at Kendrick Park. Openings are measured on the outer model."""
import sys,os,math;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));from lib import *;sys.path.insert(0,H+'/tex')
from ink import Pack,paper,hand,text,hills;from PIL import ImageDraw
CR,TEAL,WOOD='#e3d9c0','#3d6460','#5d3a22'
def signs():
    p=Pack('sign_lookout',1024,512,back='#23211f');im=paper(560,380,'#23262a',1,7);d=ImageDraw.Draw(im);ch='#efe9da';hand(d,280,14,'THE LOOKOUT',34,'#f0c46a',None,1,'c')
    for i,(a,b) in enumerate((('COFFEE','2.50'),('COFFEE, LARGE','3.25'),('MILK WITH COFFEE IN IT','4.00'),('CIDER, HOT','3.50'),('TEA, STRONG','2.50'),('HOT WATER','ASK AGNES'))):hand(d,24,68+i*32,a,17,ch,None,i);hand(d,536,68+i*32,b,17,'#f0c46a',None,i,'r')
    d.line([(24,266),(536,262)],fill=ch,width=2)
    for i,(a,b) in enumerate((('DOUGHNUT','1.75'),('SOUP, WHILE IT LASTS','6.00'),('PIE: ACROSS THE STREET','HE IS BETTER'))):hand(d,24,280+i*31,a,17,ch,None,i);hand(d,536,280+i*31,b,17 if i<2 else 12,'#f0c46a',None,i,'r')
    p.add('menu',im)
    im=paper(230,310,'#ece4d0',2,5);d=ImageDraw.Draw(im);text(d,115,30,'BARRED','black',40,'#8a2f22');d.ellipse([48,118,172,196],fill='#8a7a64');d.polygon([(60,150),(30,128),(66,170)],fill='#6a5a48');d.line([(156,140),(172,96),(166,70)],fill='#23211f',width=17,joint='curve');d.ellipse([150,54,184,82],fill='#23211f');d.polygon([(182,62),(204,71),(182,76)],fill='#3a3632');d.polygon([(158,74),(172,74),(168,86)],fill='#ece4d0');d.ellipse([168,61,173,66],fill='#ece4d0')
    for x in(96,126):d.line([(x,194),(x,218),(x+12,220)],fill='#3a3632',width=5)
    text(d,115,240,'THIS GOOSE','sans',22,'#23211f');text(d,115,264,'until spring. he knows why.','serifi',16,'#23211f',fit=210);hand(d,115,284,'HE CAME BACK 14 OCT',11,'#24425a',2,1,'c');p.add('goose',im)
    im=paper(300,50,'#d8c49a',3,5);d=ImageDraw.Draw(im);hand(d,150,14,'ONE OF THESE IS YOURS',14,'#4a2f1c',None,1,'c');p.add('gloves',im)
    im=paper(200,64,'#c9a24a',4,8);d=ImageDraw.Draw(im);text(d,100,22,'RESERVED FOR AGNES','serif',19,'#3a2410',fit=184);text(d,100,45,'hot water, no hurry','serifi',15,'#3a2410');p.add('plate',im)
    im=paper(210,120,'#f2e9c8',5,5);d=ImageDraw.Draw(im);[hand(d,105,14+i*25,t,15,'#24425a',2,i,'c') for i,t in enumerate(('HAVE NEVER SEEN','ONE. CORRECTIONS','WELCOME.','- THE PAINTER'))];p.add('painter',im)
    im=paper(210,110,'#f0d6c0',6,5);d=ImageDraw.Draw(im);[hand(d,105,16+i*27,t,15,'#7a1f1c',2,i,'c') for i,t in enumerate(('BACK DOOR STICKS.','LIFT, THEN SWEAR,','THEN PULL.'))];p.add('backdoor',im)
    im=paper(330,86,'#2f4f4c',7,5);d=ImageDraw.Draw(im);text(d,165,32,'THE LOOKOUT','serif',38,'#f0d9a0',fit=300);text(d,165,66,'open 7 to 7, later if it rains','serifi',18,'#f0d9a0');p.add('name',im);p.save()
def build():
    signs();a=math.radians(3.5);b=building('toa-10028');U,V=7.93,.35;door=(U*math.cos(a)-V*math.sin(a),U*math.sin(a)+V*math.cos(a));o,_=frame(b,door,266.5);X=lambda v:v-V;Y=lambda u:U-u
    r=Room('lookout','The Lookout','toa-10028',o,266.5,[(-2.72,.23),(5.85,.23),(5.85,6.2),(3.37,6.2),(3.37,9.75),(-3.17,9.75),(-3.17,4.54),(-2.72,4.54)],2.95,floor=.62,seed=11,kind='cafe',sign='The Lookout (invented)',sound='small room',hours=[[7,19]],
        access=dict(way='fade',why='The outer model has a painted-on glass door here and no opening.',measured='door, windows and floor height are measured on the outer model'),sun=150)
    r.info['door']=dict(width=1.7,height=2.3,wall=.23);E=r.wall(-1,.23);S1=r.wall(-2.72,2);S2=r.wall(-3.17,7);N=r.wall(5.85,3)
    # ---- openings, at the places of the outer model
    fr='#e9e1cd';r.door(E,E.u(0),1.7,2.3,'glass',.23,fr,TEAL,2,floor='#6d5a44',transom=.34);r.window(E,(E.u(-2.60)+E.u(-1.15))/2,1.45,.55,2.35,.11,(1,1),fr);r.window(E,E.u(1.70),.96,.68,2.28,.11,(1,1),fr)
    r.window(S1,S1.u(2.03),2.3,.55,2.35,.11,(2,1),fr,stool=.2)
    r.window(S2,S2.u(5.18),.9,.68,2.28,.11,(1,1),fr);r.door(S2,S2.u(7.15),1.7,2.3,'glass',.23,fr,TEAL,2,floor='#6d5a44',transom=.34);r.window(S2,S2.u(9.08),.9,.68,2.28,.11,(1,1),fr)
    r.window(N,N.u(3.18),.94,.95,2.28,.11,(1,1),fr);r.door(N,N.u(1.52),.95,1.99,'solid',.23,fr,'#6a4a3a',floor='#6d5a44')
    r.shell(('plaster',CR),('boards','#8d6238'),('tin','#ddd4bd'),('#e9e1cd',.17),('paint',TEAL,.96,'#4a7570'),('#ddd4bd',.09))
    p=r.partition(3.25,6.32,3.25,.23,.12,('plaster',CR),('paint','#dfe3d4'),('#e9e1cd',.17),('paint',TEAL,.96,'#4a7570'));r.partition_=p
    p.holes+=[(p.u(4.15),p.u(2.95),1.08,1.92)] if p.u(4.15)<p.u(2.95) else [(p.u(2.95),p.u(4.15),1.08,1.92)];h=p.holes[-1];q=Mesh();a_,b_=h[0],h[1]                      # the hatch
    for z in((1.05,1.08),(1.92,1.99)):q.box(a_-.09,b_+.09,-.16 if z[0]<1.5 else -.03,.15,*z,'grain' if z[0]<1.5 else 'paint',WOOD if z[0]<1.5 else fr,'',.006)
    for x in(a_-.08,b_):q.box(x,x+.08,-.03,.15,1.08,1.92,'paint',fr,'du')
    p.add(q);r.door(p,p.u(5.42),.85,2.05,'open',.12,fr,floor='#7a5a3a');r.shell2(p)
    r.m.poly([(3.37,6.32,0),(3.25,6.32,0),(3.25,6.32,2.95),(3.37,6.32,2.95)],'plaster',CR)
    # tongue-and-groove lines on the dado
    for w in r.walls[:1]+r.walls[4:]+[p]:
        for g0,g1 in gaps(0,w.L,[(h[0]-.12,h[1]+.12) for h in w.holes if h[2]<.93]):
            q=Mesh();n=int((g1-g0)/.14)
            for i in range(1,n+1):x=g0+(g1-g0)*i/(n+1);q.quad(x-.004,x+.004,.17,.92,-.0045,'paint',shade(TEAL,.55))
            w.add(q)
    # ---- counter side
    r.put('counter',1.77,2.75,-90,L=2.9,body='#7d3427',top='#8c5c34');r.put('counter',1.77,4.62,-90,L=.8,h=.95,body='#7d3427',top='#8c5c34');r.put('espresso',1.79,1.92,-90,.95);r.put('grinder',1.77,1.42,-90,.95);r.put('pastry_case',1.72,3.0,-90,.95,flag=False);r.put('till',1.74,3.82,-90,.95);r.put('jar',1.6,4.14,0,.95,h=.16,r=.055,fill='#b98a3a',level=.35,lid='#c9cccc')
    for i in range(2):r.put('cup_tower',1.92,4.36+.1*i,0,.95,n=14-5*i,solid=False)
    r.put('counter',2.98,1.62,-90,L=2.5,d=.5,body=TEAL,top='#6d4526');r.put('sink',2.98,3.3,-90,w=.8,d=.5) ;r.put('counter',2.98,4.2,-90,L=.95,d=.5,body=TEAL,top='#6d4526')
    u=lambda y:p.u(y);r.hang('menu_board',p,u(1.72),1.78,name='menu',w=1.42)
    r.hang('wall_shelf',p,u(1.72),1.55,w=2.3,d=.2,wood=WOOD);r.hang('mug_row',p,u(1.05),1.55,.11,n=6);r.hang('mug_row',p,u(2.2),1.55,.11,n=6);r.hang('wall_shelf',p,u(4.55),1.5,w=.62,d=.2,wood=WOOD)
    for i in range(4):r.put('bag',3.14,4.35+i*.14,-90,1.5,label=f'label_0{(i*3)%4}')
    for i in range(7):r.put('bag',2.92+.1*(i%2),.62+i*.15,-90+r.rng.uniform(-8,8),.95,label=f'label_0{i%4}')
    for i in range(4):r.put('jar',3.05,1.85+i*.17,0,.95,h=.2,fill=['#c98a3a','#5a2f1a','#e0d0a8','#3a2010'][i])
    r.put('clock',*p.at(u(5.42),.0),p.yaw,2.45,t=(9, 20))
    # ---- kitchen
    r.put('stove',5.5,4.6,-90);r.put('fridge',5.48,.62,-90,h=1.8);r.put('table',4.5,2.6,90,w=1.5,d=.65,h=.9,top='#c9a878',leg='#e4dcc8');r.put('counter',5.52,3.3,-90,L=1.6,d=.62,body='#c9c4b0',top='#b9bcbc',stone=True);r.put('shelf',4.6,6.02,0,w=1.6,h=1.9,d=.34,n=5,wood='#8a6238')
    for z in(.09,.445,.81,1.175,1.54):
        for i in range(6):k=(i*5+int(z*10))%4;r.put(['jar','can','bag','jar'][k],3.95+i*.25,5.98,0,z,**[dict(h=.2,fill='#e0d0a8'),dict(label='label_08',r=.05,h=.15),dict(label='label_04'),dict(h=.16,fill='#8a2f22',lid='#c9cccc')][k])
    r.put('crate',4.25,1.2,20);r.put('crate',4.28,1.22,14,.262,fill='')
    for i,(x,y) in enumerate(((4.4,2.2),(4.55,2.5),(4.45,2.8))):r.put('cup',x,y,40*i,.9,color='#d8d2c2')
    r.hang('paper',r.wall(5.85,.9),N.u(.66)+.0,1.75,name='backdoor',sheet='sign',w=.24,tilt=-3)
    # ---- guests
    r.put('stool',1.12,3.12,-90);r.put('stool',1.14,3.75,-80);r.put('stool',1.08,4.62,-96,plate=True)
    r.hang('bench',S1,S1.u(2.03),0,.26,L=2.4,wood=WOOD,back=False,cushion='#a8442c')
    for y in(1.42,2.7):r.put('round_table',-1.83,y,0);r.put('chair',-1.15,y+r.rng.uniform(-.05,.05),-90+r.rng.uniform(-14,14))
    for y,t in((5.15,8),):r.put('round_table',-2.45,y,0,r=.36);r.put('chair',-2.45,y-.66,176);r.put('chair',-1.78,y+.12,-82);r.put('chair',-2.52,y+.68,-6)
    r.put('table',-.15,6.55,90,w=1.7,d=.8,top='#7a4d2c',leg='#4a2f1c')                                        # the long table
    for i,(x,y,w) in enumerate(((-.85,6.05,92),(-.85,6.85,84),(.56,6.1,-90),(.62,6.95,-104),(-.1,7.72,2))):r.put('plain_chair',x,y,w,wood=['#7a5230','#3f6f73','#7a5230','#b08a3e','#a8442c'][i])
    r.put('armchair',.35,9.05,14);r.put('armchair',2.0,8.8,-18,cloth='#8a5a34');r.put('round_table',1.18,9.05,0,r=.27,h=.5,top='#4a2f1c');r.put('rug',1.4,8.55,3,w=2.7,d=1.7,color='#7a2f28')
    r.put('easel',-2.35,8.75,-52,picture='light_4');r.put('stool',-1.72,8.55,96,wood='#8a6238');r.put('shelf',2.78,9.58,0,w=1.1,h=1.75,d=.28,n=5,wood=WOOD);r.put('shelf',3.2,7.85,-90,w=1.2,h=1.05,d=.28,n=3,wood=WOOD)
    for i,z in enumerate(shelf_z(1.75,5)):r.put('books',2.78,9.56,0,z,w=1.04,seed=i,full=[1,1,.7,.95,.5][i],solid=False)
    for i,z in enumerate(shelf_z(1.05,3)):r.put('books',3.18,7.85,-90,z,w=1.14,seed=5+i,full=[1,.8,.9][i],solid=False)
    r.put('table_lamp',3.16,8.25,-90,1.08);r.put('book_stack',3.16,7.5,-70,1.08,n=4);r.put('plant',3.02,6.72,0,h=1.0,seed=2)
    r.put('coat_rack',-.0+1.18,.62,30);r.put('bin_',1.6,5.3,0,color='#3b4a46')
    for i,(x,y) in enumerate(((-2.55,.98),(-2.5,3.05))):r.put('plant',x-.03,y,0,.55,h=.42,seed=4+i,pot=['#c98a3a','#a8573a'][i],scale=.62,n=14)
    # on the tables
    for x,y,z in((-1.9,1.35,.74),(-1.72,2.62,.74),(-1.88,2.86,.74),(-2.36,5.02,.74),(-.3,6.1,.75),(.05,6.9,.75),(1.12,8.97,.5)):r.put('cup',x,y,r.rng.uniform(0,360),z,color=r.rng.choice(['#e8e0cc','#a8442c','#3f6f73']))
    r.put('flat_paper',-.1,6.5,100,.75,name='news',w=.3);r.put('open_book',-2.52,5.25,30,.74);r.put('flat_paper',1.28,9.13,20,.5,name='mag_1',w=.18);r.put('book_stack',-.2,7.2,20,.75,n=3,seed=5)
    for y in(6.35,6.95):r.put('jar',-.13,y+.1,0,.75,h=.09,r=.035,fill='#ece6d8',lid='#c9cccc')
    # ---- walls and stories
    B=r.wall(0,9.75);G=B.u(-.55);r.hang('glove_board',B,G,1.05);r.hang('picture',B,G,2.06,name='gloves',sheet='sign',w=.6,f=.012);r.story('Lost gloves pinned up in pairs that do not match: 41 of them.',-.55,9.7,1.5)
    for i,(x,z,w) in enumerate(((.55,1.62,.5),(1.18,1.3,.42),(1.22,1.86,.46),(1.78,1.55,.36))):r.hang('picture',B,B.u(x),z,name=f'light_{i}',w=w,f=.024,nail=True)
    J=r.wall(3.37,8);r.hang('picture',J,J.u(7.3) if J.L>1 else 0,1.5,name='light_5',w=.6,f=.03)
    r.hang('paper',B,B.u(-1.42),1.55,name='painter',sheet='sign',w=.26,tilt=3);r.story('Lighthouses by somebody who has never seen one; a note asks for corrections. A new one stands on the easel, the sea half done.',-2.3,8.7,1.1)
    r.hang('goose_poster',E,E.u(2.55),1.3,w=.36);r.story('A goose is barred until spring. Somebody has noted when he came back.',2.55,.3,1.5)
    st=Mesh();st.quad(-.07,.07,0,.045,0,'sign','#ffffff',Sheet('sign')['plate']);r.m.add(st,(1.4325,4.62,.86),-90);r.story('A brass plate keeps the last stool for Agnes, who only ever has hot water.',1.3,4.62,.8)
    q=r.wall(3.37,9);r.hang('sconce',r.wall(3.37,9),q.u(6.75) if q.L>1 else 0,1.75);r.hang('paper',S1,S1.u(3.85),1.62,name='poster_table',w=.32,tilt=-1);r.hang('paper',S1,S1.u(4.24),1.5,name='poster_tuba',w=.27,tilt=2)
    for n,(x,y,w) in(('path',(0,1.2,1.7)),('path',(.35,2.9,1.5)),('path',(.5,4.6,1.5)),('scuff',(1.1,3.5,1.1)),('scuff',(0,.9,1.3)),('stain',(-1.2,2.1,.35)),('path',(2.45,3,.9)),('scuff',(-.9,6.4,1.0))):r.decal(n,x,y,w,w*(1.5 if n=='path' else 1),color='#ffffff',z=.004+.0015*(n!='path'))
    for x,w in((-.6,2.4),(1.6,1.6)):r.smear(B,B.u(x),.17,w,.3)
    for y in(4.55,8.35):r.smear(S2,S2.u(y),.6,.3,.36,'drip')
    r.smear(E,E.u(1.7),.3,.34,.36,'drip');r.smear(p,u(5.95),.17,.8,.34);r.smear(S1,S1.u(3.9),.96,.9,.5,'scuff')
    r.hang('bulbs',S1,S1.u(2.03),2.5,.03,L=2.6);r.put('mat',0,.72,0);r.hang('picture',p,u(3.55),2.2,name='name',sheet='sign',w=1.0,f=.02)
    r.shadows()
    # ---- light
    for i,(x,y,z,sh) in enumerate(((1.6,2.1,2.0,1),(1.6,3.6,2.0,0),(-1.75,2.05,1.95,0),(-2.3,5.15,1.95,0),(-.15,6.55,1.85,1),(4.5,2.9,2.3,0))):
        r.put('pendant',x,y,0,2.95,drop=round(2.95-z,2),shade_=['#a8442c','#2f4f4c'][i in(2,3,4)]);r.light(x,y,z-.06,2600,[620,620,480,480,700,800][i],.05,6 if i<5 else 5,bool(sh),of='pendant')
    r.light(3.02,8.25,1.5,2500,300,.08,4,of='table lamp');r.light(1.2,8.6,2.45,2500,380,.15,5,of='fill for the armchair corner, no lamp of its own')
    # ---- people and doings
    r.info['spawn']=dict(x=0,y=1.0,yaw=180);r.spot('stand',2.41,3.82,90,'staff',does='till');r.spot('stand',2.42,2.2,90,'staff',does='coffee');r.spot('stand',4.7,4.6,-90,'staff',does='cook');r.spot('stand',.55,3.95,-85,does='order');r.spot('stand',.5,3.0,-60,does='queue');r.spot('stand',.4,2.1,-40,does='queue')
    r.act('buy',.95,4.19,-90,'coffee, cider, doughnuts',goods=[['coffee',2.5],['hot cider',3.5],['doughnut',1.75],['soup',6]]);r.act('talk',.58,4.75,-85,'Agnes, if the stool is taken');r.act('read',-.55,8.95,180,'the glove board');r.act('take',-.75,8.95,180,'one glove, left; it is not yours',item='odd glove');r.act('read',.95,1.35,-45,'the goose notice');r.act('look',-1.45,8.05,150,'the painting on the easel');r.act('read',2.3,8.1,-90,'the shelf of left-behind books')
    r.view('door',(.35,.75,1.62),(-.1,7.2,1.25),74);r.view('counter',(-.75,4.7,1.6),(2.4,2.2,1.25),66);r.view('window',(1.1,6.0,1.58),(-2.6,1.6,1.05),66);r.view('back',(-.9,5.2,1.6),(.75,9.6,1.15),70);return r
if __name__=='__main__':build().save()
