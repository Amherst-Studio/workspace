"""Hadley #8452. MAIN in cloud_home_depot.py, translated by (19.85,34.3).
The two front bays and shell follow that model. The clear opening follows
the walk-through brief. Interior layout, steel spacing, stock, aisle numbers
other than 41/42, stories, hours and lighting are inferred for gameplay.
"""
import random
import sys
from pathlib import Path

from PIL import ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'tex')]
from lib import Mesh, Room, Sheet, shade
from ink import Pack

WHITE, ORANGE, GREEN = '#f3f2e9', '#ef681c', '#205442'
INK, STEEL, PINE = '#292f33', '#a6afb1', '#d8ac76'
HEIGHT = 6.6
# West to east. Each run is six three-metre bays, with two cross aisles.
ROWS = ('Garden', 'Soils', 'Irrigation', 'Blinds', 'Kitchens', 'Cabinets',
        'Appliances', 'Bath', 'Plumbing', 'Lighting', 'Electrical', 'Paint',
        'Power Tools', 'Hardware', 'Fasteners', 'Flooring', 'Doors', 'Trim',
        'Plywood', 'Lumber', 'Decking')
STOCK = {
    'Garden': ('CLAY POTS', '#b86c4a'), 'Soils': ('POTTING MIX', '#668339'),
    'Irrigation': ('HOSE', '#227560'), 'Blinds': ('CORDLESS', '#c1b3a0'),
    'Kitchens': ('BASE UNIT', '#ede5d9'), 'Cabinets': ('SHAKER', '#927053'),
    'Appliances': ('RANGE', '#849098'), 'Bath': ('VANITY', '#bfd9dd'),
    'Plumbing': ('PVC', '#dddcd7'), 'Lighting': ('LED', '#4e8fae'),
    'Electrical': ('12/2', '#edc642'), 'Paint': ('SATIN', '#518394'),
    'Power Tools': ('18 V', '#bd3229'), 'Hardware': ('HINGE', '#44739a'),
    'Fasteners': ('DECK SCREWS', '#a98644'), 'Flooring': ('OAK', '#a47246'),
    'Doors': ('PREHUNG', '#e7e3d3'), 'Trim': ('PRIMED', '#eee8d9'),
    'Plywood': ('SHEATHING', PINE), 'Lumber': ('2 x 4', '#e2bf90'),
    'Decking': ('TREATED', '#b3ac78'),
}


def lettering(draw, xy, words, size, width, color=WHITE):
    for path in ('/usr/share/fonts/opentype/inter/Inter-Bold.otf',
                 '/System/Library/Fonts/Supplemental/Arial Bold.ttf',
                 'DejaVuSans-Bold.ttf'):
        try:
            font = ImageFont.truetype(path, size)
            break
        except OSError:
            continue
    else:
        font = ImageFont.load_default()
    if font.getlength(words) > width and hasattr(font, 'font_variant'):
        font = font.font_variant(size=int(size * width / font.getlength(words)))
    draw.text(xy, words, font=font, fill=color, anchor='mm')


def pictures():
    """Draw the individual facings and shelf tickets on recessed stock blocks."""
    pack = Pack('sign_homedepot', 2048, 2048)
    rng = random.Random(8452)
    for i, name in enumerate(ROWS):
        _, d = pack.new(name, 400, 100, INK)
        d.rectangle((0, 0, 98, 99), fill=ORANGE)
        lettering(d, (49, 47), str(37+i), 66, 90)
        lettering(d, (248, 48), name, 42, 282)
        label, color = STOCK[name]
        _, d = pack.new(label, 384, 180, '#403835')
        rows = 1 if i in (6, 16) else 2 if i in (4, 5, 7) else 3
        count = [7, 3, 4, 10, 4, 4, 3, 3, 6, 7, 5, 8, 5, 8, 9, 2, 4, 2, 1, 1, 1][i]
        for j in range(rows):
            y = (j+1)*180//rows-8
            d.rectangle((0, y, 383, y+7), fill=ORANGE)
            for k in range(count):
                a, b = k*384//count+2, (k+1)*384//count-2
                top = j*180//rows+rng.randint(3, 11)
                c = shade(color, rng.uniform(.8, 1.05))
                d.rectangle((a, top, b, y-1), fill=c)
                if i >= 17 or i == 15:
                    for v in range(top+3, y, 6):
                        d.line((a, v, b, v), fill=shade(c, .68))
                    for u in (a+16, b-16):
                        d.rectangle((u, top, u+3, y), fill=GREEN)
                elif i in (4, 5, 7, 16):
                    d.rectangle((a+6, top+6, b-6, y-7), outline=shade(c, .64), width=3)
                    d.rectangle((b-12, top+12, b-9, top+25), fill=INK)
                elif i in (2, 10):
                    d.ellipse((a+5, top+2, b-5, y-3), fill=INK, outline=WHITE)
                    d.ellipse((a+14, top+9, b-14, y-10), fill=c)
                else:
                    d.rectangle((a, top+3, b, top+8), fill=INK)
                    lettering(d, ((a+b)//2, (top+y)//2+3), label, 14, b-a-3, INK)
                    d.rectangle((a+4, y-7, b-5, y-4), fill=WHITE)
                d.rectangle((a+2, y+1, a+14, y+6), fill=WHITE)
                d.line((a+5, y+3, a+11, y+3), fill=INK)
    for key in ('HADLEY   /   8452', 'Checkout', 'Pro Desk', 'Order Pickup', 'EXIT',
                'Garden Center', 'Lumber', 'Receiving', 'Cut to Width'):
        _, d = pack.new('header'+key, 440, 94, GREEN if key == 'Garden Center' else ORANGE)
        lettering(d, (220, 45), key, 62, 412)
    for i in range(3):
        _, d = pack.new('load'+str(i), 360, 144, '#624e39')
        for j in range(2):
            for k in range(3+i):
                x, w = k*360//(3+i), 360//(3+i)
                y = j*65
                d.rectangle((x, y, x+w-2, y+63), fill=('#c19868', '#dad2bf', '#ae855b')[i])
                d.line((x+w//2, y, x+w//2, y+62), fill='#907659', width=3)
                d.rectangle((x+6, y+31, x+31, y+51), fill=WHITE)
                for u in range(9, 29, 3):
                    d.line((x+u, y+38, x+u, y+48), fill=INK)
        for x in (12, 160, 306):
            d.rectangle((x, 133, x+40, 141), fill=INK)
        for x in (47, 313):
            d.rectangle((x, 0, x+3, 129), fill=GREEN)
    pack.save()
    return Sheet('sign')


def banner(r, atlas, key, x, y, z=4.2, width=3.6, yaw=0):
    m = Mesh()
    h = width / atlas.ratio(key) / 2
    face = Mesh()
    face.quad(-width/2, width/2, -h, h, 0, 'sign', WHITE, atlas[key])
    for angle in (0, 180):
        m.add(face, yaw=angle)
    for u in (-width*.39, width*.39):
        m.box(u-.009, u+.009, -.009, .009, h, HEIGHT-z, 'metal', STEEL, 'dulr')
    r.m.add(m, (x, y, z), yaw)


def rack(r, atlas, x, y, i):
    name = ROWS[i]
    m = r.m
    r.block(x-1.15, x+1.15, y-.05, y+18.05, 0, 5.14, name)
    # Continuous stock core. Artwork supplies the individual shelf lips and
    # tickets. Only the ends of a run need end faces or cross bracing.
    m.box(x-1.02, x+1.02, y, y+18, 0, 4.92, 'paint', STOCK[name][1], 'lrd')
    for side in (-1, 1):
        bank = Mesh()
        for j in range(6):
            a = j*3
            for k in (0, 1):
                z = k*1.62
                bank.quad(a, a+3, z, z+1.62, -1.02, 'sign', WHITE, atlas[STOCK[name][0]])
            key = 'load'+str(r.rng.randrange(3))
            bank.quad(a, a+3, 3.24, 4.92, -1.02, 'sign', WHITE, atlas[key])
        for j in range(7):
            u = j*3
            bank.box(u-.05, u+.05, -1.15, -1.02, 0, 5.14, 'paint', GREEN, 'bdu')
        for z in (0, 1.62, 3.24):
            bank.box(0, 18, -1.12, -1.02, z, z+.11, 'paint', ORANGE, 'blru' if z else 'blrdu')
        m.add(bank, (x, y if side == 1 else y+18, 0), 90*side)
        end = Mesh()
        for z in (0, 1.62, 3.24):
            end.quad(-1.05, 1.05, z, z+.11, -.02, 'paint', ORANGE)
        for a in (-1, 1):
            end.poly([(a-.05, -.025, 1.73), (a+.05, -.025, 1.73),
                      (-a+.05, -.025, 3.24), (-a-.05, -.025, 3.24)], 'paint', GREEN)
        m.add(end, (x, y if side == 1 else y+18, 0), 0 if side == 1 else 180)


def showroom(r, x, i):
    """Working-height sample displays on the entry ends of the racks."""
    m = r.m
    r.block(x-1.08, x+1.08, 12, 12.95, 0, 2.28, 'sample bay')
    m.box(x-1.07, x+1.07, 12.06, 12.94, 0, .14, 'paint', INK, 'd')
    m.box(x-1.05, x+1.05, 12.82, 12.94, .14, 2.28, 'paint', '#646864', 'd')
    if i in (4, 5, 7):
        wood = (WHITE, '#56605e', PINE)[(4, 5, 7).index(i)]
        m.box(x-1, x+1, 12.15, 12.82, .14, .9, 'grain', wood, 'df')
        m.box(x-1.04, x+1.04, 12.09, 12.82, .9, .96, 'gloss', '#c3bbb0')
        m.box(x-1, x+1, 12.47, 12.82, 1.51, 2.24, 'grain', wood, 'f')
        for j in range(4):
            u = x-.75+j*.5
            for y, z in ((12.12, .14), (12.44, 1.51)):
                m.box(u-.247, u+.247, y, y+.03, z, z+.73, 'grain', wood, 'b')
                m.quad(u-.19, u+.19, z+.06, z+.67, y-.003, 'grain', shade(wood, .83))
                a = u+(.21 if j%2 == 0 else -.21)
                m.box(a-.01, a+.01, y-.04, y, z+.28, z+.45, 'chrome', STEEL)
        m.box(x-.39, x+.39, 12.17, 12.65, .96, .98, 'chrome', STEEL, 'd')
        m.flat(x-.35, x+.35, 12.21, 12.61, .983, 'metal', INK)
        m.pipe([(x, 12.7, .96), (x, 12.7, 1.23), (x, 12.63, 1.3),
                (x, 12.43, 1.3), (x, 12.43, 1.24)], .023, slot='chrome')
    elif i == 3:
        for j, c in enumerate((WHITE, PINE, '#adb6b8')):
            a = x-.99+j*.67
            m.box(a, a+.62, 12.56, 12.82, 2.14, 2.23, 'paint', WHITE)
            for k in range(23-j*5):
                z = 2.085-k*.078
                m.box(a, a+.62, 12.58, 12.68, z, z+.047, 'grain', c, 'b')
            for u in (a+.1, a+.52):
                m.box(u, u+.009, 12.57, 12.585, z, 2.14, 'paint', WHITE)
    elif i <= 2:
        for j in range(5):
            u = x-.81+.405*j
            m.lathe([(.13, .14), (.186, .48), (.2, .48), (.2, .53), (.001, .53)],
                    10, (u, 12.45), 'paint', '#bd6848')
            for k in range(7):
                a = u+.045*(k-3)
                m.tube((u, 12.45, .53), (a, 12.32+.04*k, r.rng.uniform(.76, 1.24)),
                       .048, .004, 4, 'leaf', r.rng.choice((GREEN, '#639345', '#89a24f')), '')
    elif i >= 15:
        for j in range(12):
            u = x-.97+j*.164
            m.box(u, u+.15, 12.31, 12.8, .14, 2.18-.14*(j%4), 'grain',
                  shade(STOCK[ROWS[i]][1], .72+.08*(j%5)), 'd')
        m.box(x-1.02, x+1.02, 12.24, 12.31, .94, 1.05, 'paint', ORANGE)
    else:
        color = STOCK[ROWS[i]][1]
        for k in range(3):
            z = .2+k*.65
            m.box(x-1, x+1, 12.11, 12.82, z-.06, z, 'paint', ORANGE)
            for j in range(5):
                u = x-.8+.4*j
                c = shade(color, 1-.08*((j+k)%4))
                if i == 12:
                    # Battery, grip, motor housing and chuck.
                    m.box(u-.1, u+.08, 12.3, 12.46, z, z+.075, 'paint', INK)
                    m.box(u-.06, u+.02, 12.34, 12.42, z+.075, z+.27, 'paint', c)
                    m.box(u-.13, u+.106, 12.31, 12.45, z+.25, z+.39, 'gloss', c)
                    m.tube((u+.106, 12.38, z+.32), (u+.18, 12.38, z+.32), .056, .03, 6, color=INK)
                elif i in (8, 11):
                    m.tube((u, 12.4, z), (u, 12.4, z+.36), .151, n=8, slot='gloss', color=c)
                    m.tube((u, 12.4, z+.36), (u, 12.4, z+.39), .16, n=8, color=STEEL)
                else:
                    m.box(u-.173, u+.173, 12.23, 12.76, z, z+.41, 'paint', c, 'd')
                    m.quad(u-.14, u+.14, z+.19, z+.34, 12.227, 'paint', WHITE)
                m.quad(u-.07, u+.07, z-.055, z-.005, 12.106, 'paint', WHITE)


def roof(r):
    m = r.m
    for x in range(-30, 98):
        m.box(x-.045, x+.045, .25, 76.3, 6.53, HEIGHT, 'paint', WHITE, 'ufblr')
    # Columns share the protected rack centreline, clear of the cart lanes.
    for x in range(-26, 95, 18):
        for y in (14, 30, 46, 62):
            m.box(x-.14, x+.14, y-.14, y+.14, 0, HEIGHT, 'paint', WHITE, 'du')
    for y in range(6, 76, 8):
        right = 111 if y < 49 else 98
        left = -41 if y > 61 else -31
        m.box(left, right, y-.08, y+.08, 5.84, 5.95, 'paint', WHITE)
        for x in range(left, right-1, 2):
            a, b = (5.9, 6.56) if (x-left)%4 else (6.56, 5.9)
            web = [(x, y, a-.04), (x+2, y, b-.04), (x+2, y, b+.04), (x, y, a+.04)]
            m.poly(web, 'paint', WHITE)
            m.poly(web[::-1], 'paint', WHITE)
        m.tube((left, y+.21, 5.73), (right, y+.21, 5.73), .058, n=6, slot='paint', color='#b62c24')
    for x in range(-23, 94, 12):
        m.tube((x, .25, 5.66), (x, 76.3, 5.66), .044, n=6, slot='paint', color='#bf3627')
    for x in range(-29, 98, 6):
        for y in range(6, 76, 8):
            # The reflector and two tubes are seen from below only.
            m.poly([(x-.2, y+2.45, 5.48), (x+.2, y+2.45, 5.48),
                    (x+.2, y-2.45, 5.48), (x-.2, y-2.45, 5.48)], 'metal', STEEL)
            for u in (x-.09, x+.09):
                m.box(u-.054, u+.054, y-2.38, y+2.38, 5.452, 5.48, 'glow', '#fffef3', 'ufblr')
            m.box(x-.025, x+.025, y-.025, y+.025, 5.48, 5.84, 'metal', STEEL, 'udlr')
            # Low contrast glints on the sealed slab under the twin tubes.
            for u in (x-.13, x+.13):
                m.flat(u-.054, u+.054, y-2.1, y+2.1, .003, 'gloss', '#bcbcb6')
    for x in (-5, 25, 55, 85):
        for y in (9, 52):
            r.light(x, y, 5.38, 4300, 32000, 2.7, 38, of='fluorescent bank')


def front(r, atlas):
    w = r.wall(0, .25)
    r.door(w, w.u(0), 2.1, 2.35, kind='open', depth=.25, frame=WHITE, case=.07)
    for x in (-1.5, 1.5):
        r.window(w, w.u(x), .9, 0, 2.35, .25, (0, 0), WHITE, False, 0)
    r.window(w, w.u(0), 3.9, 2.35, 3.53, .25, (2, 0), WHITE, False, 0)
    for x in (6.5, 68.45):
        r.window(w, w.u(x), 3.9, 0, 3.53 if x == 6.5 else 3.38, .25, (2, 1), WHITE, False, 0)
    for u in [-16.6+k*3.7 for k in (-4, -3, -2, 2, 3, 4)]+[4.4, 8.1, 11.8, 20, 23.7, 27.4]:
        r.window(w, w.u(u+19.85), 3.42, .83, 3.53, .25, (1, 1), WHITE, False, 0)
    r.shell(('plaster', '#e2dfd6'), ('concrete', '#b2b2ac'), ('paint', WHITE),
            (INK, .18), cell=7.2)
    r.put('mat', 0, 1.34, w=2.36, d=2.06, color='#50514e', solid=False)
    banner(r, atlas, 'headerEXIT', 0, .42, 3.93, 1.65)
    banner(r, atlas, 'headerHADLEY   /   8452', 1, 8.9, 4.56, 5.1)
    for j, x in enumerate((-20, -15, 13, 18, 23, 28, 33, 38, 43, 63, 79)):
        key = 'Order Pickup' if j < 2 else 'Pro Desk' if j >= 9 else 'Checkout'
        r.block(x-1.625, x+1.625, 5.16, 6.04, 0, .93, 'checkout')
        r.m.box(x-1.54, x+1.54, 5.23, 5.97, 0, .12, 'paint', INK, 'du')
        r.m.box(x-1.59, x+1.59, 5.2, 6, .12, .88, 'paint', ORANGE, 'du')
        r.m.box(x-1.625, x+1.625, 5.16, 6.04, .88, .93, 'metal', STEEL, 'd')
        r.put('till', x-.79, 5.6, z=.93, solid=False)
        r.m.box(x-.32, x+1.53, 5.24, 5.96, .93, .96, 'paint', INK, 'd')
        for u in (x-.28, x+1.49):
            r.m.box(u-.025, u+.025, 5.24, 5.96, .96, .99, 'metal', STEEL)
        banner(r, atlas, 'header'+key, x, 5.6, 3.15, 3)
    r.spot('stand', 12.2, 4.58, 180, 'staff', does='till')
    r.spot('stand', 12.2, 6.65, 0, does='order')
    r.act('talk', 13, 6.65, 0, 'talk to the cashier')


def service(r):
    """Roll-up doors at exterior model positions and the two projecting wings."""
    m = r.m
    for x, y, side, height, width in ((75.05, .25, 1, 4.28, 4.8),
                                       (-17.75, 76.35, -1, 4.18, 4)):
        a, b = x-width/2, x+width/2
        m.box(a, b, y, y+side*.04, 0, height, 'metal', STEEL)
        for j in range(1, 7):
            z = height*j/7
            m.box(a, b, y+side*.04, y+side*.07, z, z+.035, 'paint', INK)
        for u in (a, b):
            m.box(u-.09, u+.09, y, y+side*.12, 0, height+.15, 'paint', INK)
            m.tube((u, y+side*.55, 0), (u, y+side*.55, 1.13), .097, n=8,
                   slot='paint', color='#ffc132')
            r.block(u-.1, u+.1, y+side*.55-.1, y+side*.55+.1, 0, 1.13, 'bollard')
    # Open forks below banded receiving loads.
    for x in (-38, -34):
        for y in (65, 68, 71, 74):
            r.block(x-1.25, x+1.25, y-.65, y+.65, 0, 1.51, 'receiving')
            for a in (-1.14, 0, 1.14):
                m.box(x+a-.1, x+a+.1, y-.65, y+.65, 0, .13, 'grain', PINE)
            m.box(x-1.25, x+1.25, y-.65, y+.65, .13, .17, 'grain', PINE)
            for j in range(3):
                u = x-.81+j*.81
                m.box(u-.4, u+.4, y-.6, y+.6, .17, 1.48, 'paint', '#c59b6a')
                m.box(u-.03, u+.03, y-.61, y+.61, .17, 1.5, 'paint', GREEN, 'lrd')
    # Long cantilever racks for dimensional stock in the lumber extension.
    for x in (100, 106):
        for y in (15, 24, 33, 42):
            r.block(x-1.25, x+1.25, y-3.52, y+3.52, 0, 4.55, 'cantilever')
            for v in (-3, -1, 1, 3):
                m.box(x-.12, x+.12, y+v-.12, y+v+.12, 0, 4.55, 'paint', GREEN)
                for z in (.1, 1.2, 2.3, 3.4):
                    m.box(x-1.25, x+1.25, y+v-.07, y+v+.07, z-.1, z, 'paint', ORANGE)
            for s in (-1, 1):
                for j, z in enumerate((.1, 1.2, 2.3, 3.4)):
                    for k in range(3):
                        length = (3.5, 3.1, 2.45, 3.05)[j]
                        m.box(x+s*.13, x+s*1.15, y-length, y+length, z+k*.24,
                              z+k*.24+.235, 'grain', shade(PINE, r.rng.uniform(.79, 1.09)),
                              ('l' if s > 0 else 'r') + ('u' if k < 2 else '') + ('d' if k else ''))


def build():
    outline = [(-31.2, .25), (98.6, .25), (98.6, 5.35), (111.1, 5.35),
               (111.1, 49.05), (98.6, 49.05), (98.6, 76.35), (-41.5, 76.35),
               (-41.5, 60.85), (-31.2, 60.85)]
    r = Room('homedepot', 'The Home Depot | Hadley #8452', 'ma-113334_901587',
             (-3066.430, 3372.493), 351, outline, HEIGHT, floor=.02, seed=8452,
             kind='shop', sign='The Home Depot', wear=0, hours=[[6, 22]],
             sound='Fluorescent hum, distant saw and register beeps',
             access=dict(way='walk', doorType='sliding', why='Open threshold for the runtime sliding door.'))
    r.info['door'] = dict(width=2.1, height=2.35, wall=.25)
    r.info['spawn'] = dict(x=0, y=1.35, yaw=180)
    atlas = pictures()
    front(r, atlas)
    roof(r)
    service(r)
    for i, name in enumerate(ROWS):
        x = -26+i*6
        for y in (13, 34, 55):
            rack(r, atlas, x, y, i)
        showroom(r, x, i)
        banner(r, atlas, name, x, 11.58, 3.69, 3.25)
        banner(r, atlas, name, x, 53.8, 3.69, 3.25)
        r.spot('stand', x+1.93, 14.5+3*(i%5), 90, does='browse')
    for name, x, y, yaw in [('Garden Center', -30, 9, 90), ('Receiving', -35, 62, 0),
                            ('Lumber', 102, 9, 0), ('Cut to Width', -8, 32.5, 0)]:
        banner(r, atlas, 'header'+name, x, y, 4, 5, yaw)
    for x, text in [(-26, 'A sprig of mint has taken root in the next pot over.'),
                    (-8, 'The three shades are set to the heights of three windows in an old Amherst farmhouse.'),
                    (46, 'Every drill on the demo shelf has its battery in. None of them has a bit.')]:
        r.story(text, x, 12.38, 1.14)
        r.act('look', x, 11.27, 180, 'inspect the '+ROWS[(x+26)//6].lower()+' display')
    r.shadows()
    r.view('door', (0, 1.35, 1.65), (1, 15, 2.35), 80)
    r.view('kitchens', (-5, 8, 1.6), (-2, 12.6, 1.85), 84)
    r.view('tools', (49, 8.5, 1.65), (46, 12.4, 1.8), 77)
    r.view('lumber', (85, 32, 1.65), (88, 42, 2.2), 79)
    return r


if __name__ == '__main__':
    build().save()
