"""White mooring post standing in the water, with a blue band and a tie ring."""
from _parts import *
NAME = 'pole_mooring'; KIND = 'prop'; SKIRT = 1.6; SOLID = [(-.05, .05, -.05, .05)]
def lod0(m, lod=0):
    n = 5 if lod else 10
    pole(m, 0, 0, -1.6, 1.43, .045, '#e6e5de', n, 'paint', cap=False)
    m.lathe([(.045, 1.43), (.033, 1.445), (0, 1.45)], n, slot='paint', color='#e6e5de')
    pole(m, 0, 0, 1.17, 1.27, .047, '#24589a', n, 'paint', cap=False)
    if lod: return
    pole(m, 0, 0, -.12, .06, .047, '#6b6a52', n, 'paint', cap=False)
    k = 8
    P = [(0, -.05 - .028 * (1 - math.cos(6.2832 * i / k)), 1.05 + .032 * math.sin(6.2832 * i / k)) for i in range(k)]
    for a, b in zip(P, P[1:] + P[:1]): rod(m, a, b, .007, GALV, 4)
def lod1(m):
    for z0, z1, c in ((-1.6, 1.17, '#e6e5de'), (1.17, 1.27, '#24589a'), (1.27, 1.45, '#e6e5de')): pole(m, 0, 0, z0, z1, .045, c, 5, 'paint', cap=z1 > 1.4)
