"""Campus bench 1.8 m: timber slats on two cast iron ends with arms, back to the bed, front to the walk."""
from _parts import *
NAME = 'bench_walk'; KIND = 'prop'; SKIRT = .08; SOLID = [(-.92, .92, -.34, .34)]
def lod0(m):
    w = '#8b6a48'; c = '#26292b'
    for i in range(4): y = -.26 + i * .125; m.box(-.9, .9, y, y + .1, .42, .455, 'wood', w if i % 2 else '#7f6041')
    for i in range(3): z = .56 + i * .125; y = .235 + i * .03; plate(m, [(-.9, y, z), (.9, y, z), (.9, y + .025, z + .1), (-.9, y + .025, z + .1)], .025, 'wood', w if i % 2 else '#7f6041')
    for x in (-.82, .82):
        beam(m, (x, -.26, -.08), (x, -.24, .62), .045, .05, 'metal', c, False); beam(m, (x, .2, -.08), (x, .33, .95), .045, .05, 'metal', c); beam(m, (x, -.27, .4), (x, .24, .4), .035, .05, 'metal', c, False); beam(m, (x, -.3, .635), (x, .28, .635), .06, .035, 'metal', c)
def lod1(m): m.box(-.9, .9, -.26, .22, .4, .455, 'wood', '#85653f'); plate(m, [(-.9, .235, .56), (.9, .235, .56), (.9, .31, .92), (-.9, .31, .92)], .03, 'wood', '#85653f'); [m.box(x - .03, x + .03, -.25, .25, -.08, .4, 'metal', '#26292b', 'ud') for x in (-.82, .82)]
