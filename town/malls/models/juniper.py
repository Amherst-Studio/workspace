"""Low spreading juniper mat, blue-green."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop import *
NAME = 'juniper'; KIND = 'prop'; SOLID = []; LIE = True; SKIRT = .08
C = ('#4d6a62', '#43605a', '#577268', '#3a5450', '#647666')
def lod0(m):
    R = random.Random(9)
    blob(m, R, 0, 0, -.06, .86, .54, .36, C, n=11, rings=((1.0, 0), (.88, .42), (.66, .72), (.36, .9)), jit=.2)
    for i in range(48):       # sprays reaching out over the ground
        a = i * 6.2832 / 48 * 7 + R.uniform(-.2, .2); r = R.uniform(.45, .95); c, s = math.cos(a), math.sin(a)
        z = .34 * (1 - r * r) + .03; bx, by = c * r * .82, s * r * .5; L = R.uniform(.2, .34); w = R.uniform(.05, .09)
        tip = (max(-1.1, min(1.1, bx + c * L)), max(-.7, min(.7, by + s * L * .75)), z + R.uniform(.0, .12))
        both(m, [(bx - s * w, by + c * w, z), tip, (bx + s * w, by - c * w, z)], 'paint', R.choice(C))
def lod1(m):
    blob(m, random.Random(9), 0, 0, -.06, 1.02, .66, .44, C, n=8, rings=((1.0, 0), (.68, .68)), jit=.15)
