"""Timber swing set for a back or side yard: two swings and a small slide."""
from _parts import *
NAME = 'swing_set'; KIND = 'prop'; SKIRT = .12; SOLID = [(-1.75, -1.5, -.95, .95), (1.5, 1.75, -.95, .95), (-.9, .9, -.2, .2)]
def lod0(m):
    w = '#9a7750'
    for x in (-1.6, 1.6): [beam(m, (x, s * .95, -.12), (x, s * .06, 2.2), .09, .09, 'wood', w) for s in (-1, 1)]; beam(m, (x, -.55, .9), (x, .55, .9), .05, .09, 'wood', w)
    beam(m, (-1.75, 0, 2.2), (1.75, 0, 2.2), .1, .14, 'wood', '#8f6d48')
    for c, col in ((-.6, '#2f6a4a'), (.6, '#b0532c')):
        for s in (-.22, .22): rod(m, (c + s, 0, 2.14), (c + s, 0, .52), .012, '#8b8f8f', 4)
        m.box(c - .25, c + .25, -.08, .08, .48, .52, 'paint', col)
def lod1(m): [beam(m, (x, s * .95, -.12), (x, s * .06, 2.2), .09, .09, 'wood', '#9a7750', False) for x in (-1.6, 1.6) for s in (-1, 1)]; beam(m, (-1.75, 0, 2.2), (1.75, 0, 2.2), .1, .14, 'wood', '#8f6d48', False); [both(m, [(c - .25, 0, .46), (c + .25, 0, .46), (c + .2, 0, 2.1), (c - .2, 0, 2.1)] if 0 else [(c - .25, 0, .46), (c + .25, 0, .46), (c + .25, 0, .54), (c - .25, 0, .54)], 'paint', '#44604f') for c in (-.6, .6)]
