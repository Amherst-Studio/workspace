"""Drive-through speaker post with a canopy on an arm."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop import *
NAME = 'order_post'; KIND = 'prop'; SKIRT = .25; SOLID = [(-.25, .25, -.1, .35)]
FR = '#43494b'
def lod0(m):
    m.box(-.07, .07, .14, .28, -.25, 2.45, 'metal', FR, 'd')
    m.box(-.24, .24, -.04, .14, .95, 1.6, 'metal_panel', '#8b8d87')
    m.box(-.17, .17, -.052, -.04, 1.05, 1.34, 'metal', DARK, 'b')
    for i in range(5): z = 1.08 + i * .05; m.box(-.15, .15, -.058, -.052, z, z + .018, 'metal', STEEL, 'b')
    m.box(-.12, .12, -.05, -.04, 1.42, 1.53, 'glass', '#3b4a46', 'b'); m.box(.16, .2, -.055, -.04, 1.46, 1.5, 'paint', '#9c2f26', 'b')
    rod(m, (0, .2, 2.43), (0, -.45, 2.52), .045, FR, 8)
    m.extrude([(-.85, 2.48), (-.05, 2.52), (-.05, 2.57), (-.45, 2.62), (-.85, 2.53)], -.45, .45, 'metal_panel', 'accent')
    m.box(-.2, .2, -.6, -.35, 2.465, 2.49, 'paint', '#e5dfc6', 'u')
    m.box(-.2, .2, .0, .38, -.02, .1, 'concrete', CONC, 'd')
def lod1(m):
    m.box(-.07, .07, .14, .28, -.25, 2.55, 'metal', FR, 'd'); m.box(-.24, .24, -.04, .14, .95, 1.6, 'metal_panel', '#8b8d87')
    m.box(-.45, .45, -.85, -.05, 2.48, 2.57, 'metal_panel', 'accent')
