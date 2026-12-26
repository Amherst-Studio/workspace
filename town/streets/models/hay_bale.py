"""Two square straw bales and a pumpkin, as they stand at a farm gate in October."""
from _parts import *
NAME = 'hay_bale'; KIND = 'prop'; SKIRT = .05; SOLID = [(-.95, .95, -.25, .25)]
def lod0(m):
    R = random.Random(8)
    for x, y in ((-.47, 0), (.47, .02)):
        m.box(x - .45, x + .45, y - .23, y + .23, -.05, .36, 'paint', '#bda15e', 'd'); [m.box(x - .455, x + .455, y + s - .008, y + s + .008, -.04, .366, 'paint', '#d8c896', 'd') for s in (-.1, .1)]
        for i in range(36): a, u, v = R.uniform(-.2, .2), R.uniform(-.44, .44), R.uniform(-.22, .22); q = (x + u, y + v, .362); both(m, [q, (q[0] + .09, q[1] + a * .3, .37 + R.uniform(0, .03)), (q[0] + .09, q[1] + a * .3 + .012, .37)], 'paint', R.choice(('#d0b56e', '#a98f4e', '#c9ad66')))
    o = Mesh(); pumpkin(o, 0, 0, .17, .26, 10); m.add(o, at=(-.4, -.02, .36))
def lod1(m): [m.box(x - .45, x + .45, -.23, .23, -.05, .36, 'paint', '#bda15e', 'd') for x in (-.47, .47)]; m.tube((-.4, 0, .36), (-.4, 0, .6), .16, .1, n=5, slot='paint', color='#c96a1e')
