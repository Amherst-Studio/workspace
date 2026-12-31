"""Catch basin at the curb: a square cast-iron grate in its frame, black behind the bars."""
from _parts import *
NAME = 'drain'; KIND = 'prop'; SOLID = []; LIE = True; SKIRT = .05
def lod0(m):
    m.poly([(-.3, -.3, .003), (.3, -.3, .003), (.3, .3, .003), (-.3, .3, .003)], 'metal', '#0c0d0d')
    for a in ((-.37, .37, -.37, -.3), (-.37, .37, .3, .37), (-.37, -.3, -.3, .3), (.3, .37, -.3, .3)): m.box(*a, 0, .014, 'metal', '#57534d', 'd')
    for i in range(8): x = -.27 + i * .073; m.box(x, x + .034, -.3, .3, .004, .013, 'metal', '#625c55', 'dfb')
    m.box(-.3, .3, -.02, .02, .0135, .0165, 'metal', '#625c55', 'dlr')
    # Hex bolts on the side rails, with worn tops.
    for x in (-.335, .335):
        m.lathe([(.022, .014), (.017, .0165)], n=6, center=(x, 0), slot='metal', color='#393736', smooth=False)
        disc(m, x, 0, .0165, .017, '#807b70', n=6)

def lod1(m): m.box(-.37, .37, -.37, .37, 0, .012, 'metal', '#57534d', 'd'); [m.box(x, x + .08, -.28, .28, .013, .017, 'metal', '#111212', 'dfblr') for x in (-.26, -.1, .06, .2)]
