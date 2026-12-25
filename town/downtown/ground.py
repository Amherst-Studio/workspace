"""Clean edges for downtown: town/geo/run.sh py ../downtown/ground.py   Writes out/ground.npz: the areas of walk, asphalt, lawn and street, and the map's cells again to match them.
Everything else here works on these; place.py cuts the lot entrances into them and writes them as `walks`, `lawn` and `fill`. Run it first, once."""
import os, sys
if __name__ == '__main__': os.environ['RAW_GROUND'] = '1'
import time; from edges import *; import dt; from dt import CORE, X0, Y0, D, HALF, ROADS, LOCAL, BUILD, json
OPEN_, BUILDING, STREET_, PAVED_, WALK_ = range(5); PAD = 14
SHOPS = Polygon([(-420, 1385), (-300, 1385), (-262, 1470), (-258, 1590), (-300, 1602), (-398, 1602), (-398, 1735), (-424, 1735), (-424, 1590), (-470, 1590), (-470, 1572), (-424, 1572)])     # here a gap between walk and wall, or walk and curb, is paved
x0, y0, x1, y1 = CORE[0] - PAD, CORE[1] - PAD, CORE[2] + PAD, CORE[3] + PAD; WIN = box(x0, y0, x1, y1); BOX = box(*CORE)
def raster(g):
    n, m = int((y1 - y0) / S), int((x1 - x0) / S); X, Y = np.meshgrid(x0 + (np.arange(m) + .5) * S, y0 + (np.arange(n) + .5) * S); shapely.prepare(g); return shapely.contains_xy(g, X, Y)
def directions():
    seg = []; far_ = []
    for B in LOCAL:
        for a, b in zip(B.ring, B.ring[1:] + B.ring[:1]):
            if math.dist(a, b) > 4: seg.append((LineString([a, b]), 6.0))
    for r in ROADS:
        p = list(zip(r[3][::2], r[3][1::2]))
        for a, b in zip(p, p[1:]):
            if math.dist(a, b) > 3: far_.append((LineString([a, b]), HALF[r[1]] + 8))
    def tree(L):
        T = shapely.STRtree([l for l, _ in L])
        def near(x, y):
            q = Point(x, y); out = []
            for i in T.query(q.buffer(16)):
                l, d = L[i]
                if l.distance(q) < d: (a, b), (c, e) = l.coords; out.append(math.atan2(e - b, c - a))
            return out
        return near
    A, B = tree(seg), tree(far_); return (lambda x, y: B(x, y)), (lambda x, y: B(x, y) + A(x, y))
def main():
    t0 = time.time(); K = dt.RAW; c0, r0 = int((x0 - X0) * 2), int((y0 - Y0) * 2); K = np.kron(K[r0:r0 + int((y1 - y0) * 2), c0:c0 + int((x1 - x0) * 2)], np.ones((2, 2), np.uint8)); road, near = directions()
    B = shapely.union_all([b.poly for b in dt.near_buildings((x0 - 5, y0 - 5, x1 + 5, y1 + 5))], grid_size=.001).intersection(WIN); inB = raster(B) | (K == BUILDING)
    # the curb line: the surveyed streets, straight along their middle line, round at the corners of the blocks
    st = K == STREET_; hid = K == BUILDING; st &= ~hid; st = opened(closed(st, .8), .8); ar = trace(np.pad(st, 1).astype(np.uint8), x0 - S, y0 - S); R = clean_strokes(strokes(ar), road, lambda t, x, y: 4.5 if t > 25 else 14, .5, .75); print('curb lines', len(R), 'moved at most', round(max(r[3] for r in R), 2))
    for r in R:
        if r[3] > .75: print('   curb', r[1], np.round(r[0].mean(0)), len(r[0]), round(r[3], 2))
    F = faces([r[0] for r in R], [], st.astype(np.uint8), x0, y0, WIN); ST = F[1].difference(B, grid_size=.001); ST = shapely.union_all([p for p in polys(ST) if p.area > 20]); inS = raster(ST)
    # lawn, walk and asphalt behind it
    W, P = K == WALK_, (K == PAVED_) | (K == STREET_) & ~inS; hard = W | P | inB | inS; shop = raster(SHOPS)
    gap = (closed(hard, .85) | closed(hard, 1.7) & shop) & ~hard; _, (j, i) = ND.distance_transform_edt(~(W | P), return_indices=True); nearW = ND.distance_transform_edt(~W) * S < 1.6; W = W | gap & (nearW | W[j, i]); P = P | gap & ~W
    lone = lambda m, a: np.isin(ND.label(m)[0], 1 + np.flatnonzero(ND.sum_labels(np.ones_like(m), ND.label(m)[0], range(1, ND.label(m)[1] + 1)) * S * S < a))
    hard = W | P | inB | inS; hole = lone(~hard, 5); W |= hole & nearW; P |= hole & ~nearW
    for M in (W, P):                                                            # long paths a cell wide are paths too
        t = M & ~opened(W | P | inB | inS, .3); la, n = ND.label(t, np.ones((3, 3))); a = ND.sum_labels(t, la, range(1, n + 1)) * S * S; M |= grow(np.isin(la, 1 + np.flatnonzero(a > .9)), .3) & ~(W | P | inB | inS)
    P &= ~(P & ~opened(P | inB | inS | W, .3)); W &= ~(W & ~opened(W | inB | inS | P, .3)); t = W & ~opened(W | inB | inS, .3); P |= t & grow(P & ~t, .6); W &= ~t; t = P & ~opened(P | inB | inS, .6) & grow(W, .6); W |= t; P &= ~t
    all_ = W | P | inB | inS; R, gone, touch = ribbons({WALK: W, PAVED: P}, all_, inB | inS, x0, y0, near)
    if os.environ.get('STOP'): np.savez_compressed(D + '/out/scene/stop.npz', all_=all_, gone=gone, W=W, P=P, o=(x0, y0)); import pickle; pickle.dump((R, touch), open(D + '/out/scene/stop.pkl', 'wb')); return
    W &= ~gone; P &= ~gone; print('narrow walks', {k: (len(v), round(sum(l.length for _, l in v))) for k, v in R.items()}, 'm', round(time.time() - t0, 1), 's')
    fine = grow((W | P) & ~opened(W | P | inB | inS, .55), .8)
    for M in (W, P):                                                            # paths a metre wide on the map become 1.5 m
        M |= grow(M & ~opened(M, .55), .25) & ~(W | P | inB | inS)
    m = lone(W | P, 5); W &= ~m; P &= ~m; m = lone(W, 2.5); P |= m; W &= ~m
    for A_, B_ in ((W, P), (P, W)):                                              # specks of one paving inside the other
        lb, n = ND.label(A_)
        for q, sl in enumerate(ND.find_objects(lb), 1):
            sl = tuple(slice(max(0, t.start - 2), t.stop + 2) for t in sl); m = lb[sl] == q
            if m.sum() * S * S > 9: continue
            e = ND.binary_dilation(m, iterations=2) & ~m
            if (e & B_[sl]).sum() > .3 * e.sum(): A_[sl] &= ~m; B_[sl] |= m
    L = np.where(W, WALK, np.where(P, PAVED, LAWN)).astype(np.uint8); hid = inB | inS; d, (j, i) = ND.distance_transform_edt(hid, return_indices=True); L[hid] = L[j[hid], i[hid]]; L[hid & (d * S > 3.5)] = LAWN
    near_ = hid | (W | P); narrow = grow((W | P) & ~opened(near_, 1.3) | ~near_ & ~opened(~near_, .8), .6); narrow = narrow * .9 + fine * .8; tight = lambda x, y: 1 + narrow[np.clip(((y - y0) / S).astype(int), 0, L.shape[0] - 1), np.clip(((x - x0) / S).astype(int), 0, L.shape[1] - 1)]          # thin paths and thin strips of green are followed closely
    ar = trace(np.pad(L, 1, 'edge'), x0 - S, y0 - S); sk = strokes(ar); R_ = R; R = clean_strokes(sk, near, lambda t, x, y: (1.2 if t > 40 else 3 if t > 22 else 9), .55, tight=tight); print('edges', len(R), 'moved at most', round(max(r[3] for r in R), 2), round(time.time() - t0, 1), 's')
    for r in sorted(R, key=lambda r: -r[3])[:14]: print('   edge', r[1], np.round(r[0].mean(0)), len(r[0]), round(r[3], 2))
    A = faces(hang(R), [('B', B), ('S', ST)], L, x0, y0, WIN)
    for k in (LAWN, WALK, PAVED): A.setdefault(k, Polygon())
    A = slivers(A)
    for k in (WALK, PAVED):                                                    # crumbs
        for p in polys(A[k]):
            if p.area < 3: q = PAVED if k == WALK and p.distance(A[PAVED]) < .01 else LAWN; A[k] = only(A[k].difference(p, grid_size=.001)); A[q] = only(A[q].union(p, grid_size=.001))
    for p in polys(A[LAWN]):
        if p.area < 3: q = WALK if p.distance(A[WALK]) < .01 else PAVED; A[LAWN] = only(A[LAWN].difference(p, grid_size=.001)); A[q] = only(A[q].union(p, grid_size=.001))
    X, Y = np.meshgrid(x0 + (np.arange(L.shape[1]) + .5) * S, y0 + (np.arange(L.shape[0]) + .5) * S); bad = np.zeros(L.shape, bool)
    for k in (LAWN, WALK, PAVED): shapely.prepare(A[k]); bad |= (L == k) & ~hid & ~shapely.contains_xy(A[k], X, Y)
    la, n = ND.label(opened(bad, 1.1)); [print('   LEAK', round((la == q).sum() * S * S), 'm2 of', L[la == q][0], 'at', round(X[la == q].mean()), round(Y[la == q].mean())) for q in range(1, n + 1) if (la == q).sum() * S * S > 8]
    for k, o in ((WALK, PAVED), (PAVED, WALK)):
        z = shapely.union_all([a for a, _ in R_[k]]) if R_[k] else Polygon(); z = safe(shapely.difference, z, shapely.union_all([only(shapely.make_valid(g)) for g in (B, ST, A[o])], grid_size=.001)); A[k] = safe(shapely.union, A[k], z)
    more = reach(touch, A, B, ST); print('led on', {k: len(v) // 2 for k, v in more.items()}); off_ = shapely.union_all([only(shapely.make_valid(g)) for g in (B, ST)], grid_size=.001)
    for k, o in ((WALK, PAVED), (PAVED, WALK)): A[k] = safe(shapely.union, A[k], safe(shapely.difference, shapely.union_all(more.get(k, [Polygon()])), shapely.union(off_, A[o], grid_size=.001)))
    A[LAWN] = safe(shapely.difference, A[LAWN], shapely.union(A[WALK], A[PAVED], grid_size=.001)); print('put in', round(time.time() - t0, 1), 's')
    import pickle; pickle.dump((A, B, ST, touch), open(D + '/out/scene/raw.pkl', 'wb'))
    A = polish_all(A, B, ST)
    rest = WIN.difference(shapely.union_all([B, ST, *A.values()], grid_size=.001)); print('left over', round(rest.area, 2))
    # the cells again, for everything that asks what the ground is at a place
    n, m = int((y1 - y0) * 2), int((x1 - x0) * 2); X, Y = np.meshgrid(x0 + (np.arange(m) + .5) / 2, y0 + (np.arange(n) + .5) / 2); N = np.zeros((n, m), np.uint8)
    for v, k in ((A[WALK], WALK_), (A[PAVED], PAVED_), (ST, STREET_)): shapely.prepare(v); N[shapely.contains_xy(v, X, Y)] = k
    N[dt.RAW[r0:r0 + n, c0:c0 + m] == BUILDING] = BUILDING; K2 = dt.RAW.copy(); K2[r0:r0 + n, c0:c0 + m] = N
    np.savez_compressed(D + '/out/ground.npz', kind=K2, **{n_: np.frombuffer(shapely.to_wkb(v), np.uint8) for n_, v in (('walk', A[WALK]), ('paved', A[PAVED]), ('lawn', A[LAWN]), ('street', ST))}, win=np.array([x0, y0, x1, y1]))
    print({k: round(v.area) for k, v in A.items()}, 'cells changed', int((K2 != dt.RAW).sum()), round(time.time() - t0, 1), 's'); return A, B, ST
def cells(m, r0, c0):
    B = []
    for j in range(m.shape[0]):
        d = np.flatnonzero(np.diff(np.concatenate([[0], m[j].astype(np.int8), [0]])))
        B += [box(X0 + (c0 + a) / 2, Y0 + (r0 + j) / 2, X0 + (c0 + b) / 2, Y0 + (r0 + j + 1) / 2) for a, b in zip(d[::2], d[1::2])]
    return shapely.union_all(B)
def with_mouths(M):
    """The clean areas with the lot entrances cut through walk and verge, their corners flared."""
    A = {WALK: dt.SURF['walk'], PAVED: dt.SURF['paved'], LAWN: dt.SURF['lawn']}; ST = dt.SURF['street']
    if M:
        B = shapely.union_all([b.poly for b in dt.near_buildings(WIN.bounds)], grid_size=.001); off = shapely.union(B, ST); m = shapely.union_all([Polygon(q) for q in M]).difference(off); near = m.buffer(3); road = shapely.union(A[PAVED], ST).intersection(near.buffer(4)).union(m)
        add = only(road.buffer(1.2).buffer(-1.2).intersection(near).union(m).difference(off, grid_size=.001)); A[PAVED] = only(A[PAVED].union(add, grid_size=.001)); A[WALK] = only(A[WALK].difference(add, grid_size=.001)); A[LAWN] = only(A[LAWN].difference(add, grid_size=.001)); far_, w = m.buffer(12), m.buffer(6); A0 = polish(slivers({k: only(g.intersection(far_)) for k, g in A.items()}), only(B.intersection(far_)), only(ST.intersection(far_))); A = {k: safe(shapely.union, safe(shapely.difference, A[k], w), safe(shapely.intersection, A0[k], w)) for k in A}
        A = mend(swept(A), shapely.union(B, ST, grid_size=.001)); A = swept(dict(zip(A, eased(list(A.values()))))); K_ = list(A); q = eased(weld([*A.values(), ST], B), hi=62, cut=.3); ST = q[-1]; A = swept({k: safe(shapely.difference, g, ST) for k, g in zip(K_, q)}); *q, ST = unhook([*A.values(), ST], B, [(-320.9, 1683.3)]); A = dict(zip(A, q))
    return A, ST
def fields(P):
    """P.walks, P.lawn, P.fill for out/downtown.json."""
    A, ST = with_mouths(P.mouths); B = shapely.union_all([b.poly for b in dt.near_buildings(CORE)])
    def whole(p):                                                              # still a simple outline once it is rounded to a millimetre
        q = Polygon(np.round(p.exterior.coords, 3)); return [q] if q.is_valid else [Polygon(np.round(t.exterior.coords, 3)) for t in polys(shapely.make_valid(q)) if t.area > .01]
    for p in polys(BOX.difference(shapely.union_all([only(shapely.make_valid(g)) for g in (B, ST, *A.values())], grid_size=.001))):          # hairlines along walls
        if p.area > .02 and min(p.distance(B), p.distance(ST)) > .01: continue
        z = p.buffer(.01); a, k = max((A[k].intersection(z).area, k) for k in A)
        if a and k: A[k] = safe(shapely.union, A[k], only(p.buffer(.006, join_style=2)))
    r = lambda p: [round(float(v), 3) for c in list(p.exterior.coords)[:-1] for v in c]; P.walks, P.lawn, P.fill = [], [], []
    walls = shapely.union_all([b.poly for b in dt.near_buildings(CORE)]).buffer(.06); curb = shapely.STRtree(C := [LineString(list(zip(f['p'][::2], f['p'][1::2]))).buffer(.2) for f in P.flats if f.get('curb') and f['h'] >= .06])
    for k, name in ((WALK, 'concrete'), (PAVED, 'asphalt')):
        area = A[k].intersection(BOX); wide = shapely.STRtree(polys(area.buffer(-1.6).buffer(1.65)))
        for t in grid(area):
            for p in [q for h in parts(t) for q in whole(h)]:
                e = p.exterior.difference(walls); c = sum(e.intersection(C[i]).length for i in curb.query(p)); up = e.length and c > .2 * e.length; broad = sum(wide.geometries[i].intersection(p).area for i in wide.query(p))
                P.walks.append(dict(m=name, h=0, edge='curb' if up else 'plain', eh=.08 if up else 0, use='drive' if name == 'asphalt' and broad > .4 * p.area else 'walk', p=r(p)))
    r0, c0 = int((CORE[1] - Y0) * 2), int((CORE[0] - X0) * 2); R = dt.RAW[r0:r0 + int((CORE[3] - CORE[1]) * 2), c0:c0 + int((CORE[2] - CORE[0]) * 2)]
    def old(want, area, big):
        g = only(cells(np.isin(R, want), r0, c0).buffer(.02).intersection(area)); g = only(g.buffer(-.26, quad_segs=2).buffer(.3, quad_segs=2)); return [q for p in polys(g) if p.area > big for q in parts(only(only(p.buffer(.6, quad_segs=2).buffer(-.5, quad_segs=2).simplify(.15)).intersection(area).simplify(.03)))]
    G_ = [p for p in old((WALK_, PAVED_, STREET_), A[LAWN].intersection(BOX), .3) if p.area > .2]; P.lawn = [r(p) for p in G_]; P.beds = [r(p) for p in G_ if p.area < 14 and p.boundary.intersection(walls).length > .25 * p.length]
    for a, name in ((A[WALK], 'concrete'), (A[PAVED], 'asphalt'), (ST, 'street')): P.fill += [dict(m=name, p=r(p)) for p in old((OPEN_,) if name != 'street' else (OPEN_, WALK_, PAVED_), a.intersection(BOX), .3) if p.area > .2]
    print(f'ground: {len(P.walks)} pieces of paving, {sum(Polygon(list(zip(w['p'][::2], w['p'][1::2]))).area for w in P.walks):.0f} m2, {len(P.lawn)} old paved pieces now green, {len(P.fill)} green pieces now paved')
if __name__ == '__main__': main()
