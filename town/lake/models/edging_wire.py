"""One metre of green plastic-coated wire garden edging with arched tops."""
from _parts import *
NAME = 'edging_wire'; KIND = 'prop'; SKIRT = .15; SOLID = [(-.5, .5, -.03, .03)]
C = '#3f6b3a'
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
    r = .008 if lod else .0045; w = .2
    for i in range(5):
        x = -.5 + w * i; k = 2 if lod else 5; a, b = x + r, x + w - r; R = (b - a) / 2; c = (a + b) / 2
        P = [(a, -.15 if not lod else 0), (a, .3 - R)] + [(c - R * math.cos(math.pi * j / k), .3 - R + R * math.sin(math.pi * j / k)) for j in range(1, k + 1)] + [(b, -.15 if not lod else 0)]
        for p, q in zip(P, P[1:]): rod(m, (p[0], 0, p[1]), (q[0], 0, q[1]), r, C, 3)
        if not lod: rod(m, (c, 0, -.1), (c, 0, .3), r * .85, C, 3)
    for z in ((.18,) if lod else (.06, .18)): rod(m, (-.5, -.005, z), (.5, -.005, z), r, C, 3)
def lod1(m):
    for i in range(6):
        x = min(.492, max(-.492, -.5 + .2 * i)); band(m, (x, 0, 0), (x, 0, .25), .014, C)
    for i in range(5): band(m, (-.49 + .2 * i, 0, .28), (-.31 + .2 * i, 0, .28), .03, C)
    band(m, (-.5, -.005, .12), (.5, -.005, .12), .012, C)
