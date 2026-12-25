"""Evergreen groundcover, a patch 1.3 m across and 0.2 m high (pachysandra)."""
from _parts import *
NAME = 'cover_low'; KIND = 'prop'; SKIRT = .12; SOLID = []; LIE = True
def lod0(m, n=40, s=1.35):
    R = random.Random(11)
    for i in range(n):
        a = R.uniform(0, 6.2832); r = .66 * math.sqrt(R.random()); x, y = r * math.cos(a), r * math.sin(a) * .85; z = .2 * (1 - (r / .85) ** 2) * R.uniform(.6, 1.1); t = R.uniform(0, 6.2832); l = R.uniform(.09, .15) * s; w = l * .55; c, d = math.cos(t), math.sin(t); up = R.uniform(.0, .06); col = R.choice(('#3f5a2c', '#4b6833', '#36502a', '#58743a'))
        q = [(x - c * l, y - d * l, z - .03), (x + d * w, y - c * w, z + up * .5), (x + c * l, y + d * l, z + up), (x - d * w, y + c * w, z + up * .5)]; m.poly([q[0], q[1], q[2]], 'paint', col); m.poly([q[0], q[2], q[3]], 'paint', col)
    k = 9; ring = [(.64 * math.cos(6.2832 * i / k), .54 * math.sin(6.2832 * i / k), -.02) for i in range(k)]; mid = [(.4 * math.cos(6.2832 * i / k), .33 * math.sin(6.2832 * i / k), .11) for i in range(k)]
    for i in range(k): j = (i + 1) % k; m.poly([ring[i], ring[j], mid[j]], 'paint', '#2f4322'); m.poly([ring[i], mid[j], mid[i]], 'paint', '#2f4322')
    m.poly(mid, 'paint', '#334a25')
def lod1(m): lod0(m, 8, 2.)
