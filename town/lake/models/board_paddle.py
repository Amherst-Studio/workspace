"""White paddle board with a teal stripe leaning on a wooden rack."""
from _parts import *
NAME = 'board_paddle'; KIND = 'prop'; SKIRT = .08; SOLID = [(-.65, .65, -.65, .25)]
WHITEB, TEAL, RACK = '#e4e4de', '#2c8a89', '#8a7a62'
C, S = math.cos(math.radians(70)), math.sin(math.radians(70))

def P(u, s, n):
    """u across, s up the board from the tail, n out of the deck (the deck faces front)."""
    return (u, -.62 + s * C - n * S, .045 + s * S + n * C)

ST = [(0, .13), (.08, .19), (.4, .30), (.9, .37), (1.5, .40), (2.1, .38), (2.55, .31), (2.9, .21), (3.1, .11), (3.2, .015)]

def board(m, st, t=.055):
    for (a, wa), (b, wb) in zip(st, st[1:]):
        for f0, f1, c in ((-1, -.3, WHITEB), (-.3, .3, TEAL), (.3, 1, WHITEB)):
            m.poly([P(wa * f0, a, t), P(wa * f1, a, t), P(wb * f1, b, t), P(wb * f0, b, t)], 'paint', c)
        m.poly([P(wa, a, -t), P(-wa, a, -t), P(-wb, b, -t), P(wb, b, -t)], 'paint', WHITEB)
        m.poly([P(wa, a, t), P(wa, a, -t), P(wb, b, -t), P(wb, b, t)], 'paint', WHITEB)
        m.poly([P(-wa, a, -t), P(-wa, a, t), P(-wb, b, t), P(-wb, b, -t)], 'paint', WHITEB)
    (a, w), (b, v) = st[0], st[-1]
    m.poly([P(w, a, -t), P(w, a, t), P(-w, a, t), P(-w, a, -t)], 'paint', WHITEB)
    m.poly([P(v, b, t), P(v, b, -t), P(-v, b, -t), P(-v, b, t)], 'paint', WHITEB)

def fin(m):
    for x in (-.006, .006):
        q = [P(x, .44, -.05), P(x, .25, -.25), P(x, .15, -.23), P(x, .24, -.05)]
        m.poly(q, 'paint', '#23272a'); m.poly([(a + (.004 if x < 0 else -.004), b, c) for a, b, c in q[::-1]], 'paint', '#23272a')

def rack(m, lod=0):
    for x in (-.58, .58):
        m.box(x - .045, x + .045, .10, .19, -.08, 1.93, 'wood', RACK, 'd')
        if not lod: m.box(x - .05, x + .05, -.25, .55, 0, .07, 'wood', RACK, 'd')
    m.box(-.68, .68, .045, .11, 1.76, 1.85, 'wood', RACK)
    if not lod: m.box(-.6, .6, .19, .215, .45, .55, 'wood', RACK)

def lod0(m):
    board(m, ST); fin(m); rack(m)
    q = [P(-.09, 1.55, .058), P(.09, 1.55, .058), P(.09, 1.61, .058), P(-.09, 1.61, .058)]
    m.poly(q, 'paint', '#23272a')

def lod1(m):
    for (a, wa), (b, wb) in zip([ST[0], ST[2], ST[4], ST[6], ST[9]], [ST[2], ST[4], ST[6], ST[9]]):
        for f0, f1, c in ((-1, -.3, WHITEB), (-.3, .3, TEAL), (.3, 1, WHITEB)):
            m.poly([P(wa * f0, a, .04), P(wa * f1, a, .04), P(wb * f1, b, .04), P(wb * f0, b, .04)], 'paint', c)
        m.poly([P(wa, a, -.04), P(-wa, a, -.04), P(-wb, b, -.04), P(wb, b, -.04)], 'paint', WHITEB)
    for x in (-.58, .58): m.box(x - .045, x + .045, .10, .19, -.08, 1.93, 'wood', RACK, 'dlr')
    m.box(-.68, .68, .045, .11, 1.76, 1.85, 'wood', RACK, 'lr')
