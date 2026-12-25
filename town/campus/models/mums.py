"""Chrysanthemums, a row of three October cushions 1.3 m long."""
from _parts import *
NAME = 'mums'; KIND = 'prop'; SKIRT = .08; SOLID = []
def lod0(m, k=9, dots=46):
    R = random.Random(2)
    for x, c in ((-.43, '#b5642a'), (0, '#c79a2f'), (.43, '#7c2f45')):
        m.lathe([(.12, -.08), (.21, .1), (.2, .24), (.1, .33), (0, .35)], n=k, center=(x, 0), slot='paint', color='#46552d')
        for i in range(dots): a = R.uniform(0, 6.2832); t = R.uniform(.12, 1.35); r = .235; X, Y, Z = x + r * math.cos(a) * math.sin(t), r * math.sin(a) * math.sin(t), .13 + .235 * math.cos(t); s = .035; u = R.uniform(0, 6.2832); m.poly([(X + s * math.cos(u + 2.094 * j), Y + s * math.sin(u + 2.094 * j), Z + (0, .004, .008)[j]) for j in range(3)], 'paint', c)
def lod1(m): [m.lathe([(.2, 0), (.22, .2), (0, .36)], n=4, center=(x, 0), slot='paint', color=c) for x, c in ((-.43, '#a05c2c'), (0, '#ae8a30'), (.43, '#6f3040'))]
