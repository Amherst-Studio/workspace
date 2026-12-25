"""Two pallets stood on edge against something behind them (needs a fence or wall 0.35 m behind its middle)."""
from _parts import *
NAME = 'pallets_lean'; KIND = 'prop'; LIE = True
def lod0(m):
    for k, (dx, y0, c) in enumerate(((0, -.12, '#9b8261'), (.55, -.3, '#857660'))):
        T = lambda u, v, o: (dx + u, y0 + v * .26 + o * .96, v * .96 - o * .26 + .02)
        for i in range(6):
            v = i * .92 / 5; q = [T(-.6, v, 0), T(.6, v, 0), T(.6, v + .09, 0), T(-.6, v + .09, 0)]; plate(m, q, .02, 'wood', c)
        for u in (-.58, -.02, .54): q = [T(u, 0, .1), T(u + .04, 0, .1), T(u + .04, 1.01, .1), T(u, 1.01, .1)]; plate(m, q, .09, 'wood', c)
def lod1(m):
    for dx, y0, c in ((0, -.12, '#9b8261'), (.55, -.3, '#857660')): plate(m, [(dx - .6, y0 + .1, .0), (dx + .6, y0 + .1, 0), (dx + .6, y0 + .36, 1), (dx - .6, y0 + .36, 1)], .1, 'wood', c)
