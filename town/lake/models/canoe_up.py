"""Faded green canoe 4.9 m turned upside down on two low sawhorses."""
from _parts import *
NAME = 'canoe_up'; KIND = 'large'; SKIRT = .1; SOLID = [(-2.45, 2.45, -.5, .5)]
GREEN, INSIDE, TRIM, HORSE = '#6c8570', '#596b5c', '#b4946a', '#8a7a64'
H = .775
def sheer(t): return .33 + .22 * t ** 4
def keel(t): return .06 * t ** 4
def half(t): return max(.014, .45 * max(0, 1 - abs(t) ** 2.3) ** .85)
SEC = [(1, 0), (.985, .34), (.88, .70), (.57, .93), (0, 1)]

def ring(t, sec, shrink=0):
    """Cross section from the +Y gunwale over the keel to the -Y gunwale."""
    g, k, b = H - sheer(t), H - keel(t) - shrink, max(0, half(t) - shrink)
    S = sec + [(-a, d) for a, d in sec[-2::-1]]
    return [(2.45 * t - .10 * d * t ** 9, a * b, g + (k - g) * d) for a, d in S]

def hull(m, T, sec, inner=True):
    R = [ring(t, sec) for t in T]
    for A, B in zip(R, R[1:]):
        for i in range(len(A) - 1):
            q = [A[i], A[i + 1], B[i + 1], B[i]]
            q = [p for j, p in enumerate(q) if p not in q[:j]]
            for f in ([q] if len(q) == 3 else [q[:3], [q[0], q[2], q[3]]]):      # both skins split on the same diagonal
                m.poly(f, 'paint', GREEN, True)
                if inner and min(half(T[R.index(A)]), half(T[R.index(B)])) > .1: m.poly([(x, y * .97, z - .012) for x, y, z in f][::-1], 'paint', INSIDE, True)

def gunwale(m, T, w):
    for s in (-1, 1):
        P = [(2.45 * t, s * half(t), H - sheer(t)) for t in T]
        for a, b in zip(P, P[1:]): beam(m, a, b, w, .038, 'wood', TRIM, False)

def horse(m, x, lod=0):
    beam(m, (x, -.52, .385), (x, .52, .385), .09, .07, 'wood', HORSE)
    for y in (-.4, .4):
        for s in (-1, 1): beam(m, (x + s * .2, y * 1.12, -.1), (x + s * .025, y, .37), .06, .045, 'wood', HORSE, False)
        if not lod: beam(m, (x - .13, y * 1.08, .13), (x + .13, y * 1.08, .13), .025, .06, 'wood', HORSE)

def lod0(m):
    T = [-1, -.95, -.86, -.72, -.54, -.33, -.11, .11, .33, .54, .72, .86, .95, 1]
    hull(m, T, SEC); gunwale(m, T, .045)
    for t in (-.47, 0, .47):
        z = H - sheer(t) + .012; beam(m, (2.45 * t, -half(t), z), (2.45 * t, half(t), z), .08, .025, 'wood', TRIM, False)
    for t in (-.83, .83):
        x = 2.45 * t; b = half(abs(t) + .035) * .9; z = H - sheer(t) + .015
        beam(m, (x, -b, z), (x, b, z), .13, .025, 'wood', TRIM)
    for t0, t1 in zip(T[1:-2], T[2:-1]): beam(m, (2.45 * t0, 0, H - keel(t0)), (2.45 * t1, 0, H - keel(t1)), .025, .012, 'paint', '#5b715f', False)
    for x in (-1.4, 1.4): horse(m, x)

def lod1(m):
    T = [-1, -.8, -.4, 0, .4, .8, 1]
    hull(m, T, [(1, 0), (.9, .66), (0, 1)])
    gunwale(m, [-1, -.6, 0, .6, 1], .05)
    for x in (-1.4, 1.4):
        beam(m, (x, -.52, .385), (x, .52, .385), .09, .07, 'wood', HORSE)
        for y in (-.4, .4):
            for s in (-1, 1): plate(m, [(x + s * .2 - .03, y * 1.1, -.1), (x + s * .2 + .03, y * 1.1, -.1), (x + s * .025 + .03, y, .37), (x + s * .025 - .03, y, .37)], .03, 'wood', HORSE, 's' + ('u' if y < 0 else 'd'))
