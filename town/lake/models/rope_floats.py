"""Four metres of swim line: rope with blue and white floats lying on the water."""
from _parts import *
NAME = 'rope_floats'; KIND = 'prop'; SKIRT = .08; SOLID = []
BLUE, W, ROPE = '#1f5fa8', '#e8e8e0', '#cdbf96'
N = 10
def bow(x): u = (x + 2) / 4; return .1 * math.sin(math.pi * u)
def ring(x, r, n, z=0): return [(x, bow(x) + r * math.cos(6.2832 * i / n), z + r * math.sin(6.2832 * i / n)) for i in range(n)]
def skin(m, A, B, color):
    n = len(A)
    for i in range(n): j = (i + 1) % n; m.poly([A[i], A[j], B[j], B[i]], 'paint', color, True)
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
def lod0(m):
    k = 16
    xs = [-2 + 4 * i / k for i in range(k + 1)]
    for a, b in zip(xs, xs[1:]): skin(m, ring(a, .014, 3), ring(b, .014, 3), ROPE)
    for i in range(N):
        x = -2 + (i + .5) * 4 / N; c = BLUE if i % 2 else W
        P = [ring(x - .12, .035, 6), ring(x - .08, .075, 6), ring(x + .08, .075, 6), ring(x + .12, .035, 6)]
        for a, b in zip(P, P[1:]): skin(m, a, b, c)
        m.poly(P[0][::-1], 'paint', c); m.poly(P[-1], 'paint', c)
def lod1(m):
    for a, b in ((-2, 0), (0, 2)):
        both(m, [(a, bow(a) - .012, 0), (b, bow(b) - .012, 0), (b, bow(b) + .012, 0), (a, bow(a) + .012, 0)], 'paint', ROPE)
    for i in range(N):
        x = -2 + (i + .5) * 4 / N; c = BLUE if i % 2 else W; y = bow(x)
        m.poly([(x - .1, y - .065, .03), (x + .1, y - .065, .03), (x + .1, y + .065, .03), (x - .1, y + .065, .03)], 'paint', c)
        m.poly([(x - .1, y - .07, -.04), (x + .1, y - .07, -.04), (x + .1, y - .065, .03), (x - .1, y - .065, .03)], 'paint', c)
