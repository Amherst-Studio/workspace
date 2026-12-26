"""Three pumpkins of different size for a step or the foot of a post."""
from _parts import *
NAME = 'pumpkins'; KIND = 'prop'; SOLID = []; SKIRT = .02
def lod0(m): pumpkin(m, 0, 0, .19, .3, 12); pumpkin(m, .33, -.06, .14, .2, 10, '#d27a26'); pumpkin(m, .16, -.27, .09, .12, 8, '#dccfa6')
def lod1(m):
    for x, y, r, h, c in ((0, 0, .18, .28, '#c96a1e'), (.33, -.06, .13, .19, '#d27a26')): m.tube((x, y, 0), (x, y, h * .55), r * .7, r, n=5, slot='paint', color=c, caps=False); m.tube((x, y, h * .55), (x, y, h), r, r * .35, n=5, slot='paint', color=c, caps=False)
