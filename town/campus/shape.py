"""Clean ground shapes from the network: walks by surface, plazas, lots, door pads, what becomes lawn.   from shape import SH"""
from net import *
N = network()
def reach():
    """A walk that stops just short of a street, drive or lot is led to its edge."""
    A = N.adj(); car = unary_union([STREETS] + LOTS + DRIVES); n = 0
    for v in [v for v in A if len(A[v]) == 1]:
        p = Point(N.p[v]); d = car.distance(p); k = (v, A[v][0]) if (v, A[v][0]) in N.e else (A[v][0], v)
        if .25 < d < 2.8 and k in N.e: q = shapely.ops.nearest_points(car, p)[0]; f = (d + .5) / d; ids = N.path([N.p[v], (p.x + (q.x - p.x) * f, p.y + (q.y - p.y) * f)]); [N.e[(min(a, b), max(a, b))].update({s: w for s, w in N.e[k].items() if s != 'door'}) for a, b in zip(ids, ids[1:]) if (min(a, b), max(a, b)) in N.e]; n += 1
    return n
N.led = reach()
def capsule(a, b, w): return LineString([a, b]).buffer(w / 2, quad_segs=6)
class Near_:
    def __init__(s, g): s.p = parts(g); s.t = shapely.STRtree(s.p)
    def __getitem__(s, i): return s.p[i]
def tidy(g, least=14.):
    """No holes or slivers too small to be a bed or a lawn."""
    out = []
    for p in parts(g):
        if p.area < 2.5: continue
        out.append(Polygon(p.exterior, [r for r in p.interiors if Polygon(r).area > least and not Polygon(r).buffer(-.45).is_empty]))
    return unary_union(out)
def make():
    S = {}; by = {k: [] for k in ('concrete', 'asphalt', 'gravel')}
    for (a, b), k in N.e.items():
        p, q = N.p[a], N.p[b]; w = WIDE[k['cls']]
        by[k['mat']].append(capsule(p, q, w))
    for a, b in N.cross: by['concrete'] += parts(capsule(N.p[a], N.p[b], 2.6))
    paved = {k: unary_union(v) for k, v in by.items()}; line = Near_(unary_union(list(paved.values()) + [PLAZAS])); pads = []; full_ = []
    for d in N.doors:
        w = max(2.4, min(7, d['w'] + 1.6)) if d['main'] else 1.8; deep = 2.6 if d['main'] else 1.6
        if not d['walk']: full_.append(Polygon([turn(d['x'], d['y'], d['h'], u, v) for u, v in ((-2.2, -.3), (2.2, -.3), (2.2, 3.2), (-2.2, 3.2))])); pads.append(full_[-1]); continue
        ray = LineString([turn(d['x'], d['y'], d['h'], 0, .05), turn(d['x'], d['y'], d['h'], 0, deep + 1.2)]); k = min([line[i].intersection(ray).distance(Point(ray.coords[0])) for i in line.t.query(ray, 'intersects')] or [deep]) + .05; q = lambda e: Polygon([turn(d['x'], d['y'], d['h'], u, v) for u, v in ((-w / 2, -.3), (w / 2, -.3), (w / 2, e), (-w / 2, e))])
        full_.append(q(min(deep, k + .3))); k > .7 and pads.append(q(min(deep, k)))
    pad = unary_union(pads); allp = unary_union(full_); allw = unary_union(list(paved.values()) + [allp]); lot = unary_union(LOTS); drive = unary_union(DRIVES)
    # closing rounds the inner corners of junctions and takes out strips of grass too thin to mow, also against streets, walls and lots
    solid = unary_union([allw, PLAZAS, lot, drive, STREETS]); full = solid.buffer(1.1, quad_segs=6).buffer(-1.1, quad_segs=6); walls = unary_union([allw, BUILT, PLAZAS]).buffer(.6).buffer(-.6).union(unary_union([allw, BUILT, PLAZAS]).buffer(1.2).buffer(-1.2).intersection(PLAZAS.buffer(2.6)))
    fill = unary_union([full, walls]).difference(unary_union([STREETS, lot, BUILT, drive.difference(allw)])).buffer(-.4).buffer(.75, quad_segs=5).buffer(-.35, quad_segs=5).difference(unary_union([STREETS, lot, BUILT, drive.difference(allw)])).buffer(-.1).buffer(.1)
    whole = tidy(fill.difference(PLAZAS)).difference(POND.buffer(.6)); asph = paved['asphalt'].buffer(.8).difference(paved['concrete'].buffer(.02)).difference(pad); grav = paved['gravel'].buffer(.5).difference(unary_union([paved['concrete'], paved['asphalt']]))
    brick = pad.difference(BUILT).buffer(0).intersection(whole.buffer(.1)); s = {'gravel': whole.intersection(grav)}; s['asphalt'] = whole.intersection(asph).difference(grav); rest = whole.difference(unary_union([grav, asph])); s['brick'] = rest.intersection(brick); s['concrete'] = rest.difference(brick)
    for k in s: s[k] = unary_union([p for p in parts(s[k].buffer(-.05).buffer(.05)) if p.area > .8]).simplify(.03)
    S['walk'] = s; S['plaza'] = PLAZAS.difference(STREETS.buffer(.02)).simplify(.05); S['lot'] = lot; S['drive'] = drive.difference(unary_union([*s.values(), S['plaza']])).buffer(-.2).buffer(.2, join_style=2).intersection(drive)
    # last pass over the whole outline: paved wedges and grass wedges under 0.7 m wide go
    hard_ = unary_union([STREETS, BUILT]); U = unary_union([*s.values(), S['plaza'], lot, S['drive']]); V = U.union(hard_); O = V.buffer(-.3).buffer(.3, join_style=2, mitre_limit=2.); C = O.buffer(.4).buffer(-.4).difference(hard_).difference(POND.buffer(.6)); more = unary_union([p for p in parts(C.difference(U)) if p.area > .02]).buffer(.02).difference(unary_union([hard_, S['plaza'], lot, S['drive']]))
    keep = O.union(C).buffer(.005); s['concrete'] = unary_union([s['concrete'].intersection(keep), more.difference(unary_union([s['asphalt'], s['gravel'], s['brick']]))])
    for k in ('asphalt', 'gravel', 'brick'): s[k] = s[k].intersection(keep)
    for k in s: s[k] = unary_union([p for p in parts(s[k].buffer(-.03).buffer(.03, join_style=2)) if p.area > .5])
    lot = lot.intersection(keep); S['lot'] = lot; S['drive'] = S['drive'].intersection(keep)
    LB = [LIBRARY.centroid.buffer(1)];  S['all'] = unary_union([*s.values(), S['plaza'], lot, S['drive']]); S['foot'] = unary_union([*s.values(), S['plaza']]).buffer(.03).buffer(-.03)
    old = np.isin(KIND, (PAVED, WALK)) & ~raster(unary_union([S['all'], STREETS]).buffer(.25)); S['lawn'] = region(ND.binary_opening(old, iterations=1), smooth=.7, tol=.3, least=3); return S
SH = cached('shape', make)
if __name__ == '__main__':
    os.path.exists(D + '/out/cache/shape.pkl') and os.remove(D + '/out/cache/shape.pkl'); SH = cached('shape', make)
    print({k: (len(parts(v)), round(v.area)) for k, v in SH['walk'].items()}, 'plaza', round(SH['plaza'].area), 'lots', round(SH['lot'].area), 'to lawn', len(SH['lawn']), round(sum(p.area for p in SH['lawn'])))
