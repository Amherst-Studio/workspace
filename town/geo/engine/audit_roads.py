"""Road and walk edge defects, old polygons against the ground pages.

  ./run.sh py engine/audit_roads.py          (after ground.py)  -> records/road_defects.json

"old" edges are the raw centre-line buffers (plus survey drives, lots and raw survey walks);
"new" edges are the vector polygons ground.py rasterises. Centre-line samples are read from
pixels: the old land-cover page in world.bin against the R channel of out/ground.bin.
"""
import json, zlib, time, collections, math
import numpy as np
import shapely as s
from shapely.geometry.polygon import orient
import ground as g

KINDS = ('sharp_corners', 'tight_junction_corners', 'slivers', 'walk_gaps', 'centre_off_asphalt')
WEIGHT = dict(centre_off_asphalt=10, tight_junction_corners=3, slivers=2, walk_gaps=1, sharp_corners=1)
INDEX = PAGES = CENTRE = None

def turns(ring):
    p = ring[:-1]
    a = p - np.roll(p, 1, 0)
    b = np.roll(p, -1, 0) - p
    t = np.arctan2(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0], (a * b).sum(1))
    return p, t, np.hypot(*a.T), np.hypot(*b.T)

def inside(p, core):
    return (p[:, 0] >= core[0]) & (p[:, 0] < core[2]) & (p[:, 1] >= core[1]) & (p[:, 1] < core[3])

def edge_defects(road, junctions, core):
    sharp, tight = [], []
    for poly in g.polygons(road):
        poly = orient(s.simplify(poly, 0.2), 1.0)
        if poly.is_empty:
            continue
        for r in [poly.exterior, *poly.interiors]:
            c = s.get_coordinates(r)
            if len(c) < 4:
                continue
            p, t, la, lb = turns(c)
            core_m = inside(p, core)
            m = core_m & (np.abs(t) > math.radians(12)) & (la > 2) & (lb > 2)
            sharp.extend(p[m])
            if not len(junctions):
                continue
            # concave side of the pavement: more than 57 degrees turned inside 2 m means radius < 2 m
            concave = np.maximum(-t, 0)
            used = -1
            n = len(p)
            for i in np.nonzero(core_m & (concave > 0.05))[0]:
                if i <= used:
                    continue
                total, run, k = concave[i], 0.0, i
                while k + 1 < n and run + lb[k] <= 2.0:
                    run += lb[k]
                    k += 1
                    total += concave[k]
                if total > 1.0 and np.hypot(*(junctions[:, :2] - p[i]).T).min() < 14:
                    tight.append(p[i])
                    used = k
    return sharp, tight

def slivers(area, core):
    out = []
    if area.is_empty:
        return out
    for grid in (0.01, 0.03, 0.1):      # overlapping raw polygons can defeat exact overlay
        try:
            area = s.make_valid(s.set_precision(area, grid))
            opened = area.buffer(-0.6, quad_segs=4).buffer(0.6, quad_segs=4)
            narrow = s.difference(area, opened, grid_size=grid)
            break
        except s.errors.GEOSException:
            narrow = None
    if narrow is None:
        raise RuntimeError(f'overlay failed in {core}')
    thin = [p for p in g.polygons(narrow) if p.area > 0.5]
    thin += [s.Polygon(r) for p in g.polygons(area) for r in p.interiors if s.Polygon(r).area < 12]
    if thin:
        c = s.get_coordinates(s.point_on_surface(np.array(thin, dtype=object)))
        out = list(c[inside(c, core)])
    return out

def gaps(walk, paved, core):
    parts = g.polygons(walk)
    if len(parts) < 2:
        return []
    i, j = s.STRtree(parts).query(parts, predicate='dwithin', distance=1.6)
    keep = i < j
    if not keep.any():
        return []
    lines = s.shortest_line(parts[i[keep]], parts[j[keep]])
    lines = lines[s.length(lines) > 0.05]
    if not len(lines):
        return []
    mid = s.line_interpolate_point(lines, 0.5, normalized=True)
    s.prepare(paved)
    mid = mid[~s.intersects(paved, mid)]
    c = s.get_coordinates(mid)
    return list(c[inside(c, core)]) if len(c) else []

def old_paved(key, pts):
    """is the old land-cover ground paved (road colour, or impervious class) at these points"""
    spec = INDEX.get(f'{key[0]},{key[1]}')
    if not spec:
        return np.zeros(len(pts), bool)
    with open(g.STREAM + 'world.bin', 'rb') as f:
        f.seek(spec[0])
        d = zlib.decompress(f.read(spec[1]))
    n = 4 + int.from_bytes(d[:4], 'little')
    px = np.frombuffer(d[n:n + 288 * 288 * 4], np.uint8).reshape(288, 288, 4)
    c = np.clip(((pts - np.array(key) * 144.0) * 2).astype(int), 0, 287)
    v = px[c[:, 1], c[:, 0]].astype(float) / 255
    r, gg, b, a = v.T
    road = (b > r * .82) & (b > gg * .82) & ~(b > r * 1.65)
    return road | (np.round(a * 255) == 2)

def samples(key):
    core = (key[0] * 144, key[1] * 144, key[0] * 144 + 144, key[1] * 144 + 144)
    lines = CENTRE[0][np.sort(CENTRE[1].query(s.box(*core)))]
    out = []
    for l in lines:
        c = s.get_coordinates(s.line_interpolate_point(l, np.arange(1.0, s.length(l), 2.0)))
        if len(c):
            out.append(c[inside(c, core)])
    return np.concatenate(out) if out else np.zeros((0, 2))

def cell(key):
    w = g.W
    geo = g.geometry(key)
    box, jn = geo['box'], geo['junctions']
    core = (key[0] * 144, key[1] * 144, key[0] * 144 + 144, key[1] * 144 + 144)
    res = {'old': {}, 'new': {}}
    old_road = g.union(w.near('hull_r', box))
    old_vehicle = g.union(np.array([old_road, *w.near('drive', box), *w.near('lot', box)], dtype=object))
    old_walk = g.union(np.concatenate((w.near('wc', box), w.near('wb', box))))
    # the road outline after the same bend rounding the pages get
    rounded = []
    for p in g.polygons(geo['road']):
        rings = g.round_corners(g.rings_of(p))
        rounded.append(s.Polygon(rings[0], rings[1:]))
    new_road = g.union(g.polygons(np.array(rounded, dtype=object)))
    for name, road, vehicle, walk in (('old', old_road, old_vehicle, old_walk),
                                      ('new', new_road, geo['vehicle_g'], geo['walk_g'])):
        sharp, tight = edge_defects(road, jn, core)
        res[name] = dict(sharp_corners=sharp, tight_junction_corners=tight, slivers=slivers(vehicle, core),
                         walk_gaps=gaps(walk, vehicle, core), centre_off_asphalt=[])
    pts = samples(key)
    total = kept_old = 0
    if len(pts):
        res['old']['centre_off_asphalt'] = list(pts[~old_paved(key, pts)])
        page = g.decode(PAGES[0], PAGES[1][key])
        c = np.clip(np.rint((pts - np.array(key) * 144.0) / 0.5 + 0.5).astype(int), 0, 289)
        v = page[c[:, 1], c[:, 0]]
        ours = v[:, 3] >= 128
        res['new']['centre_off_asphalt'] = list(pts[ours & (v[:, 0] < 128)])
        total, kept_old = len(pts), int((~ours).sum())
    return res, total, kept_old

def main():
    global INDEX, PAGES, CENTRE
    import multiprocessing as mp
    t0 = time.time()
    g.load()
    INDEX = json.load(open(g.STREAM + 'index.bin'))
    PAGES = g.read_pages()
    lines = np.array([s.linestrings(c[1]) for c in g.W.centre], dtype=object)
    CENTRE = (lines, s.STRtree(lines))
    count = {'old': collections.Counter(), 'new': collections.Counter()}
    places = collections.defaultdict(collections.Counter)
    total = kept = 0
    with mp.get_context('fork').Pool(4) as pool:
        for res, n, k in pool.imap_unordered(cell, list(PAGES[1]), chunksize=8):
            total += n
            kept += k
            for name in count:
                for kind, pts in res[name].items():
                    count[name][kind] += len(pts)
                    if name == 'new':
                        for p in pts:
                            places[int(p[0] // 36), int(p[1] // 36)][kind] += 1
    worst = sorted(places.items(), key=lambda kv: (-sum(WEIGHT[k] * v for k, v in kv[1].items()), kv[0]))[:200]
    out = dict(note='x = map metres east, south = map metres south; places are 36 m squares of the NEW ground',
               cells=len(PAGES[1]), centre_samples=total, centre_samples_left_to_old_ground=kept,
               before={k: count['old'][k] for k in KINDS}, after={k: count['new'][k] for k in KINDS},
               worst=[dict(x=i * 36 + 18, south=j * 36 + 18,
                           score=sum(WEIGHT[k] * v for k, v in c.items()), **c) for (i, j), c in worst])
    json.dump(out, open(g.G + '/records/road_defects.json', 'w'), indent=1)
    print(f'{"":26}{"before":>9}{"after":>9}')
    for k in KINDS:
        print(f'{k:26}{count["old"][k]:9}{count["new"][k]:9}')
    print(f'centre samples {total}, of which left to the old ground (authority<50%) {kept}; {time.time() - t0:.0f} s')

if __name__ == '__main__':
    main()
