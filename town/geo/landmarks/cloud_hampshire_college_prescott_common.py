"""Shared builder for the Prescott House mods of Hampshire College (not a landmark itself).

A block is a handful of gabled and flat masses that overlap, steel galleries and steel stairs. Each block file gives its own measured
numbers; nothing of one block is fixed here. Coordinates are the building frame (u,v), turned by P['angle'] at the end.

P['masses']: dict(n=name, u=(u0,u1), v=(v0,v1), prof=[(t,z),...], axis='v'|'u', brick={side: top or [(a,b,top),...]})
    The roof is the profile (t along v, or along u when axis='u') carried across the other direction. A wall is drawn only above whatever
    other mass stands outside it, so masses may simply overlap. brick: below this height a wall is dark glazed block, above it ribbed metal;
    sides are S W N E (S = -v); a and b are building coordinates along that wall. Default P['brick'].
P['open']: dict(mass name -> list of (side, kind, at, ...)); at is the building coordinate along the wall (u on S and N, v on E and W).
    ('S','strip',at,width,z0,z1)   recessed cream panel from z0 to z1 with one window at every floor it covers
    ('S','win',at,width,z0,z1)     single window
    ('S','door',at,z0)             red door, 1.0 x 2.15 m
    ('S','glass',at,width,z0,z1)   wide dark window wall with mullions
P['walks']: (u0,u1,v0,v1,z,sides) steel gallery, railed on the named sides; an 'x' among them means no posts (hung under another).
P['stairs']: ((u,v) from, (u,v) to, z from, z to, width), one straight flight.
P['vents']: (mass, u, v) hooded roof vent; P['rails']: (u0,v0,u1,v1,z); P['lamps']: (side,u,v,z); P['pipes']: (side,u,v,z0,z1);
P['things']: (kind,u0,u1,v0,v1,z0,z1), kind step, bench, plate, meter or board (platen, boardn on a wall facing +v).
A mass may also name cream='S...' for sides that are painted panel walls instead of metal.
P['walls'] (optional): {edge of the record ring: [ground height at points along it]}, rows of scan/ground-hampshire-college.txt.
    Walls, plinth, gallery posts, door steps and the feet of stairs (given as z to = 0) then follow the ground.
    Without it the ground is level at about 0 and walls go down to FOOT.
P['texture'] (optional): (rib spacing, mortar joint spacing) in metres.
P['cap'], P['capslot'] (optional): colour and material of ridge caps, rakes, gutters, roof vents and flat-roof edges (default TRIM, metal).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from old_campus_common import Mesh, face, q, bx, shade, turned, uv

NAME, IDS = 'cloud_hampshire_college_prescott_common', []      # so that building every file in this folder stays harmless

METAL = '#c1c6c8'
METAL2 = '#a9afb3'
RIB = '#d3d7d9'
ROOF = '#c6cbce'
SEAM = '#e0e4e5'
TRIM = '#dfe1e0'
BRICK = '#3e302e'
BRICK2 = '#453533'
MORTAR = '#75685f'
CREAM = '#d0c49c'
CREAM2 = '#c6ba93'
FRAME = '#262b2c'
GLASS = '#27343a'
GLASS2 = '#33434a'
RED = '#8a3029'
STEEL = '#7b2f27'
TREAD = '#5e3a33'
CONC = '#a5a29a'
MEMB = '#77787a'
FOOT = -0.6
FLOOR = 2.9


def lerp(pts, t):
    if t <= pts[0][0]:
        return pts[0][1]
    for (a, za), (b, zb) in zip(pts, pts[1:]):
        if t <= b:
            return za + (zb - za) * (t - a) / max(b - a, 1e-6)
    return pts[-1][1]


def height(M, u, v):
    """Roof height of one mass at (u,v), or None outside it."""
    if not (M['u'][0] - 1e-6 <= u <= M['u'][1] + 1e-6 and M['v'][0] - 1e-6 <= v <= M['v'][1] + 1e-6):
        return None
    return lerp(M['prof'], u if M.get('axis') == 'u' else v)


def ground(P, u, v):
    """Ground height at (u,v): the nearest points of the block's table, weighted by distance."""
    T = P.get('ground')
    if not T:
        return 0.0
    near = sorted((math.dist((u, v), (a, b)), z) for a, b, z in T)[:2]
    w = [1 / (d + .05) for d, _ in near]
    return sum(k * z for k, (_, z) in zip(w, near)) / sum(w)


def foot(P, u, v):
    return max(ground(P, u, v) - .35, -1.5) if P.get('ground') else FOOT


def cover(P, me, u, v):
    h = [height(M, u, v) for M in P['masses'] if M is not me]
    return max([x for x in h if x is not None], default=foot(P, u, v))


def ends(M, side):
    """Wall p0 -> p1 counter-clockwise, outward normal."""
    (a, b), (c, d) = M['u'], M['v']
    return dict(S=((a, c), (b, c), (0, -1)), E=((b, c), (b, d), (1, 0)), N=((b, d), (a, d), (0, 1)), W=((a, d), (a, c), (-1, 0)))[side]


def clip(poly, z, keep_above):
    out = []
    for i, p in enumerate(poly):
        r = poly[(i + 1) % len(poly)]
        ip = (p[1] >= z) == keep_above or abs(p[1] - z) < 1e-9
        ir = (r[1] >= z) == keep_above or abs(r[1] - z) < 1e-9
        if ip:
            out.append(p)
        if ip != ir:
            t = (z - p[1]) / (r[1] - p[1])
            out.append((p[0] + (r[0] - p[0]) * t, z))
    return out


def area(p):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1]))) / 2


def wpoly(f, pts, d, slot, color):
    if len(pts) >= 3 and area(pts) > .004:
        clean = [p for i, p in enumerate(pts) if math.dist(p, pts[i - 1]) > 1e-4]
        if len(clean) >= 3:
            f.poly([(x, -d, z) for x, z in clean], slot, color)


class Wall:
    """One side of one mass: the open part of it above the ground and above the neighbours."""

    def __init__(s, P, M, side):
        s.p0, s.p1, n = ends(M, side)
        s.L = math.dist(s.p0, s.p1)
        s.ux, s.uy = (s.p1[0] - s.p0[0]) / s.L, (s.p1[1] - s.p0[1]) / s.L
        s.axis = 0 if side in 'SN' else 1
        inside = lambda x: (s.p0[0] + s.ux * x, s.p0[1] + s.uy * x)
        cuts = {0.0, s.L}
        for N in P['masses']:
            for t in (N['u'] if s.axis == 0 else N['v']):
                cuts.add(s.x(t))
        for N in [M] + P['masses']:
            along = 'u' if N.get('axis') == 'u' else 'v'
            if along == ('u' if s.axis == 0 else 'v'):
                for t, _ in N['prof']:
                    cuts.add(s.x(t))
        brick = M.get('brick', P['brick'])
        if isinstance(brick, dict):
            brick = brick.get(side, P['brick'])
        s.brick = [(min(s.x(a), s.x(b)), max(s.x(a), s.x(b)), z) for a, b, z in brick] if isinstance(brick, list) else [(0, s.L, brick)]
        for a, b, _ in s.brick:
            cuts.update((a, b))
        s.cream = side in M.get('cream', '')                    # painted panel wall instead of ribbed metal
        if P.get('ground'):
            cuts.update(s.L * i / int(s.L / 5 + 1) for i in range(int(s.L / 5 + 1)))
        s.g = (lambda x, P=P, p0=s.p0, ux=s.ux, uy=s.uy: ground(P, p0[0] + ux * x, p0[1] + uy * x)) if P.get('ground') else None
        cuts = sorted(c for c in cuts if -1e-6 <= c <= s.L + 1e-6)
        s.segs = []
        for a, b in zip(cuts, cuts[1:]):
            if b - a < .02:
                continue
            top, low = [], []
            for x in (a + .004, b - .004):
                u, v = inside(x)
                top.append(height(M, u - n[0] * .002, v - n[1] * .002))
                low.append(cover(P, M, u + n[0] * .02, v + n[1] * .02))
            if top[0] <= low[0] + .03 and top[1] <= low[1] + .03:
                continue
            s.segs.append((a, b, top, low))

    def x(s, t):
        """Distance along the wall of building coordinate t."""
        d = (s.ux, s.uy)[s.axis]
        return (t - s.p0[s.axis]) * d

    def at(s, x, which):
        for a, b, top, low in s.segs:
            if a - 1e-6 <= x <= b + 1e-6:
                t = top if which == 'top' else low
                return t[0] + (t[1] - t[0]) * (x - a) / (b - a)
        return None

    def fits(s, x0, x1, z0, z1):
        for x in [x0, x1, (x0 + x1) / 2] + [c for a, b, _, _ in s.segs for c in (a, b) if x0 < c < x1]:
            t, lo = s.at(x, 'top'), s.at(x, 'low')
            if t is None or z0 < lo + .05 or z1 > t - .06:
                return False
        return True

    def brick_at(s, x):
        for a, b, z in s.brick:
            if a - 1e-6 <= x <= b + 1e-6:
                return z
        return 0.0


def draw_wall(f, w, holes, lod):
    slot, color = ('paint', CREAM) if w.cream else ('metal_panel', METAL)
    cuts = sorted({c for h in holes for c in (h[0], h[1])})
    for a, b, top, low in w.segs:
        xs = [a] + [c for c in cuts if a + .002 < c < b - .002] + [b]
        for x0, x1 in zip(xs, xs[1:]):
            T = lambda x: top[0] + (top[1] - top[0]) * (x - a) / (b - a)
            B = lambda x: min(T(x), low[0] + (low[1] - low[0]) * (x - a) / (b - a))
            over = sorted((h for h in holes if h[0] < x0 + .002 and h[1] > x1 - .002), key=lambda h: h[2])
            bands, lo = [], None
            for h in over:
                bands.append((lo, h[2]))
                lo = h[3]
            bands.append((lo, None))
            bz = w.brick_at((x0 + x1) / 2)
            for z0, z1 in bands:
                p = [(x0, B(x0) if z0 is None else z0), (x1, B(x1) if z0 is None else z0),
                     (x1, T(x1) if z1 is None else z1), (x0, T(x0) if z1 is None else z1)]
                if p[3][1] - p[0][1] < .003 and p[2][1] - p[1][1] < .003:
                    continue
                wpoly(f, clip(p, bz, False), 0, 'block', BRICK)
                wpoly(f, clip(p, bz, True), 0, slot, color)


def gaps(lo, hi, cuts):
    """[lo,hi] less the intervals in cuts."""
    out, z = [], lo
    for a, b in sorted(cuts):
        if a > z:
            out.append((z, min(a, hi)))
        z = max(z, b)
        if z >= hi:
            break
    if z < hi:
        out.append((z, hi))
    return [(a, b) for a, b in out if b - a > .08]


def texture_wall(f, w, holes, rib=.5, joint=.42):
    """Ribs on the metal, mortar joints on the dark block: the two things that make this wall read."""
    n = int(w.L / rib)
    for i in range(1, 1 if w.cream else n):
        x = i * w.L / n
        t, lo = w.at(x, 'top'), w.at(x, 'low')
        if t is None:
            continue
        cuts = [(h[2] - .06, h[3] + .06) for h in holes if h[0] - .08 < x < h[1] + .08]
        for z0, z1 in gaps(max(lo, w.brick_at(x), 0), t - .16, cuts):
            bx(f, x - .035, x + .035, 0, .035, z0, z1, RIB, 'metal_panel', 'bdu')
    n = int(w.L / joint)
    for i in range(1, n):                                   # stack bond: the upright joints run through
        x = i * w.L / n
        t, lo = w.at(x, 'top'), w.at(x, 'low')
        if t is None:
            continue
        cuts = [(h[2] - .02, h[3] + .02) for h in holes if h[0] - .02 < x < h[1] + .02]
        for z0, z1 in gaps(max(lo, w.g(x) + .14 if w.g else 0.02), min(t, w.brick_at(x)), cuts):
            q(f, x - .007, x + .007, z0, z1, .006, MORTAR, 'block')
    for a, b, top, low in w.segs:
        for x0, x1, bz in w.brick:
            x0, x1 = max(x0, a), min(x1, b)
            if x1 - x0 < .1:
                continue
            z = .3
            while w.g and z - .46 > min(low) + .45:
                z -= .46
            while z < min(bz, max(top) - .1):
                if z > max(low) and z < min(top):
                    cuts = [(h[0] - .02, h[1] + .02) for h in holes if h[2] - .02 < z < h[3] + .02]
                    for s0, s1 in gaps(x0, x1, cuts):
                        q(f, s0, s1, z - .006, z + .006, .0095 if w.g else .007, MORTAR, 'block')
                z += .46
        for x0, x1, bz in w.brick:                          # flashing where metal meets block
            x0, x1 = max(x0, a), min(x1, b)
            if x1 - x0 > .1 and max(low) < bz < min(top) - .35:
                for s0, s1 in gaps(x0, x1, [(h[0], h[1]) for h in holes if h[2] < bz < h[3]]):
                    bx(f, s0, s1, 0, .06, bz - .03, bz + .04, TRIM, 'metal', 'blr')


def pane(f, x0, x1, z0, z1, d, lod, glass=GLASS, transom=True):
    """Window with its dark frame; d is the depth of the frame face behind the wall plane."""
    q(f, x0, x1, z0, z1, -d - .07, glass, 'glass')
    if lod:
        return
    for a, b, c, e in ((x0, x0 + .07, z0, z1), (x1 - .07, x1, z0, z1), (x0 + .07, x1 - .07, z0, z0 + .07), (x0 + .07, x1 - .07, z1 - .07, z1)):
        q(f, a, b, c, e, -d, FRAME, 'metal')
    if x1 - x0 > .8:
        xm = (x0 + x1) / 2
        q(f, xm - .03, xm + .03, z0 + .07, z1 - .07, -d - .01, FRAME, 'metal')
    if transom and z1 - z0 > 1.0:
        zm = z0 + (z1 - z0) * .66
        q(f, x0 + .07, x1 - .07, zm - .025, zm + .025, -d - .012, FRAME, 'metal')
    for a, b, c, e in ((x0, x0, z0, z1), (x1, x1, z1, z0)):                 # side reveals of the frame
        f.poly([(a, d + .07, c), (a, d, c), (b, d, e), (b, d + .07, e)], 'metal', FRAME)


def reveal(f, x0, x1, z0, z1, d, color, slot):
    f.poly([(x0, d, z1), (x1, d, z1), (x1, 0, z1), (x0, 0, z1)], slot, color)
    f.poly([(x0, 0, z0), (x1, 0, z0), (x1, d, z0), (x0, d, z0)], 'metal', TRIM)
    f.poly([(x0, d, z0), (x0, d, z1), (x0, 0, z1), (x0, 0, z0)], slot, color)
    f.poly([(x1, 0, z0), (x1, 0, z1), (x1, d, z1), (x1, d, z0)], slot, color)


def opening(f, h, lod, seed):
    x0, x1, z0, z1, kind = h
    if lod:
        q(f, x0, x1, z0, z1, .03, {'strip': CREAM, 'door': RED}.get(kind, GLASS), 'paint' if kind in ('strip', 'door') else 'glass')
        if kind == 'strip':
            k = math.floor(z0 / FLOOR + .3)
            while k * FLOOR + .85 <= z1 - .9:
                q(f, x0, x1, max(z0, k * FLOOR + .85), min(z1, k * FLOOR + 2.3), .045, GLASS, 'glass')
                k += 1
        return
    if kind == 'strip':
        d = .12
        reveal(f, x0, x1, z0, z1, d, FRAME, 'metal')
        wins = []
        k = math.floor(z0 / FLOOR + .3)
        while k * FLOOR + .85 <= z1 - .9:
            a, b = max(z0 + .1, k * FLOOR + .85), min(z1 - .08, k * FLOOR + 2.3)
            if b - a > .8:
                wins.append((a, b))
            k += 1
        for a, b in gaps(z0, z1, wins):
            q(f, x0, x1, a, b, -d, CREAM if (int(a) + seed) % 3 else CREAM2, 'paint')
        for a, b in wins:
            q(f, x0, x1, a, b, -d - .07, GLASS2 if (int(a * 3) + seed) % 4 == 0 else GLASS, 'glass')
            for p, r, c, e in ((x0, x0 + .08, a, b), (x1 - .08, x1, a, b), (x0 + .08, x1 - .08, a, a + .08), (x0 + .08, x1 - .08, b - .08, b)):
                q(f, p, r, c, e, -d, FRAME, 'metal')
            xm = x0 + (x1 - x0) * .5
            q(f, xm - .03, xm + .03, a + .08, b - .08, -d - .01, FRAME, 'metal')
            zm = a + (b - a) * .66
            q(f, x0 + .08, x1 - .08, zm - .025, zm + .025, -d - .012, FRAME, 'metal')
            bx(f, x0, x1, -d, -d + .05, a - .06, a, TRIM, 'metal', 'bd')
    elif kind == 'door':
        d = .2
        reveal(f, x0, x1, z0, z1, d, CREAM, 'paint')
        q(f, x0, x1, z0, z1, -d, shade(RED, .8), 'wood')
        q(f, x0 + .08, x1 - .08, z0 + .02, z1 - .08, -d + .02, RED, 'wood')
        q(f, x0 + .3, x1 - .3, z0 + 1.15, z0 + 1.85, -d + .028, GLASS, 'glass')
        q(f, x0 + .14, x1 - .14, z0 + .12, z0 + .34, -d + .026, '#8f9294', 'metal')           # kick plate
        bx(f, x1 - .24, x1 - .12, -d + .02, -d + .09, z0 + .98, z0 + 1.06, '#b9bcbd', 'metal')  # lever
        bx(f, x0 + .2, x0 + .55, -d + .02, -d + .1, z1 - .2, z1 - .13, '#55585a', 'metal')      # closer
        bx(f, x0 - .05, x1 + .05, -d, .12, z0 - .05, z0 + .015, CONC, 'concrete', 'b')          # threshold
    else:
        d = .14
        reveal(f, x0, x1, z0, z1, d, FRAME, 'metal')
        n = max(1, round((x1 - x0) / 1.0)) if kind == 'glass' else 1
        for i in range(n):
            a = x0 + (x1 - x0) * i / n
            pane(f, a, a + (x1 - x0) / n, z0, z1, d - .07, 0)
        bx(f, x0 - .05, x1 + .05, 0, .07, z0 - .07, z0, TRIM, 'metal', 'b')
        bx(f, x0 - .04, x1 + .04, 0, .045, z1, z1 + .05, TRIM, 'metal', 'b')


def roofs(m, P, M, lod):
    """Roof planes of one mass with standing seams; flat tops get membrane and a metal edge."""
    cap, slot = P.get('cap', TRIM), P.get('capslot', 'metal')
    along_u = M.get('axis') == 'u'
    (c0, c1) = M['v'] if along_u else M['u']

    def pt(t, c, z):
        return (t, c, z) if along_u else (c, t, z)

    def quad(a, b, c, d, slot, color, up=True):
        pts = [a, b, c, d]
        n = (pts[1][0] - pts[0][0]) * (pts[2][1] - pts[0][1]) - (pts[1][1] - pts[0][1]) * (pts[2][0] - pts[0][0])
        m.poly(pts if (n > 0) == up else pts[::-1], slot, color)

    prof = M['prof']
    for i, ((t0, z0), (t1, z1)) in enumerate(zip(prof, prof[1:])):
        flat = abs(z1 - z0) < .05
        o = 0 if flat else .14                                                    # small overhang past the end walls
        over = []
        for c, k in ((c0, -1), (c1, 1)):                                          # none where the roof goes on in a neighbour
            tm = (t0 + t1) / 2
            x = pt(tm, c + k * .05, 0)
            over.append(0 if cover(P, M, x[0], x[1]) >= (z0 + z1) / 2 - .05 else o)
        e0 = o if i == 0 else 0
        e1 = o if i == len(prof) - 2 else 0
        s = (z1 - z0) / (t1 - t0)
        a, za, b, zb = t0 - e0, z0 - s * e0 + .02, t1 + e1, z1 + s * e1 + .02
        quad(pt(a, c0 - over[0], za), pt(a, c1 + over[1], za), pt(b, c1 + over[1], zb), pt(b, c0 - over[0], zb), 'roof_membrane' if flat else 'roof_seam',
             MEMB if flat else ROOF)
        if lod:
            continue
        if not flat:
            for c, k, ov in ((c0 - over[0], -1, over[0]), (c1 + over[1], 1, over[1])):   # rake boards and their undersides
                if not ov:
                    continue
                m.poly([pt(a, c, za - .2), pt(b, c, zb - .2), pt(b, c, zb + .05), pt(a, c, za + .05)][::(1 if (k < 0) != along_u else -1)],
                       slot, cap)
                quad(pt(a, c, za - .2), pt(a, c - k * .14, za - .2), pt(b, c - k * .14, zb - .2), pt(b, c, zb - .2), slot, cap, False)
            n = max(2, int((c1 - c0) / .5))
            for j in range(1, n):
                c = c0 + (c1 - c0) * j / n
                ta, tb = a + .04, b - .04
                zl = lambda t: za + (zb - za) * (t - a) / (b - a)
                seg = [(ta + (tb - ta) * k / 12, c) for k in range(13)]
                open_ = [zl(t) >= cover(P, M, *((t, c) if along_u else (c, t))) - .03 for t, _ in seg]
                k = 0
                while k < 12:
                    if not (open_[k] and open_[k + 1]):
                        k += 1
                        continue
                    k2 = k
                    while k2 < 12 and open_[k2 + 1]:
                        k2 += 1
                    p, r = seg[k][0], seg[k2][0]
                    quad(pt(p, c - .022, zl(p) + .05), pt(p, c + .022, zl(p) + .05), pt(r, c + .022, zl(r) + .05),
                         pt(r, c - .022, zl(r) + .05), 'roof_seam', SEAM)
                    for k_ in (-1, 1):
                        m.poly([pt(p, c + k_ * .022, zl(p)), pt(r, c + k_ * .022, zl(r)), pt(r, c + k_ * .022, zl(r) + .05),
                                pt(p, c + k_ * .022, zl(p) + .05)][::(1 if (k_ < 0) != along_u else -1)], 'roof_seam', SEAM)
                    k = k2
        for k in (i, i + 1):                                                      # ridge caps and eave gutters
            t, z = prof[k]
            ridge = 0 < k < len(prof) - 1 and z > prof[k - 1][1] + .1 and z > prof[k + 1][1] + .1
            eave = not flat and (k == 0 or k == len(prof) - 1)
            if ridge and k == i + 1:
                lo, hi = (t - .16, c0 - over[0]), (t + .16, c1 + over[1])
                if along_u:
                    m.box(lo[0], hi[0], lo[1], hi[1], z - .06, z + .1, slot, cap, 'd')
                else:
                    m.box(lo[1], hi[1], lo[0], hi[0], z - .06, z + .1, slot, cap, 'd')
            if eave:
                t_ = t + (-.14 if k == 0 else .14)
                zz = z - s * .14 * (1 if k == 0 else -1)
                if along_u:
                    m.box(t_ - .07, t_ + .07, c0 - over[0], c1 + over[1], zz - .16, zz - .02, slot, cap)
                else:
                    m.box(c0 - over[0], c1 + over[1], t_ - .07, t_ + .07, zz - .16, zz - .02, slot, cap)


def rail(m, a, b, za, zb, step=.2, color=STEEL):
    """Steel railing from a to b (plan points) standing on za .. zb."""
    L = math.dist(a, b)
    if L < .3:
        return
    m.tube((*a, za + 1.02), (*b, zb + 1.02), .032, n=4, slot='metal', color=color, caps=False)
    m.tube((*a, za + .12), (*b, zb + .12), .018, n=3, slot='metal', color=color, caps=False)
    n = int(L / step)
    ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    for i in range(n + 1):
        t = i / max(n, 1)
        x, y, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, za + (zb - za) * t
        w = .035 if i % 9 == 0 or i == n else .011
        h = [(x - ux * w, y - uy * w), (x + ux * w, y + uy * w)]
        for p, r in (h, h[::-1]):
            m.poly([(*p, z), (*r, z), (*r, z + 1.02), (*p, z + 1.02)], 'metal', color)


def walk(m, P, W, lod, done):
    u0, u1, v0, v1, z, sides = W
    m.box(u0, u1, v0, v1, z - .1, z, 'metal', TREAD)
    if lod:
        for s, (a, b) in dict(S=((u0, v0), (u1, v0)), E=((u1, v0), (u1, v1)), N=((u1, v1), (u0, v1)), W=((u0, v1), (u0, v0))).items():
            if s in sides:
                m.poly([(*a, z + .75), (*b, z + .75), (*b, z + 1.05), (*a, z + 1.05)], 'metal', STEEL)
        return
    for x0, x1, y0, y1 in ((u0, u1, v0, v0 + .08), (u0, u1, v1 - .08, v1), (u0, u0 + .08, v0 + .08, v1 - .08), (u1 - .08, u1, v0 + .08, v1 - .08)):
        m.box(x0, x1, y0, y1, z - .26, z - .1, 'metal', STEEL)
    for s, (a, b) in dict(S=((u0, v0 + .05), (u1, v0 + .05)), E=((u1 - .05, v0), (u1 - .05, v1)), N=((u1, v1 - .05), (u0, v1 - .05)),
                          W=((u0 + .05, v1), (u0 + .05, v0))).items():
        if s not in sides:
            continue
        rail(m, a, b, z, z)
        if 'x' in sides:                                                            # hung under the gallery above
            continue
        L = math.dist(a, b)
        n = max(1, round(L / 3.2))
        for i in range(n + 1):                                                      # posts down to the ground
            x, y = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n
            g = max(cover(P, None, x, y), ground(P, x, y))
            if z - g > .5 and all(math.dist((x, y), d) > .35 for d in done):
                done.append((x, y))
                m.box(x - .06, x + .06, y - .06, y + .06, g - .1, z - .1, 'metal', STEEL, 'du')
                m.box(x - .14, x + .14, y - .14, y + .14, g - .1, g + .08, 'concrete', CONC, 'd')


def flight(m, a, b, za, zb, width, lod):
    """Open steel flight from plan point a (height za) to b (height zb)."""
    L = math.dist(a, b)
    ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    nx, ny = -uy * width / 2, ux * width / 2
    at = lambda s, k, z: (a[0] + ux * s + nx * k, a[1] + uy * s + ny * k, z)
    if lod:
        p = [at(0, -1, za), at(L, -1, zb), at(L, 1, zb), at(0, 1, za)]
        m.poly(p, 'metal', TREAD)
        m.poly(p[::-1], 'metal', TREAD)
        return
    n = max(2, round(abs(za - zb) / .2))
    for i in range(n):
        s, z = L * (i + .5) / n, za + (zb - za) * (i + 1) / n
        p = [at(s - .13, -1, z), at(s + .13, -1, z), at(s + .13, 1, z), at(s - .13, 1, z)]
        m.poly(p, 'metal', TREAD)
        m.poly(p[::-1], 'metal', TREAD)
        m.poly([at(s - .13, -1, z - .05), at(s - .13, 1, z - .05), at(s - .13, 1, z), at(s - .13, -1, z)], 'metal', TREAD)
        m.poly([at(s - .13, 1, z - .05), at(s - .13, -1, z - .05), at(s - .13, -1, z), at(s - .13, 1, z)], 'metal', TREAD)
    for k in (-1, 1):
        for d in (0, 1):
            p = [at(0, k, za - .24), at(L, k, zb - .24), at(L, k, zb + .02), at(0, k, za + .02)]
            m.poly(p if d else p[::-1], 'metal', STEEL)
        rail(m, at(0, k, 0)[:2], at(L, k, 0)[:2], za, zb, .34)


def roof_vent(m, P, M, u, v, lod):
    """The square hooded vents and skylights on the metal roofs."""
    if lod:
        return
    z = height(M, u, v)
    m.box(u - .34, u + .34, v - .3, v + .3, z - .4, z + .42, P.get('capslot', 'metal'), P.get('cap', TRIM), 'd')
    m.box(u - .44, u + .44, v - .4, v + .4, z + .42, z + .52, P.get('capslot', 'metal'), P.get('cap', SEAM), 'd')
    for i in range(3):
        for y, d in ((v - .305, -1), (v + .305, 1)):
            p = [(u - .26, y, z + .08 + i * .1), (u + .26, y, z + .08 + i * .1), (u + .26, y, z + .13 + i * .1), (u - .26, y, z + .13 + i * .1)]
            m.poly(p if d < 0 else p[::-1], 'metal', '#565b5e')


def lamp(f, x, z):
    bx(f, x - .09, x + .09, 0, .06, z - .14, z + .14, '#3a3d3f', 'metal')
    bx(f, x - .13, x + .13, .06, .22, z + .06, z + .14, '#3a3d3f', 'metal', '')
    bx(f, x - .07, x + .07, .07, .17, z - .1, z + .06, '#f0e6c4', 'lit_glass', '')


def block(m, b, lod, P, pieces):
    mass = {M['n']: M for M in P['masses']}
    seed = P.get('seed', 0)
    for M in P['masses']:
        for side in 'SENW':
            w = Wall(P, M, side)
            if not w.segs:
                continue
            holes = []
            for o in P['open'].get(M['n'], []):
                if o[0] != side:
                    continue
                kind, x = o[1], w.x(o[2])
                if kind == 'door':
                    h = (x - .52, x + .52, o[3] + .03, o[3] + 2.18, kind)
                else:
                    h = (x - o[3] / 2, x + o[3] / 2, o[4], o[5], kind)
                if not w.fits(*h[:4]):
                    print('dropped opening', M['n'], o) if not lod else None
                    continue
                holes.append(h)

            def fn(f, L, w=w, holes=holes):
                draw_wall(f, w, [] if lod else holes, lod)
                for i, h in enumerate(holes):
                    opening(f, h, lod, seed + i)
                    g = w.g((h[0] + h[1]) / 2) if w.g and not lod else 0
                    if h[4] == 'door' and h[2] < .2 and g < h[2] - .2:
                        n = math.ceil((h[2] - g) / .18)
                        for k in range(n):
                            z = h[2] - (h[2] - g) * k / n
                            bx(f, h[0] - .15, h[1] + .15, .3 * k, .3 * (k + 1), g - .25, z - .04, CONC, 'concrete', 'bd')
                if not lod:
                    texture_wall(f, w, holes, *P.get('texture', ()))
                    for a, b_, top, low in w.segs:                                     # metal edge of flat roofs, plinth
                        zt = top[0]
                        if abs(top[0] - top[1]) < .02 and any(abs(z1 - zt) < .02 and abs(z2 - zt) < .02 for (_, z1), (_, z2) in zip(M['prof'], M['prof'][1:])) \
                                and zt > max(low) + .3:
                            bx(f, a, b_, 0, .08, zt - .22, zt + .07, P.get('cap', TRIM), P.get('capslot', 'metal'), 'blr')
                        if w.g:
                            if low[0] <= w.g(a) - .3 and low[1] <= w.g(b_) - .3:
                                for s0, s1 in gaps(a, b_, [(h[0] - .05, h[1] + .05) for h in holes if h[2] < w.g((h[0] + h[1]) / 2) + .2]):
                                    z0, z1 = w.g(s0) + .12, w.g(s1) + .12
                                    f.poly([(s0, -.05, low[0]), (s1, -.05, low[1]), (s1, -.05, z1), (s0, -.05, z0)], 'concrete', CONC)
                                    f.poly([(s0, -.05, z0), (s1, -.05, z1), (s1, 0, z1), (s0, 0, z0)], 'concrete', CONC)
                        elif min(low) <= FOOT + .01:
                            for s0, s1 in gaps(a, b_, [(h[0] - .05, h[1] + .05) for h in holes if h[2] < .2]):
                                bx(f, s0, s1, 0, .05, FOOT, .12, CONC, 'concrete', 'bd')
            face(m, w.p0, w.p1, fn)
        roofs(m, P, M, lod)
    done = []
    for W_ in P['walks']:
        walk(m, P, W_, lod, done)
    for s in P['stairs']:
        flight(m, s[0], s[1], s[2], s[3], s[4], lod)
    for name, u, v in P.get('vents', []):
        roof_vent(m, P, mass[name], u, v, lod)
    if lod:
        return
    for u0, v0, u1, v1, z in P.get('rails', []):                                        # rails along roof terraces
        rail(m, (u0, v0), (u1, v1), z, z, .24)
    for side, u, v, z in P.get('lamps', []):
        p = dict(S=((u - 1, v), (u + 1, v)), N=((u + 1, v), (u - 1, v)), E=((u, v - 1), (u, v + 1)), W=((u, v + 1), (u, v - 1)))[side]
        face(m, p[0], p[1], lambda f, L: lamp(f, 1.0, z))
    for side, u, v, z, zt in P.get('pipes', []):                                        # downspouts
        x, y = dict(S=(u, v - .09), N=(u, v + .09), E=(u + .09, v), W=(u - .09, v))[side]
        m.tube((x, y, z), (x, y, zt), .055, n=5, slot='metal', color=TRIM, caps=False)
        dx, dy = dict(S=(0, -.25), N=(0, .25), E=(.25, 0), W=(-.25, 0))[side]
        m.tube((x, y, z + .02), (x + dx, y + dy, z - .08), .055, n=5, slot='metal', color=TRIM)
    for kind, u0, u1, v0, v1, z0, z1 in P.get('things', []):
        if kind == 'step':
            m.box(u0, u1, v0, v1, z0, z1, 'concrete', CONC, 'd')
        elif kind == 'bench':
            for k in range(3):
                y = v0 + (v1 - v0) * (k + .5) / 3
                m.box(u0, u1, y - .07, y + .07, z1 - .05, z1, 'wood', '#7a5b3e')
            for x in (u0 + .15, u1 - .15):
                m.box(x - .04, x + .04, v0 + .05, v1 - .05, z0, z1 - .05, 'metal', FRAME, 'd')
        elif kind == 'plate':
            m.box(u0, u1, v0, v1, z0, z1, 'paint', '#dfe0da', 'b')
        elif kind == 'platen':                                                          # the same, on a wall that faces +v
            m.box(u0, u1, v0, v1, z0, z1, 'paint', '#dfe0da', 'f')
        elif kind == 'boardn':
            m.box(u0, u1, v0, v1, z0, z1, 'wood', '#9a7a4e', 'f')
            for i in range(7):
                a = u0 + .08 + (u1 - u0 - .3) * (i / 7)
                c = z0 + .1 + (i * 37 % 5) / 5 * (z1 - z0 - .5)
                y = v1 + .006 + (i % 3) * .004
                m.poly([(a + .2, y, c), (a, y, c), (a, y, c + .28), (a + .2, y, c + .28)], 'paint',
                       ['#dedbd0', '#c9b552', '#9cb3c4'][i % 3])
        elif kind == 'meter':
            m.box(u0, u1, v0, v1, z0, z1, 'metal', '#8b8f90')
            xm = (u0 + u1) / 2
            m.tube((xm, (v0 + v1) / 2, foot(P, xm, (v0 + v1) / 2) + (.3 if P.get('ground') else .5)), (xm, (v0 + v1) / 2, z0), .035, n=5, slot='metal', color='#8b8f90', caps=False)
        elif kind == 'board':                                                           # notice board with papers
            m.box(u0, u1, v0, v1, z0, z1, 'wood', '#9a7a4e')
            for i in range(7):
                a = u0 + .08 + (u1 - u0 - .3) * (i / 7)
                c = z0 + .1 + (i * 37 % 5) / 5 * (z1 - z0 - .5)
                m.poly([(a, v0 - .006, c), (a + .2, v0 - .006, c), (a + .2, v0 - .006, c + .28), (a, v0 - .006, c + .28)], 'paint',
                       ['#dedbd0', '#c9b552', '#9cb3c4'][i % 3])

def mod(P):
    """-> build(b, lod, m, pieces) for one block."""
    def draw(m, b, lod, pieces):
        Q = P
        if P.get('walls'):
            ring = uv(b['ring'], P['angle'])
            table = []
            for i, row in P['walls'].items():
                a, c = ring[i], ring[(i + 1) % len(ring)]
                for k, z in enumerate(row):
                    t = k / max(len(row) - 1, 1)
                    table.append((a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t, z))
            Q = dict(P, ground=table)
            Q['stairs'] = [s if s[3] else (s[0], s[1], s[2], ground(Q, *s[1]), s[4]) for s in P['stairs']]
        block(m, b, lod, Q, pieces)
    draw.angle = P['angle']
    return turned(draw)
