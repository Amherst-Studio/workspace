"""Helpers shared by the campus_icons_*.py landmarks (not a landmark itself).
Each building is drawn in its own (u,v) frame, square to its walls, then turned into world x,y with place()."""
import math
import numpy as np
from mesh import Mesh

NAME, IDS = 'campus_icons_common', []   # so that building every file in this folder stays harmless


def place(m, local, deg):
    m.add(local, yaw=math.radians(deg))


def turn(ring, deg):
    t = math.radians(-deg)
    c, s = math.cos(t), math.sin(t)
    return [(x * c - y * s, x * s + y * c) for x, y in ring]


class Face:
    """A vertical wall from p0 to p1 (counter-clockwise outline, so outside is on the right of travel).
    s runs along it, z up, d outwards (negative is into the building)."""
    def __init__(f, p0, p1):
        f.p = np.array(p0, float)
        v = np.array(p1, float) - f.p
        f.L = float(np.linalg.norm(v))
        f.t = v / f.L
        f.n = np.array([f.t[1], -f.t[0]])

    def pt(f, s, z, d=0.0):
        q = f.p + f.t * s + f.n * d
        return (q[0], q[1], z)

    def quad(f, m, s0, s1, z0, z1, d, slot, col):
        if s1 - s0 > 1e-4 and z1 - z0 > 1e-4:
            m.poly([f.pt(s0, z0, d), f.pt(s1, z0, d), f.pt(s1, z1, d), f.pt(s0, z1, d)], slot, col)

    def block(f, m, s0, s1, z0, z1, d0, d1, slot, col, skip='', back=False):
        """Box standing on the wall between depths d0 (back) and d1 (front). skip any of l r u d."""
        f.quad(m, s0, s1, z0, z1, d1, slot, col)
        if 'l' not in skip:
            m.poly([f.pt(s0, z0, d0), f.pt(s0, z0, d1), f.pt(s0, z1, d1), f.pt(s0, z1, d0)], slot, col)
        if 'r' not in skip:
            m.poly([f.pt(s1, z0, d1), f.pt(s1, z0, d0), f.pt(s1, z1, d0), f.pt(s1, z1, d1)], slot, col)
        if 'u' not in skip:
            m.poly([f.pt(s0, z1, d1), f.pt(s1, z1, d1), f.pt(s1, z1, d0), f.pt(s0, z1, d0)], slot, col)
        if 'd' not in skip:
            m.poly([f.pt(s0, z0, d0), f.pt(s1, z0, d0), f.pt(s1, z0, d1), f.pt(s0, z0, d1)], slot, col)
        if back:
            m.poly([f.pt(s1, z0, d0), f.pt(s0, z0, d0), f.pt(s0, z1, d0), f.pt(s1, z1, d0)], slot, col)

    def wall(f, m, z0, z1, slot, col, holes=(), s0=0.0, s1=None):
        """Wall surface with real holes. holes: rectangles (a,b,c,d) in s,z."""
        s1 = f.L if s1 is None else s1
        H = [(max(a, s0), min(b, s1), max(c, z0), min(d, z1)) for a, b, c, d in holes
             if min(b, s1) > max(a, s0) and min(d, z1) > max(c, z0)]
        zs = sorted({z0, z1, *[h[2] for h in H], *[h[3] for h in H]})
        rows = []
        for a, b in zip(zs, zs[1:]):
            if b - a < 1e-4:
                continue
            cut = sorted((h[0], h[1]) for h in H if h[2] <= a + 1e-5 and h[3] >= b - 1e-5)
            spans, x = [], s0
            for p, q in cut:
                if p > x + 1e-4:
                    spans.append((x, p))
                x = max(x, q)
            if s1 > x + 1e-4:
                spans.append((x, s1))
            if rows and rows[-1][2] == spans and abs(rows[-1][1] - a) < 1e-5:
                rows[-1][1] = b
            else:
                rows.append([a, b, spans])
        for a, b, spans in rows:
            for p, q in spans:
                f.quad(m, p, q, a, b, 0, slot, col)

    def reveal(f, m, a, b, c, d, depth, slot, col, sill=None, head=True):
        """The four inner sides of a rectangular hole, going back depth metres."""
        k = -depth
        def q(P, co):
            m.poly(P[::-1], slot, co)
        q([f.pt(a, c, k), f.pt(a, c, 0), f.pt(a, d, 0), f.pt(a, d, k)], col)
        q([f.pt(b, c, 0), f.pt(b, c, k), f.pt(b, d, k), f.pt(b, d, 0)], col)
        q([f.pt(a, c, 0), f.pt(a, c, k), f.pt(b, c, k), f.pt(b, c, 0)], sill or col)
        if head:
            q([f.pt(a, d, k), f.pt(a, d, 0), f.pt(b, d, 0), f.pt(b, d, k)], col)

    def window(f, m, a, b, c, d, depth, slot, col, glass='#2c3642', sill=None, frame=None, mull=0, trans=()):
        f.reveal(m, a, b, c, d, depth, slot, col, sill)
        f.quad(m, a, b, c, d, -depth, 'glass', glass)
        if frame:
            for k in range(1, mull + 1):
                x = a + (b - a) * k / (mull + 1)
                f.quad(m, x - .04, x + .04, c, d, -depth + .03, 'metal', frame)
            for z in trans:
                f.quad(m, a, b, z - .035, z + .035, -depth + .045, 'metal', frame)

    def arch(f, m, a, b, c, spring, depth, slot, col, ring=None, glass='#2a333f', door=None, seg=8, frame=None, open_=False):
        """Round-headed opening. The wall must have the hole (a,b,c,spring+(b-a)/2) already cut."""
        r = (b - a) / 2
        x = a + r
        top = spring + r
        P = [(x - r * math.cos(math.pi * i / seg), spring + r * math.sin(math.pi * i / seg)) for i in range(seg + 1)]
        for i, ((s0, z0), (s1, z1)) in enumerate(zip(P, P[1:])):
            cx = a if i < seg / 2 else b
            m.poly([f.pt(cx, top), f.pt(s0, z0), f.pt(s1, z1)], slot, col)
            m.poly([f.pt(s0, z0, -depth), f.pt(s1, z1, -depth), f.pt(s1, z1), f.pt(s0, z0)], slot, col)
        m.poly([f.pt(a, c, -depth), f.pt(a, c), f.pt(a, spring), f.pt(a, spring, -depth)][::-1], slot, col)
        m.poly([f.pt(b, c), f.pt(b, c, -depth), f.pt(b, spring, -depth), f.pt(b, spring)][::-1], slot, col)
        m.poly([f.pt(a, c), f.pt(a, c, -depth), f.pt(b, c, -depth), f.pt(b, c)][::-1], slot, col)
        outline = [f.pt(a, c, -depth), f.pt(b, c, -depth)] + [f.pt(s, z, -depth) for s, z in P[::-1]]
        if not open_:
            m.poly(outline, 'wood' if door else 'glass', door or glass)
        if frame:
            f.quad(m, x - .045, x + .045, c, top - .06, -depth + .035, 'metal', frame)
            f.quad(m, a, b, spring - .045, spring + .045, -depth + .055, 'metal', frame)
        if ring:  # voussoirs: a proud band round the head
            w = min(.42, r * .45)
            O = [(x - (r + w) * math.cos(math.pi * i / seg), spring + (r + w) * math.sin(math.pi * i / seg)) for i in range(seg + 1)]
            for i in range(seg):
                shade = ring if i % 2 else _tone(ring, .9)
                q = [f.pt(*P[i], .07), f.pt(*P[i + 1], .07), f.pt(*O[i + 1], .07), f.pt(*O[i], .07)]
                m.poly(q, 'stone', shade)
                m.poly([f.pt(*O[i], .07), f.pt(*O[i], 0), f.pt(*O[i + 1], 0), f.pt(*O[i + 1], .07)][::-1], 'stone', shade)
                m.poly([f.pt(*P[i], 0), f.pt(*P[i], .07), f.pt(*P[i + 1], .07), f.pt(*P[i + 1], 0)][::-1], 'stone', shade)


def _tone(c, k):
    return '#' + ''.join(f'{min(255, max(0, round(int(c[i:i + 2], 16) * k))):02x}' for i in (1, 3, 5))


tone = _tone


def edges(poly):
    return [Face(poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly))]


def cap(m, poly, z, slot, col, down=False):
    P = [(x, y, z) for x, y in poly]
    m.poly(P[::-1] if down else P, slot, col)
