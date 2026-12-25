"""Car-park barrier: yellow cabinet with its arm raised."""
from _parts import *
NAME = 'gate_arm'; KIND = 'prop'; SOLID = [(-.25, .25, -.25, .25)]; SKIRT = .15
def lod0(m):
    m.box(-.3, .3, -.3, .3, -.15, .1, 'concrete', CONC, 'd'); m.box(-.18, .18, -.18, .18, .1, 1.05, 'metal', '#d1a126', 'd'); m.box(-.2, .2, -.2, .2, 1.05, 1.1, 'metal', '#b2881f'); m.box(-.12, .12, -.186, -.18, .3, .8, 'metal', '#b2881f', 'b')
    a, b = (.1, -.23, .9), (.9, -.23, 3.75); N = 7
    for i in range(N): t, u = i / N, (i + 1) / N; beam(m, tuple(a[k] + (b[k] - a[k]) * t for k in range(3)), tuple(a[k] + (b[k] - a[k]) * u for k in range(3)), .04, .09, 'paint', WHITE if i % 2 else '#b3271f', i in (0, N - 1))
def lod1(m): m.box(-.3, .3, -.3, .3, -.15, .1, 'concrete', CONC, 'd'); m.box(-.19, .19, -.19, .19, .1, 1.08, 'metal', '#d1a126', 'd'); beam(m, (.1, -.23, .9), (.9, -.23, 3.75), .04, .09, 'paint', '#cf8a83')
