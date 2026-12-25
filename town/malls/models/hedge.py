"""Clipped yew hedge, 2.4 m."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop import *
NAME = 'hedge'; KIND = 'prop'; SKIRT = .2; SOLID = [(-1.2, 1.2, -.4, .4)]
GREENS = ('#2f4429', '#354b2d', '#2a3d26', '#3d5231', '#46532f')
PROF = [(-.36, -.2), (-.42, .42), (-.34, .84), (-.13, .99), (.15, .97), (.35, .83), (.42, .4), (.36, -.2)]
def build(m, seg, seed=4):
    R = random.Random(seed); P = []
    for i in range(seg + 1):
        x = -1.2 + 2.4 * i / seg; k = .88 if i in (0, seg) else 1
        P.append([(x + (R.uniform(-.06, .06) if 0 < i < seg else R.uniform(-.04, .04)), y * k * (1 + R.uniform(-.12, .1)), z if z < 0 else z * k + R.uniform(-.05, .04)) for y, z in PROF])
    n = len(PROF)
    for a, b in zip(P, P[1:]):
        for j in range(n - 1):
            q = [a[j], b[j], b[j + 1], a[j + 1]]
            t = ((0, 1, 2), (0, 2, 3)) if R.random() < .5 else ((0, 1, 3), (1, 2, 3))
            for f in t: m.poly([q[v] for v in f], 'paint', R.choice(GREENS))
    for p, s in ((P[0], -1), (P[-1], 1)):
        c = (p[0][0] + s * .05, 0, .5)
        for j in range(n):
            f = [p[j], p[(j + 1) % n], c]; m.poly(f if s < 0 else f[::-1], 'paint', R.choice(GREENS))
def lod0(m): build(m, 9)
def lod1(m): build(m, 2)
