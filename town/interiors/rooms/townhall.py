"""Amherst Town Hall, public lobby and gallery (#528).

Pinned west landing, bearing and paired opening from the exterior survey.
The GIS ring of toa-9484 runs about .30 m west of that recessed threshold.
Only model a public subset inside it, stopping at the service windows.
Department floors: https://www.amherstma.gov/321/Town-Buildings
Central Services and the gallery follow the brief. No dimensioned plan:
all interior geometry, door height, sash positions, exhibits, hours and
lighting are interpretations. No private office plans or source photographs.
"""
import math
import os
import sys

from PIL import ImageDraw, ImageFont

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from lib import H, Room, building

sys.path.insert(0, H + '/tex')
from ink import Pack, hills

OAK, WALNUT, BRASS = '#815132', '#502f22', '#b89657'
GREEN, IVORY = '#214740', '#fff0cf'
DEPTH, WIDTH, HEIGHT = .32, 1.854, 2.5


def font(size):
    for path in ('DejaVuSerif-Bold.ttf', '/Library/Fonts/Georgia Bold.ttf',
                 '/System/Library/Fonts/Supplemental/Georgia Bold.ttf'):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            pass
    return ImageFont.load_default(size=size)


def signs():
    pack = Pack('sign_townhall', 1024, 1024, back=GREEN)
    _, d = pack.new('directory', 590, 640, GREEN)
    d.rectangle((8, 8, 581, 631), outline=BRASS, width=4)
    d.text((295, 56), 'AMHERST TOWN HALL', IVORY, font(36), anchor='mm')
    rows = [('FIRST FLOOR', 'Town Clerk    /    Finance', 'Human Resources / Human Rights'),
            ('MEZZANINE', 'Town Manager'),
            ('SECOND FLOOR', 'Conservation    /    Planning', 'Inspection Services'),
            ('LOWER LEVEL', 'Information Technology')]
    y = 105
    for title, *lines in rows:
        d.line((48, y, 542, y), BRASS, 2)
        d.text((295, y+27), title, '#edc885', font(23), anchor='mm')
        for line in lines:
            y += 36
            d.text((295, y+27), line, IVORY, font(27), anchor='mm')
        y += 74

    for key, label in [('central', 'CENTRAL SERVICES'), ('clerk', 'TOWN CLERK'),
                       ('show', 'AMHERST  /  VALLEY LIGHT')]:
        _, d = pack.new(key, 620, 85, GREEN)
        d.rectangle((4, 4, 615, 80), outline=BRASS, width=3)
        d.text((310, 43), label, IVORY, font(34 if key == 'show' else 43), anchor='mm')

    _, d = pack.new('form', 240, 312, '#f4edd8')
    d.text((120, 25), 'AMHERST', GREEN, font(24), anchor='mm')
    d.text((120, 57), 'RECORD REQUEST', GREEN, font(18), anchor='mm')
    for i, field in enumerate(('Birth     Marriage     Death', 'Name', 'Date', 'Copies', 'Signature')):
        d.text((16, 82+i*43), field, GREEN, font(13))
        d.line((16, 114+i*43, 222, 114+i*43), GREEN)
    # Original seasonal studies of the valley, with small letterpress titles.
    for i, (title, sky, fields) in enumerate([
            ('FORT RIVER', ('#f8c68b', '#687899'), ('#778099', '#655d76', '#88563a', '#433a46')),
            ('HOLYOKE RANGE', ('#f0dcc1', '#7798a3'), ('#58767b', '#426260', '#808752', '#354b39')),
            ('HADLEY FIELDS', ('#e0d6c4', '#8793a6'), ('#87929c', '#646376', '#aa9588', '#ded5bd'))]):
        im = hills(400, 266, 528+i, sky, fields)
        d = ImageDraw.Draw(im)
        d.rectangle((0, 233, 400, 266), IVORY)
        d.text((200, 250), title, GREEN, font(17), anchor='mm')
        pack.add('valley'+str(i), im)
    # A figure-ground exhibit from the same local survey used for placement.
    _, d = pack.new('survey', 450, 420, '#efe3c5')
    d.rectangle((9, 9, 440, 410), outline=GREEN, width=3)
    d.text((225, 40), 'TOWN HALL', GREEN, font(29), anchor='mm')
    d.line((83, 80, 83, 343), BRASS, 22)
    d.text((225, 378), 'BOLTWOOD AVENUE', GREEN, font(22), anchor='mm')
    ring = building('toa-9484')['ring']
    d.polygon([(250+7*x, 227-7*y) for x, y in ring], GREEN)
    d.polygon([(150, 176), (180, 183), (150, 190)], '#aa4131')
    d.text((137, 160), 'WEST', GREEN, font(14), anchor='mm')
    pack.save()


def hall(r):
    west = r.wall(0, DEPTH)
    r.info['door'] = dict(width=WIDTH, height=HEIGHT, wall=DEPTH)
    r.door(west, west.u(0), WIDTH, HEIGHT, kind='open', depth=DEPTH,
           frame=OAK, case=.14, floor='#a89a85')
    for x in (2.05, 4.8, 7.9):
        r.window(west, west.u(x), 1.32, 1.12, 3.18, DEPTH, (1, 2), OAK)
    r.shell(wall=('plaster', '#e4d6ba'), floor=('concrete', '#c7bba5'),
            skirt=(WALNUT, .18), dado=('grain', OAK, .91, WALNUT),
            crown=(OAK, .16), cell=.7)
    m = r.m
    # Reeding and corner blocks stay entirely outside the leaf sweep.
    for side in (-1, 1):
        x = side*(WIDTH/2+.07)
        m.box(x-.07, x+.07, DEPTH, DEPTH+.052, 0, .27, 'grain', WALNUT)
        for shift in (-.032, 0, .032):
            m.tube((x+shift, DEPTH+.024, .27), (x+shift, DEPTH+.024, HEIGHT),
                   .008, slot='grain', color=OAK)
        z = HEIGHT+.084
        m.box(x-.07, x+.07, DEPTH+.034, DEPTH+.06, HEIGHT, HEIGHT+.168,
              'grain', WALNUT)
        m.tube((x, DEPTH+.06, z), (x, DEPTH+.075, z), .059, n=20, slot='grain', color=OAK)
        m.tube((x, DEPTH+.075, z), (x, DEPTH+.083, z), .026, n=16, color=BRASS)
    # Panel stiles and a continuous picture rail under the plaster cornice.
    for wall in r.walls:
        count = max(1, round(wall.L/.64))
        for i in range(1, count):
            u = i*wall.L/count
            if wall is west and abs(u-west.u(0)) < WIDTH/2+.18:
                continue
            x, y = wall.at(u, .009)
            dx, dy = (.028, .009) if abs(wall.t[0]) > .5 else (.009, .028)
            m.box(x-dx, x+dx, y-dy, y+dy, .18, .88, 'grain', OAK)
        x0, y0 = wall.at(0)
        x1, y1 = wall.at(wall.L, .034)
        m.box(min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1),
              3.44, 3.49, 'grain', WALNUT)
    # Terrazzo divider strips turn into the gallery at a compass inlay.
    for side in (-1, 1):
        x, y = side*1.12, 3+side*1.12
        for a, b in [(.34, 1.88), (4.12, 7)] if side > 0 else [(.34, 7)]:
            m.flat(x-.035, x+.035, a, b, .001, 'gloss', GREEN)
        m.flat(1.155, 9.45, y-.035, y+.035, .001, 'gloss', GREEN)
    def point(angle, length):
        return (length*math.cos(angle), 3+length*math.sin(angle), .0015)

    for i in range(0, 16, 2):
        a = i*math.pi/8
        radius = .86 if i % 4 == 0 else .6
        m.poly([(0, 3, .0015), point(a, radius), point(a+math.pi/8, .24)],
               'gloss', GREEN)
        m.poly([(0, 3, .0015), point(a+math.pi/8, .24), point(a+math.pi/4, radius)],
               'gloss', BRASS)
    # Cased opening between the lobby and long exhibition bay.
    for y in (.52, 5.4):
        for half, bottom, top in [(.2, 0, .3), (.145, .3, 2.86), (.2, 2.86, 3.06)]:
            m.box(3-half, 3+half, y-half, y+half, bottom, top, 'grain', OAK)
        r.block(2.8, 3.2, y-.2, y+.2, 0, 3.06, 'gallery pier')
    m.box(2.85, 3.15, DEPTH, 5.6, 3.25, r.h, 'plaster', '#e4d6ba')
    m.box(2.8, 3.2, DEPTH, 5.6, 3.06, 3.25, 'grain', WALNUT)


def service(r):
    m = r.m
    # Public writing ledge, recessed panels and two pass-throughs.
    m.box(-3, 3, 7.18, 7.65, 0, .79, 'grain', WALNUT)
    m.box(-3, 3, 7, 7.76, .79, .84, 'gloss', '#53615b', b=.012)
    r.block(-3, 3, 7, 7.76, 0, 2.64, 'service windows')
    for i in range(10):
        x = -2.7+i*.6
        m.box(x-.257, x+.257, 7.152, 7.18, .11, .72, 'grain', OAK, b=.009)
    for x in (-2.94, -2.1, -.9, 0, .9, 2.1, 2.94):
        m.box(x-.06, x+.06, 7.3, 7.44, .84, 2.4, 'grain', OAK)
    m.box(-3, 3, 7.25, 7.49, 2.4, 2.76, 'grain', WALNUT)
    m.box(-3, 3, 7.21, 7.53, 2.76, 2.83, 'grain', OAK)
    for x, key in [(-1.5, 'central'), (1.5, 'clerk')]:
        for a, b, sill in [(-1.38, -.66, .84), (-.54, .54, 1.04), (.66, 1.38, .84)]:
            m.quad(x+a, x+b, sill, 2.4, 7.37, 'pane', '#d6eaeb')
            m.box(x+a, x+b, 7.35, 7.39, sill, sill+.025, 'metal', BRASS)
        r.put('picture', x, 7.25, z=2.42, name=key, sheet='sign', w=1.96, f=.019)
        # Brass speaking grille and document tray.
        m.tube((x, 7.34, 1.52), (x, 7.38, 1.52), .099, n=24, color=BRASS)
        for i in range(-2, 3):
            z = 1.52+i*.023
            m.box(x-.06, x+.06, 7.336, 7.34, z, z+.009, 'paint', '#332d24')
        m.box(x-.21, x+.21, 7.07, 7.67, .84, .852, 'metal', BRASS)
        r.spot('stand', x, 6.44, 180, does='desk')
        r.spot('stand', x, 8.33, 0, 'staff', does='desk')
    # Clerk's stamp and ink pad on the inner lip, visible through the glass.
    m.box(1.92, 2.16, 7.48, 7.63, .84, .868, 'paint', GREEN, b=.005)
    m.box(1.98, 2.1, 7.51, 7.6, .868, .896, 'grain', OAK)
    m.lathe([(.025, .896), (.012, .93), (.029, .96), (.024, .98), (0, .99)],
            12, (2.04, 7.555), 'gloss', WALNUT)
    r.put('flat_paper', 1.5, 7.26, z=.852, sheet='sign', name='form', w=.21)
    r.act('talk', -1.5, 6.42, 180, 'Ask Central Services for directions')
    r.act('read', 1.5, 6.42, 180, 'Read the Clerk’s record request form')
    r.story('A record request waits halfway through the Clerk’s window.', 1.5, 7.26, .86)


def public_area(r):
    north, gallery = r.wall(-3, 3), r.wall(6, 5.6)
    r.hang('picture', north, north.u(2.55), 1.05, name='directory',
           sheet='sign', w=1.23, frame=WALNUT, f=.055)
    r.hang('clock', north, north.u(2.55), 2.91, r=.26, rim=BRASS)
    r.spot('stand', -2, 2.55, 90, does='browse')
    r.act('read', -2, 2.55, 90, 'Find a department in Town Hall')
    r.story('The Town Manager has a whole line for the mezzanine.', -2.95, 2.55, 1.69)
    r.put('bench', -2.65, 4.42, yaw=90, L=1.8, wood=OAK)
    r.put('bench', 6.4, .78, yaw=180, L=2.1, wood=OAK)
    for i, x in enumerate((4.42, 6.4, 8.38)):
        r.hang('picture', gallery, gallery.u(x), 1.04, name='valley'+str(i),
               sheet='sign', w=1.36, frame=WALNUT, mat=.08, f=.047)
        r.spot('stand', x, 4.25, 180, does='browse')
    r.hang('picture', gallery, gallery.u(6.4), 2.51, name='show',
           sheet='sign', w=2.4, f=.025)
    r.story('Three seasons of the valley end in snow over the Hadley fields.', 8.38, 5.55, 1.6)
    r.act('look', 6.4, 4.1, 180, 'Study the ridgeline in Valley Light')

    end = r.wall(9.5, 3)
    r.hang('picture', end, end.u(3), 1.31, name='survey', sheet='sign',
           w=1.27, f=.06, frame=WALNUT)
    # Forms station at the gallery end, with green blotter and tethered pen.
    r.put('table', 9.14, 3, yaw=-90, w=2, d=.63, h=.77, top=OAK)
    m = r.m
    m.box(8.88, 9.35, 2.49, 3.51, .77, .776, 'weave', GREEN)
    r.put('flat_paper', 9.08, 3, yaw=-90, z=.776, name='form', sheet='sign', w=.215)
    m.tube((9.25, 3.33, .776), (9.25, 3.33, .8), .052, color=BRASS)
    m.pipe([(9.25, 3.33, .8), (9.21, 3.4, .783), (9.08, 3.35, .783),
            (9.05, 3.25, .783)], .003, color='#302521')
    m.tube((9.05, 3.25, .783), (8.92, 3.21, .783), .007, color=BRASS)
    for i in range(3):
        y = 2.24+i*.27
        m.box(9.36, 9.43, y-.12, y+.12, .77, 1.07, 'grain', WALNUT)
        m.box(9.37, 9.42, y-.105, y+.105, 1.07, 1.18-i*.03, 'leaf', IVORY)
    r.spot('stand', 8.22, 3, -90, does='read')
    r.act('read', 8.22, 3, -90, 'Check the form before visiting the Clerk')


def lighting(r):
    for x, y in [(0, 3), (0, 5.95), (5, 3), (8, 3)]:
        r.put('pendant', x, y, z=r.h, drop=1.05, r=.31, shade_=GREEN)
        r.m.lathe([(.02, 3.79), (.14, 3.84), (.19, 3.9)], 24, (x, y), 'metal', BRASS)
        r.light(x, y, 2.78, 3000, 2050, .28, 6, x == 0, of='opal pendant')
    r.put('tube_light', 0, 8.12, z=r.h, yaw=90, L=3.6)
    r.light(0, 8.12, 3.71, 3800, 1750, .46, 5, of='counter task light')
    for x in (2.05, 4.8, 7.9):
        r.light(x, .52, 2.14, 5600, 1100, .65, 5, of='west sash')


def build():
    signs()
    # A 1.55 m return aisle on the north end connects the two staff spots.
    outline = [(-3, DEPTH), (9.5, DEPTH), (9.5, 5.6), (3, 5.6), (3, 8.9), (-4.55, 8.9),
               (-4.55, 5.45), (-3, 5.45)]
    r = Room('townhall', 'Amherst Town Hall', 'toa-9484', (-315.726, 1608.852),
             87.989, outline, 3.9, floor=2.02, seed=528, kind='civic',
             sign='Amherst Town Hall', hours=[[8, 17]], sun=268,
             sound='Footsteps on terrazzo, low voices behind glass',
             access=dict(way='walk', doorType='hinge', measured='West entry pin, heading, landing and paired width',
                         why='Dynamic paired oak leaves supplied by Unity'),
             inferred='Public plan, opening heights, windows, furniture, art, lighting and hours',
             spawn=dict(x=0, y=1.55, yaw=180), wear=.38)
    hall(r)
    service(r)
    public_area(r)
    lighting(r)
    r.shadows()
    r.view('door', (0, 1.55, 1.62), (0, 7.3, 1.55), 78)
    r.view('services', (-1.84, 4, 1.6), (.1, 7.3, 1.52), 80)
    r.view('gallery', (3.45, 1.65, 1.65), (6.5, 5.25, 1.55), 80)
    r.view('west', (2, 4.93, 1.64), (-1.2, 1.22, 1.46), 85)
    return r


if __name__ == '__main__':
    build().save()
