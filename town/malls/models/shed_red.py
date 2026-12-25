"""Display garden shed like a small red barn, white trim, standing on blocks."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop import *
NAME = 'shed_red'; KIND = 'large'; SKIRT = .25; SOLID = [(-1.55, 1.55, -1.3, 1.25)]
RED, TR, ROOF = '#8a3329', '#d9d6cb', '#4a4643'
# gable outline (x, z): walls then gambrel roof
G = [(-1.45, .18), (1.45, .18), (1.45, 1.85), (1.0, 2.5), (0, 2.86), (-1.0, 2.5), (-1.45, 1.85)]
def walls(m):
    for y, rev in ((-1.17, False), (1.17, True)):
        p = [(x, y, z) for x, z in G]; m.poly(p[::-1] if rev else p, 'board_batten', RED)
    for s in (-1, 1):
        p = [(s * 1.45, -1.17, .18), (s * 1.45, 1.17, .18), (s * 1.45, 1.17, 1.85), (s * 1.45, -1.17, 1.85)]; m.poly(p if s > 0 else p[::-1], 'board_batten', RED)
def roof(m, lod=0):
    R = [(-1.56, 1.79), (-1.04, 2.54), (0, 2.91), (1.04, 2.54), (1.56, 1.79)]
    for (xa, za), (xb, zb) in zip(R, R[1:]):
        plate(m, [(xa, -1.28, za), (xb, -1.28, zb), (xb, 1.28, zb), (xa, 1.28, za)][::-1], .045, 'roof_asphalt', ROOF, 's' if lod else '')
def face(m, x0, x1, z0, z1, y, c, slot='wood'): m.poly([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], slot, c)
def lod0(m):
    walls(m); roof(m)
    for x in (-1.3, 0, 1.12):
        for y in (-1.15, .93): m.box(x, x + .2, y, y + .22, -.25, .18, 'block', CONC, 'd')
    for x in (-1.49, 1.39):
        for y in (-1.21, 1.11): m.box(x, x + .1, y, y + .1, .18, 1.8, 'wood', TR, 'd')
    for (xa, za), (xb, zb) in zip(G[2:], G[3:] + G[:1]):
        if za < 1.8 or zb < 1.8: continue
        beam(m, (xa, -1.22, za - .03), (xb, -1.22, zb - .03), .08, .1, 'wood', TR, False)
    # double doors with cross braces
    face(m, -.78, .78, .2, 1.78, -1.182, '#94392d', 'board_batten')
    def brace(a, b): beam(m, (a[0], -1.2, a[1]), (b[0], -1.2, b[1]), .075, .03, 'wood', TR, False)
    for x0, x1 in ((-.78, -.015), (.015, .78)):
        for x in (x0 + .038, x1 - .038): brace((x, .2), (x, 1.78))
        for z in (.24, 1.0, 1.74): beam(m, (x0 + .076, -1.205 - .004, z), (x1 - .076, -1.209, z), .02, .075, 'wood', TR, False)
        beam(m, (x0 + .08, -1.194, .29), (x1 - .08, -1.194, .95), .016, .065, 'wood', TR, False)
        beam(m, (x0 + .08, -1.188, 1.69), (x1 - .08, -1.188, 1.05), .01, .065, 'wood', TR, False)
    for x in (-.1, .06): m.box(x, x + .04, -1.245, -1.215, .95, 1.12, 'metal', DARK, 'b')
    face(m, -.34, .34, 2.02, 2.42, -1.18, TR); face(m, -.28, .28, 2.08, 2.36, -1.186, '#3b4850', 'glass'); face(m, -.015, .015, 2.08, 2.36, -1.191, TR)
    for s in (-1, 1):
        x = s * 1.458
        for y0, y1, z0, z1, c, d in ((-.42, .42, .85, 1.5, TR, 0), (-.34, .34, .93, 1.42, '#3b4850', .006)):
            p = [(x + s * d, y0, z0), (x + s * d, y1, z0), (x + s * d, y1, z1), (x + s * d, y0, z1)]; m.poly(p if s > 0 else p[::-1], 'glass' if d else 'wood', c)
def lod1(m):
    walls(m); roof(m, 1)
    face(m, -.78, .78, .2, 1.78, -1.19, '#b9b0a2'); face(m, -.7, .7, .28, 1.7, -1.196, '#94392d')
    for x in (-1.3, 1.1): m.box(x, x + .2, -1.1, 1.1, -.25, .18, 'block', CONC, 'du')
