"""Finger post: a dark post with three plain direction boards."""
from _parts import *
NAME = 'sign_way'; KIND = 'prop'; SKIRT = .3; SOLID = [(-.07, .07, -.07, .07)]
def lod0(m, lod=0):
    pole(m, 0, 0, -.3, 2.75, .045, '#2b3032', 4 if lod else 8)
    for i, (s, t) in enumerate((('POND', 1), ('LIBRARY', -1), ('PLAZA', 1))):
        z = 2.4 - i * .24; x0, x1 = (.05, .95) if t > 0 else (-.95, -.05); tip = x1 if t > 0 else x0; q = [(x0, -.015, z), (x1, -.015, z), (x1 + .09, -.015, z + .09), (x1, -.015, z + .18), (x0, -.015, z + .18)] if t > 0 else [(x0, -.015, z), (x1, -.015, z), (x1, -.015, z + .18), (x0, -.015, z + .18), (x0 - .09, -.015, z + .09)]
        m.poly(q, 'paint', '#3a4a44'); m.poly([(x, .015, z_) for x, _, z_ in reversed(q)], 'paint', '#3a4a44')
        for a, b in zip(q, q[1:] + q[:1]): m.poly([a, (a[0], .015, a[2]), (b[0], .015, b[2]), b][::1] if False else [b, (b[0], .015, b[2]), (a[0], .015, a[2]), a], 'paint', '#3a4a44')
        if not lod: text(m, s, (x0 + x1) / 2, -.015, z + .045, .095, WHITE)
def lod1(m): lod0(m, 1)
