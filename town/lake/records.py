"""Every building of the strip -> out/buildings.json, in the form of town/geo/records/buildings.json plus 'roof' (from the laser scan) and 'lake'.   town/geo/run.sh py ../lake/records.py
Outlines are public; no address, owner, use or assessor field is read, so town, style, year, use and name stay empty. Ids are running numbers from north to south, nothing else."""
import sys; from cover import *
def square(p):
    """Outline turned to its own axes and squared: corners within 40 cm of a line go onto it. Returns ring (map metres), angle."""
    r = p.minimum_rotated_rectangle; c = np.array(r.exterior.coords); e = c[1:] - c[:-1]; L = np.hypot(*e.T); a = np.arctan2(*e[L.argmax()][::-1]) % np.pi; o = np.array(p.centroid.coords[0]); R = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]); q = (np.array(p.simplify(.35).exterior.coords)[:-1] - o) @ R.T; g = Polygon(q)
    xs_, ys_ = snap(q[:, 0]), snap(q[:, 1]); B = [box(x0, y0, x1, y1) for x0, x1 in zip(xs_, xs_[1:]) for y0, y1 in zip(ys_, ys_[1:])]; B = [b for b in B if b.intersection(g).area > .5 * b.area]; u = unary_union(B) if B else g.minimum_rotated_rectangle; u = max(polys(u), key=lambda k: k.area); u = Polygon(u.exterior).simplify(.05)
    if u.intersection(g).area < .88 * u.union(g).area: u = box(*g.bounds) if g.area > .8 * box(*g.bounds).area else g
    return u, a, o
def snap(v):
    v = np.sort(v); k = [[v[0]]]
    for t in v[1:]: (k[-1].append(t) if t - k[-1][0] < .55 else k.append([t]))
    return [float(np.mean(t)) for t in k]
def roof(u, pts):
    """Kind, ridge direction, eave and ridge height from the returns inside the outline. pts: local x, y, height over the ground."""
    b = u.bounds; w, d = b[2] - b[0], b[3] - b[1]
    if len(pts) < 25: return None
    m = shapely.contains_xy(u.buffer(-.4), pts[:, 0], pts[:, 1]) & (pts[:, 2] > 1.9) & (pts[:, 2] < 12.5); p = pts[m]
    if len(p) < 20: return None
    # trees over the roof: keep the lowest strong layer of each 1 m square
    k = np.floor(p[:, 0]).astype(int) * 1000 + np.floor(p[:, 1]).astype(int); o = np.lexsort((p[:, 2], k)); k_, s = np.unique(k[o], return_index=True); lo = np.repeat(p[o][s, 2], np.diff(np.r_[s, len(o)])); q = p[o]; q = q[q[:, 2] < lo + .8]; q = q[q[:, 2] > np.percentile(q[:, 2], 5) - .4]; best = None; x, y = (q[:, 0] - (b[0] + b[2]) / 2) / (w / 2), (q[:, 1] - (b[1] + b[3]) / 2) / (d / 2)
    F = dict(gable_x=1 - abs(y), gable_y=1 - abs(x), hip=np.minimum(1, np.minimum(1 - abs(y), (1 - abs(x)) * w / d) if w >= d else np.minimum(1 - abs(x), (1 - abs(y)) * d / w)), shed_x=(1 + x) / 2, shed_X=(1 - x) / 2, shed_y=(1 + y) / 2, shed_Y=(1 - y) / 2, flat=np.zeros(len(q)))
    for n, f in F.items():
        A = np.c_[np.ones(len(q)), f]; wgt = np.ones(len(q))
        for _ in range(6): c = np.linalg.lstsq(A * wgt[:, None], q[:, 2] * wgt, rcond=None)[0]; r = np.abs(q[:, 2] - A @ c); wgt = 1 / np.maximum(r, .12) ** .5
        e = np.mean(np.minimum(r, .9)) + dict(hip=.02, flat=.05).get(n, 0) + (.05 if n[:4] == 'shed' else 0)
        if n != 'flat' and not .25 < c[1] < 6.5: continue
        if best is None or e < best[0]: best = (e, n, c)
    e, n, c = best; return dict(kind=n, eave=round(float(np.clip(c[0], 2.1, 8)), 2), rise=round(float(0 if n == 'flat' else c[1]), 2), fit=round(float(e), 2), points=int(len(q)))
def shift(u, l):
    """How far the roof in the scan stands from the traced outline (roofs lean in aerial pictures): the move, at most 3 m, that fills the outline and empties its rim."""
    h = l[:, 2]; up, dn = (h > 2) & (h < 9.5), h < 1.2; k = up | dn; q, s = l[k, :2], np.where(up[k], 1., -1.); inn, rim = u.buffer(-.25), u.buffer(1.4); best = (-1e9, 0, 0)
    if up.sum() < 15 or k.sum() < 40: return 0., 0.
    for st, c in ((.8, (0, 0)), (.25, None)):
        c = c or best[1:]; r = 3.2 if st == .8 else .75
        for dx in np.arange(-r, r + .01, st):
            for dy in np.arange(-r, r + .01, st):
                x, y = q[:, 0] - c[0] - dx, q[:, 1] - c[1] - dy; i = shapely.contains_xy(inn, x, y); o = shapely.contains_xy(rim, x, y) & ~i; v = s[i].sum() - .7 * s[o].sum() - .012 * len(q) * np.hypot(c[0] + dx, c[1] + dy)
                if v > best[0]: best = (v, c[0] + dx, c[1] + dy)
    return (float(best[1]), float(best[2])) if np.hypot(*best[1:]) < 3.6 else (0., 0.)
def main():
    P = np.load(RAW + '/pts.npy', mmap_mode='r'); g = [p.buffer(0) for p in PUBLIC]; g = [q for p in g for q in polys(p) if q.area > 8 and STRIP.contains(q.centroid)]; keep = []
    for p in sorted(g, key=lambda p: -p.area):
        if all(p.intersection(q).area < .3 * p.area for q in keep): keep.append(p)
    OLD = unary_union([box(i * CELL, j * CELL, (i + 1) * CELL, (j + 1) * CELL) for i, j in core()]); keep.sort(key=lambda p: (not OLD.contains(p.centroid), p.centroid.y)); T = shapely.STRtree([p.buffer(5) for p in keep]); hit = []
    for a in range(0, len(P), 4_000_000):
        q = P[a:a + 4_000_000]; m = np.zeros((H1, W1), bool) if 0 else None; i, j = np.floor(q['x'] - GX).astype(int), np.floor(q['y'] - GY).astype(int); ok = (i >= 0) & (i < W1) & (j >= 0) & (j < H1); ok[ok] = NEARB[j[ok], i[ok]]; k = np.flatnonzero(ok); s, t = T.query(shapely.points(q['x'][k], q['y'][k]), predicate='intersects'); hit.append(np.c_[a + k[s], t])
    J = {}; hit = np.concatenate(hit); o = hit[:, 1]; hit = hit[np.argsort(o, kind='stable')]; cut_ = np.searchsorted(hit[:, 1], np.arange(len(keep) + 1)); Q = P[np.sort(np.unique(hit[:, 0]))]; ix = np.searchsorted(np.unique(hit[:, 0]), hit[:, 0]); X = np.c_[Q['x'], Q['y'], Q['z']][ix]; MV = []; R = []; water = LAKE.boundary
    for n, p in enumerate(keep):
        u, a, c = square(p); q = X[cut_[n]:cut_[n + 1]]; z0 = float(np.median(dem(*np.array(p.exterior.coords).T))); co, si = np.cos(a), np.sin(a); l = np.c_[(q[:, 0] - c[0]) * co + (q[:, 1] - c[1]) * si, -(q[:, 0] - c[0]) * si + (q[:, 1] - c[1]) * co, q[:, 2] + DATUM - z0]; dx, dy = shift(u, l); l[:, 0] -= dx; l[:, 1] -= dy; c = c + (dx * co - dy * si, dx * si + dy * co); MV.append(np.hypot(dx, dy)); r = roof(u, l); ring = np.array(u.exterior.coords)[:-1] @ np.array([[co, si], [-si, co]]); C = np.array(Polygon(ring + c).centroid.coords[0]); ring = ring + c - C; ring[:, 1] *= -1
        if Polygon(ring).exterior.is_ccw is False: ring = ring[::-1]
        if r: 
            t = r['kind']; ax = {'x': (co, -si), 'y': (-si, -co)}; k, d = (t.split('_') + [None])[:2]; r['kind'] = k; w, h = u.bounds[2] - u.bounds[0], u.bounds[3] - u.bounds[1]; d = d or ('x' if w >= h else 'y'); v = np.array(ax[d.lower()]) * (-1 if d.isupper() else 1); r['axis'] = [round(float(v[0]), 3), round(float(v[1]), 3)]
        at = lambda x, y: shapely.affinity.translate(Polygon(ring * [1, -1]), C[0] + x, C[1] + y)
        if at(0, 0).intersection(NOGO).area > .3:                                                       # the lane's or the shore's line is a metre or two off: the house gives way
            G_ = sorted(((np.hypot(x, y), x, y) for x in np.arange(-8, 8.1, .5) for y in np.arange(-8, 8.1, .5))); o_ = unary_union([k for k in keep if k is not p and k.distance(p) < 12]).buffer(.5); m_ = next(((x, y) for _, x, y in G_ if at(x, y).intersection(ROOMY).area < .05 and at(x, y).intersection(o_).area < .1), (0, 0)); C = C + m_; print(f'lw-{n + 1} gives way by', m_)
        road = min(ROADS, key=lambda s: s['l'].distance(p)); near_ = [min((Point(C[0] + (ring[k][0] + ring[(k + 1) % len(ring)][0]) / 2, C[1] - (ring[k][1] + ring[(k + 1) % len(ring)][1]) / 2).distance(road['l']), k) for k in range(len(ring)) if np.hypot(*(ring[k] - ring[(k + 1) % len(ring)])) > 1.6 or len(ring) < 5)]; dl = p.distance(water); area = float(Polygon(ring).area); kind = 'outbuilding' if area < 34 else 'large' if area > 420 else 'house'; e = shapely.ops.nearest_points(p.centroid, water)[1]
        if not STRIP.buffer(-1).contains(at(0, 0)): continue
        R.append(dict(id=f'lw-{n + 1}', town='lake', origin=[round(C[0], 2), round(C[1], 2)], ring=[[round(float(x), 2), round(float(y), 2)] for x, y in ring], holes=[], area=round(area, 1), height=round(r['eave'] + r['rise'], 1) if r else None, stories=None, style=None, year=None, use=None, name=None, kind=kind, front=near_[0][1], street=round(float(p.distance(road['l'])), 1), decks=[], porches=[], stairs=[], game=[], protected=None, roof=r, lake=[round(dl, 1), round(float(np.degrees(np.arctan2(e.x - C[0], -(e.y - C[1])))) % 360, 1)] if dl < 130 else None))
    json.dump(R, open(OUT + '/buildings.json', 'w'), separators=(',', ':')); from collections import Counter; print(len(R), Counter(r['kind'] for r in R), 'with a scanned roof', sum(bool(r['roof']) for r in R), Counter(r['roof']['kind'] for r in R if r['roof'])); print('moved by', np.percentile(MV, [25, 50, 75, 95]).round(2)); print('fit', np.percentile([r['roof']['fit'] for r in R if r['roof']], [25, 50, 75, 95]), 'corners', Counter(len(r['ring']) for r in R), 'heights', np.percentile([r['height'] for r in R if r['height'] and r['kind'] == 'house'], [5, 25, 50, 75, 95]))
NOGO = ALLROAD.union(LAKE); ROOMY = ALLROAD.buffer(1.2).union(LAKE.buffer(.4)); import shapely.affinity
NEARB = m1([b.buffer(6) for b in PUBLIC])
if __name__ == '__main__': main()
