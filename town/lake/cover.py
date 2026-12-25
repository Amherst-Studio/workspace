"""What grows and lies on the ground -> out/ground/surface.bin (GWK1), cover.bin, trees.bin, adds to out/land.npz' neighbour out/cover.npz.   town/geo/run.sh py ../lake/cover.py
Trees are the tops found in the state's laser scan of 2015; whether a tree is a pine or a broadleaf comes from the 2025 picture, taken before the leaves came."""
import json, os, struct, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ground as g; from ground import *
import places as pl
CODE = dict(wood=0, meadow=1, lawn=2, marsh=3, sand=4, water=5, yard=6, bare=7); TREES = ['white_pine_1', 'hemlock_1', 'red_oak_1', 'red_maple_1', 'sugar_maple_1', 'sugar_maple_2', 'paper_birch_1', 'elm_1']
W1, H1 = (NX - 1) * 3, (NY - 1) * 3; m1 = lambda gs: np.asarray(paint(gs, W1, H1, GX + .5, GY + .5, 1.)) > 0                      # 1 m cells over the whole strip
PUBLIC = [q for a, p in layer('build') for q in polys(a) if q.intersects(STRIP)]                       # outlines as published; records.py moves them onto the roofs of the scan
RECS = json.load(open(OUT + '/buildings.json')) if os.path.exists(OUT + '/buildings.json') else []; BUILD = [Polygon([(r['origin'][0] + x, r['origin'][1] - y) for x, y in r['ring']]) for r in RECS] or PUBLIC
PLACED = json.load(open(OUT + '/houses.json')) if os.path.exists(OUT + '/houses.json') else []; DECKS = [Polygon(np.reshape(h['foot'], (-1, 2))) for h in PLACED if h.get('foot')]              # decks, porches and their stairs
STREET = [r['l'].buffer(r['w'] / 2 if not r['paved'] else max(2.85, r['w'] / 2), cap_style=2) for r in ROADS]; ALLROAD = unary_union(STREET)
def picture():
    """The spring picture at 1 m over the strip, 0 where there is none."""
    A = np.zeros((H1, W1, 3), np.float32)
    for n, x, y in (('pa', 6100, -13500), ('pb', 6500, -11500)):
        P = np.asarray(Image.open(f'{RAW}/{n}.jpg').convert('RGB'), np.float32); a, b = max(0, y - GY), max(0, x - GX); c, d = a - (y - GY), b - (x - GX); h, w = min(H1 - a, P.shape[0] - c), min(W1 - b, P.shape[1] - d); A[a:a + h, b:b + w] = P[c:c + h, d:d + w]
    return A
def paved(A):
    """Drives and yards: the sealed ground of the 2016 land cover less roads and houses, its ragged outline cleaned."""
    imp = unary_union([shapely.make_valid(a) for a, p in layer('cover') if p['COVERNAME'] == 'Impervious' and a.intersects(STRIP)]).intersection(STRIP); own = unary_union([Polygon(p) for p in (pl.LOT, pl.UPPER, pl.BOATLOT, pl.RAMP, pl.BEACH)] + [LineString(pl.PARKDRIVE[0]).buffer(pl.PARKDRIVE[1] / 2)])
    d = imp.difference(unary_union([ALLROAD.buffer(1.7), unary_union(BUILD).buffer(1.1), own.buffer(2), LAKE.buffer(4)])).buffer(-.9).buffer(1.5).buffer(-.6).simplify(.3); out = []
    for p in polys(d):
        if p.area < 16 or p.distance(ALLROAD) < 2.5 and p.buffer(-1.3).area < .12 * p.area + 4 or p.distance(ALLROAD) < 2.5 and min(b.distance(p) for b in BUILD) > 14 and p.area < 150: continue                # slivers along a road are its own ragged edge
        c = np.array([A[int(np.clip(y - GY, 0, H1 - 1)), int(np.clip(x - GX, 0, W1 - 1))] for x, y in [(p.bounds[0] + (p.bounds[2] - p.bounds[0]) * a, p.bounds[1] + (p.bounds[3] - p.bounds[1]) * b) for a in (.2, .35, .5, .65, .8) for b in (.2, .35, .5, .65, .8)] if p.contains(Point(x, y))] or [[140, 140, 140]]).mean(0)
        out.append(('asphalt' if c.mean() < 128 and abs(c[0] - c[2]) < 14 else 'gravel', p))
    BT = shapely.STRtree(BUILD); P = [p for _, p in out]; PT = shapely.STRtree(P); n = 0; allr = [r['l'] for r in ROADS]; RT = shapely.STRtree(allr)
    for b in BUILD:                                                                                     # a house nobody could drive to gets a drive to the nearest road
        if b.area < 45 or b.distance(ALLROAD) > 75 or len(PT.query(b.buffer(2.6), predicate='intersects')) or b.distance(ALLROAD) < 6 or b.distance(LAKE) < .5: continue
        r = allr[RT.nearest(b)]; c = b.centroid; q = r.interpolate(r.project(c)); e = shapely.ops.nearest_points(b.exterior, q)[0]; s = 1 if zlib.crc32(b.wkb) & 1 else -1; dx, dy = q.x - e.x, q.y - e.y; L = np.hypot(dx, dy); off = min(3.5, L * .12) * s; m = ((e.x + q.x) / 2 - dy / L * off, (e.y + q.y) / 2 + dx / L * off); l = LineString(bezier((e.x, e.y), m, (q.x, q.y))); s_ = l.buffer(1.5, cap_style=2).union(e.buffer(3)).difference(unary_union([ALLROAD, b.buffer(.9)] + [BUILD[k].buffer(.6) for k in BT.query(l.buffer(3), predicate='intersects')])).difference(LAKE.buffer(3)); n += 1
        out += [('gravel', p) for p in polys(s_) if p.area > 8]
    print('drives and yards', len(out), 'of them added', n, 'asphalt', sum(k == 'asphalt' for k, _ in out)); return out
def bezier(a, m, b): return [((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * m[0] + t * t * b[0], (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * m[1] + t * t * b[1]) for t in np.linspace(0, 1, 9)]
def surfaces(dr):
    park = LineString(pl.PARKDRIVE[0]).buffer(pl.PARKDRIVE[1] / 2, cap_style=2); A = [p for k, p in dr if k == 'asphalt'] + [r['l'].buffer(max(2.85, r['w'] / 2)) for r in ROADS if r['paved']] + [Polygon(pl.BOATLOT)]; B = [p for k, p in dr if k == 'gravel'] + [r['l'].buffer(r['w'] / 2) for r in ROADS if not r['paved']] + [park, Polygon(pl.LOT), Polygon(pl.UPPER), Polygon(pl.RAMP)]; C = [LineString(l).buffer(w / 2) for l, w in pl.WALKS]
    A, B, C = (unary_union(q).buffer(.8).buffer(-1.6).buffer(.8) if k < 2 else unary_union(q) for k, q in enumerate((A, B, C))); B = B.difference(A); return A, C, B
def pages(S):
    """town/geo/GEO.md, 'GWK1': half-metre distance fields for asphalt, concrete and gravel in every cell of the strip."""
    T = [shapely.STRtree(polys(q)) for q in S]; body = b''; head = []; k = sorted(N)
    for i, j in k:
        x0, y0 = i * CELL, j * CELL; P = np.zeros((290, 290, 4), np.uint8); P[..., 3] = 255
        for c, t in enumerate(T):
            near_ = t.geometries[t.query(box(x0 - 4, y0 - 4, x0 + CELL + 4, y0 + CELL + 4))]
            if not len(near_): continue
            m = np.asarray(paint(near_, 1220, 1220, x0 - 4.1875, y0 - 4.1875, .125)) > 0; d = (ND.distance_transform_edt(m) - ND.distance_transform_edt(~m)) * .125; q = (np.round((np.arange(290) - .5) * .5 / .125 + 33.5).astype(int)); P[..., c] = np.clip(128 + 60 * d[q][:, q], 0, 255)
        z = zlib.compressobj(9, zlib.DEFLATED, -15); z = z.compress(P.tobytes()) + z.flush(); head.append((i, j, len(z))); body += z
    f = open(OUT + '/ground/surface.bin', 'wb'); f.write(struct.pack('<Ii', 0x314b5747, len(k))); p = 8 + 12 * len(k)
    for i, j, n in head: f.write(struct.pack('<hhii', i, j, p, n)); p += n
    f.write(body); f.close(); print('surface pages', len(k), round(p / 1e6, 2), 'MB')
def cover(S, A):
    C = np.full((H1, W1), CODE['wood'], np.uint8); im = Image.fromarray(C); name = {'Developed Open Space': 'lawn', 'Grassland': 'meadow', 'Pasture/Hay': 'meadow', 'Cultivated': 'meadow', 'Scrub/Shrub': 'meadow', 'Palustrine Emergent Wetland': 'marsh', 'Palustrine Scrub/Shrub Wetland': 'marsh', 'Palustrine Aquatic Bed': 'marsh', 'Bare Land': 'yard', 'Impervious': 'yard'}
    for a, p in sorted(((shapely.make_valid(a), p) for a, p in layer('cover') if p['COVERNAME'] in name and a.intersects(STRIP)), key=lambda q: -q[0].area): paint([a.buffer(.6).buffer(-.6)], W1, H1, GX + .5, GY + .5, 1., CODE[name[p['COVERNAME']]], im)
    for a, p in layer('wetp'):
        if p['IT_VALDESC'] in ('DEEP MARSH', 'SHALLOW MARSH MEADOW OR FEN', 'SHRUB SWAMP') and a.intersects(STRIP): paint([shapely.make_valid(a).difference(MAINLAKE)], W1, H1, GX + .5, GY + .5, 1., CODE['marsh'], im)
    b = unary_union(BUILD); paint([b.buffer(7).buffer(4).buffer(-4)], W1, H1, GX + .5, GY + .5, 1., CODE['lawn'], im) if 0 else None; paint([Polygon(pl.BEACH), Polygon(pl.VOLLEY)], W1, H1, GX + .5, GY + .5, 1., CODE['sand'], im); paint([LAKE] + [p for p, _ in PONDS], W1, H1, GX + .5, GY + .5, 1., CODE['water'], im); C = np.asarray(im).copy(); near_house = m1([b.buffer(9)]); C[near_house & (C == CODE['wood'])] = CODE['yard']; return C
def trees(C, S, A, dr):
    P = np.load(RAW + '/pts.npy', mmap_mode='r'); Z = np.zeros((H1, W1), np.float32)
    for a in range(0, len(P), 6_000_000):
        p = P[a:a + 6_000_000]; p = p[(p['c'] != 7) & (p['c'] != 18) & (p['c'] != 9)]; i, j = np.floor(p['x'] - GX).astype(int), np.floor(p['y'] - GY).astype(int); m = (i >= 0) & (i < W1) & (j >= 0) & (j < H1); p, i, j = p[m], i[m], j[m]; h = p['z'] + DATUM - DEM[(p['y'] - DY).astype(int), (p['x'] - DX).astype(int)]; k = h < 42; np.maximum.at(Z, (j[k], i[k]), h[k])
    hole = Z < 2; Z = np.where(hole & (ND.median_filter(Z, 3) > 4), ND.median_filter(Z, 3), Z); F = ND.gaussian_filter(Z, .8); top = np.zeros(F.shape, bool)
    for lo, hi, r in ((3.5, 9, 1), (9, 15, 2), (15, 45, 2)): u, v = np.mgrid[-r:r + 1, -r:r + 1]; top |= (F == ND.maximum_filter(F, footprint=u * u + v * v <= r * r + .5)) & (F >= lo) & (F < hi)
    free = ~(m1([unary_union(BUILD).buffer(1.6), unary_union(DECKS).buffer(.7) if DECKS else Polygon(), S[0].buffer(1.1), S[1].buffer(.9), S[2].buffer(.9), Polygon(pl.BEACH), LAKE.buffer(-.2)] + [p for p, _ in PONDS])) & m1([STRIP]); j, i = np.nonzero(top & free & (C != CODE['water'])); h = ND.maximum_filter(Z, 3)[j, i]
    G = ND.gaussian_filter(A[..., 1] - A[..., 0], 1.4); E = ND.gaussian_filter(A.mean(2), 1.4); pine = G[j, i] > 1.5; R = np.random.default_rng(1863); n = [ND.zoom(R.random((H1 // 60 + 3, W1 // 60 + 3)), 60, order=1)[:H1, :W1][j, i] for _ in range(3)]; r = R.random(len(j)); wet = ND.uniform_filter((C == CODE['marsh']).astype(float), 25)[j, i] > .05; dl = ND.distance_transform_edt(~m1([LAKE]))[j, i]; sp = np.zeros(len(j), int)
    slope = np.hypot(*np.gradient(ND.gaussian_filter(DEM[GY - DY:GY - DY + H1, GX - DX:GX - DX + W1], 6)))[j, i]; hem = np.clip(.12 + .5 * (n[0] - .4) + .9 * slope - .02 * np.maximum(h - 20, 0) - .3 * (dl < 25), .03, .75); sp[pine] = (r < hem)[pine]; b = ~pine; birch = np.where(dl < 40, .3, .08 + .25 * (n[1] > .62)); q = np.where(r < birch, 6, np.where(wet | (n[2] > .6) & (r < .75), 3, np.where((n[2] < .25) & (r > .5), 4 + (r > .75), np.where(r > .32 + .3 * n[1], 2, 3)))); q = np.where((h > 21) & (q == 6), 2, q); sp[b] = q[b]
    c = 1.2 + .11 * h; o = np.argsort(-h); X, Y = i + GX + .5 + R.uniform(-.3, .3, len(i)), j + GY + .5 + R.uniform(-.3, .3, len(i)); T = np.c_[sp, X, Y, R.uniform(0, 360, len(i)), h][o]; keep = np.ones(len(T), bool); t = cKDTree(T[:, 1:3]); near2 = t.query_pairs(2.2, output_type='ndarray'); keep[near2.max(1)] = False; T = T[keep]; print('trees', len(T), dict(zip(TREES, np.bincount(T[:, 0].astype(int), minlength=8).tolist())), 'per ha of wood', round(len(T) / ((C == 0).sum() / 1e4 * STRIP.area / (H1 * W1 / 1)) if 0 else len(T) / ((STRIP.area - LAKE.area) / 1e4)), 'heights', np.percentile(T[:, 4], [5, 50, 95]).round(1)); return T, Z
def write_trees(T, name='trees.bin'):
    """'LKT1', count of cells; per cell i, j, first tree, trees; then 12 bytes a tree: kind u8, seed u8, x and y in cm from the cell's corner u16, height in cm u16, heading u16 (65536 a turn), rank u16 (0 the tallest of its cell)."""
    k = sorted(N); f = open(f'{OUT}/ground/{name}', 'wb'); f.write(struct.pack('<4si', b'LKT1', len(k))); B = b''; n = 0; ci, cj = np.floor(T[:, 1] / CELL).astype(int), np.floor(T[:, 2] / CELL).astype(int); R = np.random.default_rng(5)
    for i, j in k:
        t = T[(ci == i) & (cj == j)]; t = t[np.argsort(-t[:, 4])]; a = np.zeros(len(t), np.dtype([('k', 'u1'), ('s', 'u1'), ('x', '<u2'), ('y', '<u2'), ('h', '<u2'), ('a', '<u2'), ('r', '<u2')])); a['k'] = t[:, 0]; a['s'] = R.integers(0, 256, len(t)); a['x'] = np.round((t[:, 1] - i * CELL) * 100); a['y'] = np.round((t[:, 2] - j * CELL) * 100); a['h'] = np.round(t[:, 4] * 100); a['a'] = t[:, 3] / 360 * 65535; a['r'] = np.arange(len(t)); f.write(struct.pack('<hhii', i, j, n, len(t))); B += a.tobytes(); n += len(t)
    f.write(B); f.close()
if __name__ == '__main__':
    A = picture(); dr = paved(A); S = surfaces(dr); pages(S); C = cover(S, A); T, Z = trees(C, S, A, dr); T = T[~shapely.contains(ALLROAD.buffer(.4), shapely.points(T[:, 1], T[:, 2]))]; write_trees(T); k = sorted(N); f = open(OUT + '/ground/cover.bin', 'wb'); f.write(struct.pack('<4sii', b'LKC1', len(k), 72))
    for i, j in k: f.write(struct.pack('<hh', i, j)); a, b = (j - J0) * 144, (i - I0) * 144; f.write(C[a:a + 144:2, b:b + 144:2].tobytes())
    f.close(); ins = m1([STRIP.buffer(8)]); np.savez_compressed(OUT + '/cover.npz', x0=GX, y0=GY, cover=np.where(ins, C, 0).astype(np.uint8), trees=T.astype(np.float32), names=np.array(TREES)); json.dump(dict(codes=CODE, trees=TREES, surfaces={n: [pack(p) for p in polys(q)] for n, q in zip(('asphalt', 'concrete', 'gravel'), S)}), open(OUT + '/cover.json', 'w'), separators=(',', ':')); print({k: round((C == v).sum() / 1e4, 1) for k, v in CODE.items()}, 'ha in the frame')
