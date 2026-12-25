"""Tools for laying out what the map leaves open: the bays of a lot, the back of a building, its yard, a paved place. Everything comes from the shape of the ground and the use
of the buildings beside it, with choices drawn from the block's own seed."""
from dt import *
import car
STEP = .25; PITCH = 2.75
# ------------------------------------------------------------------ lots
_near = None
def paved_part(x, y, clip=None, thin=3.2, extra=()):
    """Cells of the paved area around (x, y); thin necks (drives) are left out."""
    b = clip or (x - 75, y - 75, x + 75, y + 75); r0, c0 = max(0, int((b[1] - Y0) * 2)), max(0, int((b[0] - X0) * 2)); r1, c1 = int((b[3] - Y0) * 2), int((b[2] - X0) * 2); k = KIND[r0:r1, c0:c1] == PAVED
    o = ND.binary_opening(np.pad(k, 6), np.hypot(*np.mgrid[-6:7, -6:7]) <= thin * 2 / 2)[6:-6, 6:-6]; l, n = ND.label(o); j, i = int((y - Y0) * 2) - r0, int((x - X0) * 2) - c0
    if not l[j, i]:
        q = np.argwhere(l > 0); d = ((q - (j, i)) ** 2).sum(1); j, i = q[d.argmin()]
    m = l == l[j, i]; m = ND.binary_dilation(m, iterations=2) & k; return m, r0, c0
class Frame:
    """A lot seen square on: u along the rows, v across them, in steps of 0.25 m."""
    def __init__(s, P, m, r0, c0, th):
        q = np.argwhere(m); xs, ys = X0 + (c0 + q[:, 1] + .5) / 2, Y0 + (r0 + q[:, 0] + .5) / 2; s.th = th; s.cx, s.cy = xs.mean(), ys.mean(); f, r = vec(th), vec(th + 90)
        u = (xs - s.cx) * f[0] + (ys - s.cy) * f[1]; v = (xs - s.cx) * r[0] + (ys - s.cy) * r[1]; s.u0, s.v0 = u.min() - 1, v.min() - 1; s.nu, s.nv = int((u.max() + 1 - s.u0) / STEP) + 1, int((v.max() + 1 - s.v0) / STEP) + 1
        U, V = np.meshgrid(s.u0 + (np.arange(s.nu) + .5) * STEP, s.v0 + (np.arange(s.nv) + .5) * STEP); X, Y = s.at(U, V); k = dkind(X, Y); s.k = k; full = np.zeros(KIND.shape, bool); full[r0:r0 + m.shape[0], c0:c0 + m.shape[1]] = m; s.lot = full[cell(X, Y)]
        used = np.zeros_like(s.lot); b = box(X.min(), Y.min(), X.max(), Y.max())
        for G_ in (P.solid, P.zone, P.bayg):
            for g in G_.near(b): g = g.buffer(.2); bb = g.bounds; w = (X > bb[0]) & (X < bb[2]) & (Y > bb[1]) & (Y < bb[3]); used[w] |= shapely.contains_xy(g, X[w], Y[w])
        hard = ND.binary_dilation(k == BUILDING, iterations=2); s.free = s.lot & ~hard; s.used = used; s.drive = np.isin(k, (PAVED, STREET)) & ~used & ~hard
        S = lambda a: np.pad(np.cumsum(np.cumsum(a, 0, dtype=np.int32), 1), ((1, 0), (1, 0))); s.Sf, s.Sd, s.Su = S(s.free), S(s.drive), S(used)
    def at(s, u, v): f, r = vec(s.th), vec(s.th + 90); return s.cx + f[0] * u + r[0] * v, s.cy + f[1] * u + r[1] * v
    def cover(s, S, v, dv, du):
        """Share of the box [u, u+du] x [v, v+dv] that is clear, for every u."""
        a, h, w = int(round(v)), int(round(dv / STEP)), int(round(du / STEP))
        if a < 0 or a + h > s.nv: return None
        return (S[a + h, w:] - S[a, w:] - S[a + h, :-w] + S[a, :-w]) / (h * w)
def _row(F, v, side, l, aisle, pitch, gaps=(), need=.965):
    """Bays [v, v+l] with their aisle on the side `side` (+1: greater v). Returns the start columns of the best phase."""
    b = F.cover(F.Sf, v, l, pitch); w = v + l / STEP if side > 0 else v - aisle / STEP; a = F.cover(F.Sd, w, aisle, pitch)
    if a is None or b is None: return []
    ok = (b > need) & (a > .97) & (F.cover(F.Su, v, l, pitch) == 0)
    for g0, g1 in gaps: ok[max(0, int(g0 - pitch / STEP) + 1):int(g1)] = False
    p = int(round(pitch / STEP)); best = []; i = 0; out = []
    while i < len(ok):                                                         # runs of clear ground, each with its own start
        if ok[i]: out.append(i); i += p
        else: i += 1
    return out
def layout(F, l=5.2, aisle=6.4, gaps=(), parallel=True, deep=(1, 2)):
    """Rows and aisles that hold the most cars (weighted interval scheduling across the lot)."""
    L, A = int(round(l / STEP)), int(round(aisle / STEP)); best = [(0, [])] * (F.nv + 1); mod = {}
    up = [_row(F, v, 1, l, aisle, PITCH, gaps) for v in range(F.nv)]; dn = [_row(F, v, -1, l, aisle, PITCH, gaps) for v in range(F.nv)]; par = [None] * F.nv
    for e in range(1, F.nv + 1):
        c = [best[e - 1]]
        s0 = e - (L + A)
        if s0 >= 0:
            if len(up[s0]) > 1: c.append((best[s0][0] + len(up[s0]) - .4, best[s0][1] + [('up', s0, up[s0])]))
            if s0 + A < F.nv and len(dn[s0 + A]) > 1: c.append((best[s0][0] + len(dn[s0 + A]) - .4, best[s0][1] + [('dn', s0 + A, dn[s0 + A])]))
        s0 = e - (2 * L + A)
        if s0 >= 0:
            a, b = up[s0], dn[s0 + L + A]
            if len(a) > 1 and len(b) > 1: c.append((best[s0][0] + len(a) + len(b) - .4, best[s0][1] + [('up', s0, a), ('dn', s0 + L + A, b)]))
        if parallel:
            for name, dv, sd in (('pu', 0, 1), ('pd', int(3.4 / STEP), -1)):
                s0 = e - int(5.6 / STEP)
                if s0 >= 0:
                    q = _row(F, s0 + dv, sd, 2.2, 3.4, 6.4, gaps)
                    if q: c.append((best[s0][0] + len(q) * .8, best[s0][1] + [(name, s0 + dv, q)]))
        best[e] = max(c, key=lambda t: t[0])
    return best[F.nv]
def bays_of(F, rows, l=5.2):
    out = []
    for n, (t, v, us) in enumerate(rows):
        for u in us:
            if t in ('up', 'dn'): x, y = F.at(F.u0 + u * STEP + PITCH / 2, F.v0 + v * STEP + l / 2); out.append(dict(x=x, y=y, heading=(F.th + (-90 if t == 'up' else 90)) % 360, length=l, width=PITCH, kind='car', row=n, u=u, lot='', block=''))
            else: x, y = F.at(F.u0 + u * STEP + 3.2, F.v0 + v * STEP + 1.1); out.append(dict(x=x, y=y, heading=(F.th + (180 if t == 'pd' else 0)) % 360, length=6.4, width=2.2, kind='parallel', row=n, u=u, lot='', block=''))
    return out
def angles(m, P=None):
    """Directions of the long straight edges of the area."""
    A = {}
    for g in region(m, smooth=.8, tol=.9):
        r = list(g.exterior.coords)
        for a, b in zip(r, r[1:]): h = round(heading(*a, *b) / 3) * 3 % 90; A[h] = A.get(h, 0) + math.dist(a, b)
        r = list(g.minimum_rotated_rectangle.exterior.coords)
        if len(r) > 3: h = round(heading(*r[0], *r[1])) % 90; A[h] = A.get(h, 0) + g.length * .15
    top = sorted(A, key=lambda h: -A[h]); out = []
    for h in top:
        if all(min(abs(h - o), 90 - abs(h - o)) > 5 for o in out): out.append(h)
        if len(out) == 2: break
    return [t for h in out for t in (h, h + 90)]
def solve(P, x, y, clip=None, th=None, l=5.2, aisle=6.4, thin=3.2, tries=6, parallel=True, most=999):
    """The best set of reachable bays for the lot at (x, y): (frame, bays)."""
    m, r0, c0 = paved_part(x, y, clip, thin); C = []; import hashlib, pickle; F0 = Frame(P, m, r0, c0, 0.); key = hashlib.md5(pickle.dumps((F0.free, F0.used, F0.drive, th, l, aisle, thin, tries, parallel, most, [(b['x'], b['y'], b['heading']) for b in P.bays if abs(b['x'] - x) < 160 and abs(b['y'] - y) < 160]))).hexdigest(); fn = f'{D}/out/scene/lot-{key}.pkl'
    if os.path.exists(fn): t, B = pickle.load(open(fn, 'rb')); return (Frame(P, m, r0, c0, t) if t is not None else None), B
    for t in (th if th is not None else angles(m)):
        F = Frame(P, m, r0, c0, t); w = int(7 / STEP); C.append((*layout(F, l, aisle, (), parallel), F))
        q = np.flatnonzero(F.lot.any(0)); 
        if len(q) and q[-1] - q[0] > 60:                                       # with a cross aisle at either end, or in the middle
            for g in ((q[0], q[0] + w), (q[-1] - w, q[-1] + 1), ((q[0] + q[-1] - w) // 2, (q[0] + q[-1] + w) // 2)): C.append((*layout(F, l, aisle, (g,), parallel), F))
    C.sort(key=lambda c: -c[0]); best = (None, [])
    b = (X0 + c0 / 2 - 80, Y0 + r0 / 2 - 80, X0 + (c0 + m.shape[1]) / 2 + 80, Y0 + (r0 + m.shape[0]) / 2 + 80); solids = [g for g in P.solid.near(box(*b)) if g.area > .001]
    for s, rows, F in C[:tries]:
        if s <= len(best[1]): continue
        B = bays_of(F, rows, l); others = [dict(q, row=-1) for q in P.bays if b[0] < q['x'] < b[2] and b[1] < q['y'] < b[3]]; g = list(range(len(B)))
        for _ in range(3):
            bad = {k for k, _w in car.lot(B + others, list(range(len(B))), solids)}
            if not bad: break
            B = [q for k, q in enumerate(B) if k not in bad]
            if not B: break
        if len(B) > len(best[1]): best = (F, B)
        if len(B) >= most: break
    os.makedirs(D + '/out/scene', exist_ok=True); pickle.dump((best[0].th if best[0] else None, best[1]), open(fn, 'wb')); return best
def groups(B, l=5.2):
    """Contiguous bays, in order along the row."""
    out = []; B = sorted(B, key=lambda b: (b['row'], b['u']))
    for b in B:
        if out and out[-1][-1]['row'] == b['row'] and b['u'] - out[-1][-1]['u'] <= (b['width'] if b['kind'] == 'car' else b['length']) / STEP + .5: out[-1].append(b)
        else: out.append([b])
    return out
def draw(P, F, B, lot, wear=.35, park=.6, stops=True, blue=None, tag=None, paint='paint_white', plain=False):
    """Paints the bays. blue: point near which the accessible bays lie; tag: kind of the ordinary ones ('permit', ...)."""
    G_ = groups(B); near = None
    if blue is not None:
        c = [(math.dist(blue, (b['x'], b['y'])), gi, i) for gi, g in enumerate(G_) if g[0]['kind'] == 'car' and len(g) > 2 for i, b in enumerate(g) if i in (0, len(g) - 1)]
        if c: near = min(c)[1:]
    for gi, g in enumerate(G_):
        a, b = g[0], g[-1]
        if a['kind'] == 'parallel':
            hd = a['heading']; fwd = abs((hd - F.th + 180) % 360 - 180) < 90; s, e = (a, b) if fwd else (b, a); P.curbside(*turn(s['x'], s['y'], hd, 0, -3.2), *turn(e['x'], e['y'], hd, 0, 3.2), len(g), park=park, lot=lot, wear=wear, tee=not plain); continue
        h = a['heading']; L = a['length']                                   # P.row wants the noses' line with the bays on its right: walking direction = nose + 90
        rt = vec(h + 90); d = (b['x'] - a['x']) * rt[0] + (b['y'] - a['y']) * rt[1]; s, e = (a, b) if d >= 0 else (b, a); sp = {}
        if near and near[0] == gi:
            i = near[1] if d >= 0 else len(g) - 1 - near[1]; f = 1 if i == 0 else -1; sp = {i: 'accessible', i + f: 'aisle'}
            if len(g) > 9: sp[i + 2 * f] = 'accessible'
        if tag: sp = {**{i: tag for i in range(len(g))}, **sp}
        p0, p1 = turn(s['x'], s['y'], h, -PITCH / 2, L / 2), turn(e['x'], e['y'], h, PITCH / 2, L / 2)
        if plain:
            for q in g: P.bay(q['x'], q['y'], q['heading'], L, PITCH, 'car', car=P.R.random() < park, lot=lot)
        else: P.row(*p0, *p1, len(g), w=PITCH, special=sp, wear=wear * P.R.uniform(.8, 1.25), park=park, lot=lot, stops=stops, paint=paint, l=L)
        for i, k in sp.items():
            if k == 'accessible': q = turn(*p0, h, (i + .5) * PITCH, .45); P.put('sign_access', *q, h + 180, front=True) or P.put('sign_access', *turn(*q, h, 0, .5), h + 180, front=True)
        for q in g: P.keep([turn(q['x'], q['y'], h, u, v) for u, v in ((-1.3, -L / 2 - .1), (1.3, -L / 2 - .1), (1.3, -L / 2 - 5.6), (-1.3, -L / 2 - 5.6))], 'an aisle')
    return G_
def ways(P, m, r0, c0):
    """Where the paved area opens to a street: [(x, y, heading out, width)]."""
    k = KIND[r0:r0 + m.shape[0], c0:c0 + m.shape[1]]; pv = ND.label(k == PAVED)[0]; ids = np.unique(pv[m]); own = np.isin(pv, ids[ids > 0]); e = own & ND.binary_dilation(k == STREET); l, n = ND.label(e, np.ones((3, 3))); out = []
    for i in range(1, n + 1):
        q = np.argwhere(l == i)
        if not 5 <= len(q) <= 60: continue
        y, x = q.mean(0); s = np.argwhere(ND.binary_dilation(l == i, iterations=5) & (k == STREET)).mean(0); out.append((X0 + (c0 + x + .5) / 2, Y0 + (r0 + y + .5) / 2, heading(x, y, s[1], s[0]), len(q) / 2))
    A = shapely.union_all([box(X0 + (c0 + i) / 2, Y0 + (r0 + j) / 2, X0 + (c0 + i + 1) / 2, Y0 + (r0 + j + 1) / 2) for j, i in np.argwhere(m & ~ND.binary_erosion(m))])
    for q, w, h in P.gates:
        if A.distance(Point(q)) < 2.2: out.append((*q, h, w))
    return out
def edges(m, r0, c0, least=3.):
    """The straight pieces of an area's rim, as (x0, y0, x1, y1, heading outwards), and what lies beyond each."""
    out = []
    for g in region(m, r0, c0, .5, .6):
        r = list(shapely.geometry.polygon.orient(g).exterior.coords)
        for a, b in zip(r, r[1:]):
            L = math.dist(a, b)
            if L < least: continue
            h = heading(*a, *b); o = h + 90 if not g.contains(Point(*turn((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, h + 90, 0, .3))) else h - 90
            t = [int(kind(*turn(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, o, 0, 1.0))) for f in np.linspace(.1, .9, 9)]; out.append((*a, *b, o % 360, max(set(t), key=t.count), L))
    return out
def lot(P, x, y, name, use='shared', clip=None, th=None, thin=3.2, blue=None, fence=None, bins=None, trees=.5, lamps=True, sign=True, wear=None, park=.62, stops=None, l=5.2, aisle=6.4, parallel=True, plain=False, arrows=True, most=999, islands=True):
    """Lays out one lot completely. use: public | customers | staff | tenants | church | shared."""
    R = P.R; wear = R.uniform(.2, .55) if wear is None else wear; m, r0, c0 = paved_part(x, y, clip, thin); mark(m, r0, c0); n0 = len(P.lost); P.area(name, 'parking'); tag = 'permit' if use == 'staff' else None
    W = ways(P, m, r0, c0)
    for wx, wy, h, w in W: P.keep([turn(wx, wy, h, a, b) for a, b in ((-w / 2, 1), (w / 2, 1), (w / 2, -6), (-w / 2, -6))], 'a lot entrance')
    F, B = solve(P, x, y, clip, th, l, aisle, thin, parallel=parallel, most=most); near_ = neighbours(P, m, r0, c0); atb = P.here(); B = fit(P, green(P, F, B, islands)) if B else B; G_ = draw(P, F, B, name, wear, park, stops if stops is not None else R.random() < .55, blue, tag, plain=plain) if B else []
    # arrows down the aisles
    if arrows and not plain:
        for g in G_:
            if g[0]['kind'] == 'car' and len(g) >= 5:
                q = g[len(g) // 2]; c = turn(q['x'], q['y'], q['heading'], 0, -l / 2 - 1.7); P.symbol('arrow', *c, (q['heading'] - 90) % 360, 1.05, wear=wear)
    E = edges(m, r0, c0)
    if use == 'public':
        for q in sorted(E, key=lambda e: -e[6])[:4]:
            if P.put('pay_station', *turn((q[0] + q[2]) / 2, (q[1] + q[3]) / 2, q[4], 0, .7), q[4] + 180): break
    n_b = [k for k, q in enumerate(P.bays) if q['lot'] == name and q['block'] == P.block]
    if B and near_ and not all(reach(P, q) for q in near_.values()):                  # it would shut in a neighbour: leave out one row, else all of them
        P.back_to(atb); near_ = {k: v for k, v in near_.items() if reach(P, v)}; full, B, G_, n_b = B, [], [], []
        for g in sorted(groups(full), key=len):
            Q = [b for b in full if b not in g]
            if not Q: break
            G_ = draw(P, F, Q, name, wear, park, False, blue, tag, plain=plain); n_b = [k for k, q in enumerate(P.bays) if q['lot'] == name and q['block'] == P.block]
            if all(reach(P, q) for q in [n_b, *near_.values()]): B = Q; break
            P.back_to(atb); G_, n_b = [], []
        print(f'    {name}: {len(full) - len(B)} of {len(full)} bays left out, they would shut in a neighbour')
    near_ = {k: v for k, v in near_.items() if reach(P, v)}
    def okay(): return all(reach(P, q) for q in [n_b, *near_.values()] if q)
    if B and not reach(P, n_b): print(f'    !! {name}: bays out of reach before anything else is there')
    at0 = P.here()
    # the way out
    for i, (wx, wy, h, w) in enumerate(W):
        if w < 4 or plain: continue
        if use in ('public', 'customers', 'shared'):
            P.symbol('stop_bar', *turn(wx, wy, h, w / 4, -2.0), h, min(3.2, w / 2 - .3), wear=wear); (w > 6 and use != 'shared') and P.words('STOP', *turn(wx, wy, h, w / 4, -4.0), h, .6, wear=wear)
        for sd in (1, -1):
            s = {'public': 'sign_lot', 'customers': 'sign_lot', 'staff': 'sign_permit', 'tenants': 'sign_tow', 'church': 'sign_tow', 'shared': 'sign_tow'}[use]
            if sign and any(P.put(s, *turn(wx, wy, h, sd * (w / 2 + o), -bk), h, front=True) for o in (.7, 1.2) for bk in (1.0, 2.5, 4)): break
    if not okay(): P.back_to(at0)
    at0 = P.here()
    # lamps every twenty-odd metres behind the noses
    lit = []
    if lamps:
        for a, b, c, d, o, k, L in sorted(E, key=lambda e: -e[6]):
            for f in np.arange(.5 / max(1, round(L / 24)), 1, 1 / max(1, round(L / 24))):
                p = turn(a + (c - a) * f, b + (d - b) * f, o, 0, .65)
                if all(math.dist(p, q) > 17 for q in lit) and P.put('lamp_lot', *p, o + 180): lit.append(p)
    if not okay(): P.back_to(at0)
    at0 = P.here()
    # edges: a fence, a rail or trees, one idea per side
    for a, b, c, d, o, k, L in E:
        if k != OPEN or L < 6: continue
        w = R.random(); q0, q1 = turn(a, b, o, 0, .55), turn(c, d, o, 0, .55); hd = heading(*q0, *q1); q0, q1 = turn(*q0, hd, 0, .5), turn(*q1, hd, 0, -.5)
        kind_ = fence if fence else ('fence_link' if w < .16 else 'rail_timber' if w < .34 else 'guardrail' if w < .44 else 'fence_board' if w < .54 else 'fence_slat' if w < .6 else None)
        if kind_ and kind_ != 'none' and L > 7: P.line(kind_, *q0, *q1, side=0 if abs((o - hd - 90 + 180) % 360 - 180) < 90 else 180, swap={2: 'fence_board_worn'} if kind_ == 'fence_board' else None)
        elif R.random() < trees:
            n = max(1, int(L / R.uniform(7, 10)))
            for i in range(n): f = (i + .5) / n; P.put('young_tree', *turn(a + (c - a) * f, b + (d - b) * f, o, 0, R.uniform(1.3, 1.9)), R.uniform(0, 360), jit=.3, scale=R.uniform(.78, 1.15), tree=True)
    if not okay(): P.back_to(at0)
    at0 = P.here()
    dead_corners(P, F, name, bins if bins is not None else (1 if len(B) > 9 else 0), n_b if B else None)
    if not okay(): P.back_to(at0)
    del P.lost[n0:]; print(f'    {name}: {len(B)} bays'); return B, W
def green(P, F, B, on):
    """In the long rows every tenth place or so is a planted island with a tree or a lamp."""
    if not on: return B
    out = []
    for g in groups(B):
        n = len(g) // 10 if g[0]['kind'] == 'car' else 0; cut = {round((i + 1) * len(g) / (n + 1)) - (i % 2) for i in range(n)}
        for i, b in enumerate(g):
            if i not in cut: out.append(b); continue
            q = [turn(b['x'], b['y'], b['heading'], u, v) for u, v in ((-1.2, -1.7), (-.7, -2.25), (.7, -2.25), (1.2, -1.7), (1.2, 2.2), (.8, 2.45), (-.8, 2.45), (-1.2, 2.2))]; lamp = P.R.random() < .45
            if lamp: P.put('lamp_lot_twin', *turn(b['x'], b['y'], b['heading'], 0, 1.2), b['heading'] + 90, clear=False)
            P.island(q, tree=None if lamp else [turn(b['x'], b['y'], b['heading'], 0, .4)], grow=[turn(b['x'], b['y'], b['heading'], .3, -1.3), turn(b['x'], b['y'], b['heading'], -.4, -.5)]); P.solid.add(Polygon(q), 'an island')
    return out
def fit(P, B):
    """Leaves out the bays that the islands have shut off."""
    b = box(min(a['x'] for a in B) - 82, min(a['y'] for a in B) - 82, max(a['x'] for a in B) + 82, max(a['y'] for a in B) + 82); bad = {k for k, _ in car.lot(B + [a for a in P.bays if b.contains(Point(a['x'], a['y']))], list(range(len(B))), [g for g in P.solid.near(b) if g.length < 3.4 or g.area > .15])}
    return [a for k, a in enumerate(B) if k not in bad]
def reach(P, n):
    """Can a car still get into all these bays? (kept in a cache, it is asked often)"""
    import hashlib, pickle; q = [P.bays[k] for k in n]; b = box(min(a['x'] for a in q) - 82, min(a['y'] for a in q) - 82, max(a['x'] for a in q) + 82, max(a['y'] for a in q) + 82); sol = [g for g in P.solid.near(b)]; by = [a for a in P.bays if b.contains(Point(a['x'], a['y']))]; idx = [k for k, a in enumerate(by) if any(a is c for c in q)]
    key = hashlib.md5(pickle.dumps((sorted(g.wkb for g in sol), [(a['x'], a['y'], a['heading']) for a in by], idx))).hexdigest(); fn = f'{D}/out/scene/reach-{key}'
    if os.path.exists(fn): return open(fn).read() == '1'
    # wheel stops do not hinder a car
    low = {round(i[1] * 100) * 7919 + round(i[2] * 100) for i in P.items if i[0] == 'wheel_stop'}; sol = [g for g in sol if round(round(g.centroid.x, 2) * 100) * 7919 + round(round(g.centroid.y, 2) * 100) not in low and not g.area < .4 < g.length / 4.2]
    ok = not car.lot(by, idx, sol); open(fn, 'w').write('1' if ok else '0'); return ok
def neighbours(P, m, r0, c0):
    """Bays of other lots whose way out may lead over this one."""
    q = np.argwhere(m); x0, y0, x1, y1 = X0 + (c0 + q[:, 1].min()) / 2 - 12, Y0 + (r0 + q[:, 0].min()) / 2 - 12, X0 + (c0 + q[:, 1].max()) / 2 + 12, Y0 + (r0 + q[:, 0].max()) / 2 + 12; near = {(b['lot'], b['block']) for b in P.bays if x0 < b['x'] < x1 and y0 < b['y'] < y1 and b['lot'] != 'street'}; out = {}
    for k, b in enumerate(P.bays):
        if (b['lot'], b['block']) in near: out.setdefault((b['lot'], b['block']), []).append(k)
    return {k: v for k, v in out.items() if reach(P, v)}
def dead_corners(P, F, name, bins=1, bays=None):
    """Ground that no bay, aisle or entrance wants: refuse enclosure, hatching, a snow heap, a planted island."""
    R = P.R; todo = ['refuse'] * bins + ['snow', 'island', 'hatch', 'hatch', 'island', 'hatch', 'hatch']
    if F is None: return
    U = np.zeros((F.nv, F.nu), bool); X, Y = F.at(*np.meshgrid(F.u0 + (np.arange(F.nu) + .5) * STEP, F.v0 + (np.arange(F.nv) + .5) * STEP)); b = box(X.min(), Y.min(), X.max(), Y.max())
    for G_ in (P.solid, P.zone, P.bayg):
        for g in G_.near(b): bb = g.bounds; w = (X > bb[0]) & (X < bb[2]) & (Y > bb[1]) & (Y < bb[3]); U[w] |= shapely.contains_xy(g, X[w], Y[w])
    free = F.lot & ~U & ~ND.binary_dilation(F.k == STREET, iterations=20); rim = ND.distance_transform_edt(np.pad(np.isin(F.k, (PAVED, STREET)), 1))[1:-1, 1:-1] * STEP
    for t in todo:
        w, d = dict(refuse=(4.2, 3.4), snow=(3.5, 3), island=(2.4, 4.6), hatch=(2.4, 4.4))[t]; best = None
        for a, b_, turned in ((w, d, 0), (d, w, 1)):
            h, l_ = int(b_ / STEP), int(a / STEP)
            if free.shape[0] <= h or free.shape[1] <= l_: continue
            S = np.pad(np.cumsum(np.cumsum(free, 0, dtype=np.int32), 1), ((1, 0), (1, 0))); c = S[h:, l_:] - S[:-h, l_:] - S[h:, :-l_] + S[:-h, :-l_]; ok = np.argwhere(c >= h * l_ * .985)
            if not len(ok): continue
            r = rim[ok[:, 0] + h // 2, ok[:, 1] + l_ // 2]; i = r.argmin()
            if r[i] < max(a, b_) / 2 + 1.2 and (best is None or r[i] < best[0]): best = (r[i], ok[i], a, b_, turned)
        if best is None: continue
        _, (j, i), a, b_, turned = best; free[j:j + int(b_ / STEP), i:i + int(a / STEP)] = False; cu, cv = F.u0 + (i * STEP) + a / 2, F.v0 + j * STEP + b_ / 2; x, y = F.at(cu, cv)
        # which way is the drivable ground?
        o = max(range(4), key=lambda q: (lambda p: rim[min(F.nv - 1, max(0, int((p[1] - F.v0) / STEP))), min(F.nu - 1, max(0, int((p[0] - F.u0) / STEP)))])((cu + (0, 1, 0, -1)[q] * 4, cv + (-1, 0, 1, 0)[q] * 4))); hd = (F.th + (270, 0, 90, 180)[o]) % 360
        at0 = P.here()
        if t == 'refuse': refuse(P, x, y, hd)
        elif t == 'snow': P.blot('dirt', x, y, 1.6, .8); P.blot('gravel', x, y, .9, .7); [P.put('snow_stake', *turn(x, y, hd, s * 1.7, -1.2), 0) for s in (-1, 1)]; P.put('salt_bin', *turn(x, y, hd, -.4, -1.0), hd, turn_=6)
        elif t == 'island':
            q = [F.at(cu + s * (a / 2 - .25), cv + r_ * (b_ / 2 - .25)) for s, r_ in ((-1, -.6), (-.6, -1), (.6, -1), (1, -.6), (1, .6), (.6, 1), (-.6, 1), (-1, .6))]; P.island(q, tree=[(x, y)] if min(a, b_) > 2.2 else None, grow=[turn(x, y, F.th, .6 * (a > b_), .9 * (a > b_)), turn(x, y, F.th, -.4, -1.1)]); P.solid.add(Polygon(q), 'an island'); P.islands = getattr(P, 'islands', []) + [q]
        else: P.hatch([F.at(cu + s * (a / 2 - .1), cv + r_ * (b_ / 2 - .1)) for s, r_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))], R.choice(('paint_yellow', 'paint_white', 'paint_yellow')), wear=R.uniform(.35, .75)); R.random() < .35 and P.put('cone', *turn(x, y, hd, .5, -.6), 0, turn_=90)
        if bays and len(P.solid.items) > at0[6] and not reach(P, bays): P.back_to(at0)
def refuse(P, x, y, h, kind_=None):
    """A bin store opening towards h, one of several builds."""
    R = P.R; k = kind_ or R.choice(('board', 'block', 'slat', 'open', 'link')); c = R.choice(('#2f5a43', '#35507a', '#6a3b2f', '#3f4d57', '#4b4a35', '#29463a')); d = R.choice(('dumpster', 'dumpster', 'dumpster_open', 'dumpster_small'))
    if k == 'board' and P.put('corral_board', x, y, h, tight=0): P.put(d, *turn(x, y, h, .15, -.1), h, accent=c, tight=-.05, turn_=2)
    elif k == 'block' and P.put('corral_block', x, y, h, tight=0): P.put(d, *turn(x, y, h, -.1, -.1), h, accent=c, tight=-.05, turn_=2)
    else:
        P.put(d, *turn(x, y, h, -.75, -.3), h, accent=c, turn_=5) or P.put(d, x, y, h, accent=c); R.random() < .6 and P.put(R.choice(('grease_drum', 'game/wheeled_bin', 'cardboard')), *turn(x, y, h, 1.25, -.4), h, turn_=8)
        if k in ('slat', 'link'): f = 'fence_slat' if k == 'slat' else 'fence_link'; P.line(f, *turn(x, y, h, -2.1, -1.55), *turn(x, y, h, 2.1, -1.55), side=0)
    P.blot('stain_rust', *turn(x, y, h, .2, 1.6), 1.0, .55); R.random() < .5 and P.blot('stain_grease', *turn(x, y, h, -.4, 1.3), .7, .6); R.random() < .4 and P.put('trash_bags', *turn(x, y, h, 1.2, .8), h, turn_=20)
# ------------------------------------------------------------------ backs
def side_walls(B, least=2.):
    """Outer walls as (x0, y0, x1, y1, heading outwards, length, 'back'|'side'|'front'), longest first within each kind."""
    ring = list(shapely.geometry.polygon.orient(B.poly).exterior.coords); (ax, ay), (bx, by) = B.front; h0 = heading(ax, ay, bx, by); n = h0 + 90 if not B.poly.contains(Point(*turn((ax + bx) / 2, (ay + by) / 2, h0 + 90, 0, .4))) else h0 - 90; out = []; M = []
    for a, b in zip(ring, ring[1:]):                                          # join pieces that are nearly in line
        if M and abs((heading(*M[-1][0], *M[-1][1]) - heading(*a, *b) + 180) % 360 - 180) < 6 and M[-1][1] == a: M[-1] = (M[-1][0], b)
        else: M.append((a, b))
    for a, b in M:
        L = math.dist(a, b)
        if L < least: continue
        h = heading(*a, *b); o = h + 90 if not B.poly.contains(Point(*turn((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, h + 90, 0, .2))) else h - 90; t = abs((o - n + 180) % 360 - 180); out.append((*a, *b, o % 360, L, 'front' if t < 50 else 'back' if t > 130 else 'side'))
    return sorted(out, key=lambda w: ({'back': 0, 'side': 1, 'front': 2}[w[6]], -w[5]))
class Along:
    """Puts things down along a wall one after the other, the way people stand them there."""
    def __init__(s, P, B, w): s.P, s.B, s.w = P, B, w; s.x, s.y = w[0], w[1]; s.h = heading(*w[:4]); s.o = w[4]; s.L = w[5]; s.off = 1.06 if B.protected else .1; s.rt = 1 if abs((s.o - s.h - 90 + 180) % 360 - 180) < 90 else -1
    def at(s, t, d): return turn(*turn(s.x, s.y, s.h, 0, t), s.o, 0, d)
    def put(s, m, t, turn_=3, gap=0, tries=(0, .5, -.5, 1.0, -1.0, 1.7, -1.7, 2.6), face=0, **f):
        M = meta(m); w, d = M['size'][0], M['size'][1]; y = max(-M['lo'][1], M['hi'][1]) if M['kind'] != 'wall' else 0
        for e in tries:
            c = t + e
            if not w / 2 * .8 <= c <= s.L - w / 2 * .8: continue
            n = len(s.P.lost)
            for g in ((0, .3, .8, 1.5) if M['kind'] != 'wall' else (0,)):
                if s.P.put(m, *s.at(c, s.off + M['hi'][1] + .02 + gap + g), s.o + face, turn_=turn_, **f): del s.P.lost[n:]; return c
            del s.P.lost[n:]
        return None
    def wall(s, m, t, z=0, **f):
        """A piece hung on the wall; only where the building is not hand-made."""
        if s.B.protected: return None
        n = len(s.P.lost)
        for e in (0, .7, -.7, 1.4, -1.4, 2.2, -2.2):
            if .6 <= t + e <= s.L - .6 and s.P.put(m, *s.at(t + e, .02), s.o, z, onwall=s.B.id, clear=z < 1.9, **f): del s.P.lost[n:]; return t + e
        del s.P.lost[n:]; return None
    def door(s, t, kind_='service', w=1.1): x, y = s.at(t, 0); s.P.door(x, y, s.o, kind_, w, b=s.B.id); return t
    def free(s, t): return not any(q.hit(Polygon([s.at(t + u, v) for u, v in ((-.7, .1), (.7, .1), (.7, 1.6), (-.7, 1.6))])) for q in (s.P.solid, s.P.bayg))
def trade(B):
    u = B.use.lower(); n = (B.name or '').lower()
    if 'eating' in u or 'restaurant' in n: return 'kitchen'
    if 'discount' in u or 'retail' in u or 'commercial' in u or 'comm bldg' in u: return 'shop'
    if 'bank' in u or 'office' in u or 'funeral' in u: return 'office'
    if 'auto' in u or 'tanks' in u: return 'garage'
    if 'church' in u or 'municp' in u or 'schl' in u or 'us govt' in u or 'municipal' in u or 'char c' in u: return 'civic'
    if 'hotel' in u or 'four to eight' in u or 'more than eight' in u or 'condominium' in u or 'hsg' in u or 'multiple' in u or 'three' in u or 'char r' in u: return 'flats'
    if 'family' in u: return 'house'
    return 'house' if B.poly.area < 260 else 'office'
SETS = dict(
    kitchen=(('grease_bin', 'milk_crates', 'mop_bucket'), ('kegs', 'bread_trays', 'smoke_corner'), ('dumpster_small', 'trash_bags', 'grease_drum'), ('condensers',), ('chairs_stacked', 'pallets')),
    shop=(('cardboard', 'hand_truck'), ('pallets', 'game/crate', 'game/crate'), ('dumpster_small', 'game/wheeled_bin'), ('condensers',), ('smoke_corner', 'pallets_lean'), ('oddments', 'bollard_pipe')),
    office=(('game/wheeled_bin', 'game/wheeled_bin', 'game/wheeled_bin'), ('hvac_pad', 'bollard_pipe'), ('smoke_corner', 'bollard_pipe'), ('salt_bin', 'pedestal')),
    garage=(('tyres', 'tyres', 'oddments'), ('propane_cage', 'bollard_pipe'), ('grease_drum', 'pallets'), ('dumpster_small', 'cardboard'), ('bollard_pipe', 'game/crate')),
    civic=(('hvac_pad', 'bollard_pipe', 'bollard_pipe'), ('salt_bin', 'game/wheeled_bin', 'game/wheeled_bin'), ('game/bench', 'game/planter'), ('transformer_pad',), ('game/bike_rack', 'smoke_corner'), ('planter_long', 'planter_long')),
    flats=(('game/wheeled_bin', 'game/wheeled_bin', 'game/wheeled_bin', 'game/wheeled_bin'), ('game/bike_rack', 'bike_wreck'), ('meter_rack', 'gas_rack'), ('trash_bags', 'cardboard'), ('condensers',), ('chairs_stacked', 'kegs'), ('oddments', 'ladder_flat')),
    house=(('game/wheeled_bin', 'game/wheeled_bin'), ('ladder_flat', 'oddments'), ('condensers',), ('bicycle', 'tarp_heap'), ('planter_long', 'milk_crates'), ('kit/woodpile', 'game/crate'), ('chairs_stacked', 'tyres'), ('tarp_heap', 'hand_truck')))
def back(P, B, n=None, walls=None, use=None):
    """Dresses the walls of a building that face away from its street."""
    R = P.R; use = use or trade(B); W = [w for w in side_walls(B) if w[6] == 'back' and w[5] > 3 or w[6] == 'side' and w[5] > 7]; W = walls or W; sets = list(SETS[use]); R.shuffle(sets); first = True; done = 0; total = sum(w[5] for w in W if w[6] == 'back')
    for w in W:
        A = Along(P, B, w); t = w[5] * R.uniform(.25, .75); out = kind(*A.at(w[5] / 2, 2.0))
        if out == BUILDING or w[6] == 'side' and (done >= 2 and R.random() < .6 or out in (STREET, WALK)): continue
        if first or w[5] > 16 and R.random() < .7:
            if not B.protected:
                k = {'kitchen': 'kitchen', 'house': 'back', 'flats': 'stair'}.get(use, 'service'); z = 0
                t = next((c for c in (t, t + 1.5, t - 1.5, t + 3, t - 3, t + 5, t - 5) if .8 < c < w[5] - .8 and A.free(c)), None); q = A.wall('kit/service_door', t) if t is not None else None; t = t or w[5] / 2
                if q is not None:
                    A.door(q, k); A.wall('wall_lamp', q + .95, 2.15) or A.wall('kit/sconce', q + .95, 2.0); use != 'house' and A.wall('conduit_run', q - 1.5)
                    use == 'kitchen' and A.wall('exhaust_duct', q + 2.5); use in ('house', 'flats') and (A.wall('kit/electric_meter', q + 1.8, 1.3), A.wall('kit/gas_meter', q - 1.6)); t = q
                for c in (.12, w[5] - .12): R.random() < .8 and A.wall('kit/downspout_2st' if (B.floors or 2) > 1.5 else 'kit/downspout_1st', c)
                R.random() < .5 and use != 'office' and A.wall('ac_bracket', w[5] * R.uniform(.15, .85), 2.7); use == 'flats' and (B.floors or 0) >= 3 and w[5] > 9 and A.wall('fire_escape', w[5] * .5)
            first = False
        m = max(1, round(w[5] / (8 if use in ('kitchen', 'shop') else 9.5))) if n is None else n
        for i in range(m):                                                    # one small scene for every eight metres or so
            if not sets: sets = list(SETS[use]); R.shuffle(sets)
            c = (i + R.uniform(.25, .75)) * w[5] / m; ok = 0
            for j, q in enumerate(sets.pop()):
                f = dict(accent=R.choice(('#2f5a43', '#35507a', '#6a3b2f', '#4b4a35', '#7a2f2c', '#3b5b3f', '#8a8d90'))) if q in ('dumpster_small', 'bicycle', 'game/wheeled_bin') else {}
                r = A.put(q, c, turn_=2 if q in ('condensers', 'hvac_pad', 'meter_rack', 'gas_rack', 'transformer_pad', 'game/bike_rack') else 9, **f)
                if r is not None: ok += 1; c = r + meta(q)['size'][0] * .5 + R.uniform(.25, .9)
            done += ok > 0
            if ok and use == 'kitchen': P.blot('stain_grease', *A.at(c, A.off + 1.6), R.uniform(.5, 1.1), .6)
            if ok and use in ('house', 'flats') and kind(*A.at(c, 1.5)) == OPEN and R.random() < .5: P.blot('grass_worn', *A.at(c - 1, 2.4), R.uniform(.8, 1.6), .6)
    return done
def yard(P, B, deep=9):
    """The open ground behind a house: a table, a woodpile, a bit of fence along the line, a tree."""
    R = P.R; W = [w for w in side_walls(B) if w[6] == 'back']
    if not W: return
    A = Along(P, B, W[0]); n0 = len(P.lost); n = 0
    for m, d in R.sample([('picnic_table', 4), ('kit/shed_small', 7), ('young_tree', 6), ('game/cafe_set', 3), ('planter_long', 5), ('tarp_heap', 5), ('kit/woodpile', 6), ('young_tree', 5)], 4):
        for _ in range(6):
            x, y = A.at(R.uniform(.5, max(1, W[0][5] - .5)), d + R.uniform(-.8, 2.5))
            if kind(x, y) == OPEN and P.put(m, x, y, A.o + R.choice((0, 90, 180)), turn_=12, **({'tree': True} if m == 'young_tree' else {})): n += 1; break
    f = R.choice(('fence_picket', 'fence_board', 'fence_link_low', 'fence_picket', None)); d = R.uniform(7, 11); a, b = A.at(-2, d), A.at(W[0][5] + 2, d); q = np.linspace(0, 1, 12)
    if f and all(int(kind(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)) == OPEN for t in q): P.line(f, *a, *b)
    del P.lost[n0:]; return n
DONE = np.zeros(KIND.shape, bool)
def mark(m, r0, c0): DONE[r0:r0 + m.shape[0], c0:c0 + m.shape[1]] |= m
def drive(P, x, y, name='drive', cars=2, clip=None):
    """A house drive: one or two unmarked places at its end, tyre tracks, bins by the edge."""
    R = P.R; m, r0, c0 = paved_part(x, y, clip, 1.5); mark(m, r0, c0); F, B = solve(P, x, y, clip, l=5., aisle=5.6, thin=1.5, tries=3)
    if B: near_ = neighbours(P, m, r0, c0); at0 = P.here(); B = groups(B)[0][:cars]; draw(P, F, B, name, plain=True, park=.7); all(reach(P, q) for q in [[k for k, b in enumerate(P.bays) if b['lot'] == name], *near_.values()]) or P.back_to(at0)
    E = [e for e in edges(m, r0, c0, 2.5) if e[5] == OPEN]; R.shuffle(E); n0 = len(P.lost); n = 0; P.area(name, 'drive')
    for e in E:
        L = e[6]
        for i in range(int(L / 9) + 1):
            f = (i + R.uniform(.3, .7)) / (int(L / 9) + 1); q = R.choice(('game/wheeled_bin', 'bollard_pipe', 'snow_stake', 'weeds_tall', 'bollard_pipe', 'young_tree', 'oddments', 'pallets_lean', 'game/wheeled_bin')); n += bool(P.put(q, *turn(e[0] + (e[2] - e[0]) * f, e[1] + (e[3] - e[1]) * f, e[4], 0, .75), e[4] + 180, turn_=8))
    c = np.argwhere(ND.binary_erosion(m, iterations=2)); 
    if len(c):
        for _ in range(1 + len(c) // 260): j, i = c[R.randrange(len(c))]; P.patch(X0 + (c0 + i) / 2, Y0 + (r0 + j) / 2, F.th if F else 0, R.uniform(1, 1.8), R.uniform(1.4, 3))
    del P.lost[n0:]; return n
_xy = np.meshgrid(X0 + (np.arange(KIND.shape[1]) + .5) / 2, Y0 + (np.arange(KIND.shape[0]) + .5) / 2); EDGE = np.zeros(KIND.shape, bool)
for _r in ROADS:                                                               # asphalt beside a carriageway belongs to the street
    if _r[1] >= 1:
        _g = LineString(list(zip(_r[3][::2], _r[3][1::2]))).buffer(HALF[_r[1]] + 3.4, cap_style=2); _b = _g.bounds; _j0, _i0 = cell(_b[0], _b[1]); _j1, _i1 = cell(_b[2], _b[3]); _w = np.s_[_j0:_j1 + 1, _i0:_i1 + 1]; EDGE[_w] |= shapely.contains_xy(_g, _xy[0][_w], _xy[1][_w])
del _xy
COMMON = shapely.union_all([box(-388, 1626, -331, 1660), box(-388, 1704, -331, 1830), box(-262, 1775, -205, 1816)])
def path(P, x, y, clip=None):
    """An asphalt footpath: lamps on one side, now and then a bench or a bin, worn edges."""
    R = P.R; m, r0, c0 = paved_part(x, y, clip, 1.2); mark(m, r0, c0); E = [e for e in edges(m, r0, c0, 2.5) if e[5] == OPEN]; at = []; seat = []; n0 = len(P.lost); P.area(f'path at {x:.0f}, {y:.0f}', 'path')
    for e in E:
        n = max(1, int(e[6] / 6))
        for i in range(n):
            f = (i + .5) / n; p = turn(e[0] + (e[2] - e[0]) * f, e[1] + (e[3] - e[1]) * f, e[4], 0, .55)
            if all(math.dist(p, q) > 21 for q in at) and P.put('lamp_path', *p, e[4]): at.append(p); continue
            p = turn(*p, e[4], 0, .35)
            if all(math.dist(p, q) > 17 for q in seat) and all(math.dist(p, q) > 3 for q in at) and P.put(R.choice(('game/bench', 'game/bench', 'game/litter_bin', 'picnic_table', 'leaves')), *p, e[4] + 180, turn_=3): seat.append(p)
    del P.lost[n0:]
def rest(P, clip=None, note=True):
    """Whatever is still bare after the hand-drawn part: lots, drives and backs inside the clip."""
    x0, y0, x1, y1 = clip; R = P.R; r0, c0 = int((y0 - Y0) * 2), int((x0 - X0) * 2); k = KIND[r0:int((y1 - Y0) * 2), c0:int((x1 - X0) * 2)] == PAVED; k &= ~EDGE[r0:r0 + k.shape[0], c0:c0 + k.shape[1]]; o = ND.binary_opening(k, np.hypot(*np.mgrid[-3:4, -3:4]) <= 3.2); l, n = ND.label(o); T = []
    for i, s in enumerate(ND.find_objects(l), 1):
        q = l[s] == i; A = q.sum() / 4
        if A < 45: continue
        d = ND.distance_transform_edt(np.pad(q, 1))[1:-1, 1:-1]; j, i_ = np.unravel_index(d.argmax(), d.shape); x, y = X0 + (c0 + s[1].start + i_ + .5) / 2, Y0 + (r0 + s[0].start + j + .5) / 2
        b = box(X0 + (c0 + s[1].start) / 2, Y0 + (r0 + s[0].start) / 2, X0 + (c0 + s[1].stop) / 2, Y0 + (r0 + s[0].stop) / 2); seen = sum(1 for a in P.bays if a['lot'] not in ('street',) and int(kind(a['x'], a['y'])) == PAVED and q[min(q.shape[0] - 1, max(0, int((a['y'] - b.bounds[1]) * 2))), min(q.shape[1] - 1, max(0, int((a['x'] - b.bounds[0]) * 2)))] and b.contains(Point(a['x'], a['y'])))
        w_ = DONE[r0 + s[0].start:r0 + s[0].stop, c0 + s[1].start:c0 + s[1].stop]
        if not seen and (w_ & q).sum() < .3 * q.sum(): T.append((A, x, y, d.max() / 2))
    for A, x, y, w in sorted(T, key=lambda t: -t[0]):
        near = sorted((B.poly.distance(Point(x, y)), B.id) for B in LOCAL if B.poly.distance(Point(x, y)) < 45); B = BUILD[near[0][1]] if near else None; u = trade(B) if B else 'house'; nm = f'lot at {x:.0f}, {y:.0f}'
        if w < 2.6 and A / (w * w) > 22 and u in ('civic', 'flats', 'office', 'kitchen', 'shop') or COMMON.contains(Point(x, y)): path(P, x, y, clip)
        elif A > 260 and w > 3: lot(P, x, y, nm, {'kitchen': 'customers', 'shop': 'customers', 'office': 'customers', 'garage': 'customers', 'civic': 'staff', 'flats': 'tenants', 'house': 'tenants'}[u], clip=clip if A > 900 else None, blue=(B.x, B.y) if u not in ('house', 'flats') else None)
        else: drive(P, x, y, 'drive ' + nm[4:], 3 if A > 150 else 2)
    t = [d['building'] for d in P.doors]
    for B in LOCAL:
        if x0 <= B.x < x1 and y0 <= B.y < y1 and B.poly.area > 30 and B.id not in t and B.id not in getattr(P, 'dressed', set()):
            if B.poly.area < 45: continue
            back(P, B); trade(B) in ('house', 'flats') and B.poly.area < 420 and yard(P, B)
def face(B, h, n=0):
    """The n-th longest wall of a building that faces about heading h."""
    return sorted([w for w in side_walls(B, 1.2) if abs((w[4] - h + 180) % 360 - 180) < 45], key=lambda w: -w[5])[n]
def wall(P, i, h, n=0): return Along(P, BUILD[i], face(BUILD[i], h, n))
def guard(f):
    """What this does must not shut in a lot that could be reached before: then it is undone and left to finish.py, which goes one thing at a time."""
    def g(P, *a, **k):
        at0 = P.here(); done = f(P, *a, **k); new = P.solid.items[at0[6]:]
        if not new or not any(np.isin(int(dkind(q.centroid.x, q.centroid.y)), (PAVED, STREET)) for q, t in new): return done
        z = box(*shapely.union_all([q for q, t in new]).bounds).buffer(16); L = {}
        for n, b in enumerate(P.bays[:at0[2]]):
            if b['lot'] != 'street' and z.contains(Point(b['x'], b['y'])): L.setdefault((b['lot'], b['block']), []).append(n)
        bad = [v for v in L.values() if not reach(P, v)]
        if bad:
            keep = P.here(); full = [list(q) for q in (P.items, P.flats, P.bays, P.doors, P.wires, P.lost)]; sol = [list(q.items) for q in (P.solid, P.zone, P.bayg)]; P.back_to(at0)
            if any(reach(P, v) for v in bad): print(f'    {f.__name__} at ({z.centroid.x:.0f}, {z.centroid.y:.0f}) undone, it shut in a lot'); return done
            for q, v in zip((P.items, P.flats, P.bays, P.doors, P.wires, P.lost), full): q[:] = v                  # it was shut in before: put everything back
            for q, v in zip((P.solid, P.zone, P.bayg), sol): [q.add(*i) for i in v[len(q.items):]]
        return done
    return g
back, yard = guard(back), guard(yard)
