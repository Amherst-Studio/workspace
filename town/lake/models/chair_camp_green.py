"""Green folding camping chair with a cup holder in one arm."""
from _parts import *
NAME = 'chair_camp_green'; KIND = 'prop'; SKIRT = .05; SOLID = [(-.42, .42, -.32, .34)]
G, G2, FR, IN = '#3f6540', '#2f4e32', '#2b2e30', '#161a17'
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
    k = 3 if lod else 5; r = .012
    for s in (-1, 1):
        x = s * .29
        rod(m, (x, -.29, -.02), (x, .25, .48), r, FR, k)
        rod(m, (x, .29, -.02), (x, -.23, .44), r, FR, k)
        rod(m, (x, .2, .4), (x, .34, .96), r, FR, k)
        rod(m, (x, -.24, .42), (x * 1.14, -.25, .63), r, FR, k)
        if not lod:
            rod(m, (-.29, s * .26, .03), (.29, s * .26, .43), r * .8, FR, k)
        # padded arm from the back post to the front post
        a0, a1 = sorted((s * .265, s * .375))
        arm = [(a0, -.29, .625), (a1, -.29, .625), (a1, .28, .675), (a0, .28, .675)]
        plate(m, arm, .025, 'paint', G2)
    n = 1 if lod else 4
    xs = [-.28 + .56 * i / n for i in range(n + 1)]
    sag = lambda x: .05 * (1 - (x / .28) ** 2)
    for a, b in zip(xs, xs[1:]):
        both(m, [(a, -.24, .45 - sag(a) * .4), (b, -.24, .45 - sag(b) * .4), (b, .21, .43 - sag(b)), (a, .21, .43 - sag(a))], 'paint', G)
        both(m, [(a, .215 + sag(a), .45), (b, .215 + sag(b), .45), (b, .33 + sag(b), .93), (a, .33 + sag(a), .93)], 'paint', G)
    # cup holder: a mesh pocket through the front of the right arm
    n = 4 if lod else 10; cx, cy = .33, -.21
    ring = lambda q, z: [(cx + q * math.cos(6.2832 * i / n), cy + q * math.sin(6.2832 * i / n), z) for i in range(n)]
    A, B, C = ring(.045, .56), ring(.053, .668), ring(.04, .668)
    for i in range(n):
        j = (i + 1) % n
        m.poly([A[i], A[j], B[j], B[i]], 'paint', G)
        m.poly([B[i], B[j], C[j], C[i]], 'metal', FR)
    m.poly([(p[0], p[1], .661 + (p[1] - cy) * .09) for p in C], 'paint', IN)
    m.poly(A[::-1], 'paint', G)
def lod1(m):
    for s in (-1, 1):
        x = s * .29
        band(m, (x, -.29, -.02), (x, .25, .48), .03, FR); band(m, (x, .29, -.02), (x, -.23, .44), .03, FR); band(m, (x, .2, .4), (x, .34, .96), .03, FR)
        a0, a1 = sorted((s * .265, s * .375))
        both(m, [(a0, -.29, .64), (a1, -.29, .64), (a1, .28, .69), (a0, .28, .69)], 'paint', G2)
    both(m, [(-.28, -.24, .43), (.28, -.24, .43), (.28, .21, .4), (-.28, .21, .4)], 'paint', G)
    both(m, [(-.28, .23, .45), (.28, .23, .45), (.28, .34, .93), (-.28, .34, .93)], 'paint', G)
    band(m, (.33, -.24, .56), (.33, -.24, .66), .09, G, 'paint')
