"""Three covered gas grills in a row, chained together."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop import *
NAME = 'grill_row'; KIND = 'prop'; SKIRT = .12; SOLID = [(-1.9, 1.9, -.35, .35)]
def grill(m, x, c, c2, R):
    for sx in (-.42, .38):
        for sy in (-.22, .18): m.box(x + sx, x + sx + .04, sy, sy + .04, -.12 if sx < 0 else .1, .52, 'metal', DARK, 'ud')
    for sy in (-.24, .24): wheel(m, x + .4, sy, .11, .06, 8, 'y')
    m.box(x - .41, x + .41, -.215, .215, .22, .25, 'metal', '#3b3e40')
    j = lambda: R.uniform(-.02, .02)
    # cover: a skirt flaring down, a shoulder and the rounded hood
    rings = [(.58, .31, .5), (.55, .28, .84), (.42, .25, 1.06), (.2, .13, 1.14)]
    P = [[(x + sx * a + j(), sy * b + j(), z + (j() if k == 0 else 0)) for sx, sy in ((-1, -1), (-.0, -1.06), (1, -1), (1, 1), (0, 1.06), (-1, 1))] for k, (a, b, z) in enumerate(rings)]
    for a, b in zip(P, P[1:]):
        for i in range(6): k = (i + 1) % 6; quad(m, [a[i], a[k], b[k], b[i]], 'metal_panel', c if i not in (2, 5) else c2)
    m.poly(P[-1], 'metal_panel', c)
    both(m, [(x - .2, -.318, .53), (x + .2, -.318, .53), (x + .17, -.31, .66), (x - .17, -.31, .66)], 'metal_panel', c2)
def lod0(m):
    R = random.Random(19)
    for x, c, c2 in ((-1.3, '#33383a', '#2a2e30'), (0, '#454a44', '#393d38'), (1.3, '#2f3236', '#26292c')): grill(m, x, c, c2, R)
    pts = [(-1.72, -.21, .4), (-1.3, -.27, .3), (-.88, -.22, .38), (-.65, -.26, .24), (-.42, -.22, .36), (0, -.27, .3), (.42, -.22, .38), (.65, -.26, .23), (.88, -.22, .36), (1.3, -.27, .29), (1.72, -.21, .4)]
    for a, b in zip(pts, pts[1:]): rod(m, a, b, .012, '#8f9394', 3)
    m.box(-.69, -.61, -.29, -.255, .17, .25, 'metal', '#9a7d32')
def lod1(m):
    for x in (-1.3, 0, 1.3):
        m.box(x - .55, x + .55, -.29, .29, .5, 1.05, 'metal_panel', '#373b3d')
        for s in (-.4, .4): strip(m, (x + s, 0, -.12), (x + s, 0, .5), (.06, 0, 0), DARK)
