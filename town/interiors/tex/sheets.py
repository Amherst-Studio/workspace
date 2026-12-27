"""The two sheets all rooms share: print (books, posters, pictures, labels, papers) and decal (wear on floors and walls). ./run.sh py ../interiors/tex/sheets.py"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from ink import *
def shared():
    p=Pack('print',2048,1024,back='#6b6255');r=random.Random(5)
    T=['SMALL ENGINES','THE LONG FERRY','A HISTORY OF MUD','OWLS OF NOVEMBER','KNOTS','SOUP','THE QUIET BRIDGE','MAPS & LIARS','FERNS','TWELVE WINTERS','BREAD','THE NIGHT LIBRARIAN','ORCHARD LAW','STARS FOR ROWERS','BARNS','A FIELD OF ONE','LETTERS TO A GOOSE','THE SALT ROAD','CLOCKS','HOW TO WAIT']
    C=['#6e2f2a','#24425a','#3f5a3c','#b08a3e','#d8ccb0','#3a2f3f','#8c4a2a','#20302f','#a9a48f','#5a6f7c','#7a2140','#c9bfa6','#4a3a28','#2c2c30','#96702c','#5f6d42']
    for i in range(52):                                                       # spines, title read from top to bottom
        c=C[(i*7+i//16)%16];w,h=300,34+(i*5)%4*5;im=paper(w,h,c,i,6);d=ImageDraw.Draw(im);lt=sum(int(c[k:k+2],16) for k in(1,3,5))>360;ink='#2a2420' if lt else r.choice(['#e8d9a8','#efe8d8','#d8b45a']);s=i%5
        if s in(0,3):d.rectangle([14,0,18,h],fill=ink);d.rectangle([w-20,0,w-16,h],fill=ink)
        if s==1:d.rectangle([24,3,w-74,h-4],fill=C[(i*3+4)%16] if not lt else '#6e2f2a');ink='#efe8d8'
        if s==2:d.rectangle([w-60,0,w,h],fill=C[(i*11+3)%16])
        text(d,30 if s==1 else 28,h/2,T[(i*7)%20],('serif','sans','book','serifi','thin')[s],h*.52,ink,'lm',w-110);text(d,w-44,h/2,('H.','B.','M.','O.')[i%4],'book',h*.4,ink)
        p.add(f'spine_{i:02d}',im.rotate(-90,expand=True))
    for i in range(12):
        w,h=132,190;c=C[(i*5+1)%16];im=paper(w,h,c,90+i,8);d=ImageDraw.Draw(im);lt=sum(int(c[k:k+2],16) for k in(1,3,5))>360;ink='#2a2420' if lt else '#efe3c2';t=T[(i*3+2)%20].split(' ')
        if i%3==0:im.paste(hills(w-24,84,i),(12,78))
        elif i%3==1:
            for k in range(5):d.ellipse([w/2-46+k*9,112-46+k*9,w/2+46-k*9,112+46-k*9],outline=ink,width=2)
        else:
            for k in range(7):d.line([(16,92+k*12),(w-16,92+k*12+(k*37%17-8))],fill=ink,width=2)
        for k,q in enumerate(t[:3]):text(d,w/2,22+k*19,q,('serif','sans','black')[i%3],20,ink,fit=w-16)
        p.add(f'cover_{i:02d}',im)
    def poster(n,c,f,w=250,h=350):im=paper(w,h,c,len(n),7);d=ImageDraw.Draw(im);f(im,d,w,h);p.add('poster_'+n,im)
    def a(im,d,w,h):
        im.paste(hills(w-30,170,8),(15,100));text(d,w/2,38,'THE DAMP OWLS','black',30,'#7a2a1c',fit=w-24);text(d,w/2,72,'loud music, quiet people','serifi',17,'#33302a');text(d,w/2,298,'FRIDAY, WHEN IT IS DARK','sans',15,'#33302a',fit=w-24);text(d,w/2,322,'bring a chair','book',16,'#33302a')
    def b(im,d,w,h):
        text(d,w/2,44,'ONE LONG TABLE','black',30,'#f3e6c4',fit=w-20);text(d,w/2,78,'on the common','serifi',22,'#e8b04a')
        for k in range(9):x=24+k*25;d.line([(x,170),(x,196)],fill='#e8b04a',width=2);d.ellipse([x-7,192,x+7,210],fill='#ffd98a')
        d.polygon([(20,262),(w-20,262),(w-44,236),(44,236)],fill='#c98a4a');[d.rectangle([x,262,x+5,300],fill='#8a5a30') for x in(34,w/2-3,w-40)];text(d,w/2,326,'bring a dish. any dish.','book',17,'#f3e6c4')
    def c_(im,d,w,h):
        text(d,w/2,40,'CONTRA DANCE','black',30,'#1f3f4a',fit=w-20)
        for k in range(8):x,y=62+(k%4)*42,130+(k//4)*70;d.line([(x,y),(x+(-9 if k%2 else 9),y+34)],fill='#a8442c',width=7);d.ellipse([x-8,y-18,x+8,y-2],fill='#1f3f4a');d.line([(x-15,y+10),(x+15,y+4)],fill='#1f3f4a',width=4)
        text(d,w/2,282,'every other Saturday','serifi',19,'#1f3f4a');text(d,w/2,312,'no partner, no talent needed','book',15,'#1f3f4a')
    def e(im,d,w,h):
        d.ellipse([w/2-70,70,w/2+70,210],outline='#d8b45a',width=14);d.ellipse([w/2-26,114,w/2+26,166],outline='#d8b45a',width=9);d.line([(w/2+62,120),(w/2+62,34)],fill='#d8b45a',width=14);text(d,w/2,250,'THIRD TUBA','black',34,'#f1e7d2',fit=w-20);text(d,w/2,284,'a solo evening','serifi',20,'#f1e7d2');text(d,w/2,316,'seats: two','book',16,'#d8b45a')
    def g(im,d,w,h):
        text(d,w/2,36,'NINETEEN','black',40,'#fff3d8');text(d,w/2,70,'KAZOOS NEED A TWENTIETH','sans',15,'#fff3d8',fit=w-20)
        for k in range(19):x,y=34+(k%4)*52,112+(k//4)*34;d.polygon([(x-18,y-4),(x+16,y-7),(x+16,y+7),(x-18,y+4)],fill=['#e8b04a','#4a8a8a','#e8e0c8'][k%3]);d.ellipse([x-6,y-11,x+4,y-3],fill='#33302a')
        text(d,w/2,322,'give what you can hum','serifi',19,'#fff3d8')
    for q in(('owls','#ead9b4',a),('table','#23324a',b),('dance','#e6dfcc',c_),('tuba','#4a2438',e),('kazoo','#b5502c',g)):poster(*q)
    for i in range(6):p.add(f'light_{i}',hills(300,214,20+i,[('#e8b98a','#8fa9c4'),('#f0d9a8','#5f86a8'),('#d88a6a','#4a4a72'),('#c8d2d4','#8a9aa6'),('#f4c46a','#b0644a'),('#7a8aa8','#22304a')][i],('#5f7f98','#4a6a84','#3f5a70','#2f4456'),True))
    for i in range(3):p.add(f'hill_{i}',hills(360,250,40+i))
    im=paper(210,290,'#e6e0d0',3,5);d=ImageDraw.Draw(im);text(d,105,22,'THE VALLEY LAMP','serif',23,'#1f1c18',fit=196);d.line([(8,38),(202,38)],fill='#1f1c18');text(d,105,54,'GOOSE BOARDS NIGHT BUS AGAIN','serif',16,'#1f1c18',fit=194);im.paste(hills(118,78,71).convert('L').convert('RGB'),(8,68))
    for k in range(34):
        for x0,x1 in((8,126) if k>13 else (134,202),(134,202)):d.line([(x0,72+k*6),(x1-(k*7%19),72+k*6)],fill='#77716a')
    p.add('news',im)
    for i,(t,c) in enumerate((('SLOW BOATS','#5f86a8'),('WOOL','#a8442c'),('ATTIC','#4a5a3a'),('SHED','#c9a24a'))):im=paper(140,190,c,i,6);d=ImageDraw.Draw(im);im.paste(hills(140,110,60+i),(0,52));text(d,70,26,t,'black',32,'#fff6e0',fit=126);text(d,70,176,'the autumn number','book',11,'#fff6e0');p.add(f'mag_{i}',im)
    L=[('NIGHT OWL','dark roast','#2e2a33','#e8b04a'),('PORCH','house blend','#8c4a2a','#f3e6c4'),('KENDRICK','light roast','#4a6a5a','#f3e6c4'),('DECAF','it is fine','#a9a48f','#2a2420'),('OATS','','#c9a86a','#4a2f1a'),('HONEY','from hills','#d9a03a','#3a2410'),('CIDER','pressed here','#8a2f22','#f3e6c4'),('PICKLES','','#5f7a3a','#f3ecd0'),('TOMATO','','#b5382a','#f8eed8'),('BEANS','','#5a3a2a','#f3e6c4'),('TEA','black','#23384a','#e8d9a8'),('SODA','root','#5a2a1c','#f0d08a'),('FLOUR','00','#e4dcc8','#3a4a6a'),('OLIVE OIL','','#6a7a32','#f6efcf'),('SODA','lemon','#d8c23a','#3a4a22'),('WATER','still','#7fa6b8','#f4f8f8')]
    for i,(t,q,c,k) in enumerate(L):
        im=paper(110,130,c,i,5);d=ImageDraw.Draw(im);d.rectangle([5,5,104,124],outline=k,width=2);text(d,55,34,t,'black',24,k,fit=88);d.ellipse([33,52,77,96],outline=k,width=3);d.ellipse([45,64,65,84],fill=k);text(d,55,110,q,'serifi',14,k,fit=90);p.add(f'label_{i:02d}',im)
    im,d=p.new('clock',150,150,'#efe8d6');d.ellipse([4,4,146,146],outline='#3a332a',width=4)
    for k in range(12):q=math.radians(k*30);text(d,75+55*math.sin(q),75-55*math.cos(q),str(k or 12),'serif',17,'#2a2420')
    z=np.load(H+'/../../map/downtown.npz');W,h=380,300;S=2;im=paper(W*S,h*S,'#e4d6b2',9,7);d=ImageDraw.Draw(im);X=lambda x,y:((x+900)/1000*W*S,(y-1050)/790*h*S)         # the town's own streets, from the map file
    for n,t,_,q in json.loads(str(z['roads'])):
        Q=[X(a,b) for a,b in zip(q[::2],q[1::2])]
        if len(Q)>1:d.line(Q,fill='#8a5a3a' if t>1 else '#b39468',width=3+3*min(4,int(t)),joint='curve')
    x,y=X(-347,1690);d.polygon([(x-10,y-110),(x+22,y-104),(x+18,y+90),(x-16,y+84)],fill='#8fa06a');im=im.resize((W,h),1);d=ImageDraw.Draw(im);text(d,80,24,'AMHERST','serif',26,'#5a2f1c');text(d,80,46,'its streets & short cuts','serifi',13,'#5a2f1c');p.add('map',im)
    for i,t in enumerate((['WET','PAINT','(SINCE MAY)'],['BACK IN','5 MINUTES','OR 20'],['PLEASE','DO NOT TAP','THE GLASS'],['OUT OF','ORDER','SO AM I'],['ROOM TO LET','CATS','DECIDE'],['FOUND:','ONE GLOVE','LEFT'])):
        im=paper(130,100,['#f2e9c8','#e8e4da','#f0d6c0','#dfe6dc','#f2e08a','#e6dcea'][i],i,5);d=ImageDraw.Draw(im);[hand(d,65,12+k*28,q,18 if len(q)<9 else 13,['#23262e','#1f3f7a','#7a1f1c'][i%3],2,k,'c') for k,q in enumerate(t)];p.add(f'note_{i}',im)
    p.save()
def wear():
    p=Pack('decal',1024,1024,'RGBA',(0,0,0,0));R=np.random.default_rng(3)
    def put(n,w,h,f,c):
        y,x=np.mgrid[0:h,0:w];a=np.clip(f((x+.5)/w,(y+.5)/h),0,1);im=np.zeros((h,w,4),np.uint8);im[...,:3]=[int(c[i:i+2],16) for i in(1,3,5)];im[...,3]=a*255;p.add(n,Image.fromarray(im))
    def ns(w,h,k,s=0):r=np.random.default_rng(s);return np.array(Image.fromarray(r.uniform(0,255,(k,max(2,k*w//h))).astype(np.uint8)).resize((w,h),3))/255
    edge=lambda x,y,q=.18:np.clip(np.minimum(np.minimum(x,1-x),np.minimum(y,1-y))/q,0,1)
    put('shadow',128,128,lambda x,y:.62*np.clip(edge(x,y,.42),0,1)**1.5,'#0c0806')
    put('path',256,256,lambda x,y:.3*edge(x,y,.45)*(.6+.8*ns(256,256,9)),'#cbb089')
    put('grime',256,64,lambda x,y:.5*y**2.2*(.5+.9*ns(256,64,8,2)),'#1c140c')
    put('stain',192,192,lambda x,y:.34*np.clip((.42+.1*(ns(192,192,6,4)-.5)-np.hypot(x-.5,y-.5))*14,0,1)*(.55+.6*np.clip(1-abs(np.hypot(x-.5,y-.5)-.4)*16,0,1)),'#3a2414')
    put('ring',96,96,lambda x,y:.55*np.clip(1-abs(np.hypot(x-.5,y-.5)-.4)*26,0,1)*(.35+ns(96,96,7,5)),'#3a1f0e')
    def scuff(x,y):
        a=np.zeros_like(x)
        for k in range(26):
            u,v,l,q=R.uniform(.1,.9),R.uniform(.1,.9),R.uniform(.05,.2),R.uniform(-.5,.5);t=np.clip(((x-u)*math.cos(q)+(y-v)*math.sin(q)),-l,l);a=np.maximum(a,R.uniform(.15,.45)*np.clip(1-np.hypot(x-u-t*math.cos(q),y-v-t*math.sin(q)-.4*(t*t-l*l))*R.uniform(160,300),0,1))
        return a
    put('scuff',256,256,scuff,'#17120e')
    put('drip',96,256,lambda x,y:.4*np.clip(ns(96,256,3,8)[:1].repeat(256,0)*1.7-.35-y,0,1)*(1-y)*edge(x,y+.5,.1),'#4a3418')
    def crack(x,y):
        a=np.zeros_like(x);px,py=.05,.5
        for k in range(40):
            nx,ny=px+R.uniform(.01,.04),py+R.uniform(-.05,.05);t=np.clip(((x-px)*(nx-px)+(y-py)*(ny-py))/((nx-px)**2+(ny-py)**2),0,1);a=np.maximum(a,.7*np.clip(1-np.hypot(x-px-t*(nx-px),y-py-t*(ny-py))*180,0,1));px,py=nx,ny
            if px>.95:break
        return a
    put('crack',256,128,crack,'#2a241e')
    fib=lambda w,h,k,sd:ns(w,h,k,sd)*.55+ns(w,h,k*5,sd+1)*.45
    streak=lambda w,h,nx,ny,sd:np.array(Image.fromarray(np.random.default_rng(sd).uniform(0,255,(ny,nx)).astype(np.uint8)).resize((w,h),3))/255
    put('worn',384,256,lambda x,y:.62*np.clip((edge(x,y,.42)*1.25+fib(384,256,7,21)*.9-1.02)*2.4,0,1)*(.45+.75*streak(384,256,9,90,22)),'#c8ab80')            # varnish gone, the wood shows; long side = along the boards
    put('dirt',256,256,lambda x,y:.42*np.clip((edge(x,y,.4)+fib(256,256,8,31)-.85)*1.6,0,1),'#241a12')
    put('hands',128,128,lambda x,y:.4*np.clip((np.clip(1-np.hypot(x-.5,y-.5)*2,0,1)+fib(128,128,9,41)*.7-.62)*1.8,0,1),'#2a1d12')
    put('chips',256,96,lambda x,y:.85*(fib(256,96,13,51)*(.55+.75*y**1.6)>.60)*np.clip(edge(x,y+.3,.06)*3,0,1),'#cdb695')
    put('rub',384,64,lambda x,y:.42*edge(x,y,.3)*np.clip(streak(384,64,7,22,61)*1.7-.6,0,1),'#1d1712')
    def prints(x,y):
        a=np.zeros_like(x);q=np.random.default_rng(71)
        for k in range(9):
            u,v,t=.5+(.09 if k%2 else -.09)+q.uniform(-.16,.16),.06+k*.1,q.uniform(-.25,.25);c,z=math.cos(t),math.sin(t);X,Y=((x-u)*c+(y-v)*z)*1.5,(-(x-u)*z+(y-v)*c)*2.2
            a=np.maximum(a,(.5-.035*k)*np.clip((1-np.hypot(X/.055,(Y-.02)/.085))*5,0,1)*(np.sin(Y*230)>-.35));a=np.maximum(a,(.5-.035*k)*np.clip((1-np.hypot(X/.042,(Y+.115)/.04))*5,0,1))
        return a*(.5+.7*ns(192,384,14,72))
    put('prints',192,384,prints,'#3a2a1c')
    def crumbs(x,y):
        a=np.zeros_like(x);q=np.random.default_rng(81)
        for k in range(46):u,v=np.clip(q.normal(.5,.17,2),.04,.96);a=np.maximum(a,np.clip((1-np.hypot(x-u,y-v)/q.uniform(.006,.02))*4,0,1)*q.uniform(.4,.9))
        return a
    put('crumbs',128,128,crumbs,'#8a6236')
    put('glow',128,128,lambda x,y:.5*np.clip(1-np.hypot(x-.5,y-.5)*2,0,1)**2,'#ffd9a0')
    p.save()
if __name__=='__main__':shared();wear()
