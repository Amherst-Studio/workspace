"""Swim raft 2.44 m square on foam floats, with ladder and a strip of red carpet."""
from _parts import *
from dock_wood import deck, GREY, FRAME
from dock_wood_end import ladder
NAME = 'raft_swim'; KIND = 'large'; SKIRT = .9; SOLID = []
FLOAT = '#2a3036'; RED = '#8c3a33'

def floats(m, n):
    for x in (-.82, .82):
        for y in (-.62, .62): m.tube((x, y - .46, .07), (x, y + .46, .07), .23, n=n, slot='paint', color=FLOAT)

def lod0(m):
    deck(m, -1.22, 1.22, 1.22, -1.22, 16, 12, .45)
    for s in (-1, 1):
        m.box(s * 1.17, s * 1.215, -1.215, 1.215, .25, .412, 'wood', FRAME)
        m.box(-1.17, 1.17, s * 1.17, s * 1.215, .25, .412, 'wood', FRAME)
    for x in (-.45, .45): m.box(x - .025, x + .025, -1.17, 1.17, .28, .41, 'wood', FRAME, 'fb')
    floats(m, 12)
    m.box(-1.1, .15, -1.225, -.82, .449, .462, 'paint', RED, 'd')
    m.box(-1.1, .15, -1.235, -1.22, .37, .462, 'paint', RED)
    sub = Mesh(); ladder(sub, .68, -1.22); m.add(sub, at=(0, 0, .05))

def lod1(m):
    for i in range(6): m.box(-1.22, 1.22, 1.22 - (i + 1) * 2.44 / 6, 1.22 - i * 2.44 / 6 - .008, .41, .45, 'wood', GREY[(0, 1, 2, 0, 3, 1)[i]], 'd')
    m.box(-1.215, 1.215, -1.215, 1.215, .25, .412, 'wood', FRAME, 'ud')
    floats(m, 5)
    m.box(-1.1, .15, -1.225, -.82, .449, .465, 'paint', RED, 'd')
    for x in (.48, .88):
        rod(m, (x, -1.31, -.8), (x, -1.31, .85), .025, n=3); rod(m, (x, -1.31, .85), (x, -1.08, .45), .025, n=3)
    for z in (.32, .02): m.box(.48, .88, -1.34, -1.28, z - .02, z + .02, 'metal', GALV, 'lr')
