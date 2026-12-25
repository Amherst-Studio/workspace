"""Glacial boulder about a metre across, half sunk in the lawn."""
from _parts import *
NAME = 'boulder'; KIND = 'prop'; SKIRT = .3; SOLID = [(-.5, .5, -.36, .36)]
def lod0(m, n=11, k=6):
    R = random.Random(4); P = []
    for j in range(k): t = j / (k - 1); r = math.cos(max(0, t * 1.75 - .25)) if t < 1 else .12; z = -.3 + .92 * t; P.append([((.62 * r + R.uniform(-.04, .04)) * math.cos(6.2832 * i / n), (.45 * r + R.uniform(-.035, .035)) * math.sin(6.2832 * i / n), z + R.uniform(-.03, .03) * (0 < t)) for i in range(n)])
    for a, b in zip(P, P[1:]):
        for i in range(n): h = (i + 1) % n; c = R.choice(('#8b8880', '#96938a', '#7f7c75')); m.poly([a[i], a[h], b[h]], 'stone', c, True); m.poly([a[i], b[h], b[i]], 'stone', c, True)
    m.poly([(x, y, max(q[2] for q in P[-1])) for x, y, _ in P[-1]], 'stone', '#8b8880')
def lod1(m): lod0(m, 6, 4)
