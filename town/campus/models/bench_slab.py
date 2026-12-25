"""Granite slab bench 2 m on two blocks, no back, rough ends: for the pond and the plazas."""
from _parts import *
NAME = 'bench_slab'; KIND = 'prop'; SKIRT = .15; SOLID = [(-1, 1, -.24, .24)]
def lod0(m):
    c = '#a39f99'; m.extrude([(-.24, .33), (.24, .33), (.24, .455), (.225, .47), (-.225, .47), (-.24, .455)], -1, 1, 'stone', c)
    for x in (-.68, .68): m.box(x - .16, x + .16, -.19, .19, -.15, .33, 'stone', '#8f8c87', 'du')
def lod1(m): m.box(-1, 1, -.24, .24, .33, .47, 'stone', '#a39f99'); m.box(-.84, .84, -.19, .19, -.15, .33, 'stone', '#6f6c68', 'du')
