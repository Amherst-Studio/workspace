"""Roofs for real building rings. Pure python + numpy (runs in run.sh py and in Blender).

roof(m, ring, kind, eave_z, pitch_deg, overhang, slot, color, wall_slot, wall_color, axis=None, **k)

  m         lib/mesh.Mesh, faces are added to it
  ring      [(x,y),..] outer wall line, metres, either winding (closing point optional)
  kind      gable hip gambrel saltbox mansard shed flat
  eave_z    top of the caller's walls. The underside of the roof meets the wall line here.
  pitch_deg slope of the main planes (gambrel: upper slope is min(pitch,30); mansard: top slope min(pitch,15))
  overhang  clamped to 0.15..0.6 m (ignored by flat)
  slot,color          roof surface
  wall_slot,wall_color  gable end walls, parapet, step walls
  axis      ridge direction of the main roof: (dx,dy) or an angle in radians. Default: long side.

Optional k: back=(dx,dy) rear of the house (saltbox long slope, shed low side; default +y), drop=0 saltbox rear
eave lowered by this much (caller must then stop the rear wall at eave_z-drop), max_rise=6, high_over (shed: overhang on the high side), parapet=0.6,
lower_deg (gambrel 62, mansard 70), upper_deg, break (gambrel: run of the lower slope),
frac=0.38 (saltbox: front slope's share of the width), mansard_rise=2.2, trim='trim', lod=0|1 (1: no soffit, no thin fascia).

Returns {'ridge_z': highest point, 'planes': [[(x,y,z),..],..] top surfaces counter-clockwise from above,
         'kind_used': kind actually built, 'z_at': f(x,y) -> height of the roof top there, or None,
         'boards': the fascia and rake boards: [{'faces': (first, end) in m.f, 'low', 'high': 3D points along the run,
                   'n': outward unit (x,y), 'sloped': rake?}]}   (not for flat roofs)

Method: the roof is the upper envelope (max) of convex "wings", each the min of a few planes. Wings are
rectangles of the squared-up ring. Hidden parts are clipped away exactly, height jumps get a vertical face,
and every ring edge gets a wall from eave_z up to the underside, so there are no holes by construction.
For hip and mansard, max over all maximal rectangles is the straight skeleton of a rectilinear polygon."""
import math
import numpy as np
from mesh import ears

TH = 0.12            # roof edge thickness
RAKE = 0.15          # rake board on sloping edges
EPS = 1e-7


# ---------------------------------------------------------------- 2D helpers

def _area(P):
    return 0.5 * sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1]))


def _clip(P, h):
    """Convex polygon P cut to the half plane h=(a,b,c): a*x+b*y+c >= 0."""
    a, b, c = h
    d = [a * x + b * y + c for x, y in P]
    if min(d, default=-1) >= -EPS:
        return P
    if max(d) <= EPS:
        return []
    out = []
    n = len(P)
    for i in range(n):
        j = (i + 1) % n
        if d[i] >= 0:
            out.append(P[i])
        if (d[i] > 0 > d[j]) or (d[i] < 0 < d[j]):
            t = d[i] / (d[i] - d[j])
            out.append((P[i][0] + t * (P[j][0] - P[i][0]), P[i][1] + t * (P[j][1] - P[i][1])))
    return out


def _dist(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy or 1.0)))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def _edges_hp(P):
    """Half planes (inside >= 0, unit normal) of a counter-clockwise convex polygon."""
    out = []
    for p, q in zip(P, P[1:] + P[:1]):
        dx, dy = q[0] - p[0], q[1] - p[1]
        L = math.hypot(dx, dy)
        if L > 1e-6:
            out.append((-dy / L, dx / L, (dy * p[0] - dx * p[1]) / L))
    return out


def _subtract(pieces, hps, box):
    """Remove the convex region (half planes, bounding box) from convex pieces."""
    out = []
    for P in pieces:
        xs = [p[0] for p in P]
        ys = [p[1] for p in P]
        if max(xs) <= box[0] + EPS or min(xs) >= box[1] - EPS or max(ys) <= box[2] + EPS or min(ys) >= box[3] - EPS:
            out.append(P)
            continue
        inter = P
        for h in hps:
            inter = _clip(inter, h)
            if len(inter) < 3:
                break
        if len(inter) < 3 or _area(inter) < 1e-5:
            out.append(P)
            continue
        rest = P
        for h in hps:
            o = _clip(rest, (-h[0], -h[1], -h[2]))
            if len(o) >= 3 and _area(o) > 1e-5:
                out.append(o)
            rest = _clip(rest, h)
            if len(rest) < 3:
                break
    return out


def _inside(P, x, y):
    c = False
    for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) / (y1 - y0) * (x1 - x0):
            c = not c
    return c


def _convex(P):
    for i in range(len(P)):
        a, b, c = P[i - 2], P[i - 1], P[i]
        if (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]) < -1e-6:
            return False
    return True


def _simple(P):
    n = len(P)
    def cr(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        for j in range(i + 2, n):
            if i == 0 and j == n - 1:
                continue
            c, d = P[j], P[(j + 1) % n]
            if cr(a, b, c) * cr(a, b, d) < -1e-12 and cr(c, d, a) * cr(c, d, b) < -1e-12:
                return False
    return True


def _clean(ring):
    P = []
    for p in ring:
        p = (float(p[0]), float(p[1]))
        if not P or math.dist(p, P[-1]) > 0.02:
            P.append(p)
    if len(P) > 1 and math.dist(P[0], P[-1]) <= 0.02:
        P.pop()
    changed = True
    while changed and len(P) > 3:
        changed = False
        for i in range(len(P)):
            a, b, c = P[i - 1], P[i], P[(i + 1) % len(P)]
            L = math.dist(a, c)
            dev = abs((c[0] - a[0]) * (b[1] - a[1]) - (c[1] - a[1]) * (b[0] - a[0])) / L if L > 1e-9 else 0
            if dev < 0.015:
                P.pop(i)
                changed = True
                break
    if _area(P) < 0:
        P.reverse()
    return P


def _offset(P, t):
    """Mitred offset of a counter-clockwise polygon, t>0 outwards."""
    out = []
    n = len(P)
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]
        def nrm(p, q):
            L = math.dist(p, q) or 1.0
            return ((q[1] - p[1]) / L, -(q[0] - p[0]) / L)
        u, v = nrm(a, b), nrm(b, c)
        d = 1 + u[0] * v[0] + u[1] * v[1]
        d = max(d, 0.25)
        out.append((b[0] + t * (u[0] + v[0]) / d, b[1] + t * (u[1] + v[1]) / d))
    return out


def _convex_parts(P):
    """Ear triangles greedily merged into convex polygons (counter-clockwise)."""
    V = np.array([(x, y, 0.0) for x, y in P])
    parts = [list(t) for t in ears(V, np.array([0.0, 0.0, 1.0]))]
    parts = [t if _area([P[i] for i in t]) > 0 else t[::-1] for t in parts]
    parts = [t for t in parts if _area([P[i] for i in t]) > 1e-6]
    merged = True
    while merged:
        merged = False
        for i in range(len(parts)):
            for j in range(i + 1, len(parts)):
                A, B = parts[i], parts[j]
                for k in range(len(A)):
                    u, v = A[k], A[(k + 1) % len(A)]
                    if v in B and B[(B.index(v) + 1) % len(B)] == u:
                        ia = (k + 1) % len(A)
                        ib = B.index(u)
                        C = [A[(ia + q) % len(A)] for q in range(len(A))] + [B[(ib + q) % len(B)] for q in range(1, len(B) - 1)]
                        if _convex([P[q] for q in C]):
                            parts[i] = C
                            parts.pop(j)
                            merged = True
                        break
                if merged:
                    break
            if merged:
                break
    return [[P[i] for i in t] for t in parts]


# ---------------------------------------------------------------- squaring up the ring

def _theta(P):
    s = c = 0.0
    for a, b in zip(P, P[1:] + P[:1]):
        L = math.dist(a, b)
        t = 4 * math.atan2(b[1] - a[1], b[0] - a[0])
        s += L * L * math.sin(t)
        c += L * L * math.cos(t)
    return math.atan2(s, c) / 4


def _rectify(P, tol):
    """Rectilinear polygon that contains P (in the rotated frame). Returns corners or None."""
    Q = []
    n = len(P)
    lim = math.tan(math.radians(25))
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        dx, dy = b[0] - a[0], b[1] - a[1]
        Q.append(a)
        if abs(dy) > abs(dx) * lim and abs(dx) > abs(dy) * lim:      # real diagonal: step outside it
            c = (b[0], a[1])
            if dx * (c[1] - a[1]) - dy * (c[0] - a[0]) > 0:
                c = (a[0], b[1])
            Q.append(c)
    E = []                                                            # [axis 'h'|'v', sign, coordinate]
    n = len(Q)
    for i in range(n):
        a, b = Q[i], Q[(i + 1) % n]
        dx, dy = b[0] - a[0], b[1] - a[1]
        if abs(dx) >= abs(dy):
            E.append(['h', 1 if dx > 0 else -1, min(a[1], b[1]) if dx > 0 else max(a[1], b[1])])
        else:
            E.append(['v', 1 if dy > 0 else -1, max(a[0], b[0]) if dy > 0 else min(a[0], b[0])])

    def outer(e, f):
        hi = (e[0] == 'v') == (e[1] > 0)
        return max(e[2], f[2]) if hi else min(e[2], f[2])

    def merge(E):
        i = 0
        while len(E) > 3 and i < len(E):
            e, f = E[i], E[(i + 1) % len(E)]
            if e[0] == f[0]:
                e[2] = outer(e, f)
                E.pop((i + 1) % len(E))
                i = 0
            else:
                i += 1
        return E

    def corners(E):
        out = []
        for i in range(len(E)):
            e, f = E[i - 1], E[i]
            out.append((f[2], e[2]) if e[0] == 'h' else (e[2], f[2]))
        return out

    merge(E)
    if len(E) < 4 or len(E) % 2:
        return None
    while len(E) > 4:
        C = corners(E)
        m = len(E)
        cand = sorted((math.dist(C[i], C[(i + 1) % m]), i) for i in range(m))
        for L, i in cand:
            if L >= tol:
                return C if _simple(C) and _area(C) > 0 else None
            p, q = E[i - 1], E[(i + 1) % m]
            if p[1] != q[1]:
                continue
            F = [e[:] for e in E]
            o = outer(F[i - 1], F[(i + 1) % m])
            F[i - 1][2] = o
            F[(i + 1) % m][2] = o
            F.pop(i)
            merge(F)
            G = corners(F)
            if len(F) >= 4 and _simple(G) and _area(G) >= _area(C) - 1e-6:
                E = F
                break
        else:
            break
    C = corners(E)
    return C if _simple(C) and _area(C) > 0 else None


class _Grid:
    def __init__(s, C):
        def uniq(v):
            out = []
            for a in sorted(v):
                if not out or a - out[-1] > 1e-4:
                    out.append(a)
            return out
        s.x = uniq(p[0] for p in C)
        s.y = uniq(p[1] for p in C)
        nx, ny = len(s.x) - 1, len(s.y) - 1
        s.a = np.zeros((nx, ny), bool)
        for i in range(nx):
            for j in range(ny):
                s.a[i, j] = _inside(C, (s.x[i] + s.x[i + 1]) / 2, (s.y[j] + s.y[j + 1]) / 2)

    def maximal(s):
        """All maximal rectangles (x0,x1,y0,y1) inside."""
        nx, ny = s.a.shape
        found = []
        for j0 in range(ny):
            col = np.ones(nx, bool)
            for j1 in range(j0, ny):
                col = col & s.a[:, j1]
                if not col.any():
                    break
                i = 0
                while i < nx:
                    if not col[i]:
                        i += 1
                        continue
                    k = i
                    while k < nx and col[k]:
                        k += 1
                    down = j0 > 0 and s.a[i:k, j0 - 1].all()
                    up = j1 + 1 < ny and s.a[i:k, j1 + 1].all()
                    if not down and not up:
                        found.append((s.x[i], s.x[k], s.y[j0], s.y[j1 + 1]))
                    i = k
        return sorted(found, key=lambda r: -_ra(r))

    def cells(s):
        for i, j in zip(*np.nonzero(s.a)):
            yield (s.x[i], s.x[i + 1], s.y[j], s.y[j + 1])


def _ra(r):
    return max(0.0, r[1] - r[0]) * max(0.0, r[3] - r[2])


def _ov(a, b):
    return (max(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), min(a[3], b[3]))


def _left(cells, rects):
    """Parts of the cells not covered by any of the rectangles."""
    out = list(cells)
    for r in rects:
        nxt = []
        for c in out:
            o = _ov(c, r)
            if o[1] - o[0] < 1e-6 or o[3] - o[2] < 1e-6:
                nxt.append(c)
                continue
            for q in ((c[0], o[0], c[2], c[3]), (o[1], c[1], c[2], c[3]), (o[0], o[1], c[2], o[2]), (o[0], o[1], o[3], c[3])):
                if q[1] - q[0] > 1e-6 and q[3] - q[2] > 1e-6:
                    nxt.append(q)
        out = nxt
    return out


# ---------------------------------------------------------------- wings

class _Wing:
    def __init__(s, foot, planes):
        s.foot = foot                     # convex, counter-clockwise, includes the overhang
        s.planes = planes                 # (a,b,c): underside z = a*x+b*y+c, wing height = min of them
        s.hp = _edges_hp(foot)

    def z(s, x, y):
        for a, b, c in s.hp:
            if a * x + b * y + c < -EPS:
                return None
        return min(a * x + b * y + c for a, b, c in s.planes)


def _envelope(wings, x, y):
    best = None
    for w in wings:
        z = w.z(x, y)
        if z is not None and (best is None or z > best):
            best = z
    return best


def _rect_poly(r, o=(0, 0, 0, 0)):
    x0, x1, y0, y1 = r[0] - o[0], r[1] + o[1], r[2] - o[2], r[3] + o[3]
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def _side(r, side, z0, slope):
    """Plane that is z0 on the wall line of one side (0 -x, 1 +x, 2 -y, 3 +y) and rises inwards."""
    if side == 0:
        return (slope, 0.0, z0 - slope * r[0])
    if side == 1:
        return (-slope, 0.0, z0 + slope * r[1])
    if side == 2:
        return (0.0, slope, z0 - slope * r[2])
    return (0.0, -slope, z0 + slope * r[3])


def _profile(kind, half, e):
    """List of (rise at the wall line, slope) lines and the ridge rise for a given half width."""
    t = e['tan']
    if kind == 'gambrel':
        s1 = math.tan(math.radians(e['k'].get('lower_deg', 62)))
        s2 = math.tan(math.radians(e['k'].get('upper_deg', min(e['pitch'], 30))))
        s2 = min(s2, s1 * 0.6)
        db = min(e['k'].get('break') or min(0.3 * half, 2.6 / s1), 0.8 * half)
        lines = [(0.0, s1), (db * (s1 - s2), s2)]
    elif kind == 'mansard':
        s1 = math.tan(math.radians(e['k'].get('lower_deg', 70)))
        s2 = math.tan(math.radians(e['k'].get('upper_deg', min(e['pitch'], 15))))
        rise = min(e['k'].get('mansard_rise', 2.2), 0.5 * half * s1)
        db = rise / s1
        lines = [(0.0, s1), (db * (s1 - s2), s2)]
    else:
        lines = [(0.0, t)]
    H = min(z + s * half for z, s in lines)
    cap = e['max_rise']
    if H > cap:
        f = cap / H
        lines = [(z * f, s * f) for z, s in lines]
        H = cap
    return lines, H


def _gable_wing(rect, axis, kind, e, over, cap=None):
    """A two sided wing with its ridge along axis (0 = x, 1 = y)."""
    across = (2, 3) if axis == 0 else (0, 1)
    half = ((rect[3] - rect[2]) if axis == 0 else (rect[1] - rect[0])) / 2
    lines, H = _profile(kind, half, e)
    if cap is not None and H > cap:
        lines = [(z * cap / H, s * cap / H) for z, s in lines]
        H = cap
    planes = [_side(rect, sd, e['z'] + z, s) for sd in across for z, s in lines]
    w = _Wing(_rect_poly(rect, over), planes)
    w.rect, w.axis, w.H, w.half = rect, axis, H, half
    w.ridge = (rect[2] + rect[3]) / 2 if axis == 0 else (rect[0] + rect[1]) / 2
    return w


def _saltbox_wing(rect, axis, e, over, back):
    """Front slope at the given pitch, ridge near the front, long shallower slope to the back."""
    fs = 2 if axis == 0 else 0                        # low side of the across axis
    b_hi = back[1 - axis] >= 0                        # is the back on the high coordinate side
    front, rear = (fs, fs + 1) if b_hi else (fs + 1, fs)
    W = (rect[3] - rect[2]) if axis == 0 else (rect[1] - rect[0])
    frac = e['k'].get('frac', 0.38)
    s = e['tan']
    H = min(s * frac * W, e['max_rise'])
    drop = e['k'].get('drop', 0.0)
    w = _Wing(_rect_poly(rect, over), [_side(rect, front, e['z'], H / (frac * W)),
                                       _side(rect, rear, e['z'] - drop, (H + drop) / ((1 - frac) * W))])
    lo, hi = (rect[2], rect[3]) if axis == 0 else (rect[0], rect[1])
    w.rect, w.axis, w.H, w.half = rect, axis, H, W / 2
    w.ridge = lo + frac * W if b_hi else hi - frac * W
    return w


def _ridged_wings(grid, kind, e, axis, back):
    """Gable, gambrel, saltbox: main rectangle first, then wings that run into it."""
    o = e['o']
    cand = grid.maximal()
    main = cand[0]
    ax = axis if axis is not None else (0 if main[1] - main[0] >= main[3] - main[2] else 1)
    over = (o, o, o, o)
    W = [_saltbox_wing(main, ax, e, over, back) if kind == 'saltbox' else _gable_wing(main, ax, kind, e, over)]
    wkind = 'gable' if kind == 'saltbox' else kind
    cells = list(grid.cells())
    for _ in range(80):
        left = _left(cells, [w.rect for w in W])
        left = [c for c in left if _ra(c) > 1e-3]
        if not left:
            break
        L = np.array(left)

        def new_area(q):
            dx = np.minimum(L[:, 1], q[1]) - np.maximum(L[:, 0], q[0])
            dy = np.minimum(L[:, 3], q[3]) - np.maximum(L[:, 2], q[2])
            return float((np.maximum(dx, 0) * np.maximum(dy, 0)).sum())

        # a maximal rectangle that reaches out of an earlier wing, mostly within that wing's face
        best = None
        for r in cand:
            if new_area(r) < 1e-3:
                continue
            for p in W:
                q = p.rect
                for d, sd in ((0, 0), (0, 1), (1, 0), (1, 1)):    # across the attach axis d, on side sd
                    t = 1 - d
                    contact = min(r[2 * t + 1], q[2 * t + 1]) - max(r[2 * t], q[2 * t])
                    if contact < 0.05 or contact < 0.6 * (r[2 * t + 1] - r[2 * t]):
                        continue
                    face = q[2 * d + sd]
                    part = list(r)
                    if sd:
                        part[2 * d] = max(part[2 * d], face)
                        if r[2 * d] > face + 1e-6 or r[2 * d + 1] <= face + 1e-6:
                            continue
                    else:
                        part[2 * d + 1] = min(part[2 * d + 1], face)
                        if r[2 * d + 1] < face - 1e-6 or r[2 * d] >= face - 1e-6:
                            continue
                    new = new_area(part)
                    if new < 1e-3:
                        continue
                    score = new * (1 + min(contact, 20)) * (1 + _ra(q) / 1000)
                    if best is None or score > best[0]:
                        best = (score, p, d, sd, part, r)
        r = best[5] if best else max(cand, key=lambda r: (new_area(r), _ra(r)))
        if best is None:                                          # not reachable from a parent: own gable
            a = 0 if r[1] - r[0] >= r[3] - r[2] else 1
            W.append(_gable_wing(r, a, wkind, e, (o, o, o, o), W[0].H))
            continue
        _, p, d, sd, part, _ = best
        q = p.rect
        face = q[2 * d + sd]
        t = 1 - d
        depth = (part[2 * d + 1] - face) if sd else (face - part[2 * d])
        width = part[2 * t + 1] - part[2 * t]
        on_eave = p.axis == t                                     # parent ridge runs along the joint
        inner = face
        if on_eave:                                               # run the wing back to the parent ridge
            inner = max(r[2 * d], p.ridge) if sd else min(r[2 * d + 1], p.ridge)
        rect = list(part)
        rect[2 * d + (0 if sd else 1)] = inner
        ovr = [o, o, o, o]
        ovr[2 * d + (0 if sd else 1)] = 0.0
        hp = abs(p.ridge - face) if on_eave else p.half
        if on_eave and depth < 0.45 * width and width > 4 and hp > 0.5:   # long shallow addition: lean-to
            sl = min(e['tan'] * 0.5, 0.9 * p.H / (depth + hp))
            outer_rect = list(rect)
            w = _Wing(_rect_poly(rect, ovr), [_side(outer_rect, 2 * d + sd, e['z'], sl)])
            w.rect, w.axis, w.H, w.half, w.ridge = tuple(rect), t, sl * (depth + hp), depth, inner
        else:
            w = _gable_wing(tuple(rect), d, wkind, e, ovr, p.H)
        w.rect = tuple(rect)
        W.append(w)
    return W


def _hipped_wings(grid, kind, e):
    o = e['o']
    cand = grid.maximal()
    if len(cand) > 48:                                            # very busy rings: keep a greedy cover
        cells = list(grid.cells())
        keep = []
        for r in cand:
            if _left(cells, keep):
                before = sum(map(_ra, _left(cells, keep)))
                if before - sum(map(_ra, _left(cells, keep + [r]))) > 1e-3:
                    keep.append(r)
        cand = keep + [r for r in cand if r not in keep][:max(0, 48 - len(keep))]
    R = max(min(r[1] - r[0], r[3] - r[2]) for r in cand) / 2
    lines, _ = _profile(kind, R, e)                               # one profile for all: that is the skeleton
    W = []
    for r in cand:
        planes = [_side(r, sd, e['z'] + z, s) for sd in range(4) for z, s in lines]
        W.append(_Wing(_rect_poly(r, (o, o, o, o)), planes))
    return W


def _convex_wing(P, kind, e):
    """Hip or mansard on any convex ring: one plane profile per edge."""
    Q = _offset(P, e['o'])
    hps = _edges_hp(P)
    cx = sum(p[0] for p in P) / len(P)
    cy = sum(p[1] for p in P) / len(P)
    R = max(0.5, min(a * cx + b * cy + c for a, b, c in hps))
    lines, _ = _profile(kind, R, e)
    return [_Wing(Q, [(s * a, s * b, s * c + e['z'] + z) for a, b, c in hps for z, s in lines])]


# ---------------------------------------------------------------- fitted wings (any outline)

def _max_convex(P, seed, first):
    """Big convex polygon inside P that holds `seed`: cut the bounding box by every wall that reaches into it,
    nearest first. Its walls-on-walls sides lie exactly on P."""
    xs = [p[0] for p in P]
    ys = [p[1] for p in P]
    W = [(min(xs), min(ys)), (max(xs), min(ys)), (max(xs), max(ys)), (min(xs), max(ys))]
    E = list(zip(P, P[1:] + P[:1]))
    order = sorted(range(len(E)), key=lambda i: (i != first, _dist(seed, *E[i])))
    for i in order:
        a, b = E[i]
        lo, hi = 0.0, 1.0                                          # does the wall pass through W's inside?
        for u, v, w in _edges_hp(W):
            da, db = u * a[0] + v * a[1] + w - 1e-4, u * b[0] + v * b[1] + w - 1e-4
            if da < 0 and db < 0:
                lo, hi = 1.0, 0.0
                break
            if da < 0:
                lo = max(lo, da / (da - db))
            elif db < 0:
                hi = min(hi, da / (da - db))
        if hi - lo <= 1e-6:
            continue
        L = math.dist(a, b)
        h = (-(b[1] - a[1]) / L, (b[0] - a[0]) / L)
        h = (h[0], h[1], -h[0] * a[0] - h[1] * a[1])
        if h[0] * seed[0] + h[1] * seed[1] + h[2] < 1e-3:          # seed is behind this wall's line
            t = max(0.0, min(1.0, ((seed[0] - a[0]) * (b[0] - a[0]) + (seed[1] - a[1]) * (b[1] - a[1])) / (L * L)))
            q = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            d = math.dist(seed, q) or 1.0
            h = ((seed[0] - q[0]) / d, (seed[1] - q[1]) / d)
            h = (h[0], h[1], -h[0] * q[0] - h[1] * q[1])
        W = _clip(W, h)
        if len(W) < 3:
            return None
    W = [v for i, v in enumerate(W) if math.dist(v, W[i - 1]) > 0.01]
    return W if len(W) >= 3 and _area(W) > 0.3 else None


def _cover_polys(P):
    """Convex polygons inside P that together cover it (the maximal rectangles, for any outline)."""
    seeds = []
    E = list(zip(P, P[1:] + P[:1]))
    for i, (a, b) in enumerate(E):
        L = math.dist(a, b)
        if L < 0.4:
            continue
        nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
        for f in (0.5, 0.12, 0.88):
            x, y = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
            reach = 30.0                                           # distance to the opposite wall
            for j, (c, d) in enumerate(E):
                den = nx * (d[1] - c[1]) - ny * (d[0] - c[0])
                if j == i or abs(den) < 1e-9:
                    continue
                t = ((c[0] - x) * (d[1] - c[1]) - (c[1] - y) * (d[0] - c[0])) / den
                u = ((c[0] - x) * ny - (c[1] - y) * nx) / den
                if 0.01 < t < reach and -1e-6 <= u <= 1 + 1e-6:
                    reach = t
            seeds.append(((x + nx * reach / 2, y + ny * reach / 2), i))
    found = []
    for seed, i in seeds:
        W = _max_convex(P, seed, i)
        if W:
            found.append(W)
    xs = [p[0] for p in P]
    ys = [p[1] for p in P]
    pts = [(x, y) for x in np.arange(min(xs) + 0.23, max(xs), 0.45) for y in np.arange(min(ys) + 0.19, max(ys), 0.45)
           if _inside(P, x, y)]
    for a, b in E:                                                 # and along every wall: no slivers there
        L = math.dist(a, b)
        n = int(L / 0.25) + 1
        for i in range(n if L > 0.02 else 0):
            t = min(max(i / max(n - 1, 1), 0.012 / L), 1 - 0.012 / L)
            q = (a[0] + (b[0] - a[0]) * t - (b[1] - a[1]) / L * 0.005, a[1] + (b[1] - a[1]) * t + (b[0] - a[0]) / L * 0.005)
            if _inside(P, *q):
                pts.append(q)
    found.sort(key=lambda W: -_area(W))
    Q = np.array(pts, float).reshape(-1, 2)
    uniq = {tuple(sorted((round(x, 2), round(y, 2)) for x, y in W)): W for W in found}
    found = list(uniq.values())
    hit = []
    for W in found:
        h = np.array(_edges_hp(W))
        hit.append((Q @ h[:, :2].T + h[:, 2] >= -1e-6).all(1))
    keep, todo = [], np.ones(len(Q), bool)
    while todo.any() and found:                                    # greedy cover: biggest new ground first
        gain = [int((m & todo).sum()) for m in hit]
        k = max(range(len(found)), key=lambda i: gain[i] + 1e-4 * _area(found[i]))
        if gain[k] == 0:
            break
        keep.append(found.pop(k))
        todo &= ~hit.pop(k)
    left = [tuple(p) for p in Q[todo]]
    if left:                                                       # nooks no seed reached: the plain convex parts
        for W in _convex_parts(P):
            h = _edges_hp(W)
            if any(all(a * x + b * y + c >= -1e-6 for a, b, c in h) for x, y in left):
                keep.append(W)
    return keep


def _fitted_wings(P, kind, e, axis):
    """Roof that meets every wall at the eave. Hipped on all sides; for gable kinds, a wing end that is a whole
    wall running across the wing is left open, which makes a true gable there."""
    polys = _cover_polys(P)
    if not polys:
        return None
    R = 0.5
    for W in polys:
        hps = _edges_hp(W)
        cx = sum(p[0] for p in W) / len(W)
        cy = sum(p[1] for p in W) / len(W)
        R = max(R, min(a * cx + b * cy + c for a, b, c in hps))
    lines, _ = _profile('gable' if kind == 'saltbox' else kind, R, e)
    big = max(range(len(polys)), key=lambda i: _area(polys[i]))
    ends_wanted = kind not in ('hip', 'mansard')
    E = list(zip(P, P[1:] + P[:1]))
    wings = []
    for k, W in enumerate(polys):
        th = _theta(W)
        d = (math.cos(th), math.sin(th))
        ext = lambda v: max(p[0] * v[0] + p[1] * v[1] for p in W) - min(p[0] * v[0] + p[1] * v[1] for p in W)
        if ext((-d[1], d[0])) > ext(d):
            d = (-d[1], d[0])
        if k == big and axis is not None:
            d = (1.0, 0.0) if axis == 0 else (0.0, 1.0)
        planes, gables = [], []
        for p, q in zip(W, W[1:] + W[:1]):
            L = math.dist(p, q)
            if L < 1e-6:
                continue
            a, b, c = -(q[1] - p[1]) / L, (q[0] - p[0]) / L, ((q[1] - p[1]) * p[0] - (q[0] - p[0]) * p[1]) / L
            across = abs((q[0] - p[0]) * d[0] + (q[1] - p[1]) * d[1]) < 0.42 * L
            if ends_wanted and across and 2.2 < L < 16 and any(
                    _dist(p, u, v) < 0.05 and _dist(q, u, v) < 0.05 and L > 0.85 * math.dist(u, v) for u, v in E):
                gables.append((p, q))
                continue
            planes += [(s * a, s * b, s * c + e['z'] + z) for z, s in lines]
        if len(gables) and len(planes) < 2 * len(lines):            # nothing left to slope from both sides
            return _fitted_wings(P, 'hip' if kind != 'gambrel' else 'mansard', e, axis)
        o = e['o']                                                 # overhang: every side moved out, sharp tips cut
        foot = [(min(p[0] for p in W) - o, min(p[1] for p in W) - o), (max(p[0] for p in W) + o, min(p[1] for p in W) - o),
                (max(p[0] for p in W) + o, max(p[1] for p in W) + o), (min(p[0] for p in W) - o, max(p[1] for p in W) + o)]
        for a, b, c in _edges_hp(W):
            foot = _clip(foot, (a, b, c + o))
        w = _Wing(foot, planes)
        w.gables = gables
        wings.append(w)
    return wings


def _wedge(wings, P, e):
    """Wall showing above the eave where there is no gable: (worst rise m, area m2)."""
    worst = area = 0.0
    for a, b in zip(P, P[1:] + P[:1]):
        L = math.dist(a, b)
        if L < 0.15:
            continue
        d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        n = int(L / 0.25) + 1
        for i in range(n):
            t = (i + 0.5) / n
            q = (a[0] + (b[0] - a[0]) * t - d[1] * 0.006, a[1] + (b[1] - a[1]) * t + d[0] * 0.006)
            best = None
            for w in wings:
                z = w.z(*q)
                if z is not None and (best is None or z > best[0]):
                    best = (z, w)
            if best is None or best[0] - e['z'] <= 0.3:
                continue
            z, w = best
            if getattr(w, 'axis', None) is not None and (len(w.planes) == 1 or abs(d[w.axis]) < 0.34):
                continue
            if any(_dist(q, u, v) < 0.05 for u, v in getattr(w, 'gables', ())):
                continue
            worst = max(worst, z - e['z'])
            area += (z - e['z'] - 0.3) * L / n
    return worst, area


# ---------------------------------------------------------------- envelope to polygons

def _visible(wings):
    """[(plane, convex polygon)] of everything seen from above."""
    F = []
    for i, w in enumerate(wings):
        for pi, p in enumerate(w.planes):
            P = list(w.foot)
            for qi, q in enumerate(w.planes):
                if qi == pi:
                    continue
                d = (q[0] - p[0], q[1] - p[1], q[2] - p[2])
                if max(map(abs, d)) < 1e-7:
                    if qi < pi:
                        P = []
                else:
                    P = _clip(P, d)
                if len(P) < 3:
                    break
            if len(P) >= 3 and _area(P) > 1e-4:
                xs = [a[0] for a in P]
                ys = [a[1] for a in P]
                F.append((i, p, P, _edges_hp(P), (min(xs), max(xs), min(ys), max(ys))))
    out = []
    for i, p, P, _, box in F:
        pieces = [P]
        for j, q, Q, hps, bb in F:
            if j == i or bb[0] >= box[1] or bb[1] <= box[0] or bb[2] >= box[3] or bb[3] <= box[2]:
                continue
            d = (q[0] - p[0], q[1] - p[1], q[2] - p[2])
            if max(map(abs, d)) < 1e-7:
                if j > i:
                    continue
                reg = hps
            else:
                reg = hps + [d]
            pieces = _subtract(pieces, reg, bb)
            if not pieces:
                break
        out += [(p, Q) for Q in pieces]
    return out


class _Weld:
    def __init__(s, r=0.003):
        s.r, s.cells, s.pts = r, {}, []

    def __call__(s, p):
        k = (int(p[0] // s.r), int(p[1] // s.r))
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for n in s.cells.get((k[0] + i, k[1] + j), ()):
                    if math.dist(s.pts[n], p) <= s.r:
                        return n
        n = len(s.pts)
        s.pts.append((p[0], p[1]))
        s.cells.setdefault(k, []).append(n)
        return n


def _union(polys):
    """Union outlines of touching convex pieces, or None when it would need a hole."""
    weld = _Weld()
    ids = [[weld(p) for p in P] for P in polys]
    V = np.array(weld.pts)
    edges = {}
    for P in ids:
        for a, b in zip(P, P[1:] + P[:1]):
            if a == b:
                continue
            u = V[b] - V[a]
            L = float(np.hypot(*u))
            u = u / L
            rel = V - V[a]
            t = rel @ u
            off = np.abs(rel[:, 0] * u[1] - rel[:, 1] * u[0])
            on = np.nonzero((off < 0.003) & (t > 0.003) & (t < L - 0.003))[0]
            chain = [a] + [int(n) for n in on[np.argsort(t[on])]] + [b]
            for c, d in zip(chain, chain[1:]):
                if edges.get((d, c), 0):
                    edges[(d, c)] -= 1
                else:
                    edges[(c, d)] = edges.get((c, d), 0) + 1
    nxt = {}
    for (a, b), n in edges.items():
        for _ in range(n):
            nxt.setdefault(a, []).append(b)
    loops = []
    while nxt:
        a = next(iter(nxt))
        loop = [a]
        prev, cur = None, a
        for _ in range(4000):
            out = nxt.get(cur)
            if not out:
                return None
            if prev is None or len(out) == 1:
                b = out[0]
            else:
                back = math.atan2(V[prev][1] - V[cur][1], V[prev][0] - V[cur][0])
                b = min(out, key=lambda n: (back - math.atan2(V[n][1] - V[cur][1], V[n][0] - V[cur][0])) % (2 * math.pi) or 7)
            out.remove(b)
            if not out:
                del nxt[cur]
            if b in loop:                                          # closed a loop (also pinched ones)
                k = loop.index(b)
                loops.append(loop[k:])
                loop = loop[:k + 1]
                if k == 0:
                    break
            else:
                loop.append(b)
            prev, cur = cur, b
        else:
            return None
    out = []
    for loop in loops:
        P = [weld.pts[n] for n in loop]
        i = 0
        while len(P) > 2 and i < len(P):
            a, b, c = P[i - 1], P[i], P[(i + 1) % len(P)]
            L = math.dist(a, c)
            if L > 1e-6 and abs((c[0] - a[0]) * (b[1] - a[1]) - (c[1] - a[1]) * (b[0] - a[0])) / L < 0.002 \
                    and (b[0] - a[0]) * (c[0] - b[0]) + (b[1] - a[1]) * (c[1] - b[1]) > 0:
                P.pop(i)
                i = 0
            else:
                i += 1
        if len(P) < 3:
            continue
        A = _area(P)
        if A < -1e-3:
            return None
        if A > 1e-4:
            out.append(P)
    return out


def _by_plane(pieces):
    weld = _Weld()                                                 # one weld for all planes: no hairline cracks
    groups = {}
    for p, P in pieces:
        P = [weld.pts[weld(v)] for v in P]
        P = [v for i, v in enumerate(P) if v != P[i - 1]]
        if len(P) < 3:
            continue
        groups.setdefault(tuple(round(v, 4) for v in p), (p, []))[1].append(P)
    out = []
    for p, polys in groups.values():
        u = _union(polys) if len(polys) > 1 else polys
        if u is not None and abs(sum(map(_area, u)) - sum(map(_area, polys))) > 0.005:
            u = None                                               # tracing lost something: keep the pieces
        out += [(p, P) for P in (polys if u is None else u)]
    return out


def _poly(m, pts, slot, color):
    """Mesh.poly that survives collinear and concave corners."""
    P = []
    for p in pts:
        if not P or math.dist(p, P[-1]) > 0.002:
            P.append(p)
    if len(P) > 2 and math.dist(P[0], P[-1]) <= 0.002:
        P.pop()
    if len(P) < 3:
        return
    V = np.array(P, float)
    n = np.cross(V, np.roll(V, -1, 0)).sum(0)
    L = np.linalg.norm(n)
    if L < 2e-4:
        return
    if len(P) == 3:
        m.poly(P, slot, color)
        return
    n /= L
    for t in ears(V, n):
        a, b, c = V[list(t)]
        if np.linalg.norm(np.cross(b - a, c - a)) > 2e-5:
            m.poly([a, b, c], slot, color)


def _splits(a, b, segs):
    """Parameters along a-b where any of the segments crosses or ends on it."""
    ax, ay = a
    dx, dy = b[0] - ax, b[1] - ay
    L = math.hypot(dx, dy)
    ts = {0.0, 1.0}
    if len(segs):
        p, q = segs[:, :2], segs[:, 2:]
        for pt in (p, q):
            rx, ry = pt[:, 0] - ax, pt[:, 1] - ay
            t = (rx * dx + ry * dy) / (L * L)
            off = np.abs(rx * dy - ry * dx) / L
            ts.update(t[(off < 0.004) & (t > 0) & (t < 1)].tolist())
        ex, ey = q[:, 0] - p[:, 0], q[:, 1] - p[:, 1]
        den = dx * ey - dy * ex
        ok = np.abs(den) > 1e-9
        rx, ry = p[ok, 0] - ax, p[ok, 1] - ay
        t = (rx * ey[ok] - ry * ex[ok]) / den[ok]
        u = (rx * dy - ry * dx) / den[ok]
        ts.update(t[(u > -1e-6) & (u < 1 + 1e-6) & (t > 0) & (t < 1)].tolist())
    out = [0.0]
    for t in sorted(ts):
        if (t - out[-1]) * L > 0.004:
            out.append(t)
    out[-1] = 1.0
    return out


# ---------------------------------------------------------------- emitting

def _emit(m, wings, P, e, style):
    """P: the real ring in the working frame. style: slots, colours, frame transform."""
    to = style['to']
    slot, color, wslot, wcol, trim, lod = (style[n] for n in ('slot', 'color', 'wslot', 'wcol', 'trim', 'lod'))
    tops = _by_plane(_visible(wings))
    segs = np.array([(*a, *b) for _, Q in tops for a, b in zip(Q, Q[1:] + Q[:1])], float)
    ring_segs = np.array([(*a, *b) for a, b in zip(P, P[1:] + P[:1])], float)
    cuts = np.concatenate([segs, ring_segs])
    planes, boards = [], []
    zf = lambda p, x, y: p[0] * x + p[1] * y + p[2]
    for p, Q in tops:
        pts = [to(x, y, zf(p, x, y) + TH) for x, y in Q]
        planes.append(pts)
        _poly(m, pts, slot, color)
    # edges: fascia and rake boards on the outside, vertical faces where the height jumps
    for p, Q in tops:
        for a, b in zip(Q, Q[1:] + Q[:1]):
            L = math.dist(a, b)
            if L < 0.01:
                continue
            nx, ny = (b[1] - a[1]) / L, -(b[0] - a[0]) / L
            ts = _splits(a, b, cuts)
            sloped = abs(zf(p, *a) - zf(p, *b)) > 0.04 * L
            run = []                                                 # (xy, top, bottom) strip
            kind = None

            def flush():
                nonlocal run, kind
                if run and kind:
                    drop = max(t - bb for _, t, bb in run)
                    if not (lod and drop < 0.3):
                        step, indoors = kind[0] == 'step', kind[1]
                        wall = step and drop > 0.3 and indoors
                        u, v = run[0][0], run[-1][0]
                        mx, my = (u[0] + v[0]) / 2, (u[1] + v[1]) / 2
                        # a step face lying in a wall plane would flicker against the gable wall: nudge it out
                        off = 0.006 if step and any(_dist((mx, my), c, d) < 0.004 for c, d in zip(P, P[1:] + P[:1])) else 0.0
                        run = [((q[0] + nx * off, q[1] + ny * off), t, bb) for q, t, bb in run]
                        low = [to(q[0], q[1], bb) for q, _, bb in run]
                        high = [to(q[0], q[1], t) for q, t, _ in reversed(run)]
                        first = len(m.f)
                        _poly(m, low + high, wslot if wall else 'paint', wcol if wall else trim)
                        if step and drop > TH and not indoors and not lod:
                            # beside a lower roof, under this overhang: the same gap seen from the other side
                            back = [to(q[0], q[1], max(t - TH, bb)) for q, t, bb in run]
                            _poly(m, back + low[::-1], 'paint', trim)
                        if not wall:
                            w = to(mx + nx, my + ny, 0)
                            w0 = to(mx, my, 0)
                            boards.append(dict(faces=(first, len(m.f)), low=low, high=high[::-1], sloped=sloped,
                                               n=(w[0] - w0[0], w[1] - w0[1])))
                run, kind = [], None

            for t0, t1 in zip(ts, ts[1:]):
                q0 = (a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0)
                q1 = (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)
                d = min(0.2, 0.004 / ((t1 - t0) * L))
                s0 = (a[0] + (b[0] - a[0]) * (t0 + (t1 - t0) * d), a[1] + (b[1] - a[1]) * (t0 + (t1 - t0) * d))
                s1 = (a[0] + (b[0] - a[0]) * (t1 - (t1 - t0) * d), a[1] + (b[1] - a[1]) * (t1 - (t1 - t0) * d))
                o0 = _envelope(wings, s0[0] + nx * 0.004, s0[1] + ny * 0.004)
                o1 = _envelope(wings, s1[0] + nx * 0.004, s1[1] + ny * 0.004)
                z0, z1 = zf(p, *q0) + TH, zf(p, *q1) + TH
                if o0 is None or o1 is None:
                    k = ('edge', False)
                    h = RAKE if sloped else TH
                    b0, b1 = z0 - h, z1 - h
                else:
                    # slopes of the neighbour are removed by comparing on the same side points
                    i0 = zf(p, s0[0] + nx * 0.004, s0[1] + ny * 0.004)
                    i1 = zf(p, s1[0] + nx * 0.004, s1[1] + ny * 0.004)
                    g0, g1 = i0 - o0, i1 - o1
                    if max(g0, g1) < 0.012:
                        flush()
                        continue
                    k = ('step', all(_inside(P, q0[0] + (q1[0] - q0[0]) * f - nx * 0.02, q0[1] + (q1[1] - q0[1]) * f - ny * 0.02)
                                     for f in (0.02, 0.5, 0.98)))
                    b0, b1 = z0 - max(g0, 0.0), z1 - max(g1, 0.0)
                if kind and (k != kind or abs(run[-1][2] - b0) > 0.005):
                    flush()
                if not run:
                    run, kind = [(q0, z0, b0)], k
                run.append((q1, z1, b1))
            flush()
    # soffit: the underside outside the walls
    if not lod:
        under = []
        parts = [(Q, _edges_hp(Q)) for Q in _convex_parts(P)]
        for p, Q in tops:
            pieces = _convex_parts(Q) if not _convex(Q) else [Q]
            for R, hps in parts:
                xs = [v[0] for v in R]
                ys = [v[1] for v in R]
                pieces = _subtract(pieces, hps, (min(xs), max(xs), min(ys), max(ys)))
            under += [(p, R) for R in pieces if _area(R) > 0.002]
        for p, Q in _by_plane(under):
            _poly(m, [to(x, y, zf(p, x, y)) for x, y in reversed(Q)], 'paint', trim)
    # walls under the roof: every ring edge from eave_z up to the underside
    ez = e['z']
    for a, b in zip(P, P[1:] + P[:1]):
        L = math.dist(a, b)
        if L < 0.01:
            continue
        ts = _splits(a, b, segs)
        at = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        prof = []
        for t0, t1 in zip(ts, ts[1:]):
            d = (t1 - t0) * min(0.2, 0.004 / ((t1 - t0) * L))
            u, v = t0 + d, t1 - d
            zu, zv = _envelope(wings, *at(u)), _envelope(wings, *at(v))
            if zu is None or zv is None:
                zu = zv = ez
            sl = (zv - zu) / (v - u)
            prof.append((t0, zu - sl * d))
            prof.append((t1, zv + sl * d))
        run = []

        def close():
            nonlocal run
            if len(run) > 1 and max(z for _, z in run) > ez + 0.004:
                pts = [to(*at(run[0][0]), ez), to(*at(run[-1][0]), ez)]
                for t, z in reversed(run):
                    if z > ez + 0.002:
                        pts.append(to(*at(t), z))
                _poly(m, pts, wslot, wcol)
            run = []

        for t, z in prof:
            z = max(z, ez)
            if run and abs(run[-1][0] - t) < 1e-9 and abs(run[-1][1] - z) < 0.004:
                continue
            if len(run) > 1 and abs(run[-1][0] - t) > 1e-9:
                (ta, za), (tb, zb) = run[-2], run[-1]
                if tb - ta > 1e-9 and abs(za + (z - za) * (tb - ta) / (t - ta) - zb) < 0.003:
                    run.pop()
            run.append((t, z))
            if z <= ez + 0.002 and len(run) > 1:                   # back down at eave height: one wall ends
                close()
                run = [(t, z)]
        close()
    ridge = max(z for pl in planes for _, _, z in pl)
    return ridge, planes, boards


def _flat(m, P, eave_z, style, k):
    """Parapet, coping and membrane. P in world coordinates."""
    slot, color, wslot, wcol, trim, lod = (style[n] for n in ('slot', 'color', 'wslot', 'wcol', 'trim', 'lod'))
    A = _area(P)
    h = k.get('parapet', 0.6 if A > 60 else 0.35)
    lip, ch = 0.05, 0.08
    top = eave_z + max(h, ch + 0.1)
    under = top - ch
    n = len(P)

    def ok(Q):
        return _simple(Q) and _area(Q) > 0 and all(
            (Q[(i + 1) % n][0] - Q[i][0]) * (P[(i + 1) % n][0] - P[i][0]) +
            (Q[(i + 1) % n][1] - Q[i][1]) * (P[(i + 1) % n][1] - P[i][1]) > 0 for i in range(n))

    for t in (0.25, 0.12, 0.04, 0.0):
        I, Ci, O = _offset(P, -t), _offset(P, -t - lip), _offset(P, lip)
        if t == 0.0:
            I, Ci = P, P
        if t == 0.0 or (ok(I) and ok(Ci)):
            break
    if not ok(O):
        O = P
    deck = eave_z + 0.05
    if lod:                                                       # far: one double-faced parapet wall
        _poly(m, [(x, y, deck) for x, y in P], 'roof_membrane', color)
        for i in range(n):
            a, b = P[i], P[(i + 1) % n]
            _poly(m, [(*a, eave_z), (*b, eave_z), (*b, top), (*a, top)], wslot, wcol)
            _poly(m, [(*b, deck), (*a, deck), (*a, top), (*b, top)], wslot, wcol)
        return {'ridge_z': top, 'planes': [[(x, y, deck) for x, y in P]], 'kind_used': 'flat',
                'z_at': lambda x, y: deck if _inside(P, x, y) else None}
    _poly(m, [(x, y, deck) for x, y in I], slot if slot.startswith('roof') else 'roof_membrane', color)
    for i in range(n):
        j = (i + 1) % n
        a, b = P[i], P[j]
        _poly(m, [(*a, eave_z), (*b, eave_z), (*b, under), (*a, under)], wslot, wcol)
        _poly(m, [(*I[j], deck), (*I[i], deck), (*I[i], under), (*I[j], under)], wslot, wcol)
        _poly(m, [(*O[i], under), (*O[j], under), (*O[j], top), (*O[i], top)], 'paint', trim)
        _poly(m, [(*O[i], top), (*O[j], top), (*Ci[j], top), (*Ci[i], top)], 'metal', trim)
        if Ci is not I:
            _poly(m, [(*Ci[j], under), (*Ci[i], under), (*Ci[i], top), (*Ci[j], top)], 'paint', trim)
            _poly(m, [(*I[i], under), (*Ci[i], under), (*Ci[j], under), (*I[j], under)], 'paint', trim)
        if O is not P:
            _poly(m, [(*O[i], under), (*a, under), (*b, under), (*O[j], under)], 'paint', trim)
    planes = [[(x, y, deck) for x, y in I]]

    def z_at(x, y):
        return deck if _inside(P, x, y) else None
    return {'ridge_z': top, 'planes': planes, 'kind_used': 'flat', 'z_at': z_at}


def _covers(wings, P):
    """Cheap safety net: sample just inside every edge and every wall corner."""
    for a, b in zip(P, P[1:] + P[:1]):
        L = math.dist(a, b)
        if L < 0.05:
            continue
        nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
        for i in range(int(L) + 2):
            t = min(max(i / (int(L) + 1), 0.01 / L), 1 - 0.01 / L)
            z = _envelope(wings, a[0] + (b[0] - a[0]) * t + nx * 0.01, a[1] + (b[1] - a[1]) * t + ny * 0.01)
            if z is None:
                return False
    return True


def roof(m, ring, kind, eave_z, pitch_deg=35.0, overhang=0.3, slot='roof_asphalt', color='#4b4c52',
         wall_slot='clapboard', wall_color='#dcdccf', axis=None, **k):
    P = _clean(ring)
    style = dict(slot=slot, color=color, wslot=wall_slot, wcol=wall_color, trim=k.get('trim', 'trim'), lod=k.get('lod', 0))
    if len(P) < 3 or _area(P) < 0.5:
        return {'ridge_z': eave_z, 'planes': [], 'kind_used': 'none', 'z_at': lambda x, y: None}
    if kind not in ('gable', 'hip', 'gambrel', 'saltbox', 'mansard', 'shed', 'flat'):
        raise ValueError('roof kind ' + str(kind))
    if kind == 'flat':
        return _flat(m, P, eave_z, style, k)
    pitch = min(max(float(pitch_deg), 5.0), 60.0)
    e = dict(z=float(eave_z), pitch=pitch, tan=math.tan(math.radians(pitch)),
             o=min(max(float(overhang), 0.15), 0.6), k=k,
             max_rise=k.get('max_rise', 3.0 if kind == 'shed' else 6.0))
    back = k.get('back', (0.0, 1.0))
    if axis is not None and not hasattr(axis, '__len__'):
        axis = (math.cos(axis), math.sin(axis))

    skew = 0.0                                                     # share of the perimeter that is really diagonal
    th0 = _theta(P)
    tot = 0.0
    for a, b in zip(P, P[1:] + P[:1]):
        L = math.dist(a, b)
        d = (math.atan2(b[1] - a[1], b[0] - a[0]) - th0) % (math.pi / 2)
        skew += L if min(d, math.pi / 2 - d) > math.radians(20) else 0
        tot += L
    skew /= tot

    def attempt(mode):
        th = th0
        c, s = math.cos(th), math.sin(th)
        fwd = lambda x, y: (x * c + y * s, -x * s + y * c)
        to = lambda u, v, z: (u * c - v * s, u * s + v * c, z)
        Pl = [fwd(*p) for p in P]
        bk = fwd(*back)
        ax = None if axis is None else (0 if abs(fwd(*axis)[0]) >= abs(fwd(*axis)[1]) else 1)
        used = kind
        if mode == 'fit':
            wings = _fitted_wings(Pl, kind, e, ax)
            if wings is None:
                return None
            if kind in ('gable', 'gambrel', 'saltbox'):
                if not any(w.gables for w in wings):
                    used = 'hip'
                elif kind == 'saltbox':
                    used = 'gable'
        elif mode == 'convex':
            wings = _convex_wing(Pl, kind, e)
        else:
            if mode == 'box':
                xs = [p[0] for p in Pl]
                ys = [p[1] for p in Pl]
                C = [(min(xs), min(ys)), (max(xs), min(ys)), (max(xs), max(ys)), (min(xs), max(ys))]
            else:
                C = _rectify(Pl, 0.65 if len(Pl) <= 30 else 1.2)
                if C is None or _area(C) - _area(Pl) > max(0.2 * _area(Pl), 8.0):
                    return None
            grid = _Grid(C)
            if not grid.a.any():
                return None
            if kind in ('hip', 'mansard'):
                wings = _hipped_wings(grid, kind, e)
            elif kind == 'shed':
                along = ax if ax is not None else (0 if grid.x[-1] - grid.x[0] >= grid.y[-1] - grid.y[0] else 1)
                if axis is None and 'back' in k:
                    along = 0 if abs(bk[1]) >= abs(bk[0]) else 1
                d = 1 - along
                hi = bk[d] >= 0
                span = (grid.y[-1] - grid.y[0]) if d == 1 else (grid.x[-1] - grid.x[0])
                sl = min(e['tan'], e['max_rise'] / span)
                box = (grid.x[0], grid.x[-1], grid.y[0], grid.y[-1])
                plane = _side(box, 2 * d + (1 if hi else 0), e['z'], sl)
                over = [e['o']] * 4
                over[2 * d + (0 if hi else 1)] = k.get('high_over', e['o'])
                wings = [_Wing(_rect_poly(r, over), [plane]) for r in grid.maximal()]
            else:
                wings = _ridged_wings(grid, kind, e, ax, bk)
        if not _covers(wings, Pl):
            return None
        rise, area = (0.0, 0.0) if kind == 'shed' else _wedge(wings, Pl, e)
        tmp = type(m)()
        ridge, planes, boards = _emit(tmp, wings, Pl, e, dict(style, to=to))

        def z_at(x, y):
            z = _envelope(wings, *fwd(x, y))
            return None if z is None else z + TH
        r = {'ridge_z': ridge, 'planes': planes, 'kind_used': used, 'z_at': z_at, 'wings': (wings, Pl, e),
             'boards': boards}
        return tmp, r, (rise > 0.45 or area > 0.5, area)

    # the squared-up roof first (clean gables); if it leaves wall standing above the eave, fit the real outline
    modes = ['rect', 'fit']
    if _convex(P) and skew > 0.12 and kind in ('hip', 'mansard'):
        modes = ['convex', 'fit']
    elif kind == 'shed':
        modes = ['rect', 'box']
    best = None
    for mode in modes:
        try:
            got = attempt(mode)
        except Exception as ex:
            print('roof: %s failed on a %d corner ring (%s: %s)' % (mode, len(P), type(ex).__name__, ex))
            got = None
        if got and (best is None or got[2] < best[2]):
            if mode == 'convex' and kind not in ('hip', 'mansard'):
                got[1]['kind_used'] = 'hip'
            best = got
        if best and not best[2][0]:
            break
    if best:
        at = len(m.f)
        m.add(best[0])
        for q in best[1]['boards']:
            q['faces'] = (q['faces'][0] + at, q['faces'][1] + at)
        return best[1]
    return _flat(m, P, eave_z, style, k)
