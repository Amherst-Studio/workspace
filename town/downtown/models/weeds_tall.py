"""Goldenrod and bramble in a neglected corner, about a metre across."""
from _parts import *
NAME = 'weeds_tall'; KIND = 'prop'; SOLID = []; LIE = True; SKIRT = .04
def lod0(m):
    R = random.Random(22); blades(m, R, -.5, .5, -.35, .35, 80, .55)
    for i in range(9):
        x, y, h = R.uniform(-.4, .4), R.uniform(-.28, .28), R.uniform(.7, 1.15); dx, dy = R.uniform(-.12, .12), R.uniform(-.12, .12); rod(m, (x, y, -.02), (x + dx, y + dy, h), .006, '#6f6240', 3, 'paint')
        for k in range(5): a = R.uniform(0, 6.28); r = .09; z = h - k * .06; both(m, [(x + dx, y + dy, z + .05), (x + dx + r * math.cos(a), y + dy + r * math.sin(a), z - .01), (x + dx + .02, y + dy + .02, z - .04)], 'paint', R.choice(('#c39a35', '#a98a3d', '#8b6d3a')))
def lod1(m): R = random.Random(22); blades(m, R, -.45, .45, -.3, .3, 14, .95, ('#8a8a4a', '#a08d55', '#b39038'))
