"""A 14.6 m box semi-trailer standing on its landing legs, rear doors toward -Y."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop import *
NAME = 'trailer_box'; KIND = 'large'; SKIRT = .2; LIE = True; SOLID = [(-1.3, 1.3, -7.36, 7.3)]
W, RIB, TRIM = '#cfd0ca', '#bfc1bb', '#8d9092'
def lod0(m):
    R = random.Random(5)
    m.box(-1.27, 1.27, -7.3, 7.3, 1.22, 4.08, 'metal_panel', W)
    for s in (-1, 1):
        for i in range(12):
            y = -6.6 + i * 1.2; m.box(s * 1.27, s * 1.29, y, y + .05, 1.4, 3.94, 'metal_panel', RIB, 'lud' if s > 0 else 'rud')
        for z0, z1 in ((1.18, 1.4), (3.94, 4.1)): m.box(s * 1.27, s * 1.3, -7.32, 7.32, z0, z1, 'metal', TRIM, 'l' if s > 0 else 'r')
        for i in range(11):   # rust running down from the top rail and up from the bottom one
            y = R.uniform(-7, 6.8); w = R.uniform(.02, .07); top = i < 7; z = 3.94 if top else 1.401; l = R.uniform(.25, 1.1) * (-1 if top else .4); x = s * (1.296 + i * .0001)
            p = [(x, y, z), (x, y + w, z), (x, y + w * .6, z + l)]; m.poly(p if (s > 0) == (l > 0) else p[::-1], 'paint', R.choice(('#8b5a3c', '#9b7254', '#75503a')))
        # wheels: tandem pair of duals at the rear
        for y in (-5.75, -4.4): wheel(m, s * 1.02, y, .52, .5, 10, hub='#8c8f8e')
        m.box(s * .5, s * .62, -6.5, 6.9, 1.0, 1.22, 'metal', DARK, 'u')
        m.box(s * .72, s * .84, 4.2, 4.32, .08, 1.22, 'metal', STEEL, 'ud'); m.box(s * .65, s * .91, 4.13, 4.39, -.2, .08, 'metal', DARK)
        m.box(s * .72, s * .74, -6.6, -6.55, 0.55, 1.22, 'metal', DARK, 'u'); m.box(s * .7, s * .76, -7.28, -7.22, .5, 1.22, 'metal', DARK, 'u')
        m.box(s * .72, s * 1.2, -3.78, -3.75, .2, .95, 'metal', BLACK)          # mud flap
        m.box(s * .95, s * 1.2, -7.342, -7.32, 1.23, 1.34, 'paint', '#9c2f26', 'b')
    for y in (-5.75, -4.4): rod(m, (-.78, y, .52), (.78, y, .52), .08, DARK, 6)
    rod(m, (-.72, 4.26, .55), (.72, 4.26, .55), .035, STEEL, 4)
    m.box(-1.2, 1.2, -7.31, -7.2, .45, .58, 'metal', '#4a4d4f')       # under-ride bar
    for s in (-1, 1):
        a, b = sorted((s * .012, s * 1.18)); m.box(a, b, -7.318, -7.3, 1.36, 3.96, 'metal_panel', '#c6c7c1', 'b')
        for x in (s * .32, s * .82):
            rod(m, (x, -7.345, 1.3), (x, -7.345, 4.0), .022, STEEL, 5)
            for z in (1.45, 2.3, 3.85): m.box(x - .05, x + .05, -7.34, -7.318, z, z + .06, 'metal', TRIM, 'b')
            m.box(x - .04, x + s * .25 + .04, -7.385, -7.365, 1.85, 1.9, 'metal', STEEL)
        for z in (1.6, 2.6, 3.5): m.box(*sorted((s * 1.19, s * 1.25)), -7.335, -7.3, z, z + .2, 'metal', TRIM, 'b')
def lod1(m):
    m.box(-1.28, 1.28, -7.3, 7.3, 1.2, 4.08, 'metal_panel', W)
    for s in (-1, 1):
        m.box(s * .77, s * 1.27, -6.25, -3.9, 0, 1.05, 'metal', BLACK, 'u')
        m.box(s * .72, s * .86, 4.2, 4.34, -.2, 1.2, 'metal', STEEL, 'ud')
    m.box(-1.2, 1.2, -7.31, -7.22, .45, .58, 'metal', '#4a4d4f')
    m.poly([(-.03, -7.305, 1.36), (.03, -7.305, 1.36), (.03, -7.305, 3.96), (-.03, -7.305, 3.96)], 'metal', TRIM)
