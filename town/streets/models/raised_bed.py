"""Raised vegetable bed 2.4 x 1.2 m after the harvest: kale, a few stakes, straw."""
from _parts import *
NAME = 'raised_bed'; KIND = 'prop'; SKIRT = .12; SOLID = [(-1.22, 1.22, -.62, .62)]
def lod0(m):
    w = '#957b58'; [m.box(-1.22, 1.22, y - .02, y + .02, -.12, .28, 'wood', w, 'd') for y in (-.6, .6)]; [m.box(x - .02, x + .02, -.58, .58, -.12, .28, 'wood', w, 'd') for x in (-1.2, 1.2)]; m.poly([(-1.18, -.58, .23), (1.18, -.58, .23), (1.18, .58, .23), (-1.18, .58, .23)], 'paint', '#54422f')
    R = random.Random(3); blades(m, R, -1.05, .25, -.45, .45, 46, .34, ('#4f6b45', '#5d7a50', '#6b7f4a', '#45603f')); blades(m, R, .3, 1.1, -.5, .5, 24, .12, ('#b9a267', '#a98f58'))
    for x, y in ((.45, -.3), (.8, .3), (1.0, -.1)): rod(m, (x, y, .2), (x + R.uniform(-.05, .05), y, 1.25), .012, '#a48f68', 4, 'wood')
def lod1(m): [m.box(-1.22, 1.22, y - .02, y + .02, -.12, .28, 'wood', '#957b58', 'dlr') for y in (-.6, .6)]; [m.box(x - .02, x + .02, -.58, .58, -.12, .28, 'wood', '#957b58', 'dfb') for x in (-1.2, 1.2)]; m.poly([(-1.18, -.58, .23), (1.18, -.58, .23), (1.18, .58, .23), (-1.18, .58, .23)], 'paint', '#54422f'); blades(m, random.Random(3), -1.05, .25, -.45, .45, 8, .36, ('#4f6b45', '#5d7a50'))
