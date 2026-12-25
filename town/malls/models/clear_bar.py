"""Drive-through clearance bar: a post with an arm and a hanging yellow and black tube."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop import *
NAME = 'clear_bar'; KIND = 'prop'; SKIRT = .3; SOLID = [(-1.45, -1.15, -.15, .15)]
Y, K = '#c9a02c', '#26282a'
def lod0(m, lod=0):
    n = 5 if lod else 8
    pole(m, -1.3, 0, -.3, 3.0, .075, Y, n)
    if not lod: m.lathe([(.16, -.3), (.16, .12), (.12, .16), (.075, .16)], n=10, center=(-1.3, 0), slot='concrete', color=CONC); pole(m, -1.3, 0, .5, .72, .078, K, n, cap=False) 
    rod(m, (-1.3, 0, 2.92), (1.3, 0, 2.92), .05, Y, 4 if lod else 6, caps=True)
    if not lod:
        rod(m, (-1.3, 0, 2.45), (-.75, 0, 2.9), .03, Y, 6)
        for x in (-.75, 1.1): rod(m, (x, 0, 2.9), (x, 0, 2.58), .008, STEEL, 3)
    k = 1 if lod else 8; a, b = -.95, 1.3
    for i in range(k): m.tube((a + (b - a) * i / k, 0, 2.5), (a + (b - a) * (i + 1) / k, 0, 2.5), .09, n=n, slot='metal', color=Y if i % 2 == 0 else K, caps=False)
    for x, s in ((a, -1), (b, 1)):
        p = [(x, .09 * math.cos(6.2832 * i / n), 2.5 + .09 * math.sin(6.2832 * i / n)) for i in range(n)]; m.poly(p if s > 0 else p[::-1], 'metal', K)
def lod1(m): lod0(m, 1)
