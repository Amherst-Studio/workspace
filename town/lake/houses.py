"""Builds every house of the strip with cottage.py -> out/houses/<id>.npz and out/houses.json [{id, x, y, h, ...}].   town/geo/run.sh py ../lake/houses.py [id ...]
Needs only files of out/: buildings.json and land.npz, so it runs anywhere without the public raw data. x, y, h: where the model's own zero stands on the map."""
import glob, json, os, re, sys
from concurrent.futures import ProcessPoolExecutor
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import numpy as np, lk, one_offs, cottage
ONE = {i for f in glob.glob(D + '/houses/*.py') for i in re.findall(r"'(lw-\d+)'", open(f).read())}                  # built by hand, not here
def ground(r):
    """Height of the model's zero (highest ground at the walls) and the ground round it seen from there."""
    ox, oy = r['origin']; P = np.array(r['ring']); Q = np.concatenate([P, (P + np.roll(P, -1, 0)) / 2]); h = lk.height(ox + Q[:, 0], oy - Q[:, 1]); z = float(h.max()); return z, lambda x, y: float(lk.height(ox + x, oy - y)) - z
def scan_zero(r): P = np.array(r['ring']); return float(np.median(lk.height(r['origin'][0] + P[:, 0], r['origin'][1] - P[:, 1], 'natural')))
def extras(f, r):
    """Outline on the map of what stands on the ground beside the walls: deck, porch, stairs, chimney."""
    import shapely; from shapely.geometry import MultiPoint, Polygon
    P = one_offs.load(f)[1][0]['pos'].reshape(-1, 3, 3); lo = P[..., 2].min(1); T = [Polygon(t[:, :2]).buffer(.02) for t, z in zip(P, lo) if z < 1.6]; w = Polygon(r['ring']).buffer(.35); g = shapely.unary_union(T).difference(w); g = [p for p in getattr(g, 'geoms', [g]) if p.area > .5]
    if not g: return None
    g = shapely.unary_union([p.convex_hull for p in g]).buffer(.3).buffer(-.2); g = max(getattr(g, 'geoms', [g]), key=lambda p: p.area) if g.geom_type != 'Polygon' else g; return [round(v, 2) for x, y in g.simplify(.15).exterior.coords[:-1] for v in (r['origin'][0] + x, r['origin'][1] - y)]
def ways():
    from shapely.geometry import LineString, Polygon; import shapely
    L = json.load(open(D + '/out/land.json')); q = lambda p: np.reshape(p, (-1, 2)); return shapely.unary_union([LineString(q(r[3])).buffer(3.1) for r in L['roads']] + [LineString(q(r['p'])).buffer(r['w'] / 2) for r in L['lanes']] + [Polygon(q(p) if not isinstance(p, dict) else q(p['o'])).buffer(-.6) for p in L['lake']])
WAYS = ways()
tint = lambda r: int(r['id'][3:]) % 5
def one(r):
    row, bad = once(r)
    if row.get('foot') and r['kind'] != 'outbuilding' and row['style'] != 'one-off':
        from shapely.geometry import Polygon
        if Polygon(np.reshape(row['foot'], (-1, 2))).intersection(WAYS).area > .3: row, bad = once(r, tight=True)
    return row, bad
def once(r, **force):
    z, g = ground(r); r = dict(r, z0=scan_zero(r) - z); row = dict(id=r['id'], x=r['origin'][0], y=r['origin'][1], h=round(z, 2))
    if r['kind'] == 'outbuilding': H = None; draw = cottage.outbuilding(r, g); row.update(style='outbuilding')
    else: H = cottage.House(r, g, **force); draw = H.draw; row.update(style=H.style, floors=H.floors, wall=H.wall, deck=bool(H.deck), porch=bool(H.porch), cellar=bool(H.cellar), slope=round(H.drop, 2))
    try: bad, T, n = one_offs.finish(r['id'], r, draw, f'{D}/out/houses/{r["id"]}.npz', dict(scheme=H.scheme if H else tint(r)))
    except Exception as e: import traceback; bad, T, n = [f'{type(e).__name__} {e} {traceback.format_exc()[-300:]}'], (0, 0), 0
    bad = [x for x in bad if not (x.startswith('lod1') and T[1] < 180)]                                      # a shed is light at both levels
    ex = extras(f'{D}/out/houses/{r["id"]}.npz', r); row.update(**(dict(foot=ex) if ex else {}))
    row.update(tris=T, pieces=n); return row, bad
if __name__ == '__main__':
    R = [r for r in json.load(open(D + '/out/buildings.json')) if (r['id'] in sys.argv[1:] if sys.argv[1:] else True)]; out = []; fail = 0
    with ProcessPoolExecutor(4) as X:
        for row, bad in X.map(one, [r for r in R if r['id'] not in ONE], chunksize=4):
            out.append(row); fail += bool(bad)
            if bad: print('FAIL', row['id'], *['| ' + b for b in bad])
    if not sys.argv[1:]:
        for r in R:
            if r['id'] in ONE: out.append(dict(id=r['id'], x=r['origin'][0], y=r['origin'][1], h=round(ground(r)[0], 2), style='one-off'))
        json.dump(out, open(D + '/out/houses.json', 'w'), separators=(',', ':'))
    from collections import Counter; T = np.array([o['tris'] for o in out if 'tris' in o]); print(len(out), 'houses,', fail, 'failed', Counter(o['style'] for o in out), 'decks', sum(o.get('deck', 0) for o in out), 'porches', sum(o.get('porch', 0) for o in out), 'open cellars', sum(o.get('cellar', 0) for o in out)); print('triangles near', np.percentile(T[:, 0], [5, 50, 95, 100]), 'far', np.percentile(T[:, 1], [50, 100])); sys.exit(fail > 0)
