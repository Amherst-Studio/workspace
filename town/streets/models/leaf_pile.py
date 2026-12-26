"""Raked heap of maple leaves, 1.7 m across, half a metre high."""
from _parts import *
NAME = 'leaf_pile'; KIND = 'prop'; SOLID = []; LIE = True; SKIRT = .06
def cone(m, n, R, C):
    ring = [[(q * (1 + R.uniform(-.1, .1)) * math.cos(6.2832 * i / n), q * .85 * (1 + R.uniform(-.1, .1)) * math.sin(6.2832 * i / n), z) for i in range(n)] for q, z in ((.85, -.05), (.62, .2), (.3, .4))]
    for a, b in zip(ring, ring[1:]):
        for i in range(n): j = (i + 1) % n; m.poly([a[i], a[j], b[j]], 'paint', R.choice(C)); m.poly([a[i], b[j], b[i]], 'paint', R.choice(C))
    [m.poly([ring[-1][i], ring[-1][(i + 1) % n], (0, 0, .47)], 'paint', R.choice(C)) for i in range(n)]
def lod0(m):
    R = random.Random(4); cone(m, 12, R, ('#9a5a2a', '#a8642c', '#8c4e28'))
    def at(R): a = R.uniform(0, 6.28); q = abs(R.gauss(0, .5)); q = min(q, 1.05); return q * math.cos(a), q * .85 * math.sin(a), max(.015, .47 * (1 - q / .84) + .03)
    leafbed(m, R, 250, at)
def lod1(m): cone(m, 9, random.Random(4), ('#a4622c', '#a8642c', '#96542a'))
