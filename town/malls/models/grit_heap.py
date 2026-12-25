"""Low heap of dark road grit, sand and leaves left where the snow is piled each winter."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop import *
NAME = 'grit_heap'; KIND = 'prop'; SOLID = []; LIE = True; SKIRT = .05
C = ('#4c4843', '#57524a', '#454240', '#605848', '#514c44')
def heap(m, R, n, rings, x=0, y=0, rx=1.5, ry=.9, h=.34, j=.2): blob(m, R, x, y, -.04, rx, ry, h, C, n=n, rings=rings, jit=j, slot='concrete')
def lod0(m):
    R = random.Random(27)
    heap(m, R, 13, ((1.0, 0), (.8, .3), (.55, .7), (.27, .93)))
    heap(m, R, 8, ((1.0, 0), (.6, .6)), 1.05, -.25, .62, .45, .2)
    heap(m, R, 7, ((1.0, 0), (.6, .65)), -1.2, .3, .5, .42, .22)
    for i in range(70):   # leaves and stones on and round it
        a = R.uniform(0, 6.28); r = R.uniform(.25, 1.05); x, y = 1.6 * r * math.cos(a), .95 * r * math.sin(a); s = R.uniform(.035, .07); t = R.uniform(0, 6.28)
        q = math.hypot(x / 1.5, y / .9); z = max(.006, float(np.interp(q, (0, .27, .55, .8, 1.0), (.34, .31, .24, .1, -.02))) + .012)
        if i % 4: m.poly([(x + s * math.cos(t + k * 1.5708) * (1 if k % 2 == 0 else .65), y + s * math.sin(t + k * 1.5708) * (1 if k % 2 == 0 else .65), z + (.03 if k == 0 else .008)) for k in range(4)], 'paint', R.choice(('#8a5a2e', '#9c7433', '#7b4526', '#6f5b36')))
        else: blob(m, R, x, y, z - .03, s * .8, s * .7, s, ('#6d6a63', '#7b776d'), n=4, rings=((1.0, 0),), jit=.2, slot='stone')
def lod1(m): heap(m, random.Random(27), 8, ((1.0, 0), (.6, .75)), rx=1.65, ry=.98)
import numpy as np
