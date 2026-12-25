"""Gas grill under a black cloth cover."""
from _parts import *
NAME = 'grill_covered'; KIND = 'prop'; SKIRT = .05; SOLID = [(-.7, .7, -.33, .33)]
C, C2, LEG = '#1c1e20', '#282b2e', '#3a3d40'
def ring(hx, hy, z, n, seed, wr):
    R = random.Random(seed); out = []
    for i in range(n):
        a = 6.2832 * (i + .5) / n; c, s = math.cos(a), math.sin(a)
        q = 1 + R.uniform(-wr, wr)
        out.append((hx * math.copysign(abs(c) ** .4, c) * q, hy * math.copysign(abs(s) ** .4, s) * q, z + R.uniform(-wr, wr) * .25))
    return out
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
    L = [(.695, .325, .17, .055), (.69, .32, .5, .035), (.70, .31, .84, .015), (.69, .30, .88, .0), (.43, .29, .93, .01), (.41, .27, 1.08, .01), (.36, .2, 1.17, .0), (.28, .08, 1.2, .0)]
    if lod: L = [L[0], L[2], L[5], L[7]]
    P = [ring(a, b, z, n, i + 2, w) for i, (a, b, z, w) in enumerate(L)]
    for k, (A, B) in enumerate(zip(P, P[1:])):
        for i in range(n):
            j = (i + 1) % n; col = C if (i // 2 + (k > 3)) % 2 else '#202325'
            m.poly([A[i], A[j], B[j]], 'paint', col, True); m.poly([A[i], B[j], B[i]], 'paint', col, True)
    m.poly(P[-1], 'paint', C)
    m.poly(P[0][::-1], 'paint', '#0f1011')
    for x in (-.54, .54):
        for y in (-.23, .23):
            m.box(x - .025, x + .025, y - .025, y + .025, .05, .2, 'metal', LEG, 'u')
            if not lod: m.tube((x - .03, y, .045), (x + .03, y, .045), .055, n=8, slot='metal', color='#101112')
    if not lod:
        m.box(-.5, .5, -.335, -.3, .34, .365, 'paint', C2)
def lod1(m):
    L = [(.69, .32, .17), (.70, .31, .86), (.41, .27, 1.08), (.28, .08, 1.2)]
    P = [ring(a, b, z, 6, i, 0) for i, (a, b, z) in enumerate(L)]
    for A, B in zip(P, P[1:]):
        for i in range(6):
            j = (i + 1) % 6; m.poly([A[i], A[j], B[j]], 'paint', C); m.poly([A[i], B[j], B[i]], 'paint', C)
    m.poly(P[-1], 'paint', C); m.poly(P[0][::-1], 'paint', C)
    for x in (-.5, .5):
        for y in (-.2, .2): band(m, (x, y, -.01), (x, y, .2), .07, LEG)
