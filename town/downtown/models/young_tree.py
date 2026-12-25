"""Young street maple in October colour, 6 m, staked: stands in tree pits and lot islands until the game's own trees are used."""
from _parts import *
NAME = 'young_tree'; KIND = 'large'; SOLID = [(-.09, .09, -.09, .09)]; SKIRT = .1
def lod0(m, n=555, b=9, sz=.2, cl=26):
    R = random.Random(31); pole(m, 0, 0, -.1, 2.1, .065, '#6d6156', 7, 'wood', False, .05); pole(m, 0, 0, 2.1, 5.2, .05, '#6d6156', 5, 'wood', False, .012); C = []
    for i in range(b):
        a = i * 2.4; z = 2.0 + i * .3; L = 1.6 * math.sqrt(max(.15, 1 - ((z - 3.0) / 3.0) ** 2)); rod(m, (0, 0, z), (L * math.cos(a), L * math.sin(a), z + L * .75), .016, '#6d6156', 3, 'wood')
    for i in range(cl):                                                         # clumps of leaves at the ends of the branches, sky between them
        t = (i + .5) / cl; z = 1 - 1.85 * t; r = math.sqrt(max(0, 1 - z * z)); a = i * 2.39996; k = R.uniform(.62, 1); C.append((1.5 * r * k * math.cos(a), 1.5 * r * k * math.sin(a), 4.05 + 1.65 * z * k, R.uniform(.42, .68), R.choice(('#c8632a', '#cf7d2d', '#b84f27', '#c98f38', '#b9552a'))))
    for i in range(n):
        cx, cy, cz, cr, col = C[i % cl]; x, y, z = (cx + R.gauss(0, .5) * cr, cy + R.gauss(0, .5) * cr, cz + R.gauss(0, .42) * cr); a, t = R.uniform(0, 6.28), R.uniform(-.8, .8); r = sz * R.uniform(.7, 1.25); u = (math.cos(a) * r, math.sin(a) * r, t * r); v = (-math.sin(a) * r * .62, math.cos(a) * r * .62, R.uniform(-.5, .5) * r)
        c = col if R.random() < .6 else R.choice(('#d98a30', '#a8452a', '#dba23c')) if z > cz else R.choice(('#8f4326', '#a5602a', '#8a5a2a')); both(m, [(x - u[0], y - u[1], z - u[2]), (x - v[0], y - v[1], z - v[2]), (x + u[0], y + u[1], z + u[2]), (x + v[0], y + v[1], z + v[2])], 'paint', c)
def lod1(m): lod0(m, 52, 0, .62, 13)
