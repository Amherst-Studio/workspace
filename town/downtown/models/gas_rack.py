"""Gas service of a commercial kitchen: riser, regulator with vent, two meters and yellow pipe on low stands."""
from _parts import *
NAME = 'gas_rack'; KIND = 'prop'; SOLID = [(-.75, .75, -.25, .25)]; SKIRT = .1
def lod0(m):
    y = '#c9a53a'
    for x in (-.35, .3): m.box(x - .19, x + .19, -.14, .14, .3, .82, 'metal', '#a7adab'); m.box(x - .15, x + .15, -.15, -.142, .52, .72, 'paint', '#d9dbd5', 'b'); [rod(m, (x + d, 0, .82), (x + d, 0, 1.0), .025, y, 7) for d in (-.11, .11)]; m.box(x - .12, x + .12, -.1, .1, -.05, .3, 'metal', STEEL, 'ud')
    rod(m, (-.68, 0, -.1), (-.68, 0, 1.0), .035, y, 8); rod(m, (-.68, 0, 1.0), (.7, 0, 1.0), .03, y, 8); rod(m, (.7, 0, 1.0), (.7, 0, -.1), .03, y, 8)
    m.tube((-.68, -.03, .62), (-.68, -.12, .62), .09, .09, n=10, slot='metal', color='#8d9391'); rod(m, (-.6, -.08, .62), (-.52, -.08, .5), .012, STEEL); m.box(-.72, -.64, -.05, .05, .3, .38, 'metal', '#b0322a')
def lod1(m): [m.box(x - .19, x + .19, -.14, .14, .0, .82, 'metal', '#a7adab', 'd') for x in (-.35, .3)]; m.box(-.71, .73, -.03, .03, .97, 1.03, 'metal', '#c9a53a'); [m.box(x - .03, x + .03, -.03, .03, -.1, .97, 'metal', '#c9a53a', 'ud') for x in (-.68, .7)]
