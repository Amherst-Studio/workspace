"""Rural mailbox on a timber post with a flag; its door (the front) looks at the road."""
from _parts import *
NAME = 'mailbox_post'; KIND = 'prop'; SOLID = [(-.1, .1, -.12, .3)]; SKIRT = .25
def shell(m, n, c):
    P = [(.085 * math.cos(math.pi * i / n), .1 + .085 * math.sin(math.pi * i / n)) for i in range(n + 1)]; P = [(.085, 0)] + P + [(-.085, 0)]; z = 1.07
    for a, b in zip(P, P[1:]): m.poly([(a[0], -.2, z + a[1]), (a[0], .28, z + a[1]), (b[0], .28, z + b[1]), (b[0], -.2, z + b[1])], 'metal', c)
    m.poly([(a, -.2, z + b) for a, b in P], 'metal', c); m.poly([(a, .28, z + b) for a, b in reversed(P)], 'metal', c); m.poly([(-.085, .28, z), (.085, .28, z), (.085, -.2, z), (-.085, -.2, z)], 'metal', c)
def lod0(m): m.box(-.05, .05, .03, .13, -.25, 1.04, 'wood', '#857660', 'd'); m.box(-.07, .07, -.17, .25, 1.04, 1.07, 'wood', '#7c6d58'); beam(m, (0, .13, .72), (0, .24, 1.04), .05, .05, 'wood', '#7c6d58', False); shell(m, 8, '#33373a'); m.box(-.02, .02, -.215, -.2, 1.2, 1.23, 'metal', GALV, 'b'); m.box(.086, .096, -.02, .0, 1.15, 1.27, 'metal', '#a2302a'); m.box(.086, .096, -.02, .08, 1.27, 1.31, 'metal', '#a2302a')
def lod1(m): m.box(-.05, .05, .03, .13, -.25, 1.06, 'wood', '#857660', 'du'); shell(m, 3, '#33373a')
