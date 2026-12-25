"""Parking-bay cart corral of galvanised pipe, two rows of nested carts in it, open end toward -Y."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop import *
NAME = 'cart_corral'; KIND = 'large'; SKIRT = .2
SOLID = [(-1.25, -1.13, -2.5, 2.5), (1.13, 1.25, -2.5, 2.5), (-1.25, 1.25, 2.38, 2.5), (-.92, -.28, .55, 2.3), (.3, .94, -.18, 2.3)]
G = '#9fa4a5'
# (x, handle position of the last cart, number of carts)
ROWS = ((-.6, 1.04, 3), (.62, .32, 6))
def frame(m, n=5, far=False):
    for s in (-1, 1):
        x = s * 1.19
        for y0, y1 in ((-2.47, -.06), (.06, 2.44)):
            for z0, z1 in ((.9, 1.0), (.42, .5)):
                z = z0 if s < 0 else z1
                if far:
                    if z > .7: strip(m, (x, y0, z), (x, y1, z), (0, 0, .07), G)
                    continue
                if z > .7:
                    pts = [(x, y0, -.2), (x, y0, z - .14), (x, y0 + .14, z), (x, y1 - .14, z), (x, y1, z - .14), (x, y1, -.2)]
                    for a, b in zip(pts, pts[1:]): rod(m, a, b, .032, G, n)
                else: rod(m, (x, y0, z), (x, y1, z), .027, G, n)
            if far:
                for y in (y0, y1): strip(m, (x, y, -.2), (x, y, .95), (0, .07, 0), G)
    for z in (.5, .95):
        if far: strip(m, (-1.19, 2.44, z), (1.19, 2.44, z), (0, 0, .07), G)
        else: rod(m, (-1.19, 2.44, z), (1.19, 2.44, z), .027, G, n)
    m.box(-.03, .03, 2.45, 2.5, -.2, 2.0, 'metal', STEEL, 'd')
    m.box(-.36, .36, 2.425, 2.446, 1.5, 2.05, 'metal_panel', '#d9d8cf')
    if not far: m.box(-.32, .32, 2.419, 2.425, 1.9, 1.99, 'paint', '#4f6276', 'b')
def lod0(m):
    frame(m)
    for x, y, k in ROWS:
        t = Mesh(); cart(t, 0, full=False)
        for i in range(1, k): nested(t, i * .24)
        m.add(t, at=(x, y, 0))
def lod1(m):
    frame(m, far=True)
    for x, y, k in ROWS:
        a, b = y - .34, y + (k - 1) * .24 + .5
        for s in (-1, 1):
            q = [(x + s * .23, a, .55), (x + s * .23, b, .6), (x + s * .23, b, .95), (x + s * .27, a, .99)]
            both(m, q[:3], 'metal', WIRE); both(m, [q[0], q[2], q[3]], 'metal', WIRE)
        strip(m, (x - .29, y - .46, 1.02), (x + .29, y - .46, 1.02), (0, 0, .06), 'accent')
