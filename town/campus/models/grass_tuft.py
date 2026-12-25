"""Fountain grass gone straw-coloured, 0.9 m high, with seed heads."""
from _parts import *
NAME = 'grass_tuft'; KIND = 'prop'; SKIRT = .08; SOLID = []
def lod0(m, n=42, w0=.015):
    R = random.Random(7)
    for i in range(n):
        a = R.uniform(0, 6.2832); c, s = math.cos(a), math.sin(a); r = R.uniform(0, .1); H = R.uniform(.55, .95); o = R.uniform(.12, .5); w = w0 * R.uniform(.8, 1.4); P = [(r, -.05), (r + o * .3, H * .7), (r + o, H * R.uniform(.75, 1.0))]; col = R.choice(('#b39a5e', '#a58c52', '#c2aa70', '#8f8a4c'))
        P = [(u + i * .0007, z) for u, z in P]; q = [(c * u, s * u, z) for u, z in P]; m1 = [(x - s * w, y + c * w, z) for x, y, z in q[:2]]; m2 = [(x + s * w, y - c * w, z) for x, y, z in q[:2]]
        both(m, [m1[0], m2[0], m2[1]], 'paint', col); both(m, [m1[1], m2[1], q[2]], 'paint', col)
    for i in range(12 if n > 20 else 0): a = R.uniform(0, 6.2832); u = R.uniform(.12, .3); x, y, z = u * math.cos(a), u * math.sin(a), R.uniform(.85, 1.02) + i * .003; y += i * .0011; both(m, [(x - .018, y, z), (x + .018, y, z), (x * 1.25, y * 1.25, z + .15)], 'paint', '#cdb588')
def lod1(m): lod0(m, 7, .05)
