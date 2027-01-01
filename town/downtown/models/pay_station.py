"""Pay-by-plate station: steel cabinet with solar panel and screen, on a small slab."""
from _parts import *
NAME = 'pay_station'; KIND = 'prop'; SOLID = [(-.35, .35, -.35, .35)]; SKIRT = .15
def lod0(m):
    c = '#33566b'; m.box(-.35, .35, -.35, .35, -.15, .06, 'concrete', CONC, 'd'); m.box(-.19, .19, -.14, .14, .06, 1.35, 'metal', '#4b4f52', 'd'); m.extrude([(-.17, 1.35), (.15, 1.35), (.15, 1.72), (-.08, 1.72)], -.2, .2, 'metal', c)
    m.poly([(-.12, -.147, 1.45), (.12, -.147, 1.45), (.12, -.117, 1.57), (-.12, -.117, 1.57)], 'glass', '#1c2b2c'); m.box(-.12, .02, -.155, -.14, 1.1, 1.22, 'metal', '#c9cccb', 'b'); m.box(.05, .13, -.15, -.14, 1.08, 1.2, 'metal', '#1e2021', 'b'); m.box(-.14, .14, -.15, -.14, .8, .9, 'metal', '#25282a', 'b')
    pole(m, 0, .05, 1.72, 2.1, .025, STEEL, 7); plate(m, [(-.2, -.1, 2.05), (.2, -.1, 2.05), (.2, .2, 2.2), (-.2, .2, 2.2)], .025, 'glass', '#17202c'); m.box(-.15, .15, .141, .15, .6, 1.2, 'paint', '#e5e4dc', 'f'); m.box(-.16, .16, -.145, -.14, .3, .62, 'paint', '#e5e4dc', 'b'); text(m, 'PAY', 0, -.146, .4, .13, '#2a4f86')
    # Folded base shoe wraps the cabinet without a face across its interior.
    m.box(-.219, .219, -.169, .169, .06, .143, 'metal', DARK, 'du')
    outside = [(-.219, -.169), (.219, -.169), (.219, .169), (-.219, .169)]
    inside = [(-.19, -.14), (.19, -.14), (.19, .14), (-.19, .14)]
    for i in range(4):
        j = (i + 1) % 4
        m.poly([(*p, .143) for p in (outside[i], outside[j], inside[j], inside[i])], 'metal', STEEL)
    m.box(.19, .202, -.105, .105, .28, 1.22, 'metal', '#40535d', 'l')
    m.box(.202, .209, -.079, -.035, .925, .956, 'metal', GALV, 'l')
def lod1(m): m.box(-.35, .35, -.35, .35, -.15, .06, 'concrete', CONC, 'd'); m.box(-.19, .19, -.14, .14, .06, 1.35, 'metal', '#4b4f52', 'd'); m.box(-.2, .2, -.15, .15, 1.35, 1.72, 'metal', '#33566b'); m.box(-.2, .2, -.1, .2, 2.1, 2.14, 'glass', '#17202c'); m.box(-.02, .02, .03, .07, 1.72, 2.1, 'metal', STEEL, 'ud')
