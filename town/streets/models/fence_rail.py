"""Split-rail fence, 2.6 m bay, two weathered rails; seen from both sides."""
from _parts import *
NAME = 'fence_rail'; KIND = 'prop'; SOLID = [(-1.32, 1.32, -.08, .08)]; SKIRT = .3
def lod0(m):
    for x in (-1.3, 1.3): m.box(x - .06, x + .06, -.055, .055, -.3, 1.05, 'wood', '#7d7466', 'd')
    for z, t in ((.42, .02), (.85, -.03)): beam(m, (-1.36, .01, z), (0, -.015, z + t), .07, .11, 'wood', '#8d8474', False); beam(m, (0, -.015, z + t), (1.36, .01, z), .07, .11, 'wood', '#877e6e', False)
def lod1(m): [m.box(x - .06, x + .06, -.055, .055, -.3, 1.05, 'wood', '#7d7466', 'du') for x in (-1.3, 1.3)]; [m.box(-1.3, 1.3, -.035, .035, z - .05, z + .06, 'wood', '#8a8171', 'lrdu') for z in (.42, .85)]
