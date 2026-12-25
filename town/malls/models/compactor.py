"""Trash compactor with its roll-off container, the chute meeting the wall at +Y."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop import *
NAME = 'compactor'; KIND = 'large'; SKIRT = .2; SOLID = [(-1.25, 1.25, -4.0, 4.0)]
G, G2, G3 = '#67766d', '#5b685f', '#79857b'
def lod0(m):
    R = random.Random(3)
    m.extrude([(-4.0, .55), (-3.5, .28), (2.0, .28), (2.0, 2.35), (-3.85, 2.35)], -1.15, 1.15, 'metal_panel', G)
    for x in (-1.19, 1.1): m.box(x, x + .09, -3.88, 2.02, 2.35, 2.48, 'metal', G2)
    for y in (-3.86, 1.92): m.box(-1.1, 1.1, y, y + .09, 2.35, 2.47, 'metal', G2)
    for s in (-1, 1):
        for y in (-3.3, -2.25, -1.2, -.15, .9, 1.75): m.box(s * 1.15, s * 1.21, y, y + .12, .36, 2.35, 'metal', G2, 'ud' + ('l' if s > 0 else 'r'))
        m.box(s * .62, s * .8, -3.6, 2.0, .14, .279, 'metal', DARK, 'u')
        wheel(m, s * .71, -3.45, .14, .16, 8, color=DARK); wheel(m, s * .71, 1.75, .14, .16, 8, color=DARK)
        for i in range(5):    # rust running down from the rim
            y = -3.4 + i * 1.05 + R.uniform(-.15, .2); w = R.uniform(.05, .11); l = R.uniform(.35, 1.2); x = s * 1.156
            p = [(x, y, 2.35), (x, y + w * .6, 2.35 - l), (x, y + w, 2.35)]; m.poly(p if s > 0 else p[::-1], 'paint', R.choice((RUST, '#6d5443', '#755a45')))
    rod(m, (-.9, -4.02, .7), (.9, -4.02, .7), .03, DARK, 6); rod(m, (-.9, -3.94, 2.1), (.9, -3.94, 2.1), .03, DARK, 6)
    # the press: charge box, ram housing and chute to the wall
    m.box(-1.1, 1.1, 2.08, 3.45, .18, 1.55, 'metal_panel', G3)
    for x in (-.95, .83):
        for y in (2.15, 3.25): m.box(x, x + .12, y, y + .12, -.2, .18, 'metal', DARK, 'u')
    m.box(-.95, .95, 2.0, 2.08, .35, 1.9, 'metal', DARK)
    m.extrude([(2.25, 1.55), (4.0, 1.55), (4.0, 2.9), (3.3, 2.9), (2.25, 1.95)], -.85, .85, 'metal_panel', G)
    for y in (2.6, 3.0): 
        for s in (-1, 1): m.box(s * 1.1, s * 1.15, y, y + .08, .2, 1.5, 'metal', G2, 'l' if s > 0 else 'r')
    m.box(-.95, .95, 3.88, 3.995, 2.9, 3.0, 'metal', DARK)
    m.box(-.9, .9, 3.45, 4.0, .18, 1.55, 'metal_panel', G2, 'f')
    m.box(1.102, 1.25, 2.3, 2.85, .5, 1.2, 'metal_panel', '#8d938a'); 
    for z, c in ((1.0, '#a3362b'), (.82, '#3d6b45'), (.66, DARK)): m.box(1.25, 1.265, 2.4, 2.48, z, z + .08, 'paint', c, 'l')
    for x in (-.55, -.35): rod(m, (x, 3.4, 1.0), (x, 3.98, 1.0), .03, DARK, 5)
def lod1(m):
    m.box(-1.19, 1.19, -3.9, 2.0, .28, 2.45, 'metal_panel', G)
    m.box(-1.1, 1.1, 2.08, 3.7, -.2, 1.55, 'metal_panel', G3, 'd'); m.box(-.85, .85, 2.3, 4.0, 1.55, 2.9, 'metal_panel', G, 'd')
    for s in (-1, 1): m.box(s * .62, s * .8, -3.55, 1.9, 0, .28, 'metal', DARK, 'u')
