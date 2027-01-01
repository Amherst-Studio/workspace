"""Bakery trays stacked on a wheeled dolly, left out for the morning driver."""
from _parts import *
NAME = 'bread_trays'; KIND = 'prop'; LIE = True
def lod0(m):
    m.box(-.36, .36, -.33, .33, .1, .14, 'metal_panel', '#26282a')
    for x in (-.28, .28):
        for y in (-.26, .26): m.tube((x - .02, y, .05), (x + .02, y, .05), .05, n=8, slot='metal', color='#191a1b')
    for i in range(7):
        z = .145 + i * .15; d = (.0, .02, -.015, .01, -.02, .015, 0)[i]; c = ('#c98a2b', '#c98a2b', '#a9402f', '#c98a2b', '#2f5f8f', '#c98a2b', '#c98a2b')[i]
        m.box(-.34 + d, .34 + d, -.31, .31, z, z + .13, 'metal_panel', c, 'u'); m.poly([(-.32 + d, -.29, z + .12), (.32 + d, -.29, z + .12), (.32 + d, .29, z + .12), (-.32 + d, .29, z + .12)], 'metal_panel', '#5b4a2c')
        m.box(-.13 + d, .13 + d, -.316, -.31, z + .06, z + .11, 'metal_panel', '#1c1d1e', 'b')

    # Each moulded foot nests into the recessed top of the tray below it.
    for i in range(7):
        bottom = .145 + i * .15
        seat = bottom - .03 if i else .14
        m.box(-.288, .288, -.275, .275, seat, bottom, 'metal_panel', '#814c26', 'ud')
    # Return the exposed rim to the inside of the top tray.
    corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    upper = [(x * .34, y * .31, 1.175) for x, y in corners]
    inner = [(x * .32, y * .29, 1.165) for x, y in corners]
    for i in range(4):
        m.poly([upper[i-1], upper[i], inner[i], inner[i-1]], 'metal_panel', '#e6ad51')

def lod1(m): m.box(-.36, .36, -.33, .33, 0, .14, 'metal_panel', '#26282a', 'd'); m.box(-.34, .34, -.31, .31, .14, 1.17, 'metal_panel', '#b9812e', 'd')
