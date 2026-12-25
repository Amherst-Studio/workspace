"""Hammock of light cloth on straps, 4 m from trunk to trunk; hang it between two trees."""
from _parts import *
NAME = 'hammock'; KIND = 'prop'; SKIRT = .1; SOLID = [(-1.2, 1.2, -.35, .35)]
def lod0(m, n=10, k=4):
    H = lambda t: .62 + .75 * (t / 1.35) ** 2; W = lambda t: .42 * (1 - (abs(t) / 1.4) ** 3) + .02; P = [[(t, W(t) * v, H(t) + .22 * v * v * (1 - abs(t) / 1.6)) for v in np_(k)] for t in [-1.35 + 2.7 * i / n for i in range(n + 1)]]
    for a, b in zip(P, P[1:]):
        for i in range(k): both(m, [a[i], b[i], b[i + 1]], 'paint', '#c2582f' if i in (0, k - 1) else '#3f6e8c'); both(m, [a[i], b[i + 1], a[i + 1]], 'paint', '#c2582f' if i in (0, k - 1) else '#3f6e8c')
    for s in (-1, 1): rod(m, (s * 1.35, 0, 1.38), (s * 2.0, 0, 1.75), .008, '#2a2c2d', 4)
def np_(k): return [-1 + 2 * i / k for i in range(k + 1)]
def lod1(m): lod0(m, 4, 1)
