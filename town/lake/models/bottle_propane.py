"""Upright white propane bottle on a small slab, with valve and collar."""
from _parts import *
NAME = 'bottle_propane'; KIND = 'prop'; SKIRT = .1; SOLID = [(-.22, .22, -.22, .22)]
W, BR = '#e4e3dc', '#a8843c'
def both(m, p, slot, color):
    """Thin sheet: two faces 3 mm apart, cut into the same triangles, so that neither side shows through."""
    for i in range(1, len(p) - 1):
        a, b, c = p[0], p[i], p[i + 1]
        u = [b[k] - a[k] for k in range(3)]; v = [c[k] - a[k] for k in range(3)]
        n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]); L = math.sqrt(sum(q * q for q in n))
        if L < 1e-9: continue
        d = [q / L * .0015 for q in n]
        m.poly([tuple(q[k] + d[k] for k in range(3)) for q in (a, b, c)], slot, color)
        m.poly([tuple(q[k] - d[k] for k in range(3)) for q in (c, b, a)], slot, color)
def band(m, a, b, w, color, slot='metal'):
    """Flat two-sided strip w wide from a to b (far level)."""
    d = [b[i] - a[i] for i in range(3)]
    s = (w / 2, 0, 0) if abs(d[2]) > abs(d[0]) else (0, 0, w / 2)
    both(m, [tuple(p[i] + q * s[i] for i in range(3)) for p, q in ((a, -1), (b, -1), (b, 1), (a, 1))], slot, color)
def lod0(m, lod=0):
    m.box(-.27, .27, -.27, .27, -.1, .06, 'concrete', CONC, 'd')
    n = 7 if lod else 16
    prof = [(.15, .06), (.15, .1), (.185, .14), (.185, .93), (.175, .98), (.14, 1.03), (.08, 1.06), (0, 1.07)]
    if lod: prof = [(.15, .06), (.185, .13), (.185, .95), (0, 1.07)]
    m.lathe(prof, n, slot='metal_panel', color=W)
    k = 10 if lod else 20
    for i in range(k):
        if not lod and i in (14, 15, 16): continue
        a, b = 6.2832 * i / k, 6.2832 * (i + 1) / k
        P = lambda t, z: (.118 * math.cos(t), .118 * math.sin(t), z)
        both(m, [P(a, 1.02), P(b, 1.02), P(b, 1.2), P(a, 1.2)], 'metal_panel', W)
    if lod: return
    m.lathe([(.188, .52), (.188, .535)], n, slot='metal', color='#c9c8c2')
    pole(m, 0, 0, 1.06, 1.12, .028, BR, 8, cap=False)
    m.box(-.035, .035, -.035, .035, 1.11, 1.15, 'metal', BR)
    rod(m, (0, -.03, 1.13), (0, -.08, 1.13), .016, BR, 6, caps=True)
    pole(m, 0, 0, 1.15, 1.17, .008, STEEL, 6)
    m.lathe([(0, 1.168), (.045, 1.172), (.045, 1.185), (0, 1.19)], 8, slot='metal', color='#3b3f42')
def lod1(m):
    m.box(-.27, .27, -.27, .27, -.1, .06, 'concrete', CONC, 'd')
    m.lathe([(.15, .06), (.185, .13), (.185, .95), (0, 1.07)], 6, slot='metal_panel', color=W)
    P = [(-.11, -.06), (.11, -.06), (.11, .1), (-.11, .1)]
    for a, b in zip(P, P[1:] + P[:1]): both(m, [(*a, 1.02), (*b, 1.02), (*b, 1.2), (*a, 1.2)], 'metal_panel', W)
