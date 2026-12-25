"""Emergency phone: a slim steel column with a blue light on top, a call box with a button and a small lamp over it."""
from _parts import *
NAME = 'blue_phone'; KIND = 'prop'; SKIRT = .25; SOLID = [(-.16, .16, -.16, .16)]
def lod0(m, lod=0):
    c = '#1f3f7d'; m.box(-.24, .24, -.24, .24, -.25, .03, 'concrete', CONC, 'd'); m.box(-.14, .14, -.11, .11, .03, 2.45, 'metal', c, 'd')
    m.lathe([(.11, 2.45), (.12, 2.6), (.1, 2.78), (.0, 2.84)], n=6 if lod else 12, slot='lit_glass', color='#4f8df0')
    if lod: return
    m.box(-.17, .17, -.14, .14, 2.4, 2.47, 'metal', '#c9ccce'); m.box(-.11, .11, -.135, -.11, 1.05, 1.5, 'metal', '#c3c7c9', 'b'); disc_ = [(.028 * math.cos(i * .785), -.138, 1.16 + .028 * math.sin(i * .785)) for i in range(8)]; m.poly(disc_, 'paint', '#b3271e')
    for i in range(4): m.box(-.07, .07, -.139, -.135, 1.32 + i * .03, 1.335 + i * .03, 'metal', DARK, 'b')
    m.box(-.1, .1, -.17, -.11, 1.62, 1.66, 'metal', '#c9ccce'); m.box(-.07, .07, -.16, -.12, 1.605, 1.62, 'lit_glass', '#e8eefc', 'u'); text(m, 'HELP', 0, -.112, 1.86, .09, WHITE)
    for s in (-1, 1): m.poly([(s * .143, s * -.09, 1.2), (s * .143, s * .09, 1.2), (s * .143, s * .09, 2.2), (s * .143, s * -.09, 2.2)], 'paint', '#e9e8e2')
def lod1(m): lod0(m, 1)
