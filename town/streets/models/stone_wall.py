"""Dry wall of field stones, 2.4 m section, about 0.7 m high, tumbled at the top: the edge of an old farm lot."""
from _parts import *
NAME = 'stone_wall'; KIND = 'prop'; SOLID = [(-1.2, 1.2, -.32, .32)]; SKIRT = .3
C = ('#8d8a82', '#7f7c74', '#98948a', '#74736d', '#89836f')
def lod0(m):
    R = random.Random(11); m.box(-1.22, 1.22, -.2, .2, -.3, .5, 'stone', '#5d5b55', 'd')
    for z, c, k in ((.05, .36, 4), (.36, .3, 4)):
        for s in (-1, 1):
            x = -1.2
            for i in range(k): a = 2.4 / k * R.uniform(.92, 1.08); stone(m, R, x + 1.2 / k, s * .17, z + R.uniform(-.03, .03), a, .3, c, 5, R.choice(C)); x += 2.4 / k
    x = -1.0
    while x < 1.05: a = R.uniform(.4, .6); stone(m, R, x + .1, R.uniform(-.06, .06), .6 + R.uniform(-.02, .05), a, .44, .2, 6, R.choice(C)); x += a * .88
def lod1(m):
    R = random.Random(11); m.box(-1.22, 1.22, -.3, .3, -.3, .5, 'stone', '#7b7871', 'd'); [stone(m, R, x, 0, .56, .85, .5, .26, 3, c) for x, c in ((-.8, '#8d8a82'), (0, '#98948a'), (.8, '#85827a'))]
