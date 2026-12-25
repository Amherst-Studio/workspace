"""Build Mac only: cut the game's own street map into small files for cloud sessions -> town/map/<area>.npz + .png
kind (uint8, 0.5 m, row 0 = north edge): 0 open ground, 1 building, 2 street, 3 other asphalt (parking, drives, alleys),
4 walk or sidewalk. bld (uint16): index+1 into `ids`. height (float32, 4 m grid, metres). x0,y0 = game map metres of the
north-west corner; map x grows east, y grows SOUTH. roads: list of (name, type, widths, points)."""
import json, os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)) + '/../' + d for d in ('engine', 'lib')]
import numpy as np, shapely
from shapely.geometry import Polygon, LineString
import ground as GR, pavement as PV, terrain as TR
OUT = sys.argv[1]; ONLY = sys.argv[2:]; S = .5; HALF = [2.85, 4.3, 5, 5.9, 7]
R = json.load(open(GR.G + '/records/buildings.json')); roads = json.load(open(GR.STREAM + 'routes.bin'))['roads']
for name, x0, y0, x1, y1 in (('downtown', -800, 1050, 60, 2060), ('umass-core', -1500, -560, -560, 460), ('malls', -3500, 3200, -2400, 4350)):
    if ONLY and name not in ONLY: continue
    X, Y = np.meshgrid(np.arange(x0 + S / 2, x1, S), np.arange(y0 + S / 2, y1, S)); asph = np.zeros(X.shape, bool); walk = asph.copy()
    I, J = np.floor(X / GR.CELL).astype(int), np.floor(Y / GR.CELL).astype(int); PV._load(); owned = 0
    for i in range(I.min(), I.max() + 1):
        for j in range(J.min(), J.max() + 1):
            m = (I == i) & (J == j); k = np.clip(np.rint((X[m] - i * GR.CELL) / GR.STEP + .5).astype(int), 0, GR.N - 1); r = np.clip(np.rint((Y[m] - j * GR.CELL) / GR.STEP + .5).astype(int), 0, GR.N - 1)
            p = PV._page('new', (i, j)); o = PV._page('old', (i, j)); a = np.zeros(m.sum(), bool); w = a.copy(); full = a.copy()
            if p is not None: q = p[r, k]; own = q[:, 3] > 0; a |= own & (q[:, 0] >= 128); w |= own & (q[:, 1] >= 128); full = q[:, 3] == 255; owned += own.sum()
            if o is not None: q = o[r, k]; a |= ~full & (q[:, 2] > 128); w |= ~full & (q[:, 3] > 128)
            asph[m] = a; walk[m] = w
    kind = np.where(walk, 4, np.where(asph, 3, 0)).astype(np.uint8); keep = []
    box = shapely.box(x0, y0, x1, y1)
    for road in roads:
        a = road[2]
        if len(a) < 4: continue
        l = LineString(list(zip(a[::2], a[1::2])))
        if not l.intersects(box): continue
        wd = road[3] if len(road) > 3 and isinstance(road[3], list) else None
        keep.append([road[0], road[1], wd, [round(float(v), 2) for v in a]])
        g = l.buffer(HALF[road[1]]); b = g.bounds; c0, c1 = [int(np.clip((v - x0) / S, 0, X.shape[1])) for v in (b[0], b[2] + 1)]; r0, r1 = [int(np.clip((v - y0) / S, 0, X.shape[0])) for v in (b[1], b[3] + 1)]
        if c1 > c0 and r1 > r0: v = kind[r0:r1, c0:c1]; v[(v == 3) & shapely.contains_xy(g, X[r0:r1, c0:c1], Y[r0:r1, c0:c1])] = 2
    bld = np.zeros(X.shape, np.uint16); ids = []
    for r in R:
        g = Polygon([(r['origin'][0] + a, r['origin'][1] - b) for a, b in r['ring']]).buffer(0)
        if not g.intersects(box): continue
        ids.append(r['id']); b = g.bounds; c0, c1 = [int(np.clip((v - x0) / S, 0, X.shape[1])) for v in (b[0], b[2] + 1)]; r0, r1 = [int(np.clip((v - y0) / S, 0, X.shape[0])) for v in (b[1], b[3] + 1)]
        m = shapely.contains_xy(g, X[r0:r1, c0:c1], Y[r0:r1, c0:c1]); kind[r0:r1, c0:c1][m] = 1; bld[r0:r1, c0:c1][m] = len(ids)
    H = np.array([[TR.height(x, y) for x in np.arange(x0, x1 + 4, 4.)] for y in np.arange(y0, y1 + 4, 4.)], np.float32)
    np.savez_compressed(f'{OUT}/{name}.npz', kind=kind, bld=bld, ids=np.array(ids), height=H, x0=x0, y0=y0, step=S, roads=json.dumps(keep))
    from PIL import Image
    pal = np.array([[126, 160, 96], [150, 70, 60], [70, 70, 78], [130, 130, 140], [225, 220, 205]], np.uint8); Image.fromarray(pal[kind][::2, ::2]).save(f'{OUT}/{name}.png')
    print(name, kind.shape, 'share by kind', [round(float((kind == k).mean()), 3) for k in range(5)], 'owned', owned, 'buildings', len(ids), 'roads', len(keep), 'height', H.min(), H.max(), os.path.getsize(f'{OUT}/{name}.npz') // 1024, 'KB')
