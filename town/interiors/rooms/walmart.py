"""Hadley #2683, Mountain Farms. Run python rooms/walmart.py from interiors.

Measured from cloud_mountain_farms.walmart: x = -23.95 - v, y = u - 113.5.
The side doors share one vestibule. Only the near opening is the game portal.
Inferred from the brief: public sales area (excluding stockroom and side wing),
inner doors, deck, lighting, departments and fixtures. Hours, goods, prices,
staff positions and small stories are game details. All graphics drawn here.
"""
import random
import sys
from pathlib import Path

from PIL import ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'tex'))
from lib import Mesh, Room, Sheet, shade
from ink import Pack

BLUE, NAVY, GOLD = '#0066ac', '#153862', '#ffcf32'
WHITE, STEEL, DARK = '#fafafa', '#abb6bd', '#343d45'
ORANGE = '#ee691c'
HEIGHT = 4.95
# Each range has its own shelf art and assortment, in order across the store.
GOODS = {
    'Seasonal': ('Seeds', 'Bulbs', 'Grow', 'Herbs'),
    'Beauty': ('Curl', 'Soap', 'Care', 'Bath'),
    'Pharmacy': ('First aid', 'Wrap', 'Pads', 'Relief'),
    'Pets': ('Pup', 'Kitty', 'Treats', 'Fish'),
    'Office': ('Paper', 'Pens', 'Ink', 'Notes'),
    'Bedding': ('Twin', 'Queen', 'Linen', 'Cotton'),
    'Kitchen': ('Mix', 'Brew', 'Toast', 'Blend'),
    'Toys': ('Blocks', 'Race', 'Puzzle', 'Dolls'),
    'Crafts': ('Yarn', 'Paint', 'Sew', 'Clay'),
    'Sports': ('Trail', 'Camp', 'Ball', 'Fit'),
    'Auto': ('Wax', 'Oil', 'Wash', 'Shine'),
    'Hardware': ('Drill', 'Tape', 'Tools', 'Bolts'),
    'Pantry': ('Oats', 'Rice', 'Pasta', 'Tea'),
    'Cleaning': ('Fresh', 'Rinse', 'Clean', 'Mop'),
    'Electronics': ('Audio', 'USB', 'Power', 'Play'),
}
COLORS = ('#ef695f', '#237b97', '#8b65aa', '#e79c30', '#62b185', '#37598a',
          '#df548c', '#864338', '#42baca', '#586447')


def text(draw, xy, label, size, width, color):
    for path in ('/usr/share/fonts/opentype/inter/Inter-Bold.otf',
                 '/System/Library/Fonts/Supplemental/Arial Bold.ttf',
                 'DejaVuSans-Bold.ttf'):
        try:
            face = ImageFont.truetype(path, size)
            break
        except OSError:
            continue
    else:
        face = ImageFont.load_default()
    if hasattr(face, 'font_variant') and face.getlength(label) > width:
        face = face.font_variant(size=max(6, int(size * width / face.getlength(label))))
    draw.text(xy, label, font=face, fill=color, anchor='mm')


def artwork():
    pack = Pack('sign_walmart', 2048, 2048)
    for label in (*GOODS, 'Ladies Active', 'Pickup', 'Hadley  #2683', 'Checkout',
                  'Walmart', 'Fitting rooms', 'Exit', 'Low Price', '$8.98', 'Hadley asparagus',
                  *map(str, range(1, 9))):
        yellow = label in ('Ladies Active', 'Seasonal', '$8.98')
        bg = GOLD if yellow else ORANGE if label == 'Pickup' else BLUE
        w = 96 if label.isdigit() else 480
        _, d = pack.new(label, w, 96, bg)
        text(d, (w/2, 46), label, 73, w-26, NAVY if yellow else WHITE)

    # Four shelf levels per bay. Keep price rails at the same elevations
    # across adjacent modules and vary pack sizes, gaps and facings.
    rng = random.Random(2683)
    for i, (dept, products) in enumerate(GOODS.items()):
        for variant in range(2):
            _, d = pack.new(dept+str(variant), 384, 256, DARK)
            for row in range(4):
                base = 63 + 64*row
                d.rectangle((0, base-4, 383, base), '#d6d7d1')
                count = rng.choice((5, 6)) if dept in ('Bedding', 'Kitchen', 'Toys') else rng.randint(8, 12)
                for j in range(count):
                    k = (j//3 + row + variant) % 4
                    x, w = j*384//count, 384//count-2
                    c = COLORS[(i+3*k+variant) % len(COLORS)]
                    y = base-rng.randint(47, 62)
                    if j % 3 == 0:
                        d.rectangle((x, base-4, x+12, base), GOLD)
                        d.line((x+2, base-2, x+6, base-2), DARK)
                    if rng.random() < .055:
                        continue
                    bottle = dept in ('Beauty', 'Cleaning', 'Auto')
                    if bottle:
                        d.rectangle((x+w*.34, y, x+w*.66, y+10), WHITE)
                        y += 8
                    d.rounded_rectangle((x, y, x+w, base-5), 7 if bottle else 2, c)
                    d.rectangle((x+1, y+9, x+w-1, y+21), WHITE)
                    text(d, (x+w/2, y+15), products[k], 11, w-3, NAVY)
                    d.ellipse((x+w*.35, y+23, x+w*.65, y+31), shade(c, 1.35))
                    d.line((x+3, base-9, x+w-4, base-9), shade(c, .72))
            # Steel channels and their shadows live in the shelf artwork.
            for x in (0, 191, 382):
                d.line((x, 0, x, 255), STEEL, 2)
                d.line((x+2, 0, x+2, 255), '#62676a')
            for y in (0, 64, 128, 192):
                d.rectangle((3, y, 381, y+3), '#282e34')
    _, d = pack.new('planting', 300, 170, WHITE)
    text(d, (150, 25), 'ASPARAGUS', 30, 270, '#41692d')
    for x in range(60, 241, 30):
        d.polygon([(x-6, 112), (x, 48), (x+6, 112)], '#648042')
    text(d, (150, 140), 'Wait two springs to harvest', 21, 280, NAVY)
    pack.save()


def board(r, label, x, y, z, width, yaw=0, hanging=True):
    m = Mesh()
    a = width/2
    h = width/r.labels.ratio(label)
    m.box(-a, a, -.025, .025, 0, h, 'paint', DARK, 'fb' if hanging else 'f')
    m.quad(-a, a, 0, h, -.025, 'sign', WHITE, r.labels[label])
    if hanging:
        m.quad(a, -a, 0, h, .025, 'sign', WHITE, r.labels[label])
        for u in (-.76*a, .76*a):
            m.box(u-.009, u+.009, -.009, .009, h, HEIGHT-z, 'metal', STEEL, 'du')
    r.m.add(m, (x, y, z), yaw)


def entrance(r):
    for y in (.18, 15.22):
        wall = r.wall(0, y)
        # The kit centers a 60 mm rail at the transom break. Clear 2.20 m below it.
        r.door(wall, wall.u(0), 2.1, 2.95, kind='open' if y < 1 else 'glass',
               depth=.18, frame=STEEL, leaves=2, transom=.72 if y < 1 else .75, case=.05)
        for x in (-1.45, 1.45):
            r.window(wall, wall.u(x), .70, .02, 2.95, bars=(0, 1),
                     frame=STEEL, sill=False, case=0)
    # The survey cuts across the projecting facade. Deep reveals keep the
    # lining inside the ring and the panes at the modeled v=-21.2 face.
    front = r.wall(-2.16, 7)
    for u, width in ((2.85, 3.6), (6.75, 1.35), (8.05, 1.05), (9.1, .85), (12.5, 3.7)):
        r.window(front, front.u(15.4-u), width, .02 if u == 8.05 else 1.45,
                 3.05, depth=.59, bars=(2 if width > 3 else 0, 0), frame=STEEL, sill=False, case=0)
    for u in (109.5, 133.3, 142.5, 151, 180.8):
        w = r.wall(4.15, u-113.5)
        tall = u == 180.8
        r.window(w, w.u(u-113.5), 4.2 if tall else 3.4, .02 if tall else .8,
                 2.9, bars=(3 if tall else 2, 0), frame=STEEL, sill=False)
    r.shell(('plaster', '#edece6'), ('tile', '#e2dfd6'), ('tin', '#dedfdd'),
            (DARK, .15), cell=6.4)
    m = r.m
    # Two clear passages through the inner screen. Aluminum kick plates,
    # safety stripes and a dropped soffit over the sliding tracks.
    for a, b in ((.18, 2.5), (5.5, 9.9), (12.9, 15.22)):
        r.block(3.89, 4.01, a, b, 0, 3.15, 'glass screen')
        m.box(3.93, 3.97, a, b, .18, 2.95, 'pane', '#d4e4ea')
        for z, h in ((0, .18), (1, .065), (2.95, .2)):
            m.box(3.89, 4.01, a, b, z, z+h, 'paint', BLUE if z == 1 else STEEL)
        for y in (a+.04, (a+b)/2, b-.04):
            m.box(3.9, 4, y-.035, y+.035, .18, 2.95, 'metal', STEEL)
    m.box(3.8, 4.1, .18, 15.22, 3.15, HEIGHT, 'paint', BLUE, 'u')
    m.box(-2.16, 3.8, .18, 15.22, 3.42, 3.5, 'paint', WHITE, 'u')
    for y in (4, 11.4):
        m.box(3.8, 4.1, y-1.5, y+1.5, 2.94, 3.15, 'paint', BLUE)
    board(r, 'Hadley  #2683', 3.76, 4, 2.98, 2.1, -90, False)
    board(r, 'Exit', 4.14, 11.4, 2.98, 2, 90, False)
    for y in (1.62, 13.78):
        m.flat(-1.64, 1.64, y-1.42, y+1.42, .004, 'weave', DARK)
    r.put('bench', -1.84, 4.2, 90, L=2.1, wood=BLUE)
    # Nested carts share the long rails. Only the leading wire basket
    # and the last cart's back are exposed along the line of travel.
    for y in (8.6, 10.2):
        r.block(-2.02, 1.52, y-.34, y+.34, 0, 1.03, 'carts')
        m.box(-2, 1.35, y-.28, y+.28, .46, .48, 'metal', STEEL)
        for side in (-1, 1):
            v = y+side*.28
            m.box(-2, 1.45, v-.02, v+.02, .16, .20, 'metal', STEEL)
            for z in (.48, .66, .84):
                m.box(-2, 1.35, v-.01, v+.01, z, z+.018, 'metal', STEEL)
            for j in range(26):
                x = -2+j*.133
                m.box(x, x+.012, v-.01, v+.01, .48, .84, 'metal', STEEL, 'du')
            m.box(-2, -1.86, v-.03, v+.03, 0, .16, 'gloss', DARK, 'ud')
        for x in (-2, 1.35):
            for j in range(-2, 3):
                v = y+j*.105
                m.box(x, x+.012, v-.01, v+.01, .48, .84, 'metal', STEEL, 'du')
            for z in (.66, .84):
                m.box(x, x+.015, y-.28, y+.28, z, z+.018, 'metal', STEEL)
        for i in range(8):
            x = -1.13+i*.35
            for v in (y-.28, y+.28):
                m.box(x, x+.04, v-.02, v+.02, .2, 1, 'metal', STEEL, 'ud')
                m.box(x-.01, x+.12, v-.03, v+.03, 0, .16, 'gloss', DARK, 'ud')
            m.box(x-.02, x+.05, y-.32, y+.32, .98, 1.03, 'gloss', BLUE)
            m.box(x-.28, x, y-.28, y+.28, .61, .65, 'gloss', BLUE, 'lr')


def service(r):
    m = r.m
    m.box(4.2, 4.36, -7.7, -.4, 0, 3.75, 'paint', ORANGE)
    r.block(4.2, 4.36, -7.7, -.4, 0, 3.75, 'Pickup wall')
    board(r, 'Pickup', 4.4, -4, 2.42, 4.5, 90, False)
    r.put('counter', 6.65, -4, 90, L=4.6, d=.82, body=BLUE, top=WHITE)
    r.put('till', 6.7, -3, 90, .95, solid=False)
    for i in range(7):
        y = -6.1+i*.67
        for j in range(1+i%3):
            z = .1+j*.48
            m.box(4.37, 4.99, y-.32, y+.32, z-.1, z, 'paint', DARK)
            m.box(4.4, 4.94, y-.28, y+.28, z, z+.38, 'grain', '#bd905d')
            m.box(4.94, 4.95, y-.03, y+.03, z, z+.38, 'paint', '#a37746')
            m.box(4.94, 4.95, y+.05, y+.23, z+.1, z+.24, 'paint', WHITE)
        r.block(4.37, 4.99, y-.32, y+.32, 0, z+.38, 'parcels')
    r.spot('stand', 5.75, -3, -90, 'staff', does='pickup')
    r.act('talk', 7.7, -3, 90, 'ask about a pickup')
    r.story('Seven parcels for one dorm. The smallest has the most tape.', 4.96, -4, .38)

    board(r, 'Checkout', 9.4, 15, 3.14, 4)
    board(r, 'Walmart', 4.21, 24.5, 3.15, 5, 90, False)
    for i in range(8):
        y = 17+i*3.35
        # Belt feeds toward the vestibule. Recessed scale, divider stick,
        # customer card reader and a lower bagging shelf at the discharge.
        r.block(7, 11.4, y-.46, y+.46, 0, .95, 'checkout')
        m.box(7.1, 11.3, y-.37, y+.37, 0, .18, 'paint', DARK, 'du')
        m.box(7, 11.4, y-.44, y+.44, .18, .74, 'paint', BLUE)
        m.box(7, 8.2, y-.46, y+.46, .74, .78, 'metal', STEEL)
        m.box(8.2, 11.4, y-.46, y+.46, .74, .93, 'metal', STEEL)
        m.box(9, 11.3, y-.39, y+.39, .93, .94, 'paint', DARK)
        m.box(9.4, 9.46, y-.31, y+.31, .94, .98, 'paint', GOLD)
        m.box(8.4, 8.9, y-.23, y+.23, .93, .94, 'gloss', NAVY)
        m.box(8.49, 8.76, y-.035, y+.035, .94, .945, 'glow', '#ef4545')
        r.put('till', 8.35, y+.28, 0, .93, solid=False)
        r.put('till', 8.94, y-.29, 180, .93, scale=.7, solid=False)
        m.box(7.23, 7.3, y+.33, y+.4, .78, 2.65, 'metal', STEEL)
        board(r, str(i+1), 7.27, y+.365, 2.65, .64, 90, False)
        for j in range(3):
            x = 7.5+j*.19
            for a in (x, x+.15):
                m.box(a, a+.01, y-.24, y+.24, .78, 1.09, 'grain', '#d2ac74')
            for v in (y-.24, y+.23):
                m.box(x+.01, x+.15, v, v+.01, .78, 1.09, 'grain', '#c49c61')
    r.spot('stand', 8.45, 17.96, 0, 'staff', does='till')
    r.spot('stand', 8.6, 15.85, 180, does='order')
    r.spot('stand', 10.3, 15.85, 180, does='queue')
    r.act('buy', 8.95, 15.85, 180, 'pay at lane one',
          goods=[['batteries', 4], ['notebook', 2], ['oats', 3], ['T-shirt', 8.98]])
    r.story('One paper bag is already open for the next person through lane one.', 7.58, 17, 1)


def clothing(r):
    board(r, 'Ladies Active', 13, 4, 2.74, 4.4, -90)
    board(r, 'Fitting rooms', 19, -7.71, 2.55, 4, 180, False)
    for x in (15, 17.6, 20.2, 22.8):
        r.m.box(x-1, x+1, -7.78, -7.68, 0, 2.32, 'paint', STEEL)
        r.m.box(x-.91, x+.91, -7.68, -7.61, .19, 2.25, 'paint', NAVY)
        r.m.box(x+.65, x+.74, -7.61, -7.55, .93, 1.08, 'metal', STEEL)
        r.block(x-1, x+1, -7.78, -7.55, 0, 2.32, 'changing stall')
    for i in range(3):
        x = 14+i*3.55
        for j in range(9):
            y = -4+j*3.85
            m = r.m
            r.block(x-.42, x+.42, y-1, y+1, 0, 1.53, 'activewear')
            for v in (y-.94, y+.94):
                m.box(x-.42, x+.42, v-.04, v+.04, 0, .065, 'metal', DARK)
                m.box(x-.02, x+.02, v-.02, v+.02, .065, 1.52, 'chrome', STEEL)
            m.box(x-.02, x+.02, y-1, y+1, 1.49, 1.53, 'chrome', STEEL)
            # Two grouped facings per color. Extend the sleeves at the
            # shoulders and keep a distinct silhouette for the leggings.
            for k in range(6):
                v = y-.74+k*.296
                c = COLORS[(k//2+2*i+j) % len(COLORS)]
                if k%2:
                    c = shade(c, .89)
                m.box(x-.018, x+.018, v-.01, v+.01, 1.36, 1.5, 'metal', DARK, 'du')
                if (i+j)%3 == 2:
                    m.box(x-.19, x+.19, v-.13, v+.13, 1.19, 1.37, 'weave', c)
                    for a in (-.18, .012):
                        m.box(x+a, x+a+.17, v-.125, v+.125, .4, 1.19, 'weave', c, 'u')
                else:
                    m.box(x-.23, x+.23, v-.13, v+.13, .65+.03*(k%3), 1.13, 'weave', c, 'u')
                    m.box(x-.36, x+.36, v-.13, v+.13, 1.13, 1.37, 'weave', c)
                if k in (0, 5):
                    side = -1 if k == 0 else 1
                    m.quad(x+.1+.03*side, x+.1-.03*side, 1.22, 1.33,
                           v+.133*side, 'paint', WHITE)
    board(r, '$8.98', 14, 7.55, 1.85, 1.5, -90)
    r.spot('stand', 13, 7.55, -90, does='browse')
    r.story('The running shirts are sorted by color. Every pair starts a new shade.', 14, 7.55, 1.25)


def aisle(r, x, y, length, dept, index):
    """Double-sided bays with recessed stock, projecting decks and end displays."""
    a, b = x-length/2, x+length/2
    m = r.m
    r.block(a-.29, b+.29, y-.59, y+.59, 0, 1.96, 'shelf')
    # A single plinth and cap span the end displays. Both long faces
    # keep four rows of individually drawn products, tags and dividers.
    m.box(a-.24, b+.24, y-.5, y+.5, 0, .14, 'paint', DARK, 'du')
    m.box(a-.29, b+.29, y-.59, y+.59, .14, .22, 'paint', STEEL, 'd')
    m.box(a-.29, b+.29, y-.56, y+.56, 1.94, 1.96, 'paint', WHITE)
    n = round(length/2.5)
    for side in (-1, 1):
        q = Mesh()
        for j in range(n):
            u = length*(j/n-.5)
            q.quad(u, u+length/n, .22, 1.94, -.51, 'sign', WHITE,
                   r.labels[dept+str((j+index+side//2)%2)])
        # Project the middle price rail at waist height.
        q.box(-length/2, length/2, -.57, -.51, 1.056, 1.08, 'paint', WHITE, 'b')
        r.m.add(q, (x, y, 0), 0 if side < 0 else 180)
        end = Mesh()
        end.box(-.51, .51, -.25, 0, .22, 1.94, 'paint', STEEL, 'bfdu')
        for j in range(2):
            z = .22+j*.86
            end.quad(-.51, .51, z, z+.86, -.25, 'sign', WHITE,
                     r.labels[dept+str((index+j)%2)])
        end.box(-.53, .53, -.29, -.25, 1.052, 1.08, 'paint', STEEL, 'b')
        # A forward row of featured packs faces the approach aisle.
        if side < 0:
            left, bottom, right, top = r.labels[dept+str(index%2)]
            for k in range(2):
                u = -.49+k*.5
                h = .32+.045*((index+k)%2)
                start = left+k*(right-left)/3
                uv = (start, bottom, start+(right-left)/3, bottom+(top-bottom)/4)
                end.box(u, u+.48, -.288, -.25, 1.08, 1.08+h, 'paint', DARK, 'dbf')
                end.quad(u, u+.48, 1.08, 1.08+h, -.288, 'sign', WHITE, uv)
        r.m.add(end, (x+side*length/2, y, 0), 90*side)
    if index%3 == 0:
        board(r, dept, a+.25, y, 2.7, 3.1, -90)
        r.spot('stand', a+2, y-1.2, 180, does='browse')


def departments(r):
    ranges = (('Beauty', 'Pharmacy', 'Pets', 'Office', 'Crafts', 'Toys', 'Pantry', 'Cleaning', 'Auto'),
              ('Bedding', 'Kitchen', 'Sports', 'Toys', 'Electronics', 'Office', 'Pets', 'Auto', 'Hardware'),
              ('Kitchen', 'Bedding', 'Crafts', 'Sports', 'Electronics', 'Toys', 'Hardware', 'Cleaning', 'Pantry'))
    for col, depts in enumerate(ranges):
        for i in range(27):
            aisle(r, 32+17*col, -4+i*3.6, 13, depts[i//3], i)
    board(r, 'Low Price', 15, 44.3, 2.75, 3.5)
    for i in range(3):
        aisle(r, 17.5, 31.5+i*3.6, 9, 'Seasonal', i)
    for i in range(13):
        aisle(r, 15, 45+i*3.6, 14, ('Pantry', 'Cleaning', 'Pets', 'Beauty', 'Office')[i//3], i)
    # Local spring display on the approach to Seasonal. Bundled crowns
    # in slatted flats, with an illustrated planting card.
    board(r, 'Hadley asparagus', 10, 42, 2.35, 3.7, -90)
    r.block(8.4, 11.6, 41.42, 42.58, 0, 1.32, 'spring display')
    m = r.m
    m.box(8.4, 11.6, 41.42, 42.58, 0, .18, 'grain', '#a37b58')
    for i in range(4):
        x = 8.44+i*.79
        for j in range(2):
            y = 41.46+j*.56
            m.box(x, x+.74, y, y+.52, .18, .74, 'grain', '#845e43')
            for z in (.23, .42, .61):
                m.box(x-.01, x+.75, y-.01, y+.53, z, z+.13, 'grain', '#d2b382')
            for k in range(6):
                u = x+.09+(k%3)*.26
                v = y+.12+(k//3)*.26
                h = 1.03+.055*((k+i)%4)
                m.tube((u,v,.74), (u,v,h), .088, .068, 7, 'leaf', '#70894a')
                m.tube((u,v,h), (u,v,h+.08), .068, .012, 7, 'leaf', '#4f7039')
                m.tube((u,v,.86), (u,v,.92), .09, .087, 7, 'paint', GOLD, '')
    m.box(8.4, 8.44, 41.98, 42.02, .18, 1.27, 'grain', '#845e43')
    board(r, 'planting', 8.38, 42, 1.02, .50, -90, False)
    r.story('The planting card says to wait two springs before cutting the first spears.', 8.5, 42, 1)
    r.act('look', 7.5, 42, -90, 'inspect the asparagus crowns')
    # Television wall, scenic demo loop drawn from geometric mountain silhouettes.
    for i in range(12):
        y = 31+i*2
        r.block(75.8, 76.45, y-.98, y+.98, 0, 3.25, 'TV wall')
        r.m.box(75.9, 76.45, y-.98, y+.98, 0, 3.25, 'paint', NAVY)
        for z in (.45, 1.85):
            m = Mesh()
            m.box(-.91, .91, -.08, 0, 0, 1.09, 'paint', DARK)
            m.quad(-.87, .87, .05, 1.04, -.083, 'glow', '#f5af81')
            m.poly([(-.87, -.086, .05), (.87, -.086, .05), (.87, -.086, .46),
                    (.21, -.086, .74), (-.45, -.086, .38), (-.87, -.086, .5)], 'paint', '#766387')
            m.quad(-.87, .87, .05, .29, -.09, 'gloss', '#608da3')
            r.m.add(m, (75.9, y, z), -90)
    board(r, 'Electronics', 75.78, 42, 3.34, 5, -90, False)


def deck(r):
    m = r.m
    for y in range(-4, 94, 12):
        m.box(4.15, 76.5, y-.09, y+.09, 4.53, HEIGHT, 'paint', STEEL, 'u')
        m.box(4.15, 76.5, y-.17, y+.17, 4.5, 4.54, 'paint', WHITE)
    for x in (6, 23.7, 40.5, 57.5, 74.5):
        m.box(x-.08, x+.08, -7.8, 94, 4.35, 4.5, 'paint', STEEL)
        for y in (20, 44, 68):
            if x == 6:
                continue
            r.block(x-.21, x+.21, y-.21, y+.21, 0, 4.35, 'column')
            for z, h, w, c in ((0, .16, .21, DARK), (.16, 1.1, .18, GOLD), (1.1, 4.35, .15, WHITE)):
                m.box(x-w, x+w, y-w, y+w, z, h, 'paint', c, 'd')
    # Visible twin diffusers share broad light sources across structural bays.
    for x in range(6, 76, 4):
        # Continuous raceway suspended from the transverse beams.
        m.box(x-.16, x+.16, -6.8, 93.8, 4.17, 4.28, 'paint', WHITE, 'u')
        for y in range(-4, 93, 6):
            for dx in (-.08, .08):
                m.flat(x+dx+.054, x+dx-.054, y-2.76, min(y+2.76, 93.76), 4.165, 'glow', '#f7fbff')
        for y in range(-4, 94, 12):
            m.box(x-.016, x+.016, y-.016, y+.016, 4.28, 4.53, 'metal', STEEL, 'ud')
    for y in (2, 7.7, 13.4):
        r.put('tube_light', .5, y, z=3.42, L=2.2, solid=False)
    r.light(.5, 7.7, 3.21, 4600, 5500, 1.2, 10, of='vestibule')
    r.light(8, -2, 3.85, 4400, 13000, 1.7, 15, of='Pickup')
    for x, y in ((12, 13), (19, 43), (22, 78), (54, 10), (60, 42), (56, 78)):
        r.light(x, y, 4.02, 4600, 35000, 3, 35, of='fluorescent bank')


def build():
    artwork()
    r = Room('walmart', 'Walmart Hadley #2683', 'ma-113143_900839',
             (-3125.575, 3951.318), 29.5,
             [(-2.16, .18), (4.15, .18), (4.15, -7.8), (76.5, -7.8),
              (76.5, 94), (4.15, 94), (4.15, 15.22), (-2.16, 15.22)],
             HEIGHT, floor=.68, seed=2683, kind='shop', sign='Walmart',
             sound='Cart wheels on tile and checkout scanners', hours=[[6, 23]],
             access=dict(way='walk', doorType='sliding',
                         measured='3.6 m glazed side bay, 2.1 m opening',
                         why='Sliding leaf supplied at integration. Sales layout inferred.'),
             wear=0, sun=120)
    r.info['door'] = dict(width=2.1, height=2.2, wall=.18)
    r.info['spawn'] = dict(x=0, y=1.4, yaw=180)
    r.labels = Sheet('sign')
    entrance(r)
    service(r)
    clothing(r)
    departments(r)
    deck(r)
    r.shadows(.09)
    r.view('door', (0, 1.4, 1.62), (3.95, 4.2, 1.65), 82)
    r.view('active', (6, 4, 1.64), (15, 5, 1.9), 78)
    r.view('checkout', (12, 13.6, 1.62), (8, 18, 1.45), 79)
    r.view('pickup', (11, .6, 1.63), (5, -4.2, 1.65), 76)
    return r


if __name__ == '__main__':
    build().save()
