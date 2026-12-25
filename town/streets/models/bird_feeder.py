"""Bird feeder with a little roof on a pole."""
from _parts import *
NAME = 'bird_feeder'; KIND = 'prop'; SKIRT = .2; SOLID = [(-.12, .12, -.12, .12)]
def lod0(m):
    pole(m, 0, 0, -.2, 1.55, .02, '#3a3d3f', 6); m.lathe([(.02, 1.1), (.18, .98), (.185, .97)], n=8, slot='metal', color='#5a5e60'); m.box(-.17, .17, -.13, .13, 1.55, 1.58, 'wood', '#9a7a52'); m.box(-.1, .1, -.07, .07, 1.58, 1.8, 'glass', '#b9b7a4', 'du'); [m.box(x - .01, x + .01, -.09, .09, 1.58, 1.84, 'wood', '#8a6b46') for x in (-.12, .12)]
    for s in (-1, 1): q = [(-.19, 0, 1.92), (.19, 0, 1.92), (.19, s * .16, 1.8), (-.19, s * .16, 1.8)]; both(m, q, 'wood', '#6d5a40')
def lod1(m): pole(m, 0, 0, -.2, 1.55, .02, '#3a3d3f', 4, cap=False); m.box(-.14, .14, -.1, .1, 1.55, 1.82, 'wood', '#9a7a52'); [both(m, [(-.19, 0, 1.92), (.19, 0, 1.92), (.19, s * .16, 1.8), (-.19, s * .16, 1.8)], 'wood', '#6d5a40') for s in (-1, 1)]
