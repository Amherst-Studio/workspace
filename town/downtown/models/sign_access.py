"""Accessible parking sign on a steel channel post, with the van plate below."""
from _parts import *
NAME = 'sign_access'; KIND = 'prop'; SOLID = [(-.05, .05, -.05, .05)]; SKIRT = .25
BLUE = '#1f4f97'
def post(m, h, lod=0): m.box(-.03, .03, -.012, .018, -.25, h, 'metal', GALV, 'd')
def board(m, w, z0, z1, c, back='#9fa3a4'): m.box(-w / 2, w / 2, -.018, -.014, z0, z1, 'paint', c, 'blr' if 0 else 'b'); m.poly([(w / 2, -.013, z0), (-w / 2, -.013, z0), (-w / 2, -.013, z1), (w / 2, -.013, z1)], 'metal', back)
def wheelchair(m, x, y, z, s, c):
    F = lambda P: m.poly([(x + a * s, y, z + b * s) for a, b in P], 'paint', c)
    F([(-.1 + .09 * math.cos(k * .785), .86 + .09 * math.sin(k * .785)) for k in range(8)]); F([(-.15, .4), (-.03, .4), (-.03, .74), (-.15, .74)]); F([(-.03, .4), (.22, .4), (.22, .49), (-.03, .49)]); F([(-.03, .58), (.18, .58), (.18, .65), (-.03, .65)]); F([(.22, .1), (.31, .1), (.31, .49), (.22, .49)]); F([(.31, .1), (.42, .13), (.4, .2), (.31, .18)])
    N = 12
    for k in range(N - 3):
        a, b = 1.75 + k * 6.2832 / N, 1.75 + (k + 1) * 6.2832 / N; m.poly([(x + p * s, y - .004, z + q * s) for p, q in ((-.05 + .33 * math.cos(a), .27 + .33 * math.sin(a)), (-.05 + .33 * math.cos(b), .27 + .33 * math.sin(b)), (-.05 + .25 * math.cos(b), .27 + .25 * math.sin(b)), (-.05 + .25 * math.cos(a), .27 + .25 * math.sin(a)))], 'paint', c)
def lod0(m): post(m, 2.12); board(m, .32, 1.6, 2.1, BLUE); wheelchair(m, 0, -.023, 1.72, .34, WHITE); m.box(-.15, .15, -.022, -.018, 1.63, 1.7, 'paint', WHITE, 'b'); board(m, .3, 1.38, 1.56, BLUE); text(m, 'VAN', 0, -.02, 1.43, .08, WHITE)
def lod1(m): post(m, 2.12); board(m, .32, 1.6, 2.1, BLUE); m.box(-.09, .07, -.022, -.018, 1.74, 2.0, 'paint', WHITE, 'blrud'); board(m, .3, 1.38, 1.56, BLUE)
