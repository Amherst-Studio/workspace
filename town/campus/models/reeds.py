"""Cattails and sedge at the water's edge, 1.5 m high, gone brown at the tips."""
from _parts import *
NAME = 'reeds'; KIND = 'prop'; SKIRT = .4; SOLID = []
def lod0(m, n=70, w0=.012):
    R = random.Random(9)
    for i in range(n):
        x, y = R.uniform(-.8, .8), R.uniform(-.35, .35); a = R.uniform(0, 6.2832); c, s = math.cos(a), math.sin(a); H = R.uniform(.7, 1.5); o = H * R.uniform(.05, .3); w = w0 * R.uniform(.8, 1.4); k = (x + c * o * .3, y + s * o * .3, H * .6); t = (x + c * o, y + s * o, H); col = R.choice(('#8c8a48', '#a08f52', '#6f7a3c', '#b09a62'))
        both(m, [(x - s * w, y + c * w, -.4), (x + s * w, y - c * w, -.4), (k[0] + s * w, k[1] - c * w, k[2])], 'paint', col); both(m, [(x - s * w, y + c * w, -.4), (k[0] + s * w, k[1] - c * w, k[2]), t], 'paint', col)
    for i in range(6 if n > 30 else 0): x, y = R.uniform(-.6, .6), R.uniform(-.25, .25); H = R.uniform(1.25, 1.6); rod(m, (x, y, 0), (x, y, H), .005, '#a08f52', 3); m.tube((x, y, H - .3), (x, y, H - .12), .017, n=5, slot='paint', color='#4d3421')
def lod1(m): lod0(m, 7, .06)
