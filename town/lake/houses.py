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
tint = lambda r: int(r['id'][3:]) % 5
def one(r):
    z, g = ground(r); r = dict(r, z0=scan_zero(r) - z); row = dict(id=r['id'], x=r['origin'][0], y=r['origin'][1], h=round(z, 2))
    if r['kind'] == 'outbuilding': H = None; draw = cottage.outbuilding(r, g); row.update(style='outbuilding')
    else: H = cottage.House(r, g); draw = H.draw; row.update(style=H.style, floors=H.floors, wall=H.wall, deck=bool(H.deck), porch=bool(H.porch), cellar=bool(H.cellar), slope=round(H.drop, 2))
    try: bad, T, n = one_offs.finish(r['id'], r, draw, f'{D}/out/houses/{r["id"]}.npz', dict(scheme=H.scheme if H else tint(r)))
    except Exception as e: import traceback; bad, T, n = [f'{type(e).__name__} {e} {traceback.format_exc()[-300:]}'], (0, 0), 0
    bad = [x for x in bad if not (x.startswith('lod1') and T[1] < 180)]                                      # a shed is light at both levels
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
