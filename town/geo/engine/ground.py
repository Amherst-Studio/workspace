"""Vector ground pages (GEO.md "Ground pages") -> out/ground.bin

  ./run.sh py engine/ground.py              all cells (4 workers)
  ./run.sh py engine/ground.py --cell i,j   one cell -> out/tmp/ground/cell_i_j.npy
  --prep  rebuild the source cache first

Page: 290x290 RGBA, row = south, sample k at (k-0.5)*0.5 m from the cell origin.
R asphalt, G concrete/brick walk, B gravel/dirt: byte = 128+60*metres, positive inside.
A authority: 255 these pages decide, 0 the old ground stays.
All geometry is in game map metres (x east, y SOUTH).

Public sources: Town of Amherst 2009 survey basemap, MassGIS property parcels
(Amherst, Hadley) and MassGIS building footprints, the OSM-derived game map.
No owner names, addresses or sale data are read into the cache.
"""
import sys, os, json, struct, zlib, pickle, time, math
import numpy as np
import shapely as s
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../lib'))
import places

G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = places.ASSETS + '/'   # GTA_ASSETS in the cloud: cloud/houses_setup.sh
STREAM = ASSETS + 'StreamingAssets/Amherst/'
PUBLIC = places.RECORDS
GDB = '/vsizip/{' + places.SURVEY + '}/data/TOA_2009_Landbase.gdb'
TMP = G + '/out/tmp/ground'
CACHE = TMP + '/cache.pkl'

CELL, N, STEP = 144.0, 290, 0.5
MARGIN = 30.0                     # geometry window around a cell
HALF = [2.85, 4.3, 5.0, 5.9, 7.0]
NARROW = 2.3                      # metres of exact distance either side of an edge
KERB_ZONE = 10.0                  # authored kerbs: follow them within this distance

# ------------------------------------------------------------------ sources
def _to_map_ll(a):
    return np.column_stack(((a[:, 0] + 72.515) * 82350.0, (42.39 - a[:, 1]) * 111090.0))

def _survey_transform():
    import pyproj
    p = pyproj.Transformer.from_crs(2249, 4326, always_xy=True)
    def f(a):
        lon, lat = p.transform(a[:, 0], a[:, 1])
        return _to_map_ll(np.column_stack((lon, lat)))
    return f

def _survey(layer, f):
    import pyogrio, warnings
    warnings.filterwarnings('ignore')
    m, _, geo, cols = pyogrio.raw.read(GDB, layer=layer, columns=['TYPE'], force_2d=True)
    g = s.transform(s.from_wkb(geo), f)
    return g, np.array(cols[0], str)

def polygons(g):
    """valid polygon parts of any geometry array"""
    g = np.atleast_1d(np.asarray(g, dtype=object))
    if len(g) == 0:
        return g
    bad = ~s.is_valid(g)
    if bad.any():
        g = g.copy()
        g[bad] = s.make_valid(g[bad])
    p = s.get_parts(s.get_parts(g))
    return p[(s.get_type_id(p) == 3) & (s.area(p) > 0.05)]

def split(g, size=288.0):
    """cut large polygons on a grid so per-cell clipping stays cheap"""
    out = []
    for p in polygons(g):
        x0, y0, x1, y1 = p.bounds
        if x1 - x0 <= size * 1.5 and y1 - y0 <= size * 1.5:
            out.append(p)
            continue
        s.prepare(p)
        for i in range(int(x0 // size), int(x1 // size) + 1):
            for j in range(int(y0 // size), int(y1 // size) + 1):
                box = (i * size, j * size, (i + 1) * size, (j + 1) * size)
                if not s.intersects(p, s.box(*box)):
                    continue
                out.extend(polygons(s.clip_by_rect(p, *box)))
    return np.array(out, dtype=object)

def rect(cx, cy, hx, hy, ax=(1, 0), ay=(0, 1)):
    ax, ay = np.array(ax, float), np.array(ay, float)
    c = np.array([cx, cy], float)
    return s.Polygon([c + sx * hx * ax + sy * hy * ay for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])

# ------------------------------------------------------------- game roads
def resample(p, step=1.0, keep=()):
    """resample a polyline, keeping the listed vertex indices exactly. returns points, pinned flags, source param"""
    seg = np.hypot(*np.diff(p, axis=0).T)
    at = np.concatenate(([0], np.cumsum(seg)))
    stops = sorted(set([0, len(p) - 1]) | set(keep))
    ts, pin = [0.0], [True]
    for a, b in zip(stops[:-1], stops[1:]):
        n = max(1, int(round((at[b] - at[a]) / step)))
        ts.extend(np.linspace(at[a], at[b], n + 1)[1:])
        pin.extend([False] * (n - 1) + [True])
    ts = np.array(ts)
    return np.column_stack((np.interp(ts, at, p[:, 0]), np.interp(ts, at, p[:, 1]))), np.array(pin), ts, at

def smooth_line(q, pin, sigma, limit):
    """gaussian rounding of bends; no point moves more than `limit`, pinned points never move"""
    n = len(q)
    if n < 4:
        return q
    r = int(3 * sigma)
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    k /= k.sum()
    # odd reflection keeps straight ends straight
    pad = min(r, n - 1)
    head = 2 * q[0] - q[1:pad + 1][::-1]
    tail = 2 * q[-1] - q[-pad - 1:-1][::-1]
    e = np.concatenate([np.repeat(head[:1], r - pad, 0), head, q, tail, np.repeat(tail[-1:], r - pad, 0)])
    sm = np.column_stack([np.convolve(e[:, c], k, 'valid') for c in (0, 1)])
    d = sm - q
    mag = np.hypot(d[:, 0], d[:, 1])
    d *= np.minimum(1.0, limit / np.maximum(mag, 1e-9))[:, None]
    pins = np.nonzero(pin)[0]
    idx = np.arange(n)
    j = np.searchsorted(pins, idx)
    near = np.minimum(np.abs(idx - pins[np.clip(j, 0, len(pins) - 1)]),
                      np.abs(idx - pins[np.clip(j - 1, 0, len(pins) - 1)]))
    d *= np.clip(near / 6.0, 0, 1)[:, None]
    return q + d

_ANG = np.linspace(0, 2 * math.pi, 20, endpoint=False)
_CIRCLE = np.column_stack((np.cos(_ANG), np.sin(_ANG)))

def stations(q, w):
    """indices that describe line+width within a few centimetres"""
    simp = s.get_coordinates(s.simplify(s.linestrings(q), 0.06, preserve_topology=False))
    keys = {tuple(c) for c in np.round(simp, 6)}
    out = [0]
    run = 0.0
    for i in range(1, len(q)):
        run += math.hypot(*(q[i] - q[i - 1]))
        if i == len(q) - 1 or tuple(np.round(q[i], 6)) in keys or abs(w[i] - w[out[-1]]) > 0.12 or run > 14:
            out.append(i)
            run = 0.0
    return np.array(out)

def hulls(q, w):
    """variable width round-joined buffer as one convex piece per station pair"""
    i = stations(q, w)
    a, b = q[i[:-1]], q[i[1:]]
    pts = np.concatenate((a[:, None, :] + w[i[:-1]][:, None, None] * _CIRCLE,
                          b[:, None, :] + w[i[1:]][:, None, None] * _CIRCLE), axis=1)
    n = len(a)
    mp = s.multipoints(pts.reshape(-1, 2), indices=np.repeat(np.arange(n), pts.shape[1]))
    return s.convex_hull(mp)

def game_roads(survey_road):
    """raw and smoothed centre lines with half widths, plus junctions"""
    routes = json.load(open(STREAM + 'routes.bin'))
    profile = json.load(open(ASSETS + 'Resources/RoadRules.json'))['profile']
    roads, nodes = routes['roads'], routes['nodes']
    use = {}
    pts = []
    for r in roads:
        p = np.array(r[2], float).reshape(-1, 2)
        pts.append(p)
        for c in {tuple(v) for v in np.round(p, 1)}:
            use[c] = use.get(c, 0) + 1
    degree = {tuple(np.round(row[:2], 1)): len(row) - 2 for row in nodes}
    junction = {c for c, d in degree.items() if d >= 3}
    jtype = {}
    # survey road edge segments for the clearance of default-width roads
    edge = []
    for p in polygons(survey_road):
        for ring in [p.exterior, *p.interiors]:
            c = s.get_coordinates(ring)
            edge.append(np.stack((c[:-1], c[1:]), 1))
    edge = s.linestrings(np.concatenate(edge))
    edge_tree = s.STRtree(edge)
    inside_tree = s.STRtree(split(survey_road))
    out = []
    for ri, (r, p) in enumerate(zip(roads, pts)):
        keep = []
        for i, v in enumerate(p):
            c = tuple(np.round(v, 1))
            if c in junction or use.get(c, 0) > 1:
                keep.append(i)
                if c in junction:
                    jtype[c] = max(jtype.get(c, 0), r[1])
        widths = profile[ri][3] if ri < len(profile) else None
        q, pin, ts, at = resample(p, 1.0, keep)
        if widths:
            w = np.interp(ts, at, np.array(widths, float) * 0.5)
        else:
            w = np.full(len(q), HALF[r[1]])
        sm = smooth_line(q, pin, [2, 3, 4, 5, 6][r[1]], 0.5 if r[0] else 1.0)
        out.append(dict(name=r[0], type=r[1], raw=q, rw=w.copy(), sm=sm, w=w, measured=bool(widths)))
    # clearance clamp, vectorised over every default-width road
    idx = [k for k, o in enumerate(out) if not o['measured']]
    allq = np.concatenate([out[k]['sm'] for k in idx])
    point = s.points(allq)
    hit, _ = inside_tree.query(point, predicate='intersects')
    inside = np.zeros(len(allq), bool)
    inside[hit] = True
    clear = np.full(len(allq), 99.0)
    sel = np.nonzero(inside)[0]
    (qi, _), d = edge_tree.query_nearest(point[sel], return_distance=True, all_matches=False)
    clear[sel[qi]] = d
    at = 0
    for k in idx:
        o = out[k]
        n = len(o['sm'])
        c = clear[at:at + n]
        at += n
        want = np.minimum(o['w'], np.maximum(np.minimum(2.4, o['w']), c + 0.1))
        if n > 9:
            e = np.pad(want, 4, 'edge')
            want = np.convolve(e, np.ones(9) / 9, 'valid')
        o['w'] = want
    junctions = [[c[0], c[1], 5.0 if t <= 1 else 6.0 if t == 2 else 7.0] for c, t in jtype.items()]
    # hard bends (one road, or two roads meeting end to end) get the small radius too
    ends = {}
    for o in out:
        q = o['sm']
        if len(q) > 1:
            for at, to in ((0, min(6, len(q) - 1)), (-1, -min(7, len(q)))):
                v = q[to] - q[at]
                ends.setdefault(tuple(np.round(q[at], 1)), []).append(v / max(np.hypot(*v), 1e-9))
        if len(q) > 12:
            d = q[6:] - q[:-6]
            turn = np.degrees(np.abs(np.angle(np.exp(1j * (np.arctan2(d[6:, 1], d[6:, 0]) - np.arctan2(d[:-6, 1], d[:-6, 0]))))))
            i = 0
            while i < len(turn):
                if turn[i] > 40:
                    j = i + int(np.argmax(turn[i:i + 8]))
                    junctions.append([*q[j + 6], 5.0])
                    i = j + 12
                i += 1
    for c, v in ends.items():
        if len(v) == 2 and c not in jtype and np.dot(v[0], v[1]) > -0.82:
            junctions.append([c[0], c[1], 5.0])
    junctions = np.array(junctions)
    return out, junctions

# --------------------------------------------------------------------- prep
def prepare():
    t0 = time.time()
    f = _survey_transform()
    road, rt = _survey('TOA09_ROAD', f)
    park, pt = _survey('TOA09_PARKING', f)
    drive, dt = _survey('TOA09_DRIVEWAY', f)
    walk, wt = _survey('TOA09_SWALK', f)
    bridge, bt = _survey('TOA09_BRIDGE', f)
    struct_, stt = _survey('TOA09_STRUCTURES', f)
    sport, spt = _survey('TOA09_SPORT', f)
    hydro, ht = _survey('TOA09_HYDRO', f)
    hline, hlt = _survey('TOA09_HYDRO_LINES', f)
    gm = json.load(open(places.SOURCE + '/src/map.json'))
    rules = json.load(open(ASSETS + 'Resources/RoadRules.json'))

    # MassGIS parcels: town coverage and land use only
    parcels, commercial, years = {}, [], None
    for town in ('amherst', 'hadley'):
        feats = json.load(open(f'{PUBLIC}/parcels-{town}.geojson'))['features']
        g = s.from_geojson([json.dumps(x['geometry']) for x in feats if x['geometry']], on_invalid='ignore')
        g = s.make_valid(s.transform(g, _to_map_ll))
        parcels[town] = g
        if town == 'amherst':
            years = np.array([float(x['properties'].get('YEAR_BUILT') or 0) for x in feats if x['geometry']])
        if town == 'hadley':
            codes = [str(x['properties'].get('USE_CODE') or '') for x in feats if x['geometry']]
            commercial = [p for p, c in zip(g, codes) if c[:1] in ('3', '4') and c[:2] not in ('39', '44', '43')]
    # MassGIS footprints (newer than the 2009 survey)
    import pyogrio, pyproj
    feet = []
    for town in (8, 117):
        path = f'{PUBLIC}/structures-{town}/structures_poly_{town}.shp'
        meta, _, geo, _ = pyogrio.raw.read(path, columns=[], force_2d=True)
        tr = pyproj.Transformer.from_crs(meta['crs'], 4326, always_xy=True)
        def conv(a, tr=tr):
            lon, lat = tr.transform(a[:, 0], a[:, 1])
            return _to_map_ll(np.column_stack((lon, lat)))
        feet.append(polygons(s.transform(s.from_wkb(geo), conv)))

    am_tree = s.STRtree(parcels['amherst'])
    def in_amherst(g):
        hit, _ = am_tree.query(s.point_on_surface(g), predicate='intersects')
        m = np.zeros(len(g), bool)
        m[hit] = True
        return m

    old = polygons(struct_[np.isin(stt, ['BLDG', 'OUTBLDG', 'MOBILE'])])
    new = feet[0][(s.area(feet[0]) > 90) & in_amherst(feet[0])]
    q, _ = s.STRtree(s.buffer(old, 3.0, quad_segs=2)).query(new, predicate='intersects')
    missing = np.delete(new, np.unique(q))
    # the assessor's construction year must agree: unknown (campus, commercial) or 2009 on
    q, k = am_tree.query(s.point_on_surface(missing), predicate='intersects')
    year = np.zeros(len(missing))
    np.maximum.at(year, q, years[k])
    built_since = missing[(year == 0) | (year >= 2009)]
    print(f'MassGIS footprints over 90 m2 with no 2009 survey building: {len(missing)}; '
          f'assessor year unknown or 2009 on (kept as old ground): {len(built_since)}')

    areas = {}
    for a in gm['areas']:
        c = np.array(a[1], float).reshape(-1, 2)
        if len(c) >= 3:
            areas.setdefault(a[0], []).append(s.Polygon(c))
    lots = polygons(np.array(areas.get('lot', []), dtype=object))
    lots = lots[~in_amherst(lots)]

    games, junctions = game_roads(road[rt == 'RD-PAV'])
    hull_s = np.concatenate([hulls(o['sm'], o['w']) for o in games])
    hull_r = np.concatenate([hulls(o['raw'], o['rw']) for o in games])

    paved_bridge = polygons(bridge[bt == 'BRDG'])
    if len(paved_bridge):
        q, _ = s.STRtree(hull_s).query(paved_bridge, predicate='intersects')
        paved_bridge = paved_bridge[np.unique(q)]

    cat = lambda *a: np.concatenate([np.asarray(x, dtype=object) for x in a])
    layers = {
        'road': split(road[rt == 'RD-PAV']),
        'drive': split(cat(park[pt == 'PRKNG-PAV'], drive[dt == 'DRIVE-PAV'], paved_bridge)),
        'lot': split(lots),
        'unp': split(cat(road[rt == 'RD-UNP'], park[pt == 'PRKNG-UNP'], drive[dt == 'DRIVE-UNP'], walk[wt == 'GRAVEL'])),
        'wb': split(walk[wt == 'BITUMINOUS']),
        'wc': split(walk[np.isin(wt, ['PWALK', 'CONCRETE', 'CONC_PAD', 'CONC_PLAZA', 'BRICK', 'BRICK_PLAZA',
                                      'BRICK_PAD', 'RAMP_CONC', 'STONE', 'OPWALK', 'OPSURFACE'])]),
        'bld': cat(old, *feet, polygons(np.array([s.Polygon(np.array(b[7], float).reshape(-1, 2))
                                                  for b in gm['buildings'] if len(b[7]) >= 6], dtype=object))),
        'hull_s': hull_s, 'hull_r': hull_r,
    }

    # protected: hard = the old ground stays; soft = stays except where a road runs
    ell = s.Point(0, 0).buffer(1, quad_segs=24)
    ell = s.transform(ell, lambda a: a * [98 * 1.14, 76 * 1.14] + [663, -1077])
    hard = [ell, s.box(552, -1176, 768, -984),                               # Cherry Lane loop and its yard page
            s.box(45, 282, 119, 335),                                        # Wildwood island (shader)
            s.Polygon([(71, 229), (104, 196), (170, 196), (170, 283), (71, 283)]),
            s.box(-98, -970, 9, -879),                                       # Eastman lawns (shader)
            rect(-50.95, 1047.02, 104, 62, (.97732, -.21178), (.21178, .97732)),
            rect(199.43, 467.5, 25.5, 74, (.99001, .14103), (-.14103, .99001)),
            s.box(52, 1140, 112, 1324), s.box(230, 440, 304, 520),
            s.Polygon(np.array(rules['pond'], float).reshape(-1, 2))]
    hard += list(polygons(sport[~np.isin(spt, ['PARK', 'OTHER'])]))
    hard += areas.get('field', []) + areas.get('lake', [])
    hard += list(polygons(hydro[np.isin(ht, ['POND', 'WATER', 'RETENT', 'DAM'])]))
    hard += list(polygons(s.buffer(hline[hlt == 'RIVER'], 4.0, quad_segs=2)))
    soft = [s.box(-480, -3264, 32, -2752), s.box(32, -2176, 288, -1920),     # pond trails, Pine field (shader)
            s.box(13920, 11470, 14430, 11600),                               # reservoir wall (shader)
            rect(55, 984, 179, 99), rect(86, 1228, 56, 82), rect(201, 469, 99, 48)]
    # 'redo': the old ground kept here is paving the survey lacks, drawn from the
    # 1 m land cover (saw-tooth edges). The pages redraw that paving cleanly.
    # 'shader': places GroundMix finishes itself; never redrawn.
    layers['shader'] = split(np.array(soft, dtype=object))
    redo = list(s.buffer(built_since, 20.0, quad_segs=3)) + commercial
    soft += redo
    layers['redo'] = split(np.array(redo, dtype=object))
    layers['hard'] = split(np.array(hard, dtype=object))
    layers['soft'] = split(np.array(soft, dtype=object))
    layers['door'] = entrance_strips(layers)
    redraw(layers)

    # map foot paths
    paved, dirt = [], []
    for r in gm['roads']:
        if r[1] < 0 and len(r[2]) >= 4:
            (paved if r[1] == -2 else dirt).append(s.linestrings(np.array(r[2], float).reshape(-1, 2)))
    lines = {}
    for k, v in (('p_paved', paved), ('p_dirt', dirt)):
        cut = []
        for l in v:
            c = s.get_coordinates(s.segmentize(l, 60.0))
            for i in range(0, len(c) - 1, 4):
                cut.append(s.linestrings(c[i:i + 5]))
        lines[k] = np.array(cut, dtype=object)

    # cells: in Amherst or Hadley with a road, lot or building
    index = [tuple(map(int, k.split(','))) for k in json.load(open(STREAM + 'index.bin'))]
    boxes = s.box(*(np.array(index).T * CELL), *((np.array(index).T + 1) * CELL))
    town = np.zeros(len(index), bool)
    have = np.zeros(len(index), bool)
    for g in parcels.values():
        q, _ = s.STRtree(g).query(boxes, predicate='intersects')
        town[q] = True
    for g in (layers['hull_r'], layers['bld'], layers['lot'], layers['drive']):
        q, _ = s.STRtree(g).query(boxes, predicate='intersects')
        have[q] = True
    # cells with only redrawn paving get a page too; it owns that paving and nothing else
    redo_hit = np.zeros(len(index), bool)
    redo_hit[s.STRtree(layers['redo']).query(boxes, predicate='intersects')[0]] = True
    extra = {index[i] for i in np.nonzero(town & redo_hit & ~have)[0]}
    cells = sorted((index[i] for i in np.nonzero(town & (have | redo_hit))[0]), key=lambda c: (c[1], c[0]))
    data = dict(layers=layers, lines=lines, junctions=junctions, cells=cells, extra=extra,
                centre=[(o['type'], o['raw'], o['rw']) for o in games],
                built_since=len(built_since))
    os.makedirs(TMP, exist_ok=True)
    pickle.dump(data, open(CACHE + '.tmp', 'wb'), protocol=5)
    os.replace(CACHE + '.tmp', CACHE)
    print(f'prepared {len(cells)} cells in {time.time() - t0:.0f} s')

# ----------------------------------------------------- entrance side walks
WALK_WIDTH = 2.0
ENTRY_USE = ('schl', 'school', 'college', 'educat', 'elementary', 'doe', 'umass', 'municpal', 'librar',
             'church', 'comm bldg', 'community', 'postal', 'public safety', 'store', 'shop', 'eating',
             'bank b', 'supermarket', 'retail', 'service stations')

def entrance_strips(layers):
    """2 m strips along the street side of large public, school and shop buildings
    that have no surveyed walk there. Drawn only where paving already is."""
    walks = np.concatenate((layers['wc'], layers['wb']))
    wtree, btree = s.STRtree(walks), s.STRtree(layers['bld'])
    out = []
    for b in json.load(open(G + '/records/buildings.json')):
        use = (b.get('use') or '').lower()
        if b['kind'] != 'large' or b['area'] < 300 or not (b.get('name') or any(k in use for k in ENTRY_USE)):
            continue
        ring = np.array(b['ring'], float) * (1, -1) + b['origin']
        n, f = len(ring), b['front']
        d = np.roll(ring, -1, 0) - ring
        unit = d / np.maximum(np.hypot(*d.T), 1e-9)[:, None]
        inside = s.Polygon(ring)
        # the front edge and neighbours that carry on in the same direction
        edges = [f]
        for step in (1, -1):
            k = f
            for _ in range(n - 1):
                k = (k + step) % n
                if k in edges or np.dot(unit[k], unit[f]) < 0.94:
                    break
                edges.append(k)
        for k in edges:
            a, c = ring[k], ring[(k + 1) % n]
            length = math.hypot(*(c - a))
            if length < 6:
                continue
            nr = np.array((unit[k][1], -unit[k][0]))
            if s.intersects_xy(inside, *((a + c) / 2 + nr * 0.3)):
                nr = -nr
            strip = s.Polygon([a, c, c + nr * WALK_WIDTH, a + nr * WALK_WIDTH])
            if strip.area < 8:
                continue
            beside = s.buffer(strip, 2.0)
            got = wtree.query(beside, predicate='intersects')
            if len(got) and s.area(s.intersection(union(walks[got]), beside)) > 0.2 * strip.area:
                continue
            got = btree.query(strip, predicate='intersects')
            if len(got):
                strip = s.difference(strip, union(layers['bld'][got]), grid_size=0.01)
            out.extend(p for p in polygons(strip) if p.area >= 8)
    return np.array(out, dtype=object)

# ------------------------------------------------------------- clean outlines
NOTCH, TONGUE, CHIP = 8.0, 6.0, 6.0      # m2

def _grow(g, r):
    return g.buffer(r, quad_segs=4).buffer(-r, quad_segs=4)

def _shrink(g, r):
    return g.buffer(-r, quad_segs=4).buffer(r, quad_segs=4)

def _area(g):
    """only the polygon parts: overlays refuse mixtures of lines and areas"""
    return s.multipolygons(polygons(g))

def _small(parts, most, span=None):
    if len(parts) == 0:
        return parts
    keep = s.area(parts) < most
    if span:
        b = s.bounds(parts)
        keep &= np.maximum(b[:, 2] - b[:, 0], b[:, 3] - b[:, 1]) < span
    return parts[keep]

def tidy(vehicle, walk_b, walk_c, unp, road, bld):
    """fill saw-tooth notches, cut small tongues, drop chips and slivers.
    Only the faulty spots change; road edges never move inwards."""
    vehicle, walk_b, walk_c, unp, road = map(_area, (vehicle, walk_b, walk_c, unp, road))
    paved = _area(union(np.array([vehicle, walk_b], dtype=object)))
    add, cut = [], []
    if not paved.is_empty:
        houses = union(bld)
        # notches up to 2.4 m wide (compact, so a lawn verge is never filled) and hairline gaps
        notch = _small(polygons(s.difference(_grow(paved, 1.2), paved, grid_size=0.01)), NOTCH, 6.0)
        seam = _small(polygons(s.difference(_grow(paved, 0.5), paved, grid_size=0.01)), 40.0)
        add = list(notch[s.area(notch) > 0.8]) + list(seam[s.area(seam) > 0.5])
        # a row of three or more wider notches is a saw blade: close them too
        wide = _small(polygons(s.difference(_grow(paved, 3.2), paved, grid_size=0.01)), 18.0, 7.0)
        wide = wide[s.area(wide) > 2.5]
        big = union(bld[s.area(bld) > 1000]) if len(bld) else s.Polygon()
        if len(wide) > 2 and not big.is_empty:
            at = s.get_coordinates(s.centroid(wide))
            near = (np.hypot(*(at[:, None] - at[None]).T) < 9.0).sum(0)
            row = wide[near >= 3]
            if len(row):
                # open notches beside a large building only; a verge walled in by paving stays
                rim = s.boundary(row)
                open_side = s.length(s.intersection(rim, s.buffer(paved, 0.05, quad_segs=2))) / s.length(rim)
                row = row[(open_side < 0.85) & (s.distance(row, big) < 25.0)]
            if len(row):
                # fill each to a straight line between the teeth (a wide closing, kept local)
                full = _area(s.difference(_grow(paved, 9.0), paved, grid_size=0.01))
                add += list(polygons(s.intersection(full, union(s.buffer(row, 0.8, quad_segs=2)), grid_size=0.01)))
        if add:
            add = list(polygons(s.difference(union(np.array(add, dtype=object)), houses, grid_size=0.01)))
            paved = _area(union(np.array([paved, *s.buffer(np.array(add, dtype=object), 0.02, quad_segs=2)], dtype=object)))
        # tongues: under 2 m wide, small, hanging from one place only
        body = _shrink(paved, 1.0)
        thin = _small(polygons(s.difference(paved, union(np.array([body, road], dtype=object)), grid_size=0.01)), TONGUE)
        thin = thin[s.area(thin) > 1.0]
        for t in thin:
            if t.distance(houses) < 1.2:
                continue                      # a doorstep walk, not a torn edge
            touch = s.intersection(t.buffer(0.1, quad_segs=2), union(np.array([body, road], dtype=object)))
            if len(polygons(touch)) <= 1:
                cut.append(t)
        if cut:
            paved = _area(s.difference(paved, union(s.buffer(np.array(cut, dtype=object), 0.02, quad_segs=2)), grid_size=0.01))
    # concrete and gravel showing as slivers beside asphalt
    veh_after = union(np.array([vehicle, *add], dtype=object))
    for name, g, over in (('c', walk_c, veh_after), ('u', unp, paved)):
        if g.is_empty:
            continue
        seen = polygons(s.difference(g, over, grid_size=0.01))
        low = seen[(s.area(seen) < CHIP) | (s.is_empty(s.buffer(seen, -0.35)))] if len(seen) else seen
        low = low[s.area(low) < 4 * CHIP] if len(low) else low
        if len(low):
            g = _area(s.difference(g, union(s.buffer(low, 0.03, quad_segs=2)), grid_size=0.01))
            if name == 'c':
                walk_c = g
            else:
                unp = g
    # isolated chips of anything, and pinholes
    every = union(np.array([paved, walk_c, unp], dtype=object))
    chips = _small(polygons(every), CHIP)
    holes = [s.Polygon(r) for p in polygons(paved) for r in p.interiors]
    holes = [h for h in holes if h.area < CHIP]
    if add:
        vehicle = union(np.array([vehicle, *s.buffer(np.array(add, dtype=object), 0.02, quad_segs=2)], dtype=object))
    if holes:
        vehicle = union(np.array([vehicle, *s.buffer(np.array(holes, dtype=object), 0.02, quad_segs=2)], dtype=object))
    gone = cut + list(chips)
    if gone:
        g = union(s.buffer(np.array(gone, dtype=object), 0.04, quad_segs=2))
        vehicle, walk_b, walk_c, unp = [_area(x) if x.is_empty else _area(s.difference(_area(x), g, grid_size=0.01))
                                        for x in (vehicle, walk_b, walk_c, unp)]
        vehicle = union(np.array([vehicle, road], dtype=object))
    return vehicle, walk_b, walk_c, unp

# --------------------------------------------- the old ground's paving, redrawn
def dilate(m, r):
    """binary dilation by a disc of radius r samples, many times faster than scipy's"""
    rows, out = [m], None
    for k in range(1, r + 1):                  # rows[k]: spread k samples sideways
        x = rows[-1].copy()
        x[:, k:] |= m[:, :-k]
        x[:, :-k] |= m[:, k:]
        rows.append(x)
    for dy in range(-r, r + 1):
        w = rows[int(math.sqrt(r * r + 1 - dy * dy))]
        if out is None:
            out = np.zeros_like(m)
        if dy >= 0:
            out[dy:] |= w[:w.shape[0] - dy]
        else:
            out[:dy] |= w[-dy:]
    return out

def erode(m, r):
    return ~dilate(~np.pad(m, r, 'edge'), r)[r:-r, r:-r]

def opening(m, r):
    return dilate(erode(m, r), r)

def closing(m, r):
    return erode(dilate(m, r), r)

class OldGround:
    """(asphalt, concrete, gravel) masks the old ground paints, per cell"""
    def __init__(self):
        self.index = json.load(open(STREAM + 'index.bin'))
        self.world = open(STREAM + 'world.bin', 'rb')
        b = open(STREAM + 'aprons.bin', 'rb').read()
        self.bytes, self.aprons, p = b, {}, 4
        while p < len(b):
            x, y, size = struct.unpack_from('<hhi', b, p)
            self.aprons[x, y] = (p + 8, size)
            p += 8 + size
        self.tiles = {}

    def tile(self, key):
        if key not in self.tiles:
            if len(self.tiles) > 200:
                self.tiles.clear()
            m = np.zeros((3, 288, 288), bool)
            spec = self.index.get(f'{key[0]},{key[1]}')
            if spec:
                raw = zlib.decompressobj(-15).decompress(os.pread(self.world.fileno(), spec[1], spec[0] + 2))
                c = np.frombuffer(raw, np.uint8, 288 * 288 * 4, 4 + struct.unpack_from('<i', raw)[0]).reshape(288, 288, 4)
                r, g, b = (c[..., k].astype(np.float32) for k in range(3))
                # GroundMix blacktops every bluish land colour (roads, developed land)
                black = (b > r * 0.82) & (b > g * 0.82) & (b <= r * 1.65)
                green = (g > b * 1.75) & (r < g * 1.28)
                m[0] = black | (green & (c[..., 3] == 2))
            if key in self.aprons:
                pos, size = self.aprons[key]
                a = np.frombuffer(zlib.decompress(self.bytes[pos:pos + size], -15), np.uint8).reshape(N, N, 4)[1:289, 1:289]
                m[0] |= ((a[..., 0] > 80) & (a[..., 0] < 204)) | (a[..., 1] > 128)
                m[1] |= a[..., 3] > 128
                m[2] |= a[..., 2] > 128
            self.tiles[key] = m
        return self.tiles[key]

    def window(self, x0, y0, w, h):
        """masks from global half-metre lattice point (x0, y0)"""
        out = np.zeros((3, h, w), bool)
        for i in range(x0 // 288, (x0 + w - 1) // 288 + 1):
            for j in range(y0 // 288, (y0 + h - 1) // 288 + 1):
                ax, ay = max(x0, i * 288), max(y0, j * 288)
                bx, by = min(x0 + w, i * 288 + 288), min(y0 + h, j * 288 + 288)
                out[:, ay - y0:by - y0, ax - x0:bx - x0] = self.tile((i, j))[:, ay - j * 288:by - j * 288,
                                                                            ax - i * 288:bx - i * 288]
        return out

def contour(f):
    """marching squares at 0.5: segments (n,2,2) in sample units"""
    v = [f[:-1, :-1], f[:-1, 1:], f[1:, 1:], f[1:, :-1]]
    corner = ((0, 0), (1, 0), (1, 1), (0, 1))
    case = sum((q > 0.5).astype(np.int8) << k for k, q in enumerate(v))
    out = []
    for c in range(1, 15):
        y, x = np.nonzero(case == c)
        if len(y) == 0:
            continue
        pts = {}
        for e in range(4):
            a, b = e, (e + 1) % 4
            if ((c >> a) & 1) == ((c >> b) & 1):
                continue
            if e >= 2:
                a, b = b, a            # both neighbours interpolate an edge the same way
            t = (0.5 - v[a][y, x]) / (v[b][y, x] - v[a][y, x])
            pts[e] = np.column_stack((x + corner[a][0] + t * (corner[b][0] - corner[a][0]),
                                      y + corner[a][1] + t * (corner[b][1] - corner[a][1])))
        e = sorted(pts)
        pairs = [(e[0], e[1])] if len(e) == 2 else ([(0, 1), (2, 3)] if c == 5 else [(3, 0), (1, 2)])
        out += [np.stack((pts[a], pts[b]), 1) for a, b in pairs]
    return np.concatenate(out) if out else np.empty((0, 2, 2))

def clean_mask(raw, bld, road):
    """a 1 m raster footprint made clean: no teeth or fringes under 3.5 m, no
    holes or chips, joined to the road without a notch. returns a 0..1 field."""
    from scipy import ndimage
    near_road = dilate(road, 3)
    m = opening(raw & ~bld & ~near_road, 3)
    m = closing(m, 4)
    lab, n = ndimage.label(m)
    edge = np.unique(np.concatenate((lab[0], lab[-1], lab[:, 0], lab[:, -1])))
    size = np.bincount(lab.ravel(), minlength=n + 1)
    small = size < 240                         # 60 m2
    small[edge] = False
    small[0] = False
    m[small[lab]] = False
    # back out to the road it serves, and close what is left between them
    m |= raw & near_road & dilate(m, 5)
    join = closing(m | road, 5)
    m |= join & ~road & dilate(m, 5)
    lab, n = ndimage.label(~(m | road))
    size = np.bincount(lab.ravel(), minlength=n + 1)
    small = size < 80                          # 20 m2 of lawn inside paving
    small[0] = False
    m |= small[lab]
    # under a building the old ground's paving stays where it touches paving outside,
    # so a smaller model never stands in a ring of lawn
    m |= bld & dilate(m, 3)
    m = ndimage.binary_propagation(m, mask=m | (raw & bld))
    # no scraps of lawn between a wall and the paving in front of it
    m |= closing(m | bld | road, 6) & ~road & dilate(bld, 6) & dilate(m, 4)
    # carry on a little under the road so smoothing leaves no dip at the join
    f = ndimage.gaussian_filter((m | (road & dilate(m, 4))).astype(np.float32), 2.0)
    f[0] = f[-1] = 0
    f[:, 0] = f[:, -1] = 0
    return f

TILE = 1152                                    # metres, one block of the redrawn paving

def redraw(layers):
    """clean vector outlines of the old paving inside the 'redo' areas"""
    old = OldGround()
    trees = {k: s.STRtree(layers[k]) for k in ('redo', 'shader', 'bld', 'road', 'hull_s')}
    b = s.total_bounds(layers['redo'])
    out = [[], [], []]
    for tj in range(int(b[1] // TILE), int(b[3] // TILE) + 1):
        for ti in range(int(b[0] // TILE), int(b[2] // TILE) + 1):
            core = (ti * TILE, tj * TILE, (ti + 1) * TILE, (tj + 1) * TILE)
            got = trees['redo'].query(s.box(*core), predicate='intersects')
            if len(got) == 0:
                continue
            r = s.total_bounds(layers['redo'][got])
            x0, y0 = max(core[0] - 40, r[0] - 40), max(core[1] - 40, r[1] - 40)
            x1, y1 = min(core[2] + 40, r[2] + 40), min(core[3] + 40, r[3] + 40)
            gx, gy = int(x0 * 2), int(y0 * 2)
            w, h = int((x1 - x0) * 2) + 1, int((y1 - y0) * 2) + 1
            wx, wy = gx * STEP + 0.25, gy * STEP + 0.25
            box = s.box(wx, wy, wx + w * STEP, wy + h * STEP)
            raw = old.window(gx, gy, w, h)
            solid = {}
            for name, names in (('bld', ('bld',)), ('road', ('road', 'hull_s'))):
                g = [x for k in names for x in layers[k][trees[k].query(box)]]
                solid[name] = sdf(rings_of(union(np.array(g, dtype=object))), wx, wy, w, h, band=False) > 0
            for c in range(3):
                if not raw[c].any():
                    continue
                seg = contour(clean_mask(raw[c], solid['bld'], solid['road'])) * STEP + (wx, wy)
                if len(seg) == 0:
                    continue
                loops = s.get_parts(s.line_merge(s.multilinestrings(s.linestrings(seg))))
                loops = loops[s.get_num_coordinates(loops) >= 4]
                # simplified together, so straightened outlines never cross each other
                loops = s.get_parts(s.simplify(s.multilinestrings(loops), 0.8, preserve_topology=True))
                if len(loops) == 0:
                    continue
                g = s.build_area(s.multilinestrings(loops))          # even-odd
                g = s.make_valid(g)
                # only inside the areas being redrawn, never over the shader's own places
                zone = s.union_all(s.buffer(layers['redo'][got], 6.0, quad_segs=4))
                keep = trees['shader'].query(box)
                if len(keep):
                    zone = s.difference(zone, s.union_all(s.buffer(layers['shader'][keep], 6.0, quad_segs=4)))
                g = s.intersection(g, s.intersection(zone, s.box(*core)), grid_size=0.01)
                for p in polygons(g):
                    if p.area >= 20:
                        rr = round_corners(rings_of(p), lo=6.0, hi=110.0, cut=2.0)
                        out[c].extend(polygons(s.Polygon(rr[0], rr[1:])))
    for name, v in zip(('cover_a', 'cover_c', 'cover_u'), out):
        layers[name] = split(np.array(v, dtype=object))

# -------------------------------------------------------------- per cell
W = None

class World:
    def __init__(self):
        d = pickle.load(open(CACHE, 'rb'))
        self.layers, self.cells, self.junctions = d['layers'], d['cells'], d['junctions']
        self.lines, self.centre = d['lines'], d['centre']
        self.extra = d['extra']
        self.tree = {k: s.STRtree(v) for k, v in self.layers.items()}
        self.ltree = {k: s.STRtree(v) for k, v in self.lines.items()}
        b = open(STREAM + 'walks.bin', 'rb').read()
        self.walk_bytes = b
        self.walks = {}
        for i in range(struct.unpack_from('<i', b, 4)[0]):
            x, y, pos, size = struct.unpack_from('<hhii', b, 8 + i * 12)
            self.walks[x, y] = (pos, size)
        self._pages = {}
        self.old = OldGround()

    def walk_page(self, key):
        if key not in self.walks:
            return None
        if key not in self._pages:
            if len(self._pages) > 24:
                self._pages.clear()
            pos, size = self.walks[key]
            self._pages[key] = np.frombuffer(zlib.decompress(self.walk_bytes[pos:pos + size], -15),
                                             np.uint8).reshape(N, N, 4)
        return self._pages[key]

    def near(self, name, box, clip=True):
        g = self.layers[name][np.sort(self.tree[name].query(s.box(*box)))]
        if not clip or len(g) == 0:
            return g
        b = s.bounds(g)
        out = (b[:, 0] < box[0]) | (b[:, 1] < box[1]) | (b[:, 2] > box[2]) | (b[:, 3] > box[3])
        if out.any():
            g = g.copy()
            g[out] = [s.clip_by_rect(x, *box) for x in g[out]]
            g = polygons(g)
        return g

def union(g):
    if len(g) == 0:
        return s.Polygon()
    try:
        return s.union_all(g)
    except s.errors.GEOSException:
        return s.union_all(s.make_valid(g), grid_size=0.01)

def rings_of(g):
    out = []
    for p in polygons(g):
        out.append(s.get_coordinates(p.exterior))
        out.extend(s.get_coordinates(r) for r in p.interiors)
    return out

def round_corners(rings, passes=2, lo=6.0, hi=55.0, cut=1.8):
    """replace polygonal bends by short chords; right angles are left alone"""
    out = []
    for c in rings:
        p = c[:-1]
        for _ in range(passes):
            if len(p) < 4:
                break
            a = p - np.roll(p, 1, 0)
            b = np.roll(p, -1, 0) - p
            la, lb = np.hypot(*a.T), np.hypot(*b.T)
            turn = np.degrees(np.abs(np.arctan2(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0], (a * b).sum(1))))
            m = (turn > lo) & (turn < hi) & (la > 0.3) & (lb > 0.3)
            if not m.any():
                break
            u = p - a / np.maximum(la, 1e-9)[:, None] * np.minimum(cut, 0.45 * la)[:, None]
            v = p + b / np.maximum(lb, 1e-9)[:, None] * np.minimum(cut, 0.45 * lb)[:, None]
            count = np.where(m, 2, 1)
            start = np.concatenate(([0], np.cumsum(count)[:-1]))
            q = np.empty((count.sum(), 2))
            q[start] = np.where(m[:, None], u, p)
            q[start[m] + 1] = v[m]
            p = q
        out.append(np.concatenate((p, p[:1])))
    return out

def geometry(key):
    """vector layers of one cell, window = cell +/- MARGIN. rings per channel."""
    i, j = key
    box = (i * CELL - MARGIN, j * CELL - MARGIN, (i + 1) * CELL + MARGIN, (j + 1) * CELL + MARGIN)
    road = union(np.concatenate((W.near('road', box), W.near('hull_s', box))))
    bld = W.near('bld', box, clip=False)
    survey_walk_c = W.near('wc', box)
    # junction corner radii: closing, only near junctions, never over islands or buildings
    jn = W.junctions
    jn = jn[(jn[:, 0] > box[0]) & (jn[:, 0] < box[2]) & (jn[:, 1] > box[1]) & (jn[:, 1] < box[3])]
    added = []
    if len(jn) and not road.is_empty:
        guard = []
        if len(bld):
            guard += list(s.buffer(bld, 0.6, quad_segs=2))
        guard += list(survey_walk_c)
        guard = union(np.array(guard, dtype=object))
        islands = [h for h in (s.Polygon(r) for p in polygons(road) for r in p.interiors) if 12 < h.area < 1500]
        for r in np.unique(jn[:, 2]):
            sel = jn[jn[:, 2] == r]
            discs = union(s.buffer(s.points(sel[:, :2]), 14.0, quad_segs=6))
            local = s.intersection(road, s.buffer(discs, 2 * r + 8))
            closed = local.buffer(r, quad_segs=8).buffer(-r, quad_segs=8)
            # whole fillets that reach a junction, never cut off at the 14 m circle
            extra = s.difference(closed, road)
            found = polygons(extra)
            if len(found):
                s.prepare(discs)
                found = found[s.intersects(discs, found)]
            extra = union(found)
            if not guard.is_empty:
                extra = s.difference(extra, guard)
            # a traffic island or small lawn the closing would mostly fill stays as surveyed
            if islands and not extra.is_empty:
                lost = s.area(s.intersection(np.array(islands, dtype=object), extra))
                gone = [h for h, a in zip(islands, lost) if a > 0.3 * h.area]
                if gone:
                    # it keeps its body and still gets 2 m corner radii
                    keep = s.buffer(s.buffer(np.array(gone, dtype=object), -2.0), 2.0)
                    keep = np.where(s.is_empty(keep), np.array(gone, dtype=object), keep)
                    extra = s.difference(extra, union(keep))
            # a filled strip between parallel pavements is long; a corner fillet is small
            added += [p for p in polygons(extra) if p.area < 90]
    road_f = union(np.array([road, *s.buffer(np.array(added, dtype=object), 0.03, quad_segs=2)], dtype=object))

    lots = W.near('lot', box)
    vehicle = union(np.array([road_f, *W.near('drive', box), *lots], dtype=object))
    vehicle = vehicle.buffer(-0.6, quad_segs=4).buffer(0.6, quad_segs=4)
    # holes that are only raster noise between overlapping sources
    vehicle = union(polygons(vehicle))

    walk_c = union(survey_walk_c)
    walk_b = union(W.near('wb', box))
    heal = lambda g: g.buffer(0.8, quad_segs=4).buffer(-0.8, quad_segs=4).buffer(-0.2, quad_segs=4).buffer(0.2, quad_segs=4)
    walk_c = heal(walk_c) if not walk_c.is_empty else walk_c
    walk_b = heal(walk_b) if not walk_b.is_empty else walk_b

    # path centre lines where the survey has nothing
    have = union(np.array([vehicle, walk_c, walk_b], dtype=object))
    cover = have.buffer(2.5, quad_segs=2)
    extra = {}
    for name, half in (('p_paved', 1.0), ('p_dirt', 0.75)):
        idx = W.ltree[name].query(s.box(*box))
        if len(idx) == 0:
            continue
        line = s.clip_by_rect(s.union_all(W.lines[name][np.sort(idx)]), *box)
        far = s.difference(line, cover)
        far = [p for p in s.get_parts(far) if p.length > 5]
        if not far:
            continue
        # reach back to the pavement so the path joins it
        keep = s.intersection(line, union(s.buffer(np.array(far, dtype=object), 2.7, quad_segs=2)))
        extra[name] = s.buffer(keep, half, quad_segs=6)
    if 'p_paved' in extra:
        walk_b = union(np.array([walk_b, extra['p_paved']], dtype=object))
    # concrete and bituminous walks that all but touch are one path
    both = union(np.array([walk_c, walk_b], dtype=object))
    if not both.is_empty:
        bridge = polygons(s.difference(both.buffer(0.8, quad_segs=4).buffer(-0.8, quad_segs=4), both, grid_size=0.01))
        bridge = bridge[s.area(bridge) > 0.02]
        if len(bridge):
            walk_c = union(np.array([walk_c, *s.buffer(bridge, 0.05, quad_segs=2)], dtype=object))
    unp = list(W.near('unp', box))
    if 'p_dirt' in extra:
        unp += list(polygons(extra['p_dirt']))
    unp = union(np.array(unp, dtype=object))
    if not unp.is_empty:
        unp = unp.buffer(0.3, quad_segs=3).buffer(-0.3, quad_segs=3)

    vehicle, walk_b, walk_c, unp = tidy(vehicle, walk_b, walk_c, unp, road_f, bld)
    walk_g = union(np.array([walk_c, walk_b], dtype=object))
    return dict(box=box, junctions=jn, road=road_f, vehicle_g=vehicle, walk_g=walk_g,
                vehicle=round_corners(rings_of(vehicle)),
                walk_b=round_corners(rings_of(walk_b), cut=1.2),
                walk_c=round_corners(rings_of(walk_c), cut=1.2),
                unp=round_corners(rings_of(unp), cut=1.2))

def sdf(rings, ox, oy, w=N, h=N, band=True):
    """signed distance (positive inside, even-odd) at samples (ox+k*STEP, oy+l*STEP), clipped to +-NARROW"""
    dist = np.full(w * h, NARROW * NARROW, np.float32)
    inside = np.zeros((h, w), bool)
    if rings:
        a = np.concatenate([r[:-1] for r in rings]) - (ox, oy)
        b = np.concatenate([r[1:] for r in rings]) - (ox, oy)
        # parity scanline
        lo, hi = np.minimum(a[:, 1], b[:, 1]), np.maximum(a[:, 1], b[:, 1])
        first = np.clip(np.ceil(lo / STEP), 0, h).astype(np.int64)
        last = np.clip(np.ceil(hi / STEP), 0, h).astype(np.int64)
        n = last - first
        k = np.repeat(np.arange(len(a)), n)
        if len(k):
            row = np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n) + first[k]
            t = (row * STEP - a[k, 1]) / (b[k, 1] - a[k, 1])
            x = a[k, 0] + t * (b[k, 0] - a[k, 0])
            col = np.clip(np.ceil(x / STEP), 0, w).astype(np.int64)
            flips = np.bincount(row * (w + 1) + col, minlength=h * (w + 1)).reshape(h, w + 1)
            inside = (np.cumsum(flips, axis=1)[:, :w] & 1).astype(bool)
        # exact distance in a narrow band
        m = ((np.maximum(a[:, 0], b[:, 0]) > -NARROW) & (np.minimum(a[:, 0], b[:, 0]) < w * STEP + NARROW) &
             (hi > -NARROW) & (lo < h * STEP + NARROW))
        a, b = a[m], b[m]
        if len(a) and band:
            n = np.maximum(1, np.ceil(np.hypot(*(b - a).T) / 2.0)).astype(np.int64)
            k = np.repeat(np.arange(len(a)), n)
            f = np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)
            d = (b - a)[k] / n[k][:, None]
            p = a[k] + d * f[:, None]
            size = int((2.0 + 2 * NARROW) / STEP) + 2
            start = np.floor((np.minimum(p, p + d) - NARROW) / STEP).astype(np.int64)
            off = np.arange(size)
            for s0 in range(0, len(p), 4000):
                sl = slice(s0, s0 + 4000)
                cols = start[sl, 0, None] + off
                rows = start[sl, 1, None] + off
                px = (cols * STEP - p[sl, 0, None]).astype(np.float32)[:, None, :]
                py = (rows * STEP - p[sl, 1, None]).astype(np.float32)[:, :, None]
                dx = d[sl, 0].astype(np.float32)[:, None, None]
                dy = d[sl, 1].astype(np.float32)[:, None, None]
                u = np.clip((px * dx + py * dy) / np.maximum(dx * dx + dy * dy, 1e-9), 0, 1)
                d2 = (px - u * dx) ** 2 + (py - u * dy) ** 2
                ok = (cols[:, None, :] >= 0) & (cols[:, None, :] < w) & (rows[:, :, None] >= 0) & (rows[:, :, None] < h)
                at = rows[:, :, None] * w + cols[:, None, :]
                np.minimum.at(dist, at[ok], d2[ok])
    d = np.sqrt(dist).reshape(h, w)
    return np.where(inside, d, -d)

def authority(name, key):
    """1 - coverage ramp: 0 inside protected polygons, 1 from 6 m away"""
    from scipy import ndimage
    pad = 13
    i, j = key
    ox, oy = i * CELL - 0.25 - pad * STEP, j * CELL - 0.25 - pad * STEP
    n = N + 2 * pad
    g = W.near(name, (ox - 1, oy - 1, ox + n * STEP + 1, oy + n * STEP + 1))
    if len(g) == 0:
        return np.ones((N, N), np.float32)
    mask = np.zeros((n, n), bool)
    for p in g:      # one by one: protected polygons overlap each other
        mask |= sdf(rings_of(p), ox, oy, n, n) > 0
    if not mask.any():
        return np.ones((N, N), np.float32)
    d = ndimage.distance_transform_edt(~mask) * STEP
    return np.clip(d[pad:-pad, pad:-pad] / 6.0, 0, 1).astype(np.float32)

def old_near(key, drawn):
    """1 within 3 m of the old paving or its redrawn outline, 0 from 4 m"""
    from scipy import ndimage
    pad = 9
    i, j = key
    mask = W.old.window(i * 288 - 1 - pad, j * 288 - 1 - pad, N + 2 * pad, N + 2 * pad).any(0)
    mask[pad:-pad, pad:-pad] |= drawn
    if not mask.any():
        return np.zeros((N, N), np.float32)
    far = ndimage.distance_transform_edt(~mask)[pad:-pad, pad:-pad] * STEP
    return np.clip(4.0 - far, 0, 1).astype(np.float32)

def kerb_weight(key):
    """1 where authored kerb geometry decides the road edge"""
    from scipy import ndimage
    i, j = key
    if not any((i + a, j + b) in W.walks for a in (-1, 0, 1) for b in (-1, 0, 1)):
        return None
    pad = 24
    big = np.zeros((N + 2 * pad, N + 2 * pad), bool)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            page = W.walk_page((i + a, j + b))
            if page is None:
                continue
            rows, cols = np.nonzero(page[..., 0] > 200)
            rows, cols = rows + pad + b * 288, cols + pad + a * 288
            m = (rows >= 0) & (rows < big.shape[0]) & (cols >= 0) & (cols < big.shape[1])
            big[rows[m], cols[m]] = True
    if not big.any():
        return None
    d = ndimage.distance_transform_edt(~big)[pad:-pad, pad:-pad] * STEP
    w = np.clip((KERB_ZONE + 2 - d) / 2.0, 0, 1)
    return w.astype(np.float32) if w.any() else None

def triangle_cover(out, key, road, walks=None):
    """Join the surveyed walk and drive under the projecting roof of toa-10185."""
    if key != (-2, 6):
        return
    # Survey edge 3, in east/south metres. u runs along the frontage, v into the lot.
    ox, oy = key[0] * CELL - STEP / 2, key[1] * CELL - STEP / 2
    east = ox + np.arange(N) * STEP + 308.09
    south = oy + np.arange(N)[:, None] * STEP - 969.32
    u = .72511907 * east + .68862350 * south
    v = .68862350 * east - .72511907 * south
    # Both survey polygons stop at the roof. Keep the raised divider beyond u=35.91.
    mask = ((u >= 31.80) & (u <= 35.91) & (v >= 9.74) & (v <= 13.76) &
            (out[..., 3] == 255) & (out[..., :3].max(axis=2) < 128))
    mask &= sdf(rings_of(road), ox, oy) < -.5
    if walks is not None:
        mask &= walks[..., 0] <= 200  # authored kerbs
    # Extend the distance fields half a metre past the cuts, but write only the gap.
    # Overlap by 16 cm each side of u=33.42 so interpolation leaves no grass seam.
    along = np.minimum(v[mask] - 9.24, 14.26 - v[mask])
    for channel, left, right in ((0, 33.26, 35.91), (1, 31.80, 33.58)):
        distance = np.minimum(along, np.minimum(u[mask] - left, right - u[mask]))
        values = np.rint(128 + 60 * distance).clip(0, 255)
        out[..., channel][mask] = np.maximum(out[..., channel][mask], values)


def page(key, geo=None):
    geo = geo or geometry(key)
    i, j = key
    ox, oy = i * CELL - 0.25, j * CELL - 0.25
    veh = sdf(geo['vehicle'], ox, oy)
    wb = sdf(geo['walk_b'], ox, oy)
    wc = sdf(geo['walk_c'], ox, oy)
    unp = sdf(geo['unp'], ox, oy)
    w = kerb_weight(key)
    if w is not None:
        # beside modelled kerbs the pavement is exactly the game road, as the geometry is
        box = geo['box']
        raw = union(np.concatenate((W.near('hull_r', box), W.near('drive', box), W.near('lot', box))))
        veh = veh * (1 - w) + sdf(rings_of(raw), ox, oy) * w
    # where the old ground used to stay: its paving, redrawn with clean edges
    redo = authority('redo', key)
    take = 0
    if redo.min() < 1:
        own = (redo < 1) & (authority('shader', key) >= 1)
        core = own & (redo <= 0)
        ca, cc, cg = (sdf(rings_of(union(W.near(n, geo['box']))), ox, oy) for n in ('cover_a', 'cover_c', 'cover_u'))
        road = sdf(rings_of(geo['road']), ox, oy)
        veh = np.maximum(np.where(core, road, veh), ca)
        wb = np.where(core, -NARROW, wb)
        wc = np.maximum(np.where(core, -NARROW, wc), cc)
        unp = np.maximum(np.where(core, -NARROW, unp), cg)
        take = np.where(own, old_near(key, np.maximum(np.maximum(ca, cc), cg) > 0), 0).astype(np.float32)
    old = W.walk_page(key)
    if old is not None:
        # keep the existing public walk distances (B asphalt, A concrete; byte = 128+120 m)
        for ch, mine in ((2, wb), (3, wc)):
            v = (old[..., ch].astype(np.float32) - 128) / 120
            np.maximum(mine, np.where(old[..., ch] > 0, v, -NARROW), out=mine)
    asphalt = np.maximum(veh, wb)
    concrete = np.minimum(wc, -veh)
    if len(W.near('door', geo['box'])):
        # entrance walk, laid on the paving that is there
        door = sdf(rings_of(union(W.near('door', geo['box']))), ox, oy)
        door = np.minimum(np.minimum(door, asphalt + 0.3), -sdf(rings_of(geo['road']), ox, oy))
        concrete = np.maximum(concrete, door)
    gravel = np.minimum(unp, -np.maximum(asphalt, concrete))
    a = authority('hard', key)
    soft = authority('soft', key)
    if soft.min() < 1:
        soft = np.maximum(soft, np.clip((sdf(rings_of(geo['road']), ox, oy) + 0.5) / 0.4, 0, 1))
    a = np.minimum(a, np.maximum(soft, take))
    if key in W.extra:
        a = np.minimum(a, take)
    out = np.empty((N, N, 4), np.uint8)
    for c, v in enumerate((asphalt, concrete, gravel)):
        out[..., c] = np.clip(np.rint(128 + 60 * v), 0, 255)
    out[..., 3] = np.rint(255 * a)
    triangle_cover(out, key, geo['road'], old)
    return out

def load():
    global W
    if W is None:
        if not os.path.exists(CACHE):
            prepare()
        W = World()
    return W

def job(key):
    try:
        t = time.time()
        raw = page(key).tobytes()
        c = zlib.compressobj(6, zlib.DEFLATED, -15)
        return key, c.compress(raw) + c.flush(), time.time() - t, None
    except Exception as e:
        import traceback
        return key, None, 0, traceback.format_exc()

def read_pages(path=None):
    b = open(path or G + '/out/ground.bin', 'rb').read()
    assert struct.unpack_from('<I', b)[0] == 0x314b5747, 'not GWK1'
    out = {}
    for i in range(struct.unpack_from('<i', b, 4)[0]):
        x, y, pos, size = struct.unpack_from('<hhii', b, 8 + i * 12)
        out[x, y] = (pos, size)
    return b, out

def decode(b, spec):
    pos, size = spec
    return np.frombuffer(zlib.decompress(b[pos:pos + size], -15), np.uint8).reshape(N, N, 4)

def main():
    args = sys.argv[1:]
    t0 = time.time()
    if '--prep' in args or not os.path.exists(CACHE):
        prepare()
    load()
    if '--cell' in args:
        key = tuple(map(int, args[args.index('--cell') + 1].split(',')))
        p = page(key)
        np.save(f'{TMP}/cell_{key[0]}_{key[1]}.npy', p)
        print(f'cell {key} in {time.time() - t0:.1f} s; asphalt {np.mean(p[..., 0] > 128):.1%} '
              f'concrete {np.mean(p[..., 1] > 128):.1%} gravel {np.mean(p[..., 2] > 128):.1%} '
              f'authority {p[..., 3].mean() / 255:.1%}')
        return
    import multiprocessing as mp
    cells = W.cells
    done, fail, slow = {}, [], []
    with mp.get_context('fork').Pool(4) as pool:
        for n, (key, data, dt, err) in enumerate(pool.imap_unordered(job, cells, chunksize=6)):
            if err:
                fail.append(key)
                if len(fail) < 4:
                    print(key, err)
            else:
                done[key] = data
                slow.append((dt, key))
            if n % 500 == 499:
                print(f'{n + 1}/{len(cells)} {time.time() - t0:.0f} s', flush=True)
    if fail:
        print('FAILED cells', len(fail), fail[:20])
        sys.exit(1)
    keys = [k for k in cells if k in done]
    pos = 8 + 12 * len(keys)
    with open(G + '/out/ground.bin.tmp', 'wb') as f:
        f.write(struct.pack('<Ii', 0x314b5747, len(keys)))
        for k in keys:
            f.write(struct.pack('<hhii', k[0], k[1], pos, len(done[k])))
            pos += len(done[k])
        for k in keys:
            f.write(done[k])
    os.replace(G + '/out/ground.bin.tmp', G + '/out/ground.bin')
    slow.sort(reverse=True)
    print(f'wrote {len(keys)} pages, {pos / 1e6:.1f} MB, {time.time() - t0:.0f} s; '
          f'median cell {slow[len(slow) // 2][0]:.2f} s, slowest {slow[0][0]:.1f} s {slow[0][1]}')

if __name__ == '__main__':
    main()
