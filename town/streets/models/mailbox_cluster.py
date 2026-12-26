"""Mailbox cabinet of a group of flats: sixteen small doors on a pedestal; the doors are the front."""
from _parts import *
NAME = 'mailbox_cluster'; KIND = 'prop'; SKIRT = .15; SOLID = [(-.42, .42, -.28, .28)]
def lod0(m):
    c = '#8b8f8d'; m.box(-.4, .4, -.24, .24, .62, 1.52, 'metal_panel', c, 'd'); m.box(-.43, .43, -.27, .27, 1.52, 1.56, 'metal_panel', '#75797a'); m.box(-.15, .15, -.12, .12, 0, .62, 'metal_panel', '#75797a', 'ud'); m.box(-.42, .42, -.3, .3, -.15, .06, 'concrete', CONC, 'd')
    for i in range(4):
        for j in range(4): x, z = -.36 + i * .183, .67 + j * .2; m.box(x, x + .17, -.25, -.24, z, z + .185, 'metal_panel', '#a2a5a3', 'b'); m.box(x + .13, x + .145, -.255, -.25, z + .08, z + .1, 'metal', DARK, 'b')
def lod1(m): m.box(-.42, .42, -.26, .26, .62, 1.55, 'metal_panel', '#8f9391', 'd'); m.box(-.15, .15, -.12, .12, 0, .62, 'metal_panel', '#75797a', 'ud'); m.box(-.42, .42, -.3, .3, -.15, .06, 'concrete', CONC, 'd')
