"""Round dark metal garden table with a closed red-brown parasol standing in it."""
from _parts import *
NAME = 'table_metal'; KIND = 'prop'; SKIRT = .05; SOLID = [(-.5, .5, -.5, .5)]
C, C2, CLOTH, CLOTH2 = '#33383a', '#454b4d', '#8a3b2b', '#73301f'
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
    n = 8 if lod else 20
    m.lathe([(0, .69), (.5, .69), (.525, .705), (.525, .73), (0, .73)], n, slot='metal', color=C, smooth=False)
    for i in range(4):
        a = 6.2832 * i / 4 + .785; c, s = math.cos(a), math.sin(a)
        beam(m, (.36 * c, .36 * s, -.03), (.2 * c, .2 * s, .69), .035, .035, 'metal', C, False)
        if not lod: beam(m, (.29 * c, .29 * s, .28), (0, 0, .28), .02, .02, 'metal', C2, False)
    pole(m, 0, 0, .02, 2.5, .022, C2, 4 if lod else 8)
    k = 8 if lod else 16
    rings = [(.035, 1.03), (.13, 1.22), (.115, 1.7), (.07, 2.2), (.025, 2.44)]
    if lod: rings = [(.035, 1.03), (.125, 1.3), (.025, 2.44)]
    def ring(r, z):
        return [(r * (1 if i % 2 == 0 else .55) * math.cos(6.2832 * i / k + z * .5), r * (1 if i % 2 == 0 else .55) * math.sin(6.2832 * i / k + z * .5), z - (.05 if z < 1.1 and i % 2 == 0 else 0)) for i in range(k)]
    P = [ring(*q) for q in rings]
    for A, B in zip(P, P[1:]):
        for i in range(k):
            j = (i + 1) % k; col = CLOTH if (i // 2) % 2 == 0 else CLOTH2
            m.poly([A[i], A[j], B[j]], 'paint', col); m.poly([A[i], B[j], B[i]], 'paint', col)
    for i in range(k): m.poly([P[0][i], (0, 0, 1.03), P[0][(i + 1) % k]], 'paint', CLOTH2)
    if not lod:
        m.lathe([(.098, 1.55), (.098, 1.6)], 10, slot='paint', color=CLOTH2)
        m.lathe([(0, 2.48), (.035, 2.52), (0, 2.57)], 8, slot='metal', color=C)
def lod1(m):
    m.lathe([(0, .69), (.525, .715), (0, .73)], 8, slot='metal', color=C)
    for x in (-.25, .25): band(m, (x * 1.45, 0, -.03), (x * .8, 0, .69), .04, C)
    pole(m, 0, 0, .73, 2.5, .022, C2, 3, cap=False)
    m.lathe([(0, 1.03), (.11, 1.3), (0, 2.45)], 6, slot='paint', color=CLOTH, smooth=False)
