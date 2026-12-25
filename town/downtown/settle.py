"""Runs the tests of check.py on the plan while it is still being made and takes away what gets in the way: the thing that blocks a car, a door or a walk goes, and a bay nobody can drive into is not painted."""
import sys, time, importlib.util, car; from dt import *
_q = importlib.util.spec_from_file_location('downtown_check', D + '/check.py'); C = importlib.util.module_from_spec(_q); sys.modules['downtown_check'] = C; _q.loader.exec_module(C)          # town/geo has a check.py of its own
TAKE = ('in a street lane', 'stands in a parking bay', 'less than 1.5 m of clear walk', 'blocks a door', 'floats', 'buried', 'too near', 'inside a building', 'in front of', 'hides a', 'solid things overlap')
def drop_items(P, ks):
    keys = {g.wkb for k in ks for g in outline(*[P.items[k][q] for q in (0, 1, 2, 3, 5)])}
    for n, (g, t) in enumerate(P.solid.items):
        if g.wkb in keys: P.solid.items[n] = (Point(1e5, 1e5).buffer(.01), 'gone')
    for k in sorted(ks, reverse=True): del P.items[k]
def drop_bays(P, ks):
    for k in sorted(ks, reverse=True):
        b = P.bays[k]; g = C.bay_poly(b).buffer(.22); c = Point(b['x'], b['y']); mates = [C.bay_poly(q).buffer(.12) for n, q in enumerate(P.bays) if n != k and abs(q['x'] - b['x']) < 8 and abs(q['y'] - b['y']) < 8]
        def own(p): return all(g.contains(Point(p[a], p[a + 1])) for a in range(0, len(p), 2)) and not any(all(m.contains(Point(p[a], p[a + 1])) for a in range(0, len(p), 2)) for m in mates)
        P.flats[:] = [f for f in P.flats if not (f['m'].startswith('paint') and abs(f['p'][0] - b['x']) < 6 and abs(f['p'][1] - b['y']) < 6 and own(f['p']))]
        st = [n for n, i in enumerate(P.items) if i[0] == 'wheel_stop' and g.contains(Point(i[1], i[2]))]; st and drop_items(P, st)
        for n, (q, t) in enumerate(P.bayg.items):
            if q.centroid.distance(c) < .1: P.bayg.items[n] = (Point(1e5, 1e5).buffer(.01), 'gone')
        del P.bays[k]
def solids(skip=()): return [g for k, g in C.SOL if k not in skip and C.IT[k][0] not in C.LOW] + C.BEDS
def cars(P):
    """For every lot with shut-in bays: the one thing (or lane bay) whose going frees most of them; what is still shut in after three rounds goes itself."""
    out = 0
    for r in range(4):
        C.load(P.data()); C.bays(); L = C.shut
        if not L: return out
        G = {}; [G.setdefault((P.bays[k]['block'], P.bays[k]['lot'], P.bays[k]['kind'] == 'parallel'), []).append(k) for k in L]; di, db = set(), set()
        for key, g in G.items():
            if r == 3: db |= set(g); continue
            hull = shapely.union_all([C.BPOLY[k] for k in g]).convex_hull.buffer(9); best = (0, None); T = []
            T += [('i', k) for k in {k for k, q in C.SOL if C.IT[k][0] not in C.LOW and hull.intersects(q)} if any(np.isin(int(dkind(*c)), (PAVED, STREET)) for c in [(C.IT[k][1], C.IT[k][2])])]
            T += [('b', k) for k, b in enumerate(P.bays) if k not in g and hull.contains(Point(b['x'], b['y'])) and b['kind'] == 'parallel' and b['lot'] != 'street']
            for t, k in T:
                if t == 'i': n = len(g) - len(car.lot(P.bays, g, solids({k})))
                else: Q = [dict(b) for b in P.bays]; Q[k]['x'] = 1e4; n = len(g) - len(car.lot(Q, g, solids()))
                if n > best[0]: best = (n, (t, k))
                if n == len(g): break
            if best[1] is None: db |= set(g)
            elif best[1][0] == 'i': di.add(best[1][1])
            else: db.add(best[1][1])
        db and print('settle: out of reach', sorted({(P.bays[k]['block'], P.bays[k]['lot'], sum(P.bays[q]['lot'] == P.bays[k]['lot'] for q in db)) for k in db}))
        print('settle: cars, round', r, 'takes', [P.items[k][0] for k in di], 'and', len(db), 'bays'); out += len(di) + len(db); drop_bays(P, db) if not di else (drop_items(P, di), drop_bays(P, db))
    return out
def things(P):
    """Everything the simple tests complain about."""
    out = 0
    for r in range(3):
        C.load(P.data()); [f() for f in (C.buildings, C.overlaps, C.seats, C.doors, C.walks)]; T = {}; [T.setdefault(C.tag(i), k) for k, i in enumerate(P.items)]; ks = set()
        for why, L in C.bad.items():
            if why.startswith(TAKE):
                for s in L: ks |= {T[s.split('] ')[0] + ('' if s.endswith(']') and '] ' not in s else ']')]} if s.split('] ')[0] + ('' if s.endswith(']') and '] ' not in s else ']') in T else set()
        for why, L in C.lost_ground().items(): ks |= L
        if not ks: return out
        print('settle: takes away', [C.tag(P.items[k]) for k in ks]); drop_items(P, ks); out += len(ks)
    return out
def run(P): t = time.time(); n = things(P) + cars(P); print(f'settle: {n} taken away, {time.time() - t:.0f} s'); return n
