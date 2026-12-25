"""Simple shapes for the pictures only: what the game already has (its own models are not in this repository) and parked cars."""
import math
C = dict(iron='#26292b', wood='#7d6548', red='#a8332a', blue='#25518c', steel='#9da1a2', green='#2e4a3a')
def make(m, n):
    B = m.box; T = m.tube
    if n[:3] == 'car': return car(m, *n.split(':')[1:])
    if n == 'hydrant': m.lathe([(.16, 0), (.16, .05), (.11, .07), (.11, .55), (.14, .57), (.12, .68), (.04, .76), (0, .78)], n=14, slot='paint', color=C['red']); T((-.2, 0, .42), (.2, 0, .42), .06, n=10, slot='paint', color=C['red']); T((0, -.2, .4), (0, 0, .4), .075, n=10, slot='paint', color='#d8d6cc')
    elif n == 'mailbox': B(-.05, .05, -.05, .05, 0, 1.0, 'wood', C['wood']); B(-.1, .1, -.25, .25, 1.0, 1.2, 'metal', C['iron'])
    elif n == 'collection_box': B(-.27, .27, -.27, .27, .12, 1.0, 'paint', '#1f3f7a', 'u'); m.extrude([(-.27, 1.0)] + [(-.27 * math.cos(k * math.pi / 8), 1.0 + .27 * math.sin(k * math.pi / 8)) for k in range(1, 8)] + [(.27, 1.0)], -.27, .27, 'paint', '#1f3f7a'); [B(x - .03, x + .03, y - .03, y + .03, 0, .12, 'metal', C['iron']) for x in (-.22, .22) for y in (-.22, .22)]
    elif n == 'wheeled_bin': m.extrude([(-.24, .08), (.22, .08), (.3, .98), (-.3, .98)], -.27, .27, 'metal_panel', '#2d4a78'); B(-.3, .3, -.34, .34, .98, 1.05, 'metal_panel', '#26406a'); T((-.29, .22, .1), (.29, .22, .1), .1, n=10, slot='metal', color='#1a1b1c')
    elif n == 'crate': [B(-.3, .3, -.22, .22, z, z + .1, 'wood', C['wood']) for z in (0, .14, .28)]; B(-.27, .27, -.19, .19, 0, .36, 'wood', '#5d4c37')
    elif n == 'bench':
        for y in (-.2, -.08, .04): B(-.9, .9, y, y + .1, .42, .46, 'wood', C['wood'])
        for z in (.56, .7): B(-.9, .9, .19, .23, z, z + .1, 'wood', C['wood'])
        for x in (-.75, .75): B(x - .03, x + .03, -.22, .26, .36, .42, 'metal', C['iron']); B(x - .03, x + .03, -.2, -.14, 0, .36, 'metal', C['iron']); B(x - .03, x + .03, .2, .27, 0, .82, 'metal', C['iron'])
    elif n == 'litter_bin': m.lathe([(.23, 0), (.26, .1), (.26, .8), (.28, .84), (.2, .95), (.12, .97)], n=16, slot='metal', color=C['iron'])
    elif n == 'meter': T((0, 0, 0), (0, 0, 1.05), .03, n=8, slot='metal', color=C['steel']); B(-.08, .08, -.06, .06, 1.05, 1.32, 'metal', '#4a4f53'); B(-.05, .05, -.065, -.06, 1.2, 1.28, 'glass', '#1b2526')
    elif n == 'bike_rack':
        for x in (-.55, 0, .55): T((x, -.22, 0), (x, -.22, .8), .025, n=8, slot='metal', color=C['iron']); T((x, .22, 0), (x, .22, .8), .025, n=8, slot='metal', color=C['iron']); T((x, -.22, .8), (x, .22, .8), .025, n=8, slot='metal', color=C['iron'])
    elif n == 'bollard': m.lathe([(.1, 0), (.1, .06), (.065, .1), (.065, .85), (.09, .88), (.07, .98), (0, 1.0)], n=12, slot='metal', color=C['iron'])
    elif n == 'planter':
        m.lathe([(.3, 0), (.42, .45), (.45, .5), (.4, .5), (.36, .44), (0, .44)], n=16, slot='concrete', color='#a8a49a')
        for x, y, c in ((-.15, .05, '#b5562d'), (.16, .08, '#c9992f'), (.02, -.17, '#8a3040')): m.lathe([(.08, .44), (.17, .55), (.12, .68), (0, .72)], n=8, center=(x, y), slot='paint', color=c)
    elif n == 'news_boxes': [(B(x - .2, x + .2, -.2, .2, .3, 1.1, 'metal', c), B(x - .15, x + .15, -.206, -.2, .7, 1.0, 'glass', '#2a3436'), B(x - .05, x + .05, -.05, .05, 0, .3, 'metal', C['iron'])) for x, c in ((-.43, C['blue']), (0, '#b9a42f'), (.43, C['red']))]
    elif n == 'cabinet': B(-.45, .45, -.25, .25, 0, .08, 'concrete', '#a5a199'); B(-.42, .42, -.22, .22, .08, 1.3, 'metal', '#7f8a84'); B(-.005, .005, -.225, -.22, .15, 1.25, 'metal', '#3c4440')
    elif n == 'cafe_set':
        T((0, 0, 0), (0, 0, .72), .03, n=8, slot='metal', color=C['iron']); m.lathe([(0, .72), (.35, .72), (.35, .75), (0, .75)], n=18, slot='metal', color='#54585a')
        for s in (-1, 1): B(s * .62 - .19, s * .62 + .19, -.19, .19, .43, .46, 'metal', '#54585a'); [T((s * .62 + a, b, 0), (s * .62 + a, b, .43), .012, n=5, slot='metal', color=C['iron']) for a in (-.17, .17) for b in (-.17, .17)]; B(*sorted((s * .8, s * .83)), -.18, .18, .6, .88, 'metal', '#54585a')
    elif n == 'a_frame': [m.poly(q, 'paint', '#20282a') for q in ([(-.3, -.25, 0), (.3, -.25, 0), (.3, -.02, .95), (-.3, -.02, .95)], [(.3, .25, 0), (-.3, .25, 0), (-.3, .02, .95), (.3, .02, .95)])]; m.poly([(-.22, -.215, .2), (.22, -.215, .2), (.22, -.065, .8), (-.22, -.065, .8)], 'paint', '#d9d4c4')
    else: B(-.3, .3, -.3, .3, 0, 1, 'paint', '#ff00ff')
def car(m, style, color):
    """Parked car, nose along -Y, 4.6 m. style 0 saloon, 1 hatchback, 2 estate or small SUV, 3 pickup."""
    s = int(style); W = .88; L = 2.3; roof = (1.42, 1.48, 1.66, 1.75)[s]; hood = (.86, .9, 1.02, 1.1)[s]; bel = hood + .06
    low = [(-L, .32), (L, .3), (L, .82 if s else .9), (L - .1, hood + .02), (-.95, hood + .04), (-L + .25, hood - .1), (-L, .66)]
    m.extrude(low, -W, W, 'paint', color, smooth=False)
    f0, f1, b1, b0 = {0: (-1.0, -.25, 1.05, 1.75), 1: (-1.05, -.3, 1.55, 2.1), 2: (-1.05, -.4, 1.85, 2.2), 3: (-.95, -.35, .55, .75)}[s]; w = W - .17; z0 = bel - .02
    A = [(-W + .04, f0, z0), (W - .04, f0, z0), (W - .04, b0, z0), (-W + .04, b0, z0)]; T = [(-w, f1, roof), (w, f1, roof), (w, b1, roof), (-w, b1, roof)]
    for i in range(4): j = (i + 1) % 4; m.poly([A[i], A[j], T[j], T[i]], 'glass', '#1c2528')
    m.box(-w - .005, w + .005, f1 - .02, b1 + .02, roof - .02, roof + .035, 'paint', color)
    mid = (f1 + b1) / 2
    for sx in (-1, 1):
        for y0, y1 in ((mid - .04, mid + .05), (b1 - .1, b1 + .02) if s in (1, 2) else (b1 - .02, b1 + .04)):
            q = [(sx * (W - .032), y0, z0), (sx * (W - .032), y1, z0), (sx * (w + .008), y1, roof - .01), (sx * (w + .008), y0, roof - .01)]; m.poly(q if sx > 0 else q[::-1], 'paint', color)
        for y in (-1.42, 1.38):
            x0, x1 = sorted((sx * (W - .2), sx * (W + .012))); m.tube((x0, y, .33), (x1, y, .33), .33, n=18, slot='metal', color='#161718'); X = sx * (W + .016); q = [(X, y + .2 * math.cos(6.2832 * k / 12), .33 + .2 * math.sin(6.2832 * k / 12)) for k in range(12)]; m.poly(q if sx > 0 else q[::-1], 'metal', '#a3a7a8')
            q = [(sx * (W + .003), y + .4 * math.cos(math.pi * k / 9), .33 + .4 * math.sin(math.pi * k / 9)) for k in range(10)]; m.poly(q if sx > 0 else q[::-1], 'metal', '#141516')
        m.box(*sorted((sx * .5, sx * .82)), -L + .0, -L + .22, .62, .74, 'glass', '#d9dcd8'); m.box(*sorted((sx * .56, sx * .85)), L - .06, L + .006, .66, .84, 'paint', '#8e1f1a'); m.box(*sorted((sx * W, sx * (W + .14))), -.86, -.7, bel - .02, bel + .12, 'paint', color)
        q = [(sx * (W + .004), -.02, .42), (sx * (W + .004), 0, .42), (sx * (W + .004), 0, hood), (sx * (W + .004), -.02, hood)]; m.poly(q if sx > 0 else q[::-1], 'paint', '#1a1b1c')
    m.box(-.26, .26, L, L + .012, .5, .62, 'paint', '#dedfd9'); m.box(-.55, .55, -L - .006, -L + .02, .42, .58, 'metal', '#17181a'); m.box(-W, W, -L - .03, -L + .1, .3, .42, 'metal_panel', '#2a2c2d'); m.box(-W, W, L - .1, L + .03, .3, .46, 'metal_panel', '#2a2c2d')
    if s == 3: m.box(-W + .08, W - .08, .85, L - .08, hood + .021, hood + .03, 'metal', '#1b1c1d')
