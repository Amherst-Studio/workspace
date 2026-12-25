"""Herter Hall (toa-10662), Bartlett Hall (toa-10688, named 'Tobin Hall' in the record) and Tobin Hall (toa-10649), UMass.

KNOWN (record, laser roof, or read on the web as text only)
  All footprint rings. Bartlett roof parts and heights and Tobin's flat main roof at 21.5 m (laser). Record top 29 m
  for Herter and Tobin.
  Herter: Brutalist, Coletti Brothers, 1968/69; "large concrete building with rows of square windows".
  Bartlett: 1959/60, Shepley Bulfinch; brick north wing for offices, mostly glass south classroom wing, blue and clear
  windows in the office wing, front door on the east side.
  Tobin: Coletti Brothers, 1972.
INFERRED (ring shape and laser)
  Herter's north block is a separate, lower mass (the neck in the ring); the 1 m squares on its corners are piers that
  run up past the roof; main roof 25 m with penthouses to 29 m. Tobin's 29 m is penthouse plant over a 21.5 m roof.
  Which Bartlett roof part is the brick wing and which the glass one.
INVENTED
  All window sizes, bay counts and storey heights, recessed ground floors and columns, Tobin's fins and hooded top floor,
  Herter's stair shafts and pier ribs, Bartlett's brick piers, window surrounds and stair window, street furniture,
  doors, canopies, colours, penthouse shapes and roof plant. No photograph was seen of any of the three."""
import math
import numpy as np
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient

NAME = 'herter_bartlett_tobin'
IDS = ['toa-10662', 'toa-10688', 'toa-10649']
BOT = -1.2

GLASS = '#27353e'; GLASS2 = '#31424c'; GLASSB = '#35627e'; FRAME = '#474a4b'; DARK = '#36393b'; ALU = '#8d9296'
ROOF = '#55534f'; DOOR = '#22303a'


class Wall:
    """One wall run a->b (outside on the right of travel). u along it, d INTO the building, z up."""
    def __init__(s, m, a, b):
        s.m = m; s.a = np.array(a, float); v = np.array(b, float) - s.a; s.L = float(np.linalg.norm(v)); s.t = v / s.L
        s.n = np.array([s.t[1], -s.t[0]]); s.yaw = math.atan2(s.n[0], -s.n[1])

    def P(s, u, d, z):
        p = s.a + s.t * u - s.n * d
        return (p[0], p[1], z)

    def face(s, pts, slot, col):
        s.m.poly([s.P(*p) for p in pts], slot, col)

    def q(s, u0, u1, z0, z1, slot, col, d=0.):
        if u1 - u0 > .01 and z1 - z0 > .01:
            s.face([(u0, d, z0), (u1, d, z0), (u1, d, z1), (u0, d, z1)], slot, col)

    def up(s, u0, u1, d0, d1, z, slot, col):
        s.face([(u0, d0, z), (u1, d0, z), (u1, d1, z), (u0, d1, z)], slot, col)

    def down(s, u0, u1, d0, d1, z, slot, col):
        s.face([(u0, d1, z), (u1, d1, z), (u1, d0, z), (u0, d0, z)], slot, col)

    def side(s, u, d0, d1, z0, z1, slot, col, facing):
        p = [(u, d1, z0), (u, d0, z0), (u, d0, z1), (u, d1, z1)]        # looks toward -u
        s.face(p if facing < 0 else p[::-1], slot, col)

    def box(s, u0, u1, d0, d1, z0, z1, slot, col, skip=''):
        """skip: f(front) l r u d. The back is always left out."""
        if 'f' not in skip: s.q(u0, u1, z0, z1, slot, col, d0)
        if 'l' not in skip: s.side(u0, d0, d1, z0, z1, slot, col, -1)
        if 'r' not in skip: s.side(u1, d0, d1, z0, z1, slot, col, 1)
        if 'u' not in skip: s.up(u0, u1, d0, d1, z1, slot, col)
        if 'd' not in skip: s.down(u0, u1, d0, d1, z0, slot, col)

    def splay(s, o, i, d0, d1, slot, col, shade=None):
        """Four sloping reveals from outer rect o=(u0,u1,z0,z1) at depth d0 to inner rect i at d1."""
        u0, u1, z0, z1 = o; U0, U1, Z0, Z1 = i
        s.face([(u0, d0, z0), (u1, d0, z0), (U1, d1, Z0), (U0, d1, Z0)], slot, col)
        s.face([(u0, d0, z1), (U0, d1, Z1), (U1, d1, Z1), (u1, d0, z1)], slot, shade or col)
        s.face([(U0, d1, Z1), (u0, d0, z1), (u0, d0, z0), (U0, d1, Z0)], slot, shade or col)
        s.face([(U1, d1, Z0), (u1, d0, z0), (u1, d0, z1), (U1, d1, Z1)], slot, col)

    def doors(s, uc, w, d, z0=0.0, h=2.7):
        """Glazed entrance, leaves about 1 m wide, standing just proud of the plane at depth d."""
        u0, u1 = uc - w / 2, uc + w / 2
        s.q(u0, u1, z0, z0 + h, 'glass', DOOR, d - .02)
        n = max(2, round(w / 1.0))
        for k in range(n + 1):
            u = u0 + k * w / n
            s.box(u - .05, u + .05, d - .09, d, z0, z0 + h, 'metal', ALU, 'ud')
        s.box(u0, u1, d - .08, d, z0 + 2.15, z0 + 2.27, 'metal', ALU, 'lr')
        s.box(u0, u1, d - .08, d, z0 + h, z0 + h + .1, 'metal', ALU, 'lr')
        for k in range(n):
            u = u0 + (k + .5) * w / n + (.28 if k % 2 == 0 else -.28)
            s.box(u - .025, u + .025, d - .12, d - .07, z0 + .9, z0 + 1.3, 'metal', '#c2c6c8')


# ------------------------------------------------------------------ plan helpers
def inside(p, poly):
    x, y = p; c = False
    for a, b in zip(poly, poly[1:] + poly[:1]):
        if (a[1] > y) != (b[1] > y) and x < a[0] + (y - a[1]) / (b[1] - a[1]) * (b[0] - a[0]):
            c = not c
    return c


def runs(k, parts):
    """Visible wall runs of parts[k]=(poly,height,..): yields (edge index, a, b, z0)."""
    poly, h = parts[k][0], parts[k][1]
    for e, (a, b) in enumerate(zip(poly, poly[1:] + poly[:1])):
        a = np.array(a, float); b = np.array(b, float); v = b - a; L = np.linalg.norm(v)
        if L < .15:
            continue
        t = v / L; n = np.array([t[1], -t[0]]); cuts = {0., L}
        for j, o in enumerate(parts):
            if j == k:
                continue
            for p in o[0]:
                r = np.array(p) - a; u = r @ t
                if abs(r @ n) < .25 and .3 < u < L - .3:
                    cuts.add(float(u))
        cuts = sorted(cuts); seg = []
        for u0, u1 in zip(cuts, cuts[1:]):
            mid = a + t * (u0 + u1) / 2 + n * .35
            low = max([o[1] for j, o in enumerate(parts) if j != k and inside(mid, o[0])], default=None)
            z0 = BOT if low is None else low
            if seg and abs(seg[-1][2] - z0) < .01:
                seg[-1][1] = u1
            else:
                seg.append([u0, u1, z0])
        for u0, u1, z0 in seg:
            if z0 < h - .05:
                yield e, a + t * u0, a + t * u1, z0


def inset(poly, d):
    out = []
    for i, v in enumerate(poly):
        a, v, b = np.array(poly[i - 1], float), np.array(v, float), np.array(poly[(i + 1) % len(poly)], float)
        t1 = (v - a) / np.linalg.norm(v - a); t2 = (b - v) / np.linalg.norm(b - v)
        n1 = np.array([t1[1], -t1[0]]); n2 = np.array([t2[1], -t2[0]])
        out.append(v - d * (n1 + n2) / max(.35, 1 + n1 @ n2))
    return out


def roof(m, poly, h, slot, col, lod, col_roof=ROOF):
    """Flat roof behind a parapet with coping."""
    if lod:
        m.poly([(x, y, h) for x, y in poly], 'roof_membrane', col_roof)
        return
    I = inset(poly, .3); zr = h - .7
    for i in range(len(poly)):
        j = (i + 1) % len(poly); a, b, ai, bi = poly[i], poly[j], I[i], I[j]
        m.poly([(a[0], a[1], h), (b[0], b[1], h), (bi[0], bi[1], h), (ai[0], ai[1], h)], slot, col)
        m.poly([(bi[0], bi[1], zr), (ai[0], ai[1], zr), (ai[0], ai[1], h), (bi[0], bi[1], h)], slot, col)
    m.poly([(p[0], p[1], zr) for p in I], 'roof_membrane', col_roof)


class Block:
    """A box on a roof in a rotated frame: centre, unit x axis, size, z range; optional vertical louvre ribs."""
    def __init__(s, m, c, ax, w, dp, z0, z1, slot, col, lod, ribs=0., cap=None, fin=None, slab=0.):
        t = np.array(ax, float); t /= np.linalg.norm(t); n = np.array([-t[1], t[0]]); c = np.array(c, float)
        P = [c - t * w / 2 - n * dp / 2, c + t * w / 2 - n * dp / 2, c + t * w / 2 + n * dp / 2, c - t * w / 2 + n * dp / 2]
        for a, b in zip(P, P[1:] + P[:1]):
            W = Wall(m, a, b)
            W.q(0, W.L, z0, z1, slot, col)
            if lod == 0 and ribs and W.L > 2:
                k = int((W.L - .8) / ribs)
                for i in range(k + 1):
                    u = (W.L - k * ribs) / 2 + i * ribs
                    if fin:                                # deep concrete blades with a dark slot between pairs
                        W.box(u - .16, u + .16, -.34, 0, z0 + .5, z1 - .02, slot, fin, 'd')
                        if i < k:
                            W.q(u + .45, u + ribs - .45, z0 + 1.0, z1 - .55, 'metal', DARK, -.012)
                    else:
                        W.box(u - .09, u + .09, -.16, 0, z0 + .5, z1 - .5, 'metal', DARK)
            if lod == 0 and cap:
                W.box(-.08, W.L + .08, -.16, 0, z1 - .35, z1 - .05, slot, cap, 'lr')
        if slab and lod == 0:                              # overhanging lid: a shadow line against the sky
            Q = inset(P, -slab)
            for a, b in zip(Q, Q[1:] + Q[:1]):
                W = Wall(m, a, b); W.q(0, W.L, z1, z1 + .4, slot, cap or col)
            m.poly([(q[0], q[1], z1) for q in Q[::-1]], slot, col)
            m.poly([(q[0], q[1], z1 + .4) for q in Q], 'roof_membrane', ROOF)
        else:
            m.poly([(p[0], p[1], z1) for p in P], 'roof_membrane', ROOF)


def plant(m, c, ax, w, dp, h, z, lod):
    """Rooftop air handler on two rails, seen from the hills."""
    Block(m, c, ax, w, dp, z - .1, z + h, 'metal_panel', '#92958f', lod, ribs=0.)
    if lod == 0:
        t = np.array(ax, float); t /= np.linalg.norm(t)
        for k in (-.25, .25):
            p = np.array(c, float) + t * w * k
            m.lathe([(min(.55, dp * .33), z + h), (min(.55, dp * .33), z + h + .28), (0, z + h + .28)], 8,
                    (p[0], p[1]), 'metal', DARK, False)


def furniture(w, u, side, lod):
    """Things a walker meets by a door: hand rails, a bench, a bike rack, bollards, a bin."""
    if lod:
        return
    m = w.m
    def T(a, b, r, col='#6f7477'):
        m.tube(w.P(*a), w.P(*b), r, n=5, slot='metal', color=col, caps=False)
    def B(uc, d, wd, dp, z0, z1, slot, col):
        p = w.P(uc, d, 0)
        Block(m, (p[0], p[1]), w.t, wd, dp, z0, z1, slot, col, 0)
    for du in (-1.95, 1.95):                                  # rails either side of the leaves
        T((u + du, -.7, .95), (u + du, -2.4, .95), .035)
        for d in (-.75, -2.35):
            T((u + du, d, 0), (u + du, d, .95), .03)
    x = u + side * 4.6                                        # bench
    B(x, -1.1, 1.9, .5, .4, .5, 'wood', '#7d6347')
    B(x, -.86, 1.9, .07, .62, .92, 'wood', '#75593f')
    for dx in (-.75, .75):
        B(x + dx, -1.1, .1, .42, -.1, .4, 'concrete', '#8d877c')
        B(x + dx, -.86, .06, .05, .4, .64, 'metal', DARK)
    B(u + side * 3.3, -1.0, .55, .55, -.1, .95, 'concrete', '#77736a')        # bin
    B(u + side * 3.3, -1.0, .66, .66, .95, 1.05, 'metal', DARK)
    for k in range(5):                                        # bike hoops on the other side
        x = u - side * (3.6 + k * .75)
        T((x, -.6, 0), (x, -.6, .85), .03); T((x, -1.7, 0), (x, -1.7, .85), .03)
        T((x, -.6, .85), (x, -1.7, .85), .03)
    for du in (-2.7, -.9, .9, 2.7):
        B(u + du, -3.4, .22, .22, -.1, .85, 'concrete', '#8d877c')


def louvre(w, u0, u1, z0, z1, d=0.):
    """Intake louvre standing proud of a wall whose face is at depth d."""
    w.q(u0, u1, z0, z1, 'metal', DARK, d - .02)
    for k in range(int((z1 - z0 - .1) / .28) + 1):
        z = z0 + .06 + k * .28
        w.box(u0, u1, d - .09, d - .02, z, z + .08, 'metal', ALU, 'lr')


# ------------------------------------------------------------------ Herter Hall
HC = ['#bdb19a', '#b4a892', '#ac9f89']; HDARK = '#8a8070'; HSHADE = '#978c77'
# heights from the 2015 laser scan (parapet top; the roof deck is 0.7 m lower)
HMAIN = 24.7; HNORTH = 8.7; HBAY = 8.6; HTOWER = 27.4; HLINK = 7.5
HTH = math.radians(17.35)


def _uv(u, v):
    return (u * math.cos(HTH) - v * math.sin(HTH), u * math.sin(HTH) + v * math.cos(HTH))


def herter_parts(R):
    """The record outline cut into the slab, the low west bays, the two west stair towers, the link and the north block."""
    main = Polygon(R[4:50]).buffer(0)
    def cut(u0, v0, u1, v1):
        return Polygon([_uv(u0, v0), _uv(u1, v0), _uv(u1, v1), _uv(u0, v1)])
    def rings(g):
        out = []
        g = g.buffer(-.03, join_style=2).buffer(.03, join_style=2)     # no zero-width spikes
        for q in getattr(g, 'geoms', [g]):
            if q.geom_type == 'Polygon' and q.area > 1.5:
                out.append([tuple(c) for c in list(orient(q.simplify(.05), 1.0).exterior.coords)[:-1]])
        return out
    bay_box = [cut(-20, a, -6.4, c) for a, c in ((7.45, 17), (-6.1, 2.85), (-32.9, -14.0), (-49.55, -40.7), (-64, -54.15))]
    tower_box = [cut(-14, 2.85, -5.6, 7.45), cut(-14, -54.15, -5.6, -49.55)]
    link_box = cut(-6, 16.0, -1.9, 23.5)
    rest = main
    out = []
    for boxes, h, kind in ((tower_box, HTOWER, 'tower'), (bay_box, HBAY, 'bay'), ([link_box], HLINK, 'link')):
        for bx in boxes:
            out += [(r, h, kind) for r in rings(rest.intersection(bx))]
            rest = rest.difference(bx)
    out += [(r, HMAIN, 'main') for r in rings(rest)]
    out.append((R[49:] + R[:5], HNORTH, 'north'))
    return out


def herter_wall(w, z0, h, e, main, lod, pieces, doors_at):
    L = w.L; tone = HC[e % 3]
    ground = z0 < 0; G = 4.6
    top = h - 1.4
    nf = max(0, int(round((top - G) / 3.8))); fh = (top - G) / nf if nf else 0
    if lod:
        if L < 3:
            w.q(0, L, z0, h, 'concrete', tone); return
        z = z0
        for f in range(nf):
            a, b = G + f * fh + 1.0, G + f * fh + 2.8
            if a <= z0:
                continue
            w.q(0, L, z, a, 'concrete', tone); w.q(.5, L - .5, a, b, 'glass', '#4d5356')
            w.q(0, .5, a, b, 'concrete', tone); w.q(L - .5, L, a, b, 'concrete', tone); z = b
        w.q(0, L, z, h, 'concrete', tone)
        nb = max(1, int(round((L - .9) / 2.9)))           # piers cut the bands back into separate windows
        for i in range(1, nb):
            u = .45 + i * (L - .9) / nb
            w.q(u - .35, u + .35, max(z0, G), top, 'concrete', tone, -.04)
        if L > 60:
            for k in (.14, .5, .83):
                p = w.P(L * k, .2, 0)
                Block(w.m, (p[0], p[1]), w.t, 3.4, 2.2, BOT, h + .3, 'concrete', HSHADE, 1)
        return
    if L < 2.6:                                   # pier faces and notches: plain, with form joints
        z = z0
        for f in range(nf + 1):
            a = G + f * fh
            if a > z + .1:
                w.q(0, L, z, a - .09, 'concrete', tone); w.q(0, L, a - .09, a, 'concrete', HDARK); z = a
        w.q(0, L, z, h, 'concrete', tone)
        return
    m = .45
    nb = max(1, int(round((L - 2 * m) / 2.9))); bw = (L - 2 * m) / nb
    shafts = [int(nb * .14), int(nb * .5), int(nb * .83)] if L > 60 else []
    for i in shafts:                              # blind stair shafts break the long face and the skyline
        uc = m + (i + .5) * bw; p = w.P(uc, .35, 0)
        p = w.P(uc, .2, 0)
        Block(w.m, (p[0], p[1]), w.t, bw + .5, 2.2, BOT, h + .3, 'concrete', HSHADE, 0, cap=HC[0], slab=.25)
        for f in range(nf):
            z = G + f * fh
            w.q(uc - .22, uc + .22, z + .7, z + 3.0, 'glass', GLASS, -.915)
            w.box(uc - .36, uc + .36, -1.08, -.9, z + 3.0, z + 3.14, 'concrete', HC[0])
            w.box(uc - bw / 2 - .25, uc + bw / 2 + .25, -.96, -.9, z - .08, z + .02, 'concrete', HDARK)
    if L > 12:                                    # pier ribs group the windows in threes
        for i in range(3, nb - 1, 3):
            if all(i not in (j, j + 1) for j in shafts):
                u = m + i * bw
                w.box(u - .17, u + .17, -.3, 0, G, h + .25, 'concrete', HC[0])
    # ---- ground floor: a shaded walk behind square columns
    if ground:
        if L > 7:
            dp = 1.5; a, b = 1.7, L - 1.7
            w.q(0, a, z0, G - .6, 'concrete', tone); w.q(b, L, z0, G - .6, 'concrete', tone)
            w.side(a, 0, dp, z0, G - .6, 'concrete', HSHADE, 1); w.side(b, 0, dp, z0, G - .6, 'concrete', HSHADE, -1)
            w.down(a, b, 0, dp, G - .6, 'concrete', HSHADE); w.up(a, b, 0, dp, .06, 'concrete', HSHADE)
            w.q(a, b, z0, .06, 'concrete', HC[2])
            w.q(a, b, .06, .9, 'concrete', HDARK, dp)
            w.q(a, b, .9, 3.3, 'glass', GLASS, dp)
            w.q(a, b, 3.3, G - .6, 'concrete', HSHADE, dp)
            k = max(1, int((b - a) / 1.45))
            for i in range(1, k):
                u = a + i * (b - a) / k
                if any(abs(u - x) < 2.05 for x in doors_at):
                    continue
                w.box(u - .04, u + .04, dp - .08, dp, .9, 3.3, 'metal', FRAME, 'ud')
            nc = max(0, int((b - a) / (2 * bw)))
            for i in range(1, nc + 1):
                u = a + i * (b - a) / (nc + 1)
                if all(abs(u - x) > 3 for x in doors_at):
                    w.box(u - .28, u + .28, .02, .58, z0, G - .6, 'concrete', HC[0], 'ud')
            for x in doors_at:
                w.q(x - 2.0, x + 2.0, .06, 3.3, 'concrete', HDARK, dp - .03)
                w.doors(x, 3.4, dp - .15, .06)
                w.box(x - 2.6, x + 2.6, -1.9, 0, 3.45, 3.8, 'concrete', HC[0])
                for dx in (-2.3, 2.3):
                    w.box(x + dx - .12, x + dx + .12, -1.75, -1.51, z0, 3.45, 'concrete', HC[2], 'ud')
                    pieces.append(('sconce', *w.P(x + dx, dp - .02, 2.3), w.yaw, 1, 1))
                w.box(x - 2.6, x + 2.6, -2.1, 0, BOT, .06, 'concrete', HC[2], 'd')
                furniture(w, x, 1 if x < L / 2 else -1, lod)
        else:
            w.q(0, L, z0, G - .6, 'concrete', tone)
            if L > 4.5 and w.n[0] < -.8:          # back of the building: service door and intake
                w.q(.5, 1.6, .06, 2.3, 'metal', '#565b5d', -.015)
                w.box(.35, 1.75, -.5, 0, 2.4, 2.52, 'concrete', HC[0])
                w.box(1.38, 1.46, -.07, -.015, 1.0, 1.2, 'metal', ALU)
                louvre(w, L - 2.4, L - .6, 1.0, 2.8)
                w.box(2.0, 2.14, -.16, -.02, BOT, G - .6, 'metal', FRAME, 'ud')
            elif L > 4.5:                         # one slot window in the short end walls
                w.q(L / 2 - .6, L / 2 + .6, 1.0, 3.2, 'glass', GLASS, -.012)
                w.box(L / 2 - .75, L / 2 + .75, -.14, 0, 3.2, 3.36, 'concrete', HC[0])
        w.box(0, L, -.14, 0, G - .6, G, 'concrete', HC[0], 'lr')
    elif z0 < G:
        w.q(0, L, z0, G, 'concrete', tone)
    # ---- upper floors: square windows in deep splayed frames
    for f in range(nf):
        a, b = G + f * fh, G + (f + 1) * fh
        if b <= z0 + .1:
            continue
        a2 = max(a, z0)
        o0, o1 = a + .75, b - .45
        ow = min(bw - .42, 2.3)
        if o0 < z0 + .1:
            w.q(0, L, a2, b, 'concrete', tone); continue
        w.q(0, L, a2, o0 - .12, 'concrete', HC[(e + f % 2) % 3])
        w.q(0, L, o1, b, 'concrete', tone)
        w.box(0, L, -.1, 0, o0 - .24, o0 - .12, 'concrete', HC[0], 'lr')      # projecting sill course
        u = 0.
        for i in range(nb):
            uc = m + (i + .5) * bw
            o = (uc - ow / 2, uc + ow / 2, o0, o1)
            gl = (uc - .74, uc + .74, o0 + .42, o1 - .24)
            if i in shafts:
                w.q(u, o[1], o0 - .12, o1, 'concrete', tone); u = o[1]; continue
            if (i * 5 + f * 3 + e) % 4 == 0:                       # rain streak off the sill
                w.q(uc - .5 + .2 * (i % 3), uc - .22 + .2 * (i % 3), max(a2, o0 - 1.05), o0 - .25, 'concrete', HSHADE, -.008)
            w.q(u, o[0], o0 - .12, o1, 'concrete', tone)
            w.q(o[0], o[1], o0 - .12, o0, 'concrete', HDARK)          # weathered strip below the sill
            w.splay(o, gl, 0, .5, 'concrete', HC[0], HSHADE)
            w.q(*gl, 'glass', GLASS if (i + f) % 3 else GLASS2, .5)
            w.q(uc - .035, uc + .035, gl[2], gl[3], 'metal', FRAME, .46)
            u = o[1]
        w.q(u, L, o0 - .12, o1, 'concrete', tone)
    # ---- parapet band with a shadow ledge
    za = max(top, z0)
    w.q(0, L, za, h, 'concrete', HC[(e + 1) % 3])
    w.box(0, L, -.2, 0, h - .55, h - .2, 'concrete', HC[0], 'lr')


def herter(b, lod, m, pieces):
    R = [tuple(p) for p in b['ring']]
    parts = herter_parts(R)
    for k, (poly, h, kind) in enumerate(parts):
        for e, a, c, z0 in runs(k, parts):
            w = Wall(m, a, c)
            if kind in ('tower', 'link'):         # blind stair towers and the low link: concrete with form joints
                if lod:
                    w.q(0, w.L, z0, h, 'concrete', HSHADE)
                    continue
                z = z0
                for f in range(1, 8):
                    j = 3.8 * f + .8
                    if z + .1 < j < h - .8:
                        w.q(0, w.L, z, j - .09, 'concrete', HSHADE); w.q(0, w.L, j - .09, j, 'concrete', HDARK); z = j
                w.q(0, w.L, z, h, 'concrete', HSHADE)
                if kind == 'tower' and w.L > 2.4:
                    for f in range(2, 7):
                        w.q(w.L / 2 - .22, w.L / 2 + .22, 3.8 * f - 1.6, 3.8 * f + .2, 'glass', GLASS, -.012)
                continue
            doors_at = []
            if kind == 'main' and w.L > 60:       # east long side: the two entrances where the record draws porches
                doors_at = [26.6, 53.4]
            elif kind == 'north' and w.L > 15 and w.n[1] < -.8:
                doors_at = [w.L / 2]
            elif kind == 'bay' and w.L > 15 and w.n[0] < -.8:
                doors_at = [w.L / 2]
            herter_wall(w, z0, h, e, kind == 'main', lod, pieces, doors_at)
        roof(m, poly, h, 'concrete', HC[0], lod)
    # corner piers: the small squares of the ring, carried above the parapet
    for c in ([-4.3, -15.4], [2.3, -34.1], [4.5, -40.7]):
        Block(m, (c[0] + .25, c[1]), (.954, .3), 1.5, 1.5, HMAIN - .75, HMAIN + .2, 'concrete', HC[1], lod, cap=HC[0])
    ax = (.3, -.954)
    Block(m, (9.7, -36.4), ax, 8.4, 13.6, HMAIN - .75, 29.2, 'concrete', HC[2], lod, ribs=1.5, fin=HC[0], slab=.4)
    Block(m, (8.4, -23.8), ax, 9, 8.8, HMAIN - .75, 27.9, 'concrete', HC[1], lod, ribs=2.2, fin=HC[0], slab=.4)
    if lod == 0:
        for c, s in (((13.0, -52.0), (5, 3, 1.5)), ((-6.0, 6.0), (3.5, 3, 1.2))):
            plant(m, c, ax, *s, HMAIN - .7, lod)
        plant(m, (-9.0, -5.0), ax, 3, 2.4, 1.1, HBAY - .7, lod)
        for c, s in (((-12.0, 37.0), (6, 3.4, 1.6)), ((-1.0, 42.0), (4, 3, 1.3))):
            plant(m, c, ax, *s, HNORTH - .7, lod)
        for x, y in ((12, -45), (8, -22), (3, -12), (-4, 30), (-18, 34), (1, 46), (15, -55)):
            pieces.append(('vent_stack', float(x), float(y), (HNORTH if y > 25 else HMAIN) - .7, 0, 2.2, 2.2))
        pieces.append(('exhaust_fan', 9.0, -48.0, HMAIN - .7, 0, 1.4, 1.4))


# ------------------------------------------------------------------ Bartlett Hall
BRICK = ['#8f5a47', '#87533f', '#955f4a']; STONE = '#bcb5a6'; CON = '#b2ac9f'; BLUE = '#3f6c8c'; BLUE2 = '#547f9b'


def brick_wing(w, z0, h, e, lod, pieces, door_at=None, nfl=None, style=None):
    """North office wing and the low parts: brick piers, blue spandrels, clear glass."""
    L = w.L; tone = BRICK[e % 3]
    nfl = nfl or max(1, int(round((h - .8) / 3.55)))
    fh = (h - .8) / nfl; floors = range(nfl)
    cap = h - .35
    m = 1.0 if L > 8 else .6
    nb = int((L - 2 * m) // 3.0) if L >= 3.6 else 0
    z = z0
    if lod:
        for f in floors:
            a, b = .35 + f * fh + .9, .35 + f * fh + min(2.8, fh - .1)
            if a <= z0 or not nb or b >= cap:
                continue
            w.q(0, L, z, a, 'brick', tone); w.q(m, L - m, a, b, 'glass', '#46606e')
            w.q(0, m, a, b, 'brick', tone); w.q(L - m, L, a, b, 'brick', tone); z = b
        w.q(0, L, z, h, 'brick', tone)
        if style == 'piers' and L > 20:
            for i in range(2, nb, 2):
                u = m + i * (L - 2 * m) / nb
                w.q(u - .3, u + .3, max(z0, 0), h - .35, 'brick', BRICK[2], -.2)
        return
    bw = (L - 2 * m) / nb if nb else 0
    door_bay = int((door_at - m) / bw) if door_at is not None and nb else None
    for f in floors:
        base = .35 + f * fh
        a, b = base + .05, min(base + 2.85, base + fh - .05, cap - .2)        # spandrel bottom, head
        sill = base + .95
        if a <= z0 + .05 or not nb:
            continue
        if f == 0 and door_bay is not None:
            dc = m + (door_bay + .5) * bw
            w.q(0, dc - 1.05, z, a, 'brick', tone); w.q(dc + 1.05, L, z, a, 'brick', tone); w.q(dc - 1.05, dc + 1.05, z, .12, 'brick', tone)
        else:
            w.q(0, L, z, a, 'brick', tone)
        u = 0.
        for i in range(nb):
            uc = m + (i + .5) * bw; o0, o1 = uc - 1.05, uc + 1.05
            if style == 'piers' and f > 0 and door_bay == i:      # the stair window drawn below covers this bay
                w.q(u, o1, a, b, 'brick', tone); u = o1
                continue
            w.q(u, o0, a, b, 'brick', tone); u = o1
            if f == 0 and door_bay == i:
                w.splay((o0, o1, .12, b), (o0, o1, .12, b), 0, .35, 'brick', tone)
                w.q(o0, o1, .12, b, 'metal', DARK, .35)
                w.doors(uc, 2.0, .34, .12, b - .22)
                continue
            w.splay((o0, o1, a, b), (o0, o1, a, b), 0, .28, 'brick', BRICK[1])
            blue = BLUE if (i + 2 * f) % 5 else BLUE2
            w.q(o0, o1, a, sill - .08, 'metal_panel', blue, .28)
            w.box(o0, o1, -.06, .28, sill - .08, sill + .04, 'concrete', STONE, 'lr')
            w.q(o0, o1, sill + .04, b, 'glass', GLASS2 if (i + f) % 4 else GLASSB, .28)
            for k in (1, 2):
                x = o0 + k * .7
                w.q(x - .035, x + .035, sill + .04, b, 'metal', '#c9cbc8', .25)
            w.q(o0, o1, b - .55, b - .47, 'metal', '#c9cbc8', .24)
        w.q(u, L, a, b, 'brick', tone)
        z = b
    w.q(0, L, z, cap, 'brick', tone)
    w.box(0, L, -.1, 0, cap, h, 'concrete', STONE, 'lr')
    if style == 'frames' and nb:                        # one tall precast surround per column of windows
        zt = min(.35 + (nfl - 1) * fh + min(2.85, fh - .05), cap - .2)
        zb = .56 if z0 < 0 else z0 + .23
        for i in range(nb):
            uc = m + (i + .5) * bw
            if door_bay == i or zt - zb < 2:
                continue
            for x in (uc - 1.23, uc + 1.05):
                w.box(x, x + .18, -.24, 0, zb, zt, 'concrete', STONE, 'ud')
            w.box(uc - 1.23, uc + 1.23, -.26, 0, zt, zt + .14, 'concrete', STONE)
            w.box(uc - 1.23, uc + 1.23, -.26, 0, zb - .14, zb, 'concrete', STONE)
    if style == 'piers' and nb:
        if L > 20:                                      # brick piers every second bay, deep enough to cast shadow
            for i in range(2, nb, 2):
                u = m + i * bw
                if door_bay is None or abs(u - (m + (door_bay + .5) * bw)) > bw:
                    w.box(u - .32, u + .32, -.24, 0, max(z0, BOT), cap - .03, 'brick', BRICK[2], 'd')
        if door_bay is not None and z0 < 0:             # tall stair window over the front door
            dc = m + (door_bay + .5) * bw
            w.q(dc - 1.15, dc + 1.15, 3.45, h - .45, 'glass', GLASSB, -.03)
            for x in (-.42, .42):
                w.box(dc + x - .04, dc + x + .04, -.1, -.03, 3.45, h - .45, 'metal', '#c9cbc8', 'ud')
            z = 4.6
            while z < h - 1.0:
                w.box(dc - 1.15, dc + 1.15, -.12, -.03, z, z + .09, 'metal', '#c9cbc8', 'lr')
                z += 1.18
            for x in (-1.45, 1.15):
                w.box(dc + x, dc + x + .3, -.42, 0, 3.3, h + .06, 'concrete', STONE)
            w.box(dc - 1.15, dc + 1.15, -.42, 0, h - .45, h + .06, 'concrete', STONE, 'lr')
    if z0 < 0 and L > 3:
        if door_bay is None:
            w.box(0, L, -.07, 0, BOT, .4, 'concrete', CON, 'lrd')
        else:
            dc = m + (door_bay + .5) * bw
            w.box(0, dc - 1.05, -.07, 0, BOT, .4, 'concrete', CON, 'ld')
            w.box(dc + 1.05, L, -.07, 0, BOT, .4, 'concrete', CON, 'rd')


def glass_wing(w, z0, h, lod, pieces, doors_at):
    """South classroom wing: curtain wall between brick ends, projecting floor slabs."""
    L = w.L; fh = (h - .9 - .5) / 3
    m = .9
    if lod:
        w.q(0, m, z0, h, 'brick', BRICK[0]); w.q(L - m, L, z0, h, 'brick', BRICK[0])
        z = z0
        for f in range(3):
            a, b = .5 + f * fh + .9, .5 + (f + 1) * fh - .2
            if a <= z0:
                continue
            w.q(m, L - m, z, a, 'concrete', CON); w.q(m, L - m, a, b, 'glass', '#3d5663'); z = b
        w.q(m, L - m, z, h, 'concrete', CON)
        return
    w.box(0, m, -.18, .25, z0, h, 'brick', BRICK[0], 'ud')
    w.box(L - m, L, -.18, .25, z0, h, 'brick', BRICK[0], 'ud')
    w.up(0, m, -.18, .25, h, 'concrete', STONE); w.up(L - m, L, -.18, .25, h, 'concrete', STONE)
    a0, a1 = m, L - m; D = .22
    n = max(2, round((a1 - a0) / 1.5)); bw = (a1 - a0) / n
    for i in range(4, n - 1, 4):                  # precast blades give the glass wall a shadow rhythm
        u = a0 + i * bw
        if all(abs(u - x) > 2.6 for x in doors_at):
            w.box(u - .14, u + .14, -.42, -.16, max(z0, BOT), h + .08, 'concrete', STONE)
            w.box(u - .14, u + .14, -.16, D, max(z0, BOT), .5, 'concrete', STONE, 'ud')
    zz = max(z0, BOT)
    if zz < .5:
        w.q(a0, a1, zz, .5, 'concrete', CON)
    for f in range(3):
        base = .5 + f * fh
        if base + fh <= z0 + .1:
            continue
        sp, head = base + .85, base + fh - .25
        if base >= z0:
            for i in range(n):
                u0, u1 = a0 + i * bw, a0 + (i + 1) * bw
                blue = (i * 3 + f * 5) % 7 == 0
                w.q(u0, u1, base, sp, 'metal_panel', BLUE if blue else '#79848a', D)
                w.q(u0, u1, sp, head, 'glass', GLASSB if (i + f * 2) % 6 == 0 else (GLASS if (i + f) % 3 else GLASS2), D)
            w.box(a0, a1, D - .07, D, sp - .05, sp + .05, 'metal', ALU, 'lr')
            w.box(a0, a1, D - .05, D, head - .65, head - .59, 'metal', ALU, 'lr')
        else:
            w.q(a0, a1, z0, head, 'concrete', CON, D)
        w.box(a0, a1, -.16, D, head, base + fh, 'concrete', CON, 'lr')
    w.q(a0, a1, max(z0, .5 + 3 * fh), h, 'concrete', CON)
    for i in range(n + 1):
        u = a0 + i * bw
        if all(abs(u - x) > 2.1 for x in doors_at) or z0 > 0:
            w.box(u - .045, u + .045, .02, D, max(z0, .5), .5 + 3 * fh - .25, 'metal', ALU, 'ud')
        else:
            w.box(u - .045, u + .045, .02, D, .5 + fh, .5 + 3 * fh - .25, 'metal', ALU, 'ud')
    if z0 < 0:
        for x in doors_at:
            w.q(x - 1.9, x + 1.9, .06, 3.1, 'metal', DARK, D - .02)
            w.doors(x, 3.2, D - .05, .06)
            w.box(x - 2.4, x + 2.4, -1.7, -.16, 3.15, 3.4, 'concrete', STONE)
            w.box(x - 2.4, x + 2.4, -1.5, 0, BOT, .06, 'concrete', CON, 'd')
            pieces.append(('sconce', *w.P(x - 2.15, -.19, 2.2), w.yaw, 1, 1))


BA = [(-10.44, -16.21), (-22.24, -19.98), (-19.43, -28.77), (-16.62, -37.57), (-10.9, -35.74), (-10.21, -37.91),
      (-4.14, -35.97), (-4.84, -33.77), (0.51, -32.06), (1.22, -34.28), (13.11, -30.48), (12.46, -28.42),
      (56.23, -14.43), (50.6, 3.2), (44.82, 1.35), (44.15, 3.45), (38.0, 1.49), (38.66, -.58), (5.04, -11.32),
      (3.23, -5.68), (-3.7, -7.9), (-11.23, -10.31)]
BB = [(3.23, -5.68), (7.56, -4.3), (2.82, 10.54), (0.13, 19.09), (-11.87, 56.64), (-13.49, 56.12), (-14.44, 59.09),
      (-24.14, 55.99), (-3.7, -7.9)]
BC = [(-3.7, -7.9), (-23.19, 53.02), (-30.71, 50.61), (-26.45, 37.27), (-11.23, -10.31)]
BD = [(-37.38, 13.86), (-30.72, -6.99), (-22.21, -4.27), (-14.55, -3.36), (-21.24, 20.96), (-28.79, 16.61)]
BE = [(1.22, -34.28), (-1.11, -36.87), (1.67, -45.55), (23.02, -38.73), (19.72, -28.39), (13.11, -30.48)]
BF = [(-31.66, 53.59), (-30.71, 50.61), (-19.17, 54.3), (-20.13, 57.27)]
BG = [(2.82, 10.54), (6.68, 11.78), (6.32, 16.36), (3.97, 20.32), (0.13, 19.09)]


def bartlett(b, lod, m, pieces):
    parts = [(BA, 13.9, 'A'), (BB, 14.9, 'B'), (BC, 3.6, 'C'), (BD, 7.3, 'D'), (BE, 3.4, 'E'), (BF, 3.6, 'F'),
             (BG, 6.2, 'G')]
    for k, (poly, h, tag) in enumerate(parts):
        for e, a, c, z0 in runs(k, parts):
            w = Wall(m, a, c)
            if tag == 'A' and w.L > 14 and abs(w.n[1]) > .8:
                south = w.n[1] < 0
                glass_wing(w, z0, h, lod, pieces, [w.L * .32] if south else [w.L * .7])
                continue
            door = None
            if z0 < 0:
                if tag == 'B' and w.n[0] > .8 and 12 < w.L < 20:
                    door = w.L * .35                      # front door, east side by the joint
                elif tag == 'B' and w.n[0] > .8 and w.L > 30:
                    door = w.L * .55
                elif tag == 'D' and w.n[0] < -.8:
                    door = w.L * .5
                elif tag == 'E' and w.n[1] < -.8:
                    door = w.L * .5
            style = 'piers' if tag == 'B' else ('frames' if tag in 'AD' else None)
            brick_wing(w, z0, h, e, lod, pieces, door, 3 if tag == 'A' else None, style)
            if lod == 0 and z0 < 0 and w.L > 7:
                w.box(.22, .34, -.14, -.01, .1, h - .35, 'metal', FRAME, 'ud')      # downpipe
                if tag in 'BCD' and w.n[0] < -.8 and w.L > 20:
                    louvre(w, .6, 2.0 if tag != 'B' else .95, .6, 2.1)
            if lod == 0 and z0 < 0 and door is not None and w.n[0] > .8:
                nb = int((w.L - 2.0) // 3.0); bw = (w.L - 2.0) / nb
                x = 1.0 + (int((door - 1.0) / bw) + .5) * bw
                w.box(x - 1.9, x + 1.9, -2.0, 0, 3.0, 3.25, 'concrete', STONE)
                for dx in (-1.7, 1.7):
                    w.box(x + dx - .08, x + dx + .08, -1.85, -1.69, BOT, 3.0, 'metal', DARK, 'ud')
                    pieces.append(('sconce', *w.P(x + dx * .82, -.02, 2.2), w.yaw, 1, 1))
                w.box(x - 2.1, x + 2.1, -2.3, 0, BOT, .12, 'concrete', CON, 'd')
                furniture(w, x, 1, lod)
        roof(m, poly, h, 'concrete', STONE, lod)
    ax = (.954, .3)
    Block(m, (22.0, -15.0), ax, 9, 6, 13.1, 15.3, 'brick', BRICK[1], lod, cap=STONE, slab=.25)
    Block(m, (-12.0, 26.0), (-.3, .954), 10, 5, 14.1, 16.0, 'metal_panel', '#7d8384', lod, ribs=1.1)
    if lod == 0:
        for c, s, z in (((40.0, -8.0), (5, 3, 1.4), 13.2), ((0.0, -22.0), (4, 2.6, 1.2), 13.2),
                        ((-4.0, 4.0), (3.5, 2.4, 1.1), 14.2), ((-17.0, 45.0), (4, 2.6, 1.3), 14.2),
                        ((-28.0, 6.0), (3, 2, 1.0), 6.6)):
            plant(m, c, ax, *s, z, lod)
        for x, y, z in ((10, -20, 13.2), (30, -5, 13.2), (48, -8, 13.2), (-8, 14, 14.2), (-15, 38, 14.2), (6, -39, 2.7)):
            pieces.append(('vent_stack', float(x), float(y), z, 0, 2.0, 2.0))
        back = Wall(m, BC[2], BC[3])
        pieces.append(('service_door', *back.P(1.2, -.012, .12), back.yaw, 1, 1))


# ------------------------------------------------------------------ Tobin Hall
TC = ['#a5a29b', '#9b9892', '#b3b0a8']; TSHADE = '#86837d'; TDARK = '#74726d'
TH = 21.47; TG = 4.4; TT = 15.8


def tobin_wall(w, e, lod, pieces, door_at):
    L = w.L; tone = TC[e % 2]
    if lod:
        if L < 6:
            w.q(0, L, BOT, TH, 'concrete', tone); return
        w.q(0, L, BOT, .9, 'concrete', tone); w.q(0, L, .9, 3.3, 'glass', '#3a4245'); w.q(0, L, 3.3, TG + .8, 'concrete', tone)
        w.q(0, L, TG + .8, TT - .5, 'glass', '#3f4a50')
        for i in range(int(L / 3.5) + 1):                     # every second fin, and the floor bands
            u = min(i * 3.5, L - .7)
            w.q(u, u + .7, TG + .8, TT - .5, 'concrete', TC[2], -.04)
        for z in (8.0, 11.7):
            w.q(0, L, z, z + .8, 'concrete', TC[1], -.08)
        w.q(0, L, TT - .5, 17.0, 'concrete', TC[2]); w.q(0, L, 17.0, 19.6, 'glass', '#55595a'); w.q(0, L, 19.6, TH, 'concrete', TC[2])
        for i in range(int(L / 3.5) + 1):
            u = min(i * 3.5, L - .5)
            w.q(u, u + .5, 17.0, 19.6, 'concrete', TC[0], -.04)
        return
    if L < 6:                                       # notched corners: solid, one slit per floor
        if L < 3.5:
            w.q(0, L, BOT, TH, 'concrete', tone)
        else:
            o0, o1 = L / 2 - .4, L / 2 + .4
            w.q(0, o0, BOT, TH, 'concrete', tone); w.q(o1, L, BOT, TH, 'concrete', tone)
            z = BOT
            for a, b in ((1.2, 3.6), (5.4, 7.4), (9.2, 11.2), (13.0, 15.0), (17.2, 19.6)):
                w.q(o0, o1, z, a, 'concrete', tone)
                w.splay((o0, o1, a, b), (o0 + .08, o1 - .08, a + .25, b), 0, .4, 'concrete', TC[2], TSHADE)
                w.q(o0 + .08, o1 - .08, a + .25, b, 'glass', GLASS, .4)
                z = b
            w.q(o0, o1, z, TH, 'concrete', tone)
        w.box(0, L, -.14, 0, TT - .3, TT + .15, 'concrete', TC[2], 'lr')
        w.box(0, L, -.14, 0, TH - .5, TH - .1, 'concrete', TC[2], 'lr')
        return
    end = 1.0; dp = .7
    a0, a1 = end, L - end
    n = max(2, round((a1 - a0) / 1.75)); bw = (a1 - a0) / n
    # end piers, full height up to the top storey
    w.q(0, a0, BOT, TT, 'concrete', tone); w.q(a1, L, BOT, TT, 'concrete', tone)
    # ---- ground floor, set back behind piers
    g = 1.5
    w.side(a0, 0, g, BOT, TG, 'concrete', TSHADE, 1); w.side(a1, 0, g, BOT, TG, 'concrete', TSHADE, -1)
    w.down(a0, a1, dp + .15, g, TG, 'concrete', TSHADE); w.up(a0, a1, 0, g, .06, 'concrete', TSHADE)
    w.q(a0, a1, BOT, .06, 'concrete', TDARK)
    w.q(a0, a1, .06, .9, 'concrete', TDARK, g); w.q(a0, a1, .9, 3.3, 'glass', GLASS, g); w.q(a0, a1, 3.3, TG, 'concrete', TSHADE, g)
    for i in range(1, int((a1 - a0) / 1.3)):
        u = a0 + i * (a1 - a0) / int((a1 - a0) / 1.3)
        if door_at is not None and abs(u - door_at) < 2.45:
            continue
        w.box(u - .04, u + .04, g - .08, g, .9, 3.3, 'metal', FRAME, 'ud')
    if L > 12:
        for i in range(3, n, 3):
            u = a0 + i * bw
            if door_at is None or abs(u - door_at) > 3.2:
                w.box(u - .32, u + .32, .03, .75, BOT, TG, 'concrete', TC[1], 'ud')
    if door_at is not None:
        w.q(door_at - 2.4, door_at + 2.4, .06, 3.5, 'concrete', TDARK, g - .03)
        w.doors(door_at, 3.8, g - .15, .06)
        w.box(door_at - 2.8, door_at + 2.8, -1.8, .2, 3.6, 4.1, 'concrete', TC[2])
        for dx in (-2.6, 2.6):
            w.box(door_at + dx - .18, door_at + dx + .14, -1.7, -1.3, BOT, 3.6, 'concrete', TC[1], 'ud')
            pieces.append(('sconce', *w.P(door_at + dx * .85, g - .02, 2.3), w.yaw, 1, 1))
        w.box(door_at - 2.8, door_at + 2.8, -2.0, 0, BOT, .06, 'concrete', TC[1], 'd')
        furniture(w, door_at, 1 if door_at < L / 2 else -1, lod)
    if L > 40 and w.n[1] > .8:                     # north side: plant room intakes and service doors
        for k in (3, 6, n - 8, n - 5):
            u = a0 + k * bw
            louvre(w, u + .5, u + 2.9, 1.1, 3.1, g)
        for k in (9, n - 11):
            u = a0 + k * bw + .5
            w.q(u, u + 1.1, .06, 2.3, 'metal', '#565b5d', g - .03)
            w.box(u + .86, u + .94, g - .09, g - .03, 1.0, 1.2, 'metal', ALU)
    w.box(a0, a1, 0, dp + .15, TG, TG + .7, 'concrete', TC[2], 'lr')
    # ---- three office floors: tall glass deep between vertical fins
    fh = (TT - TG - .7) / 3
    for f in range(3):
        z = TG + .7 + f * fh
        w.q(a0, a1, z, z + .85, 'concrete', TC[1], dp - .2)
        w.up(a0, a1, dp - .2, dp, z + .85, 'concrete', TC[2])
        w.q(a0, a1, z + .85, z + fh - .1, 'glass', GLASS if f % 2 else GLASS2, dp)
        w.down(a0, a1, dp - .2, dp, z + fh - .1, 'concrete', TSHADE)
        w.q(a0, a1, z + fh - .1, z + fh, 'concrete', TDARK, dp - .2)
        w.box(a0, a1, dp - .06, dp, z + fh - .95, z + fh - .88, 'metal', FRAME, 'lr')
    for i in range(n + 1):
        u = a0 + i * bw
        w.box(u - .15, u + .15, .02, dp, TG + .7, TT, 'concrete', TC[i % 2 * 2], 'ud')
    # ---- the top storey: a heavy band of deep hooded openings, standing out over the fins
    z1, z2 = TT, TH
    w.down(0, L, -.0, dp + .1, z1, 'concrete', TSHADE)
    nt = max(1, round((L - 1.2) / 3.5)); tw = (L - 1.2) / nt
    w.q(0, L, z1, z1 + 1.0, 'concrete', TC[2]); w.q(0, L, z2 - 1.5, z2, 'concrete', TC[2])
    u = 0.
    for i in range(nt):
        uc = .6 + (i + .5) * tw; o = (uc - tw / 2 + .32, uc + tw / 2 - .32, z1 + 1.0, z2 - 1.5)
        gl = (o[0] + .3, o[1] - .3, o[2] + .5, o[3] - .15)
        w.q(u, o[0], o[2], o[3], 'concrete', TC[2])
        w.splay(o, gl, 0, .85, 'concrete', TC[0], TSHADE)
        w.q(*gl, 'glass', GLASS, .85)
        w.q(uc - .04, uc + .04, gl[2], gl[3], 'metal', FRAME, .8)
        w.box(o[0] - .12, o[1] + .12, -.45, 0, o[3], o[3] + .28, 'concrete', TC[1])       # hood
        u = o[1]
    w.q(u, L, z1 + 1.0, z2 - 1.5, 'concrete', TC[2])
    w.box(0, L, -.3, 0, z2 - .75, z2 - .2, 'concrete', TC[0], 'lr')
    for i in range(nt + 1):                       # rib between bays, running up through the parapet
        u = .6 + i * tw
        w.box(u - .17, u + .17, -.38, 0, z1 - .18, z2 - .75, 'concrete', TC[1], 'u')


def tobin(b, lod, m, pieces):
    R = [tuple(p) for p in b['ring']]
    parts = [(R, TH)]
    for e, a, c, z0 in runs(0, parts):
        w = Wall(m, a, c)
        door = w.L * .5 if (w.L > 15 and abs(w.n[0]) > .8) else (w.L * .28 if w.L > 40 and w.n[1] < 0 else None)
        tobin_wall(w, e, lod, pieces, door)
    roof(m, R, TH, 'concrete', TC[2], lod)
    ax = (.953, .303); t = np.array(ax); n = np.array([-ax[1], ax[0]])
    mid = np.array([0., 0.])
    at = lambda u, v: tuple(mid + t * u + n * v)
    Block(m, at(-9, 0), ax, 18, 12, TH - .75, 25.6, 'concrete', TC[1], lod, ribs=1.8, fin=TC[2], slab=.8)
    Block(m, at(-13, 0), ax, 7, 9, 25.9, 28.6, 'concrete', TC[0], lod, ribs=1.75, fin=TC[2], slab=.5)
    Block(m, at(13, 1), ax, 9, 9, TH - .75, 27.0, 'concrete', TC[0], lod, ribs=2.6, fin=TC[1], slab=.7)
    for u, v, z in ((-23.0, -7.5, 25.2), (23.0, 7.5, 24.4)):       # two stair heads, unequal, with hooded lids
        Block(m, at(u, v), ax, 4.6, 4.2, TH - .75, z, 'concrete', TC[2], lod, ribs=1.3, fin=TC[0], slab=.55)
    for u, v in ((-23.0, 8), (23.0, -8)):
        plant(m, at(u, v), ax, 3.4, 2.6, 1.3, TH - .7, lod)
    if lod == 0:
        for u, v, s in ((2, -4, (5, 3, 1.6)), (3, 5, (4, 2.6, 1.3)), (20, 0, (3, 5, 1.2))):
            plant(m, at(u, v), ax, *s, TH - .7, lod)
        for u, v in ((-20, -3), (-1, 9), (8, -9), (19, 8)):
            x, y = at(u, v); pieces.append(('vent_stack', float(x), float(y), TH - .7, 0, 2.2, 2.2))
        for x, y in ((at(-9, 0)), (at(13, 1))):
            pieces.append(('exhaust_fan', float(x), float(y), 26.0 if x < 0 else 27.4, 0, 1.6, 1.6))


def build(b, lod, m, pieces):
    {'toa-10662': herter, 'toa-10688': bartlett, 'toa-10649': tobin}[b['id']](b, lod, m, pieces)
