"""Notice board on two posts under a small roof, both sides full of pinned sheets."""
from _parts import *
NAME = 'notice_board'; KIND = 'prop'; SKIRT = .3; SOLID = [(-.95, .95, -.12, .12)]
def lod0(m, lod=0):
    w = '#5d4a37'
    for x in (-.88, .88): m.box(x - .06, x + .06, -.06, .06, -.3, 2.15, 'wood', w, 'd')
    m.box(-.82, .82, -.035, .035, .85, 1.95, 'wood', '#a68a63'); m.extrude([(-.3, 2.12), (0, 2.32), (.3, 2.12), (.3, 2.16), (0, 2.37), (-.3, 2.16)], -1.08, 1.08, 'wood', '#4b3d30')
    if lod: return
    R = random.Random(5); C = ('#e9e6da', '#d8c65e', '#c9dbe6', '#e3b7a6', '#cfe0c0', '#e9e6da', '#b7c7d9')
    for s in (-1, 1):
        for i in range(6):
            for j in range(3):
                if R.random() < .13: continue
                x = -.68 + i * .27 + R.uniform(-.03, .03); z = 1.03 + j * .34 + R.uniform(-.04, .04); a, b = R.choice(((.1, .14), (.085, .12), (.12, .09))); t = R.uniform(-.1, .1); y = s * (.0405 + .0004 * ((i * 3 + j) % 5)); q = [(x + (u * math.cos(t) - v * math.sin(t)) * 1, y, z + u * math.sin(t) + v * math.cos(t)) for u, v in ((-a, -b), (a, -b), (a, b), (-a, b))]; m.poly(q if s < 0 else q[::-1], 'paint', R.choice(C))
def lod1(m): lod0(m, 1)
