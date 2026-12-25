"""Dark wire garden chair that goes with the round metal table."""
from _parts import *
NAME = 'chair_metal'; KIND = 'prop'; SKIRT = .05; SOLID = [(-.26, .26, -.26, .28)]
C = '#33383a'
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
    k = 3 if lod else 4; r = .014
    seat = [(-.23, -.23, .45), (.23, -.23, .45), (.2, .2, .45), (-.2, .2, .45)]
    for a, b in zip(seat, seat[1:] + seat[:1]): rod(m, a, b, r, C, k)
    for s in (-1, 1):
        rod(m, (s * .23, -.23, .45), (s * .25, -.27, -.03), r, C, k)
        rod(m, (s * .2, .2, .45), (s * .23, .28, -.03), r, C, k)
        rod(m, (s * .2, .2, .45), (s * .19, .27, .8), r, C, k)
    n = 3 if lod else 8
    top = [(-.19 * math.cos(math.pi * i / n), .27 + .01 * math.sin(math.pi * i / n), .8 + .09 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for a, b in zip(top, top[1:]): rod(m, a, b, r, C, k)
    if lod:
        both(m, [(p[0] * .95, p[1], p[2] - .005) for p in seat], 'metal', C); rod(m, (0, .22, .45), (0, .28, .88), .03, C, 3); return
    for i in range(9):
        x = -.19 + i * .0475; rod(m, (x * 1.18, -.23, .452), (x, .2, .452), .006, C, 3)
    rod(m, (-.215, -.02, .445), (.215, -.02, .445), .008, C, 3)
    rod(m, (-.197, .235, .6), (.197, .235, .6), .009, C, 4)
    for x in (-.12, -.06, 0, .06, .12):
        rod(m, (x * .8, .235, .6), (x, .276, .8 + .09 * math.sqrt(max(0, 1 - (x / .19) ** 2))), .006, C, 3)
def lod1(m):
    both(m, [(-.23, -.23, .45), (.23, -.23, .45), (.2, .2, .45), (-.2, .2, .45)], 'metal', C)
    for s in (-1, 1):
        band(m, (s * .23, -.23, .45), (s * .25, -.27, -.03), .028, C); band(m, (s * .2, .2, .45), (s * .23, .28, -.03), .028, C)
        band(m, (s * .2, .2, .45), (s * .19, .27, .81), .028, C)
    band(m, (-.19, .275, .85), (.19, .275, .85), .08, C); band(m, (0, .23, .45), (0, .275, .82), .05, C)
