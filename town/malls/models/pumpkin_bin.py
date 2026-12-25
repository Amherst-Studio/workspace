"""Cardboard bin of pumpkins on a pallet, a few more on the ground."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop import *
NAME = 'pumpkin_bin'; KIND = 'prop'; SKIRT = .08; LIE = True; SOLID = [(-.66, .66, -.55, .55)]
def pumpkin(m, R, x, y, z, r, n=8):
    c = R.choice(('#bf6418', '#c9701c', '#b35714', '#cf7d24')); d = '#9c4c12'; h = r * 1.45; a0 = R.uniform(0, 1)
    P = [[(x + r * q * (1 if i % 2 == 0 else .86) * math.cos(a0 + 6.2832 * i / n), y + r * q * (1 if i % 2 == 0 else .86) * math.sin(a0 + 6.2832 * i / n), z + h * e) for i in range(n)] for q, e in ((.55, 0), (1.0, .38), (.6, .9))]
    for a, b in zip(P, P[1:]):
        for i in range(n): j = (i + 1) % n; quad(m, [a[i], a[j], b[j], b[i]], 'paint', c if i % 2 else d if R.random() < .3 else c)
    for i in range(n): m.poly([P[-1][i], P[-1][(i + 1) % n], (x, y, z + h * .84)], 'paint', d)
    m.tube((x, y, z + h * .82), (x + r * .12, y, z + h * 1.14), r * .12, r * .08, n=4, slot='wood', color='#6b6a3c', caps=False)
def octa(r, z): return [(r * math.cos(.3927 + i * .7854), r * .88 * math.sin(.3927 + i * .7854), z) for i in range(8)]
def bin_(m, lod=0):
    a, b = octa(.6, .135), octa(.62, .82)
    for i in range(8):
        j = (i + 1) % 8; quad(m, [a[i], a[j], b[j], b[i]], 'wood', '#9d7f55' if i % 2 else '#937650')
    c = octa(.575, .82); d = octa(.575, .6)
    for i in range(8):
        j = (i + 1) % 8
        if not lod: quad(m, [b[i], b[j], c[j], c[i]], 'wood', '#b29770')
        quad(m, [c[i], c[j], d[j], d[i]], 'wood', '#7a6141')
    m.poly(d, 'wood', '#5f4b32')
def lod0(m):
    R = random.Random(6)
    pallet(m, 0, 0, 1.25, 1.05, foot=.06); bin_(m)
    for x, y, z, r in ((-.27, -.2, .66, .2), (.24, -.22, .7, .19), (.3, .2, .65, .21), (-.24, .22, .68, .19), (.0, .0, .82, .18)): pumpkin(m, R, x, y, z, r, 8)
    for x, y, r in ((-.82, -.45, .2), (.85, -.3, .16), (.62, -.68, .13)): pumpkin(m, R, x, y, -.02, r, 8)
def lod1(m):
    m.box(-.6, .6, -.52, .52, -.06, .82, 'wood', '#94774f', 'd')
    for x, y, z, r in ((0, 0, .82, .34), (-.82, -.45, 0, .18), (.82, -.35, 0, .15)):
        for i in range(4):
            a, b = i * 1.5708, (i + 1) * 1.5708; m.poly([(x + r * math.cos(a), y + r * math.sin(a), z), (x + r * math.cos(b), y + r * math.sin(b), z), (x, y, z + r * 1.2)], 'paint', '#bf6418')
