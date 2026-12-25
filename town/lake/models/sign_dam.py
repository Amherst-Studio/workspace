"""White metal warning plate on a post: DANGER / DAM AHEAD / KEEP OUT."""
from _parts import *
NAME = 'sign_dam'; KIND = 'large'; SKIRT = .3; SOLID = [(-.42, .42, -.04, .06)]
RED, INK, W = '#b0231c', '#17181a', '#ecebe6'
def lod0(m, lod=0):
    pole(m, 0, .03, -.3, 1.72, .032, GALV, 4 if lod else 8)
    m.box(-.45, .45, -.012, .004, 1.02, 1.78, 'metal_panel', W)
    y = -.012
    m.poly([(-.42, y - .003, 1.52), (.42, y - .003, 1.52), (.42, y - .003, 1.75), (-.42, y - .003, 1.75)], 'paint', RED)
    text(m, 'DANGER', 0, y - .003, 1.565, .14, W, lod)
    text(m, 'DAM AHEAD', 0, y, 1.33, .1, INK, lod)
    text(m, 'KEEP OUT', 0, y, 1.11, .12, RED, lod)
    if lod: return
    for x0, x1, z0, z1 in ((-.42, .42, 1.05, 1.065), (-.42, -.405, 1.065, 1.52), (.405, .42, 1.065, 1.52)):
        m.poly([(x0, y - .002, z0), (x1, y - .002, z0), (x1, y - .002, z1), (x0, y - .002, z1)], 'paint', INK)
def lod1(m): lod0(m, 1)
