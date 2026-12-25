"""Writes ../map.json: areas, points and lines that sound, in map metres (x east, y south), from the data of this repository.
Also ../tool/routes.json, the ways the proof scenes take. Runs in some seconds; nothing outside town/sound is written."""
import base64, json, math, os, sys, heapq
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HERE + '/../../..')
def load(p): return json.load(open(os.path.join(ROOT, p)))
M = load('src/map.json'); RAIL = load('src/rail.json'); POND = load('src/pond-shore.json')
DT = load('town/downtown/out/downtown.json'); CA = load('town/campus/out/campus.json')
PL = {a: load(f'town/people/out/places-{a}.json')['places'] for a in ('downtown', 'umass-core')}
REC = {b['id']: b for b in load('town/geo/records/buildings.json')}
WEST, EAST, NORTH, SOUTH = -6500, 4000, -4600, 5600        # what the game's places lie in, Hadley's fields included

def pairs(p): return list(zip(p[::2], p[1::2]))
def flat(q): return [round(float(v), 1) for c in q for v in c]
def simple(q, eps):
    """Douglas-Peucker."""
    if len(q) < 3: return q
    (ax, ay), (bx, by) = q[0], q[-1]; dx, dy = bx - ax, by - ay; n = math.hypot(dx, dy)
    d = [abs(dy * (x - ax) - dx * (y - ay)) / n if n > 1e-6 else math.hypot(x - ax, y - ay) for x, y in q]
    i = int(np.argmax(d))
    return [q[0], q[-1]] if d[i] <= eps else simple(q[:i + 1], eps)[:-1] + simple(q[i:], eps)
def size(q): return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1]))) / 2
def inside(q, x, y):
    odd = False
    for (ax, ay), (bx, by) in zip(q, q[1:] + q[:1]):
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax: odd = not odd
    return odd
def near(q, box=(WEST, NORTH, EAST, SOUTH)): return any(box[0] < x < box[2] and box[1] < y < box[3] for x, y in q)

areas, points, lines = [], [], []
def area(id, src, p, layers=None, space=None, r=0, edge=10):
    a = {'id': id, 'source': src, 'p': flat(p)}
    if r: a['r'] = r
    a['edge'] = edge
    if space: a['space'] = space
    if layers: a['layers'] = layers
    areas.append(a)
def point(id, src, sound, x, y, h=1, gain=0, **more):
    points.append({'id': id, 'source': src, 'sound': sound, 'x': round(x, 1), 'y': round(y, 1), 'h': h, 'gain': gain, **more})

# ---------- fields, woods, greens: what the air sounds like ----------
farms = sorted((pairs(p) for k, p in M['areas'] if k == 'farm'), key=size, reverse=True)
n = 0
for q in farms:
    if size(q) > 4e4 and near(q):
        s = simple(q + q[:1], 12)[:-1]
        if len(s) > 2: area(f'farm {n}', 'map', s, {'Leaves': .1, 'Bare': .05, 'Open': 1, 'Insects': 1, 'Curb': 0}, 'field', edge=40); n += 1
# Woods are on no map here. Inferred: far from every building, road, field and water, and on sloping ground, for the flat
# floor of the valley is farmed wherever nothing is built (many of its fields are on no map either). Biggest circles that fit.
CELL = 25; gx, gy = int((EAST - WEST) / CELL), int((SOUTH - NORTH) / CELL)
free = np.ones((gy, gx), bool)
def block(x, y, r):
    i0, i1 = int((y - r - NORTH) / CELL), int((y + r - NORTH) / CELL) + 1; j0, j1 = int((x - r - WEST) / CELL), int((x + r - WEST) / CELL) + 1
    if i1 > 0 and j1 > 0 and i0 < gy and j0 < gx: free[max(0, i0):i1, max(0, j0):j1] = False
for b in M['buildings']: block(b[0], b[1], 25)
for name, t, p in M['roads']:
    if t < 0: continue
    q = pairs(p)
    for (ax, ay), (bx, by) in zip(q, q[1:]):
        k = max(1, int(math.hypot(bx - ax, by - ay) / 15))
        for i in range(k + 1): block(ax + (bx - ax) * i / k, ay + (by - ay) * i / k, 12)
Y, X = np.mgrid[0:gy, 0:gx]; Y = NORTH + (Y + .5) * CELL; X = WEST + (X + .5) * CELL
for k, p in M['areas']:
    q = pairs(p)
    if not near(q): continue
    a = np.array(q); lo, hi = a.min(0), a.max(0)
    i0, i1 = max(0, int((lo[1] - NORTH) / CELL)), min(gy, int((hi[1] - NORTH) / CELL) + 1); j0, j1 = max(0, int((lo[0] - WEST) / CELL)), min(gx, int((hi[0] - WEST) / CELL) + 1)
    if i1 <= i0 or j1 <= j0: continue
    x, y = X[i0:i1, j0:j1], Y[i0:i1, j0:j1]; odd = np.zeros(x.shape, bool)
    for (ax, ay), (bx, by) in zip(q, q[1:] + q[:1]):
        if ay != by: odd ^= ((ay > y) != (by > y)) & (x < (bx - ax) * (y - ay) / (by - ay) + ax)
    free[i0:i1, j0:j1] &= ~odd
EL = load('src/elevation.json'); H = np.cumsum(np.frombuffer(base64.b64decode(EL['data']), '<i2').reshape(EL['height'], EL['width']), 1) * .5
S = np.hypot(np.gradient(H, EL['step'], axis=0), np.gradient(H, EL['step'], axis=1))
C = np.pad(np.cumsum(np.cumsum(S, 0), 1), ((1, 0), (1, 0)))
def slope(x, y, r):
    i, j, k = int((y - EL['z0']) / EL['step']), int((x - EL['x0']) / EL['step']), max(2, int(r / EL['step']))
    return (C[i + k + 1, j + k + 1] - C[i - k, j + k + 1] - C[i + k + 1, j - k] + C[i - k, j - k]) / (2 * k + 1) ** 2
for i in range(gy):
    for j in range(gx):
        if free[i, j] and slope(X[i, j], Y[i, j], 120) < .045: free[i, j] = False
def distance(free):
    """Chamfer distance to the nearest cell that is not free, in cells."""
    d = np.where(free, 1e6, 0.); d[0] = d[-1] = 0; d[:, 0] = d[:, -1] = 0
    for turn in range(2):
        for i in range(1, gy):
            up = d[i - 1]; row = np.minimum(d[i], np.minimum(up + 1, np.minimum(np.r_[1e6, up[:-1]], np.r_[up[1:], 1e6]) + 1.414))
            j = np.arange(gx); row = np.minimum(np.minimum.accumulate(row - j) + j, np.minimum.accumulate((row + j)[::-1])[::-1] - j); d[i] = row
        d = d[::-1]
    return d
d = distance(free); woods = 0
while woods < 130:
    i, j = np.unravel_index(np.argmax(d), d.shape); r = d[i, j] * CELL
    if r < 80: break
    area(f'woods {woods}', 'inferred', [(X[i, j], Y[i, j])], {'Leaves': 1, 'Bare': .45, 'Pine': .35, 'Open': .05, 'Insects': .7, 'Curb': .1}, 'woods', r=round(r), edge=45)
    d[(X - X[i, j]) ** 2 + (Y - Y[i, j]) ** 2 < (r * 1.05) ** 2] = 0; woods += 1
area('town common', 'map', [(-385, 1745)], {'Leaves': .9, 'Bare': .3, 'Open': .3, 'Birds': 1, 'Insects': .4}, 'court', r=70, edge=40)
# ---------- walls ----------
for id, x, y, x2, y2 in (('cross alley', -453, 1517.6, -421, 1517.6), ('town lane', -453, 1525, -453, 1560), ('tavern slot', -370.8, 1518, -370.8, 1534), ('lane to main street', -306, 1547, -302.5, 1569),
                         ('hotel alley', -448, 1711, -414, 1711), ('narrow passage', -430, 1682.8, -414, 1682.8)):
    dx, dy = x2 - x, y2 - y; k = math.hypot(dx, dy); nx, ny = -dy / k * 2.6, dx / k * 2.6
    area(id, 'model', [(x + nx, y + ny), (x2 + nx, y2 + ny), (x2 - nx, y2 - ny), (x - nx, y - ny)], {'Leaves': .1, 'Bare': 0, 'Open': .3, 'People': .05, 'Birds': .3, 'Curb': .3, 'Road': .6}, 'alley', edge=3)
area('garage deck', 'model', [(-327, 1472), (-312, 1472), (-312, 1501), (-327, 1501)], None, 'deck', edge=4)
g = REC['toa-10776']; area('campus garage', 'records', [(g['origin'][0] + x, g['origin'][1] + y) for x, y in g['ring']], {'Leaves': .1, 'Open': .3, 'People': .3, 'Birds': .3}, 'deck', edge=4)

# ---------- roads and railway ----------
join = {}
for name, t, p in M['roads']:
    q = pairs(p)
    if t in (3, 4) and near(q): join.setdefault((name, t), []).append(q)
for (name, t), parts in sorted(join.items()):
    # pieces that touch become one line
    parts = [list(q) for q in parts]; go = True
    while go:
        go = False
        for i in range(len(parts)):
            for j in range(i + 1, len(parts)):
                for a in (parts[i], parts[i][::-1]):
                    for b in (parts[j], parts[j][::-1]):
                        if not go and math.dist(a[-1], b[0]) < .5: parts[i] = a + b[1:]; del parts[j]; go = True; break
                    if go: break
                if go: break
            if go: break
    for q in parts: lines.append({'id': name, 'source': 'map', 'kind': 'road', 'weight': 1.8 if t == 4 else 1, 'p': flat(simple(q, 6))})
track = [c for c in pairs(RAIL['track'])]
cut = np.r_[0, np.cumsum([math.dist(a, b) for a, b in zip(track, track[1:])])]
def along(x, y):
    i = int(np.argmin([math.hypot(a - x, b - y) for a, b in track])); return round(float(cut[i]), 0)
lines.append({'id': 'railway', 'source': 'survey', 'kind': 'rail', 'p': flat(simple(track, 2)), 'crossings': sorted(along(c['x'], c['z']) for c in RAIL['crossings'])})

# ---------- water ----------
for k, (kind, p) in enumerate(M['areas']):
    if kind != 'lake': continue
    q = pairs(p); c = np.mean(q, 0)
    if size(q) > 900 and near(q, (-4000, -4300, 3600, 4600)): lines.append({'id': f'water {round(c[0])} {round(c[1])}', 'source': 'map', 'kind': 'shore', 'gain': round(min(0, 4 * math.log10(size(q) / 2e4)), 1), 'p': flat(simple(q + q[:1], 2.5))})
lines.append({'id': 'pond channel', 'source': 'survey', 'kind': 'stream', 'gain': 0, 'p': flat(map(tuple, POND['channel']['points']))})
# The brook's course is on no map here, only its trailhead: a guess of a hundred metres beside it.
lines.append({'id': 'brook at the trailhead', 'source': 'invented', 'kind': 'stream', 'gain': -1, 'p': [2300, 1548, 2338, 1540, 2372, 1546, 2415, 1532, 2450, 1536]})
point('falls below the pond', 'game', 'water/falls', -355, -2857, 1)

# ---------- bells ----------
def tower(id, src, sound, rec, h, late, gain=0, **more): o = REC[rec]['origin']; point(id, src, sound, o[0], o[1], h, gain, event='hour', late=late, **more)
points.append({'id': 'college chapel', 'source': 'real: automatic bell, strikes the hour by day', 'sound': 'bell/college', 'x': -350, 'y': 2064, 'h': 24, 'gain': 0, 'event': 'hour', 'late': 0, 'hours': [7, 22]})
tower('campus old chapel', 'inferred: a real carillon, hourly strike not confirmed', 'bell/chapel', 'toa-10709', 30, 6, 0, hours=[8, 21])
tower('church by the common', 'invented: that it strikes', 'bell/grace', 'toa-9413', 28, 11, -2, hours=[9, 18], every=3)
tower('church on Main Street', 'invented: that it strikes', 'bell/main_street', 'toa-9464', 26, 4, -2, hours=[9, 18], every=3)

# ---------- machines behind the buildings, from the placed models ----------
# A few of the placed machines stand deep inside an outline of the building records. Which of the two is right cannot be seen
# from here; a hum out of the middle of a house would be wrong, so those stay silent and are listed below.
rings = [(b['origin'], [(b['origin'][0] + x, b['origin'][1] + y) for x, y in b['ring']]) for b in REC.values()]
def edge(q, x, y):
    best = 1e9
    for (ax, ay), (bx, by) in zip(q, q[1:] + q[:1]):
        dx, dy = bx - ax, by - ay; t = min(1, max(0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy + 1e-9))); best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best
def buried(x, y): return any(abs(o[0] - x) < 120 and abs(o[1] - y) < 120 and inside(q, x, y) and edge(q, x, y) > 1.5 for o, q in rings)
taken, silent = [], []
def machine(sound, kinds, src, items, apart, gain=0, h=1.2):
    for p in items:
        if p[0] in kinds and all(math.hypot(p[1] - x, p[2] - y) > apart for x, y in taken):
            taken.append((p[1], p[2]))
            if buried(p[1], p[2]): silent.append(f'{p[0]} {round(p[1])} {round(p[2])}'); continue
            point(f"{p[0]} {round(p[1])} {round(p[2])}", src, sound, p[1], p[2], h, gain)
machine('machine/kitchen', ('exhaust_duct',), 'model', DT['placements'], 9, 0, 3.5)
for x, y, b in ((-441.8, 1520.4, 'cross alley'), (-427, 1709, 'hotel alley'), (-371.8, 1531.5, 'tavern slot'), (-302.6, 1557, 'lane to main street')): taken.append((x, y)); point('kitchen fan, ' + b, 'inferred from a kitchen door', 'machine/kitchen', x, y, 3.4, -1, hours=[7, 23.5])
machine('machine/condenser', ('condensers',), 'model', DT['placements'], 14); machine('machine/condenser', ('hvac_pad',), 'model', DT['placements'], 18, -2)
machine('machine/condenser', ('condensers', 'hvac_pad'), 'model', CA['placements'], 25, 2)
machine('machine/transformer', ('transformer_pad',), 'model', DT['placements'], 10, 0, .8); machine('machine/transformer', ('transformer_pad',), 'model', CA['placements'], 20, 0, .8)

print(len(silent), 'machines inside an outline left out:', ', '.join(silent))
# ---------- doors with a bell, geese that rest ----------
seen = []
for t, x, y, *_ in PL['downtown']:
    if t == 'shop' and all(math.hypot(x - a, y - b) > 6 for a, b in seen) and len(seen) < 60: seen.append((x, y)); point(f'shop door {round(x)} {round(y)}', 'invented: that it has a bell', 'door/shop_bell', x, y, 2.2, 0, event='door')
cafes = [(x, y) for t, x, y, *_ in PL['downtown'] + PL['umass-core'] if t == 'cafe']
for x, y in cafes: point(f'cafe door {round(x)} {round(y)}', 'invented: that it has a bell', 'door/shop_bell', x, y, 2.2, -2, event='door')
flocks = []
for p in CA['placements']:
    if p[0] == 'goose' and all(math.hypot(p[1] - x, p[2] - y) > 25 for x, y in flocks): flocks.append((p[1], p[2])); point(f'geese {round(p[1])} {round(p[2])}', 'model', 'bird/goose', p[1], p[2], .5, -5, event='now and then', every=38, hours=[6.3, 19.5])
point('geese on the north pond', 'invented', 'bird/goose', -290, -2985, .3, -4, event='now and then', every=45, hours=[6.3, 19.5])

# ---------- someone blowing leaves; the game hears three of these at a time, 8.5 to 16.5 h ----------
for id, x, y in (('home, two streets off', 865, -1180), ('Pine Street', -160, -2420), ('campus north lawn', -930, -330), ('campus south', -760, 330), ('common', -400, 1790), ('college lawn', -225, 2150),
                 ('Main Street gardens', 60, 1662), ('east side', 620, 1450), ('north-west of the centre', -640, 1250), ('south of the college', -330, 2620)):
    point('leaf blower: ' + id, 'invented', 'machine/leaf_blower', x, y, 1.1, 0, hours=[8.5, 16.5])

out = {'about': {'units': 'metres; x grows east, y grows SOUTH; h metres above the ground', 'areas': 'p polygon, or one point and r; inside, layers replace those of the district in mix.json and space names a reverb; edge = metres over which it fades',
                 'points': 'a sound at a place; hours when; event: hour = strikes the hour (every n hours, late seconds after it), door = when the door opens, now and then = about every n seconds; without event it runs all the time', 'lines': 'road: traffic far away; rail: where the train goes, crossings in metres along it; shore, stream: water, heard from its nearest point',
                 'source': 'map, model, records, survey, game = taken from data; inferred = follows from data; invented = made up'},
       'areas': areas, 'points': points, 'lines': lines}
def dump(path, o, keys):
    with open(path, 'w') as f:
        f.write('{\n "about": ' + json.dumps(o['about']))
        for k in keys: f.write(',\n "%s": [\n  ' % k + ',\n  '.join(json.dumps(v, separators=(',', ':')) for v in o[k]) + '\n ]')
        f.write('\n}\n')
dump(HERE + '/../map.json', out, ('areas', 'points', 'lines'))
print(len(areas), 'areas (', woods, 'woods ),', len(points), 'points,', len(lines), 'lines,', os.path.getsize(HERE + '/../map.json') // 1024, 'KB')

# ---------- ways for the proof scenes ----------
node, edges = {}, {}
def key(c): return (round(c[0], 1), round(c[1], 1))
for name, t, p in M['roads']:
    if t < 0: continue
    q = pairs(p)
    for a, b in zip(q, q[1:]):
        w = math.dist(a, b) * {0: 2.5, 1: 1.25, 2: 1.05}.get(t, 1); edges.setdefault(key(a), []).append((key(b), w)); edges.setdefault(key(b), []).append((key(a), w))
def way(a, b):
    s = min(edges, key=lambda c: math.dist(c, a)); e = min(edges, key=lambda c: math.dist(c, b)); best = {s: 0}; back = {}; heap = [(0, s)]
    while heap:
        w, c = heapq.heappop(heap)
        if c == e: break
        if w > best[c]: continue
        for o, l in edges[c]:
            if w + l < best.get(o, 1e18): best[o] = w + l; back[o] = c; heapq.heappush(heap, (w + l, o))
    if e not in best: raise SystemExit(f'no way from {a} to {b}')
    q = [e]
    while q[-1] != s: q.append(back[q[-1]])
    return q[::-1]
routes = {'home_to_downtown': flat(way((662, -1016), (-405, 1500))), 'farm_fields': flat(way((-4700, 700), (-3500, 700))), 'downtown_through': flat(way((-405, 1180), (-405, 1800)))}
json.dump(routes, open(HERE + '/../tool/routes.json', 'w'), separators=(',', ':'))
for k, p in routes.items(): q = pairs(p); print(k, round(sum(math.dist(a, b) for a, b in zip(q, q[1:]))), 'm', q[0], q[-1])
