"""White lawn flagpole with a gold ball and a US flag hanging in soft folds."""
from _parts import *
NAME = 'flagpole_lawn'; KIND = 'large'; SKIRT = .3; SOLID = [(-.08, .08, -.08, .08)]
RED, W, BLUE, GOLD = '#a9242c', '#ecebe6', '#1f2f63', '#d0a235'
H, L, TOP = 1.0, 1.55, 6.82
def S(u, v):
    """Point of the cloth; u from hoist to fly, v from top to bottom. The fly end droops."""
    x = .05 + L * (.62 * u - .08 * u * u)
    z = TOP - v * H * (1 - .08 * u) - L * .62 * u ** 1.5
    y = (.11 * math.sin(u * 11 + v * 1.6) + .035 * math.sin(u * 23 - v * 3)) * min(1, u * 2.2)
    return (x, y, z)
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
def lod0(m, lod=0):
    pole(m, 0, 0, -.3, 6.9, .05, W, 4 if lod else 10, r1=.028, cap=False)
    m.lathe([(0, 6.89), (.05, 6.91), (.075, 6.96), (.05, 7.02), (0, 7.04)] if not lod else [(0, 6.89), (.075, 6.96), (0, 7.04)], 4 if lod else 10, slot='metal', color=GOLD)
    nu, rows = (5, 7) if lod else (20, 13)
    for j in range(rows):
        v0, v1 = j / rows, (j + 1) / rows
        for i in range(nu):
            u0, u1 = i / nu, (i + 1) / nu
            blue = u1 <= .41 and v1 <= .58
            c = BLUE if blue else (RED if j % 2 == 0 else W)
            both(m, [S(u0, v1), S(u1, v1), S(u1, v0), S(u0, v0)], 'paint', c)
    if lod: return
    for r in range(4):
        for k in range(5 - r % 2):
            u = .045 + .072 * k + .036 * (r % 2); v = .075 + .125 * r
            for side in (-1, 1):
                P = [S(u - .012, v), S(u, v + .026), S(u + .012, v), S(u, v - .026)]
                a, b = [P[2][i] - P[0][i] for i in range(3)], [P[1][i] - P[3][i] for i in range(3)]
                n = (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]); l = math.sqrt(sum(q * q for q in n))
                if n[1] < 0: l = -l
                P = [tuple(p[i] + side * .009 * n[i] / l for i in range(3)) for p in P]
                if side > 0: P = P[::-1]
                for t in ((P[0], P[1], P[3]), (P[1], P[2], P[3])): m.poly(list(t), 'paint', W)
    rod(m, (.045, 0, 5.2), (.045, 0, TOP), .004, '#8a8a85', 3)
    m.box(.02, .07, -.02, .02, 1.1, 1.14, 'metal', GALV)
def lod1(m): lod0(m, 1)
