"""One metre of low black border fence of overlapping round wire hoops."""
from _parts import *
NAME = 'fence_arch'; KIND = 'prop'; SKIRT = .15; SOLID = [(-.5, .5, -.03, .03)]
C = '#141617'
def wire(m, a, b, r, y, n):
    """Wire from a to b, (x, z) pairs, cut to -.5..5; what sticks out comes back in at the other end."""
    for off in (-1, 0, 1):
        (x0, z0), (x1, z1) = (a[0] + off, a[1]), (b[0] + off, b[1])
        if x1 < x0: x0, z0, x1, z1 = x1, z1, x0, z0
        if x1 < -.5 or x0 > .5: continue
        if x1 - x0 < 1e-6:
            if x0 >= .5 - 1e-6: continue
            x = max(x0, -.5 + r); rod(m, (x, y, z0), (x, y, z1), r, C, n); continue
        t0, t1 = max(0, (-.5 - x0) / (x1 - x0)), min(1, (.5 - x0) / (x1 - x0))
        if t1 - t0 < 1e-3: continue
        P = [(x0 + (x1 - x0) * t, y, z0 + (z1 - z0) * t) for t in (t0, t1)]
        rod(m, P[0], P[1], r, C, n)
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
    step = .25 if lod else .125; R = .12; k = 2 if lod else 6; r = .009 if lod else .0055; n = 3
    for i in range(int(round(1 / step))):
        x = -.5 + step * (i + .5); y = .004 if i % 2 else -.004
        P = [(x - R, -.15 if not lod else 0), (x - R, .4 - R)] + [(x - R * math.cos(math.pi * j / k), .4 - R + R * math.sin(math.pi * j / k)) for j in range(1, k + 1)] + [(x + R, -.15 if not lod else 0)]
        for a, b in zip(P, P[1:]): wire(m, a, b, r, y, n)
    for z in ((.2,) if lod else (.07, .24)): wire(m, (-.5, z), (.5, z), r, 0, 3)
def lod1(m):
    for i in range(4):
        x = -.5 + .25 * i; y = .004 if i % 2 else -.004
        P = [(x + .006, y, 0), (x + .06, y, .38), (x + .19, y, .38), (x + .244, y, 0)]
        for a, b in zip(P, P[1:]): band(m, a, b, .012, C)
    band(m, (-.5, 0, .15), (.5, 0, .15), .012, C)
