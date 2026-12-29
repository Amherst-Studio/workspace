"""Hampshire Mall, Hadley. Run as python rooms/cinemark.py from interiors.

Survey: src/hadley.json wings and ma-113698_901191 ring. Entry and lobby
anchors from #528. Spinoso 2026-11-01 HSM lease plan informs the two banks
of doors, flanking halls and transverse passage. Inferred game layout:
inset walls, heights, twelve playable houses, numbers, level seating,
fixtures, hours and light levels. Original drawn graphics, no film assets.
"""
import json
import math
import sys
from pathlib import Path

from PIL import ImageFont
from shapely.geometry import Polygon
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'tex'))
from lib import Mesh, Room, Sheet, building, frame, load_props, prop
from ink import Pack

RECORD = 'ma-113698_901191'
ENTRY, INWARD = (-2640.451, 3783.151), 236
LOBBY, AXIS = (-2641.57, 3797.68), 145.91
TURN = INWARD - AXIS
HEIGHT = 5.8
INK, RED, GOLD = '#191a27', '#c82033', '#ffc978'
IVORY, STEEL, WINE = '#fff2d5', '#a8acb2', '#702336'
WHITE = '#ffffff'


def graphics():
    pack = Pack('sign_cinemark', 2048, 1024)
    for face in ('/usr/share/fonts/opentype/inter/Inter-Bold.otf',
                 '/System/Library/Fonts/Supplemental/Arial Bold.ttf',
                 'DejaVuSans-Bold.ttf'):
        try:
            font = ImageFont.truetype(face, 64)
            break
        except OSError:
            continue
    else:
        font = ImageFont.load_default()

    def label(d, x, y, width, size, text, color):
        if hasattr(font, 'font_variant'):
            size = min(size, int(width * 64 / font.getlength(text)))
            f = font.font_variant(size=size)
        else:
            f = font
        d.text((x, y), text, font=f, anchor='mm', fill=color)

    for key, title, rows in [
            ('corn', 'POPCORN', ('Classic   7', 'Large tub   9', 'Extra butter')),
            ('cold', 'COLD DRINKS', ('Fountain   5', 'Frozen cherry   6', 'Bottled water   4')),
            ('sweet', 'SWEETS', ('Sour stars   4', 'Milk chocolate   5', 'Caramel bites   4')),
            ('pair', 'DOUBLE FEATURE', ('Large popcorn', 'Two drinks', 'Share for   18'))]:
        _, d = pack.new(key, 384, 216, '#fff1c8')
        d.rectangle((0, 0, 383, 65), RED)
        label(d, 192, 31, 360, 38, title, WHITE)
        for i, row in enumerate(rows):
            label(d, 192, 90 + 49*i, 350, 30, row, INK)

    for key, title, color in [('brand', 'CINEMARK', RED), ('mall', 'HAMPSHIRE MALL', IVORY),
                              ('game', 'ARCADE', GOLD), ('house', 'AUDITORIUMS', IVORY),
                              ('tickets', 'TICKETS', GOLD), ('exit', 'LOBBY', IVORY),
                              ('race', 'VALLEY RUN', '#73ede6'), ('stars', 'STAR DROP', '#ffa7db')]:
        _, d = pack.new(key, 600, 100, IVORY if key == 'brand' else INK)
        label(d, 300, 48, 570, 102, title, color)
    for i in range(1, 13):
        _, d = pack.new(str(i), 100, 100, WINE)
        label(d, 50, 48, 90, 80, str(i), GOLD)

    # Projector, double reels, rays over the Holyoke Range and a film border.
    _, d = pack.new('range', 1000, 250, '#254256')
    for i in range(11):
        d.polygon([(290, 128), (340+i*90, 0), (380+i*90, 0)], '#438187')
    d.ellipse((636, 19, 800, 183), GOLD)
    for y, color in [(108, '#bd6047'), (155, WINE), (190, INK)]:
        d.polygon([(0, 250), (0, y), (362, y+12), (500, y-20), (610, y+17),
                   (760, y-29), (897, y+7), (1000, y-15), (1000, 250)], color)
    d.polygon([(265, 116), (970, 32), (970, 189), (265, 146)], '#ffdb91')
    label(d, 708, 110, 450, 47, 'H A D L E Y', WINE)
    d.rectangle((92, 99, 244, 183), INK)
    d.polygon([(226, 129), (280, 103), (280, 164)], INK)
    for x in (121, 214):
        d.ellipse((x-44, 9, x+44, 97), GOLD, INK, 6)
        for j in range(6):
            a = j*math.pi/3
            u, v = x+24*math.cos(a), 53+24*math.sin(a)
            d.ellipse((u-9, v-9, u+9, v+9), INK)
        d.line((166, 169, x, 226), INK, 10)
    for x in range(10, 990, 35):
        d.rectangle((x, 226, x+19, 239), IVORY)
    # Fictional one-sheets for the cases along the concourse.
    for title, sky, land, sun in [('OXBOW', '#58416c', '#16203c', '#ffb352'),
                                  ('ROUTE 9', '#143942', '#16212b', '#ff665e'),
                                  ('FIRST FROST', '#5791a2', '#323154', '#ffefd3')]:
        _, d = pack.new(title, 200, 300, sky)
        d.ellipse((38, 44, 162, 168), sun)
        for i in range(4):
            y = 95+i*24
            d.polygon([(0, y), (70, y+24), (160, y-12), (200, y), (200, 300), (0, 300)],
                      land if i%2 else WINE)
        if title == 'ROUTE 9':
            d.polygon([(112, 137), (158, 227), (18, 227)], '#8e6267')
            d.line((112, 137, 90, 227), GOLD, 2)
        elif title == 'OXBOW':
            d.arc((18, 150, 186, 227), 160, 445, '#6ad8d5', 9)
        else:
            for i in range(47):
                x, y = (53*i)%200, (37*i)%210
                d.ellipse((x, y, x+3, y+3), IVORY)
        label(d, 100, 254, 186, 37, title, IVORY)
        label(d, 100, 282, 170, 10, 'P I O N E E R   V A L L E Y', GOLD)
    # Upholstery, welt seams, footrest joint, cup recess and switch share
    # the existing sign atlas. Draw once for all 520 recliners.
    for key, color in [('back', '#803144'), ('foot', '#6d2539')]:
        _, d = pack.new(key, 160, 176, '#421525')
        for top, bottom in ((2, 51), (53, 173)):
            d.rounded_rectangle((2, top, 157, bottom), 13, color, '#b35a66', 2)
            d.line((18, top+5, 142, top+5), '#a54c52', 2)
            for x in (17, 142):
                d.line((x, top+9, x, bottom-9), '#622231', 2)
    _, d = pack.new('arm', 48, 280, '#33252c')
    d.rounded_rectangle((2, 2, 45, 277), 11, '#47333a', '#76585b', 2)
    d.ellipse((4, 226, 43, 265), INK, STEEL, 3)
    d.rounded_rectangle((13, 180, 34, 210), 4, INK, '#76b6cc', 2)
    pack.save()


def survey():
    """Author in lobby metres, +Y towards screens. Return entry-frame points."""
    b = building(RECORD)
    ox, oy = b['origin']
    _, local = frame(b, (ENTRY[0]-ox, oy-ENTRY[1]), INWARD)
    origin = local((LOBBY[0]-ox, oy-LOBBY[1]))
    c, s = math.cos(math.radians(TURN)), math.sin(math.radians(TURN))

    def point(x, y, *z):
        return (origin[0]+c*x-s*y, origin[1]+s*x+c*y, *z)

    data = json.loads((ROOT.parents[1] / 'src/hadley.json').read_text())
    x0, y0, a = data['frame']
    ca, sa = math.cos(a), math.sin(a)

    def wing(name):
        return Polygon([local((x0+ca*u-sa*v-ox, oy-y0-sa*u-ca*v))
                        for u, v in data['wings'][name]['p']])

    # Stop short of the separate screen wing absent from the building ring.
    # Close the small seams between the independently surveyed roof polygons.
    wings = unary_union([wing(k).buffer(.35) for k in ('center', 'pets', 'theater')])
    ring = Polygon([local(p) for p in b['ring']])
    # The supplied pin is 6 mm from the pets wing edge. The simplified
    # building ring is 20 cm farther in. A 24 cm reveal clears both.
    outline = [point(-42, -3.8),
               (point(-8.8, -3.8)[0], .24), (point(-8.8, -13.7)[0], .24),
               point(18, -13.7), point(18, -3.8), point(50, -3.8),
               point(50, 40), point(-42, 40)]
    footprint = Polygon(outline)
    if not footprint.is_valid or not ring.intersection(wings).covers(footprint):
        raise ValueError('Cinemark plan exceeds the surveyed mall')
    return point, outline


class Plan:
    """Keep geometry, collisions, props and gameplay in the same local axes."""
    def __init__(self, r, point):
        self.r, self.xy, self.m = r, point, Mesh()
        self.sign = Sheet('sign')

    def solid(self, name, x0, x1, y0, y1, h=HEIGHT, color=None):
        if color:
            self.m.box(x0, x1, y0, y1, 0, h, 'paint', color, 'd')
        x, y = self.xy((x0+x1)/2, (y0+y1)/2)
        self.r.boxes.append(dict(of=name, x=x, y=y, hx=(x1-x0)/2,
                                 hy=(y1-y0)/2, z0=0, z1=h, yaw=TURN))

    def put(self, name, x, y, yaw=0, **kw):
        self.r.put(name, *self.xy(x, y), yaw=TURN+yaw, **kw)

    def board(self, key, x, y, z, w, h, yaw=0):
        m = Mesh()
        m.box(-w/2-.045, w/2+.045, -.06, 0, 0, h+.09, 'metal', STEEL)
        m.quad(-w/2, w/2, .045, h+.045, -.065, 'sign', WHITE, self.sign[key])
        m.box(-w/2, w/2, -.07, -.06, .01, .035, 'glow', GOLD)
        self.m.add(m, (x, y, z), yaw)

    def portal(self, x, y, w, h=2.6):
        self.m.box(x-w/2, x+w/2, y, y+.2, h, HEIGHT, 'paint', INK)
        for edge in (x-w/2, x+w/2):
            self.m.box(edge-.04, edge+.04, y-.03, y+.23, 0, h, 'metal', STEEL)
        self.m.box(x-w/2, x+w/2, y-.03, y+.23, h, h+.07, 'metal', STEEL)

    def guest(self, x, y, yaw, does, who='customer'):
        self.r.spot('stand', *self.xy(x, y), -TURN-yaw, who, does=does)


def lobby(p):
    m, r = p.m, p.r
    # Open pairs on both sides of the central box office.
    for a, b in [(-8.8, -6.6), (-2.4, 2.4), (6.6, 18)]:
        p.solid('storefront', a, b, -.2, 0, HEIGHT, '#e2d3b8')
    for x in (-5.6, -3.4, 3.4, 5.6):
        p.portal(x, -.2, 2)
    for x in (-4.5, 4.5):
        p.solid('mullion', x-.1, x+.1, -.2, 0, HEIGHT, STEEL)
    for x in (-6.08, 6.08):
        m.box(x-.04, x+.04, -.32, -.2, 2.76, 5.4, 'metal', STEEL)
    p.board('brand', 0, -.24, 3.1, 12, 1.95)
    p.board('mall', 4, -13.64, 3, 9, 1.5, 180)
    p.board('tickets', 0, -.23, 2.1, 4, .68)
    p.put('counter', 0, -2.4, L=4.2, d=.75, h=1, body=WINE, top=STEEL, stone=True)
    for x in (-1.25, 1.25):
        p.put('till', x, -2.4, z=1, solid=False)
        p.board('range', x, -.23, 1, 2.1, .54)
    p.guest(1.25, -3.4, 180, 'queue')
    p.guest(1.25, -1.4, 0, 'tickets', 'staff')
    r.act('talk', *p.xy(1.25, -3.4), -TURN-180, 'ask about showtimes')
    for x in (-4, 2, 8, 14):
        p.put('bench', x, -13.35, 180, L=3, cushion=WINE)
    for x in (9.25, 14.25):
        p.board('range', x, -.23, 2.1, 4.7, 1.22)
    for y in (4, 10, 16):
        p.board('range', -8.59, y, 3.45, 5.8, 1.5, 90)
        p.board('range', 17.79, y, 3.45, 5.8, 1.5, -90)
    for i, title in enumerate(('FIRST FROST', 'OXBOW', 'ROUTE 9')):
        p.board(title, 17.99, -11+i*3, 1.05, 1.38, 2.07, -90)
    # Tile apron, brass inlays and the lower suspended ceiling.
    m.flat(-8.8, 18, -13.69, 18, .003, 'tile', '#e5dfce')
    for x in (-7, -2, 2, 16):
        m.flat(x-.07, x+.07, -13.69, 18, .006, 'gloss', '#84624b')
    m.box(-8.8, 18, -13.69, 21.99, 5.45, 5.79, 'plaster', '#f4ede0', 'u')
    for y in (-11, -5, 2, 8, 14, 19):
        for x in (-6, 0, 6, 12, 16):
            m.box(x-1, x+1, y-.32, y+.32, 5.38, 5.45, 'metal', STEEL, 'u')
            m.box(x-.93, x+.93, y-.26, y+.26, 5.36, 5.38, 'glow', IVORY, 'ulrfb')
    # Suspended directional sign at the carpet transition.
    for x in (-2.6, 2.6):
        m.tube((x, 19, 4.14), (x, 19, 5.45), .025)
    p.board('house', 0, 19, 3.1, 6, 1)
    p.board('exit', 0, 19, 3.1, 6, 1, 180)
    p.put('bin_', -7.8, 18)
    p.put('bin_', 16.9, 18)
    r.story('The last strip of tile gives way to a trail of gold diamonds.', *p.xy(0, 18, .01))


def concessions(p):
    r, m = p.r, p.m
    p.solid('snack bar', 4, 16, 16, 16.2, HEIGHT, '#293449')
    p.put('counter', 10, 12.6, L=12, d=.9, h=1, panel=1, stone=True, body=WINE, top=IVORY)
    for x, key in zip((5.65, 8.55, 11.45, 14.35), ('corn', 'pair', 'sweet', 'cold')):
        p.board(key, x, 15.97, 2.45, 2.76, 1.55)
    p.board('brand', 10, 16.23, 2.5, 9, 1.5, 180)
    for x in (14.55, 15.32):
        p.put('cooler', x, 15.62, color=RED)
    for x in (6, 12):
        p.put('till', x, 12.6, z=1, solid=False)
        p.put('cup_tower', x+.32, 12.65, z=1, color=RED)
        # Illuminated three-tier candy rack, individually boxed sweets.
        m.box(x+.68, x+2, 11.91, 12.2, 0, .92, 'metal', INK, 'df')
        p.solid('candy', x+.68, x+2, 11.91, 12.15, .92)
        for j, color in enumerate(('#ec5858', '#608bc1', '#f59339')):
            z = .18+.25*j
            m.box(x+.68, x+2, 11.9, 12.2, z-.04, z, 'metal', STEEL)
            for i in range(7):
                a = x+.71+.18*i
                m.box(a, a+.16, 11.94, 12.09, z, z+.18, 'gloss', color, 'db')
                m.quad(a+.02, a+.14, z+.06, z+.12, 11.935, 'paint', IVORY)
        m.box(x+.68, x+2, 11.9, 12.2, .88, .92, 'glow', IVORY)
    p.guest(6, 11.5, 180, 'order')
    p.guest(6, 13.7, 0, 'till', 'staff')
    r.act('buy', *p.xy(6, 11.5), -TURN-180, 'buy popcorn',
          goods=[['classic popcorn', 7], ['large tub', 9], ['fountain drink', 5]])
    # Twin kettles with warming lights, glazed fronts and a bed of corn.
    for x in (8.9, 10.35):
        m.box(x-.68, x+.68, 12.26, 12.98, 1, 1.16, 'metal', STEEL)
        m.box(x-.68, x+.68, 12.26, 12.98, 2, 2.21, 'gloss', RED)
        m.box(x-.62, x+.62, 12.32, 12.92, 1.96, 2, 'glow', GOLD)
        for a in (x-.65, x+.65):
            for y in (12.29, 12.95):
                m.box(a-.03, a+.03, y-.03, y+.03, 1.16, 2, 'metal', STEEL)
        m.quad(x-.62, x+.62, 1.16, 2, 12.3, 'pane', IVORY)
        m.tube((x, 12.62, 1.76), (x, 12.62, 2), .05)
        m.tube((x, 12.62, 1.57), (x, 12.62, 1.78), .19, .25, 12, 'chrome', STEEL)
        m.box(x-.61, x+.61, 12.34, 12.88, 1.16, 1.34, 'paint', GOLD)
        for i in range(60):
            a, y = x+r.rng.uniform(-.56, .56), r.rng.uniform(12.39, 12.82)
            m.box(a-.05, a+.05, y-.05, y+.05, 1.33, r.rng.uniform(1.37, 1.44),
                  'paint', r.rng.choice((GOLD, IVORY, '#ffdb71')), 'd')
    r.story('A few kernels are still jumping in the second kettle.', *p.xy(10.35, 12.4, 1.6))


def arcade(p):
    p.board('game', -8.59, 9, 2.46, 5, .8, 90)
    for i in range(6):
        y = 5+1.45*i
        color = '#327c92' if i%2 else WINE
        m = Mesh()
        m.run([(-.48, 0), (-.48, 1), (-.25, 1.1), (-.25, 1.73),
               (-.45, 1.8), (-.45, 2.12), (.48, 2.12), (.48, 0)], -.48, .48, 'paint', color)
        m.quad(-.41, .41, 1.15, 1.7, -.26, 'glow', '#234567')
        m.quad(-.44, .44, 1.82, 2.09, -.46, 'sign', WHITE, p.sign['race' if i%2 else 'stars'])
        for j in range(5):
            a = -.36+j*.15
            z = 1.25+.08*((i+j*3)%5)
            m.quad(a, a+.09, z, z+.055, -.27, 'glow', GOLD if j%2 else '#5cdbdd')
        m.box(-.48, .48, -.68, -.25, .94, 1.1, 'gloss', INK)
        m.tube((-.23, -.47, 1.1), (-.23, -.47, 1.25), .022)
        m.tube((-.23, -.47, 1.24), (-.23, -.47, 1.31), .046, slot='gloss', color=RED)
        for x in (.1, .22, .34):
            m.tube((x, -.49, 1.1), (x, -.49, 1.13), .04, slot='glow', color=GOLD)
        m.box(-.1, .1, -.51, -.48, .42, .72, 'metal', INK)
        m.quad(-.045, .045, .57, .64, -.52, 'glow', RED)
        p.m.add(m, (-8.05, y, 0), 90)
        p.solid('arcade', -8.53, -7.37, y-.48, y+.48, 2.12)
    p.guest(-6.9, 5, -90, 'play')
    p.r.act('look', *p.xy(-6.9, 6.45), 90-TURN, 'check the high score')
    p.r.story('VALLEY RUN still has the same three initials in every slot.', *p.xy(-7.78, 6.45, 1.5))


def hadley_recliner(m):
    """36 triangles. Armrests enclose the cushion sides and support the back."""
    art = Sheet('sign')
    m.box(-.37, .37, -.47, .32, 0, .46, 'weave', '#984052', 'lrfd')
    m.quad(-.37, .37, 0, .46, -.47, 'sign', WHITE, art['foot'])
    for a in (-.49, .37):
        m.box(a, a+.12, -.47, .32, 0, .64, 'gloss', '#33252c', 'du')
        m.flat(a, a+.12, -.47, .32, .64, 'sign', WHITE, art['arm'])
    # Inclined back, closed on the aisle sides. Its bottom sits on the seat.
    left, right = -.37, .37
    profile = [(.13, .46), (.32, .46), (.49, 1.26), (.30, 1.26)]
    for x, side in ((left, profile[::-1]), (right, profile)):
        m.poly([(x, y, z) for y, z in side], 'weave', '#843749')
    for a, b in zip(profile[1:], profile[2:]):
        m.poly([(left, *a), (left, *b), (right, *b), (right, *a)], 'weave', '#843749')
    u, v, U, V = art['back']
    m.poly([(left, *profile[0]), (right, *profile[0]),
            (right, *profile[3]), (left, *profile[3])],
           'sign', WHITE, uv=[(u, v), (U, v), (U, V), (u, V)])


def auditorium(p, number, a, b, rear):
    """Offset entrance opens into a side aisle. Front and back banks face away."""
    m = p.m
    y, end, direction = (27, 40, 1) if rear else (21.8, -3.8, -1)
    center = (a+b)/2
    door = a+1.45
    p.solid('acoustic wall', a, door-1, y, y+.2, HEIGHT, WINE)
    p.solid('acoustic wall', door+1, b, y, y+.2, HEIGHT, WINE)
    p.portal(door, y, 2)
    face, yaw = (y-.04, 0) if rear else (y+.24, 180)
    p.board(str(number), door, face, 2.75, 1, 1, yaw)
    title = ('OXBOW', 'ROUTE 9', 'FIRST FROST')[number%3]
    p.board(title, door+2.3, face, .83, 1.18, 1.77, yaw)
    # Brass trim and illuminated poster case.
    for z in (.23, 3.95):
        m.box(door+1.06, b, face-.025, face+.025, z, z+.055, 'metal', GOLD)
    for x in (door+1.6, door+3):
        m.box(x-.035, x+.035, face-.06, face+.06, .81, 2.7, 'glow', IVORY)
    lo, hi = (27.2, end) if rear else (end, 21.8)
    p.solid('sound isolation', a, a+.2, lo, hi, HEIGHT, INK)
    # Masking around the unlit projection surface and a low black stage.
    screen = end-direction*.32
    width = (b-a)*.39
    m.box(center-width, center+width, screen-.08, screen+.08, .68, 5.38, 'paint', '#090910')
    m.box(center-width+.17, center+width-.17, screen-.1, screen+.1,
          .87, 5.19, 'weave', '#4d505b')
    p.solid('screen base', center-width, center+width, screen-.28, screen+.28, .86, INK)
    # Recessed running lights above the two side aisles. No point
    # sources in the houses. Keep the screens themselves non-emissive.
    for edge in (a+1.15, b-1.15):
        m.box(edge-.46, edge+.46, lo+.5, hi-.5, 5.42, HEIGHT, 'paint', INK, 'u')
        m.box(edge-.34, edge+.34, lo+.58, hi-.58, 5.4, 5.42, 'glow', '#e6b49c', 'ulrfb')
    for j in range(2 if rear else 4):
        v = y+direction*(3.5+j*5.5)
        m.box(a+1.61, b-1.61, v-.22, v+.22, 5.61, HEIGHT, 'paint', INK, 'u')
        m.box(a+1.62, b-1.62, v-.14, v+.14, 5.59, 5.61, 'glow', '#e8c4a8', 'ulrfb')
    for side in (a+.24, b-.06):
        for j in range(3 if rear else 6):
            v = y+direction*(2.6+j*3.55)
            # Flat acoustic fabric and raised luminous strips face the aisle.
            face = 'l' if side < center else 'r'
            m.box(side-.02, side+.02, v-1.3, v+1.3, .5, 5.3, 'weave', '#372434', 'udfb'+face)
            m.box(side-.04, side+.04, v-.09, v+.09, 1.8, 2.52, 'glow', '#d58152', face)
    count = 7 if rear else 10
    for j in range(4 if rear else 8):
        v = y+direction*(2.45+2.14*j)
        for i in range(count):
            x = center+(i-(count-1)/2)*1.03
            if i in (0, count-1) and j == 0:
                continue  # wheelchair bays by the rear crossover
            p.put('hadley_recliner', x, v, 180 if rear else 0)
        for x in (center-count*.515-.18, center+count*.515+.18):
            m.flat(x-.07, x+.07, v-.04, v+.04, .008, 'glow', GOLD)


def halls(p):
    m = p.m
    for a, b in [(-8.8, -8.6), (17.8, 18)]:
        p.solid('lobby wall', a, b, -3.8, -.2, HEIGHT, '#ddcfb2')
        p.solid('lobby wall', a, b, 0, 22, HEIGHT, '#ddcfb2')
    # Dark lining against the left auditorium.
    m.box(-8.82, -8.8, -3.8, 21.8, 0, HEIGHT, 'weave', INK, 'du')
    for i, (a, b) in enumerate([(-42, -25.4), (-25.4, -8.8), (18, 34), (34, 50)]):
        auditorium(p, i+1, a, b, False)
    for i in range(8):
        auditorium(p, 5+i, -42+11.5*i, -30.5+11.5*i, True)
    for y in (22.36, 26.64):
        m.flat(-42, 50, y-.035, y+.035, .006, 'weave', GOLD)
    for x in (-42, 50):
        p.board('range', x, 24.5, 1.8, 4.6, 1.16, 90 if x < 0 else -90)
    for i in range(46):
        x = -41+2*i
        for y in (23, 24.5, 26):
            m.flat(x-.22, x+.22, y-.22, y+.22, .005, 'weave', '#bc4851', turn=45)
            m.flat(x-.1, x+.1, y-.1, y+.1, .008, 'weave', GOLD, turn=45)
        if i%3 == 0:
            m.box(x-1.3, x+1.3, 24.28, 24.72, 5.64, HEIGHT, 'glow', IVORY, 'u')


def build():
    graphics()
    load_props()
    prop(solid=[(-.49, .49, -.47, .49, 0, 1.26)],
         seats=[(0, -.09, .46, 0)])(hadley_recliner)
    point, outline = survey()
    r = Room('cinemark', 'Cinemark Hadley at Hampshire Mall', RECORD, ENTRY, INWARD,
             outline, HEIGHT, kind='cinema', sign='CINEMARK', hours=[[11, 24]],
             sound='Popcorn kettles, arcade chimes and low ventilation',
             access=dict(way='walk', doorType='hinge', why='Shared mall vestibule, inferred theater interior.'),
             wear=0, seed=528)
    r.info['door'] = dict(width=2.1, height=2.4, wall=.24)
    r.info['spawn'] = dict(x=0, y=1.45, yaw=180)
    wall = r.wall(0, .24)
    r.door(wall, wall.u(0), 2.1, 2.4, kind='open', depth=.24, frame=STEEL, leaves=2)
    r.shell(('plaster', INK), ('weave', '#602034'), ('paint', '#181923'),
            (INK, .16), cell=2.6)
    p = Plan(r, point)
    lobby(p)
    concessions(p)
    arcade(p)
    halls(p)
    r.m.add(p.m, point(0, 0, 0), TURN)
    for x, y, k, lm, reach in [(-3, -7, 4100, 12500, 14), (11, -7, 4100, 11000, 13),
                               (-3, 6, 3900, 14000, 15), (10, 6, 4000, 14500, 14),
                               (10, 13.7, 3300, 10000, 9), (-27, 24.5, 2900, 5200, 19),
                               (3, 24.5, 3100, 7400, 19), (34, 24.5, 2900, 5200, 19)]:
        r.light(*point(x, y, 5.15), K=k, lm=lm, size=.65, range=reach, of='downlight')
    r.view('door', (0, 1.45, 1.65), point(1, -3, 1.95), 82)
    r.view('concessions', point(3, 5, 1.65), point(10, 13, 2.1), 78)
    r.view('hall', point(-4, 24, 1.65), point(9, 25, 1.9), 80)
    r.view('auditorium', point(-5.9, 28.3, 1.65), point(-1.75, 39, 2.3), 80)
    return r


if __name__ == '__main__':
    build().save()
