"""Low retaining and seat wall, 2 m of split granite with a flat cap; place every 2 m."""
from _parts import *
NAME = 'wall_low'; KIND = 'prop'; SKIRT = .5; SOLID = [(-1, 1, -.2, .2)]
def lod0(m, lod=0):
    m.box(-1, 1, -.22, .22, .42, .5, 'stone', '#aaa69f')
    if lod: m.box(-1, 1, -.18, .18, -.5, .42, 'stone', '#8d8983', 'ud'); return
    R = random.Random(3); C = ('#8d8983', '#97928b', '#837f7a', '#9c9890')
    for k, (z0, z1) in enumerate(((-.5, .0), (0, .21), (.21, .42))):
        x = -1.
        while x < .999:
            e = min(1., x + R.uniform(.32, .6)); e = 1. if 1 - e < .2 else e; d = R.uniform(.165, .185); m.box(x + .006 + k * .002, e - .006 - k * .002, -d, d, z0 + .004, z1 - .004, 'stone', R.choice(C), 'ud'); x = e
    m.box(-.985, .985, -.155, .155, -.5, .42, 'stone', '#5f5c58', 'udlr')
def lod1(m): lod0(m, 1)
