"""Heights of buildings from the state's laser scan of spring 2024.

  uv run --no-project --with laspy --with lazrs --with numpy --with pyproj python -I cloud/heights_from_scan.py cut CUTS TILE.laz ...
  uv run --no-project --with numpy --with pyproj python -I cloud/heights_from_scan.py read CUTS OUT.json [--town hadley]
  uv run --no-project --with numpy --with pyproj python -I cloud/heights_from_scan.py test CUTS

cut   takes from each tile (USGS MA_Western_1_B24, EPSG:6347, metres) the points in and within 8 m of every outline in
      records/buildings.json and keeps them in the folder CUTS, one file per tile. Tiles and cuts stay out of git.
read  joins the cuts and measures, per building, in metres above the ground beside it:
        ground  median of the ground points from 0.5 to 6 m outside the outline
        ridge   the 98th percentile of the roof points inside it, so that a chimney or an aerial does not count
                when that lies more than 1.5 m above the 95th, a spire or a branch is in it and the 95th counts; on small buildings
                a separate part more than 3 m above the rest is left out too (mark B). The left-out height is given as peak
        eaves   the 25th percentile of the roof points in the strip from 0.2 to 1.2 m inside the outline
        flat    true when nine tenths of the roof lie within 0.8 m of its middle height
        fall    how much the ground drops from one side of the house to the other
        cover   share of the outline where the scan has roof
      and a mark: A  cover from .8 up, enough points, ridge between 2 and 40 m
                  B  cover from .5 to .8 (trees, porches, outline a little off, or part of it gone)
                  C  less, or hardly any ground seen, or a shed read through the trees above it, or a film greenhouse: look first
                  -  no height: only ground seen, or trees over it, or an open frame ("why" says which)
"""
import sys, os, json, glob, math
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAD = 8.0
SCAN = 2024        # USGS lidar MA_Western_1_B24, flown 16 April to 22 May 2024


def outlines():
    """every record: id, town, outer ring and holes in the scan's coordinates"""
    import pyproj
    T = pyproj.Transformer.from_crs(4326, 6347, always_xy=True)
    out = []
    for r in json.load(open(f'{HERE}/records/buildings.json')):
        ox, south = r['origin']
        def go(ring):
            a = np.array(ring, float)
            x, y = T.transform(-72.515 + (a[:, 0] + ox) / 82350, 42.39 + (a[:, 1] - south) / 111090)
            return np.c_[x, y]
        out.append((r['id'], r['town'], go(r['ring']), [go(h) for h in r['holes']]))
    return out


def cut(folder, tiles):
    import laspy
    os.makedirs(folder, exist_ok=True)
    B = outlines()
    box = np.array([[*b[2].min(0) - PAD, *b[2].max(0) + PAD] for b in B])
    for t in tiles:
        o = f'{folder}/{os.path.basename(t)[:-4]}.npz'
        if os.path.exists(o):
            continue
        with laspy.open(t) as f:
            x0, y0 = f.header.mins[:2]; x1, y1 = f.header.maxs[:2]
            K = np.flatnonzero((box[:, 2] > x0) & (box[:, 0] < x1) & (box[:, 3] > y0) & (box[:, 1] < y1))
            got = {k: [] for k in K}
            w = int((x1 - x0) // 10) + 2
            for q in f.chunk_iterator(6_000_000):
                c = np.asarray(q.classification)
                ok = ~np.isin(c, (7, 18))
                p = np.c_[np.asarray(q.x), np.asarray(q.y), np.asarray(q.z)][ok]; c = c[ok]
                cell = ((p[:, 1] - y0) // 10).astype(np.int64) * w + ((p[:, 0] - x0) // 10).astype(np.int64)
                s = np.argsort(cell, kind='stable'); p, c, cell = p[s], c[s], cell[s]
                for k in K:
                    a0, b0, a1, b1 = box[k]
                    i0, i1 = max(0, int((a0 - x0) // 10)), min(w - 1, int((a1 - x0) // 10))
                    for j in range(max(0, int((b0 - y0) // 10)), int((min(b1, y1) - y0) // 10) + 1):
                        m, n = np.searchsorted(cell, [j * w + i0, j * w + i1 + 1])
                        if n > m:
                            z = p[m:n]; g = (z[:, 0] > a0) & (z[:, 0] < a1) & (z[:, 1] > b0) & (z[:, 1] < b1)
                            if g.any():
                                got[k].append(np.c_[z[g] - [a0, b0, 0], c[m:n][g]].astype(np.float32))
        ids, P = [], []
        for k in K:
            if got[k]:
                ids.append(B[k][0]); P.append(np.concatenate(got[k]))
        np.savez(o, ids=np.array(ids), n=np.array([len(q) for q in P]), p=np.concatenate(P) if P else np.zeros((0, 4), np.float32))
        print(os.path.basename(t), len(ids), 'outlines', flush=True)


def inside(p, ring):
    a, b = ring, np.roll(ring, -1, 0)
    c = np.zeros(len(p), bool)
    for (x0, y0), (x1, y1) in zip(a, b):
        if y0 != y1:
            c ^= ((y0 > p[:, 1]) != (y1 > p[:, 1])) & (p[:, 0] < (x1 - x0) * (p[:, 1] - y0) / (y1 - y0) + x0)
    return c


def away(p, rings):
    """distance to the nearest edge"""
    d = np.full(len(p), 1e9)
    for ring in rings:
        for a, b in zip(ring, np.roll(ring, -1, 0)):
            e = b - a; l = e @ e
            if l:
                t = np.clip((p - a) @ e / l, 0, 1); q = p - a - t[:, None] * e
                d = np.minimum(d, np.hypot(q[:, 0], q[:, 1]))
    return d


def measure(p, ring, holes):
    """p: x, y, z, class in the outline's coordinates"""
    xy = p[:, :2]; c = p[:, 3]
    ins = inside(xy, ring)
    for h in holes:
        ins &= ~inside(xy, h)
    d = away(xy, [ring, *holes])
    g = p[(c == 2) & ~ins & (d > .5) & (d < 6)]
    if len(g) < 20:
        return dict(q='C', why='no ground seen')
    z0 = float(np.median(g[:, 2])); fall = float(np.percentile(g[:, 2], 95) - np.percentile(g[:, 2], 5))
    roof = ins & (c == 6) & (p[:, 2] > z0 + 1.6)
    # share of the outline with roof, on a half-metre raster
    lo = ring.min(0); n = np.ceil((ring.max(0) - lo) / .5).astype(int) + 1
    i, j = np.meshgrid(np.arange(n[0]), np.arange(n[1]), indexing='ij')
    q = np.c_[i.ravel(), j.ravel()] * .5 + .25 + lo
    a = inside(q, ring)
    for h in holes:
        a &= ~inside(q, h)
    hit = np.zeros(n, bool); r = ((xy[roof] - lo) / .5).astype(int); hit[r[:, 0], r[:, 1]] = True
    cover = float((hit.ravel() & a).sum() / max(1, a.sum()))
    o = dict(cover=round(cover, 2), fall=round(fall, 1))
    if roof.sum() < 15 or cover < .08:
        # small roofs under trees are filed as plants: take the lowest layer, if it hides the ground
        k = ((xy - lo) / .5).astype(int); ok = ins & (k >= 0).all(1) & (k < n).all(1)
        low = np.full(n, np.inf); up = ok & (p[:, 2] > z0 + 1.6) & (p[:, 2] < z0 + 12)
        np.minimum.at(low, (k[up, 0], k[up, 1]), p[up, 2] - z0)
        bare = np.zeros(n, bool); gr = ok & (p[:, 2] < z0 + .7); bare[k[gr, 0], k[gr, 1]] = True
        s = low[a.reshape(n) & np.isfinite(low) & ~bare]
        if len(s) > 12 and len(s) > .5 * a.sum() and np.subtract(*np.percentile(s, [75, 25])) < 1.5:
            return dict(o, cover=round(len(s) / a.sum(), 2), ridge=round(float(np.percentile(s, 90)), 2),
                        eaves=round(float(np.percentile(s, 25)), 2), flat=False, q='C', why='under trees')
        if (a.reshape(n) & (bare | np.isfinite(low))).sum() < .3 * a.sum():
            return dict(o, q='C', why='outside the scan or water')
        # film greenhouses let the laser through: thin, unlabelled points at frame height above visible ground
        z = p[ins, 2] - z0; u = c[ins] == 1; up = z > 1.2; thin = u & up & (z < 6.5)
        if up.sum() > 20 and (u & up).sum() > .5 * up.sum():
            if thin.sum() > .1 * len(z) and thin.sum() > .8 * (u & up).sum() and np.percentile(z[thin], 90) > 2:
                return dict(o, ridge=round(float(np.percentile(z[thin], 95)), 2), q='C', why='thin or clear roof, probably a greenhouse')
            if (u & up).sum() > .1 * len(z):
                return dict(o, q='-', why='open frame, no roof')
        return dict(o, q='-', why='only ground seen' if (z < .7).mean() > .7 else 'trees over it, no roof seen')
    h = p[roof, 2] - z0
    strip = roof & (d > .2) & (d < 1.2)
    e = p[strip, 2] - z0 if strip.sum() > 15 else h
    top, peak = np.percentile(h, [95, 98]); note = None
    if peak - top > 1.5:                       # a spire, a chimney or a branch filed as roof: not the ridge
        note = f'a peak of {peak:.1f} m left out'
    else:
        top = peak
        z = np.sort(h[h > np.median(h)]); k = int(np.argmax(np.diff(z))) if len(z) > 1 else 0
        if len(z) > 1 and z[k + 1] - z[k] > 3 and len(z) - k - 1 < .3 * len(h) and a.sum() * .25 < 350 and peak > z[k] + 1:
            top = z[k]; note = f'a separate part of {peak:.1f} m left out'
    o.update(ridge=round(float(top), 2), eaves=round(float(np.percentile(e, 25)), 2),
             flat=bool(np.percentile(h, 95) - np.percentile(h, 5) < 1.6))
    o['q'] = 'A' if cover >= .8 and roof.sum() > 60 and 2 < o['ridge'] < 40 else 'B' if cover >= .5 else 'C'
    if note:
        o['peak'] = round(float(peak), 2); o['why'] = note
        if 'separate' in note and o['q'] == 'A':
            o['q'] = 'B'
    return o


def heights(folder, town):
    import collections
    cuts = [np.load(f) for f in sorted(glob.glob(f'{folder}/*.npz'))]
    P = collections.defaultdict(list)
    for z in cuts:
        p = z['p']; e = np.cumsum(z['n'])
        for i, b, n in zip(z['ids'], e, z['n']):
            P[str(i)].append(p[b - n:b])
    res = {}
    for i, t, ring, holes in outlines():
        if (town and t != town) or i not in P:
            continue
        o = ring.min(0) - PAD
        res[i] = measure(np.concatenate(P[i]).astype(float), ring - o, [h - o for h in holes])
        res[i]['year'] = SCAN
    return res


def read(folder, out, town):
    import collections
    res = heights(folder, town)
    def line(v):
        o = {}
        if 'ridge' in v:
            o = dict(ridge=v['ridge'], eave=v['eaves'], roof='flat' if v['flat'] else 'pitched') if 'eaves' in v else dict(ridge=v['ridge'])
        o['q'] = v['q']
        if 'peak' in v:
            o['peak'] = v['peak']
        if v['q'] in 'C-' and 'why' in v:
            o['why'] = v['why']
        return json.dumps(o)
    with open(out, 'w') as f:
        f.write('{\n' + ',\n'.join(f'{json.dumps(i)}: {line(v)}' for i, v in res.items()) + '\n}\n')
    print(len(res), collections.Counter(v['q'] for v in res.values()))


def test(folder):
    """100 Amherst buildings drawn by lot: against the height in the town's survey, which is an independent measurement"""
    import random
    rec = {r['id']: r for r in json.load(open(f'{HERE}/records/buildings.json'))}
    M = heights(folder, 'amherst')
    pool = sorted(i for i in M if rec[i]['height'] and rec[i]['area'] > 40)
    random.seed(100); T = random.sample(pool, 100)
    print(f'{len(pool)} buildings with a surveyed height in the tiles, 100 drawn; marks', {q: sum(M[i]['q'] == q for i in T) for q in 'ABC-'})
    d = np.array([M[i]['ridge'] - rec[i]['height'] for i in T if M[i]['q'] == 'A']); a = abs(d)
    print(f'mark A, ridge against survey: {len(d)} buildings, middle difference {np.median(d):+.2f} m, middle error {np.median(a):.2f} m, '
          f'nine in ten within {np.percentile(a, 90):.2f} m, {100 * (a < .5).mean():.0f} % within 0.5 m, {100 * (a < 1).mean():.0f} % within 1 m')
    for i in sorted((i for i in T if M[i]['q'] == 'A'), key=lambda i: -abs(M[i]['ridge'] - rec[i]['height']))[:10]:
        print(f"  {i}: scan {M[i]['ridge']}, survey {rec[i]['height']}, {rec[i]['kind']}, {rec[i]['area']} m2, ground falls {M[i]['fall']} m")


if __name__ == '__main__':
    if sys.argv[1] == 'cut':
        cut(sys.argv[2], sys.argv[3:])
    elif sys.argv[1] == 'test':
        test(sys.argv[2])
    else:
        read(sys.argv[2], sys.argv[3], sys.argv[5] if '--town' in sys.argv else None)
