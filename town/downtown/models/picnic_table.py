"""Wooden picnic table with carved initials, behind the ice cream and pizza places."""
from _parts import *
NAME = 'picnic_table'; KIND = 'prop'; LIE = True
def lod0(m):
    c, d = '#8d7a60', '#7d6c56'
    for i in range(5): y = -.37 + i * .15; m.box(-.9, .9, y, y + .138, .72, .76, 'wood', c if i % 2 else '#967f63')
    for y in (-.8, -.655, .52, .665): m.box(-.9, .9, y, y + .135, .42, .455, 'wood', c)
    for x in (-.62, .58):
        m.box(x, x + .04, -.76, .76, .33, .42, 'wood', d); m.box(x, x + .04, -.36, .36, .635, .72, 'wood', d, 'u')
        for s in (-1, 1): beam(m, (x - .025, s * .66, 0), (x - .025, s * .22, .72), .04, .09, 'wood', d)
def lod1(m): m.box(-.9, .9, -.37, .37, .72, .76, 'wood', '#8d7a60'); [m.box(-.9, .9, a, b, .42, .455, 'wood', '#8d7a60', 'd') for a, b in ((-.8, -.52), (.52, .8))]; [m.box(x, x + .05, -.6, .6, 0, .72, 'wood', '#6f6150', 'udlr') for x in (-.62, .58)]
