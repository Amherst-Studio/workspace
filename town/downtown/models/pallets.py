"""A leaning stack of five wooden pallets."""
from _parts import *
NAME = 'pallets'; KIND = 'prop'; LIE = True
def one(m, z, dx, dy, n=5, c='#9b8261'):
    for y in (-.46, 0, .46): m.box(-.6 + dx, .6 + dx, y - .02 + dy, y + .02 + dy, z + .02, z + .11, 'wood', c, 'ud')
    for i in range(n): x = -.6 + dx + i * 1.1 / (n - 1); m.box(x, x + .1, -.5 + dy, .5 + dy, z + .11, z + .13, 'wood', c)
def lod0(m):
    for i, (dx, dy, c) in enumerate(((0, 0, '#8d7a60'), (.04, -.02, '#a18a68'), (-.03, .03, '#857660'), (.05, .02, '#a78f6b'), (.02, -.05, '#94805f'))): one(m, i * .135, dx, dy, 6 if i == 4 else 5, c)
    # Underside of the top pallet, visible through its deck. The
    # stringers sit on these boards and the boards rest on the deck below.
    seat = 4 * .135 + .02
    for x0, x1, color in ((-.54, -.46, '#807056'), (.015, .095, '#b49a72'), (.555, .635, '#8f785a')):
        m.box(x0, x1, -.525, .425, seat - .025, seat, 'wood', color, 'ud')
        m.poly([(x0, -.525, seat - .025), (x0, -.48, seat - .025),
                (x1, -.48, seat - .025), (x1, -.525, seat - .025)], 'wood', color)
        for y0, y1 in ((-.49, -.07), (-.03, .39)):
            m.poly([(x0, y0, seat), (x1, y0, seat), (x1, y1, seat), (x0, y1, seat)], 'wood', color)
def lod1(m):
    for i in range(5): m.box(-.6, .6, -.5, .5, i * .135 + .03, i * .135 + .13, 'wood', '#94805f', 'd')
