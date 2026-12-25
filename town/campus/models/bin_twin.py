"""Twin bin: trash and recycling side by side in one dark steel housing with a slatted front."""
from _parts import *
NAME = 'bin_twin'; KIND = 'prop'; SKIRT = .08; SOLID = [(-.52, .52, -.29, .29)]
def lod0(m, lod=0):
    m.box(-.52, .52, -.29, .29, -.08, 1.02, 'metal', '#31373a', 'd'); m.extrude([(-.33, 1.02), (.31, 1.02), (.31, 1.08), (-.33, 1.05)], -.55, .55, 'metal', '#272c2e')
    for x, c in ((-.26, '#3c4144'), (.26, '#2f5f8c')):
        m.box(x - .23, x + .23, -.305, -.29, .72, .98, 'metal', c, 'b')
        if lod: continue
        m.poly([(x - .13, -.309, .79), (x + .13, -.309, .79), (x + .13, -.309, .9), (x - .13, -.309, .9)], 'paint', '#0f1112')
        for i in range(7): u = x - .21 + i * .06; m.box(u, u + .045, -.303, -.29, .05, .68, 'wood', '#7c5f42', 'b')
def lod1(m): lod0(m, 1)
