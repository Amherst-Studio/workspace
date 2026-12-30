"""Antonio's Pizza, toa-9591. South entrance in the workspace building frame.

https://antoniospizza.com/locations/amherst/ confirms 31 North Pleasant and 1991.
The fit-out, recipes and light positions are inferred from the concept brief.
Plate art, prices, hours and stories are game fiction. All lettering uses ink's
own strokes so generating the atlas does not depend on installed system fonts.
"""
import os
import sys
import math

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from lib import Mesh, Room, Sheet, building, frame, gaps, H, shade
sys.path.insert(0, H + '/tex')
from ink import Pack, paper, hand
from PIL import ImageDraw

STEEL = '#bfc4c4'
# Label, cheese, topping, garnish, slices left (the first holds the flag).
PIES = (
    ('PEPPERONI', '#f7c459', '#a52b16', '#de7140', 5),
    ('POTATO BACON', '#ecc276', '#f4dfaa', '#8c3d28', 7),
    ('TOMATO BASIL', '#f6d99d', '#c33821', '#396528', 4),
    ('BUFFALO', '#e89037', '#bc4a1d', '#fff0c3', 6),
    ('CHEESE', '#ffcb62', '#fbe3a0', '#c68632', 8),
    ('PESTO RICOTTA', '#76833b', '#fff4ce', '#425225', 3),
)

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
    p=Pack('sign_antonios',1024,1024,back='#23211f');C=['#24425a','#a83a2c','#2f5a3a','#33302a','#6a3a7a','#b5672f']
    for i in range(12):im,d=p.new(f'plate_{i:02d}',130,130,'#efeadc');d.ellipse([3,3,127,127],outline='#cfc8b4',width=3);d.ellipse([15,15,115,115],outline='#ddd6c4',width=2);doodle(d,i,C[(i*5)%6])
    im, d = p.new('menu', 700, 315, RED)
    d.rectangle((9, 9, 690, 305), outline=CREAM, width=3)
    hand(d, 350, 30, "ANTONIO'S PIZZA", 42, CREAM, align='c')
    hand(d, 350, 93, '31 NORTH PLEASANT  /  AMHERST  /  SINCE 1991', 16, CREAM, align='c')
    d.line((32, 130, 668, 130), fill=CREAM, width=2)
    for i, line in enumerate(('CHEESE  3', 'PEPPERONI  3.50', 'POTATO  4',
                              'SODA  2', 'YESTERDAY  1.50', 'WHOLE PIES')):
        hand(d, 40 + 330*(i//3), 151 + 50*(i%3), line, 21, '#fff0c4')
    for i, (label, *_) in enumerate(PIES):
        im, d = p.new(f'tag{i}', 264, 64, '#fff0cb')
        d.rectangle((3, 3, 260, 60), outline=RED, width=3)
        hand(d, 132, 21, label, 19, RED, align='c')
    im = paper(210, 210, '#cbb48a', 2, 5)
    d = ImageDraw.Draw(im)
    d.ellipse((10, 10, 200, 200), outline=RED, width=5)
    hand(d, 105, 70, "ANTONIO'S", 19, RED, align='c')
    hand(d, 105, 116, 'AMHERST', 15, RED, align='c')
    p.add('box', im)
    im=paper(150,70,'#f2e9c8',3,4);d=ImageDraw.Draw(im);hand(d,75,12,'RESERVED',17,'#a83a2c',None,1,'c');hand(d,75,42,'DO NOT ASK',12,'#24425a',2,1,'c');p.add('reserved',im)
    im=paper(210,120,'#f2e08a',4,5);d=ImageDraw.Draw(im);[hand(d,105,12+i*27,t,15 if i else 17,'#23262e',2,i,'c') for i,t in enumerate(('BULB: TOMORROW','- AUG 3','STILL TOMORROW','- NOV 11'))];p.add('bulb',im)
    im=paper(240,90,'#e8e4da',5,4);d=ImageDraw.Draw(im);hand(d,120,16,'DRAW ON YOUR PLATE.',16,'#24425a',None,1,'c');hand(d,120,50,'WE KEEP THE GOOD ONES.',13,'#a83a2c',2,1,'c');p.add('draw',im)
    im=paper(220,64,'#efeadc',6,4);d=ImageDraw.Draw(im);hand(d,110,10,'STAFF AND FLOUR',16,'#33302a',None,1,'c');hand(d,110,38,'ONLY',16,'#33302a',None,1,'c');p.add('staff',im);p.save()

def display(r, cx, start):
    """Work in counter coordinates. Guests look through the front and glass top."""
    m = Mesh()
    uv = Sheet('sign')
    length = .49 * len(PIES)
    m.box(0, length, -.31, .31, 0, .075, 'metal', STEEL, 'd', .004)
    m.quad(0, length, .075, .49, -.303, 'pane', '#eaf5f6')
    m.flat(0, length, -.303, .29, .49, 'pane', '#eaf5f6')
    for end in (0, length):
        side = [(end, y, z) for y,z in ((-.303,.075),(.29,.075),(.29,.49),(-.303,.49))]
        m.poly(side if end else side[::-1], 'pane', '#eaf5f6')
    for y in (-.303, .29):
        m.box(0, length, y-.01, y+.01, .47, .495, 'metal', STEEL)
        for x in np.linspace(.01, length-.01, 4):
            m.box(x-.009, x+.009, y-.009, y+.009, .075, .47, 'chrome', STEEL)
    m.box(.02, length-.02, -.29, -.25, .452, .47, 'glow', '#ffdc92')
    for i, (_, cheese, topping, garnish, left) in enumerate(PIES):
        x = (i+.5)*.49
        m.quad(x-.124, x+.124, .008, .068, -.312, 'sign', '#ffffff', uv[f'tag{i}'])
        m.lathe([(0,.076),(.225,.078),(.232,.09),(.227,.091),(.219,.082),(0,.081)],
                32, (x,0), 'metal', STEEL)
        # Leave actual gaps between wedges and expose the cut faces.
        for j in range(left):
            a = (j-1)*math.pi/4
            def point(radius, angle):
                return x+radius*math.cos(angle), radius*math.sin(angle)
            arc = [point(.211, a+t) for t in (-.38,-.19,0,.19,.38)]
            wedge = [point(.008,a)] + arc
            m.prism(wedge, .082, .095, 'leaf', '#bd672a')
            m.prism(wedge, .095, .099, 'leaf', shade(cheese, 1-.035*(j%3)), 'd')
            m.lathe([(.211,.095),(.207,.111),(.198,.114),(.184,.099)], 4, (x,0),
                    'leaf', '#d58b40', arc=(math.degrees(a-.38), math.degrees(a+.38)))
            for radius, t in ((.078,0),(.14,-.16),(.15,.16)):
                m.lathe([(.02,.099),(.018,.104),(0,.105)], 8, point(radius,a+t), 'leaf', topping)
                u,v = point(radius+.024,a+t+.085)
                m.box(u-.006,u+.006,v-.009,v+.009,.099,.106,'leaf',garnish,'d')
    m.tube((.36,0,.098),(.36,0,.32),.003,slot='grain',color=CREAM)
    m.quad(.36,.51,.245,.315,0,'sign','#ffffff',uv['reserved'])
    r.m.add(m, (cx,start,.92), 90)
    r.block(cx-.31,cx+.313,start,start+length,.92,1.415,'pie_case')


def build():
    signs();b=building('toa-9591')
    a,c=np.array(b['ring'])[[3,0]]
    along=(c-a)/np.linalg.norm(c-a)
    heading=round(math.degrees(math.atan2(-along[1],along[0])),6)
    o,_=frame(b,c-.905*along,heading)
    # Return the south wall around the neighbouring fire escape and pipe.
    plan=[(-3.17,1.27),(-.61,1.27),(-.61,.13),(.65,.13),(.65,6.6),(.30,6.6),(.30,8.3),(.04,8.3),(.04,8.91),(.65,8.91),(.65,13.4),(-3.17,13.4)]
    r=Room('antonios',"Antonio's Pizza",'toa-9591',o,heading,plan,3.35,floor=.02,seed=22,kind='pizza counter',sign="Antonio's Pizza (real name, from the map)",sound='small room, hard walls, oven fan',hours=[[11,24],[0,2]],
        access=dict(way='walk', doorType='hinge', enabled=True, measured='South recess on toa-9591. Interior inferred.'),sun=235)
    # The jamb depth takes the threshold back to y=0. Unity supplies the leaf.
    door = dict(width=1.08, height=2.2, wall=.13)
    r.info['door'] = door
    E, W = r.wall(0,.13), r.wall(-1.88,1.27)
    N, S = r.wall(.65,5), r.wall(-3.17,5)
    fr = '#3a2a24'
    r.door(E,E.u(0),door['width'],door['height'],'open',door['wall'],RED,case=.05,floor='#77716a')
    r.window(W,W.u(-1.89),2.25,.36,2.45,.07,(1,0),RED,stool=.05)
    r.shell(('plaster',CREAM),('tile','#d9d2bf','#4a2620'),('tin','#cfc4a6'),(RED,.14),('tile',TILE,1.5,RED),None,cell=.32,floor_uv=1,looks={S.i:dict(wall=('tile',TILE))})
    for w in(N,S,E,W):                                                                            # a red line in the tiles
        for a,b_ in gaps(0,w.L,[(h[0]-.1,h[1]+.1) for h in w.holes if h[2]<1.3]):q=Mesh();q.quad(a,b_,1.2,1.35,-.0045,'tile',RED);w.add(q)
    p=r.partition(-3.17,9.6,.65,9.6,.12,('plaster',CREAM),('paint','#dcdccb'),(RED,.14),('tile',TILE,1.5,RED));
    x=lambda X:p.u(-X,9.6);p.holes.append(tuple(sorted((x(1.35),x(2.85))))+(1.1,1.95));h=p.holes[-1];q=Mesh();q.box(h[0]-.05,h[1]+.05,-.12,.16,1.06,1.1,'metal','#b9bcbc','',.004);[q.box(a,a+.05,-.02,.14,1.1,1.95,'paint',fr,'du') for a in(h[0]-.05,h[1])];q.box(h[0]-.05,h[1]+.05,-.02,.14,1.95,2.02,'paint',fr);p.add(q)
    r.door(p,x(.1),1.08,2.12,'open',.12,fr,floor='#77716a');r.shell2(p)
    # ---- counter on the left, oven at its end
    cx = -1.81
    r.put('counter',cx,3.9,90,L=3.5,d=.66,h=.904,body=RED,top=STEEL,stone=True,kick='#22201e')
    r.m.box(cx-.35,cx+.35,2.145,5.655,.904,.92,'metal',STEEL,'d',.004)
    display(r,cx,2.18)
    r.put('till',cx,5.36,90,.92)
    r.block(cx-.35,cx+.35,2.145,5.655,.904,.92,'counter lip')
    r.put('jar',cx+.18,5.54,0,.92,h=.18,r=.06,fill='#b98a3a',level=.2,lid=STEEL)
    r.put('counter',-2.11,1.61,180,L=2.04,d=.50,h=.9,body='#c9c4b0',top=STEEL,stone=True)
    r.put('deck_oven',-2.4,7.42,0,scale=.98)
    r.put('cooler',-2.83,8.36,90,seed=3)
    # Return across the low window sill so the full staff aisle stays open.
    for x_box,n in ((-2.86,16),(-2.38,10),(-1.90,6)):
        r.put('pizza_boxes',x_box,1.61,180,.9,n=n)
    for x_can in (-1.53,-1.36):
        r.put('can',x_can,1.55,0,.9,label='label_08',r=.075,h=.17)
    r.put('can',-1.445,1.55,0,1.07,label='label_08',r=.075,h=.17)
    r.put('jar',-1.24,1.71,0,.9,h=.22,fill='#3f5a2a')
    r.hang('menu_board',S,S.u(2.55),2.0,name='menu',w=2.1,frame=fr)
    r.hang('peel',S,S.u(4.3),1.0)
    r.hang('peel',S,S.u(4.72),.85,L=1.7)
    r.hang('slip_rail',S,S.u(3.55),1.78,w=.8)
    # ---- guests on the right
    r.hang('wall_shelf',N,N.u(4.32),1.08,w=4.28,d=.34,wood='#955d30',t=.045)
    r.block(.31,.65,2.18,6.46,.88,1.08,'ledge')
    for y in (2.53,3.24,3.95,4.66,5.37,6.08):
        r.put('stool',.035,y,-90,wood='#6b4526')
    for y in (2.8,4.92,6.19):
        r.put('napkins',.53,y,-90,1.08)
        r.put('shaker',.46,y+.12,0,1.08)
        r.put('shaker',.55,y+.14,0,1.08,fill='#d8c890')
    r.put('pizza',.48,3.28,0,1.082,r=.12,seed=4,gone=3)
    r.put('cup',.5,3.53,-20,1.08,color='#a8442c',saucer=False)
    r.put('flat_paper',.48,5.58,-90,1.08,name='news',w=.19)
    # the ladder, where a table should be
    r.put('ladder',-2.38,9.18,90)
    r.put('plant',-2.38,9.18,0,2.03,h=.5,seed=6,scale=.6,n=14,hang=True)
    r.put('pendant',-2.38,9.18,0,3.35,drop=.62,shade_=RED,bulb='#4a4640')
    r.hang('paper',p,x(.98),1.72,name='bulb',sheet='sign',w=.27,tilt=-4)
    r.story('A step ladder stands under a dead bulb where a table should be. The note says tomorrow, twice, since August. A plant has moved in.',-2.38,9.18,2.1)
    r.hang('plates',N,N.u(4.05),2.54,n=36,cols=12,step=.255)
    r.hang('paper',N,N.u(5.99),1.8,name='draw',sheet='sign',w=.42,tilt=2)
    r.story('Paper plates drawn on by customers, 36 of them; one is a proposal, to a pizza.',.63,4.05,2.25)
    r.story("One slice in the case carries a flag: reserved, do not ask. Behind the counter nobody will say for whom.",-1.81,2.54,1.2)
    r.put('neon',-1.89,1.39,0,2.04,text='SLICES',h=.3,solid=False)
    r.hang('paper',S,S.u(5.35),1.95,name='poster_owls',w=.3,tilt=2)
    r.hang('paper',p,x(.98),2.0,name='poster_kazoo',w=.26,tilt=-2)
    r.hang('clock',S,S.u(6.05),2.5,r=.16,t=(12, 47))
    r.hang('paper',p,x(2.1),2.24,name='staff',sheet='sign',w=.42)
    r.put('bin_',-.16,7.4,0,color='#4a4a48',h=.75)
    r.put('mat',0,1.18,0,w=1.0,d=.7,color='#33302c')
    # ---- back room
    r.put('mixer',-2.65,12.75,0)
    r.put('dough_rack',-2.75,11.3,90)
    r.put('table',-0.9,12.95,0,w=1.8,d=.72,h=.9,top='#d9c9a4',leg='#8a8d8d')
    r.put('sink',0.36,11.7,-90,w=.8,d=.52)
    for i,(X,Y) in enumerate(((1.95,10.05),(2.45,10.02),(2.95,10.05))):r.put('sack',-X,Y,-(170 + i * 9),0)
    r.put('sack',-2.2,10.03,-176,.665)
    r.put('can',-0.4,12.9,0,.9,label='label_08',r=.075,h=.17)
    r.put('can',-0.58,12.98,0,.9,label='label_13',r=.06,h=.2)
    r.put('pizza',-1.1,12.9,0,.902,r=.2,seed=5)
    # ---- wear
    for n,X,Y,w in(('path',.5,2.08,1.),('path',.65,3.2,1.4),('path',.75,5,1.4),('scuff',.4,2.3,1.1),('stain',.9,4.4,.3),('grime',2.33,4,.5),('scuff',.9,7.2,1.0),('stain',1.1,7.6,.4)):r.decal(n,-X,Y,w,w*(1.5 if n=='path' else 1),z=.004+.0015*(n!='path'))
    r.smear(N,N.u(4.9),.14,1.0,.35);r.smear(p,x(.9),.14,.7,.35);r.smear(S,S.u(7.35),.14,.7,.35);r.shadows(.03)
    # ---- light
    for y in (2.91,4.39):
        r.light(cx,y,1.33,2850,230,.15,2.3,of='case strip')
    for i,y in enumerate((2.8,5.25,7.92)):
        r.put('pendant',-.86,y,0,3.35,drop=1.02,shade_=RED)
        r.light(-.86,y,2.27,2850,620,.08,5,i==1,of='pendant')
    r.light(-2.35,6.7,1.28,1900,350,.25,3.5,of='oven mouth',color=[1,.52,.2])
    r.light(-1.89,1.52,2.12,5600,720,.55,5,True,of='street daylight')
    r.put('tube_light',-1.3,11.6,0,3.35)
    r.light(-1.3,11.6,3.2,4000,1100,.3,6,of='tube light')
    r.info['spawn'] = dict(x=0,y=1.16,yaw=180)
    r.spot('stand',-2.52,5.36,-90,'staff',does='till')
    r.spot('stand',-2.4,6.22,-180,'staff',does='oven')
    r.spot('stand',-.95,12.2,-180,'staff',does='dough')
    r.spot('stand',-1.02,5.36,90,does='order')
    for y in (4.35,3.4):
        r.spot('stand',-1.02,y,60,does='queue')
    r.act('buy',-1.02,5.36,90,'a slice, a whole pie, a drink',goods=[['cheese slice',3],['pepperoni slice',3.5],['potato slice',4],['yesterday',1.5],['soda',2]])
    r.act('read',-.56,4.05,-90,'the wall of plates')
    r.act('draw',-.56,5.99,-90,'a plate of your own',item='paper plate')
    r.act('read',-.9,8.97,-180,'the note on the bulb')
    r.act('look',-.94,2.54,90,'the reserved slice')
    r.act('take',-2.05,8.36,90,'a drink from the cooler',item='soda')
    r.view('door',(0,1.12,1.64),(-1.45,5.55,1.36),76)
    r.view('counter',(-.49,5.83,1.6),(-1.95,3.86,1.19),76)
    r.view('ledge',(-1.25,6.55,1.62),(.19,3.6,1.5),74)
    r.view('ladder',(-.87,7.27,1.6),(-1.93,9.4,1.43),76)
    return r

if __name__=='__main__':build().save()
