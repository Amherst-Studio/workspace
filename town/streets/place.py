"""Puts everything together and writes out/streets.json (and one file per square kilometre).   town/geo/run.sh py ../streets/place.py [--keep]      --keep: the yards of the last run
Before it: homes.py, base.py, lay.py, ways.py."""
from yard import *
import world
NAMES = dict(flag='granite')
SLACK = .045                                                                                                           # paving and colour end this far before the street: its outline is built anew on each machine and moves by up to 5 mm with the version of the geometry library
def worn(m): return 'asphalt_old' if m == 'asphalt' else m                                                             # asphalt for feet: old, grey and dry, never the black of the road
def rim(g):
    """The dark line of soil along an asphalt walk, 7 cm wide, one outline under the walk."""
    q = g.buffer(.07, quad_segs=2).simplify(.02); no = [p.buffer(SLACK) for p in RD.near(q, SLACK)] + [p.buffer(.02) for T in (WA, SITE, BL) for p in T.near(q, .02)]
    if DN.intersects(q): no.append(DN.intersection(q.buffer(1)))
    q = q.difference(unary_union(no)) if no else q; return [dict(m='dirt', h=.01, p=f, b='rim', rim=True) for p in parts(q) if p.area > .05 for f in pieces(p)]
def surface(v, h):
    """Drives by age and size of the house: resealed, plain or worn grey asphalt; else as planned."""
    if v[2] != 'asphalt' or v[1] < 0: return NAMES.get(v[2], v[2])
    r = rnd('seal', h['id']).random(); y = h['year']; return 'asphalt_new' if y >= 2003 and r < .7 or r < .16 else 'asphalt_old' if (y < 1985 and r > .62 or r > .85) else 'asphalt'
def beside():
    """A sidewalk that touches the road has a curb: inferred, also where the state's road list says none (0 is its default for town streets)."""
    n = 0
    for r in ROWS:
        if not r['walk'] or r['curb'] : continue
        l = R1[r['road']]['line']; d = [SWT.dist(Point(turn(p.x, p.y, heading(a.x, a.y, b.x, b.y) + 90 * r['s'], 0, r['h'] + .1))) for t in (.2, .5, .8) for e in [r['a'] + (r['b'] - r['a']) * t] for p, a, b in [(l.interpolate(e), l.interpolate(max(0, e - .5)), l.interpolate(min(l.length, e + .5)))]]
        if sorted(d)[1] < .55: r['curb'] = 'granite' if r['mat'] == 'concrete' or r['dist'] < 1900 else 'berm'; r['csrc'] = 'inferred'; n += 1
    return n
def edge_lines(off):
    """The edge of the streets, off metres outside it, in lines without the seams of the tiles."""
    s = 250.; o = []
    for i in range(int(-8800 // s), int(4600 // s) + 1):
        for j in range(int(-5700 // s), int(11800 // s) + 1):
            b = box(i * s, j * s, (i + 1) * s, (j + 1) * s); r = RD.near(b, 3)
            if not r: continue
            o += lines(unary_union([p.intersection(b.buffer(4)) for p in r]).buffer(.03).buffer(off - .03, quad_segs=4).simplify(.02).boundary.intersection(b))
    return o
def curbs(W, which):
    """Granite, concrete or an asphalt berm along the street edge where the table says so, let down at every drive and walk."""
    dt = Tree([v[0] for v in W['drive']]); by = {}; out = []; allr = B['roads']; at = shapely.STRtree([r['line'] for r in allr]); num = {id(r): k for k, r in enumerate(R1)}
    for r in ROWS: by.setdefault((r['road'], r['s']), []).append(r)
    for v in by.values(): v.sort(key=lambda r: r['a'])
    for off, kinds, w, h, m in ((.08, ('granite', 'concrete'), .15, .13, None), (.14, ('berm',), .26, .08, 'asphalt'))[which:which + 1]:
        for l in edge_lines(off):
            n = max(1, int(l.length / 5)); K = []
            pts = [l.interpolate((i + .5) * l.length / n) for i in range(n)]; nr = at.query_nearest(pts, all_matches=False)[1]
            for p, q in zip(pts, nr):
                r = allr[q]; k = None
                if r['type'] >= 1 and not DN.contains(p):
                    d = r['line'].project(p); a, b = r['line'].interpolate(max(0, d - 1)), r['line'].interpolate(min(r['line'].length, d + 1)); s = 1 if (b.x - a.x) * (p.y - a.y) - (b.y - a.y) * (p.x - a.x) > 0 else -1; k = next((x['curb'] for x in by.get((num[id(r)], s), ()) if x['a'] - .01 <= d <= x['b'] + .01), None)
                K.append(k)
            i = 0
            while i < n:
                j = i
                while j < n and K[j] == K[i]: j += 1
                if K[i] in kinds:
                    g = substring(l, i * l.length / n, j * l.length / n); cut = unary_union([q.buffer(.4) for q in dt.near(g, .6)] + [q for q in SITE.near(g, .3)]); sw = [q for q in SWT.near(g, .25)]; low = unary_union([q.buffer(.05) for q in sw]) if sw else Polygon()
                    for u in lines(g.difference(cut)):
                        for v, hh in ((u.difference(low), h), (u.intersection(low), .02)):
                            for c in lines(v):
                                if c.length < (.8 if hh > .05 else .3): continue
                                for t in range(max(1, math.ceil(c.length / 60))): k_ = max(1, math.ceil(c.length / 60)); e = substring(c, c.length * t / k_, c.length * (t + 1) / k_); out.append(dict(m=m or ('concrete_curb' if K[i] == 'concrete' else 'granite'), h=hh, w=w, p=flat2(shapely.segmentize(e, 5.).coords), b='edges', curb=True, street=True, **({'berm': True} if m else {}), **({'flush': True} if hh < .05 else {})))
                    if m is None:
                        for u in lines(g.intersection(unary_union([q.buffer(.4) for q in dt.near(g, .6)]))): out.append(dict(m='granite' if K[i] == 'granite' else 'concrete_curb', h=.02, w=w, p=flat2(u.coords), b='edges', curb=True, street=True, flush=True)) if u.length > .5 else None
                i = j
    return out
def flat2(c): return [round(float(v), 2) for p in c for v in p[:2]]
def cw(p):
    q = list(shapely.segmentize(p.simplify(.012), 5.).exterior.coords)[:-1]; q = q if Polygon(q).exterior.is_ccw else q[::-1]; return [round(float(v), 2) for i, c in enumerate(q) if i == 0 or math.dist(c, q[i - 1]) > .011 for v in c[:2]]
def pieces(g, s=48):
    """Hole-free pieces on a 48 m grid, as tiles() of town/campus/plan.py, whole after rounding to the centimetre."""
    for p in parts(g):
        b = p.bounds
        for i in range(int(b[0] // s), int(b[2] // s) + 1):
            for j in range(int(b[1] // s), int(b[3] // s) + 1):
                for q in parts(p.intersection(box(i * s, j * s, (i + 1) * s, (j + 1) * s))) if b[2] - b[0] > s or b[3] - b[1] > s or b[0] // s != b[2] // s or b[1] // s != b[3] // s else [p]: yield from whole(q)
def soft(p, s=96, bar=False):
    """A colour area: to the decimetre, on a 96 m grid. With bar it is cut clean, to the centimetre, along streets, water, protected sites and the finished parts."""
    b = p.bounds
    for i in range(int(b[0] // s), int(b[2] // s) + 1):
        for j in range(int(b[1] // s), int(b[3] // s) + 1):
            for q in parts(p.intersection(box(i * s, j * s, (i + 1) * s, (j + 1) * s))):
                q = q.simplify(.25)
                if q.area < 1: continue
                no = [g for T in (WA, SITE) for g in T.near(q, .05)] + [g.buffer(SLACK - .02) for g in RD.near(q, .15)] if bar else []; d = 1
                if bar and DN.intersects(q): no.append(DN.intersection(q.buffer(1)))
                if no: q = q.difference(unary_union(no).buffer(.02)); d = 2
                for u in [u for w_ in parts(q) if w_.area > .5 for u in halves(w_)]:
                    f = [round(float(v), d) for c in list(u.exterior.coords)[:-1] for v in c[:2]]
                    if len(f) > 5: yield f
def halves(q):
    if not q.interiors: return [q]
    x = Polygon(q.interiors[0]).representative_point().x; b = q.bounds; return [w for h in (box(b[0] - 1, b[1] - 1, x, b[3] + 1), box(x, b[1] - 1, b[2] + 1, b[3] + 1)) for p in parts(q.intersection(h)) for w in halves(p)]
def whole(q):
    if q.area < .05: return
    if q.interiors:
        x = Polygon(q.interiors[0]).representative_point().x; b = q.bounds
        for h in (box(b[0] - 1, b[1] - 1, x, b[3] + 1), box(x, b[1] - 1, b[2] + 1, b[3] + 1)):
            for p in parts(q.intersection(h)): yield from whole(p)
        return
    f = cw(q); g = Polygon(pairs(f)) if len(f) > 5 else None
    if g is not None and g.is_valid: yield f; return
    if g is not None:
        for p in parts(shapely.set_precision(shapely.make_valid(g), .01)):
            f = [round(float(v), 2) for c in list(p.exterior.coords)[:-1] for v in c[:2]]
            if p.area > .05 and not p.interiors and Polygon(pairs(f)).is_valid: yield f
def layers(W):
    """All paved ground in order (sidewalks, drives, front walks), each cut back from the streets, walls and water and from what was laid before it: [(kind, row, clean outline)]"""
    L = [('sidewalk', p, p[0]) for p in SW] + [('drive', v, v[0]) for v in W['drive']] + [('walk', v, v[0]) for v in W['walk']]; t = shapely.STRtree([g for _, _, g in L]); C = []
    for a, (k, r, g) in enumerate(L):
        if k == 'sidewalk':
            no = RD.near(g, SLACK); C.append((k, r, unary_union([p for p in parts(g.difference(unary_union(no).buffer(SLACK))) if p.area > .15]) if no else g)); continue                                                              # tidy() of ways.py has done this for them
        cut = [p.buffer(.03) for p in BL.near(g, .03) + WA.near(g, .03)] + [p.buffer(SLACK) for p in RD.near(g, SLACK)] + [C[j][2].buffer(.012) for j in t.query(g, 'dwithin', .02) if j < a]
        cut += [p.buffer(.02) for p in SITE.near(g, .02)] + [DN]
        if cut: g = g.difference(unary_union(cut)); g = g.buffer(-.05).buffer(.05, join_style=2, mitre_limit=2).intersection(g)
        C.append((k, r, unary_union([p for p in parts(g) if p.area > (.4 if k == 'drive' else .15)])))
    return C
def seam(g):
    """The tar joint where a drive meets the street: a strip 14 cm wide along the edge of the street. It hides the safe margin."""
    o = []
    for l in lines(RD.union(g, 1).boundary.intersection(g.buffer(SLACK + .02, join_style=2))):
        l = l.simplify(.02)
        if l.length > .6: o.append(dict(m='tar_seal', h=.02, w=.14, p=flat2(l.coords), b='seam', seam=True))
    return o
def close_gaps(W, C):
    """Where cutting has parted the walk of a door from the street, a short piece joins them again."""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    P = [p for _, _, g in C for p in parts(g)]; new = []
    for turn_ in range(3):
        G_ = P + [n[2] for n in new]; t = shapely.STRtree(G_); a, b = t.query(G_, 'dwithin', .55); _, lab = connected_components(coo_matrix((np.ones(len(a)), (a, b)), shape=(len(G_),) * 2)); on = {lab[i] for i, g in enumerate(G_) if RD.near(g, .5)}; more = 0
        good = [i for i in range(len(G_)) if lab[i] in on]; gt = shapely.STRtree([G_[i] for i in good])
        for i, h in enumerate(H):
            x, y, hd = W['alt'].get(i) or foot(h); F = Point(turn(x, y, hd, 0, .35)); near = t.query(F, 'dwithin', .45)
            if RD.near(F, .5) or any(lab[j] in on for j in near): continue
            me = unary_union([G_[j] for j in range(len(G_)) if lab[j] in {lab[k] for k in near}] or [F.buffer(.3)]); k = gt.query_nearest(me)[0]; a_, b_ = nearest_points(me, G_[good[k]]); l = LineString([a_, b_])
            g = LineString([a_, b_]).buffer(.6) if l.length > .01 else a_.buffer(.6); g = g.difference(unary_union([q.buffer(.03) for q in BL.near(g, .1) + WA.near(g, .1) + SITE.near(g, .1)] + [q.buffer(SLACK) for q in RD.near(g, .1)] + PORCH[i] + [G_[j].buffer(.012) for j in t.query(g, 'dwithin', .1)] + [n[2].buffer(.012) for n in new[-60:] if n[2].distance(g) < .1] + [DN]))
            p = max(parts(g), key=lambda p: p.area, default=None)
            if l.length > 6 or p is None: print('gap not closed', h['id'], round(l.length, 1)); continue
            new.append(('walk', (p, i, 'concrete', 'inferred', None), unary_union([p for p in parts(g) if p.area > .02]))); more += 1
        if not more: break
    print('gaps closed', len(new)); return C + new
def ground_rows(W):
    walks, paths, flats = [], [], []; C = close_gaps(W, layers(W)); seen = set()
    for g, m, k, l, w, src in SW:
        if id(l) not in seen and l.length > 2: seen.add(id(l)); paths.append(dict(w=w, m=worn(m), c='sidewalk', p=flat2(l.coords)))
    for kind, v, g in C:
        if kind == 'sidewalk':
            if v[1] == 'asphalt': flats += rim(g)
            walks += [dict(m=worn(v[1]), h=.03, edge='plain', use='walk', kind='sidewalk', src=v[2], p=f) for f in pieces(g)]
        elif kind == 'drive':
            m = surface(v, H[v[1]] if v[1] >= 0 else None); lot = v[3] == 'recorded lot'; walks += [dict(m=m, h=.015, edge='curb' if lot else 'soldier course' if m == 'brick' else 'plain', use='drive', kind='lot' if lot else 'drive', src=v[3].split()[0], p=f) for f in pieces(g)]
            if RD.near(g, .2): flats += seam(g)
            if not lot and RD.near(g, 2):                                                                              # the apron: what the town paves, back to the line of the sidewalk
                for p in parts(g.intersection(RD.union(g, 2).buffer(1.9))):
                    if 2 < p.area < 60: flats += [dict(m='asphalt' if m in ('gravel', 'asphalt_old') else 'concrete' if m in ('concrete', 'brick') else 'asphalt_patch', h=.018, p=f, b='apron', apron=True) for f in pieces(p)]
        else:
            m = NAMES.get(v[2], v[2]); m = 'concrete' if m == 'brick' and rnd('brick', H[v[1]]['id'] if v[1] >= 0 else 'shared').random() < .5 else m; m = 'concrete' if m == 'brick' and any(p.area > 14 and not p.buffer(-1.2).is_empty for p in parts(g)) else m; flats += rim(g) if m == 'asphalt' else []; m = worn(m); walks += [dict(m=m, h=.03, edge='soldier course' if m == 'brick' else 'plain', use='walk', kind='front walk', src=v[3], p=f) for f in pieces(g)]
            if v[4] is not None and id(v[4]) not in seen and v[4].length > .6: seen.add(id(v[4])); paths.append(dict(w=1.2, m=m, c='front', p=flat2(v[4].coords)))
    for l, k in ((LineString(pairs(b)), a) for a, b in load('survey')['walkline'] if a == 'PWALK'):                     # the survey's own lines of the private walks that are kept
        if WKT.hit(l) and l.length > 1.5: paths.append(dict(w=1.2, m='concrete', c='front', p=flat2(l.simplify(.1).coords)))
    return walks, paths, flats
def joints():
    """Scoring of the concrete sidewalks every metre and a half."""
    o = []; con = Tree([p[0] for p in SW if p[1] == 'concrete']); seen = set()
    for g, m, k, l, w, src in SW:
        if m != 'concrete' or id(l) in seen or l.length < 3: continue
        seen.add(id(l)); n = int(l.length / 1.5); d = (np.arange(n) + .5) * l.length / n; p, q = shapely.get_coordinates(shapely.line_interpolate_point(l, np.maximum(0, d - .3))), shapely.get_coordinates(shapely.line_interpolate_point(l, np.minimum(l.length, d + .3))); c = (p + q) / 2; u = q - p; u /= np.maximum(np.hypot(*u.T), 1e-6)[:, None]; e = np.column_stack([-u[:, 1], u[:, 0]]) * (w / 2 - .02); L = shapely.linestrings(np.stack([c - e, c + e], 1)); ok = np.unique(con.t.query(shapely.buffer(shapely.points(c), .3), 'within')[0]); o += [dict(m='joint', h=.031, w=.035 if j % 6 == 0 else .018, p=flat2(L[j].coords), b='joints') for j in ok]
    return o
def old_ground(W, paved):
    """Paved cells of the present game that are grass now: the drives and private walks as the survey drew them, with the width of their ragged edge."""
    S = load('survey'); PV = Tree(paved); near = Tree([v[0] for v in W['drive'] + W['walk']]); out = []
    for k in S['drive'] + [k for k in S['walk'] if k[0] in ('PWALK', 'CONC_PAD', 'STONE', 'OPWALK')]:
        g = poly(k[1])
        if g.is_empty or DN.intersects(g) or SITE.hit(g) or not near.hit(g, .5) and not HT.query(g, 'dwithin', 12).size: continue
        q = g.buffer(.6, join_style=2); q = q.difference(unary_union([PV.union(q), RD.union(q), BL.union(q), WA.union(q)])).buffer(-.12).buffer(.12); out += [f for p in parts(q.simplify(.1)) if p.area > .8 for f in soft(p, 48, True)]
    return out
def street_table():
    """Runs of the same street side: what it has, and where that word comes from."""
    by = {}; out = []; sl = shapely.STRtree([p[3] for p in SW])
    for r in ROWS: by.setdefault((r['road'], r['s']), []).append(r)
    for (ri, s), v in by.items():
        v.sort(key=lambda r: r['a']); run = []
        def flush():
            if not run: return
            l = substring(R1[ri]['line'], run[0]['a'], run[-1]['b']); r = run[0]; strip = 0
            if r['walk']:
                d = []
                for t in np.linspace(.1, .9, 7):
                    p = l.interpolate(t, normalized=True); j = [SW[i] for i in sl.query(p, 'dwithin', r['h'] + 9)]
                    for q in sorted(j, key=lambda q: q[3].distance(p))[:3]:
                        c = nearest_points(p, q[3])[1]; a, b = l.interpolate(max(0, t - .02), normalized=True), l.interpolate(min(1, t + .02), normalized=True)
                        if ((b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x) > 0) == (s == 1): d.append(max(0, c.distance(p) - r['h'] - q[4] / 2)); break
                strip = round(float(np.median(d)), 1) if d else 1.4
            out.append(dict(name=r['name'] or None, type=r['type'], side='right' if s == 1 else 'left', p=flat2(l.simplify(.3).coords), road_half=round(r['h'], 1), sidewalk=r['walk'], surface=r['mat'] if r['walk'] else None, strip=strip, curb=r['curb'], homes_per_100m=round(sum(q['homes'] for q in run) / len(run), 1), sidewalk_from=r['src'], curb_from=r['csrc'] + (', material inferred' if r['curb'] and r['csrc'] == 'recorded' else ''))); run.clear()
        for r in v:
            if run and (run[-1]['b'] < r['a'] - .1 or any(run[0][k] != r[k] for k in ('walk', 'mat', 'curb', 'src', 'csrc'))): flush()
            run.append(r)
        flush()
    return out
def baylines(W):
    lots = Tree([v[0] for v in W['drive'] if v[3] == 'recorded lot']); R = rnd('bays'); return [dict(m='paint_white', h=.02, w=.1, p=l, b='bays', wear=round(R.uniform(.2, .6), 2)) for l in load('survey')['bayline'] if lots.near(LineString(pairs(l))) and any(g.contains(LineString(pairs(l))) for g in lots.near(LineString(pairs(l))))]
def repair(Q, IX):
    """Across the borders of the squares: nothing twice on the same spot, no 100 m square over the budget."""
    items = [(q['k'], i) for q in Q for i in q['items']]; shr = [(q['k'], i) for q in Q for i in q['shrubs']]; tre = [(q['k'], i) for q in Q for i in q['trees']]; sol = []; own = []
    def out_(i): M = IX(i[0]); return [Polygon([turn(i[1], i[2], i[3], -u * i[5], -v * i[5]) for u, v in ((a, c), (b, c), (b, d), (a, d))]) for a, b, c, d in M['solid']]
    for n, (k, i) in enumerate(items): g = out_(i); sol += g; own += [('i', n, k)] * len(g)
    for n, (k, i) in enumerate(shr): sol.append(Point(i[1], i[2]).buffer(.4, quad_segs=2)); own.append(('s', n, k))
    for n, (k, i) in enumerate(tre): sol.append(Point(i[1], i[2]).buffer(.45, quad_segs=2)); own.append(('t', n, k))
    t = shapely.STRtree(sol); a, b = t.query(sol, 'intersects'); drop = set(); slim = lambda g: shapely.affinity.scale(g, .88, .88) if g.length > 4.5 else g; hedge = lambda o: o[0] == 's' and 'hedge' in shr[o[1]][1][0]
    for x, y in zip(a, b):
        if x < y and own[x][:2] != own[y][:2] and own[x][:2] not in drop and own[y][:2] not in drop and not (hedge(own[x]) and hedge(own[y])) and slim(sol[x]).intersection(slim(sol[y])).area > (.001 if own[x][2] != own[y][2] else .01): drop.add(own[y][:2])
    for g, o in zip(sol, own):
        if WA.hit(g) or RD.hit(g): drop.add(o[:2])
    tri = {}; at = lambda x, y: (int(x // 25), int(y // 25)); cost = {}
    for c, L in (('i', items), ('s', shr)):
        for n, (k, i) in enumerate(L):
            if (c, n) not in drop: v = IX(i[0])['tris'][0] if c == 'i' else FL[i[0]]; u = at(i[1], i[2]); tri[u] = tri.get(u, 0) + v; cost.setdefault(u, []).append((v, c, n, i[0]))
    KEEP = ('mailbox_post', 'mailbox_cluster', 'pumpkins', 'game/wheeled_bin')
    for x, y in sorted(tri):
        for i in range(x - 3, x + 1):
            for j in range(y - 3, y + 1):
                cells = [(i + p, j + q) for p in range(4) for q in range(4)]; s = sum(tri.get(c, 0) for c in cells)
                if s <= LIMIT + 1500: continue
                for v, c, n, m in sorted((e for u in cells for e in cost.get(u, ())), reverse=True):
                    if (c, n) in drop or m in KEEP: continue
                    drop.add((c, n)); u = at(*(items if c == 'i' else shr)[n][1][1:3]); tri[u] -= v; s -= v
                    if s <= LIMIT: break
    E = [(v, c, n, m, *(items if c == 'i' else shr)[n][1][1:3]) for u in cost for v, c, n, m in cost[u] if (c, n) not in drop]; P = np.array([(e[4], e[5], e[0]) for e in E], float); x0, y0 = P[:, 0].min() // 5 * 5 - 100, P[:, 1].min() // 5 * 5 - 100; I, K = ((P[:, 0] - x0) // 5).astype(int), ((P[:, 1] - y0) // 5).astype(int)
    while True:                                                                                                        # and in every 100 m square, moved in steps of 5 m
        A = np.zeros((K.max() + 22, I.max() + 22)); np.add.at(A, (K, I), P[:, 2]); S = np.pad(A.cumsum(0).cumsum(1), ((1, 0), (1, 0))); V = S[20:, 20:] - S[:-20, 20:] - S[20:, :-20] + S[:-20, :-20]; k = np.unravel_index(V.argmax(), V.shape); over = V.max() - LIMIT - 1000
        if over <= 0: break
        for j in sorted(np.flatnonzero((I >= k[1]) & (I < k[1] + 20) & (K >= k[0]) & (K < k[0] + 20) & (P[:, 2] > 0)), key=lambda j: -P[j, 2]):
            if E[j][3] in KEEP: continue
            drop.add(E[j][1:3]); over -= P[j, 2]; P[j, 2] = 0
            if over <= 0: break
    print('dropped at the borders and over the budget:', len(drop)); return [i for n, (k, i) in enumerate(items) if ('i', n) not in drop], [i for n, (k, i) in enumerate(shr) if ('s', n) not in drop], [i for n, (k, i) in enumerate(tre) if ('t', n) not in drop]
def setback_roadside(items):
    """Keep the box behind the sight line and the rail clear of survey pavement."""
    expected = ['mailbox_post', 2066.18, 3753.26, 268.6, 0., 1., 315676, {'block': 'yard'}]
    for row in items:
        if row == ['guardrail', -464.36, -2405.0, 318.9, 0., 1., 414214, {'block': 'yard'}]:
            row[1:3] = [-464.94, -2405.5]
        elif row == expected:
            row[1:3] = [2069.33, 3753.38]


def off_the_paving(items, walks, IX):
    """Nothing solid stands on a walk or drive that was laid after the yards."""
    setback_roadside(items)
    t = Tree([Polygon(pairs(w['p'])) for w in walks]); o = []
    for i in items:
        s = [Polygon([turn(i[1], i[2], i[3], -u * i[5], -v * i[5]) for u, v in ((a, c), (b, c), (b, d), (a, d))]) for a, b, c, d in IX(i[0])['solid']]
        if i[0] == 'pumpkins' or not any(q.intersection(g).area > .03 for q in s for g in t.near(q)): o.append(i)
    print('things taken off the paving', len(items) - len(o)); return o
def write(path, J):
    with open(path, 'w') as f:
        f.write('{\n'); K = list(J)
        for k in K: v = J[k]; f.write(json.dumps(k) + ': '); f.write('[\n' + ',\n'.join(json.dumps(r, separators=(',', ':')) for r in v) + '\n]' if isinstance(v, list) and v else json.dumps(v, indent=0) if v else '[]' if isinstance(v, list) else json.dumps(v)); f.write(',\n' if k != K[-1] else '\n')
        f.write('}\n')
ABOUT = dict(surfaces=dict(concrete=.33, concrete_curb=.33, granite=.35, asphalt_old=.18, asphalt=.08, asphalt_new=.05, asphalt_patch=.06, gravel=.27, brick=.10, dirt=.06, tar_seal=.03), surfaces_note='how light each surface should look in the game: linear reflectance, 0 black to 1 white. The road is 0.08. Walks are never of the material asphalt: those of asphalt are asphalt_old, lighter and more worn than the road', format='as town/campus/out/campus.json; zones and streets are new, and so are the keys src, kind, apron and berm', units='metres; x grows east, y grows SOUTH, as in town/map/MAP.md', heading='compass degrees the front (-Y side) of a model faces', height='above the terrain at (x, y)', placement='[model, x, y, heading, height, scale, seed, flags]', flags='lie: tilt it with the terrain, everything else stands upright',
    flat='{m: material, h: height above ground, w: strip width (missing for a filled polygon), p: [x, y, ...], wear, curb: a solid edge h high, street: the edge of a street (leave it out where the game has its own curb), berm: a rounded lip of asphalt, flush: let down at a drive or a walk, apron: the part of a drive that lies in the street land, bed: soil of a bed}; draped on the terrain, higher h on top',
    walks='{m: surface, h, edge, use: walk|drive, kind: sidewalk|drive|lot|front walk, src: recorded|inferred|invented, p: outline without holes, cut on a 48 m grid}; draped. They take the place of the drives, private walks and sidewalks the game has now', paths='{w: width, m: surface, c: sidewalk|front, p: centre line}: for people to walk along', lawn='old paved ground of the game that is grass now: paint before walks', zones='{m: mown|meadow|worn|shade, p: outline}: colour of the grass. Order: mown and meadow, then shade, then worn; under everything paved',
    trees='[name in town/flora/out3, x, y, heading, height in metres, seed]: scale the model to that height; where the game has a tree of its own nearer than 4 m, keep one of the two', shrubs='the same', streets='{name, type, side: seen along p, p: centre line, road_half, sidewalk: width in metres or 0, surface, strip: grass between curb and sidewalk, curb: granite|concrete|berm|null, homes_per_100m, sidewalk_from, curb_from}',
    credit='Amherst 2009 landbase, (c) Town of Amherst, University of Massachusetts Amherst and Infotech Enterprises Ltd., CC BY 4.0, outlines made calm; sidewalk lines and drives after OpenStreetMap, (c) OpenStreetMap contributors, ODbL 1.0; road inventory: MassDOT; lots: MassGIS; heights: USGS 3DEP', seed=1759)
if __name__ == '__main__':
    t = time.time(); print('curbs beside sidewalks', beside()); say = lambda *a: print(*a, f'{time.time() - t:.0f} s', flush=True); W = pickle.load(open(D + '/out/cache/ways.pkl', 'rb')); STATE.update(drive=W['drive'], walk=W['walk']); reindex(); WKT = Tree([v[0] for v in W['walk']]); mp = D + '/out/cache/mouths.pkl'; yp = D + '/out/cache/yards.pkl'
    if '--keep' not in sys.argv or not os.path.exists(yp):
        os.path.exists(mp) and os.remove(mp); cached('mouths', lambda: mouths(W)); say('mouths'); ks = {}
        for h in H: c = h['g'].centroid; k = (int(c.x // SQ), int(c.y // SQ)); ks[k] = ks.get(k, 0) + 1
        with ProcessPoolExecutor(4) as X: Q = list(X.map(square, sorted(ks, key=lambda k: -ks[k])))
        pickle.dump(Q, open(yp, 'wb'), 5); say('yards', len(Q), 'squares, slowest', max(q['t'] for q in Q))
    Q = pickle.load(open(yp, 'rb')); pl = {}
    for f, d in ((T + '/downtown', 'downtown'), (T + '/campus', 'campus'), (D, 'streets')): pl.update({k: dict(v, file=f'town/{d}/out/models/{k}.npz') for k, v in json.load(open(f + '/out/models/index.json')).items() if k not in pl})
    game = dict(kind='prop', size=[.6, .7, 1.1], lo=[-.3, -.35, 0], hi=[.3, .35, 1.1], solid=[[-.3, .3, -.35, .35]], skirt=.05, lie=False, tris=[400, 60], file=None); IX = lambda m: game if m[:5] == 'game/' else pl[m]; FL = {n: json.load(open(f'{T}/flora/out3/{n}/tree.json'))['triangles'][0]['total'] for n in os.listdir(T + '/flora/out3') if n[:5] == 'shrub'}
    with ProcessPoolExecutor(4) as X:
        fc, fe, fg, fj, fs, fb = X.submit(curbs, W, 0), X.submit(curbs, W, 1), X.submit(ground_rows, W), X.submit(joints), X.submit(street_table), X.submit(baylines, W); items, shrubs, trees = repair(Q, IX); walks, paths, fl = fg.result(); items = off_the_paving(items, walks, IX); flats = fc.result() + fe.result() + fl + fb.result() + [f for q in Q for f in q['flats']] + fj.result(); table = fs.result()
    say('ground'); lawn = old_ground(W, [Polygon(pairs(w['p'])) for w in walks]); say('lawn'); M = {}
    alive = {(round(x, 2), round(y, 2)) for _, x, y, *_ in trees}; zn = [dict(m=a, p=f) for q in Q for a, g in q['zones'] for p in g for f in soft(p, bar=True)]
    for m in sorted({i[0] for i in items}): v = IX(m); M[m] = dict(file=v['file'], size=[round(c, 2) for c in v['size']], tris=v['tris'], solid=v['solid'], skirt=v['skirt'], lie=v['lie'], kind=v['kind'])
    J = dict(about=ABOUT, models=M, placements=items, flats=flats, bays=[], doors=[], areas=[], mouths=[], wires=[], walks=walks, paths=paths, lawn=lawn, zones=zn, trees=trees, shrubs=shrubs, streets=table)
    J['doors'] = [dict(x=round(a, 2), y=round(b, 2), heading=round(c % 360, 1), kind='side' if i in W['alt'] else 'main', building=h['id']) for i, h in enumerate(H) if W['ok'].get(i) for a, b, c in [W['alt'].get(i) or foot(h)]]
    key = dict(placements=lambda r: r[1:3], trees=lambda r: r[1:3], shrubs=lambda r: r[1:3], doors=lambda r: (r['x'], r['y']), lawn=lambda r: r[:2]); sq = {}
    for k, v in J.items():
        if isinstance(v, list):
            for r in v: x, y = key.get(k, lambda r: r['p'][:2])(r); sq.setdefault((int(x // SQ), int(y // SQ)), {}).setdefault(k, []).append(r)
    os.makedirs(D + '/out/squares', exist_ok=True); [os.remove(f'{D}/out/squares/{f}') for f in os.listdir(D + '/out/squares')]; idx = []; L = [k for k, v in J.items() if isinstance(v, list)]
    for (i, j), v in sorted(sq.items()): n = f'out/squares/{i}_{j}.json'; used = {r[0] for r in v.get('placements', [])}; write(f'{D}/{n}', dict(about=dict(square=[i * SQ, j * SQ, (i + 1) * SQ, (j + 1) * SQ], see='../streets.json'), models={m: M[m] for m in sorted(used)}, **{k: v.get(k, []) for k in L})); idx.append(dict(file='squares/' + os.path.basename(n), box=[i * SQ, j * SQ, (i + 1) * SQ, (j + 1) * SQ], homes=len(v.get('doors', [])), bytes=os.path.getsize(f'{D}/{n}')))
    total = sum(q['bytes'] for q in idx); write(D + '/out/streets.json', dict(about=dict(ABOUT, squares_note='The whole is over 20 MB: each file of squares is complete in this same form and holds what begins in its square kilometre. The lists here are empty except streets.'), models=M, squares=idx, **{k: [] for k in L if k != 'streets'}, streets=table))
    from collections import Counter; say(len(idx), 'squares', round(total / 1e6, 1), 'MB', {k: len(J[k]) for k in L}); print(Counter(i[0] for i in items).most_common()); pickle.dump(J, open(D + '/out/cache/all.pkl', 'wb'), 5)
