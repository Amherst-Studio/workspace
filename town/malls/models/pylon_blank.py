"""Blank two-post road sign: cream panel in a dark frame on a low brick base."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop import *
NAME = 'pylon_blank'; KIND = 'large'; SKIRT = .3; SOLID = [(-1.7, 1.7, -.45, .45)]
FR = '#3c4143'
def lod0(m):
    m.box(-1.7, 1.7, -.45, .45, -.3, .8, 'brick', '#8a5443', 'du'); m.box(-1.73, 1.73, -.48, .48, .8, .9, 'concrete', CONC)
    for x in (-1.2, 1.02): m.box(x, x + .18, -.09, .09, .9, 2.7, 'metal', FR, 'du')
    m.box(-1.45, 1.45, -.11, .11, 2.7, 5.36, 'metal_panel', FR)
    for s in (-1, 1):
        y = s * .114
        for i, (z0, z1) in enumerate(((2.82, 3.62), (3.68, 4.48), (4.54, 5.24))):
            p = [(-1.33, y, z0), (1.33, y, z0), (1.33, y, z1), (-1.33, y, z1)]; m.poly(p if s < 0 else p[::-1], 'paint', ('#d9d1b6', '#ddd5bb', '#d6ceb2')[i])
    m.box(-1.52, 1.52, -.15, .15, 5.36, 5.5, 'metal', FR)
    for x in (-1.52, 1.45): m.box(x, x + .07, -.14, .14, 2.62, 5.36, 'metal', FR, 'u')
    m.box(-1.45, 1.45, -.14, .14, 2.62, 2.7, 'metal', FR, 'lr')
def lod1(m):
    m.box(-1.72, 1.72, -.47, .47, -.3, .9, 'brick', '#8a5443', 'd')
    for x in (-1.2, 1.02): m.box(x, x + .18, -.09, .09, .9, 2.65, 'metal', FR, 'du')
    m.box(-1.5, 1.5, -.11, .11, 2.65, 5.5, 'metal_panel', FR)
    for s in (-1, 1):
        p = [(-1.33, s * .114, 2.82), (1.33, s * .114, 2.82), (1.33, s * .114, 5.24), (-1.33, s * .114, 5.24)]; m.poly(p if s < 0 else p[::-1], 'paint', '#d9d1b6')
