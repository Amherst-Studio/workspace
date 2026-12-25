"""Shared helpers for the makers in this folder. Axes as in town/geo/lib/mesh.py: X right, Y back, Z up, front = -Y, z=0 the ground."""
import math, random
from mesh import Mesh
import letters
GALV, STEEL, DARK, RUST = '#a3a7a8', '#6d7174', '#2b2e30', '#7a4a30'
CONC, WOOD, WOODOLD, BLACK, WHITE, YELLOW = '#a5a199', '#8a7355', '#847c70', '#1d1f20', '#e9e8e2', '#d9a520'

def pole(m, x, y, z0, z1, r, color=GALV, n=8, slot='metal', cap=True, r1=None):
    r1 = r if r1 is None else r1
    m.tube((x, y, z0), (x, y, z1), r, r1, n=n, slot=slot, color=color, caps=False)
    if cap: m.poly([(x + r1 * math.cos(2 * math.pi * i / n), y + r1 * math.sin(2 * math.pi * i / n), z1) for i in range(n)], slot, color)

def rod(m, a, b, r, color=GALV, n=5, slot='metal', caps=False): m.tube(a, b, r, n=n, slot=slot, color=color, caps=caps)

def plate(m, q, t, slot, color, skip=''):
    """Board of thickness t on the quad q (counter-clockwise seen from its outside). skip 'u' the outside, 'd' the inside."""
    a, b, d = q[0], q[1], q[3]; u = [b[i] - a[i] for i in range(3)]; v = [d[i] - a[i] for i in range(3)]
    n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]); L = math.sqrt(sum(c * c for c in n)); n = [c / L * t for c in n]
    p = [tuple(c[i] + n[i] for i in range(3)) for c in q]
    if 'u' not in skip: m.poly(p, slot, color)
    if 'd' not in skip: m.poly(list(reversed(q)), slot, color)
    if 's' not in skip:
        k = len(q)
        for i in range(k): j = (i + 1) % k; m.poly([q[i], q[j], p[j], p[i]], slot, color)

def beam(m, a, b, w, h, slot, color, ends=True):
    """Square bar from a to b, w wide sideways and h deep."""
    d = [b[i] - a[i] for i in range(3)]; L = math.sqrt(sum(c * c for c in d)); d = [c / L for c in d]
    s = (d[1], -d[0], 0.); l = math.hypot(*s[:2])
    s = (1., 0., 0.) if l < 1e-6 else tuple(c / l for c in s)
    u = (s[1] * d[2] - s[2] * d[1], s[2] * d[0] - s[0] * d[2], s[0] * d[1] - s[1] * d[0])
    P = lambda o, i, j: tuple(o[k] + s[k] * i * w / 2 + u[k] * j * h / 2 for k in range(3))
    C = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for (i, j), (k, l) in zip(C, C[1:] + C[:1]): m.poly([P(a, i, j), P(a, k, l), P(b, k, l), P(b, i, j)][::-1], slot, color)
    if ends: m.poly([P(a, i, j) for i, j in C], slot, color); m.poly([P(b, i, j) for i, j in reversed(C)], slot, color)

def both(m, p, slot, color):
    m.poly(p, slot, color); m.poly(list(reversed(p)), slot, color)

def text(m, s, x, y, z, h, color='#f2efe6', lod=0, style='sans', back=False):
    """Flat painted letters 4 mm in front of the plane y, centred on x, baseline z. back: read from +Y."""
    W, pos, words = letters._layout(s, style); f = -1 if back else 1; Y = y - .004 * f
    L = -W * h / 2
    if lod:
        for a, b, top in words: m.poly([(x + f * (L + u * h), Y, z + v * h) for u, v in ((a, .14), (b, .14), (b, top - .18), (a, top - .18))], 'paint', color)
        return
    for ch, at in pos:
        for t in letters.glyph(ch, style)[1]: m.poly([(x + f * (L + (at + px) * h), Y, z + pz * h) for px, pz in t], 'paint', color)

def disc(m, x, y, z, r, color, n=12, slot='metal'):
    m.poly([(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n), z) for i in range(n)], slot, color)

def bag(m, x, y, z, r, h, color='#1f2122', n=7, seed=0):
    R = random.Random(seed); P = [(r * .75, 0), (r, h * .3), (r * .72, h * .72), (r * .14, h * .9), (r * .2, h)]
    ring = []
    for q, e in P: ring.append([(x + q * (1 + R.uniform(-.13, .13)) * math.cos(6.2832 * i / n), y + q * (1 + R.uniform(-.13, .13)) * math.sin(6.2832 * i / n), z + e) for i in range(n)])
    for a, b in zip(ring, ring[1:]):
        for i in range(n): j = (i + 1) % n; m.poly([a[i], a[j], b[j]], 'metal_panel', color, True); m.poly([a[i], b[j], b[i]], 'metal_panel', color, True)

def blades(m, R, x0, x1, y0, y1, n, h, colors=('#6d7a3c', '#8a8a4a', '#57682f', '#a08d55')):
    """Grass and weed leaves: thin bent triangles, two sided (4 triangles each)."""
    for i in range(n):
        x, y = R.uniform(x0, x1), R.uniform(y0, y1); a = R.uniform(0, 6.2832); H = h * R.uniform(.45, 1.1); w = R.uniform(.008, .02); c, s = math.cos(a), math.sin(a)
        l = H * R.uniform(.15, .5); mid = (x + c * l * .4, y + s * l * .4, H * .6); tip = (x + c * l, y + s * l, H)
        A, B = (x - s * w, y + c * w, -.02), (x + s * w, y - c * w, -.02); both(m, [A, B, mid], 'paint', R.choice(colors)); 
        P, Q = (mid[0] - s * w * .7, mid[1] + c * w * .7, mid[2]), (mid[0] + s * w * .7, mid[1] - c * w * .7, mid[2]); both(m, [P, Q, tip], 'paint', R.choice(colors))

def weld(m, x0, x1, z0, z1, y, wire, step, color=GALV, w=.004):
    """Chain-link mesh: two families of diagonal wires as flat strips, seen from both sides."""
    W, H = x1 - x0, z1 - z0; n = int((W + H) / step)
    for f in (0, 1):
        for i in range(1, n + 1):
            t = i * step - step / 2; a = (max(0, t - H), min(t, H)); b = (min(t, W), max(0, t - W))
            if b[0] - a[0] < .03: continue
            X = (lambda u: x0 + u) if f == 0 else (lambda u: x1 - u); Y = y + (.002 if f else -.002); d = wire * .7071
            p = [(X(a[0]) - d, Y, z0 + a[1] - d), (X(b[0]) - d, Y, z0 + b[1] - d), (X(b[0]) + d, Y, z0 + b[1] + d), (X(a[0]) + d, Y, z0 + a[1] + d)]
            if f: d2 = d; p = [(X(a[0]) + d2, Y, z0 + a[1] - d2), (X(b[0]) + d2, Y, z0 + b[1] - d2), (X(b[0]) - d2, Y, z0 + b[1] + d2), (X(a[0]) - d2, Y, z0 + a[1] + d2)]
            both(m, p, 'metal', color)
