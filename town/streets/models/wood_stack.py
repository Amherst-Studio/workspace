"""Split firewood between two posts, 2 m long, a sheet of old roofing on top."""
from _parts import *
NAME = 'wood_stack'; KIND = 'prop'; SKIRT = .1; SOLID = [(-1.08, 1.08, -.24, .24)]
def lod0(m):
    R = random.Random(9); m.box(-1., 1., -.19, .19, -.1, 1.02, 'wood', '#4d4030', 'du'); [m.box(x - .04, x + .04, -.05, .05, -.1, 1.15, 'wood', '#7c6e58', 'd') for x in (-1.04, 1.04)]
    for s in (-1, 1):
        for j in range(7):
            x = -.99 + (j % 2) * .05
            while x < .9:
                w = R.uniform(.13, .2); z = .04 + j * .143; y = s * (.2 + R.uniform(0, .035)); P = [(x, y, z - .06), (x + w - .02, y, z - .05), (x + w * .8, y, z + .06), (x + w * .2, y, z + .07)]; m.poly(P if s < 0 else P[::-1], 'wood', R.choice(('#b08d60', '#a27f55', '#8f7250', '#bd9a6c'))); x += w
    beam(m, (-1.12, 0, 1.06), (1.12, 0, 1.1), .56, .03, 'roof_seam', '#6f6a63')
def lod1(m): m.box(-1.05, 1.05, -.21, .21, -.1, 1.02, 'wood', '#94754f', 'du'); beam(m, (-1.12, 0, 1.06), (1.12, 0, 1.1), .56, .03, 'roof_seam', '#6f6a63')
