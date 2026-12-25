"""Build records/buildings.json from public records (see GEO.md).

./run.sh py engine/records.py
Sources: Amherst 2009 survey, MassGIS building outlines and assessor parcels,
the game's buildings (to replace) and its hand-made content (to protect).
No owner names, sale data or house numbers are read into the output.
"""
import collections, glob, json, math, os, re, struct, time, zlib
import numpy as np, pyogrio, pyproj, shapely as s
from shapely.geometry.polygon import orient
from PIL import Image, ImageDraw

T0 = time.time()
G = '/Users/adityapatel/Documents/GitHub/gta-amherst/_worktrees/geo/'
R = '/Users/adityapatel/Documents/GitHub/gta-amherst/'
S = R + '.source-versions/linden-brook-02/'
LIVE = R + '_worktrees/detail-pass/Assets/StreamingAssets/Amherst/'
D = '/Volumes/2TB_SFP/Amherst-Studio/Geographic-Data/Public-Records-20261223'
GDB = '/vsizip/{' + R + '.cache/alignment/Amherst_MA_Basemap_2009.lpk}/data/TOA_2009_Landbase.gdb'
FT, SQFT = .3048, .09290304


def to_map(crs):
    """CRS coordinates -> game map (x, south)."""
    p = None if crs == 4326 else pyproj.Transformer.from_crs(crs, 4326, always_xy=True)

    def f(a):
        lon, lat = (a[:, 0], a[:, 1]) if p is None else p.transform(a[:, 0], a[:, 1])
        return np.column_stack(((lon + 72.515) * 82350, (42.39 - lat) * 111090))
    return f


def load(path):
    with open(path) as fh:
        return json.load(fh)


def polys(g):
    return [p for p in (s.get_parts(s.make_valid(g)) if not g.is_valid else s.get_parts(g))
            if p.geom_type == 'Polygon' and p.area > 1]


# ------------------------------------------------------------------ outlines
items, extras = [], []   # building outlines; decks, porches, stairs
meta, fid, geo, col = pyogrio.raw.read(GDB, layer='TOA09_STRUCTURES', return_fids=True, force_2d=True,
                                       columns=['TYPE', 'NAME', 'Height'])
F = {n: col[k] for k, n in enumerate(meta['fields'])}
geo = s.transform(s.from_wkb(geo), to_map(2249))
KEEP = {'BLDG': 'BLDG', 'OUTBLDG': 'OUTBLDG', 'BARN': 'OUTBLDG', 'MOBILE': 'BLDG'}
EXTRA = {'DECK': 'decks', 'PORCH': 'porches', 'STAIR': 'stairs'}
survey_any = []
for k, g in enumerate(geo):
    t = str(F['TYPE'][k])
    if t in EXTRA:
        extras += [(EXTRA[t], p) for p in polys(g)]
        survey_any += polys(g)
    elif t in KEEP:
        h = F['Height'][k]
        ps = sorted(polys(g), key=lambda p: -p.area)
        for n, p in enumerate(ps):
            if p.area < 6:
                continue
            items.append(dict(id=f'toa-{int(fid[k])}' + (f'-{n}' if n else ''), geom=p, type=KEEP[t],
                              fid=int(fid[k]), src='survey', town=None,
                              hft=float(h) if h is not None and np.isfinite(h) else 0.,
                              name=(str(F['NAME'][k]).strip() or None) if F['NAME'][k] else None))
            survey_any.append(p)
n_survey = len(items)

state = {}
for tid, path in ((8, D + '/structures-8/structures_poly_8.shp'), (117, D + '/structures-117/structures_poly_117.shp')):
    meta, _, geo, col = pyogrio.raw.read(path, columns=['STRUCT_ID', 'SOURCEDATE', 'TOWN_ID'])
    F = {n: col[k] for k, n in enumerate(meta['fields'])}
    for k, g in enumerate(s.transform(s.from_wkb(geo), to_map(26986))):
        sid = str(F['STRUCT_ID'][k])
        if sid not in state:
            state[sid] = (g, int(F['TOWN_ID'][k]), str(F['SOURCEDATE'][k])[:4])
survey_tree = s.STRtree(survey_any)
state_added = collections.Counter()
skip_overlap = skip_old = 0
for sid, (g, town, date) in state.items():
    for n, p in enumerate(sorted(polys(g), key=lambda p: -p.area)):
        if p.area < 25:
            continue
        hit = survey_tree.query(p, 'intersects')
        cover = sum(p.intersection(survey_any[i]).area for i in hit) / p.area
        if cover > .2:
            skip_overlap += 1
            continue
        if town == 8 and not date > '2009':
            skip_old += 1
            continue
        items.append(dict(id=f'ma-{sid}' + (f'-{n}' if n else ''), geom=p, type='STATE', fid=None, src='state',
                          town='hadley' if town == 117 else 'amherst', hft=0., name=None, date=date))
        state_added[town] += 1

# Survey buildings with no newer state outline at all: possibly demolished since 2009.
st_geo = [g for g, _, _ in state.values()]
st_tree = s.STRtree(st_geo)
q = st_tree.query([it['geom'] for it in items[:n_survey]], 'intersects')[0]
gone = set(range(n_survey)) - set(q.tolist())
gone_big = sum(1 for i in gone if items[i]['geom'].area > 70)

N = len(items)
geoms = np.array([it['geom'] for it in items])
areas = s.area(geoms)
tree = s.STRtree(geoms)
reps = s.point_on_surface(geoms)

# ------------------------------------------------------------------ parcels
parcels = []
for town in ('amherst', 'hadley'):
    feats = load(f'{D}/parcels-{town}.geojson')['features']
    pg = s.from_geojson([json.dumps(f['geometry']) for f in feats])
    pg = s.make_valid(s.transform(pg, to_map(4326)))
    parcels += [(g, f['properties'], town) for g, f in zip(pg, feats)]
ptree = s.STRtree([p[0] for p in parcels])


def clean(v):
    v = (v or '').strip()
    return v or None


def has_building(p):
    st = (p['STYLE'] or '').strip()
    return ((p['BLD_AREA'] or 0) > 0, st not in ('', 'Vacant Land', 'Outbuildings'), p['BLD_AREA'] or 0)


inside = collections.defaultdict(list)
for i, k in zip(*ptree.query(reps, 'within')):
    inside[int(i)].append(int(k))
parcel_of, members = {}, collections.defaultdict(list)
for i, ks in inside.items():
    best = max(ks, key=lambda k: has_building(parcels[k][1]))
    parcel_of[i] = best
    # stacked parcels share one outline: group their buildings together
    members[(parcels[best][2], parcels[best][1]['LOC_ID'])].append(i)
for i, it in enumerate(items):
    if it['town'] is None:
        it['town'] = parcels[parcel_of[i]][2] if i in parcel_of else 'amherst'


def code_of(p):
    return str(p['USE_CODE'] or '').strip()


def residential(p):
    c = code_of(p)
    return c[:1] == '1' and c[:2] not in ('13',) or c.startswith('01')


def shared(p):
    """Several buildings built together: condos and apartment complexes."""
    return code_of(p)[:3] in ('102', '104', '105', '111', '112', '109') or 'Condo' in (p['STYLE'] or '') \
        or (p['STYLE'] or '') in ('Apartments', 'Apt Complex')


HOUSE_STYLE = re.compile(r'Ranch|Cape|Colonial|Farmhouse|Saltbox|Bungalow|Gambrel|Split|Victorian|Conventional|'
                         r'Contemp|Old Style|Antique|ANTIQUE|Coloni|Duplex|Three family|Family Conver', re.I)


def number(v, lo, hi):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return None
    return v if lo <= v <= hi else None


facts = {}
rejected = collections.Counter()
examples = collections.defaultdict(list)


def reject(kind, i, text):
    rejected[kind] += 1
    if len(examples[kind]) < 6:
        c = items[i]['geom'].centroid
        examples[kind].append(f"{items[i]['id']} at map ({c.x:.0f}, {c.y:.0f}): {text}")


for key, mem in members.items():
    mains = [i for i in mem if items[i]['type'] != 'OUTBLDG']
    top = max(mains, key=lambda i: areas[i]) if mains else None
    for i in mem:
        p = parcels[parcel_of[i]][1]
        f = dict(use=clean(p['USE_DESC']), style=None, stories=None, year=None, main=i == top,
                 res=residential(p), code=code_of(p))
        facts[i] = f
        if items[i]['type'] == 'OUTBLDG':
            continue
        if not (i == top or shared(p)):
            continue
        style = clean(p['STYLE'])
        if style in ('Vacant Land', 'Outbuildings'):
            reject('building on a parcel recorded as ' + style, i, f"{areas[i]:.0f} m2, style dropped")
            continue
        stories = number(p['STORIES'], .9, 30)
        year = number(p['YEAR_BUILT'], 1650, 2026)
        bld = (p['BLD_AREA'] or 0) * SQFT
        if style and HOUSE_STYLE.search(style) and areas[i] > 600:
            reject('house style on a footprint over 600 m2', i, f"{style}, {areas[i]:.0f} m2; facts dropped")
            continue
        if bld > 0 and not shared(p):
            ratio = areas[i] * (stories or 1) / bld
            multi = not f['res'] and len(mains) > 1
            if multi and not .33 <= ratio <= 3:
                reject('institutional parcel: footprint does not match assessor floor area', i,
                       f"{areas[i]:.0f} m2 x {stories} vs {bld:.0f} m2; facts dropped")
                continue
            if ratio > 5 or ratio < .15:
                reject('footprint far from assessor floor area (kept style, check)', i,
                       f"{style}, {areas[i]:.0f} m2 x {stories} vs {bld:.0f} m2")
        f.update(style=style, stories=stories, year=int(year) if year else None)
    if len(mains) > 3 and not residential(parcels[parcel_of[mem[0]]][1]) and not shared(parcels[parcel_of[mem[0]]][1]):
        rejected['non-residential parcels with 4+ buildings (facts to the largest only)'] += 1

# ------------------------------------------------------------------ kind, height
# shop brands, and two survey names that are family names of former homes
BRAND = re.compile(r'dunkin|mcdonald|burger|subway|cvs|walgreen|waskiewicz|wysocki', re.I)
for i, it in enumerate(items):
    f = facts.get(i) or dict(use=None, style=None, stories=None, year=None, main=True, res=True, code='')
    a = areas[i]
    hm = it['hft'] * FT
    nonres = f['code'][:1] in ('3', '4', '7', '9') and not f['code'].startswith(('93', '71', '72'))
    apartments = f['code'][:3] in ('111', '112')
    if it['type'] == 'OUTBLDG':
        kind = 'large' if a >= 600 else 'outbuilding'
    elif a >= 600 or (f['stories'] or 0) >= 4 or (a >= 300 and (nonres or apartments or hm > 14)) \
            or (nonres and a >= 150):
        kind = 'large'
    elif f['main'] or a > 70:
        kind = 'house'
    else:
        kind = 'outbuilding'
    if kind == 'outbuilding':
        f = dict(f, style=None, stories=None, year=None)
    height = None
    if hm >= 2:
        cap = {'house': 18, 'outbuilding': 10, 'large': 100}[kind]
        if hm > cap or (kind == 'house' and f['stories'] and hm > f['stories'] * 4 + 7):
            reject('survey height implausible (dropped)', i, f"{kind} {hm:.1f} m, stories {f['stories']}")
        else:
            height = round(hm, 1)
    name = it['name']
    # no house numbers, shop brands or names of private homes
    if name and (BRAND.search(name) or re.match(r'\s*\d', name) or (f['res'] and f['code'][:3] not in ('111', '112'))):
        name = None
    it.update(kind=kind, height=height, name=name, style=f['style'], stories=f['stories'], year=f['year'], use=f['use'])

# ------------------------------------------------------------------ game buildings
gm = load(S + 'src/map.json')['buildings']
NG = len(gm)


def game_poly(b):
    x, z, w, d, a, _, _, ring = b[:8]
    if ring and len(ring) >= 6:
        g = s.Polygon(np.array(ring, float).reshape(-1, 2))
    else:
        c, q_ = math.cos(a), math.sin(a)
        g = s.Polygon([(x + c * u - q_ * v, z + q_ * u + c * v) for u, v in
                       ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))])
    return g if g.is_valid else g.buffer(0)


gpoly = np.array([game_poly(b) for b in gm])
gpts = s.points([b[0] for b in gm], [b[1] for b in gm])
game_of = {}
# anchor inside a footprint
for g, i in zip(*tree.query(gpts, 'within')):
    g, i = int(g), int(i)
    if g not in game_of or areas[i] > areas[game_of[g]]:
        game_of[g] = i
# footprints overlapping
cand = collections.defaultdict(list)
q = tree.query(gpoly, 'intersects')
inter = s.area(s.intersection(gpoly[q[0]], geoms[q[1]]))
ov = collections.defaultdict(list)
for g, i, a in zip(q[0].tolist(), q[1].tolist(), inter.tolist()):
    share = a / max(1e-3, min(areas[i], gpoly[g].area))
    ov[g].append((i, a, a / areas[i], share))
for g, lst in ov.items():
    if g not in game_of:
        i, a, _, share = max(lst, key=lambda t: t[1])
        if share > .3:
            game_of[g] = i
near = tree.query_nearest(gpts, max_distance=4., all_matches=False)
for g, i in zip(*near):
    game_of.setdefault(int(g), int(i))

# ------------------------------------------------------------------ what is hand made
idx = load(LIVE + 'index.bin')
with open(LIVE + 'world.bin', 'rb') as fh:
    world = fh.read()
stock = collections.defaultdict(set)
boxes = []
for key, (pos, ln, _) in idx.items():
    d = zlib.decompressobj()
    raw = d.decompress(world[pos:pos + ln])
    n = struct.unpack_from('<I', raw)[0]
    m = json.loads(raw[4:4 + n])
    for r in m[0]:
        if 24 <= r[0] <= 43 or 50 <= r[0] <= 63:
            stock[(round(r[1], 1), round(r[3], 1))].add(r[0])
    boxes += m[1]

routes = load(LIVE + 'routes.bin')
stops = [(p[0], p[1]) for p in routes['stops']]
prot = [None] * N
greason = [None] * NG


def mark(i, why):
    if prot[i] is None:
        prot[i] = why


CENTER = lambda x, z: -5 <= math.floor(x / 144) <= -2 and 8 <= math.floor(z / 144) <= 13
COLLEGE_CORE = lambda x, z: (math.floor(x / 144), math.floor(z / 144)) == (-8, 0)
SCHOOL_TILES = {(1, 1), (1, 2), (1, 7), (2, 4)}
NAMED = ['Town Hall', 'Du Bois', 'Old Chapel', 'Bromery', 'Jones Library', 'Jones Lib', 'North Amherst Library',
         'North Amherst Branch', 'Johnson Chapel', 'South College', 'North College', 'Williston Hall', 'Appleton Hall',
         'Frost Library', 'Octagon', 'James Hall', 'Stearns Hall', 'Pratt Dorm', 'Chapin Hall', 'Wildwood',
         'Regional High', 'Regional Middle', 'Campus Center Parking', 'Hampshire Mall', 'Fire Department',
         'University of Massachusetts Police', 'Emily Dickinson', 'Homestead']

generic = 0
for g, b in enumerate(gm):
    x, z, name = b[0], b[1], str(b[6])
    ids = stock.get((round(x, 1), round(z, 1)), set())
    near_stop = any(math.hypot(x - a, z - c) < 220 for a, c in stops)
    scene = CENTER(x, z) or COLLEGE_CORE(x, z) or (math.floor(x / 144), math.floor(z / 144)) in SCHOOL_TILES
    if ids & {38, 39} or name in ('175', 'Homestead'):
        greason[g] = 'own model (175 or Dickinson Homestead)'
    elif any(n in name for n in NAMED):
        greason[g] = 'landmark with its own hand-made model'
    elif not ids:
        if b[7] and near_stop and not scene:
            generic += 1     # generic building() polygon baked into the tile
        else:
            greason[g] = 'downtown hand-made scene' if CENTER(x, z) else 'no stock shape in the live tile: hand-made model'


def addr(x, z):
    return (round(x * 10), round(z * 10))


gaddr = {addr(b[0], b[1]): g for g, b in enumerate(gm)}
# Surveyed house models (roofs fitted to lidar).
home_rects, points = [], []          # footprints of bespoke models; (x, south, reach, reason)
homes = []
for fn in ('neighborhood-roofs', 'north-roofs', 'gable-roofs', 'cushman-roofs', 'village-plan', 'loop-roofs'):
    doc = load(S + f'src/{fn}.json')
    homes += doc.get('homes', [])
for h in homes:
    x, z, a = h['x'], h['z'], h['yaw']
    c, q_ = math.cos(a), math.sin(a)
    why = 'surveyed house with its own model'
    if addr(x, z) in gaddr:
        greason[gaddr[addr(x, z)]] = why
    for part in h.get('parts', []):
        l, t, r_, bb = part[:4]
        home_rects.append((s.Polygon([(x + c * u - q_ * v, z + q_ * u + c * v) for u, v in
                                      ((l, t), (r_, t), (r_, bb), (l, bb))]), why))
    if h.get('structure'):
        for i, it in enumerate(items):
            if it['fid'] == h['structure']:
                mark(i, why)
for i, it in enumerate(items):
    if it['fid'] in (3530, 3531, 3515, 3528, 4571, 4572, 4591, 4623, 5182, 5425, 1094):
        mark(i, 'structure named in a hand-made scene')
# Roof registries the game loads for hand-made places.
for n in ('Roofscape Hadley CivicRoof BranchRoof JonesRoof ShopRoof CollegeRow WhitneyRoof JunctionHomes '
          'CourtRoof EastRoof GroveRoof').split():
    with open(S + f'Unity/Assets/Resources/{n}.bytes', 'rb') as fh:
        raw = fh.read()
    count = struct.unpack_from('<i', raw)[0]
    for x, z in np.frombuffer(raw, '<f4', 2 * count, 4).reshape(-1, 2).tolist():
        why = 'surveyed house with its own model' if n == 'Roofscape' else f'own roof model ({n})'
        g = gaddr.get(addr(x, z))
        if g is not None:
            greason[g] = greason[g] if greason[g] and n == 'Roofscape' else why
        points.append((x, z, 3., why))
for x, z in ((-1081.8, 37.4), (-1066.9, 113.), (-893.8, 184.2), (-1159.7, -137.6)):
    g = gaddr.get(addr(x, z))
    if g is not None:
        greason[g] = 'campus model (College scene)'
    points.append((x, z, 14., 'campus model (College scene)'))
points.append((-1159.7, -137.6, 45., 'campus model (College scene)'))
# Doors of shops and libraries that have a surveyed entrance in Downtown.cs.
with open(S + 'Unity/Assets/Amherst/Downtown.cs') as fh:
    text = fh.read()
libs = text[text.index('Front[] libraries'):text.index('Front[] grounds')]
for m in re.finditer(r'new Front\((?:"[^"]*"|\w+),"[^"]*","[^"]*",\s*(-?[\d.]+)f?,\s*(-?[\d.]+)f?,\s*(-?[\d.]+)f?,\s*(-?[\d.]+)f?', libs):
    points.append((float(m[3]), float(m[4]), 9., 'hand-made storefront or library entrance'))
# Hampshire Mall district: wings and outparcels drawn by hadley.mjs.
had = load(S + 'src/hadley.json')
hx, hz, ha = had['frame']
hw = lambda u, v: (hx + u * math.cos(ha) - v * math.sin(ha), hz + u * math.sin(ha) + v * math.cos(ha))
for w in had['wings'].values():
    home_rects.append((s.Polygon([hw(u, v) for u, v in w['p']]), 'Hampshire Mall hand-made district'))
for u, v, reach in ((-5.64, -105, 10), (-10.4, -122, 14), (-21.7, -101, 12), (49.7, -162, 14), (107, -157, 16),
                    (-100, -129, 10), (177.1, -164.6, 6)):
    points.append((*hw(u, v), reach, 'Hampshire Mall hand-made district'))
# Valley lots: surveyed drives and doorsteps.
for v in load(S + 'src/valley-lots.json').values():
    if len(v.get('ring') or []) > 2:
        home_rects.append((s.Polygon(v['ring']).buffer(0), 'surveyed yard and entrance (valley lots)'))

# Fitted entrances that chestnut-homes.mjs adds to stock houses on named streets.
segs, seg_name, seg_all, seg_named = [], [], [], []
for r in routes['roads']:
    p = np.array(r[2], float).reshape(-1, 2)
    for k in range(len(p) - 1):
        segs.append(s.LineString(p[k:k + 2]))
        seg_name.append(r[0])
road_tree = s.STRtree(segs)
named_idx = [k for k, n in enumerate(seg_name) if n]
named_tree = s.STRtree([segs[k] for k in named_idx])
NORTH = ('Pine Street', 'Sand Hill Road', 'State Street', 'Puffer Circle')
for g, b in enumerate(gm):
    x, z = b[0], b[1]
    south_area = -276 <= x <= 515 and 630 <= z <= 912
    north_area = -1177 <= x <= 601 and -3224 <= z <= -2190
    if greason[g] or not (south_area or north_area) or not stock.get((round(x, 1), round(z, 1)), set()) & set(range(24, 38)):
        continue
    k = road_tree.nearest(gpts[g])
    if segs[k].distance(gpts[g]) < 36 and (south_area and seg_name[k] == 'Chestnut Street' or north_area and seg_name[k] in NORTH):
        greason[g] = 'fitted entrance on a hand-made street (chestnut-homes)'

# Carry the reasons to the outlines.
for g, why in enumerate(greason):
    if not why:
        continue
    if g in game_of:
        mark(game_of[g], why)
    for i, a, frac, _ in ov.get(g, []):
        if frac > .3:
            mark(i, why)
for rect, why in home_rects:
    for i in tree.query(rect, 'intersects'):
        a = geoms[i].intersection(rect).area
        if a > .3 * areas[i] or a > .6 * rect.area:
            mark(int(i), why)
for x, z, reach, why in points:
    p = s.Point(x, z)
    hit = tree.query(p, 'within')
    if len(hit) == 0:
        hit = tree.query_nearest(p, max_distance=reach, all_matches=False)
    if reach >= 40:
        hit = tree.query(p.buffer(reach), 'contains')
    for i in hit:
        mark(int(i), why)
# Colliders of hand-made models (not stock shapes, not generic polygons).
stock_keys = set(stock)
generic_keys = {(round(b[0], 1), round(b[1], 1)) for g, b in enumerate(gm) if not greason[g]}
for bx in boxes:
    x, z, w, d, a = bx[:5]
    if (round(x, 1), round(z, 1)) in stock_keys or (round(x, 1), round(z, 1)) in generic_keys or w * d < 15:
        continue
    ring = bx[5] if len(bx) > 5 else None
    rect = game_poly([x, z, w, d, a, 0, '', ring])
    for i in tree.query(rect, 'intersects'):
        if geoms[i].intersection(rect).area > .3 * areas[i]:
            mark(int(i), 'covered by the collision shape of a hand-made model')
# Names on the survey and the hand-made school campuses.
for i, it in enumerate(items):
    c = reps[i]
    if it['name'] and any(n.lower() in it['name'].lower() for n in NAMED + ['REGIONAL']):
        mark(i, 'landmark with its own hand-made model')
    if CENTER(c.x, c.y) and it['kind'] == 'large':
        mark(i, 'downtown hand-made scene')
    if (math.floor(c.x / 144), math.floor(c.y / 144)) in SCHOOL_TILES | {(-8, 0)}:
        mark(i, 'school or campus hand-made scene')

# ------------------------------------------------------------------ tidy rings


def signed_area(p):
    x, y = p[:, 0], p[:, 1]
    return .5 * float(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))


def drop_close(p, d=.25):
    p = [q_ for q_ in p]
    k = 0
    while len(p) > 3 and k < len(p):
        if math.dist(p[k], p[(k + 1) % len(p)]) < d:
            del p[(k + 1) % len(p)]
        else:
            k += 1
    return np.array(p)


def valid_ring(p):
    if len(p) < 3:
        return False
    g = s.Polygon(p)
    return g.is_valid and g.area > 1


def square_up(p):
    """Snap edges within 8 degrees of the main axis and rebuild the corners."""
    e = np.roll(p, -1, 0) - p
    ln = np.hypot(e[:, 0], e[:, 1])
    ang = np.arctan2(e[:, 1], e[:, 0])
    z = np.sum(ln * ln * np.exp(4j * ang))
    axis = math.atan2(z.imag, z.real) / 4
    lines = []          # (direction angle, offset along normal, length, start, end)
    for k in range(len(p)):
        rel = (ang[k] - axis) / (math.pi / 2)
        snap = abs(rel - round(rel)) * 90 <= 8
        a = axis + round(rel) * math.pi / 2 if snap else ang[k]
        mid = p[k] + e[k] / 2
        off = -math.sin(a) * mid[0] + math.cos(a) * mid[1]
        lines.append([a, off, ln[k], p[k], p[(k + 1) % len(p)]])
    # merge consecutive edges on (nearly) the same line: bumps under 0.4 m
    k = 0
    while len(lines) > 3 and k < len(lines):
        u, v = lines[k], lines[(k + 1) % len(lines)]
        turn = math.remainder(v[0] - u[0], 2 * math.pi)
        if abs(turn) < math.radians(8) and abs(v[1] - u[1]) < .4:
            w = u[2] + v[2]
            u[1] = (u[1] * u[2] + v[1] * v[2]) / w
            u[2], u[4] = w, v[4]
            del lines[(k + 1) % len(lines)]
        else:
            k += 1
    out = []
    for k in range(len(lines)):
        u, v = lines[k - 1], lines[k]
        a, b = u[0], v[0]
        det = math.sin(b - a)
        na, nb = (-math.sin(a), math.cos(a)), (-math.sin(b), math.cos(b))
        corner = v[3]
        if abs(det) > .2:
            x = (u[1] * nb[1] - v[1] * na[1]) / det
            y = (na[0] * v[1] - nb[0] * u[1]) / det
            if math.dist((x, y), corner) < 2.:
                out.append((x, y))
                continue
        # parallel (a step) or a far intersection: keep a short connecting edge
        for n_, off in ((na, u[1]), (nb, v[1])):
            d = off - (n_[0] * corner[0] + n_[1] * corner[1])
            out.append((corner[0] + n_[0] * d, corner[1] + n_[1] * d))
    return np.array(out)


def tidy(ring, stats, ortho=True):
    """ring: Nx2 in (x, north). Returns counter-clockwise ring."""
    p0 = np.array(ring, float)
    if len(p0) > 1 and math.dist(p0[0], p0[-1]) < 1e-6:
        p0 = p0[:-1]
    if signed_area(p0) < 0:
        p0 = p0[::-1]
    p = drop_close(p0)
    if not valid_ring(p):
        p = p0
    simp = np.array(s.Polygon(p).simplify(.4 if ortho else .25).exterior.coords)[:-1] if valid_ring(p) else p
    base = simp if valid_ring(simp) else p
    best = base
    if ortho and len(base) >= 4:
        sq = drop_close(square_up(base))
        if valid_ring(sq):
            a, b = s.Polygon(sq), s.Polygon(base)
            if abs(a.area - b.area) < .08 * b.area and a.exterior.hausdorff_distance(b.exterior) < 1.2 \
                    and signed_area(sq) > 0:
                best = sq
                stats['squared'] += 1
            else:
                stats['kept unsquared'] += 1
        else:
            stats['kept unsquared'] += 1
    if signed_area(best) < 0:
        best = best[::-1]
    return best


stats = collections.Counter()
flip = np.array([1., -1.])
records = []
for i, it in enumerate(items):
    g = it['geom']
    c = g.centroid
    ox, os_ = round(c.x, 2), round(c.y, 2)
    loc = lambda a: np.array(a)[:, :2] * flip - np.array([ox, -os_])
    ring = tidy(loc(g.exterior.coords), stats)
    holes = []
    for h in g.interiors:
        if s.Polygon(h).area < 4:
            continue
        hr = tidy(loc(h.coords), collections.Counter())[::-1]
        if valid_ring(hr) and s.Polygon(ring).contains(s.Polygon(hr)):
            holes.append(hr)
    records.append(dict(id=it['id'], town=it['town'], origin=[ox, os_], ring=ring, holes=holes,
                        area=None, height=it['height'], stories=it['stories'], style=it['style'], year=it['year'],
                        use=it['use'], name=it['name'], kind=it['kind'], front=0, street=None,
                        decks=[], porches=[], stairs=[], game=[], protected=prot[i]))

# ---- decks, porches, stairs
orphans = collections.Counter()
ex_g = np.array([e[1] for e in extras])
attach = {}
ei, bi = tree.query_nearest(ex_g, max_distance=2., all_matches=False)
for e, i in zip(ei.tolist(), bi.tolist()):
    attach[e] = i
ex_tree = s.STRtree(ex_g)
for _ in range(2):   # stairs that hang off an attached deck
    for e in range(len(extras)):
        if e not in attach:
            for o in ex_tree.query(ex_g[e], 'dwithin', 1.):
                if int(o) in attach:
                    attach[e] = attach[int(o)]
                    break
for e, (kind, g) in enumerate(extras):
    if e not in attach:
        orphans[kind] += 1
        continue
    r = records[attach[e]]
    ring = tidy(np.array(g.exterior.coords) * flip - np.array([r['origin'][0], -r['origin'][1]]),
                collections.Counter(), ortho=False)
    if valid_ring(ring):
        r[kind].append(ring)

# ---- game anchors, front edge
for g, i in sorted(game_of.items()):
    records[i]['game'].append([gm[g][0], gm[g][1]])
for i, r in enumerate(records):
    ox, os_ = r['origin']
    ring = r['ring']
    r['area'] = round(signed_area(ring) - sum(abs(signed_area(h)) for h in r['holes']), 1)
    cen = s.Point(ox, os_)
    k = named_idx[int(named_tree.nearest(cen))]
    if segs[k].distance(cen) > 80:
        k = int(road_tree.nearest(cen))
    line = segs[k]
    target = line.interpolate(line.project(cen))
    nxt = np.roll(ring, -1, 0)
    mids = (ring + nxt) / 2
    e = nxt - ring
    ln = np.hypot(e[:, 0], e[:, 1])
    nor = np.column_stack((e[:, 1], -e[:, 0])) / np.maximum(ln, 1e-6)[:, None]
    to = np.array([target.x - ox, -(target.y - os_)]) - mids
    dist = np.hypot(to[:, 0], to[:, 1])
    dot = np.sum(nor * to, 1) / np.maximum(dist, 1e-6)
    ok = (dot > .55) & (ln >= min(2.5, ln.max()))
    score = np.where(ok, dist - .35 * np.minimum(ln, 14), np.inf)
    front = int(np.argmin(score)) if ok.any() else int(np.argmax(dot + .02 * np.minimum(ln, 10)))
    r['front'] = front
    m = mids[front]
    mp = s.Point(ox + m[0], os_ - m[1])
    r['street'] = round(float(min(line.distance(mp), segs[road_tree.nearest(mp)].distance(mp)
                                  if not seg_name[k] else line.distance(mp))), 1)

pack = lambda a: [[round(float(x), 2), round(float(y), 2)] for x, y in a]
for r in records:
    r['ring'] = pack(r['ring'])
    for key in ('holes', 'decks', 'porches', 'stairs'):
        r[key] = [pack(a) for a in r[key]]

# ------------------------------------------------------------------ verify and write
bad = []
for r in records:
    p = s.Polygon(r['ring'], r['holes'])
    if not (p.is_valid and p.exterior.is_simple and p.exterior.is_ccw and 0 <= r['front'] < len(r['ring'])):
        bad.append(r['id'])
assert len({r['id'] for r in records}) == len(records), 'duplicate ids'
os.makedirs(G + 'records', exist_ok=True)
with open(G + 'records/buildings.json', 'w') as fh:
    json.dump(records, fh, separators=(',', ':'), ensure_ascii=False)

# ------------------------------------------------------------------ summary
towns = ('amherst', 'hadley')


def table(title, key, limit=40):
    c = {t: collections.Counter(key(r) for r in records if r['town'] == t) for t in towns}
    tot = c['amherst'] + c['hadley']
    out = [f'\n## {title}\n', '| value | amherst | hadley | total |', '|---|---|---|---|']
    out += [f"| {k} | {c['amherst'][k]} | {c['hadley'][k]} | {v} |" for k, v in tot.most_common(limit)]
    if len(tot) > limit:
        out.append(f'| ({len(tot) - limit} more) | | | {sum(v for _, v in tot.most_common()[limit:])} |')
    return out


matched = set(game_of)
unmatched = [g for g in range(NG) if g not in matched]
lost = [g for g in unmatched if greason[g]]


def in_survey_area(g):
    return len(tree.query(gpts[g], 'dwithin', 150)) > 0


n_prot = sum(1 for r in records if r['protected'])
md = ['# Building records', '',
      f'{len(records)} records ({n_survey} from the 2009 survey, {state_added[8]} newer Amherst and '
      f'{state_added[117]} Hadley from MassGIS outlines). {n_prot} protected.',
      f'Game buildings: {NG}; matched to a record: {len(matched)}; without a record: {len(unmatched)} '
      f'({sum(1 for g in unmatched if in_survey_area(g))} of them within 150 m of some record; '
      f'{len(lost)} of the unmatched are hand-made).',
      f'Game buildings judged hand-made: {sum(1 for w in greason if w)}; generic building() polygons (not protected): {generic}.',
      '', '| field | records with it | of houses and large |', '|---|---|---|']
main = [r for r in records if r['kind'] != 'outbuilding']
for k in ('height', 'stories', 'style', 'year', 'use', 'name'):
    md.append(f'| {k} | {sum(r[k] is not None for r in records)} | {sum(r[k] is not None for r in main)}/{len(main)} |')
md += table('Kind', lambda r: r['kind'])
md += table('Style', lambda r: r['style'])
md += table('Protected reason', lambda r: r['protected'])
md += ['\n## Joins rejected or flagged\n']
for k, v in rejected.most_common():
    md.append(f'- {k}: {v}')
    md += [f'  - {e}' for e in examples[k]]
md += ['\n## Other\n',
       f'- State outlines not added: {skip_overlap} overlap the survey, {skip_old} Amherst ones are not newer than 2009.',
       f'- {len(gone)} survey buildings ({gone_big} over 70 m2) touch no MassGIS outline: demolished since 2009 '
       'or missed by the state; kept.',
       f'- Decks/porches/stairs with no building within 2 m (dropped): {dict(orphans)}.',
       f'- Rings: {dict(stats)}; invalid after tidying: {len(bad)} {bad[:10]}.',
       '- Survey BARN is treated as OUTBLDG and MOBILE as BLDG; CONSTRUCT, RUINS, tanks and pools are not records.',
       '- Protection errs on the safe side; hadley has no survey heights.',
       f"- {sum(r['street'] > 150 for r in records)} records are over 150 m from any road in routes.bin "
       f"({sum(r['origin'][1] < -8400 for r in records)} survey buildings lie north of where routes.bin ends, "
       'some probably outside Amherst): their front edge means little.']
with open(G + 'records/summary.md', 'w') as fh:
    fh.write('\n'.join(md) + '\n')

# ------------------------------------------------------------------ picture
CX, CZ, SPAN, W = -390., 1550., 1500., 1500
im = Image.new('RGB', (W, W), (236, 234, 228))
dr = ImageDraw.Draw(im)
px = lambda x, z: ((x - CX) * W / SPAN + W / 2, (z - CZ) * W / SPAN + W / 2)
view = s.box(CX - SPAN / 2, CZ - SPAN / 2, CX + SPAN / 2, CZ + SPAN / 2)
for k in road_tree.query(view):
    dr.line([px(*c) for c in segs[k].coords], fill=(170, 170, 170) if seg_name[k] else (205, 203, 198),
            width=5 if seg_name[k] else 1)
FILL = {'house': (58, 125, 190), 'large': (224, 140, 40), 'outbuilding': (130, 170, 90)}
drawn = 0
for i in tree.query(view):
    r = records[i]
    ox, os_ = r['origin']
    at = lambda ring: [px(ox + x, os_ - y) for x, y in ring]
    col_ = FILL[r['kind']]
    if r['protected']:
        col_ = (205, 45, 70) if r['kind'] != 'outbuilding' else (235, 140, 160)
    for a in r['decks'] + r['porches'] + r['stairs']:
        dr.polygon(at(a), outline=(120, 100, 80))
    dr.polygon(at(r['ring']), fill=col_, outline=(40, 40, 40))
    for a in r['holes']:
        dr.polygon(at(a), fill=(236, 234, 228))
    n = len(r['ring'])
    dr.line(at([r['ring'][r['front']], r['ring'][(r['front'] + 1) % n]]), fill=(0, 0, 0), width=4)
    drawn += 1
dr.rectangle((8, 8, 330, 112), fill=(255, 255, 255))
for k, (label, c_) in enumerate((('house', FILL['house']), ('large', FILL['large']), ('outbuilding', FILL['outbuilding']),
                                 ('protected (pink: outbuilding)', (205, 45, 70)), ('thick black edge: front', (0, 0, 0)))):
    dr.rectangle((16, 16 + k * 19, 34, 28 + k * 19), fill=c_)
    dr.text((42, 16 + k * 19), label, fill=(0, 0, 0))
os.makedirs(G + 'out/shots', exist_ok=True)
im.save(G + 'out/shots/records.png')
print('\n'.join(md[:14]))
print('protected reasons', collections.Counter(r['protected'] for r in records).most_common())
print('rejected', dict(rejected))
print('kinds', collections.Counter(r['kind'] for r in records), 'stats', dict(stats), 'bad', len(bad))
print('drawn', drawn, 'seconds', round(time.time() - T0, 1))
