"""Heavy timber rail on short posts, 2.4 m, scraped by bumpers."""
from _parts import *
NAME = 'rail_timber'; KIND = 'prop'; SOLID = [(-1.22, 1.22, -.12, .12)]; SKIRT = .3
def lod0(m):
    for x in (-.9, .9): m.box(x - .1, x + .1, -.1, .1, -.3, .32, 'wood', '#6d6252', 'du')
    m.box(-1.2, 1.2, -.12, .12, .32, .54, 'wood', '#7c705d')
    m.poly([(-.5, -.125, .36), (.7, -.125, .4), (.62, -.125, .5), (-.4, -.125, .47)], 'wood', '#a4937a'); [disc(m, x, 0, .545, .03, '#4b4c4c', 7) for x in (-.9, -.7, .7, .9)]
def lod1(m): [m.box(x - .1, x + .1, -.1, .1, -.3, .32, 'wood', '#6d6252', 'dulr') for x in (-.9, .9)]; m.box(-1.2, 1.2, -.12, .12, .32, .54, 'wood', '#7c705d', 'd')
