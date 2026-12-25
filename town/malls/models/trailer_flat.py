"""Open utility trailer loaded with boards and a heap under a tarp, tongue toward -X."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop import *
NAME = 'trailer_flat'; KIND = 'prop'; SKIRT = .15
F, FR = '#4b5258', '#33383b'
def body(m, lod=0):
    m.box(-1.05, 1.8, -.72, .72, .5, .55, 'metal', FR)
    for s in (-1, 1): m.box(-1.05, 1.8, s * .72, s * .76, .5, .9, 'metal', F)
    m.box(-1.09, -1.05, -.76, .76, .5, .9, 'metal', F); m.box(1.8, 1.84, -.72, .72, .5, .8, 'metal', F)
def tarp(m, n):
    R = random.Random(8); xs = [-.95 + i * 1.45 / n for i in range(n + 1)]; P = []
    for i, x in enumerate(xs):
        e = i in (0, n); h = 0 if e else R.uniform(.28, .55)
        P.append([(x, -.7, .84), (x + R.uniform(-.06, .06), -.4, .9 + h), (x, .05 + R.uniform(-.1, .1), .97 + h * 1.1), (x, .45, .88 + h * .8), (x, .7, .84)])
    for a, b in zip(P, P[1:]):
        for k in range(4): quad(m, [a[k], b[k], b[k + 1], a[k + 1]], 'metal_panel', R.choice(('#2f4f6e', '#35587a', '#2b4763')))
    for p, rev in ((P[0], True), (P[-1], False)): m.poly(p if not rev else p[::-1], 'metal_panel', '#2b4763')
def lod0(m):
    body(m)
    for s in (-1, 1):
        wheel(m, .35, s * .88, .3, .18, 10, 'y')
        pts = [(.35 + .37 * math.cos(a), .3 + .37 * math.sin(a)) for a in (.3, 1.05, 2.09, 2.84)]
        for (x0, z0), (x1, z1) in zip(pts, pts[1:]): both(m, [(x0, s * .775, z0), (x1, s * .775, z1), (x1, s * .99, z1), (x0, s * .99, z0)], 'metal', FR)
        beam(m, (-1.05, s * .55, .5), (-1.75, s * .03, .5), .06, .07, 'metal', FR)
    rod(m, (-1.66, 0, -.15), (-1.66, 0, .66), .03, STEEL, 6); m.box(-1.73, -1.59, -.07, .07, -.15, -.11, 'metal', DARK)
    m.box(-1.83, -1.72, -.05, .05, .49, .56, 'metal', DARK)
    tarp(m, 5)
    for i, (y, z, c) in enumerate(((-.5, .555, '#a58a62'), (-.18, .556, '#97805c'), (.2, .557, '#ab9470'), (-.35, .63, '#9c8560'), (.1, .632, '#8f7a58'))):
        m.box(.42 + .03 * i, 1.74 - .02 * i, y, y + .28, z, z + .07, 'wood', c)
def lod1(m):
    m.box(-1.09, 1.84, -.76, .76, .5, .9, 'metal', F, 'd'); m.box(-.9, .45, -.55, .55, .9, 1.35, 'metal_panel', '#2f4f6e', 'd')
    for s in (-1, 1): m.box(.08, .62, s * .8, s * .96, 0, .55, 'metal', BLACK, 'd')
    strip(m, (-1.09, 0, .5), (-1.8, 0, .5), (0, .1, 0), FR)
