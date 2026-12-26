"""Dry wall of field stones, 2.4 m section, about 0.7 m high, tumbled at the top: the edge of an old farm lot."""
from _parts import *
NAME = 'stone_wall'; KIND = 'prop'; SOLID = [(-1.2, 1.2, -.32, .32)]; SKIRT = .3
C = ('#8d8a82', '#7f7c74', '#98948a', '#74736d', '#89836f')
def lod0(m):
    R = random.Random(11); m.box(-1.21, 1.21, -.19, .19, -.3, .52, 'stone', '#77746c', 'd')
    for z, c, off in ((.08, .4, 0.), (.38, .32, .3)):                                                                  # two courses, the joints of the upper over the stones of the lower
        for s in (-1, 1):
            for i in range(4): x = -.9 + i * .6 + off * s; x = x - 2.4 if x > 1.15 else x + 2.4 if x < -1.15 else x; stone(m, R, x + R.uniform(-.03, .03), s * .15, z, .8, .32, c * R.uniform(.95, 1.1), 5, R.choice(C))
    for i in range(5): stone(m, R, -.96 + i * .48 + R.uniform(-.03, .03), R.uniform(-.03, .03), .58 + R.uniform(-.02, .03), .66, .56, .19, 6, R.choice(C))      # flat stones on top
def lod1(m):
    R = random.Random(11); m.box(-1.22, 1.22, -.3, .3, -.3, .5, 'stone', '#7b7871', 'd'); [stone(m, R, x, 0, .56, .85, .5, .26, 3, c) for x, c in ((-.8, '#8d8a82'), (0, '#98948a'), (.8, '#85827a'))]
