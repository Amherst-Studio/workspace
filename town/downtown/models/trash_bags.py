"""Five tied bags in a heap, collected twice a week."""
from _parts import *
NAME = 'trash_bags'; KIND = 'prop'; LIE = True
def lod0(m):
    for i, (x, y, z, r, h, c) in enumerate(((-.42, .1, 0, .3, .5, '#1f2122'), (.16, .16, 0, .32, .55, '#232526'), (.62, -.02, 0, .27, .42, '#e2e2dc'), (-.1, -.24, 0, .27, .4, '#1c1e1f'), (-.14, .12, .36, .26, .4, '#2a2c2d'))): bag(m, x, y, z, r, h, c, 6, i)
def lod1(m):
    for x, y, z, r, h, c in ((-.4, .05, 0, .33, .5, '#1f2122'), (.16, .06, 0, .33, .72, '#232526'), (.62, -.02, 0, .27, .4, '#e2e2dc')): m.lathe([(r, 0), (r * .8, h * .6), (0, h)], n=6, center=(x, y), slot='metal_panel', color=c)
