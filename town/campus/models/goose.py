"""Canada goose standing on the lawn, neck up."""
from _parts import *
NAME = 'goose'; KIND = 'prop'; SKIRT = .03; SOLID = []
def lod0(m, n=8):
    ring = lambda y, z, rx, rz: [(rx * math.cos(6.2832 * i / n), y, z + rz * math.sin(6.2832 * i / n)) for i in range(n)]
    def skin(R, C):
        for a, b, c in zip(R, R[1:], C): [m.poly([a[i], b[i], b[(i + 1) % n]][::-1], 'paint', c, True) or m.poly([a[i], b[(i + 1) % n], a[(i + 1) % n]][::-1], 'paint', c, True) for i in range(n)]
    skin([ring(.46, .43, .01, .01), ring(.36, .41, .06, .035), ring(.2, .36, .13, .11), ring(0, .34, .16, .14), ring(-.16, .37, .12, .12), ring(-.25, .43, .06, .07)], ['#2a2724', '#6d5d4b', '#7a6854', '#8b7965', '#b3a68f'])
    P = [(-.25, .43, .05), (-.29, .55, .035), (-.29, .72, .03), (-.31, .8, .038), (-.37, .8, .03)]
    for (a, b, r), (c, d, s) in zip(P, P[1:]): m.tube((0, a, b), (0, c, d), r, s, n=n, slot='paint', color='#191816', caps=False)
    m.tube((0, -.37, .8), (0, -.45, .785), .025, .006, n=5, slot='paint', color='#191816'); [m.poly(q, 'paint', '#e8e4da') for q in ([(-.037, -.3, .76), (-.037, -.34, .77), (-.037, -.33, .81), (-.037, -.3, .8)][::1], [(.037, -.3, .76), (.037, -.3, .8), (.037, -.33, .81), (.037, -.34, .77)][::1])]
    for x in (-.05, .05): rod(m, (x, .02, -.03), (x, .02, .24), .009, '#2a2724', 4); m.poly([(x - .03, -.06, .006), (x + .03, -.06, .006), (x, .03, .006)], 'paint', '#2a2724')
def lod1(m): lod0(m, 3) if False else (m.lathe([(0, .2), (.15, .3), (.12, .44), (0, .5)], n=5, slot='paint', color='#7a6854'), m.tube((0, -.2, .42), (0, -.3, .82), .045, .035, n=4, slot='paint', color='#191816'))
