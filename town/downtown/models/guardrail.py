"""Highway-type steel guard rail on posts, 2.4 m: the low side of a sloping lot. Dented."""
from _parts import *
NAME = 'guardrail'; KIND = 'prop'; SOLID = [(-1.22, 1.22, -.1, .16)]; SKIRT = .35
def lod0(m, lod=0):
    P = [(-.0, .42), (-.07, .47), (-.07, .53), (-.01, .57), (-.01, .6), (-.07, .64), (-.07, .7), (0, .75)]
    if lod: P = [(0, .42), (-.07, .5), (-.02, .585), (-.07, .67), (0, .75)]
    X = (-1.2, 1.2) if lod else (-1.2, -.3, .25, .7, 1.2); D = {-.3: 0, .25: .035, .7: .01}
    for a, b in zip(X, X[1:]):
        for p, q in zip(P, P[1:]):
            r = [(a, p[0] + D.get(a, 0), p[1]), (b, p[0] + D.get(b, 0), p[1]), (b, q[0] + D.get(b, 0), q[1]), (a, q[0] + D.get(a, 0), q[1])]; m.poly(r, 'metal', '#9da1a1'); m.poly(r[::-1], 'metal', '#8f9393')
    for x in (-1.2, 1.2): m.box(x - .05, x + .05, .02, .14, -.35, .72, 'metal' if lod else 'wood', '#75695a', 'd')
def lod1(m): lod0(m, 1)
