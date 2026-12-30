"""Walk-in CVS. The public building ring sets the threshold and bounds.
Permit B20210441 specifies two rear automatic biparting sets. Their position,
the stockroom boundary, windows, layout, merchandise, stories and hours are
inferred. Amherst gallery and lighting brief inform finishes and departments.
Run with the town/interiors builder and bake shade with render.py bake cvs.
"""
import math
import random
import sys
from pathlib import Path

from PIL import ImageFont
from shapely.geometry import LineString, Polygon, box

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
# Rows run across the main spine. Aisle 20 has its own stepped card fixture.
AISLES = [
    ('Dental', 'Personal care', 'paste mint brush'),
    ('First aid', 'Travel sizes', 'wrap kit pads'),
    ('Sun care', 'Skin care', 'lotion wash soap'),
    ('Snacks', 'Breakfast', 'nuts oats bar'),
    ('Candy', 'Chocolate', 'toffee fudge cocoa'),
    ('Beverages', 'Drink mixes', 'tea juice fizz'),
    ('School', 'Desk supplies', 'pens clips notes'),
    ('Hair care', 'Styling', 'gel curl hair'),
    ('Shaving', 'Grooming', 'foam blade balm'),
    ('Beauty', 'Cosmetics', 'lip nails eyes'),
    ('Baby', 'Wipes', 'wipes bibs baby'),
    ('Laundry', 'Cleaning', 'pods suds rinse'),
    ('Kitchen', 'Storage', 'foil bags cups'),
    ('Batteries', 'Electronics', 'AAA cell cable'),
    ('Allergy', 'Sinus', 'nasal mist sinus'),
    ('Pain relief', 'Hot and cold', 'heat cold patch'),
    ('Vitamins', 'Supplements', 'zinc iron daily'),
    ('Eye care', 'Contacts', 'drops lens saline'),
    ('Gift wrap', 'Party', 'bows tape party'),
    ('Greeting cards', 'Birthdays', ''),
]
MAROON = '#77233e'
YELLOW = '#f8bc25'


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
    atlas = Pack('sign_cvs', 2048, 2048, back=WARM)
    for name, label, width, bg, ink in [
        ('pharmacy','Pharmacy',800,RED,WHITE),
        ('photo','Photo',420,YELLOW,DARK),
        ('atm','ATM',300,'#184461',WHITE),
        ('cash','Insert card',420,'#1a6477',WHITE),
        ('local','AMHERST',520,MAROON,WHITE),
        ('rx','<   Pharmacy',580,RED,WHITE),
        ('consult','Consultation',640,DARK,WHITE),
        ('water','Water & sports drinks',800,'#225573',WHITE),
        ('health','Health essentials',730,RED,WHITE),
        ('auto','AUTOMATIC DOOR',640,YELLOW,DARK),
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
    for i, (name, cat, products) in enumerate(AISLES):
        _, draw = atlas.new(str(i),540,126,DARK)
        draw.ellipse((209,2,331,124),fill=RED)
        lettering(draw,(270,58),str(i+1),78,WHITE,104)
        lettering(draw,(105,60),name,32,WHITE,190)
        lettering(draw,(435,60),cat,30,WHITE,190,False)
        for j, key in enumerate(products.split()):
            _, draw = atlas.new(key,232,120,WHITE)
            palette = [('#095995','#3bbdbc','#ecc448'),('#335774','#be2234','#85b1d0'),
                       ('#df9035','#0da8b3','#a784ae'),('#aa4540','#678548','#844979')]
            c = palette[i%4][j]
            for x in (0,78,156):
                draw.rectangle((x,0,x+75,119),fill=WARM)
                if i==0 or i>=4 and i%2==0:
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
                elif i==2 or i>=7:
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
    _, draw = atlas.new('tags',512,48,YELLOW)
    for x in range(0,512,64):
        draw.rectangle((x,0,x+49,47),fill=WHITE)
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
    for i, words in enumerate(('Happy Birthday', 'Thank you', 'Congrats', 'Miss you')):
        _, draw = atlas.new('card'+str(i),144,186,('#fde2c4','#ebdff8','#c7e6ee','#ffd7df')[i])
        lettering(draw,(72,28),words,24,MAROON,132)
        for x,y,c in ((36,94,RED),(102,89,'#239697'),(70,73,YELLOW)):
            draw.line((x,y,72,167),fill=DARK,width=2)
            draw.ellipse((x-21,y-25,x+21,y+25),fill=c)
    # Draw a full row behind each glass door instead of revolving each bottle.
    for i,(label,body,band) in enumerate((
            ('SPRING','#82b7ce','#23527d'),('FIZZ','#603325',RED),
            ('CITRUS','#e7b640','#286443'),('SPORT','#5ba6c4','#dd5b27'))):
        _,draw=atlas.new('drink'+str(i),384,164,'#253641')
        for j in range(8):
            x=24+j*48
            y=9+(j%3)*3
            draw.polygon([(x-19,159),(x-19,65),(x-8,y+21),(x-8,y),
                          (x+8,y),(x+8,y+21),(x+19,65),(x+19,159)],fill=body)
            draw.rectangle((x-10,y,x+10,y+12),fill=band)
            draw.rectangle((x-19,77,x+19,127),fill=band)
            lettering(draw,(x,99),label,12,WHITE,35)
            draw.line((x-14,61,x-14,73),fill=WHITE,width=3)
            draw.line((x-14,131,x-14,151),fill=WHITE,width=2)
    atlas.save()


def cooler(room,x,y,angle,seed,atlas):
    """Recess the illustrated stock behind the glazing and raised door pulls."""
    m=Mesh()
    m.box(-.36,.36,-.31,.31,0,1.85,'gloss','#255473','df')
    for a,b in ((-.36,-.325),(.325,.36)):
        m.box(a,b,-.31,-.22,.22,1.63,'metal',STEEL,'dub')
    for low,high in ((0,.22),(1.63,1.85)):
        m.box(-.36,.36,-.31,-.22,low,high,'paint','#255473','b')
    for row in range(4):
        z=.22+row*.3525
        m.box(-.325,.325,-.295,-.22,z,z+.022,'metal',STEEL,'lrb')
        m.quad(-.325,.325,z+.022,z+.3525,-.225,'sign',WHITE,
               atlas['drink'+str((row+seed)%4)])
    m.quad(-.325,.325,.22,1.63,-.302,'pane','#e4ecea')
    m.quad(-.324,-.306,.23,1.62,-.303,'glow',WHITE)
    m.box(.263,.289,-.348,-.311,.78,1.25,'chrome',STEEL,'b')
    room.m.add(m,(x,y,0),angle)
    if angle==-90:
        room.block(x-.35,x+.31,y-.36,y+.36,0,1.85,'cooler')
    else:
        room.block(x-.36,x+.36,y-.35,y+.31,0,1.85,'cooler')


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
    """One stock depth per tier. Shared tops hide the package interiors."""
    count=round(length/.6)
    a,b=-length/2,length/2
    for level in range(5):
        z=.115+level*.31
        front=-.455+.016*level
        y=front+rng.choice((.022,.038,.045,.071,.11))
        top=z+rng.choice((.164,.196,.214,.25,.277))
        bank.box(a,b,front,-.02,z-.027,z,'paint',WARM,'lrfb')
        bank.flat(a,b,y,-.02,top,'paint',WARM)
        for i in range(count):
            x=a+i*length/count
            right=a+(i+1)*length/count
            bank.quad(x,right,z,top,y,'sign',WHITE,atlas[rng.choice(products)])
            if level and (level+i)%4==1:
                bank.quad(x+.03,x+.206,z-.095,z+.005,front-.005,
                          'sign',WHITE,atlas['deal'+str(i%4)])
        for i in range(5):
            bank.quad(a+i*length/5,a+(i+1)*length/5,z-.027,z,front,
                      'sign',WHITE,atlas['tags'])


def endcap(room,x,y,items,atlas,number,yaw):
    """Keep the apron, two product facings per tier and projecting sale tag."""
    m=Mesh()
    m.box(-.447,.447,-.275,0,0,.095,'paint',DARK,'dub')
    for k in range(4):
        z=.118+k*.312
        depth=-.264+.03*(k%2)
        m.box(-.445,.445,-.293,0,z-.023,z,'paint',WARM,'bf')
        m.quad(-.445,.445,z-.023,z,-.293,'sign',WHITE,atlas['tags'])
        # Reserve individual bottles for the eye-level feature on selected ends.
        if k==3 and yaw==0 and number==2:
            for i in range(-3,4):
                u=i*.117
                top=z+.157+.024*((number+i)%3)
                m.tube((u,-.207,z),(u,-.207,top),.049,.049,8,'gloss',WARM,'b')
                m.tube((u,-.207,top),(u,-.207,top+.031),.035,.035,8,'gloss','#009a9d','b')
                m.tube((u,-.207,z+.02),(u,-.207,top-.036),.05,.05,8,'paint','#009a9d','')
            continue
        m.box(-.427,.427,depth,0,z,z+.235,'paint',WARM,'fbd')
        for i in (0,1):
            u=-.427+.427*i
            m.quad(u,u+.427,z,z+.235,depth,'sign',WHITE,atlas[items[(k+i+number)%3]])
    m.box(-.444,.444,-.067,0,1.296,1.635,'paint',RED,'bf')
    m.quad(-.444,.444,1.296,1.635,-.068,'sign',WHITE,atlas['savings'])
    m.box(-.234,.234,-.323,-.29,.696,.941,'paint',WHITE,'f')
    m.quad(-.234,.234,.696,.941,-.324,'sign',WHITE,atlas['deal'+str(number)])
    room.m.add(m,(x,y,0),yaw)


def shelf(room, x, y, length, products, rng, atlas, number):
    full=length
    length=full-.69
    for side in (-1,1):
        endcap(room,x,y+(length/2+.016)*side,products,atlas,number%4,0 if side<0 else 180)
    bank = Mesh()
    bank.box(-length/2,length/2,-.02,.02,.085,1.63,'paint','#d4d2ca','d')
    bank.box(-length/2,length/2,-.42,.42,0,.09,'paint',DARK,'du')
    for side in range(2):
        face = Mesh()
        display(face,length,products,atlas,rng)
        for i in range(1,round(length/1.2)):
            a = -length/2 + i*length/round(length/1.2)
            face.box(a-.021,a+.021,-.046,-.02,.11,1.63,'metal',STEEL,'db')
        bank.add(face,yaw=side*180)
    for end in (-length/2,length/2):
        bank.box(end-.015,end+.015,-.44,.44,0,1.635,'paint','#e3e1db','d')
    room.m.add(bank,(x,y,0),90)
    room.block(x-.46,x+.46,y-full/2-.015,y+full/2+.015,0,1.64,'display')


def ceiling(room):
    """Clip the T-bars to the actual wall returns, including the angled wing."""
    m=room.m
    inset=room.poly.buffer(-.022)
    for i in range(-16,11):
        x=1.2*i
        for j in range(47):
            y=.25+j*1.2
            if not inset.contains(box(x+.05,y+.04,x+1.15,y+.56)):
                continue
            if i%3==1 and j%2==1:
                m.box(x+.06,x+1.14,y+.05,y+.55,3.35,3.42,'paint',STEEL,'u')
                for v in (.18,.42):
                    m.box(x+.09,x+1.11,y+v-.104,y+v+.104,3.349,3.35,
                          'glow','#fffdf2','ulrfb')
            elif i%6==2 and j%6==2:
                m.box(x+.34,x+.86,y+.04,y+.56,3.37,3.42,'paint',WARM,'u')
                for k in range(8):
                    v=y+.08+k*.06
                    m.box(x+.38,x+.82,v,v+.026,3.369,3.37,'metal',DARK,'ulrfb')
    for vertical,count in ((True,27),(False,94)):
        for i in range(count):
            u=-19.2+i*1.2 if vertical else .25+i*.6
            line=[(u,0),(u,57)] if vertical else [(-21,u),(14,u)]
            cut=inset.intersection(LineString(line))
            for run in getattr(cut,'geoms',[cut]):
                if run.length>.03:
                    a,b,c,d=run.bounds
                    m.box(a-.012,c+.012,b-.012,d+.012,3.393 if vertical else 3.389,
                          HEIGHT,'paint','#ccc8bb','u')
    for x,y in ((-5,5),(6,5),(-5,17),(6,17),(-6,29),(6,29),(-8,38),(-10,47)):
        room.light(x,y,3.14,4300,4400,.85,10.5,y==47 or (x==6 and y==5),
                   of='fluorescent bank')
    for x in (-5.6,5.6):
        for y in (4.8,13.7,23.3,32.9):
            m.box(x-.16,x+.16,y-.16,y+.16,.17,HEIGHT,'paint','#f3e9d1','du')
            for z,h,color in ((0,.17,DARK),(3.22,.14,WARM)):
                m.box(x-.19,x+.19,y-.19,y+.19,z,z+h,'paint',color)
            room.block(x-.19,x+.19,y-.19,y+.19,0,HEIGHT,'column')
    for x in (-1.23,1.23):
        m.box(x-.19,x+.19,2.7,33.9,0,.0015,'weave','#5d6061','d')
    m.box(-12.9,-1.42,32.2,33.6,0,.0015,'weave','#5d6061','d')


def rear(room):
    """B20210441. Show inner sliders parked and outer pair shut at the ring.
    Only the surveyed street portal connects to gameplay outside.
    """
    green='#205548'
    m=room.m
    x=2.2
    near,far=34.3,37.32
    room.put('mat',x,35.82,w=3.98,d=2.84,color='#4b5453')
    for side in (-1,1):
        u=x+side*2.25
        m.box(u-.049,u+.049,near+.06,far-.08,0,2.56,'pane','#bad6d1')
        for z in (.08,1.02,2.43):
            m.box(u-.064,u+.064,near+.06,far-.08,z,z+.07,'paint',green)
        room.block(u-.065,u+.065,near+.06,far-.08,0,2.56,'vestibule return')
    for y in (near,far):
        m.box(x-2.32,x+2.32,y-.12,y+.12,2.26,2.57,'paint',green)
        m.box(x-.16,x+.16,y-.17,y-.12,2.32,2.41,'gloss',DARK)
        m.box(x-.025,x+.025,y-.18,y-.17,2.34,2.37,'glow','#74dd87')
        m.box(x-.22,x+.22,y-.134,y-.07,2.56,2.85,'paint',green)
        placard(room,'exit',x,y-.158,2.78,.81,.36)
        for side in (-1,1):
            for moving in (False,True):
                offset=1.68 if not moving else (1.59 if y==near else .56)
                u=x+side*offset
                v=y+(.04 if not moving else -.04)
                m.box(u-.51,u+.51,v-.012,v+.012,.15,2.18,'pane','#adc9c9')
                for edge in (u-.535,u+.535):
                    m.box(edge-.025,edge+.025,v-.034,v+.034,0,2.26,'paint',green,'du')
                for z,h in ((0,.15),(1,.065),(2.18,.08)):
                    m.box(u-.51,u+.51,v-.033,v+.033,z,z+h,'paint',green,'lr')
                if moving:
                    placard(room,'auto',u,v-.042,1.26,.65,.115)
            a,b=sorted((x+side*(.0 if y==far else 1.03),x+side*2.32))
            room.block(a,b,y-.08,y+.06,0,2.26,'automatic door')
    m.box(x-2.32,x+2.32,near,far,2.57,2.62,'paint',WARM)
    m.box(x-.61,x+.61,35.52,36.1,2.54,2.57,'glow',WHITE,'u')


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
    """Pickup and drop-off share a work aisle with a staff opening at right."""
    m=Mesh()
    cx,cy=-10,32.5
    for x in (-2.03,2.03):
        room.put('counter',cx+x,cy+14.82,L=3.99,d=.75,h=1.02,body='#d3c9bc',top='#f5f3f0',stone=True)
        room.put('till',cx+x,cy+14.77,z=1.02)
        placard(room,'pickup' if x<0 else 'drop',cx+x,cy+14.36,.64,1.07,.35)
        m.box(x-1.936,x+1.936,14.42,14.44,.2,.26,'paint',RED)
        terminal(room,cx+x-.61,cy+14.89,1.02,0)
        # Frosted screens separate the two waiting positions.
        m.box(x+.84,x+.875,14.55,15.1,1.02,1.6,'pane','#c9d8e0')
        m.box(x+.818,x+.897,14.53,15.12,1.6,1.625,'metal',STEEL)
    m.box(-4.1,4.1,14.37,15.45,2.375,HEIGHT,'paint',RED,'u')
    placard(room,'pharmacy',cx,cy+14.332,2.87,4.42,.653)
    for i in (-1,1):
        u=i*4.14
        end=15.57 if i==1 else 17.395
        m.box(u-.08,u+.08,14.43,end,0,2.375,'paint','#f3f1ea','du')
        room.block(cx+u-.08,cx+u+.08,cy+14.43,cy+end,0,2.375,'dispensary side')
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
    room.block(cx-4,cx+4,cy+16.93,cy+17.39,0,2.65,'prescription storage')
    room.spot('stand',cx-2,cy+16.05,0,'staff',does='pickup')
    room.act('read',cx-2,cy+13.8,180,'read the pickup note')
    room.story('A paper bag waits on the counter. Someone drew a smile on the fold and wrote “Feel better soon.”',cx-2,cy+14.8,1.11)
    m.box(-2.85,-2.63,14.61,14.75,1.02,1.34,'paint','#c49c6c','d')
    m.box(-2.86,-2.62,14.595,14.76,1.31,1.36,'paint','#d1b188')
    room.m.add(m,(cx,cy,0))
    # Close off the tapered service space against the sloping west wall.
    boundary=room.poly.intersection(box(-21,49.91,0,50.03))
    room.m.prism(list(boundary.exterior.coords)[:-1][::-1],0,HEIGHT,'plaster',WARM,'du')
    left,front,right,back=boundary.bounds
    room.block(left,right,front,back,0,HEIGHT,'stockroom')
    room.put('counter',-16,47.36,L=2.5,d=.72,h=.94,body=OAK)
    placard(room,'consult',-16,47.2,2.48,2.12,.39,suspended=True)
    room.put('bench',-3.37,44.6,-90,L=2.3,wood=OAK,cushion=MAROON)
    room.put('bench',-3.37,41.6,-90,L=2.3,wood=OAK,cushion=MAROON)
    room.spot('stand',cx+2,cy+13.7,180,does='drop off')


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
    placard(room,'prints',-10.37,2.56,1.89,3.53,1.03,90)
    placard(room,'photo',-10.37,2.56,2.84,1.88,.507,90)


def checkout(room):
    room.put('counter',5.32,2.72,180,L=3.72,d=.81,h=.96,body=OAK,top='#ebe8d9')
    room.m.add(model('till')['mesh'],(4.12,2.74,.96),180)
    room.m.box(4.89,6.77,2.415,3.026,.962,.981,'paint',DARK,'d')
    for x in (4.94,6.72):
        room.m.box(x-.018,x+.018,2.414,3.027,.981,1.002,'metal',STEEL,'d')
    placard(room,'checkout',5.32,2.72,2.64,2.58,.58,180,True)
    terminal(room,4.56,2.82,.96,180)
    placard(room,'rewards',12.71,2.84,2.34,3.23,.911,-90)
    placard(room,'redheart',5.04,3.184,.54,.98,.57,180)
    # Weekly offers along the wall beside the apparel display.
    for n in range(4):
        placard(room,'deal'+str(n),12.71,1.6+n*.814,1.54,.745,.418,-90)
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
    room.spot('stand',4.38,1.54,180,'staff',does='till')
    room.spot('stand',5.95,4.02,0,does='order')


def greeting_cards(room,x,y,atlas):
    """Stepped pockets, with the envelopes showing above the back row."""
    m=Mesh()
    m.box(-2.8,2.8,-.39,.39,0,.35,'paint',WARM,'d')
    m.box(-2.8,2.8,-.045,.045,.35,1.66,'paint',OAK,'d')
    for side in range(2):
        face=Mesh()
        for row in range(7):
            z=.35+.174*row
            v=-.44+.054*row
            face.box(-2.8,2.8,v,-.045,z,z+.045,'paint',WARM,'bd')
            face.box(-2.8,2.8,v-.008,v,z+.02,z+.07,'metal',STEEL,'b')
            face.box(-2.8,2.8,v+.034,v+.054,z+.045,z+.174,'paint',OAK,'du')
            for i in range(32):
                u=-2.785+.174*i
                face.quad(u,u+.151,z+.045,z+.242,v+.012,'sign',WHITE,
                          atlas['card'+str((row+i//4+side)%4)])
        m.add(face,yaw=180*side)
    room.m.add(m,(x,y,0),90)
    room.block(x-.46,x+.46,y-2.8,y+2.8,0,1.66,'greeting cards')
    room.spot('stand',x-1.1,y,-90,does='browse')


def front_services(room,atlas):
    m=room.m
    # Yellow touchscreen surrounds and print collection trays.
    for x in (-6.44,-5.31):
        m.box(x-.32,x+.32,2.53,2.72,.97,1.51,'paint',YELLOW,'d',.022)
        m.box(x-.28,x+.28,3.04,3.12,.75,.85,'paint',DARK)
    # Three shallow oak candy trays on the customer side of the register.
    for row,key in enumerate(('toffee','fudge','cocoa')):
        z=.17+.235*row
        m.box(5.63,7.13,3.07,3.34,z,z+.03,'grain',OAK)
        strip=Mesh()
        for i in range(4):
            u=-.73+i*.365
            strip.box(u,u+.35,-.19,0,0,.163,'paint',MAROON,'dfb')
            strip.quad(u,u+.35,0,.163,-.19,'sign',WHITE,atlas[key])
        strip.quad(-.74,.74,-.031,.005,-.212,'sign',WHITE,atlas['tags'])
        m.add(strip,(6.38,3.13,z+.03),180)
    room.block(5.63,7.13,3.13,3.35,0,.86,'candy')
    # Cash dispenser, recessed keypad, card reader and overhead light.
    m.box(8.3,9.2,.32,.98,0,1.89,'metal',DARK,'d',.035)
    m.box(8.34,9.16,.98,1.07,.86,1.02,'paint',STEEL)
    for i in range(3):
        for j in range(4):
            x=8.65+i*.048
            y=.988+j*.019
            m.box(x,x+.037,y,y+.014,1.02,1.03,'paint',DARK,'d')
    m.box(8.54,8.96,.98,1.01,.61,.68,'paint','#15191f')
    m.box(8.38,8.48,.98,1.02,1.19,1.22,'glow','#76c79b')
    placard(room,'cash',8.8,1.012,1.31,.49,.28,180)
    placard(room,'atm',8.75,1.014,1.71,.78,.28,180)
    room.block(8.3,9.2,.32,1.07,0,1.89,'ATM')
    room.act('look',8.75,1.74,0,'check the ATM')
    # Folded local shirts with a size strip on each stack and samples above.
    room.put('counter',10.91,1,180,L=2.54,d=.82,h=.79,body=OAK)
    for i in range(5):
        x=9.99+i*.46
        for k in range(3+i%3):
            z=.79+k*.046
            m.box(x-.192,x+.192,.87,1.24,z,z+.046,'weave',
                  MAROON if i%2==0 else '#b6b4af','d',.009)
            m.box(x-.13,x-.09,1.24,1.244,z+.01,z+.03,'paint',WHITE,'f')
    for x in (10.12,10.91,11.7):
        m.box(x-.24,x+.24,.28,.365,1.31,1.99,'weave',MAROON)
        m.box(x-.37,x+.37,.285,.36,1.77,1.97,'weave',MAROON)
        m.box(x-.087,x+.087,.36,.37,1.94,1.99,'weave',WHITE)
        placard(room,'local',x,.394,1.81,.45,.097,180)
    room.spot('stand',10.8,2.12,0,does='browse')


def build():
    signs()
    b=building('toa-9718')
    a,c=b['ring'][8:10]
    length=math.dist(a,c)
    ux,uy=(c[0]-a[0])/length,(c[1]-a[1])/length
    heading=math.degrees(math.atan2(-uy,ux))%360
    origin,local=frame(b,(a[0]+ENTRY*ux,a[1]+ENTRY*uy),heading)
    outline=Polygon([local(point) for point in b['ring']]).buffer(-.25,join_style=2)
    r=Room('cvs','CVS','toa-9718',origin,round(heading,5),
           outline.exterior.coords[:-1],HEIGHT,floor=.10,seed=818,kind='shop',
           sign='CVS',sound='Refrigerator fans and the sliding door',hours=[[0,24]],
           access=dict(way='walk',doorType='sliding',why='The entrance follows the surveyed east wall. Rear vestibule location and shop plan inferred.'),
           wear=.32,sun=106)
    r.info['door']=dict(width=DOOR,height=2.35,wall=.25)
    r.info['spawn']=dict(x=0,y=1.27,yaw=180)
    front=r.wall(0,.25)
    r.door(front,front.u(0),DOOR,2.69,kind='open',depth=.25,frame=STEEL,transom=.34)
    for x in (-5.67,-2.79,2.79,5.67):
        r.window(front,front.u(x),2.65,.57,2.69,.21,(1,1),STEEL,stool=.075)
    r.shell(('plaster','#f3f0e7'),('weave','#949392'),('plaster','#edeee9'),(DARK,.14),cell=1.52)
    vestibule(r)
    ceiling(r)
    checkout(r)
    pharmacy(r)
    atlas=Sheet('sign')
    rng=random.Random(818)
    rear(r)
    front_services(r,atlas)
    # 1.88 m between banks, narrowing to 1.58 m at the east pair.
    columns=(-8.4,-5.6,-2.8,2.8,5.6,8.4,10.9)
    for i,(name,_,stock) in enumerate(AISLES):
        row,col=divmod(i,7)
        x=columns[col] if row<2 else (-8.4,-5.6,-2.8,2.8,8.4,5.6)[col]
        y=9+9.6*row
        if name=='Greeting cards':
            greeting_cards(r,x,y,atlas)
        else:
            shelf(r,x,y,6.2,stock.split(),rng,atlas,number=i)
            r.spot('stand',x+1.06,y+.44,90,does='browse')
        for sign_y in (y-3,y+3):
            placard(r,str(i),x,sign_y,2.5,1.88,.44,suspended=True)
    for i in range(5):
        cooler(r,12.36,26.72+i*.75,-90,1+i%2,atlas)
    placard(r,'cold',12.67,28.22,2.26,2.53,.54,-90)
    r.spot('stand',11.34,28.2,-90,does='browse')
    placard(r,'rx',-3.4,34,2.62,2.7,.54,suspended=True)
    for i,x in enumerate((-11,-8.2,-5.4)):
        items=AISLES[14+i][2].split()
        shelf(r,x,38.4,6.7,items,rng,atlas,number=i)
    placard(r,'health',-8.2,34.9,2.57,3,.48,suspended=True)
    for i in range(6):
        cooler(r,8.1+i*.75,38.81,0,1+i%2,atlas)
    placard(r,'water',10,39.14,2.36,3.84,.54)
    r.spot('stand',9.6,37.8,180,does='browse')
    r.put('counter',-5.31,2.71,180,L=3.8,d=.77,h=.97,body=YELLOW,top=WARM)
    photo_desk(r)
    placard(r,'photo',-5.31,2.71,2.65,1.9,.516,180,True)
    placard(r,'prints',-5.32,3.138,.58,2.16,.61,180)
    r.story('Three prints of the Holyoke Range. The same little cloud hangs over the peaks in every picture.',-5.3,3.14,.64)
    r.act('look',-5.3,3.82,0,'look at the sample prints')
    r.act('talk',4.94,3.84,0,'talk to the cashier')
    r.shadows()
    r.view('door',(0,1.34,1.65),(0,12.6,1.63),80)
    r.view('checkout',(.42,4.47,1.58),(4.46,2.22,1.32),76)
    r.view('aisle',(4.26,29.3,1.56),(3.91,33.35,1.75),77)
    r.view('pharmacy',(-8.2,42.7,1.65),(-10,47,1.75),78)
    return r


if __name__=='__main__':
    build().save()
