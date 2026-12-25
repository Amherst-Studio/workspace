"""Volleyball net 9 m between two posts, slack in the middle, guy ropes."""
from _parts import *
NAME = 'net_volley'; KIND = 'large'; SKIRT = .3; LIE = False; SOLID = [(-4.65, -4.5, -.08, .08), (4.5, 4.65, -.08, .08)]
def lod0(m, lod=0):
    Z = lambda x: 2.42 - .1 * (1 - (x / 4.57) ** 2)
    for x in (-4.57, 4.57): pole(m, x, 0, -.3, 2.5, .04, '#5f6568', 5 if lod else 8); [rod(m, (x, 0, 2.4), (x + (1.2 if x > 0 else -1.2), y, 0), .006, '#c9c2a5', 3) for y in (-1, 1)]
    n = 6 if lod else 18; X = [-4.5 + 9 * i / n for i in range(n + 1)]
    for a, b in zip(X, X[1:]):
        both(m, [(a, 0, Z(a) - .07), (b, 0, Z(b) - .07), (b, 0, Z(b)), (a, 0, Z(a))], 'paint', '#e9e8e2'); both(m, [(a, 0, Z(a) - .98), (b, 0, Z(b) - .98), (b, 0, Z(b) - .94), (a, 0, Z(a) - .94)], 'paint', '#e9e8e2')
        if not lod: [both(m, [(a, 0, Z(a) - .07 - k * .145), (b, 0, Z(b) - .07 - k * .145), (b, 0, Z(b) - .062 - k * .145), (a, 0, Z(a) - .062 - k * .145)], 'paint', '#2a2c2d') for k in range(1, 6)]
    for i in range(0 if lod else 61): x = -4.5 + i * .15; both(m, [(x - .004, .006, Z(x) - .95), (x + .004, .006, Z(x) - .95), (x + .004, .006, Z(x) - .06), (x - .004, .006, Z(x) - .06)], 'paint', '#2a2c2d')
def lod1(m): lod0(m, 1)
