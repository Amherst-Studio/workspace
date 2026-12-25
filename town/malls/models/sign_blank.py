"""Lot-row marker: a post in a yellow concrete-filled base carrying a lettered blue square."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop import *
NAME = 'sign_blank'; KIND = 'prop'; SKIRT = .2; SOLID = [(-.2, .2, -.2, .2)]
A = 'A'
BLUE = '#2e4f7c'
def lod0(m, lod=0):
    n = 6 if lod else 12
    m.lathe([(.2, -.2), (.2, .74)] if lod else [(.2, -.2), (.2, .7), (.17, .74)], n=n, slot='metal', color='#c49a2a')
    if not lod: disc(m, 0, 0, .74, .17, CONC, n, 'concrete')
    pole(m, 0, 0, .74, 3.0, .045, GALV, 4 if lod else 8)
    m.box(-.3, .3, -.062, -.046, 2.38, 2.98, 'metal', '#9fa3a4', 'f'); m.box(-.3, .3, .046, .062, 2.38, 2.98, 'metal', '#9fa3a4', 'b')
    m.poly([(-.3, -.066, 2.38), (.3, -.066, 2.38), (.3, -.066, 2.98), (-.3, -.066, 2.98)], 'paint', BLUE)
    m.poly([(.3, .066, 2.38), (-.3, .066, 2.38), (-.3, .066, 2.98), (.3, .066, 2.98)], 'paint', BLUE)
    text(m, A, 0, -.066, 2.49, .38, WHITE, lod); text(m, A, 0, .066, 2.49, .38, WHITE, lod, back=True)
def lod1(m): lod0(m, 1)
