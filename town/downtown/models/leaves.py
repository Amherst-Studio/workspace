"""Drift of fallen maple leaves 1.6 m long, blown against an edge."""
from _parts import *
NAME = 'leaves'; KIND = 'prop'; SOLID = []; LIE = True; SKIRT = .02
def lod0(m, n=210):
    R = random.Random(23)
    for i in range(n):
        x = R.uniform(-.8, .8); y = -abs(R.gauss(0, .16)); a = R.uniform(0, 6.28); r = R.uniform(.035, .065); z = .004 + max(0, .035 * (1 + y * 5)) * R.random(); t = R.uniform(-.015, .03); c, s = math.cos(a), math.sin(a)
        m.poly([(x + r * c, y + r * s, z + .002 + max(t, 0)), (x - r * s, y + r * c, z), (x - r * c, y - r * s, z + max(-t, 0)), (x + r * s, y - r * c, z)], 'paint', R.choice(('#b5562d', '#c98a2f', '#9a4426', '#a8742f', '#7a5230', '#c46a2a')))
def lod1(m): lod0(m, 28)
