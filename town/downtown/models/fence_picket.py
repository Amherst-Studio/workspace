"""Low black steel fence panel, 2.4 x 0.9 m: tree lawns, churchyards, cafe edges."""
from _parts import *
NAME = 'fence_picket'; KIND = 'prop'; SOLID = [(-1.22, 1.22, -.04, .04)]; SKIRT = .2
def lod0(m):
    for x in (-1.2, 1.2): m.box(x - .03, x + .03, -.03, .03, -.2, .98, 'metal', BLACK, 'd'); m.lathe([(.035, .98), (.04, 1.02), (0, 1.06)], n=6, center=(x, 0), slot='metal', color=BLACK)
    for z in (.12, .8): m.box(-1.17, 1.17, -.018, .018, z, z + .035, 'metal', BLACK, 'lr')
    for i in range(1, 19): x = -1.2 + i * 2.4 / 19; m.box(x - .009, x + .009, -.009, .009, .06, .92, 'metal', BLACK, 'd')
def lod1(m):
    for x in (-1.2, 1.2): m.box(x - .03, x + .03, -.03, .03, -.2, 1.0, 'metal', BLACK, 'd')
    for z in (.12, .8): m.box(-1.17, 1.17, -.018, .018, z, z + .035, 'metal', BLACK, 'lr')
    for i in range(1, 7): x = -1.2 + i * .343; both(m, [(x - .015, 0, .06), (x + .015, 0, .06), (x + .015, 0, .92), (x - .015, 0, .92)], 'metal', BLACK)
