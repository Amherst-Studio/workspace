"""Telephone and cable pedestals: a tall grey-green one and a short one, knocked off plumb."""
from _parts import *
NAME = 'pedestal'; KIND = 'prop'; SKIRT = .15
def lod0(m):
    m.box(-.24, .0, -.1, .1, -.15, .95, 'metal_panel', '#7f897c', 'd'); m.box(-.255, .015, -.115, .115, .95, 1.0, 'metal_panel', '#747e71'); m.box(-.2, -.04, -.106, -.1, .55, .8, 'metal_panel', '#8b9588', 'b')
    P = Mesh(); P.lathe([(.075, -.15), (.075, .62), (.05, .7), (0, .72)], n=10, slot='metal_panel', color='#9aa08f'); m.add(P, (.2, .02, 0)); m.box(-.18, -.06, -.112, -.106, .3, .42, 'paint', '#d8842c', 'b')
def lod1(m): m.box(-.255, .015, -.11, .11, -.15, 1.0, 'metal_panel', '#7f897c', 'd'); pole(m, .2, .02, -.15, .7, .075, '#9aa08f', 5, 'metal_panel')
