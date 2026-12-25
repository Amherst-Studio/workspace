"""Rural mailbox on a wooden post, its flag down; the door faces the road."""
from _parts import *
NAME = 'mailbox'; KIND = 'prop'; SKIRT = .3; SOLID = [(-.1, .1, -.1, .1)]
def lod0(m, n=8):
    m.box(-.05, .05, .1, .2, -.3, 1.0, 'wood', '#7d6d58'); m.box(-.04, .04, -.22, .1, .93, 1.012, 'wood', '#7d6d58'); C = '#3c4246'; P = [(-.085, 1.02), (.085, 1.02)] + [(.085 * math.cos(math.pi * i / n), 1.13 + .085 * math.sin(math.pi * i / n)) for i in range(n + 1)]; y0, y1 = -.27, .23
    for a, b in zip(P, P[1:] + P[:1]):
        if a != b: m.poly([(a[0], y0, a[1]), (a[0], y1, a[1]), (b[0], y1, b[1]), (b[0], y0, b[1])], 'metal', C)
    m.poly([(x, y0, z) for x, z in P], 'metal', '#50575b'); m.poly([(x, y1, z) for x, z in P[::-1]], 'metal', C)
    if n > 4: m.box(.088, .098, -.1, .1, 1.09, 1.12, 'paint', '#b3261e'); m.box(-.02, .02, y0 - .015, y0 - .001, 1.16, 1.18, 'metal', '#9aa0a2')
def lod1(m): lod0(m, 2)
