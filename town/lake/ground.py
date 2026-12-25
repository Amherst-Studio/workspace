"""Land and lake bed, roads and ground cover -> out/land.npz (for the scripts), out/ground/*.bin, out/land.json (for the game).   town/geo/run.sh py ../lake/ground.py
All on the game's own lattice: a vertex every 3 m, cells of 48 x 48, x and y whole multiples of 3 m. See INTEGRATE.md for the files."""
import json, os, struct, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lk import *
from places import APRON, RAMP, RAMP_END
from scipy import ndimage as ND
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
from PIL import Image, ImageDraw
polys = lambda g: [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area > 0]; lines = lambda g: [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'LineString' and p.length > .5]
N = near(); I0, I1, J0, J1 = min(i for i, j in N), max(i for i, j in N) + 1, min(j for i, j in N), max(j for i, j in N) + 1; GX, GY = I0 * CELL, J0 * CELL; NX, NY = (I1 - I0) * 48 + 1, (J1 - J0) * 48 + 1
xs, ys = GX + 3. * np.arange(NX), GY + 3. * np.arange(NY); STRIP = unary_union([box(i * CELL, j * CELL, (i + 1) * CELL, (j + 1) * CELL) for i, j in N]); XY = np.stack(np.meshgrid(xs, ys), -1)
DEM = np.load(RAW + '/dem.npy') + np.float32(DATUM); DX, DY = 5000, -14600                             # sample (row, column) is the ground at the middle of its square metre
def dem(x, y, a=None): return ND.map_coordinates(DEM if a is None else a, [np.asarray(y, float) - DY - .5, np.asarray(x, float) - DX - .5], order=1, mode='nearest')
def region(m, x0, y0, s=1., smooth=.9, tol=.35):
    """Cells -> smooth polygons."""
    B = []
    for j in range(m.shape[0]):
        d = np.flatnonzero(np.diff(np.concatenate([[0], m[j].astype(np.int8), [0]]))); B += [box(x0 + a * s, y0 + j * s, x0 + b * s, y0 + (j + 1) * s) for a, b in zip(d[::2], d[1::2])]
    return unary_union(B).buffer(smooth).buffer(-2 * smooth).buffer(smooth).simplify(tol)
def paint(gs, w=NX, h=NY, x0=GX, y0=GY, s=3., v=1, im=None):
    """Polygons -> cells of size s; a cell counts when its middle (for the lattice: its vertex) lies inside."""
    im = im or Image.new('L', (w, h)); d = ImageDraw.Draw(im); q = lambda c: [((x - x0) / s, (y - y0) / s) for x, y in np.asarray(c)[:, :2]]
    for g in gs:
        for p in polys(g):
            if not p.interiors: d.polygon(q(p.exterior.coords), fill=v); continue
            t = Image.new('L', (w, h)); e = ImageDraw.Draw(t); e.polygon(q(p.exterior.coords), fill=255); [e.polygon(q(r.coords), fill=0) for r in p.interiors]; im.paste(v, (0, 0), t)       # a hole must not rub out what lies in it
    return im
PARKPOND = [(6645.4, -12817), (6647, -12796), (6642.4, -12784), (6665, -12773.5), (6675.4, -12770.5), (6668, -12764.5), (6647, -12763), (6630.4, -12761.5), (6621.4, -12766), (6624.4, -12775), (6635, -12787), (6639.4, -12808)]   # traced on the 2025 picture
# ---- water: whatever lies perfectly level in the elevation model
def waters():
    y0, y1, x0, x1 = GY - DY, GY + (NY - 1) * 3 - DY, GX - DX, GX + (NX - 1) * 3 - DX; Z = DEM[y0:y1, x0:x1]; flat = ND.maximum_filter(Z, 3) - ND.minimum_filter(Z, 3) < .006; L, n = ND.label(flat); size = np.bincount(L.ravel()); out = []; big = None
    lk = np.abs(Z - LEVEL) < .03; lk = ND.binary_dilation(flat, np.ones((3, 3))) & lk; island = [Polygon(g.coords) for g, p in layer('bathy') if p['SHORE'] and g.length < 400]; g = region(lk, GX, GY); lake_ = unary_union([p for p in polys(g) if p.area > 90 and p.distance(lake()) < 60])
    for k in range(1, n + 1):
        if size[k] < 220: continue
        m = L == k; z = float(np.median(Z[m]))
        if abs(z - LEVEL) < .05: continue
        w = region(ND.binary_dilation(m, np.ones((3, 3))), GX, GY)
        for p in polys(w):
            if p.area > 180 and p.length / p.area ** .5 < 14: out.append((p, z))
    out.append((Polygon(PARKPOND), 253.8 + DATUM)); return lake_.difference(unary_union(island).buffer(1)), island, out
LAKE, ISLAND, PONDS = waters(); MAINLAKE = max(polys(LAKE), key=lambda p: p.area)
print('water: lake', round(LAKE.area / 1e4, 2), 'ha in', len(polys(LAKE)), 'parts, island', [round(p.area) for p in ISLAND], 'ponds', [(round(p.area), round(z, 2), [round(v) for v in p.centroid.coords[0]]) for p, z in PONDS], flush=True)
# ---- roads: name, type and width as town/map has them; unpaved lanes keep their real width
def roads():
    out = []
    for g, p in layer('roads'):
        for l in lines(g.intersection(STRIP)):
            w = (p['SURFACE_WD'] or 0) * FOOT; paved = p['SURFACE_TP'] in (5, 6); out.append(dict(name=(p['STREETNAME'] or 'lane').title(), w=round(w, 1) if w > 2.4 else 3.4, paved=paved, l=l, main=p['CLASS'] == 4))
    done = []
    for k in {(r['name'], r['w'], r['paved'], r['main']) for r in out}:
        m = unary_union([r['l'] for r in out if (r['name'], r['w'], r['paved'], r['main']) == k]); m = linemerge(m) if m.geom_type != 'LineString' else m; done += [dict(name=k[0], w=k[1], paved=k[2], main=k[3], l=smooth(l)) for l in lines(m)]
    for r in done:                                                                                      # the public lines leave gaps of a few metres at some junctions
        for e in (0, -1):
            c = Point(r['l'].coords[e]); o = min((q['l'] for q in done if q is not r), key=lambda l: l.distance(c)); d = o.distance(c)
            if .3 < d < 5: n = shapely.ops.nearest_points(o, c)[0].coords[0]; r['l'] = LineString([n, *r['l'].coords] if e == 0 else [*r['l'].coords, n])
    return sorted(done, key=lambda r: (not r['main'], not r['paved'], -r['l'].length))
def smooth(l, s=5.):
    """Corners of the public line rounded; the ends stay where they are."""
    n = max(2, int(l.length / 2)); P = np.array([l.interpolate(t, normalized=True).coords[0] for t in np.linspace(0, 1, n + 1)]); k = s / (l.length / n); A = P[0], P[-1]; Q = ND.gaussian_filter1d(np.r_[2 * A[0] - P[1:][::-1], P, 2 * A[1] - P[:-1][::-1]], k, 0)[n:2 * n + 1] if l.length > 12 else P; Q[0], Q[-1] = A; return LineString(np.round(LineString(Q).simplify(.06).coords, 2))
ROADS = roads(); print('roads', len(ROADS), {t: round(sum(r['l'].length for r in ROADS if (r['main'], r['paved']) == t)) for t in ((True, True), (False, True), (False, False))}, flush=True)
def profile(r):
    """Height along a road each metre: gaps the elevation model leaves at bridges and culverts closed, bumps shorter than a car's length gone."""
    n = max(2, int(r['l'].length)); P = np.array([r['l'].interpolate(t, normalized=True).coords[0] for t in np.linspace(0, 1, n + 1)]); z = dem(*P.T); s = min(9, n / 4); m = min(23, n // 2 * 2 - 1); c = ND.grey_closing(z, m, mode='nearest') if m > 3 else z; z = np.where(c - z > .5, c, z); return P, ND.gaussian_filter1d(z, s, mode='nearest')
# ---- depth: the state's sounding contours, filled in by a membrane, deepest place 35 ft
def bed():
    x0, y0, x1, y1 = [int(v // 3) for v in LAKE.bounds]; x0 -= 2; y0 -= 2; w, h = x1 - x0 + 5, y1 - y0 + 5; inside = np.asarray(paint([LAKE], w, h, x0 * 3, y0 * 3)) > 0; D = np.full((h, w), np.nan); D[~inside] = 0
    for g, p in layer('bathy'):
        if p['SHORE']: continue
        for t in np.arange(0, g.length, 1.): c = g.interpolate(t); D[round(c.y / 3) - y0, round(c.x / 3) - x0] = p['DEPTH'] * FOOT
        if p['DEPTH'] == 30: deep = np.asarray(paint([Polygon(g.coords)], w, h, x0 * 3, y0 * 3)) > 0
    r = ND.distance_transform_edt(deep & np.isnan(D)); c = np.unravel_index(r.argmax(), r.shape); m = r > r.max() * .82; D[m] = 35 * FOOT; f = np.isnan(D); ix = -np.ones(D.shape, int); ix[f] = np.arange(f.sum()); R, C, V = [], [], []; b = np.zeros(f.sum()); J, I = np.nonzero(f)
    R += [ix[J, I]]; C += [ix[J, I]]; V += [np.full(len(J), 4.)]
    for dj, di in ((0, 1), (0, -1), (1, 0), (-1, 0)): q = ix[J + dj, I + di]; k = q >= 0; R.append(ix[J, I][k]); C.append(q[k]); V.append(np.full(k.sum(), -1.)); np.add.at(b, ix[J, I][~k], D[J + dj, I + di][~k])
    D[f] = spsolve(coo_matrix((np.concatenate(V), (np.concatenate(R), np.concatenate(C)))).tocsc(), b); S = ND.gaussian_filter(D, 1.6); e = ND.distance_transform_edt(inside) * 3; D = np.where(e > 9, S, D)
    X, Y = np.meshgrid((x0 + np.arange(w)) * 3., (y0 + np.arange(h)) * 3.)
    for x, y, a, b_, turn, top in SHOALS: c, s = np.cos(np.radians(turn)), np.sin(np.radians(turn)); u, v = (X - x) * c + (Y - y) * s, -(X - x) * s + (Y - y) * c; t = np.exp(-((u / a) ** 2 + (v / b_) ** 2) ** 1.5); D = np.where(D > top, D * (1 - t) + top * t, D)
    return x0 * 3, y0 * 3, np.where(inside, np.maximum(D, np.minimum(.22 + .09 * (e - 3), .75)), 0), inside
SHOALS = [(7334, -12040, 24, 7, 90, .3), (7332, -12003, 20, 14, 70, .35), (7277, -12072, 28, 11, -48, .9), (7168, -11970, 24, 8, 12, 1.), (6993, -12894, 12, 9, 80, .8), (7004, -12925, 13, 8, 90, .7)]   # pale bars on the 2025 picture: x, y, half length, half width, turn, depth on top
def main():
    os.makedirs(OUT + '/ground', exist_ok=True); H = dem(XY[..., 0], XY[..., 1], ND.gaussian_filter(DEM, .8)); W = np.zeros(H.shape); T = np.zeros(H.shape); taken = np.zeros(H.shape)
    # old ground: heights as survey.bin makes them (6 m samples, steps of 5 cm), then bent to the new ground over 150 m
    old = np.round(dem(XY[::2, ::2, 0], XY[::2, ::2, 1]) / .05) * .05; o = ND.zoom(old, 2, order=1, grid_mode=False)[:NY, :NX] if 0 else np.repeat(np.repeat(old, 2, 0), 2, 1)[:NY, :NX]
    o[1::2] = (o[:-1:2] + o[2::2]) / 2; o[:, 1::2] = (o[:, :-1:2] + o[:, 2::2]) / 2; edge = None
    if os.path.exists(D + '/edge/edge.npz'): edge = np.load(D + '/edge/edge.npz', allow_pickle=False); o = from_edge(edge, o)
    PR = [profile(r) for r in ROADS]
    for i, r in enumerate(ROADS):                                                                       # a road that ends on another one ends at its height
        P, z = PR[i]; n = len(z); s = r['l'].length / max(1, n - 1); far_ = min(32., r['l'].length * .8); d0 = 0, 0
        for e, k in ((0, 0), (1, n - 1)):
            c = Point(P[k]); oth = min((q for q in range(len(ROADS)) if q != i and ROADS[q]['l'].distance(c) < 1.5 and (q < i or not any(Point(v).distance(c) < 1.5 for v in (ROADS[q]['l'].coords[0], ROADS[q]['l'].coords[-1])))), default=None)
            if oth is not None: j = np.argmin(np.hypot(*(PR[oth][0] - P[k]).T)); t = np.clip(1 - np.maximum(np.abs(np.arange(n) - k) * s - ROADS[oth]['w'] / 2 - 1.5, 0) / far_, 0, 1); z = z + (PR[oth][1][j] - z[k]) * t * t * (3 - 2 * t)
        PR[i] = P, z
    for r, (P, z) in zip(ROADS, PR):                                                                    # carve each road: level across, blending into the land beside it
        t = cKDTree(P); d, k = t.query(XY.reshape(-1, 2), distance_upper_bound=r['w'] / 2 + 8); d = d.reshape(H.shape); k = np.minimum(k, len(z) - 1).reshape(H.shape); f = r['w'] / 2 + (1.9 if r['paved'] else 1.2); w = np.clip(1 - (d - f) / 5.5, 0, 1); w = w * w * (3 - 2 * w); w[~np.isfinite(d)] = 0
        w *= 1 - taken * (0 if r['main'] else 1); T += w * z[k]; W += w; taken = np.maximum(taken, w)
    road = np.divide(T, W, out=H.copy(), where=W > 1e-6); G = H * (1 - taken) + road * taken
    lk_ = np.asarray(paint([LAKE])) > 0; out_d = ND.distance_transform_edt(~lk_) * 3; shore = (~lk_) & (out_d < 7); G[shore] = np.maximum(G[shore], LEVEL + .12 + .03 * out_d[shore]); island = np.asarray(paint([p.buffer(1.5) for p in ISLAND])) > 0; e = ND.distance_transform_edt(island) * 3; G[island] = LEVEL + .15 + np.minimum(1.1, .13 * e[island])
    bx, by, depth, inside = bed(); a, b = (by - GY) // 3, (bx - GX) // 3; sl = np.s_[a:a + depth.shape[0], b:b + depth.shape[1]]; Q = np.zeros(H.shape); Q[sl] = depth; Q[~lk_] = 0; G = np.where(lk_, LEVEL - Q, G)
    a, b = np.array(APRON[0]), np.array(APRON[1]); u = (b - a) / np.hypot(*(b - a)); q = XY - a; d = np.abs(q[..., 0] * u[1] - q[..., 1] * u[0]); m = np.asarray(paint([Polygon(APRON).buffer(1.6)])) > 0; m &= ~lk_; G[m] = np.minimum(G[m], LEVEL - .5 - .12 * d[m])          # the spillway's slope
    e, r = Point(RAMP_END), np.array(RAMP).mean(0); s = MAINLAKE.exterior.interpolate(MAINLAKE.exterior.project(e)); u = np.array([s.x - r[0], s.y - r[1]]); u /= np.hypot(*u); q = XY - (s.x, s.y); k = q @ u; o_ = np.abs(q[..., 0] * u[1] - q[..., 1] * u[0])          # boat ramp: 13 % into the lake, 7 m wide
    w = np.clip(1 - (o_ - 3.6) / 5, 0, 1) * np.clip((k + 14) / 7, 0, 1) * np.clip((14 - k) / 5, 0, 1); w = w * w * (3 - 2 * w); G = G + w * (LEVEL + np.clip(-.13 * k, -1.05, .7) - G); Q = np.where(lk_, LEVEL - G, Q)
    ponds = []
    for p, z in PONDS:
        m = np.asarray(paint([p])) > 0; e = ND.distance_transform_edt(m) * 3; G[m] = np.minimum(G[m], z - np.minimum(.15 + .12 * e[m], 1.4)); r = (~m) & (ND.distance_transform_edt(~m) < 2); G[r] = np.maximum(G[r], z + .06); ponds.append(dict(level=round(z, 2), p=pack(p)))
    south = ys[:, None] - EDGE_GROUND; w = np.clip(1 + south / 150, 0, 1); w = np.where(south > 0, 1, w * w * (3 - 2 * w)); line = int((EDGE_GROUND - GY) // 3); G = np.where(south > 0, G, G + w * (o[line] - G[line])[None]); G = np.round(G, 3)
    G = straight(G); k = sorted(N); new = [c for c in k if c[1] * CELL < EDGE_GROUND]; f = open(OUT + '/ground/height.bin', 'wb'); f.write(struct.pack('<4si', b'LKH1', len(new)))
    for i, j in new:
        a, b = (j - J0) * 48, (i - I0) * 48; h = G[a:a + 49, b:b + 49].copy(); f.write(struct.pack('<hh', i, j)); f.write(np.round(h * 100).astype('<i2').tobytes())
    f.close(); patches(G, o)
    rim = ND.distance_transform_edt(~(np.asarray(paint([STRIP])) > 0)) < 12; cm = lambda a: np.where(rim, np.round(a * 100), 0).astype(np.int16); np.savez_compressed(OUT + '/land.npz', x0=GX, y0=GY, height=cm(G), natural=cm(H), depth=cm(Q), old=cm(o), cells=np.array(k), measured=edge is not None); far(set(k))
    J = dict(about=ABOUT, level=round(LEVEL, 2), strip=[[i, j] for i, j in k], lake=[pack(p) for p in polys(LAKE)], islands=[pack(p) for p in ISLAND], ponds=ponds, streams=streams(G), roads=[[r['name'], 0, None, [round(v, 2) for c in r['l'].coords for v in c]] for r in ROADS if r['paved']], lanes=[dict(name=r['name'], w=r['w'], m='gravel', p=[round(v, 2) for c in r['l'].coords for v in c]) for r in ROADS if not r['paved']], joins=joins())
    json.dump(J, open(OUT + '/land.json', 'w'), separators=(',', ':')); print('cells', len(k), 'new', len(new), 'height', G.min(), G.max(), 'deepest', round(Q.max() / FOOT, 1), 'ft', 'mean', round(Q[lk_].mean() / FOOT, 1), 'ft; edge', 'measured' if edge is not None else 'inferred'); print('lakes', len(J['lake']), 'ponds', len(ponds), 'streams', len(J['streams']), 'roads', len(J['roads']), 'lanes', len(J['lanes']))
ABOUT = dict(units='metres; x grows east, y grows SOUTH, as in town/map/MAP.md', level='height of the lake surface in the heights of the game', roads='[name, type, null, [x, y, ...]] as in town/map: type 0, half width 2.85 m', lanes='unpaved, not in the map\'s road types: their own width', joins='where a road of the strip meets the old map', credit='USGS 3D Elevation Program (public domain); MassGIS, MassDOT, MassDEP, MassWildlife')
def pack(p): return [round(v, 2) for c in p.exterior.coords[:-1] for v in c] if not p.interiors else dict(o=[round(v, 2) for c in p.exterior.coords[:-1] for v in c], holes=[[round(v, 2) for c in r.coords[:-1] for v in c] for r in p.interiors])
def joins(): return [dict(name=r['name'], x=round(c[0], 2), y=round(c[1], 2)) for r in ROADS if r['main'] for c in (r['l'].coords[0], r['l'].coords[-1]) if c[1] > EDGE_ROAD - 160]
def streams(G):
    """Brooks where the public map has them, moved to the lowest ground within 7 m; the surface never runs uphill."""
    out = []; wet = unary_union([LAKE] + [p for p, _ in PONDS])
    for name in (None, 'South Brook', 'Skerry Brook', 'Sawmill River'):
        m = unary_union([g for g, p in layer('hydl') if p['ARC_CODE'] in (4, 5) and p['NAME'] == name]).intersection(STRIP).difference(wet.buffer(1)); m = linemerge(m) if m.geom_type == 'MultiLineString' else m
        for l in lines(m):
            if l.length < 25: continue
            n = int(l.length / 4) + 1; P = np.array([l.interpolate(t, normalized=True).coords[0] for t in np.linspace(0, 1, n + 1)]); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; nrm = np.c_[-d[:, 1], d[:, 0]]; o = np.arange(-7, 7.1, .5); A = np.stack([dem(P[:, 0] + nrm[:, 0] * q, P[:, 1] + nrm[:, 1] * q) for q in o], 1); A = ND.gaussian_filter(A, (1.5, .6)) + .012 * np.abs(o); q = ND.gaussian_filter1d(o[A.argmin(1)], 1.5); q[0] = q[-1] = 0; P = P + nrm * q[:, None]; z = dem(*P.T)
            if z[0] < z[-1]: P, z = P[::-1], z[::-1]
            z = np.minimum.accumulate(ND.gaussian_filter1d(z, 2)); out.append(dict(name=name or 'brook', w=4.5 if name == 'Sawmill River' else 2. if name else 1.2, p=[[round(float(a), 2), round(float(b), 2), round(float(c), 2)] for (a, b), c in zip(P, z)]))
    return out
def from_edge(E, o):
    """Old heights exactly as town/geo/engine/terrain.py computes them, from the strip the build Mac cut out."""
    S = E['survey'].astype(int); r0, c0 = int(E['row']), int(E['col']); P = dict(zip(E['keys'].tolist(), E['patches'])) if 'keys' in E else {}; o = o.copy()
    for a in range(NY):
        if ys[a] < EDGE_GROUND: continue
        for b in range(NX):
            i, j = int((xs[b] + 10800) // 3), int((ys[a] + 9300) // 3); k, r = (i >> 1) - c0, (j >> 1) - r0
            if not (0 <= k < S.shape[1] - 1 and 0 <= r < S.shape[0] - 1): continue
            t, u = (S[r, k] + S[r, k + 1], S[r + 1, k] + S[r + 1, k + 1]) if i & 1 else (S[r, k] * 2, S[r + 1, k] * 2); p = P.get(i // 48 + j // 48 * 256); o[a, b] = (t + u if j & 1 else t * 2) * .0125 - 95 + (0 if p is None else int(p[j % 48, i % 48]) * .001)
    return o
def patches(G, o):
    """Between the old road ends and the old ground's edge the survey exists already. Corrections to it, for the new roads, in the form of grading.bin."""
    a0 = int((EDGE_GROUND - GY) // 3); f = open(OUT + '/ground/grading_add.bin', 'wb'); n = 0
    for v in range(0, 7):
        for i in range(I0, I1):
            r = a0 + v * 48; b = (i - I0) * 48; d = (G - o)[r:r + 48, b:b + 48]
            if d.shape != (48, 48) or (i, (GY + r * 3) // CELL) not in N and (i, (GY + r * 3) // CELL + 1) not in N: continue
            m = STRIPMASK[r:r + 48, b:b + 48]; d = np.where(m, d, 0)
            if np.abs(d).max() < .02: continue
            f.write(struct.pack('<i', (i * 48 + 3600) // 48 + v * 256)); f.write(np.round(d * 1000).astype('<i2').tobytes()); n += 1
    f.close(); print('grading patches', n)
def straight(G):
    """Where the strip borders on the far ground its edge runs straight between the 24 m vertices of that ground, or cracks would show."""
    G = G.copy(); A = np.zeros(G.shape); S = np.zeros(G.shape); t = np.arange(49) % 8 / 8; q = np.arange(49) // 8 * 8; n = np.minimum(q + 8, 48)
    for i, j in N:
        a, b = (j - J0) * 48, (i - I0) * 48; h = G[a:a + 49, b:b + 49]
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (i + di, j + dj) in N or (j + dj) * CELL >= EDGE_GROUND: continue
            e = h[:, 48 if di > 0 else 0] if di else h[48 if dj > 0 else 0]; c = e[q] * (1 - t) + e[n] * t - e
            for k in range(6):
                w = 1 - k / 6; s = np.s_[a:a + 49, b + (48 - k if di > 0 else k)] if di else np.s_[a + (48 - k if dj > 0 else k), b:b + 49]; m = w > A[s]; S[s] = np.where(m, c * w, S[s]); A[s] = np.maximum(A[s], w)
    return np.round(G + S, 3)
STRIPMASK = ND.distance_transform_edt(np.asarray(paint([STRIP])) > 0) > 4
def far(k):
    """Everything round the strip on a 24 m grid with the kind and height of its wood: hills to look at, not to walk on."""
    x0, x1, y0, y1 = 35, 68, -101, -64; w, h = (x1 - x0) * 6 + 1, (y1 - y0) * 6 + 1; X, Y = np.meshgrid(x0 * 144 + 24. * np.arange(w), y0 * 144 + 24. * np.arange(h)); Z = dem(X, Y, ND.gaussian_filter(DEM, 5)); L = np.load(OUT + '/land.npz'); C = np.zeros((h, w), np.uint8)
    im = Image.new('L', (w, h)); code = {'Evergreen Forest': 1, 'Deciduous Forest': 2, 'Palustrine Forested Wetland': 1, 'Water': 3, 'Palustrine Emergent Wetland': 4, 'Palustrine Scrub/Shrub Wetland': 4, 'Palustrine Aquatic Bed': 3}
    for g, p in sorted(((g, p) for g, p in layer('cover') if p['COVERNAME'] in code and g.area > 300), key=lambda a: -a[0].area): paint([g], w, h, x0 * 144, y0 * 144, 24., code[p['COVERNAME']], im)
    C = np.asarray(im); on = np.zeros((y1 - y0, x1 - x0), bool)
    for i, j in k:
        if x0 <= i < x1 and y0 <= j < y1: on[j - y0, i - x0] = True
    rim = np.zeros((h, w), bool)
    for a in range(h):                                                                                  # on the border of the strip the coarse grid takes the fine heights; the fine side is straightened below
        for b in range(w):
            x, y = int(X[a, b]), int(Y[a, b]); r, c = (y - GY) // 3, (x - GX) // 3
            if any((x // 144 - p, y // 144 - q) in k for p in (0, 1 if x % 144 == 0 else 0) for q in (0, 1 if y % 144 == 0 else 0)): Z[a, b] = L['height'][r, c] * .01; rim[a, b] = True
    R = np.random.default_rng(7); top = np.where(C == 1, 21, np.where(C == 2, 17, 0)) * (1 + .1 * ND.gaussian_filter(R.normal(0, 1, C.shape), 1) * 3); top[rim] = 0; f = open(OUT + '/ground/far.bin', 'wb'); f.write(struct.pack('<4s6i', b'LKF1', x0 * 144, y0 * 144, w, h, 24, on.size)); f.write(np.round(Z * 20).astype('<i2').tobytes()); f.write(C.tobytes()); f.write(np.clip(np.round(top * 5), 0, 255).astype(np.uint8).tobytes()); f.write(on.astype(np.uint8).tobytes()); f.close(); np.savez_compressed(OUT + '/far.npz', x0=x0 * 144, y0=y0 * 144, height=Z.astype(np.float32), cover=C, top=top.astype(np.float32), strip=on)
if __name__ == '__main__': main()
