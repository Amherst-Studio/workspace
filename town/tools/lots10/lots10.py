"""Shop parking lots: lays every lot out once and writes StreamingAssets/Amherst/lots10.bin.
Run: geo/run.sh py labs/s10lots/lots10.py [--png name:x0,y0,x1,y1 ...]   (map metres, y south)
Reads only: ground.bin pages (what is drawn as asphalt), the ground cache (buildings, walks, drives),
the town parking layer and map lot areas (outlines), routes.bin + RoadRules (lanes), world.bin
(cars and props already placed), paint.bin (markings already painted)."""
import os,sys;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../geo/lib'));import places
import sys, os, json, struct, zlib, math, pickle, argparse, base64
import numpy as np
import shapely as s
from shapely.ops import unary_union
from PIL import Image, ImageDraw

W = places.TOWN+'/'
LAB = W + 'labs/s10lots/'
ASSETS = LAB + 'proj/Assets/'
STREAM = ASSETS + 'StreamingAssets/Amherst/'
OUT = LAB + 'out/layout/'
sys.path.insert(0, W + 'geo/engine')
import ground                                             # read only

BAY_W, BAY_D, AISLE = 2.75, 5.5, 7.3
RES = 0.25
# record types in lots10.bin
LINE, ISLAND, POLE, CAR, CORRAL, STOPBAR, ARROW, WHEEL, SEAL, ACCESS, TREE, SHRUB = range(12)

def rng_for(*v):
    h = 2166136261
    for x in v:
        h = ((h ^ (int(round(x * 4)) & 0xffffffff)) * 16777619) & 0xffffffff
    return np.random.default_rng(h)

# ------------------------------------------------------------------ sources
class Pages:
    def __init__(s_):
        raw = open(STREAM + 'ground.bin', 'rb').read()
        n = struct.unpack_from('<i', raw, 4)[0]
        s_.raw, s_.dir, s_.cache = raw, {}, {}
        for i in range(n):
            x, y, pos, size = struct.unpack_from('<hhii', raw, 8 + 12 * i)
            s_.dir[(x, y)] = (pos, size)
    def page(s_, c):
        if c not in s_.cache:
            d = s_.dir.get(c)
            s_.cache[c] = None if d is None else np.frombuffer(
                zlib.decompress(s_.raw[d[0]:d[0] + d[1]], -15), np.uint8).reshape(290, 290, 4)
        return s_.cache[c]
    def sample(s_, xs, ys):
        """RGBA at the grid xs x ys (map metres)."""
        out = np.zeros((len(ys), len(xs), 4), np.uint8)
        cx, cy = np.floor(xs / 144).astype(int), np.floor(ys / 144).astype(int)
        for j in np.unique(cy):
            row = np.nonzero(cy == j)[0]
            v = np.clip((np.floor((ys[row] - j * 144) * 2) + 1).astype(int), 0, 289)
            for i in np.unique(cx):
                col = np.nonzero(cx == i)[0]
                p = s_.page((i, j))
                if p is None:
                    continue
                u = np.clip((np.floor((xs[col] - i * 144) * 2) + 1).astype(int), 0, 289)
                out[np.ix_(row, col)] = p[np.ix_(v, u)]
        return out

def routes():
    m = json.load(open(STREAM + 'routes.bin'))
    rules = json.load(open(ASSETS + 'Resources/RoadRules.json'))['profile']
    roads = []
    for i, r in enumerate(m['roads']):
        p = r[2]
        if isinstance(p, str):
            b = base64.b64decode(p)
            p = np.frombuffer(b, '<f4').reshape(-1, 2).astype(float)
        else:
            p = np.array(p, float).reshape(-1, 2)
        w = rules[i][3] if i < len(rules) and isinstance(rules[i][3], list) else None
        half = [v / 2 for v in w] if w else [ground.HALF[r[1]]] * len(p)
        roads.append((r[0] or '', r[1], p, half))
    return roads, rules

def paint_triangles():
    rules = json.load(open(ASSETS + 'Resources/RoadRules.json'))
    index = {(a[0], a[1]): (a[2], a[3]) for a in rules['index']}
    f = open(STREAM + 'paint.bin', 'rb')
    cache = {}
    def cell(c):
        if c not in cache:
            tris = []
            if c in index:
                f.seek(index[c][0])
                raw = f.read(index[c][1])
                for k in range(0, len(raw), 13):
                    v = np.array(struct.unpack_from('<6H', raw, k + 1), float).reshape(3, 2) * .0025 - 4
                    tris.append(v + (c[0] * 144, c[1] * 144))
            cache[c] = tris
        return cache[c]
    return cell

def world_items():
    idx = json.load(open(STREAM + 'index.bin'))
    raw = open(STREAM + 'world.bin', 'rb')
    cache = {}
    def cell(c):
        if c not in cache:
            v = idx.get(f'{c[0]},{c[1]}')
            items = []
            if v:
                raw.seek(v[0])
                d = zlib.decompress(raw.read(v[1]))
                n = struct.unpack('<i', d[:4])[0]
                items = json.loads(d[4:4 + n])[0]
            cache[c] = items
        return cache[c]
    return cell

def cells_of(x0, y0, x1, y1):
    for i in range(math.floor(x0 / 144), math.floor(x1 / 144) + 1):
        for j in range(math.floor(y0 / 144), math.floor(y1 / 144) + 1):
            yield (i, j)

# ------------------------------------------------------------------ raster
class Raster:
    def __init__(s_, x0, y0, x1, y1):
        s_.x0, s_.y0 = x0, y0
        s_.w, s_.h = int((x1 - x0) / RES) + 1, int((y1 - y0) / RES) + 1
        s_.xs = x0 + (np.arange(s_.w) + .5) * RES
        s_.ys = y0 + (np.arange(s_.h) + .5) * RES
    def fill(s_, geoms):
        im = Image.new('1', (s_.w, s_.h), 0)
        d = ImageDraw.Draw(im)
        def px(c):
            return [((x - s_.x0) / RES, (y - s_.y0) / RES) for x, y in c]
        for g in geoms:
            for p in ground.polygons(g):
                if not len(p.interiors):
                    d.polygon(px(p.exterior.coords), fill=1)
                    continue
                # a hole only opens its own polygon, never what another has filled
                one = Image.new('1', (s_.w, s_.h), 0)
                o = ImageDraw.Draw(one)
                o.polygon(px(p.exterior.coords), fill=1)
                for h in p.interiors:
                    o.polygon(px(h.coords), fill=0)
                im.paste(1, mask=one)
        return np.array(im, bool)
    def test(s_, mask, pts):
        u = ((pts[:, 0] - s_.x0) / RES).astype(int)
        v = ((pts[:, 1] - s_.y0) / RES).astype(int)
        ok = (u >= 0) & (v >= 0) & (u < s_.w) & (v < s_.h)
        out = np.zeros(len(pts), bool)
        out[ok] = mask[v[ok], u[ok]]
        return out

class Frame:
    """lot frame: u along the rows, v away from the shop front"""
    def __init__(s_, angle, origin):
        s_.a = angle
        s_.u = np.array((math.cos(angle), math.sin(angle)))
        s_.v = np.array((-s_.u[1], s_.u[0]))
        s_.o = origin
    def to(s_, p):
        d = np.atleast_2d(p) - s_.o
        return np.column_stack((d @ s_.u, d @ s_.v))
    def back(s_, u, v):
        return s_.o + s_.u * u + s_.v * v

def rect_points(f, u0, u1, v0, v1, step=.3):
    us = np.linspace(u0, u1, max(2, int((u1 - u0) / step) + 1))
    vs = np.linspace(v0, v1, max(2, int((v1 - v0) / step) + 1))
    uu, vv = np.meshgrid(us, vs)
    return f.o + uu.reshape(-1, 1) * f.u + vv.reshape(-1, 1) * f.v

# ------------------------------------------------------------------ layout
def layout(lot, ctx, items, stats):
    x0, y0, x1, y1 = lot.bounds
    R = Raster(x0 - 8, y0 - 8, x1 + 8, y1 + 8)
    box = s.box(x0 - 10, y0 - 10, x1 + 10, y1 + 10)
    near = lambda k: [ctx[k][1][i] for i in ctx[k][0].query(box)]
    rgba = ctx['pages'].sample(R.xs, R.ys)
    paved = (rgba[..., 0] >= 128) & (rgba[..., 1] < 128) & (rgba[..., 3] >= 128)

    blds = near('bld')
    large = [b for b in blds if b.area > 450]
    small = [b for b in blds if b.area <= 450]
    building = R.fill([b.buffer(.6) for b in blds])
    firelane = R.fill([b.buffer(7.4) for b in large] + [b.buffer(2.2) for b in small])
    lanes, mouths = [], []
    for name, kind, p, half in ctx['roads_near'](box):
        for a in range(len(p) - 1):
            seg = s.LineString([p[a], p[a + 1]])
            lanes.append(seg.buffer(max(half[a], half[a + 1]) + .9, quad_segs=3))
            cross = seg.intersection(lot.exterior)
            for c in s.get_parts(cross):
                if c.geom_type == 'Point':
                    q = p[a + 1] - p[a]
                    mouths.append((np.array(c.coords[0]), q / max(1e-6, np.hypot(*q)), half[a], kind))
    road = R.fill(lanes + [s.Point(*m[0]).buffer(7.5) for m in mouths])
    other = []
    for c in cells_of(x0 - 8, y0 - 8, x1 + 8, y1 + 8):
        for t in ctx['paint'](c):
            g = s.Polygon(t)
            other.append((g if g.area > .01 else s.LineString(t)).buffer(1.1, quad_segs=2))
        for e in ctx['world'](c):
            i, ex, ez = e[0], e[1], e[3]
            if 6 <= i < 24:
                continue
            if 44 <= i < 50:
                a = e[4]
                d, r = np.array((math.sin(a), -math.cos(a))), np.array((math.cos(a), math.sin(a)))
                o = np.array((ex, ez))
                other.append(s.Polygon([o + d * 2.9 + r * 1.35, o + d * 2.9 - r * 1.35, o - d * 2.9 - r * 1.35, o - d * 2.9 + r * 1.35]))
            else:
                other.append(s.Point(ex, ez).buffer(1.3, quad_segs=2))
    taken = R.fill(other + near('walk') + [d.buffer(.4) for d in near('drive')] + ctx['keep_out'])

    lotmask = R.fill([lot.buffer(-1.0)])
    free = lotmask & paved & ~firelane & ~road & ~taken            # where things may stand
    drivable = paved & ~building & ~road                            # where an aisle may run
    if free.sum() * RES * RES < 250:
        return

    # orientation: the long side of the biggest building beside the lot, else of the lot
    beside = [b for b in large if b.distance(lot) < 35]
    head = max(beside, key=lambda b: b.area) if beside else None
    shape = head if head is not None else lot
    mr = np.array(shape.minimum_rotated_rectangle.exterior.coords)[:4]
    e1, e2 = mr[1] - mr[0], mr[2] - mr[1]
    e = e1 if np.hypot(*e1) >= np.hypot(*e2) else e2
    angle = math.atan2(e[1], e[0])
    centre = np.array(lot.centroid.coords[0])
    f = Frame(angle, centre)
    if head is not None:                                            # v grows away from the shops
        hc = np.array(head.centroid.coords[0])
        if (centre - hc) @ f.v < 0:
            f = Frame(angle + math.pi, centre)
    rows_y, cols_x = np.nonzero(free)
    pts = np.column_stack((R.xs[cols_x[::7]], R.ys[rows_y[::7]]))
    q = f.to(pts)
    umin, umax, vmin, vmax = q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max()
    shop = ctx['is_shop'](lot, head)

    def bay_ok(ui, v0, facing):
        u0 = ui * BAY_W
        inner = rect_points(f, u0 + .12, u0 + BAY_W - .12, v0 + .1, v0 + BAY_D - .1)
        if not R.test(free, inner).all():
            return False
        a0 = v0 + BAY_D if facing > 0 else v0 - 6.0
        way = rect_points(f, u0 + .1, u0 + BAY_W - .1, a0 + .2, a0 + 6.0, .5)
        return R.test(drivable, way).mean() > .93

    # rows: a module is [row facing +v's aisle behind][row][aisle]; try phases, keep the fullest
    period = 2 * BAY_D + AISLE
    def rows_at(phase, uphase):
        rows = []                       # (v0, facing: +1 aisle at higher v, -1 aisle at lower v, pair id)
        k = -1
        while True:
            base = vmin - period + phase + (k + 1) * period
            k += 1
            if base > vmax:
                break
            rows.append((base, -1, k))              # aisle below (towards the shops)
            rows.append((base + BAY_D, 1, k))       # aisle above
        cols = range(math.floor((umin - uphase) / BAY_W) - 1, math.ceil((umax - uphase) / BAY_W) + 1)
        got = {}
        for r, (v0, facing, pair) in enumerate(rows):
            for c in cols:
                if bay_ok(c + uphase / BAY_W, v0, facing):
                    got[(r, c)] = True
        return rows, got
    coarse = []
    for phase in np.arange(0, period, period / 9):
        rows, got = rows_at(phase, 0)
        coarse.append((len(got), phase))
    best = max(coarse)[1]
    uphase = 0.0
    rows, got = rows_at(best, uphase)
    if len(got) < 10:
        return

    # ---- islands: column by column through each back-to-back pair of rows
    islands, bays = [], {}
    pairs = {}
    for (r, c) in got:
        pairs.setdefault(rows[r][2], {}).setdefault(c, []).append(r)
    for pair, colmap in sorted(pairs.items()):
        cols = sorted(colmap)
        runs, run = [], [cols[0]]
        for c in cols[1:]:
            if c == run[-1] + 1:
                run.append(c)
            else:
                runs.append(run)
                run = [c]
        runs.append(run)
        for run in runs:
            if len(run) < 3:
                continue
            isl = set()
            if len(run) >= 5:
                isl |= {run[0], run[-1]}
                n = len(run) - 1
                parts = max(1, round(n / 13))
                for k in range(1, parts):
                    isl.add(run[0] + round(n * k / parts))
            for c in run:
                rs = sorted(colmap[c])
                if c in isl:
                    v0 = min(rows[r][0] for r in rs)
                    length = BAY_D * len(rs)
                    u = c * BAY_W + uphase + BAY_W / 2
                    islands.append(dict(at=f.back(u, v0 + length / 2), angle=f.a, length=length - .5, u=u, v=v0 + length / 2))
                else:
                    for r in rs:
                        bays[(r, c)] = dict(u=c * BAY_W + uphase + BAY_W / 2, v0=rows[r][0], facing=rows[r][1], col=c, row=r)
    if len(bays) < 10:
        return

    # ---- doors: points along the shop fronts that face this lot
    doors = []
    for b in beside:
        ring = np.array(b.exterior.coords)
        for a, c in zip(ring[:-1], ring[1:]):
            L = np.hypot(*(c - a))
            if L < 8:
                continue
            for t in np.arange(min(8, L / 2), L, 26):
                m = a + (c - a) * t / L
                n = np.array(((c - a)[1], -(c - a)[0])) / L
                if b.contains(s.Point(*(m + n * .5))):
                    n = -n
                if lot.distance(s.Point(*(m + n * 12))) < 3:
                    doors.append(m + n * 2)
    doors = np.array(doors) if doors else np.zeros((0, 2))
    for b in bays.values():
        b['at'] = f.back(b['u'], b['v0'] + BAY_D / 2)
        b['door'] = np.hypot(*(doors - b['at']).T).min() if len(doors) else 999.0

    # accessible bays beside doors, each with a hatched aisle in the next space
    hatched, access = set(), set()
    if len(doors) and shop:
        want = max(2, len(bays) // 45)
        picked = []
        for key, b in sorted(bays.items(), key=lambda kv: kv[1]['door']):
            if len(access) >= want or b['door'] > 45:
                break
            beside_key = (key[0], key[1] + 1)
            if beside_key not in bays or key in hatched or key in access or beside_key in access or beside_key in hatched:
                continue
            if any(np.hypot(*(b['at'] - p)) < 16 for p in picked):
                continue
            picked.append(b['at'])
            access.add(key)
            hatched.add(beside_key)
    # cart returns: take a bay near the doors, one for every forty or so
    corrals = []
    if shop and len(bays) >= 40:
        want = max(1, len(bays) // 55)
        for key, b in sorted(bays.items(), key=lambda kv: abs(kv[1]['door'] - 30)):
            if len(corrals) >= want:
                break
            if key in access or key in hatched or b['door'] > 90:
                continue
            if any(np.hypot(*(b['at'] - bays[k]['at'])) < 34 for k in corrals):
                continue
            corrals.append(key)

    def add(kind, p, angle=0.0, a=0.0, b=0.0, v=0):
        items.append((kind, float(p[0]), float(p[1]), float(angle), float(a), float(b), int(v) & 255))

    # ---- painted lines: one divider per bay edge, shared by neighbours
    edges = {}
    for (r, c), b in bays.items():
        edges[(r, c)] = b
        edges.setdefault((r, c + 1), b)
    for (r, edge), b in edges.items():
        u = b['u'] - BAY_W / 2 if (r, edge) in bays else b['u'] + BAY_W / 2
        add(LINE, f.back(u, b['v0'] + BAY_D / 2), f.a + math.pi / 2, BAY_D - .1, .1, rng_for(*f.back(u, b['v0'])).integers(0, 4))
    # the spine between back-to-back rows
    for (r, c), b in bays.items():
        if b['facing'] > 0 or (r + 1, c) in bays:
            add(LINE, f.back(b['u'], b['v0'] + BAY_D if b['facing'] < 0 else b['v0']), f.a, BAY_W + .1, .1,
                rng_for(*b['at']).integers(0, 4))

    for key in hatched:
        b = bays[key]
        u0 = b['u'] - BAY_W / 2
        for k in range(6):                           # diagonal strokes
            v = b['v0'] + .25 + k * .95
            a0, a1 = f.back(u0 + .15, v), f.back(u0 + BAY_W - .15, min(v + 1.7, b['v0'] + BAY_D - .15))
            d = a1 - a0
            add(LINE, (a0 + a1) / 2, math.atan2(d[1], d[0]), np.hypot(*d), .1, 1)
    for key in access:
        b = bays[key]
        head_v = b['v0'] + (1.3 if b['facing'] > 0 else BAY_D - 1.3)
        add(ACCESS, f.back(b['u'], head_v), f.a, 1.1, 1.1)

    # stalls
    density_far = .34 if not shop else .07
    for key, b in sorted(bays.items()):
        g = rng_for(*b['at'])
        d = b['door']
        if key in corrals:
            add(CORRAL, b['at'], f.a, BAY_D - .6, 1.9, int(g.integers(1, 5)))
            stats['corrals'] += 1
            continue
        if key in hatched:
            continue
        stats['bays'] += 1
        # wheel stops where the bay's head is the edge of the lot
        head_v = b['v0'] + (0 if b['facing'] > 0 else BAY_D)
        beyond = f.back(b['u'], head_v - b['facing'] * .9)
        if not R.test(paved & lotmask, beyond[None])[0]:
            add(WHEEL, f.back(b['u'], head_v + b['facing'] * .55), f.a, 1.8, .16)
            stats['wheelstops'] += 1
        p = density_far + .72 * math.exp(-max(0, d - 10) / 42) if shop else density_far
        if key in access:
            p = .35
        if g.random() < min(.82, p):
            nose_in = g.random() < .84
            # heading: the way the car points, in map radians of (x, y south)
            head_dir = -f.v * b['facing'] if nose_in else f.v * b['facing']
            at = b['at'] + f.u * g.uniform(-.14, .14) + f.v * g.uniform(-.2, .2)
            add(CAR, at, math.atan2(head_dir[1], head_dir[0]) + g.uniform(-.028, .028),
                int(g.integers(0, 6)), int(g.integers(0, 12)), int(g.integers(0, 256)))
            stats['cars'] += 1
        elif g.random() < .3:
            add(SEAL, b['at'] + f.v * g.uniform(-1, 1), g.uniform(0, math.pi), 0, 0, 200 + int(g.integers(0, 3)))   # oil drip

    # islands, trees, shrubs, light poles
    poles = []
    order = sorted(islands, key=lambda i: (round(i['v'] / 8), i['u']))
    for isl in order:
        g = rng_for(*isl['at'])
        lamp = all(np.hypot(*(isl['at'] - p)) > 27 for p in poles) and isl['length'] > 4
        add(ISLAND, isl['at'], isl['angle'], isl['length'], 2.25, 0 if g.random() < .65 else 1)      # mulch or grass
        stats['islands'] += 1
        long = isl['length'] > 7
        along = f.v
        if lamp:
            poles.append(isl['at'])
            at = isl['at'] - along * (isl['length'] * .5 - 1.0)
            add(POLE, at, f.a, 0, 0)
            stats['poles'] += 1
            if long:                                    # a short island holds only its pole and a shrub
                add(TREE, isl['at'] + along * (isl['length'] * .5 - 1.9), g.uniform(0, 6.28), g.uniform(3.8, 5.4), 0,
                    int(g.integers(0, 256)))
        else:
            add(TREE, isl['at'] + along * g.uniform(-.5, .5), g.uniform(0, 6.28), g.uniform(4.2, 6.0), 0, int(g.integers(0, 256)))
        for k in range(3 if long else 1):
            off = (k - 1) * 1.5 + g.uniform(-.3, .3) if long else -.2
            add(SHRUB, isl['at'] + along * off + f.u * g.uniform(-.35, .35), g.uniform(0, 6.28),
                g.uniform(.34, .55), 0, int(g.integers(0, 256)))

    # crack sealing over the whole paved lot
    cracks = rng_for(*centre)
    ys, xs = np.nonzero(lotmask & paved & ~building)
    for k in cracks.choice(len(ys), min(len(ys), int(len(ys) * RES * RES / 190)), replace=False):
        add(SEAL, (R.xs[xs[k]], R.ys[ys[k]]), f.a + (0 if cracks.random() < .6 else math.pi / 2) + cracks.uniform(-.2, .2),
            cracks.uniform(2.5, 9), .035, int(cracks.integers(0, 200)))

    # stop bar and arrow where a lane leaves the lot
    for at, d, half, kind in mouths:
        inward = d if lot.contains(s.Point(*(at + d * 4))) else -d
        right = np.array((inward[1], -inward[0]))          # driving out (-inward), this is the driver's right
        bar = at + inward * 3.0 + right * (min(half, 3.0) * .5)
        arrow = at + inward * 8.0 + right * (min(half, 3.0) * .5)
        if R.test(paved & ~building, np.array([bar, arrow])).all():
            a = math.atan2(-inward[1], -inward[0])
            add(STOPBAR, bar, a + math.pi / 2, min(half, 3.0) - .3, .35)
            add(ARROW, arrow, a, 2.4, .7)
            stats['exits'] += 1
    stats['lots'] += 1
    stats['list'].append(dict(x=round(float(centre[0])), y=round(float(centre[1])), bays=len(bays), shop=shop))

# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--png', action='append', default=[])
    args = ap.parse_args()
    cache = pickle.load(open(ground.CACHE, 'rb'))['layers']
    f = ground._survey_transform()
    park, pt = ground._survey('TOA09_PARKING', f)
    drive, dt = ground._survey('TOA09_DRIVEWAY', f)
    gm = json.load(open(ground.R + '.source-versions/linden-brook-02/src/map.json'))
    feats = json.load(open(f'{ground.PUBLIC}/parcels-amherst.geojson'))['features']
    am = s.from_geojson([json.dumps(x['geometry']) for x in feats if x['geometry']], on_invalid='ignore')
    am = s.STRtree(s.make_valid(s.transform(am, ground._to_map_ll)))
    hadley = ground.polygons(np.array([s.Polygon(np.array(a[1], float).reshape(-1, 2)) for a in gm['areas']
                                       if a[0] == 'lot' and len(a[1]) >= 6], dtype=object))
    q, _ = am.query(s.point_on_surface(hadley), predicate='intersects')
    hadley = np.delete(hadley, np.unique(q))
    lots = ground.polygons(np.concatenate((ground.polygons(park[pt == 'PRKNG-PAV']), hadley)))
    merged = ground.polygons(unary_union([p.buffer(1.2, join_style=2) for p in lots]).buffer(-1.2, join_style=2))
    merged = [p for p in merged if p.area >= 600]
    print(f'{len(lots)} outlines, {len(merged)} merged lots of 600 m2 and more')

    roads, _ = routes()
    segs = [s.LineString(r[2]) if len(r[2]) > 1 else s.Point(r[2][0]) for r in roads]
    road_tree = s.STRtree(segs)
    route9 = s.STRtree([segs[i] for i, r in enumerate(roads) if r[0] in ('Russell Street', 'Northampton Road', 'College Street', 'Belchertown Road')])
    records = json.load(open(W + 'geo/records/buildings.json'))
    words = ('store', 'shop', 'supermarket', 'retail', 'eating', 'bank', 'discount', 'service station', 'mall', 'mixed')
    shops = [s.Polygon(np.array(b['ring'], float) * (1, -1) + b['origin']) for b in records
             if any(k in (b.get('use') or '').lower() for k in words) and len(b['ring']) > 2 and b['area'] > 150]
    shop_tree = s.STRtree(shops)
    def is_shop(lot, head):
        near = shop_tree.query(lot.buffer(30))
        if len(near) and sum(shops[i].area for i in near) > 400:
            return True
        return len(route9.query(lot.buffer(90), predicate='intersects')) > 0

    def tree_of(g):
        g = [x for x in g]
        return (s.STRtree(g), g)
    ctx = dict(pages=Pages(), paint=paint_triangles(), world=world_items(), is_shop=is_shop,
               bld=tree_of(ground.polygons(cache['bld'])),
               walk=tree_of(ground.polygons(np.concatenate((cache['wc'], cache['wb'])))),
               drive=tree_of(ground.polygons(drive[dt == 'DRIVE-PAV'])),
               roads_near=lambda box: [roads[i] for i in road_tree.query(box) if len(roads[i][2]) > 1],
               keep_out=[s.box(-1512, 985, -1398, 1052),           # the covered aisle of Lot 22
                         s.box(150, -480, 185, -440)])             # 3528 east lot
    # Hadley's map outlines miss some lots (Hampshire Mall's front is one): take the paving between a big
    # shop and Route 9 as its lot too.
    road9 = unary_union([segs[i] for i, r in enumerate(roads) if r[0] == 'Russell Street'])
    have = unary_union([p.buffer(2.0) for p in merged])
    front = []
    for b in records:
        if b['town'] != 'hadley' or b['area'] < 1500 or not any(k in (b.get('use') or '').lower() for k in words):
            continue
        g = s.Polygon(np.array(b['ring'], float) * (1, -1) + b['origin'])
        away = g.centroid.distance(road9)
        if away < 320:
            front.append(g.buffer(170, quad_segs=4).intersection(road9.buffer(away, quad_segs=8)))
    if front:
        extra = [p for p in ground.polygons(unary_union(front).difference(have)) if p.area >= 900]
        print(f'{len(extra)} shop fronts without an outline, {sum(p.area for p in extra):.0f} m2')
        merged = merged + extra
    items = []
    stats = dict(lots=0, bays=0, cars=0, islands=0, poles=0, corrals=0, wheelstops=0, exits=0, list=[])
    for lot in merged:
        layout(lot, ctx, items, stats)

    os.makedirs(OUT, exist_ok=True)
    cells = {}
    for it in items:
        cells.setdefault((math.floor(it[1] / 144), math.floor(it[2] / 144)), []).append(it)
    with open(STREAM + 'lots10.bin', 'wb') as out:
        out.write(struct.pack('<4si', b'LOT1', len(cells)))
        for (cx, cy), lst in sorted(cells.items()):
            out.write(struct.pack('<hhi', cx, cy, len(lst)))
            for k, x, y, a, b, c, v in lst:
                out.write(struct.pack('<BBHHfff', k, v, round((x - cx * 144) * 400), round((y - cy * 144) * 400), a, b, c))
    listing = stats.pop('list')
    stats['cells'], stats['records'] = len(cells), len(items)
    stats['bytes'] = os.path.getsize(STREAM + 'lots10.bin')
    print(json.dumps(stats))
    json.dump(dict(stats=stats, lots=listing), open(OUT + 'stats.json', 'w'))
    for name, box in (a.split(':') for a in args.png):
        draw(name, [float(v) for v in box.split(',')], items, ctx, merged, roads)

def draw(name, box, items, ctx, lots, roads, scale=None):
    x0, y0, x1, y1 = box
    k = scale or min(8.0, 1900 / max(x1 - x0, y1 - y0))
    xs = x0 + (np.arange(int((x1 - x0) * k)) + .5) / k
    ys = y0 + (np.arange(int((y1 - y0) * k)) + .5) / k
    g = ctx['pages'].sample(xs, ys)
    base = np.full((len(ys), len(xs), 3), (96, 120, 80), np.uint8)
    base[(g[..., 0] >= 128) & (g[..., 3] >= 128)] = (70, 70, 74)
    base[(g[..., 1] >= 128) & (g[..., 3] >= 128)] = (170, 170, 165)
    im = Image.fromarray(base)
    d = ImageDraw.Draw(im)
    P = lambda p: ((p[0] - x0) * k, (p[1] - y0) * k)
    tree, b = ctx['bld']
    for i in tree.query(s.box(*box)):
        d.polygon([P(p) for p in b[i].exterior.coords], fill=(150, 90, 70))
    for l in lots:
        d.line([P(p) for p in l.exterior.coords], fill=(230, 200, 40), width=1)
    for r in roads:
        d.line([P(p) for p in r[2]], fill=(240, 120, 40), width=1)
    for c in cells_of(*box):
        for t in ctx['paint'](c):
            d.polygon([P(p) for p in t], fill=(200, 200, 90))
    def quad(x, y, a, l, w, col):
        u = np.array((math.cos(a), math.sin(a))) * l / 2
        v = np.array((-math.sin(a), math.cos(a))) * w / 2
        o = np.array((x, y))
        d.polygon([P(o + u + v), P(o + u - v), P(o - u - v), P(o - u + v)], fill=col)
    for kind, x, y, a, l, w, v in items:
        if not (x0 - 5 < x < x1 + 5 and y0 - 5 < y < y1 + 5):
            continue
        if kind == LINE:
            quad(x, y, a, l, max(w, 1.1 / k), (235, 235, 235))
        elif kind == ISLAND:
            quad(x, y, a + math.pi / 2, l, w, (120, 80, 50) if v == 0 else (90, 140, 60))
        elif kind == CAR:
            quad(x, y, a, 4.6, 1.9, [(200, 40, 40), (40, 60, 160), (220, 220, 220), (20, 20, 20), (130, 130, 140)][v % 5])
        elif kind == POLE:
            d.ellipse([P((x - .7, y - .7)), P((x + .7, y + .7))], fill=(255, 255, 0))
        elif kind == CORRAL:
            quad(x, y, a + math.pi / 2, l, w, (60, 200, 220))
        elif kind == ACCESS:
            quad(x, y, a, l, w, (40, 90, 220))
        elif kind == WHEEL:
            quad(x, y, a, l, max(w, 1.1 / k), (200, 190, 140))
        elif kind == STOPBAR:
            quad(x, y, a, l, w, (255, 255, 255))
        elif kind == ARROW:
            quad(x, y, a, l, w * .5, (255, 160, 255))
        elif kind == TREE:
            d.ellipse([P((x - 1.1, y - 1.1)), P((x + 1.1, y + 1.1))], outline=(40, 220, 60), width=2)
    im.save(OUT + name + '.png')

if __name__ == '__main__':
    main()
