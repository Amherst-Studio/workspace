"""Folded patio umbrellas and boards under a blue tarp held down with a tyre."""
from _parts import *
NAME = 'tarp_heap'; KIND = 'prop'; LIE = True
def lod0(m):
    R = random.Random(4); nx, ny = 10, 6; H = {}
    for i in range(nx + 1):
        for j in range(ny + 1):
            u, v = i / nx, j / ny; e = min(u, 1 - u) * 2, min(v, 1 - v) * 2; h = .62 * min(1, e[0] * 2.2) ** .7 * min(1, e[1] * 1.5) ** .6 * (1 - .25 * u); H[i, j] = (-1.2 + 2.4 * u + R.uniform(-.03, .03), -.55 + 1.1 * v + R.uniform(-.03, .03), max(.005, h + R.uniform(-.035, .035) * (h > .05)))
    for i in range(nx):
        for j in range(ny): a, b, c, d = H[i, j], H[i + 1, j], H[i + 1, j + 1], H[i, j + 1]; m.poly([a, b, c], 'metal_panel', '#2f5d8c', True); m.poly([a, c, d], 'metal_panel', '#2f5d8c', True)
    T = [(.2, .62), (.3, .6), (.33, .67), (.3, .75), (.2, .74)]; m.lathe(T, n=12, center=(-.1, 0), slot='metal', color='#1b1c1d')
def lod1(m):
    a, b, c, d = (-1.2, -.55, 0), (1.2, -.55, 0), (1.2, .55, 0), (-1.2, .55, 0); e, f, g, h = (-.95, -.25, .6), (.9, -.25, .45), (.9, .25, .45), (-.95, .25, .6)
    for q in ((a, b, f, e), (b, c, g, f), (c, d, h, g), (d, a, e, h), (e, f, g, h)): m.poly(q[:3], 'metal_panel', '#2f5d8c'); m.poly((q[0], q[2], q[3]), 'metal_panel', '#2f5d8c')
    m.lathe([(.33, .55), (.3, .75), (.2, .74)], n=6, center=(-.1, 0), slot='metal', color='#1b1c1d')
