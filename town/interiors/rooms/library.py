"""Jones Library, Amity Street, before expansion.

Jones Library Historical and Photographic Documentation (21 Sep 2025),
DocumentCenter/View/11872, PDF p.53 (Level 1), text pp.11–15.
Measured game threshold only. Inferred and compressed public plan, finishes,
lighting and furniture. The stair is scenery. The fire, overdue book and
town puzzle belong to the game.
"""

import math
import os
import random
import sys
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from lib import H, Mesh, Room, Sheet, gaps, shelf_z

sys.path.insert(0, H + '/tex')
from ink import Pack, paper, hand, font

OAK, DARK, PLASTER, CREAM = '#784629', '#48291d', '#e3d6b8', '#f5efdd'
DADO = ('grain', OAK, 1.02, DARK)
HALL = 4.35


def text(d, x, y, label, face, size, color, fit=None):
    # Keep the fallback local to this atlas. Pillow can resolve fonts by name.
    while True:
        try:
            f = font(face, size)
        except OSError:
            for family in ('DejaVuSerif.ttf', 'Times New Roman.ttf'):
                try:
                    f = ImageFont.truetype(family, size)
                    break
                except OSError:
                    pass
            else:
                f = ImageFont.load_default()
        if not fit or f.getlength(label) <= fit or size <= 6:
            break
        size -= 1
    d.text((x, y), label, font=f, fill=color, anchor='mm')


def signs():
    p = Pack('sign_library', 2048, 1024, back='#4a3a2a')
    im = paper(110, 220, '#f2e9c8', 1, 3)
    d = ImageDraw.Draw(im)
    for i, t in enumerate(('OUT', 'SINCE', '14 OCT', '1987', 'STILL')):
        hand(d, 55, 16 + i * 40, t, 17, '#24425a', 2, i, 'c')
    p.add('gap', im)
    im = paper(420, 150, '#e6dcc0', 2, 4)
    d = ImageDraw.Draw(im)
    d.rectangle([5, 5, 414, 144], outline='#6e2f2a', width=3)
    text(d, 210, 36, 'WE KEEP ITS PLACE', 'serif', 32, '#3a2418')
    text(d, 210, 78, 'One book is still out. It is missed.', 'serifi', 22, '#3a2418')
    text(d, 210, 112, 'There is no fine. There is a chair.', 'serifi', 22, '#3a2418')
    p.add('held', im)
    im = paper(330, 120, '#ece4cf', 3, 4)
    d = ImageDraw.Draw(im)
    d.rectangle([5, 5, 324, 114], outline='#3a2418', width=3)
    text(d, 165, 46, 'SILENCE', 'serif', 50, '#3a2418')
    d.line([(50, 50), (280, 42)], fill='#77736c', width=4)
    hand(d, 165, 84, 'QUIET IS ENOUGH', 17, '#6a665e', 2, 1, 'c')
    p.add('silence', im)
    im = paper(300, 110, '#dfe6dc', 4, 4)
    d = ImageDraw.Draw(im)
    for i, t in enumerate(('ONE PIECE MISSING.', 'IT IS THE LIBRARY.', 'PLEASE LOOK DOWN.')):
        hand(d, 150, 12 + i * 31, t, 16, '#7a1f1c', 2, i, 'c')
    p.add('piece', im)
    im = paper(420, 70, '#4a2a18', 5, 5)
    d = ImageDraw.Draw(im)
    text(d, 210, 36, 'JONES LIBRARY', 'serif', 42, '#ecd9a4', fit=390)
    p.add('name', im)
    for i, (key, label) in enumerate(
        [
            ('west', "CHILDREN'S ROOM"),
            ('return', 'RETURNS'),
            ('north', 'FICTION'),
            ('valley', 'Pioneer Valley'),
            ('picture', 'Picture Books'),
            ('novels', 'Novels  A–M'),
            ('novels2', 'Novels  N–Z'),
        ]
    ):
        im = paper(320, 62, '#26493f', 10 + i, 4)
        d = ImageDraw.Draw(im)
        d.rectangle((4, 4, 315, 57), outline='#ccb480', width=2)
        text(d, 160, 30, label, 'serif', 32, '#fff0cf', fit=296)
        p.add(key, im)
    # Reuse the kit's illustrated spines at reading distance. Pack the shadows,
    # uneven heights and call labels into strips alongside the room signs.
    sheet = Sheet('print')
    rng = random.Random(9631)
    with Image.open(H + '/tex/print.png') as atlas:
        spines = []
        for key in sheet.like('spine_'):
            u, v, U, V = sheet[key]
            spines.append(
                atlas.crop(
                    (
                        int(u * atlas.width),
                        int((1 - V) * atlas.height),
                        round(U * atlas.width + 0.5),
                        round((1 - v) * atlas.height + 0.5),
                    )
                )
            )
        for row in range(18):
            strip = Image.new('RGB', (600, 132), '#271c16')
            draw = ImageDraw.Draw(strip)
            x = 0
            while x < strip.width:
                width = rng.randint(13, 32)
                top = rng.randint(0, 24)
                strip.paste(rng.choice(spines).resize((width - 1, 132 - top)), (x, top))
                if rng.random() < 0.72:
                    draw.rectangle((x + 1, 107, x + width - 3, 122), fill='#ded5b9')
                    for y in (110, 113, 116):
                        draw.line((x + 3, y, x + rng.randint(6, width - 4), y), fill='#63584a')
                x += width
            p.add(f'row_{row}', strip)
    p.save()


def case(r, x, y, yaw=0, *, w, h, seed, n=6, sign=None):
    # Keep the kit's full-depth carcase, dividers, sign and collision volume.
    # Each row needs only its visible face and the page edges seen from above.
    r.put('bookcase', x, y, yaw, w=w, h=h, n=n, full=(0,), sign=sign)
    m = Mesh()
    art = Sheet('sign')
    half = w / 2 - 0.025
    for i, z in enumerate(shelf_z(h, n)):
        top = z + (h - 0.08) / n - 0.05
        row = (seed * 7 + i * 5) % 18
        front = -0.12 + 0.004 * (row % 4)
        m.quad(-half, half, z, top, front, 'sign', '#ffffff', art[f'row_{row}'])
        m.flat(-half, half, front, 0.128, top, 'grain', '#cdbb99')
    r.m.add(m, (x, y, 0), yaw)


def panels(w):
    m = Mesh()
    for a, b in gaps(0, w.L, [(l - 0.12, h + 0.12) for l, h, z, _ in w.holes if z < 1.02]):
        count = max(1, round((b - a) / 0.76))
        for i in range(count):
            l = a + i * (b - a) / count + 0.062
            h = a + (i + 1) * (b - a) / count - 0.062
            if h - l > 0.14:
                m.quad(l, h, 0.22, 0.94, -0.003, 'grain', DARK)
                m.box(l + 0.024, h - 0.024, -0.019, -0.004, 0.244, 0.916, 'grain', '#895436', 'b')
    w.add(m)


def pilaster(m, x, y, h):
    m.box(x - 0.14, x + 0.14, y - 0.09, y, 0, h, 'paint', CREAM, 'bdu')
    for i in range(-3, 4):
        u = x + i * 0.032
        m.quad(u - 0.008, u + 0.008, 0.33, h - 0.32, y - 0.091, 'paint', '#c6b798')
    for z in (0, h - 0.29):
        m.box(x - 0.165, x + 0.165, y - 0.12, y, z, z + 0.27, 'paint', CREAM, 'b')
        m.box(x - 0.19, x + 0.19, y - 0.15, y, z + 0.25, z + 0.29, 'paint', '#dfcfac', 'b')
    for i in range(8):
        a = i * math.pi / 4
        m.tube(
            (x, y - 0.125, h - 0.16),
            (x + 0.083 * math.cos(a), y - 0.125, h - 0.16 + 0.083 * math.sin(a)),
            0.018,
            0.008,
            5,
            'paint',
            '#c6ae83',
            '',
        )


def arch(r):
    # Fill the upper corners of the rectangular portal on both faces.
    m = r.m
    for side in (-1, 1):
        pilaster(m, side * 1.72, 8.1, 2.6)

    def point(i):
        x = 1.55 * (i / 12 - 1)
        return x, 2.6 + math.sqrt(2.6525**2 - x * x) - 2.1525

    for i in range(24):
        x, z = point(i)
        u, v = point(i + 1)
        for y, back in ((8.1, False), (8.28, True)):
            for lo, hi, c in ((0, 0.16, CREAM), (0.16, 0.19, '#b69763'), (0.19, None, PLASTER)):
                p = [
                    (x, y, z + lo),
                    (u, y, v + lo),
                    (u, y, v + hi if hi else 3.35),
                    (x, y, z + hi if hi else 3.35),
                ]
                m.poly(p[::-1] if back else p, 'paint', c)
        m.poly([(x, 8.1, z), (x, 8.28, z), (u, 8.28, v), (u, 8.1, v)], 'paint', CREAM)
        m.tube(
            ((x + u) / 2, 8.1, (z + v) / 2 + 0.08),
            ((x + u) / 2, 8.078, (z + v) / 2 + 0.08),
            0.032,
            0.023,
            6,
            'metal',
            '#ba9659',
        )
    m.box(-0.13, 0.13, 8.01, 8.1, 3.055, 3.36, 'paint', CREAM, 'b', 0.015)


def staircase(r):
    m = r.m
    # Closed string and landing. Block the flights as a whole on this level.
    r.block(-4.18, -1.99, 5, 10.3, 0, 4.1, 'walnut stair')
    # The wall-side skirt and handrail rise with the treads.
    m.pipe([(-4.085, 5, 1.02), (-4.085, 9, 3.74)], 0.045, 8, 'grain', DARK)
    for i in range(4):
        y = 5.25 + i
        z = 1.02 + 0.68 * (y - 5)
        m.tube((-4.18, y, z), (-4.085, y, z), 0.023, 0.023, 6, 'metal', '#ad874c')

    m.box(-3.34, -2, 9, 10.3, 0, 2.72, 'grain', OAK, 'd')
    for i in range(16):
        y = 5 + i * 0.25
        z = (i + 1) * 0.17
        m.box(-4.18, -2, y, y + 0.25, 0, z, 'grain', OAK, 'bld')
        m.box(-4.18, -1.97, y - 0.025, y + 0.25, z - 0.04, z, 'grain', '#a46a40', 'ld')
        m.tube((-2, y + 0.12, z - 0.105), (-1.976, y + 0.12, z - 0.105), 0.044, 0.03, 8, 'grain', '#b57c49')
        m.lathe(
            [(0.03, z), (0.02, z + 0.17), (0.042, z + 0.28), (0.018, z + 0.37), (0.022, z + 0.91)],
            7,
            (-2.05, y + 0.125),
            'grain',
            DARK,
        )
    # Balustrade across the outer edge of the quarter landing.
    for i in range(1, 7):
        for x, y in ((-2.05, 9 + i * 0.174), (-2.05 - i * 0.184, 10.22)):
            m.lathe([(0.026, 2.72), (0.04, 3.02), (0.019, 3.15), (0.021, 3.72)], 6, (x, y), 'grain', DARK)
    for i in range(3):
        x = -3.34 - i * 0.28
        m.box(x - 0.28, x, 9, 10.3, 0, 2.89 + i * 0.17, 'grain', OAK, 'd')
    for x, y, z in ((-2.05, 5, 0.17), (-2.05, 9, 2.72), (-2.05, 10.22, 2.72), (-3.34, 10.22, 2.72)):
        m.lathe(
            [
                (0.085, z),
                (0.07, z + 0.19),
                (0.094, z + 0.28),
                (0.045, z + 0.58),
                (0.064, z + 0.88),
                (0.105, z + 0.94),
                (0.06, z + 1),
                (0, z + 1.06),
            ],
            12,
            (x, y),
            'grain',
            DARK,
        )
    m.pipe(
        [
            (-2.05, 5, 0.995),
            (-2.05, 9, 3.715),
            (-2.05, 10.22, 3.715),
            (-3.34, 10.22, 3.715),
            (-4.18, 10.22, 4.225),
        ],
        0.055,
        8,
        'grain',
        DARK,
    )
    # Brass cord across the foot keeps the ground-floor boundary visible.
    m.tube((-4.09, 4.96, 0.16), (-4.09, 4.96, 1), 0.035, 0.035, 8, 'metal', '#b89350')
    m.pipe([(-4.09, 4.96, 0.93), (-3.07, 4.96, 0.76), (-2.05, 4.96, 0.93)], 0.022, 6, 'weave', '#802e25')


def ceilings(r):
    m = r.m
    # Leave headroom above the turn without exposing a playable upper floor.
    for x0, x1, y0, y1 in [
        (-9, 4.3, 0.2, 7.8),
        (-9, -4.18, 7.8, 11.5),
        (-1.94, 4.3, 7.8, 11.5),
        (-4.18, -1.94, 10.5, 11.5),
    ]:
        m.box(x0, x1, y0, y1, HALL, HALL + 0.18, 'plaster', CREAM, 'u')
    m.box(-4.18, -1.94, 7.8, 10.5, 5.98, 6.1, 'plaster', CREAM, 'u')
    for x in (-4.18, -1.94):
        m.box(x - 0.04, x + 0.04, 7.8, 10.5, HALL + 0.18, 5.98, 'plaster', PLASTER, 'du')
    for y in (7.8, 10.5):
        m.box(-4.18, -1.94, y - 0.04, y + 0.04, HALL + 0.18, 5.98, 'plaster', PLASTER, 'du')
    m.box(-9, 4.3, 11.5, 11.68, HALL, 4.8, 'plaster', PLASTER, 'fdu')
    m.box(4.3, 4.48, 11.5, 23, HALL, 4.8, 'plaster', PLASTER, 'du')
    # The court rises above the surrounding stack rooms to a glazed lantern.
    for x, X, y, Y in [
        (-9, -3.6, 11.5, 23),
        (3.6, 10.5, 11.5, 23),
        (-3.6, 3.6, 11.5, 13),
        (-3.6, 3.6, 21, 23),
    ]:
        m.box(x, X, y, Y, 4.8, 5, 'plaster', CREAM, 'u')
    for x in (-3.6, 3.6):
        for y in (13, 21):
            m.box(x - 0.16, x + 0.16, y - 0.16, y + 0.16, 0, 4.8, 'paint', '#e1d8bf', 'du')
            m.box(x - 0.24, x + 0.24, y - 0.24, y + 0.24, 0, 0.24, 'grain', DARK, 'd')
            m.box(x - 0.28, x + 0.28, y - 0.28, y + 0.28, 4.52, 4.8, 'paint', CREAM, 'u')
            r.block(x - 0.24, x + 0.24, y - 0.24, y + 0.24, 0, 4.8, 'atrium column')
        m.box(x - 0.12, x + 0.12, 13, 21, 4.64, 5, 'grain', OAK)
    for y in (13, 21):
        m.box(-3.6, 3.6, y - 0.12, y + 0.12, 4.64, 5, 'grain', OAK)
        p = [(-3.6, y, 5), (3.6, y, 5), (0, y, 6.7)]
        m.poly(p if y == 21 else p[::-1], 'pane', '#deedf3')
    for a, b, c, d in [(-3.6, 5, 0, 6.7), (0, 6.7, 3.6, 5)]:
        m.poly([(a, 13, b), (a, 21, b), (c, 21, d), (c, 13, d)], 'pane', '#e2eef2')
        for y in range(13, 22):
            m.tube((a, y, b), (c, y, d), 0.075, 0.075, 6, 'paint', CREAM)
        for i in range(3):
            x = a + (c - a) * i / 3
            z = b + (d - b) * i / 3
            m.tube((x, 13, z), (x, 21, z), 0.045, 0.045, 6, 'metal', '#827961')
    for y in (15, 17, 19):
        m.tube((-3.6, y, 4.89), (3.6, y, 4.89), 0.036, 0.036, 6, 'metal', DARK)
        m.tube((0, y, 4.89), (0, y, 6.68), 0.026, 0.026, 6, 'metal', DARK)


def architecture(r):
    front = r.wall(0, 0.2)
    r.door(front, front.u(0), 1.21, 2.46, kind='open', depth=0.2, frame=CREAM, case=0.105)
    for x in (-1.04, 1.04):
        r.window(front, front.u(x), 0.56, 0.78, 2.46, 0.18, (1, 4), CREAM, case=0.05)
    r.window(front, front.u(0), 2.64, 2.63, 3.14, 0.18, (5, 0), CREAM, sill=False)
    for x, y in [
        (-9, 2),
        (-9, 6),
        (-9, 9.5),
        (10.5, 14),
        (10.5, 18),
        (10.5, 21.5),
        (-6, 23),
        (0, 23),
        (7.6, 23),
    ]:
        w = r.wall(x, y)
        r.window(w, w.u(x, y), 1.62, 1.14, 3.65, 0.18, (2, 3), CREAM)
    r.shell(('plaster', PLASTER), ('boards', '#a5754e'), None, (DARK, 0.16), DADO, cell=1, turn=True)

    def wall(*ends):
        return r.partition(*ends, t=0.18, wall=('plaster', PLASTER), skirt=(DARK, 0.16), dado=DADO, top=HALL)

    def opening(w, u, width, h=2.65, case=0.11):
        r.door(w, u, width, h, 'open', 0.18, CREAM, out=False, case=case)

    west = wall(-4.18, 0.2, -4.18, 11.5)
    opening(west, west.u(3.8), 1.82)
    r.window(west, west.u(1.42), 1.58, 1.1, 2.62, 0.18, (3, 3), CREAM)
    screen = wall(-4.18, 2.5, 4.3, 2.5)
    opening(screen, screen.u(0), 2.1, 2.5)
    for x in (-2.68, 2.68):
        r.window(screen, screen.u(x), 2.44, 1.1, 2.56, 0.18, (5, 3), CREAM)
        pilaster(r.m, x / 2, 2.5, 3.24)
    r.window(screen, screen.u(0), 2.1, 2.69, 3.15, 0.18, (4, 0), CREAM, sill=False)
    # Scalloped muntins in the white transoms, with a reeded lintel below.
    for w, width, z in ((front, 2.64, 2.63), (screen, 2.1, 2.69)):
        trim = Mesh()
        for i in range(5):
            centre = (i - 2) * width / 5
            radius = width / 10 - 0.02
            trim.pipe(
                [
                    (
                        centre + radius * math.cos(j * math.pi / 8),
                        0.137,
                        z + 0.19 + radius * math.sin(j * math.pi / 8),
                    )
                    for j in range(9)
                ],
                0.014,
                5,
                'paint',
                CREAM,
            )
        for i in range(4):
            trim.box(
                -width / 2,
                width / 2,
                -0.045,
                -0.02,
                z - 0.142 + i * 0.023,
                z - 0.13 + i * 0.023,
                'paint',
                CREAM,
                'b',
            )
        w.add(trim, w.u(0))
    hall = wall(-1.94, 8.1, 4.3, 8.1)
    opening(hall, hall.u(0), 3.1, 3.35, 0)
    r.m.box(-1.95, -1.94, 8.1, 8.28, 0, HALL, 'paint', CREAM, 'rdu')
    # Enclose the back of the flight beside the returns hall.
    side = wall(-1.76, 8.28, -1.76, 11.5)
    rear = wall(-9, 11.5, 4.3, 11.5)
    opening(rear, rear.u(-6.6), 2.36)
    opening(rear, rear.u(0), 2.72, 3.05)
    r.window(rear, rear.u(2.91), 2.13, 1.15, 2.85, 0.18, (3, 2), CREAM)
    fiction = wall(4.48, 11.5, 4.48, 23)
    # A surviving divided-light window between the former ell and addition.
    r.window(fiction, fiction.u(17.2), 2.15, 2.28, 3.96, 0.18, (4, 2), CREAM)
    for y in (14, 20.5):
        opening(fiction, fiction.u(y), 2.46, 3.06)
    for w in (west, screen, hall, side, rear, fiction):
        r.shell2(w)
    for w in r.walls + r.parts:
        panels(w)
        m = Mesh()
        z = HALL if w.i < 0 or w.at(w.L / 2)[1] < 11.5 else 4.8
        m.run(
            [(0, z - 0.21), (-0.035, z - 0.21), (-0.035, z - 0.15), (-0.14, z - 0.04), (-0.14, z), (0, z)],
            0,
            w.L,
            'paint',
            CREAM,
        )
        w.add(m)
    arch(r)
    staircase(r)
    ceilings(r)
    for w, u, key, z, width in [
        (screen, screen.u(0), 'name', 3.32, 1.94),
        (west, west.u(3.8), 'west', 2.88, 1.4),
        (rear, rear.u(2.91), 'return', 3.05, 1.24),
        (rear.back, rear.back.u(-6.6), 'west', 2.89, 1.46),
        (fiction.back, fiction.back.u(14), 'north', 3.3, 1.18),
    ]:
        r.hang('picture', w, u, z, name=key, sheet='sign', w=width, f=0.035)
    r.put('mat', 0, 1.25, w=1.94, d=1.24)
    r.put('rug', 0, 5.48, 90, w=4.68, d=2.42, color='#863f32')


def circulation(r):
    east = r.wall(4.3, 6)
    r.hang('picture', east, east.u(5.75), 1.72, name='silence', sheet='sign', w=0.65)
    r.story('SILENCE, says the sign. Somebody has corrected it in pencil: quiet is enough.', 4.26, 5.75, 1.8)
    # A cork rail and local notices over the sorting cart.
    r.m.box(4.24, 4.3, 9.04, 11.22, 1.36, 2.46, 'grain', DARK, 'r')
    r.m.box(4.23, 4.24, 9.1, 11.16, 1.42, 2.4, 'weave', '#b88852', 'r')
    for y, z, name, width, tilt in [
        (9.43, 1.94, 'poster_dance', 0.45, -3),
        (10, 1.97, 'poster_table', 0.46, 2),
        (10.58, 1.94, 'poster_kazoo', 0.43, -1),
        (10.99, 1.72, 'note_4', 0.2, 4),
    ]:
        r.hang('paper', east, east.u(y), z, 0.07, name=name, w=width, tilt=tilt)
    r.hang('clock', east, east.u(10.13), 2.98, r=0.23, t=(4, 41))
    r.put('gap_shelf', 4.1, 5.75, -90)
    r.story(
        'A small case with one row of books and a gap of exactly one. The card says how long it has been waiting.',
        4,
        5.75,
        1.05,
    )
    r.put('tall_clock', 4.08, 7.28, -90, t=(4, 41))
    r.put('card_catalog', 4.02, 3.75, -90)
    r.put('globe', 4.02, 3.75, 0, 1.2)
    r.put('desk', 2.22, 10.32, -90, L=1.98, wood=OAK)
    r.put('picture', 1.86, 10.32, -90, 0.48, name='return', sheet='sign', w=0.9, f=0.025)
    # Brass lip and dark recess of the book drop in the centre panel.
    r.m.box(1.852, 1.876, 10.08, 10.56, 0.79, 0.91, 'metal', '#b89052', 'r')
    r.m.box(1.848, 1.852, 10.1, 10.54, 0.814, 0.886, 'paint', '#221917', 'r')
    r.put('book_stack', 2, 10.77, 10, 1.05, n=5, seed=5)
    r.put('table_lamp', 2, 9.52, -90, 1.05)
    r.put('till', 2.425, 10.23, -90, 0.755, solid=False)
    r.put('cart', 3.82, 10.67, -90)
    r.spot('stand', 3.17, 10.02, 90, 'staff', does='desk')
    r.spot('stand', 1.14, 10.35, -90, does='desk')
    r.spot('stand', 3.28, 5.75, -90, does='read')
    r.act(
        'return',
        1.14,
        10.1,
        -90,
        "a book at the desk; this is where Hattie's book goes back",
        activity='overdue',
    )
    r.act('talk', 1.14, 9.74, -90, 'whoever sits at the desk')
    r.act('read', 3.33, 5.65, -90, 'the card in the gap')
    r.act('place', 3.33, 5.85, -90, 'the missing book in its gap', activity='overdue')


def children(r):
    r.put('fireplace', -6.7, 0.47, 180, w=2)
    front = r.wall(-6.7, 0.2)
    r.hang('picture', front, front.u(-6.7), 1.67, name='hill_1', w=1.4, f=0.08)
    r.put('clock', -7.42, 0.2, 180, 1.55, r=0.12, t=(4, 38))
    r.put('book_stack', -6.12, 0.52, 180, 1.37, n=3, seed=4)
    r.put('rug', -6.7, 2.1, w=3.44, d=2.35, color='#42635f')
    for x, yaw in [(-8.05, 45), (-5.35, -45)]:
        r.put('armchair', x, 2.3, yaw, cloth='#586954')
    r.act('look', -6.7, 1.64, 0, 'the fire')
    for i in range(4):
        case(
            r,
            -4.56,
            5.8 + 1.18 * i,
            -90,
            w=1.14,
            h=1.2,
            n=3,
            seed=10 + i,
            sign='picture' if i == 1 else None,
        )
    for y, name in [(5.6, 'hill_0'), (7.47, 'map'), (9.38, 'hill_1')]:
        r.put('picture', -4.36, y, -90, 1.85, name=name, w=1.32, f=0.045)
    r.put('table', -6.92, 6.2, w=1.65, d=1.08, top=OAK, leg=DARK)
    r.put('jigsaw', -6.92, 6.15, 0, 0.75)
    r.put('picture', -6.42, 6.63, 0, 0.75, name='piece', sheet='sign', w=0.27, f=0.01, back=True)
    for x in (-7.38, -6.48):
        r.put('plain_chair', x, 6.99, 0, wood=OAK, seat='#567573')
    r.act('place', -6.92, 5.19, 180, 'the last piece of the town')
    r.spot('stand', -5.26, 8.2, -90, does='browse')
    r.put('rug', -6.73, 9.48, w=3.02, d=2.14, color='#42635f')
    r.put('armchair', -8.04, 9.5, 90, cloth='#a45137')
    r.put('round_table', -7.02, 9.5, r=0.36, h=0.48, top=DARK)
    r.put('open_book', -7.02, 9.5, 90, 0.48)


def stacks(r):
    # The original exterior wall faces the court. Local history on the west,
    # double-sided fiction ranges in the former auditorium to the northeast.
    for i in range(6):
        case(
            r,
            -8.8,
            13.3 + 1.36 * i,
            90,
            w=1.32,
            h=2.14,
            seed=i % 3,
            sign='valley' if i == 2 else None,
        )
    for i in range(4):
        for side in (-1, 1):
            case(
                r,
                7.47 + side * 0.18,
                15.48 + i * 1.18,
                90 * side,
                w=1.14,
                h=2.08,
                seed=i % 3,
                sign=('novels' if side < 0 else 'novels2') if i == 0 else None,
            )
    for i in range(3):
        case(r, 4.68, 16.04 + i * 1.17, 90, w=1.13, h=2.08, seed=i)
    for x, y, yaw in [(6.5, 16.54, -90), (8.53, 18.9, 90), (-8.05, 17, 90)]:
        r.spot('stand', x, y, yaw, does='browse')
    r.act('read', 6.5, 17.7, -90, 'a book from the shelf; time passes')
    r.put('armchair', 6.2, 21.91, 30, cloth='#853e30')
    r.put('armchair', 9, 21.91, -30, cloth='#40615a')
    r.put('round_table', 7.6, 21.85, r=0.48, h=0.6)
    r.put('book_stack', 7.6, 21.85, 0, 0.6, n=4, seed=6)
    for x, y in [(-5.98, 15.48), (-5.98, 19.6), (1.63, 17.2)]:
        r.put('reading_table', x, y, L=2.56, wood=OAK)
        for dx in (-0.79, 0.79):
            for side in (-1, 1):
                r.put('oak_chair', x + dx, y + side * 0.87, 0 if side > 0 else 180, wood=OAK)
        r.put('open_book', x - 0.79, y - 0.33, 0, 0.766)
        r.put('book_stack', x + 0.89, y + 0.32, 12, 0.766, n=3, seed=int(y))
    r.put('flat_paper', 1.03, 17.54, 180, 0.766, name='news', w=0.32)
    # Same missing map tile as props/books.py:jigsaw, just inside the table edge.
    u, v, U, V = Sheet('print')['map']
    uv = (u + 7 * (U - u) / 12, v + 5 * (V - v) / 9, u + 8 * (U - u) / 12, v + 6 * (V - v) / 9)
    r.m.flat(0.423, 0.487, 17.31, 17.374, 0.007, 'print', '#ffffff', uv, 30)
    r.story(
        'A jigsaw of the town lacks one piece; it lies under the first reading table.', 0.455, 17.342, 0.01
    )
    r.act('take', -0.24, 17.34, -90, 'the missing piece of the jigsaw, under the table', item='jigsaw piece')
    # Low shelves below the north window leave the daylight above the spines.
    for i in range(3):
        case(r, (i - 1) * 1.09, 22.79, w=1.05, n=3, h=1.04, seed=i + 4)
    for x, key in [(-3.1, 'hill_0'), (2.42, 'map')]:
        w = r.wall(x, 23)
        r.hang('picture', w, w.u(x), 1.52, name=key, w=1.7, f=0.065)
    for x in (-2.8, 2.8):
        r.put('armchair', x, 21.89, 18 if x < 0 else -18, cloth='#436058')


def build():
    signs()
    r = Room(
        'library',
        'Jones Library, reading room',
        'toa-9631',
        (-484.341, 1550.582),
        357.823,
        [(-9, 0.2), (4.3, 0.2), (4.3, 11.5), (10.5, 11.5), (10.5, 23), (-9, 23)],
        6.7,
        floor=5.831,
        seed=44,
        kind='library',
        sign='Jones Library (real name, from the map)',
        sound='hall, soft: carpet, books, a clock, a fire',
        hours=[[9, 20]],
        access=dict(
            way='walk',
            doorType='hinge',
            measured='Game entrance, heading, opening and top tread. Interior dimensions and furnishings inferred from the 2025 Level 1 plan and descriptions.',
        ),
        sun=195,
    )
    r.info['door'] = dict(width=1.21, height=2.46, wall=0.2)
    r.info['spawn'] = dict(x=0, y=1.3, yaw=180)
    architecture(r)
    circulation(r)
    children(r)
    stacks(r)
    for x, y, z in [(0, 1.36, HALL), (0, 5.78, HALL), (-6.65, 6.2, HALL), (7.5, 17.1, 4.8), (-6, 17.6, 4.8)]:
        r.put('chandelier', x, y, 0, z, r=0.48, n=6)
        r.light(x, y, z - 1.08, 2750, 1650 if y < 2 else 3600, 0.46, 8, y == 5.78, of='chandelier')
    r.light(-6.7, 1, 0.53, 1900, 850, 0.22, 5, True, of='fire', color=[1, 0.55, 0.22])
    r.light(1.89, 9.52, 1.42, 2650, 720, 0.12, 5, of='returns lamp')
    r.light(0, 17, 5.4, 5100, 6800, 1.6, 11, of='glazed atrium')
    r.shadows()
    r.view('door', (0.53, 2.27, 1.64), (-0.71, 7.9, 1.94), 89)
    r.view('fire', (-5.46, 4.58, 1.54), (-6.73, 0.57, 1.29), 75)
    r.view('tables', (-2.95, 12.4, 1.6), (1.58, 18.4, 2.73), 83)
    r.view('desk', (-1.21, 8.75, 1.6), (2.19, 10.1, 1.68), 79)
    return r


if __name__ == '__main__':
    build().save()
