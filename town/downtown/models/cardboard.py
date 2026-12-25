"""Flattened boxes tied in a bale beside two that nobody folded, one gone soft in the rain."""
from _parts import *
NAME = 'cardboard'; KIND = 'prop'; LIE = True
A, B, T = '#a98458', '#947049', '#c9b48e'
def lod0(m):
    for i in range(7):
        y = .02 + i * .05; h = (.92, .8, 1.02, .7, .95, .86, .78)[i]; w = (.5, .62, .55, .6, .48, .58, .5)[i]; s = (.02, -.03, 0, .04, -.02, .03, 0)[i]
        plate(m, [(-w - .1 + s, y, 0), (w - .1 + s, y, 0), (w - .1 + s, y + .1, h), (-w - .1 + s, y + .1, h)], .03, 'paint', (A, B)[i % 2])
    m.box(-.72, -.7, .0, .48, .5, .52, 'metal_panel', '#dcdcd8') if 0 else None
    for x0, x1, y0, y1, h, c in ((.62, 1.04, -.1, .3, .38, A), (.18, .52, -.42, -.12, .26, B)):
        m.box(x0, x1, y0, y1, 0, h, 'paint', c, 'd'); m.box((x0 + x1) / 2 - .03, (x0 + x1) / 2 + .03, y0 - .004, y1 + .004, h - .1, h + .004, 'paint', T, 'dlr')
    plate(m, [(.66, .3, .385), (1.0, .3, .385), (1.0, .52, .55), (.66, .52, .55)], .01, 'paint', A)
def lod1(m): plate(m, [(-.68, .02, 0), (.48, .02, 0), (.48, .12, .9), (-.68, .12, .9)], .3, 'paint', A) if 0 else m.box(-.66, .46, .05, .42, 0, .88, 'paint', A, 'd'); m.box(.62, 1.04, -.1, .3, 0, .38, 'paint', A, 'd'); m.box(.18, .52, -.42, -.12, 0, .26, 'paint', B, 'd')
