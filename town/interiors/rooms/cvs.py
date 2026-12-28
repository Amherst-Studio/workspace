"""Walk-in CVS. The public building ring sets the threshold and bounds.
The sales floor, product designs, hours, fixtures and stories are imagined.
Run with the town/interiors builder and bake shade with render.py bake cvs.
"""
import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'tex'))
from lib import Room, Mesh, building, frame, Sheet, model
from ink import Pack


RED, DARK, STEEL = '#c01829', '#33383e', '#adb6bd'
WHITE, WARM, OAK = '#ffffff', '#f6f3ec', '#c69c71'
ENTRY = 10.66445247   # metres along surveyed edge 8 from its south end
DOOR = 2.13
HEIGHT = 3.42
AISLES = [
    (-4.95, 'Dental', 'Personal care', ['paste', 'mint', 'brush']),
    (-1.65, 'First aid', 'Travel sizes', ['wrap', 'kit', 'pads']),
    (1.65, 'Sun care', 'Skin care', ['lotion', 'wash', 'soap']),
    (4.95, 'Snacks', 'Breakfast', ['nuts', 'oats', 'bar']),
]


def lettering(draw, pos, words, size, color, width, bold=True):
    """Use the room kit typeface where available, with system equivalents."""
    names = ('/usr/share/fonts/opentype/inter/Inter-Bold.otf',
             '/System/Library/Fonts/Supplemental/Arial Bold.ttf',
             'DejaVuSans-Bold.ttf') if bold else (
             '/usr/share/fonts/opentype/inter/Inter-Medium.otf',
             '/System/Library/Fonts/Supplemental/Arial.ttf', 'DejaVuSans.ttf')
    for name in names:
        try:
            face = ImageFont.truetype(name, size)
            break
        except OSError:
            pass
    else:
        face = ImageFont.load_default(size)
    if face.getlength(words) > width:
        size = max(6, int(size * width / face.getlength(words)))
        face = face.font_variant(size=size) if hasattr(face, 'font_variant') else ImageFont.load_default(size)
    draw.text(pos, words, font=face, fill=color, anchor='mm')


def signs():
    atlas = Pack('sign_cvs', 2048, 1024, back=WARM)
    for name, label, width, bg, ink in [
        ('pharmacy','Pharmacy',800,RED,WHITE),
        ('photo','Photo',420,'#005686',WHITE),
        ('checkout','Checkout',510,RED,WHITE),
        ('pickup','Pick up',345,WHITE,RED),
        ('drop','Drop off',345,WHITE,RED),
        ('cold','Cold drinks',530,'#00878a',WHITE),
        ('exit','EXIT',250,RED,WHITE),
        ('hello','Welcome to CVS',785,WHITE,RED),
        ('ready','Prints ready',510,'#005686',WHITE),
        ('savings','Weekly deals',610,RED,WHITE),
    ]:
        _, draw = atlas.new(name, width, 114, bg)
        lettering(draw,(width//2,52),label,88,ink,width-34)
    for i, (_, name, cat, products) in enumerate(AISLES):
        _, draw = atlas.new(str(i),430,126,WHITE)
        draw.rectangle((0,0,119,126), fill=RED)
        lettering(draw,(59,58),str(i+1),92,WHITE,106)
        lettering(draw,(273,36),name,43,DARK,281)
        lettering(draw,(273,89),cat,34,DARK,282,False)
        for j, key in enumerate(products):
            _, draw = atlas.new(key,232,120,WHITE)
            palette = [('#095995','#3bbdbc','#ecc448'),('#335774','#be2234','#85b1d0'),
                       ('#df9035','#0da8b3','#a784ae'),('#aa4540','#678548','#844979')]
            c = palette[i][j]
            for x in (0,78,156):
                draw.rectangle((x,0,x+75,119),fill=WARM)
                if i==0:
                    draw.rectangle((x,0,x+75,56),fill=c)
                    draw.polygon([(x,45),(x+75,32),(x+75,42),(x,69)],fill='#f9fafc')
                    lettering(draw,(x+38,21),key.title(),19,WHITE,68)
                    for k in range(3):
                        draw.rectangle((x+9,76+k*8,x+51-k*3,79+k*8),fill=c)
                elif i==1:
                    draw.rectangle((x,0,x+75,21),fill=c)
                    draw.polygon([(x+14,30),(x+36,30),(x+62,66),(x+40,66)],fill='#ebbe85')
                    draw.polygon([(x+62,30),(x+40,30),(x+14,66),(x+36,66)],fill='#b68755')
                    lettering(draw,(x+38,83),key.upper(),19,DARK,65)
                elif i==2:
                    draw.rectangle((x,0,x+75,119),fill=c)
                    draw.ellipse((x+16,15,x+58,57),fill=WARM)
                    draw.ellipse((x+22,21,x+52,51),fill=c)
                    lettering(draw,(x+38,77),key.title(),20,WHITE,69)
                else:
                    draw.rectangle((x,0,x+75,119),fill=c)
                    draw.ellipse((x+6,36,x+66,96),fill='#edd6ae')
                    for k in range(10):
                        dx,dy=int(19*math.sin(k*3.6)),int(17*math.cos(k*2.5))
                        draw.ellipse((x+31+dx,63+dy,x+40+dx,69+dy),fill='#a56535')
                    lettering(draw,(x+38,20),key.upper(),19,WHITE,68)
                draw.rectangle((x,102,x+75,119),fill=c)
                draw.rectangle((x+73,0,x+75,119),fill='#8a8985')
    _, draw = atlas.new('register',240,142,'#16384a')
    draw.rectangle((0,0,239,37),fill=RED)
    lettering(draw,(120,17),'CVS',28,WHITE,205)
    for i,x in enumerate((121,77,94,108)):
        draw.rectangle((13,51+14*i,x,55+14*i),fill='#ceebeb')
        draw.rectangle((176,51+14*i,225,55+14*i),fill='#97b6c3')
    lettering(draw,(121,122),'Thank you',17,WHITE,185)
    for i,price in enumerate(('2 for $6','$4.99','25% off','2 for $4')):
        _, draw=atlas.new('deal'+str(i),206,115,'#f4ca4b')
        draw.rectangle((0,0,205,40),fill=RED)
        lettering(draw,(103,18),'ExtraCare',29,WHITE,180)
        lettering(draw,(103,75),price,48,DARK,183)
    _, draw=atlas.new('redheart',230,134,WHITE)
    draw.polygon([(115,119),(59,65),(59,36),(79,16),(101,16),(115,31),
                  (129,16),(151,16),(171,36),(171,65)],fill=RED)
    _, draw=atlas.new('rewards',452,126,RED)
    lettering(draw,(226,36),'ExtraCare',53,WHITE,420)
    lettering(draw,(226,94),'Join here and save',32,WHITE,417,False)
    _, draw = atlas.new('tags',512,48,STEEL)
    for x in range(0,512,64):
        draw.rectangle((x,0,x+57,47),fill=WHITE)
        lettering(draw,(x+27,12),'SAVE',13,RED,53)
        lettering(draw,(x+27,32),['1.99','3.49','4.99','6.29'][(x//64)%4],19,DARK,48)
    _, draw = atlas.new('prints',520,146,'#dcdad5')
    for i, sky in enumerate(['#e2ba91','#86cfea','#e78369']):
        x=9+i*171
        draw.rectangle((x,9,x+159,137),fill=WHITE)
        draw.rectangle((x+6,15,x+153,122),fill=sky)
        draw.ellipse((x+90,24,x+117,51),fill='#ffeabc')
        draw.polygon([(x+6,92),(x+60,46+i*5),(x+108,86),(x+153,58),(x+153,122),(x+6,122)],fill='#526e7c')
        draw.polygon([(x+6,87),(x+81,104),(x+153,86),(x+153,122),(x+6,122)],fill='#20464d')
    atlas.save()


def placard(room, key, x, y, z, width, height, angle=0, suspended=False):
    """Front faces the door at angle zero. Both faces readable over the aisle."""
    m = Mesh()
    m.box(-width/2,width/2,-.025,.025,-height/2,height/2,'paint',STEEL,'fb' if suspended else 'f')
    face = Mesh()
    face.quad(-width/2,width/2,-height/2,height/2,-.025,'sign',WHITE,Sheet('sign')[key])
    m.add(face)
    if suspended:
        m.add(face,yaw=180)
        for u in (-.36*width,.36*width):
            m.box(u-.007,u+.007,-.007,.007,height/2,HEIGHT-z,'metal',DARK,'du')
    room.m.add(m,(x,y,z),angle)


def display(bank, length, products, atlas, rng):
    """Vary stock depth, height and runs of matching packages on each shelf."""
    for level in range(5):
        z = .115+level*.31
        front = -.455+.016*level
        bank.box(-length/2,length/2,front,-.02,z-.024,z,'paint',WARM,'b')
        segments = round(length/.48)
        for i in range(segments):
            x = -length/2 + i*length/segments + .009
            right = x+length/segments-.018
            bank.quad(x,right,z-.027,z+.007,front-.003,'sign',WHITE,atlas['tags'])
            if rng.random() < .07:
                continue
            y = front+rng.choice((.022,.038,.045,.071,.14))
            h = z+rng.choice((.164,.196,.214,.25,.277))
            bank.box(x,right,y,-.05,z,h,'paint',WARM,'dfb')
            bank.quad(x,right,z,h,y,'sign',WHITE,atlas[rng.choice(products)])


def endcap(room, x, y, items, atlas, number, yaw):
    """Merchandise the ends without exceeding the fixture collision box."""
    m=Mesh()
    m.box(-.447,.447,-.275,0,0,.095,'paint',DARK,'du')
    palette=['#1b6992','#977f68','#009a9d','#a95327']
    for k in range(4):
        z=.118+k*.312
        m.box(-.445,.445,-.293,0,z-.023,z,'paint',WARM,'b')
        m.quad(-.437,.437,z-.023,z+.01,-.297,'sign',WHITE,atlas['tags'])
        if k==2 or number==2 and k==1:
            for i in range(-3,4):
                u=i*.117
                top=z+.157+.024*((number+i)%3)
                m.tube((u,-.207,z),(u,-.207,top),.049,.049,8,'gloss',WARM,'b')
                m.tube((u,-.207,top),(u,-.207,top+.031),.035,.035,8,'gloss',palette[number],'b')
                m.tube((u,-.207,z+.02),(u,-.207,top-.036),.05,.05,8,'paint',palette[number],'')
        else:
            for i in (0,1):
                u=-.427+.436*i
                depth=-.264+.03*((k+i)%2)
                m.box(u,u+.414,depth,0,z,z+.235,'paint',WHITE,'fbd')
                m.quad(u,u+.414,z,z+.235,depth,'sign',WHITE,atlas[items[(k+i+number)%3]])
    m.box(-.444,.444,-.067,0,1.296,1.635,'paint',RED,'bf')
    m.quad(-.444,.444,1.296,1.635,-.068,'sign',WHITE,atlas['savings'])
    m.box(-.234,.234,-.323,-.3,.696,.941,'paint',WHITE,'f')
    m.quad(-.234,.234,.696,.941,-.324,'sign',WHITE,atlas['deal'+str(number)])
    room.m.add(m,(x,y,.0),yaw)


def shelf(room, x, y, length, products, rng, atlas, double=True, angle=90, number=0):
    full=length
    if double:
        length=full-.69
        for side in (-1,1):
            endcap(room,x,y+(length/2+.016)*side,products,atlas,number,0 if side<0 else 180)
    bank = Mesh()
    bank.box(-length/2,length/2,-.02,.02,.085,1.63,'paint','#d4d2ca','d')
    bank.box(-length/2,length/2,-.42,.42 if double else .02,0,.09,'paint',DARK,'du')
    for side in range(2 if double else 1):
        face = Mesh()
        display(face,length,products,atlas,rng)
        for i in range(1,round(length/1.2)):
            a = -length/2 + i*length/round(length/1.2)
            face.box(a-.021,a+.021,-.046,-.02,.11,1.63,'metal',STEEL,'db')
        bank.add(face,yaw=side*180)
    for end in (-length/2,length/2):
        bank.box(end-.015,end+.015,-.44,.44 if double else .02,0,1.635,'paint','#e3e1db','d')
    room.m.add(bank,(x,y,0),angle)
    dx = .46 if double else .24
    shift = 0 if double else .22*(1 if angle==90 else -1)
    room.block(x+shift-dx,x+shift+dx,y-full/2-.015,y+full/2+.015,0,1.64,'display')


def ceiling(room):
    m = room.m
    for i in range(-6,7):
        x=i*1.2
        m.box(x-.015,x+.015,.25,17.4,3.395,3.42,'paint','#b6b6b3','u')
    for i in range(1,15):
        y=.25+i*1.2
        m.box(-8,8,y-.014,y+.014,3.386,3.414,'paint','#b6b6b3','u')
    for j in range(6):
        y=2.05+j*2.4
        for i in (-5,-2,1,4):
            x=(i+.5)*1.2
            m.box(x-.53,x+.53,y-.26,y+.26,3.345,3.409,'metal',STEEL,'u')
            for sep in (-.11,.11):
                m.box(x-.48,x+.48,y+sep-.088,y+sep+.088,3.327,3.345,'glow','#fff9ec','u')
        x=.6
        m.box(x-.32,x+.32,y-.27,y+.27,3.371,3.413,'paint','#caccc8','u')
        for i in range(-4,5):
            m.box(x-.243,x+.243,y+i*.05-.01,y+i*.05+.01,3.365,3.371,'metal','#626461','u')
    for x in (-3.7,3.7):
        for j,y in enumerate((2.5,6.95,11.25,15.6)):
            room.light(x,y,3.12,4300,1730,.55,7.7,(x<0 and j==1) or (x>0 and j==3),of='ceiling panels')


def vestibule(room):
    m=room.m
    room.put('mat',0,1.47,w=2.55,d=1.88,color='#535861')
    for side in (-1,1):
        x=side*1.71
        for y in (.31,1.45,2.59):
            m.box(x-.041,x+.041,y-.034,y+.034,0,2.58,'metal',STEEL,'du')
        for z in (.08,.96,2.52):
            m.box(x-.048,x+.048,.25,2.64,z-.035,z+.035,'metal',STEEL)
        pane=Mesh()
        pane.quad(-1.14,1.14,.115,2.48,0,'pane','#dae4ed')
        for angle in (-90,90):
            m.add(pane,(x,1.45,0),angle)
        room.block(x-.05,x+.05,.25,2.64,0,2.58,'vestibule side')
        # Security pedestals inside the store leave the whole doorway unobstructed.
        x=side*1.28
        m.box(x-.06,x+.06,2.68,3.04,0,.16,'paint',DARK,'d')
        m.box(x-.036,x+.036,2.72,3.0,.16,1.43,'gloss',WHITE,'d')
        m.box(x-.045,x+.045,2.7,3.02,1.425,1.445,'glow','#8cccc1')
        room.block(x-.06,x+.06,2.68,3.04,0,1.45,'entry sensor')
    m.box(-1.77,1.77,2.52,2.65,2.45,2.81,'metal',STEEL)
    placard(room,'hello',0,2.48,2.63,2.31,.314)
    placard(room,'exit',0,2.69,2.63,.62,.29,180)


def pharmacy(room):
    m=room.m
    for x in (-2.03,2.03):
        room.put('counter',x,14.82,L=3.99,d=.75,h=1.02,body='#d3c9bc',top='#f5f3f0',stone=True)
        room.put('till',x,14.77,z=1.02)
        placard(room,'pickup' if x<0 else 'drop',x,14.36,.64,1.07,.35)
        m.box(x-1.936,x+1.936,14.42,14.44,.2,.26,'paint',RED)
        terminal(room,x-.61,14.89,1.02,0)
        # Frosted screens separate the two waiting positions.
        m.box(x+.84,x+.875,14.55,15.1,1.02,1.6,'pane','#c9d8e0')
        m.box(x+.818,x+.897,14.53,15.12,1.6,1.625,'metal',STEEL)
    m.box(-4.1,4.1,14.37,15.45,2.375,HEIGHT,'paint',RED,'u')
    placard(room,'pharmacy',0,14.332,2.87,4.42,.653)
    for i in (-1,1):
        u=i*4.14
        end=16.16 if i==1 else 17.395
        m.box(u-.08,u+.08,14.43,end,0,2.375,'paint','#f3f1ea','du')
        room.block(u-.08,u+.08,14.43,end,0,2.375,'dispensary side')
    # Recessed cubbies along the back wall. No patient or health information.
    m.box(-4,4,17.33,17.39,0,2.65,'paint','#727b83','b')
    for i in range(-9,10):
        u=i*.409
        m.box(u-.015,u+.015,16.94,17.33,.59,2.39,'paint',WARM,'b')
    for j in range(6):
        z=.55+j*.36
        m.box(-3.89,3.89,16.93,17.33,z,z+.035,'paint',WARM,'b')
        if j==5:
            break
        for i in range(-9,9):
            u=i*.409
            if (i+j*3)%7:
                m.box(u+.047,u+.365,16.955,17.275,z+.035,z+.225,'paint',['#a1bcc3','#d5cbc4','#d8e0dc'][(i+j)%3],'db')
                m.quad(u+.11,u+.298,z+.09,z+.151,16.95,'paint',WHITE)
    room.block(-3.89,3.89,16.93,17.39,0,2.65,'prescription storage')
    room.spot('stand',-2,15.88,0,'staff',does='pickup')
    room.act('read',-2,13.8,180,'read the pickup note')
    room.story('A paper bag waits on the counter. Someone drew a smile on the fold and wrote “Feel better soon.”',-2,14.8,1.11)
    m.box(-2.85,-2.63,14.61,14.75,1.02,1.34,'paint','#c49c6c','d')
    m.box(-2.86,-2.62,14.595,14.76,1.31,1.36,'paint','#d1b188')


def terminal(room, x, y, z, angle, photo=False):
    m=Mesh()
    m.box(-.118,.118,-.09,.085,0,.026,'metal',DARK,'d',.005)
    m.box(-.034,.034,-.022,.023,.026,.28,'metal',DARK,'ud')
    m.box(-.26,.26,-.072,-.022,.13,.446,'paint',DARK,'',.008)
    atlas=Sheet('sign')
    m.quad(-.244,.244,.145,.43,-.075,'sign',WHITE,atlas['register'])
    if photo:
        m.quad(-.235,.235,.19,.391,-.079,'sign',WHITE,atlas['prints'])
    m.box(-.179,.179,-.229,-.101,0,.022,'paint',DARK,'d')
    for i in range(3):
        m.box(-.16,.16,-.217+i*.034,-.192+i*.034,.022,.029,'paint','#727579','d')
    room.m.add(m,(x,y,z),angle)


def photo_desk(room):
    m=room.m
    for x in (-6.44,-5.31):
        terminal(room,x,2.73,.97,180,True)
    m.box(-4.75,-3.74,2.41,3,.97,1.51,'paint','#34404c','d',.021)
    m.box(-4.69,-3.8,2.48,2.94,1.51,1.57,'paint',STEEL,'d',.011)
    m.box(-4.64,-3.87,3,3.045,1.19,1.34,'paint',DARK,'b')
    for i in range(4):
        m.flat(-4.44+i*.014,-4.15+i*.014,3.03,3.185,1.2+i*.005,'sign',WHITE,Sheet('sign')['prints'],180)
    placard(room,'ready',-4.245,3.031,1.414,.546,.116,180)
    placard(room,'prints',-7.955,2.56,1.89,3.53,1.03,90)
    placard(room,'photo',-7.952,2.56,2.84,1.88,.507,90)


def checkout(room):
    room.put('counter',5.32,2.72,180,L=3.72,d=.81,h=.96,body=RED,top='#ebe8d9')
    room.m.add(model('till')['mesh'],(4.12,2.74,.96),180)
    room.m.box(4.89,6.77,2.415,3.026,.962,.981,'paint',DARK,'d')
    for x in (4.94,6.72):
        room.m.box(x-.018,x+.018,2.414,3.027,.981,1.002,'metal',STEEL,'d')
    placard(room,'checkout',5.32,2.72,2.64,2.58,.58,180,True)
    terminal(room,4.56,2.82,.96,180)
    placard(room,'rewards',7.953,2.84,2.34,3.23,.911,-90)
    placard(room,'redheart',5.04,3.184,.54,.98,.57,180)
    # Flush promotional strips leave the narrow staff passage clear.
    for n in range(4):
        placard(room,'deal'+str(n),7.953,1.6+n*.814,1.54,.745,.418,-90)
    # A recognizably long receipt, curling over the front of the counter.
    m=room.m
    m.box(3.69,3.84,2.8,3.025,.96,1.12,'paint',DARK,'d',.012)
    m.box(3.72,3.81,2.969,3.18,1.081,1.084,'paint',WHITE)
    m.box(3.72,3.81,3.179,3.183,.17,1.083,'paint',WHITE)
    for i in range(58):
        z=.19+i*.014
        if i%8:
            m.box(3.728,3.794-(i%4)*.006,3.183,3.185,z,z+.004,'paint','#606268','fdulr')
    room.story('The receipt reaches almost to the floor. Only the first line is a purchase. Everything below it is coupons.',3.76,3.18,.72)
    room.act('look',3.94,3.78,0,'inspect the receipt')
    room.spot('stand',4.81,1.99,180,'staff',does='till')
    room.spot('stand',6.28,3.83,0,does='order')


def build():
    signs()
    b=building('toa-9718')
    a,c=b['ring'][8:10]
    length=math.dist(a,c)
    ux,uy=(c[0]-a[0])/length,(c[1]-a[1])/length
    heading=math.degrees(math.atan2(-uy,ux))%360
    origin,_=frame(b,(a[0]+ENTRY*ux,a[1]+ENTRY*uy),heading)
    r=Room('cvs','CVS','toa-9718',origin,round(heading,5),
           [(-8,.25),(8,.25),(8,17.4),(-8,17.4)],HEIGHT,floor=.10,seed=818,kind='shop',
           sign='CVS',sound='Refrigerator fans and the sliding door',hours=[[0,24]],
           access=dict(way='fade',why='The entrance follows the surveyed east wall. The interior is a game interpretation.'),
           wear=.32,sun=106)
    r.info['door']=dict(width=DOOR,height=2.35,wall=.25)
    r.info['spawn']=dict(x=0,y=1.27,yaw=180)
    front=r.wall(0,.25)
    r.door(front,front.u(0),DOOR,2.69,'glass',.25,STEEL,DARK,2,transom=.34)
    for x in (-5.67,-2.79,2.79,5.67):
        r.window(front,front.u(x),2.65,.57,2.69,.21,(1,1),STEEL,stool=.075)
    r.shell(('plaster','#f3f0e7'),('tile','#e4e2db'),('plaster','#edeee9'),(DARK,.14),cell=.98)
    vestibule(r)
    ceiling(r)
    checkout(r)
    pharmacy(r)
    atlas=Sheet('sign')
    rng=random.Random(818)
    for i,(x,_,_,items) in enumerate(AISLES):
        shelf(r,x,8.62,6.75,items,rng,atlas,number=i)
        placard(r,str(i),x,5.64,2.47,1.61,.472,suspended=True)
        placard(r,str(i),x,11.61,2.47,1.61,.472,180,True)
        r.spot('stand',x+.99,8.97,90,does='browse')
    for x,angle,items in ((-7.94,90,AISLES[0][-1]),(7.94,-90,AISLES[3][-1])):
        shelf(r,x,8.66,6.68,items,rng,atlas,False,angle)
    for y,seed in ((13.7,1),(14.44,2),(15.18,1),(15.92,2)):
        r.put('cooler',7.65,y,-90,seed=seed,color='#255473')
    placard(r,'cold',7.89,14.81,2.26,2.37,.509,-90)
    r.put('counter',-5.31,2.71,180,L=3.8,d=.77,h=.97,body='#3e647c',top=WARM)
    photo_desk(r)
    placard(r,'photo',-5.31,2.71,2.65,1.9,.516,180,True)
    placard(r,'prints',-5.32,3.138,.58,2.16,.61,180)
    r.story('Three prints of the Holyoke Range. The same little cloud hangs over the peaks in every picture.',-5.3,3.14,.64)
    r.act('look',-5.3,3.82,0,'look at the sample prints')
    r.act('talk',4.94,3.59,0,'talk to the cashier')
    r.shadows()
    r.view('door',(0,1.34,1.65),(0,12.6,1.63),80)
    r.view('checkout',(.42,4.47,1.58),(4.46,2.22,1.32),76)
    r.view('aisle',(-.36,6.19,1.54),(1.42,10.34,1.14),77)
    r.view('pharmacy',(.72,10.72,1.65),(-.82,14.43,1.76),78)
    return r


if __name__=='__main__':
    build().save()
