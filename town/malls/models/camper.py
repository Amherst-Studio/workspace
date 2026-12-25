"""Cream travel trailer with faded stripes, awning rolled up, gas bottles on the tongue toward -X."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop import *
NAME = 'camper'; KIND = 'large'; SKIRT = .2; SOLID = [(-3.55, 3.5, -1.3, 1.22)]
C = '#d8d0b8'; X0, X1 = -2.6, 3.45
SIDE = [(X0, .62), (X1, .62), (X1 + .05, 1.5), (X1, 2.55), (X1 - .3, 2.87), (X0 + .45, 2.9), (X0 + .08, 2.6), (X0 - .12, 1.6), (X0 - .08, 1.0)]
def shell(m):
    for y, rev in ((-1.18, False), (1.18, True)):
        p = [(x, y, z) for x, z in SIDE]; m.poly(p[::-1] if rev else p, 'metal_panel', C)
    n = len(SIDE)
    for i in range(n):
        (xa, za), (xb, zb) = SIDE[i], SIDE[(i + 1) % n]; m.poly([(xa, 1.18, za), (xb, 1.18, zb), (xb, -1.18, zb), (xa, -1.18, za)], 'metal_panel', '#cdc6b0' if i else '#4a4a46')
def pane(m, x0, x1, z0, z1, s, frame='#8f9293'):
    y = s * 1.18; m.box(x0 - .05, x1 + .05, y, y + s * .02, z0 - .05, z1 + .05, 'metal', frame, 'b' if s < 0 else 'f')
    p = [(x0, y + s * .026, z0), (x1, y + s * .026, z0), (x1, y + s * .026, z1), (x0, y + s * .026, z1)]; m.poly(p if s < 0 else p[::-1], 'glass', '#3b4850')
def band(m, z0, z1, c, s, spans):
    for a, b in spans:
        y = s * 1.185; p = [(a, y, z0), (b, y, z0), (b, y, z1), (a, y, z1)]; m.poly(p if s < 0 else p[::-1], 'paint', c)
def lod0(m):
    shell(m)
    for s in (-1, 1):
        cut = [(X0 - .08, .5), (1.43, X1 + .02)] if s < 0 else [(X0 - .08, X1 + .02)]
        band(m, 1.18, 1.3, '#96705a', s, cut); band(m, 1.36, 1.41, '#7d8a86', s, cut)
        pane(m, -2.0, -1.0, 1.65, 2.25, s); pane(m, 1.9, 2.95, 1.65, 2.2, s); pane(m, -.6, .0, 1.8, 2.2, s)
    # door on the kerb side
    m.box(.58, 1.35, -1.205, -1.18, .66, 2.5, 'metal_panel', '#cbc3ab', 'b'); m.box(.76, 1.17, -1.212, -1.205, 1.85, 2.3, 'glass', '#3b4850', 'b'); m.box(1.2, 1.28, -1.23, -1.205, 1.5, 1.56, 'metal', DARK, 'b')
    m.box(.55, 1.38, -1.5, -1.2, .36, .42, 'metal', STEEL)
    rod(m, (-2.0, -1.3, 2.66), (3.0, -1.3, 2.66), .09, '#77806f', 8, 'metal_panel', True)
    for x in (-1.9, .2, 2.9): m.box(x - .025, x + .025, -1.3, -1.18, 2.6, 2.68, 'metal', STEEL, 'b')
    m.box(.3, 1.3, -.5, .3, 2.88, 3.02, 'metal_panel', '#bdbbb0', 'd')
    for s in (-1, 1):
        wheel(m, .4, s * 1.05, .36, .24, 10, 'y')
        p = [(-.02, .62), (.09, .77), (.71, .77), (.82, .62)]
        both(m, [(x, s * 1.19, z) for x, z in p], 'metal', '#5b5d5b')
        beam(m, (X0 + .1, s * .7, .58), (-3.5, s * .05, .58), .07, .09, 'metal', DARK)
        m.box(2.9, 3.0, s * .9, s * 1.0, -.2, .62, 'metal', DARK, 'u')
    m.box(X0, X1, -.8, .8, .5, .62, 'metal', DARK, 'u')
    for y in (-.16, .16):
        m.lathe([(.13, .63), (.15, .7), (.15, 1.08), (.1, 1.17), (.04, 1.2), (.04, 1.26)], n=8, center=(-2.95, y), slot='metal', color='#c9c8c0')
    m.box(-3.15, -2.75, -.3, .3, .6, .63, 'metal', DARK)
    rod(m, (-3.35, 0, -.2), (-3.35, 0, .85), .035, STEEL, 6); m.box(-3.43, -3.27, -.08, .08, -.2, -.16, 'metal', DARK)
    m.box(-3.58, -3.44, -.06, .06, .55, .63, 'metal', DARK)
    for y in (-.8, .8): m.box(3.45, 3.5, y - .1, y + .1, .85, 1.0, 'paint', '#8c2d25', 'l')
def lod1(m):
    m.box(X0, X1, -1.18, 1.18, .62, 2.88, 'metal_panel', C)
    for s in (-1, 1): m.box(.04, .76, s * .93, s * 1.17, 0, .62, 'metal', BLACK, 'u'); band(m, 1.18, 1.41, '#96705a', s, [(X0, X1)])
    strip(m, (X0, 0, .58), (-3.5, 0, .58), (0, .3, 0), DARK)
