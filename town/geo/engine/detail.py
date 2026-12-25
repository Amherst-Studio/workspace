"""Small real parts drawn into the near shell of ordinary houses (HOUSES.md): garage doors, gutters, vents, chimneys,
cellar windows, shutters. The far shell gets their colours and a plain box for a chimney, never more triangles than before.
`F` is any wall frame with pt(u, z, o) -> (x, y, z): u metres along the wall, z up, o proud of it (walls.Wall,
raised_ranch.Front)."""
import math
import numpy as np
from period import shade

GLASS = '#26313a'


def quad(m, F, u0, u1, z0, z1, o, slot, col):
    if u1 - u0 > .005 and z1 - z0 > .005:
        m.poly([F.pt(u0, z0, o), F.pt(u1, z0, o), F.pt(u1, z1, o), F.pt(u0, z1, o)], slot, col)


def bar(m, F, u0, u1, z0, z1, o0, o1, slot, col, sides='lrtb'):
    """A board standing from o0 to o1 off the wall; sides: which of left, right, top, bottom are seen."""
    P = F.pt
    quad(m, F, u0, u1, z0, z1, o1, slot, col)
    if 'l' in sides:
        m.poly([P(u0, z0, o0), P(u0, z0, o1), P(u0, z1, o1), P(u0, z1, o0)], slot, col)
    if 'r' in sides:
        m.poly([P(u1, z0, o1), P(u1, z0, o0), P(u1, z1, o0), P(u1, z1, o1)], slot, col)
    if 't' in sides:
        m.poly([P(u0, z1, o1), P(u1, z1, o1), P(u1, z1, o0), P(u0, z1, o0)], slot, col)
    if 'b' in sides:
        m.poly([P(u0, z0, o0), P(u1, z0, o0), P(u1, z0, o1), P(u0, z0, o1)], slot, col)


def garage_door(m, F, a, b, z0, z1, o, look, casing=True):
    """What stands on the flat door a..b, z0..z1 that lies `o` proud of the wall: the casing with some depth, the
    joints of the four sections, their panels, and a row of lites in the top section of some."""
    col, kind = look['color'], look['kind']
    dark, soft = shade(col, .62), shade(col, .9)
    H, two = z1 - z0, b - a > 3.4
    if casing:
        bar(m, F, a - .1, a, z0, z1 + .11, 0, .055, 'paint', 'trim', 'lr')
        bar(m, F, b, b + .1, z0, z1 + .11, 0, .055, 'paint', 'trim', 'lr')
        bar(m, F, a, b, z1, z1 + .11, 0, .055, 'paint', 'trim', 'b')
    n = 8 if two else 4
    rows = [z0 + H * j / 4 for j in range(5)]
    lites = look['lites']
    if kind in ('raised', 'flush'):
        for z in rows[1:4]:
            quad(m, F, a + .01, b - .01, z - .008, z + .008, o + .006, 'paint', dark)
    if kind == 'raised':
        k = n // 2                                           # long panels: two to a single door, four to a double one
        for j in range(3 if lites else 4):
            for i in range(k):
                u0, u1 = a + (b - a) * i / k + .09, a + (b - a) * (i + 1) / k - .09
                quad(m, F, u0, u1, rows[j] + .09, rows[j + 1] - .09, o + .006, 'paint', soft)
    if kind in ('boards', 'carriage'):
        k = n + 2 if kind == 'boards' else n // 2
        for i in range(1, k):
            u = a + (b - a) * i / k
            quad(m, F, u - .007, u + .007, z0 + .02, z1 - .02, o + .006, 'paint', dark)
        if kind == 'carriage':
            for z in (rows[3] - .05, z0 + .08):
                quad(m, F, a + .01, b - .01, z - .045, z + .045, o + .012, 'paint', soft)
    if lites:
        for i in range(n):
            u0, u1 = a + (b - a) * i / n + .07, a + (b - a) * (i + 1) / n - .07
            quad(m, F, u0, u1, rows[3] + .13, z1 - .1, o + .012, 'glass', GLASS)


def block(m, c, ax, hx, hy, z0, z1, slot, col, top=True, bottom=False):
    """An upright box round c, its long side along the unit vector ax."""
    ay = (-ax[1], ax[0])
    q = [(c[0] + ax[0] * i * hx + ay[0] * j * hy, c[1] + ax[1] * i * hx + ay[1] * j * hy)
         for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for p, r in zip(q, q[1:] + q[:1]):
        m.poly([(*p, z0), (*r, z0), (*r, z1), (*p, z1)], slot, col)
    if top:
        m.poly([(*p, z1) for p in q], slot, col)
    if bottom:
        m.poly([(*p, z0) for p in q[::-1]], slot, col)


# ---- roof edges and roof furniture

def gutters(m, roofs, col='trim'):
    """A trough along every eave the roof really has: not on rakes, not on the high side of a shed."""
    done = []
    for R in roofs:
        for q in R.get('boards') or []:
            if q['sloped'] or q.get('met') or len(q['high']) < 2:
                continue
            a, b, n = np.array(q['high'][0]), np.array(q['high'][-1]), np.array(q['n'])
            d = (b - a)[:2]
            L = float(np.linalg.norm(d))
            if L < 1.4 or abs(a[2] - b[2]) > .02:
                continue
            mid = (a + b)[:2] / 2
            up = R['z_at'](*(mid - n * .5))
            if up is None or up < a[2] + .03:
                continue
            d = d / L
            if any(e @ n > .99 and abs((mid - o) @ n) < .5 and abs((mid - o) @ d) < (L + K) / 2 - .2 and abs(h - a[2]) < .3
                   for o, e, K, h in done):                  # two roof parts sharing one eave
                continue
            done.append((mid, n, L, a[2]))
            z = a[2] - .015
            P = lambda e, o, h: (*(e[:2] + n * o), z + h)
            a, b = np.array([*(a[:2] + d * .01), 0]), np.array([*(b[:2] - d * .01), 0])
            m.poly([P(a, .06, -.11), P(b, .06, -.11), P(b, .11, -.01), P(a, .11, -.01)], 'paint', col)     # face
            m.poly([P(a, .004, -.11), P(b, .004, -.11), P(b, .06, -.11), P(a, .06, -.11)][::-1], 'paint', col)
            m.poly([P(a, .11, -.01), P(b, .11, -.01), P(b, .004, -.03), P(a, .004, -.03)], 'paint', '#4a4a47')   # inside
            m.poly([P(a, .004, -.11), P(a, .06, -.11), P(a, .11, -.01), P(a, .004, -.01)], 'paint', col)
            m.poly([P(b, .06, -.11), P(b, .004, -.11), P(b, .004, -.01), P(b, .11, -.01)], 'paint', col)


def on_slope(roofs, k, p, clear):
    """Roof height at p if roof k is the top one there and nothing stands within 1.2 m."""
    z = roofs[k]['z_at'](*p)
    if z is None or any(math.hypot(p[0] - q[0], p[1] - q[1]) < 1.2 for q in clear):
        return None
    o = [r['z_at'](*p) for i, r in enumerate(roofs) if i != k]
    return z if all(v is None or v < z - .02 for v in o) else None


def roof_vents(m, look, ring, ax, back, roofs, clear):
    """Plumbing vents, and box vents near the ridge of later houses, on the slope away from the street."""
    r = look.rng('vents')
    P = np.array(ring)
    u, v = P @ ax, P @ back
    pipes = r.choice([1, 1, 2]) if look.year < 1970 else r.choice([1, 2, 2])
    col = '#5a5b5b' if look.year < 1975 else '#d2d2cc'
    spots = [(r.uniform(.18, .82), r.uniform(.62, .8), .045, .34, col) for _ in range(pipes)]
    if look.year > 1960 and r.random() < .4:
        n = 2 if u.max() - u.min() < 13 else 3
        spots += [((i + .7) / (n + .4), .57, .17, .13, '#4d4b48') for i in range(n)]
    for t, across, half, h, col in spots:
        p = ax * (u.min() + (u.max() - u.min()) * t) + back * (v.min() + (v.max() - v.min()) * across)
        z = on_slope(roofs, 0, p, clear)
        if z is not None:
            block(m, p, ax, half, half, z - .12, z + h, 'metal' if half > .1 else 'paint', col)
            clear.append(p)


def gable_vent(m, F, uc, z0, room, wide, kind):
    """A louvre high in a gable that has no window: a triangle under a low ridge or an upright rectangle.
    room: height free above z0 at uc; the slope of the roof is taken from wide, the half width at z0."""
    if kind == 'triangle':
        h = min(.42, room * .5)
        w = h * wide / room
        zb = z0 + room - h - .16
        for g, o, c in ((.07, .012, 'trim'), (0., .02, '#5d5c57')):
            k = g * 1.6
            m.poly([F.pt(uc - w - k * 1.6, zb - g, o), F.pt(uc + w + k * 1.6, zb - g, o), F.pt(uc, zb + h + g, o)], 'paint', c)
        return
    w, h = .2, min(.62, room - .45)
    zb = z0 + room - h - w * room / wide - .18
    quad(m, F, uc - w - .06, uc + w + .06, zb - .06, zb + h + .06, .012, 'paint', 'trim')
    quad(m, F, uc - w, uc + w, zb, zb + h, .02, 'paint', '#5d5c57')
    for i in range(3):
        z = zb + h * (i + .55) / 3
        quad(m, F, uc - w, uc + w, z, z + .05, .028, 'paint', 'trim')


# ---- chimneys

def chimney(m, c, ax, z, top, look, lod):
    """A stack through the roof: z the roof at its middle, top its height. look: period.chimney(..)"""
    hx, hy, slot, col = look['half'][0], look['half'][1], look['slot'], look['color']
    z0 = z - max(hx, hy) * 1.3 - .15
    if lod:
        block(m, c, ax, hx + .02, hy + .02, z0, top, slot, col, top=False)     # nobody looks down on a far one
        return
    if look['cap'] == 'corbel':
        block(m, c, ax, hx, hy, z0, top - .3, slot, col, top=False)
        block(m, c, ax, hx + .035, hy + .035, top - .3, top - .19, slot, col, bottom=True)
        block(m, c, ax, hx + .07, hy + .07, top - .19, top - .05, slot, col, bottom=True)
        block(m, c, ax, hx + .02, hy + .02, top - .05, top, 'concrete', '#8f8a80')
    elif look['cap'] == 'slab':
        block(m, c, ax, hx, hy, z0, top - .08, slot, col, top=False)
        block(m, c, ax, hx + .05, hy + .05, top - .08, top, 'concrete', '#a9a59b', bottom=True)
    else:                                                    # a boxed-in metal flue
        block(m, c, ax, hx, hy, z0, top, slot, col, top=False)
        block(m, c, ax, hx + .03, hy + .03, top, top + .05, 'metal', '#55565a', bottom=True)
    for i in range(look['flues']):
        q = c + np.array(ax) * (i - (look['flues'] - 1) / 2) * hx * .95
        if look['cap'] == 'chase':
            block(m, q, ax, .09, .09, top + .05, top + .34, 'metal', '#77797c')
        else:
            block(m, q, ax, .12, .12, top - .005, top + .2, 'paint', '#a87c66', top=False)
            block(m, q, ax, .115, .115, top + .1, top + .13, 'paint', '#2a2725')


def outside_chimney(m, F, uc, low, shoulder, top, look, lod):
    """A chimney up the outside of an end wall: broad at the hearth, shouldered in above it."""
    w, d, slot, col = look['half'][0], 2 * look['half'][1], look['slot'], look['color']
    wide = w + (.32 if look['cap'] != 'chase' else 0)
    c, ax = np.array(F.pt(uc, 0, d / 2 - .02)[:2]), np.array(F.d)
    if lod:
        block(m, c, ax, w + .06, d / 2 + .02, low, top, slot, col, top=False)
        return
    P = F.pt
    o = d - .02
    if wide > w:
        bar(m, F, uc - wide, uc + wide, low, shoulder, 0, o, slot, col, 'lr')
        z1 = shoulder + .45
        m.poly([P(uc - wide, shoulder, o), P(uc + wide, shoulder, o), P(uc + w, z1, o), P(uc - w, z1, o)], slot, col)
        m.poly([P(uc - wide, shoulder, 0), P(uc - wide, shoulder, o), P(uc - w, z1, o), P(uc - w, z1, 0)], slot, col)
        m.poly([P(uc + wide, shoulder, o), P(uc + wide, shoulder, 0), P(uc + w, z1, 0), P(uc + w, z1, o)], slot, col)
    else:
        z1 = low
    chimney(m, c, ax, z1 + max(look['half']) * 1.3 + .15, top, dict(look, half=(w, d / 2)), 0)


# ---- walls

def cellar_windows(m, F, base, openings, clear, look):
    """Low windows in the foundation, under the windows of the floor above, where enough of it stands out of the ground."""
    if look['gap'] is None:
        return 0
    n = 0
    spots = [(o['u0'] + o['u1']) / 2 for o in openings if o['kind'] == 'window' and o['floor'] == 0]
    for u in spots[::look['gap']]:
        g = F.ground(u - .5, u + .5)
        h = min(.4, base - .07 - (g + .06))
        if h < .2 or not .6 < u < F.L - .6 or not clear(F.pt(u, 0, .3)[:2]):
            continue
        z1 = base - .07
        quad(m, F, u - .46, u + .46, z1 - h - .035, z1 + .035, .012, 'paint', look['frame'])
        quad(m, F, u - .4, u + .4, z1 - h, z1, .02, 'glass', GLASS)
        n += 1
    return n


def shutters(m, first, col, louvred, lod):
    """The flat shutters facade drew from face `first` on (wood, accent) get their colour and, near, a board's thickness
    and two sunk fields."""
    out = []
    todo = []
    for f in m.f[first:]:
        if f[1] == 'wood' and f[2] == 'accent':
            if lod:
                f = (f[0], 'paint', col, f[3])
            else:
                todo.append([np.array(m.v[i]) for i in f[0]])
                continue
        out.append(f)
    m.f[first:] = out
    dark = shade(col, .8)
    for a, b, c, d in todo:                                  # bottom left, bottom right, top right, top left
        e = (b - a) / np.linalg.norm(b - a)
        n = np.array([e[1], -e[0], 0])
        up = np.array([0, 0, 1.])
        P = lambda u, z, o: tuple(a + e * u + up * z + n * o)
        W, H, t = float(np.linalg.norm(b - a)), float(d[2] - a[2]), .03
        m.poly([P(0, 0, t), P(W, 0, t), P(W, H, t), P(0, H, t)], 'paint', col)
        m.poly([P(0, 0, -.01), P(0, 0, t), P(0, H, t), P(0, H, -.01)], 'paint', col)
        m.poly([P(W, 0, t), P(W, 0, -.01), P(W, H, -.01), P(W, H, t)], 'paint', col)
        for z0, z1 in ((.07, H * .46), (H * .46 + .07, H - .07)):
            m.poly([P(.055, z0, t + .005), P(W - .055, z0, t + .005), P(W - .055, z1, t + .005), P(.055, z1, t + .005)],
                   'paint', dark)


# ---- entrances

def entrance(m, F, o, kind, top, roof_fin, deep=0.):
    """Round the door opening o (walls.py: casing included), under the height `top`. deep: how far the landing reaches
    out, for the posts of a portico, which stand on it."""
    u0, u1, z0 = o['u0'] + .03, o['u1'] - .03, o['z0']
    zc = o['z1'] - .02                                        # above the casing
    room = top - zc
    uc, half = (u0 + u1) / 2, (u1 - u0) / 2
    if room < .16:
        return
    if kind in ('frame', 'pediment'):
        w = .15
        for a in (u0 - w, u1):
            bar(m, F, a, a + w, z0, zc, 0, .06, 'paint', 'trim', 'lr')
            bar(m, F, a - .015, a + w + .015, zc - .09, zc, .0, .08, 'paint', 'trim', 'lrb')
        h = min(.3, room - .06)
        bar(m, F, u0 - w, u1 + w, zc, zc + h, 0, .075, 'paint', 'trim', 'lr')
        bar(m, F, u0 - w - .06, u1 + w + .06, zc + h, zc + h + .055, 0, .15, 'paint', 'trim')
        if kind == 'pediment':
            z, e = zc + h + .055, half + w + .06
            r = min(e * .5, top - z)
            if r > .15:
                gable(m, F, uc, e, z, r, .15, 'paint', 'trim', roof_fin)
        return
    if kind == 'shed':
        e, r, d = half + .22, min(.38, room - .02), .72
        P, z = F.pt, zc + .02
        top3 = [P(uc - e, z + .06, d), P(uc + e, z + .06, d), P(uc + e, z + r, 0), P(uc - e, z + r, 0)]
        m.poly(top3, *roof_fin)
        m.poly([P(uc - e, z, d), P(uc + e, z, d), P(uc + e, z + .06, d), P(uc - e, z + .06, d)], 'paint', 'trim')
        m.poly([P(uc - e, z, 0), P(uc + e, z, 0), P(uc + e, z, d), P(uc - e, z, d)], 'paint', 'trim')
        m.poly([P(uc - e, z, 0), P(uc - e, z, d), P(uc - e, z + .06, d), P(uc - e, z + r, 0)], 'paint', 'trim')
        m.poly([P(uc + e, z, d), P(uc + e, z, 0), P(uc + e, z + r, 0), P(uc + e, z + .06, d)], 'paint', 'trim')
        brackets(m, F, uc, e - .1, z, d * .7)
        return
    e, d = half + (.24 if kind == 'hood' else .34), .8 if kind == 'hood' else max(1.05, deep - .06)
    z = zc + .04
    r = min(e * .62, room - .24)
    if r < .2:
        return entrance(m, F, o, 'shed', top, roof_fin) if room > .3 else None
    bar(m, F, uc - e, uc + e, z, z + .16, 0, d, 'paint', 'trim')
    gable(m, F, uc, e, z + .16, r, d, 'paint', 'trim', roof_fin)
    if kind == 'hood':
        brackets(m, F, uc, e - .12, z, d * .7)
        return
    for u in (uc - e + .1, uc + e - .1):
        bar(m, F, u - .065, u + .065, z0, z, d - .2, d - .07, 'paint', 'trim', 'lr')
        a, b = F.pt(u + .065, 0, d - .2), F.pt(u - .065, 0, d - .2)
        m.poly([(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z), (a[0], a[1], z)], 'paint', 'trim')


def gable(m, F, uc, e, z, r, d, slot, col, roof_fin):
    """A small gable roof standing d out from the wall: face, two slopes with an overhang and their edges."""
    P, k = F.pt, .07
    m.poly([P(uc - e, z, d - .03), P(uc + e, z, d - .03), P(uc, z + r, d - .03)], slot, col)
    s = r / e
    for g in (-1, 1):
        a, b = (uc + g * (e + k), z - s * k + .05), (uc, z + r + .05)
        q = [P(a[0], a[1], d + k), P(b[0], b[1], d + k), P(b[0], b[1], 0), P(a[0], a[1], 0)]
        m.poly(q if g < 0 else q[::-1], *roof_fin)
        f = [P(a[0], a[1] - .09, d + k), P(b[0], b[1] - .09, d + k), P(b[0], b[1], d + k), P(a[0], a[1], d + k)]
        m.poly(f if g < 0 else f[::-1], slot, col)
        f = [P(a[0], a[1] - .09, 0), P(a[0], a[1] - .09, d + k), P(a[0], a[1], d + k), P(a[0], a[1], 0)]
        m.poly(f if g < 0 else f[::-1], slot, col)


def brackets(m, F, uc, e, z, d):
    for u in (uc - e, uc + e):
        P, w = F.pt, .035
        for a in (u - w, u + w):
            t = [P(a, z, 0), P(a, z, d), P(a, z - d * .85, 0)]
            m.poly(t if a > u else t[::-1], 'paint', 'trim')
        m.poly([P(u - w, z - d * .85, 0), P(u + w, z - d * .85, 0), P(u + w, z, d), P(u - w, z, d)], 'paint', 'trim')


def returns(m, F, eave, over, roof_fin, corner):
    """Cornice returns: the eave's boxed cornice carried a short way across the gable end, with a sliver of roof on it.
    corner: is the (left, right) end of the wall an outside corner?"""
    n, o = min(.75, F.L * .12), max(.14, over - .03)
    for i, ok in enumerate(corner):
        if not ok:
            continue
        a, b = (0, n) if i == 0 else (F.L - n, F.L)
        z = eave - .2
        bar(m, F, a, b, z, z + .17, 0, o, 'paint', 'trim', 'lrb')
        q = [F.pt(a, z + .17, o), F.pt(b, z + .17, o), F.pt(b, z + .3, 0), F.pt(a, z + .3, 0)]
        m.poly(q, *roof_fin)
        u = b if i == 0 else a
        t = [F.pt(u, z + .17, o), F.pt(u, z + .17, 0), F.pt(u, z + .3, 0)]
        m.poly(t if i == 0 else t[::-1], 'paint', 'trim')
