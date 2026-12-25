"""Young street maple in October colour, 6 m, staked: stands in tree pits and lot islands until the game's own trees are used."""
from _parts import *
NAME = 'young_tree'; KIND = 'large'; SOLID = [(-.09, .09, -.09, .09)]; SKIRT = .1
def lod0(m, n=960, b=9, sz=.17):
    R = random.Random(31); pole(m, 0, 0, -.1, 2.1, .065, '#6d6156', 7, 'wood', False, .05); pole(m, 0, 0, 2.1, 5.2, .05, '#6d6156', 5, 'wood', False, .012); T = []
    for i in range(b): a = i * 2.4; z = 2.0 + i * .3; L = 1.75 * math.sqrt(max(.15, 1 - ((z - 3.0) / 3.0) ** 2)); e = (L * math.cos(a), L * math.sin(a), z + L * .75); T.append(((0, 0, z), e)); rod(m, (0, 0, z), e, .016, '#6d6156', 3, 'wood')
    m.lathe([(0, 2.35), (.8, 2.7), (1.22, 3.5), (1.15, 4.4), (.75, 5.2), (0, 5.6)], n=5 if n < 200 else 9, slot='paint', color='#8a4524')
    for i in range(n):
        while 1:
            p = [R.uniform(-1, 1) for _ in range(3)]; d = sum(c * c for c in p)
            if .42 < d < 1.05: break
        x, y, z = p[0] * 1.75, p[1] * 1.75, 4.05 + p[2] * 1.95; w = 1 - max(0, -p[2]) * .35; x *= w; y *= w; a, t = R.uniform(0, 6.28), R.uniform(-.9, .9); r = sz * R.uniform(.7, 1.3); u = (math.cos(a) * r, math.sin(a) * r, t * r * .6); v = (-math.sin(a) * r * .8, math.cos(a) * r * .8, R.uniform(-.7, .7) * r)
        c = R.choice(('#c8632a', '#d98a30', '#b84f27', '#dba23c', '#a8452a', '#c9742c')) if p[2] > -.35 else R.choice(('#8f4326', '#a5602a', '#96702f')); both(m, [(x - u[0], y - u[1], z - u[2]), (x + v[0], y + v[1], z + v[2]), (x + u[0], y + u[1], z + u[2])], 'paint', c)
def lod1(m): lod0(m, 90, 0, .5)
