"""Lake houses from records: every one different, all standing on their own slope.
house(b, g) -> draw(b, lod, m, pieces) for one_offs.finish. b: a record of out/buildings.json; g(x, y): ground beside it, z = 0 is the highest ground at its walls (x east, y north, metres).
The scan gives size, eave, ridge and which way the ridge runs; the slope decides on blocks, posts or a cellar that opens to the lake; the seed (the id) chooses the rest."""
import json, math, os, random, sys, zlib
D = os.path.dirname(os.path.abspath(__file__)); G = D + '/../geo'; sys.path[:0] = [G + '/lib', G + '/engine']
import numpy as np
from roofs import roof
from shapely.geometry import Polygon, Point, LineString, box
import shapely
WALLS = dict(camp=[('board_batten', '#6b4f38'), ('board_batten', '#7d6a52'), ('wall_shingle', '#8c8171'), ('wall_shingle', '#7a6b58'), ('clapboard', '#5c4634'), ('board_batten', '#4d5a48'), ('clapboard', '#a0522d'), ('board_batten', '#8a3b2e'), ('clapboard', '#d8cfb4')],
             cottage=[('clapboard', '#e4e1d6'), ('clapboard', '#cfd6d4'), ('clapboard', '#a9b7ba'), ('clapboard', '#d9cda6'), ('clapboard', '#b5bda3'), ('clapboard', '#c3b39a'), ('wall_shingle', '#9a917f'), ('clapboard', '#8fa3ad'), ('clapboard', '#e8dfc3'), ('board_batten', '#7f8a78'), ('clapboard', '#94423a'), ('wall_shingle', '#857a69')],
             chalet=[('board_batten', '#7a5236'), ('clapboard', '#8d6643'), ('board_batten', '#5b4433'), ('clapboard', '#6e4f39'), ('wall_shingle', '#877862')],
             modern=[('board_batten', '#5f666a'), ('clapboard', '#3f474c'), ('clapboard', '#cdcfcc'), ('board_batten', '#e7e6e0'), ('wall_shingle', '#8b8d8a')],
             home=[('clapboard', '#ecebe4'), ('clapboard', '#c9c3b2'), ('clapboard', '#b9c2c6'), ('clapboard', '#7c8a8d'), ('clapboard', '#d6c79f'), ('clapboard', '#a2a78e'), ('clapboard', '#8a4038'), ('wall_shingle', '#8d8473'), ('clapboard', '#5d6a72')])
ROOFS = ['#4a4744', '#565250', '#3f4144', '#5d5146', '#6a5a4b', '#4c544c', '#57433b', '#6b6a66']; METAL = ['#7a2d26', '#35523f', '#54595c', '#8d9294', '#4b3a30']
TRIM = dict(camp=['#4a5a45', '#e8e2d0', '#7a3329', '#3d3a33', '#d9d2bd'], cottage=['#f1efe8', '#f1efe8', '#e8e2d0', '#4d5c66'], chalet=['#3f4a3a', '#e3d9c0', '#4a3526', '#7a3329'], modern=['#2e3235', '#f0efea', '#3a3f42'], home=['#f1efe8', '#f3f2ec', '#e6e1d2'])
WIN = dict(camp=[('win_dh_2x2', .86, 1.35), ('win_casement_pair', 1.2, 1.1), ('win_dh_6x1', .9, 1.35), ('win_slider', 1.4, 1.0)], cottage=[('win_dh_1x1', .92, 1.42), ('win_dh_6x6', .92, 1.42), ('win_dh_6x1', .9, 1.4), ('win_dh_pair', 1.8, 1.4), ('win_casement_pair', 1.3, 1.2)], chalet=[('win_casement_pair', 1.3, 1.25), ('win_dh_1x1', .92, 1.42), ('win_slider', 1.5, 1.05)], modern=[('win_tall_contemp', .9, 2.), ('win_slider', 1.6, 1.1), ('win_tall_contemp', 1.05, 1.9)], home=[('win_dh_1x1', .92, 1.42), ('win_dh_6x6', .92, 1.45), ('win_dh_pair', 1.85, 1.42), ('win_dh_6x1', .9, 1.45)])
SCHEMES = json.load(open(G + '/lib/schemes.json')); far = lambda a, b: math.dist(*([int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in (a, b)))
AGAIN = {'lw-121': 'd', 'lw-190': 'c'}                                                             # another throw of the dice where the first gave faces in one plane
class House:
    tight = False                                                                                       # a road runs close by: no deck, only a landing before the door
    def __init__(s, b, g, **force):
        s.b = b; s.g = g; s.key = (b['id'] + AGAIN.get(b['id'], '')).encode(); s.R = random.Random(zlib.crc32(s.key) ^ 0x51ab); R = s.R; s.ring = [tuple(p) for p in b['ring']]; s.poly = Polygon(s.ring); s.n = len(s.ring); c = Polygon(s.ring).minimum_rotated_rectangle.exterior.coords; s.w = sorted((math.dist(c[0], c[1]), math.dist(c[1], c[2]))); s.area = b['area']
        lk = b.get('lake'); s.dl, brg = lk if lk else (999, None); s.lake = (math.sin(math.radians(brg)), math.cos(math.radians(brg))) if lk and s.dl < 75 else None
        s.low = min(g(*p) for p in s.rim()); r = b.get('roof'); ok = r and r['fit'] < .42 and r['kind'] != 'flat'; s.style = s.pick_style(r); st = s.style
        s.slot, s.wall = R.choice(WALLS[st]); s.trim = R.choice(TRIM[st]); s.door = R.choice(['#6d2f2b', '#2f4a5c', '#3d5243', '#e9e4d6', '#8a5a34', '#4b2f27', '#b8902e']); s.tin = R.random() < (.3 if st in ('camp', 'chalet') else .12); s.rslot, s.rcol = ('roof_seam', R.choice(METAL)) if s.tin else ('roof_asphalt', R.choice(ROOFS)); s.win = R.choice(WIN[st]) if s.area < 260 else ('win_dh_1x1', .92, 1.42); s.found = ('stone', '#8f8a80') if R.random() < .2 else ('block', R.choice(['#a5a198', '#8f8d86', '#b9b4a6'])); s.f0 = R.uniform(.22, .5) if st != 'modern' else .2
        e = (r['eave'] + b.get('z0', 0)) if ok else (s.f0 + R.choice([2.45, 2.5, 2.6]) + (2.5 if s.area > 150 and R.random() < .5 else 0)); lim = 2.3 if s.area < 40 else 2.38; s.eave = max(s.f0 + lim, min(e, s.f0 + 5.9)); h = s.eave - s.f0; s.floors = 2 if h > 4.35 else 1
        s.eave = max(s.eave, s.f0 + 2.42) if s.floors == 1 and s.area > 40 else s.eave
        if s.floors == 1 and h > 3.3: s.eave = s.f0 + min(h, 3.3)
        s.kind = 'hip' if b['id'] == 'lw-190' else r['kind'] if ok else 'gable'; ax = r['axis'] if ok else s.long(); a, c_ = Polygon(s.ring).minimum_rotated_rectangle.exterior.coords[:2], None; s.axis = tuple(ax); across = s.span(ax); rise = r['rise'] if ok else across / 2 * math.tan(math.radians(R.uniform(22, 36)))
        s.pitch = max(13, min(50, math.degrees(math.atan(rise / (across / 2))))) if s.kind != 'shed' else max(6, min(24, math.degrees(math.atan(rise / s.span((ax[1], -ax[0]))))));
        if st == 'chalet' and s.kind == 'gable': s.pitch = max(s.pitch, 36)
        s.over = R.uniform(.3, .55); s.drop = -s.low; s.E = [s.edge(i) for i in range(s.n)]; [setattr(s, k, v) for k, v in force.items()]; s.scheme = min(range(len(SCHEMES)), key=lambda i: far(SCHEMES[i]['trim'], s.trim) * 2 + far(SCHEMES[i]['door'], s.door)) if 'scheme' not in force else s.scheme; s.trim, s.door, s.sash = (SCHEMES[s.scheme][k] for k in ('trim', 'door', 'sash')); s.plan()
    def rim(s): return [p for a, b in zip(s.ring, s.ring[1:] + s.ring[:1]) for p in (a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2))]
    def long(s): c = list(s.poly.minimum_rotated_rectangle.exterior.coords); a, b = (c[0], c[1]) if math.dist(c[0], c[1]) > math.dist(c[1], c[2]) else (c[1], c[2]); L = math.dist(a, b); return ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    def span(s, ax): v = [-p[0] * ax[1] + p[1] * ax[0] for p in s.ring]; return max(v) - min(v)
    def pick_style(s, r):
        R = s.R; u = R.random(); lakeside = s.lake is not None; steep = r and r['kind'] == 'gable' and r['fit'] < .4 and r['rise'] / max(1, s.span(r['axis']) / 2) > .68
        if lakeside: return ('camp' if u < .62 else 'cottage') if s.area < 72 else 'chalet' if steep and u < .7 else ('cottage' if u < .5 else 'camp' if u < .62 else 'modern' if u < .8 else 'home') if s.area < 150 else ('home' if u < .45 else 'modern' if u < .75 else 'cottage')
        return ('camp' if u < .5 else 'cottage') if s.area < 60 else 'chalet' if steep and u < .3 else 'home' if u < .75 else 'cottage' if u < .95 else 'modern'
    def edge(s, i):
        a, b = s.ring[i], s.ring[(i + 1) % s.n]; L = math.dist(a, b); u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (u[1], -u[0]); return dict(i=i, a=a, b=b, L=L, u=u, n=n, yaw=math.atan2(u[1], u[0]), lake=(n[0] * s.lake[0] + n[1] * s.lake[1]) if s.lake else -1, busy=[], items=[])
    def at(s, e, t, out=0.): return e['a'][0] + e['u'][0] * t + e['n'][0] * out, e['a'][1] + e['u'][1] * t + e['n'][1] * out
    def free(s, e, t, w, z0, z1): return all(t + w / 2 + .12 <= x0 or t - w / 2 - .12 >= x1 or z1 + .05 <= y0 or z0 - .05 >= y1 for x0, x1, y0, y1 in e['busy'])
    def put(s, e, piece, t, w, h, z, sz=1., sx=1., pad=0):
        """A window or door on the wall when there is room for it."""
        if t - w / 2 < .18 or t + w / 2 > e['L'] - .18 or not s.free(e, t, w + pad, z, z + h): return False
        e['items'].append((piece, t, w, h, z, sx, sz)); e['busy'].append((t - w / 2, t + w / 2, z, z + h)); return True
    def plan(s):
        R = s.R; W = [e for e in s.E if e['L'] > 1.5]; f0 = s.f0; big = max(W, key=lambda e: e['L']); s.deck = None; s.porch = None; s.stoops = []; s.cellar = False
        # which wall looks at the lake, which has the door
        L = [e for e in W if e['lake'] > .55 and e['L'] > 2.4]; s.main = max(L, key=lambda e: e['L'] * e['lake']) if L and not s.tight else None; F = s.E[s.b['front']] if s.b.get('front') is not None and s.b['front'] < s.n else big
        if F is s.main or F['L'] < 1.6: F = max((e for e in W if e is not s.main), key=lambda e: e['L'] * (1.2 - e['lake'] if s.lake else 1))
        dn = lambda e: s.f0 - s.g(*s.at(e, e['L'] / 2, 1.3))                                             # a door high above the ground moves to the uphill side
        if dn(F) > 1.3: F = min((e for e in W if e is not s.main and e['L'] > 2), key=dn, default=F)
        s.front = F
        if s.main:
            e = s.main; down = -min(s.g(*s.at(e, t, .3)) for t in (0, e['L'] / 2, e['L'])); s.cellar = down > 1.75 and f0 + down > 2.15; depth = min(R.choice([2.4, 3., 3.6, 4.2] if down < 1.6 else [2.4, 2.8]), s.dl - 1.4); w = e['L'] if e['L'] < 5 or R.random() < .45 else R.uniform(.55, .85) * e['L']; t0 = R.choice([0, e['L'] - w, (e['L'] - w) / 2]); u = R.random()
            if s.clear(e, t0, t0 + w, depth) and depth > 1.3: (setattr(s, 'porch', (e, t0, t0 + w, min(depth, 3.0))) if u < (.38 if s.style == 'camp' else .14 if s.style == 'cottage' else 0) and s.eave - f0 > 2.3 else setattr(s, 'deck', (e, t0, t0 + w, depth)) if u < .94 else None)
        elif R.random() < .3 and s.area > 70 and not s.tight:
            e = max((e for e in W if e is not F), key=lambda e: e['L']); w = min(e['L'], R.uniform(3.2, 5)); t0 = R.uniform(0, e['L'] - w)
            if s.clear(e, t0, t0 + w, 3.): s.deck = (e, t0, t0 + w, R.choice([2.4, 3.]))
        # doors
        d = R.choice(['door_panel', 'door_half_glass', 'door_half_glass']); t = R.uniform(.25, .75) * F['L']
        for t in [t] + [F['L'] * k for k in (.5, .3, .7, .2, .8)]:
            if s.put(F, d, t, .95, 2.05, f0): s.stoops.append((F, t)); break
        gar = s.b.get('garage'); hs = 2.55 if s.floors == 2 else 0
        if s.area > 125 and not s.lake and R.random() < .6:
            for t in (1.7, F['L'] - 1.7):
                if s.put(F, 'garage_one', t, 2.6, 2.15, max(.02, s.g(*s.at(F, t, .4)) + .02)): break
        for x in (s.deck, s.porch):
            if x:
                e, a, b_, _ = x; c = (a + b_) / 2 + R.uniform(-.2, .2) * (b_ - a)
                for q in (c, (a + b_) / 2, a + 1.15, b_ - 1.15):
                    if s.put(e, 'door_patio', q, 1.8, 2.03, f0): break
        for e in W: s.windows(e)
        if s.cellar and s.main:
            e = s.main; z = min(s.g(*s.at(e, t, .3)) for t in (0, e['L'] / 2, e['L'])) + .12
            if z + 2.1 < f0 - .1:
                s.put(e, R.choice(['door_patio', 'door_half_glass']), e['L'] * .3, 1.8, 2.03, z); [s.put(e, 'win_slider', e['L'] * k, 1.4, 1.0, z + .85) for k in (.62, .85)]
    def clear(s, e, t0, t1, d): return Polygon([s.at(e, t0 + .05, .05), s.at(e, t0 + .05, d), s.at(e, t1 - .05, d), s.at(e, t1 - .05, .05)]).intersection(s.poly).area < .05
    def windows(s, e):
        R = s.R; L = e['L']; lake = e['lake'] > .5; pc, w, h = s.win; tall = s.style == 'modern'; levels = [s.f0] + ([s.f0 + 2.62] if s.floors == 2 else [])
        for k, z in enumerate(levels):
            top = s.eave - .3 if k == len(levels) - 1 else levels[k + 1] - .3; sill = .55 if tall else .92 if not lake else .75; hh = min(h, top - z - sill)
            if hh < .7: sill = .35; hh = min(h, top - z - sill)
            if hh < .6: continue
            gap = (R.uniform(.35, .8) if lake else R.uniform(1.5, 2.9) if e is s.front else R.uniform(1.9, 3.6)); ww = w
            if lake and k == 0 and L > 4 and R.random() < .35 and not tall: s.put(e, 'win_picture_flank', L * R.uniform(.25, .75), 2.6, 1.45 * hh / 1.45 if hh < 1.45 else 1.45, z + sill, min(1, hh / 1.45))
            n = max(1, int((L - .9 + gap) / (ww + gap))) if L > 1.6 else 0; n = min(n, 7); step = L / n if n else 0
            for i in range(n):
                t = (i + .5) * step; p = pc
                if not lake and R.random() < .16: continue
                if not lake and e is not s.front and R.random() < .18: s.put(e, 'win_awning_low', t, .9, .45, z + sill + hh - .5); continue
                s.put(e, p, t, ww, hh, z + sill, hh / h)
    # ---- drawing
    def draw(s, b, lod, m, pieces):
        R = random.Random(s.R.random() if 0 else zlib.crc32(s.key)); far = lod == 1; roles = dict(trim=s.trim, sash=s.sash, door=s.door); zb = s.low - .35; fz = s.f0 - .16
        info = roof(m, s.ring, s.kind, s.eave, s.pitch, s.over, s.rslot, s.rcol, s.slot, s.wall, axis=s.axis, trim=s.trim, lod=lod, max_rise=7, **(dict(back=(-s.axis[0], -s.axis[1])) if s.kind == 'shed' else {})); s.info = info; zt = info['z_at']
        q = lambda e, t0, t1, z0, z1, o=0.: [(*s.at(e, t0, o), z0), (*s.at(e, t1, o), z0), (*s.at(e, t1, o), z1), (*s.at(e, t0, o), z1)]
        for e in s.E:
            m.poly(q(e, 0, e['L'], fz, s.eave), s.slot, s.wall); lo = min(s.g(*s.at(e, t * e['L'] / 4, .1)) for t in range(5)); dn = -lo
            if s.style == 'camp' and .35 < s.f0 + dn < 1.7 and not far:                                  # on posts, dark below, boards or lattice between
                m.poly(q(e, 0, e['L'], zb, fz, -.25), 'wood', '#26211c'); k = max(1, round(e['L'] / 2.2)); [s.post(m, *s.at(e, min(max(j * e['L'] / k, .13), e['L'] - .13), -.13), zb, fz, .24, 'block', '#97948c') for j in range(k)]; m.poly([(*s.at(e, 0, 0), fz), (*s.at(e, 0, -.25), fz), (*s.at(e, e['L'], -.25), fz), (*s.at(e, e['L'], 0), fz)], 'wood', '#3a3028')
            else: m.poly(q(e, 0, e['L'], zb, fz), *s.found)
            if not far: s.board(m, e, 0, e['L'], s.f0 - .16, s.f0 + .02, .025, s.trim)
            if not far:
                for t in (0, e['L']):                                                                   # corner boards at outward corners
                    o = s.E[(e['i'] - 1) % s.n] if t == 0 else s.E[(e['i'] + 1) % s.n]; cr = o['u'][0] * e['u'][1] - o['u'][1] * e['u'][0] if t == 0 else e['u'][0] * o['u'][1] - e['u'][1] * o['u'][0]
                    if cr > .5 and e['L'] > .4 and o['L'] > .4: s.board(m, e, (0 if t == 0 else e['L'] - .11), (.11 if t == 0 else e['L']), s.f0 + .02, s.eave - .02, .022, s.trim)
            for p, t, w, h, z, sx, sz in e['items']:
                x, y = s.at(e, t)
                if far: m.poly(q(e, t - w / 2, t + w / 2, z, z + h, .012), 'glass' if 'win' in p or 'patio' in p else 'paint', '#26323a' if 'win' in p or 'patio' in p else s.door)
                else: pieces.append((p, x, y, z, e['yaw'], sx, sz))
            if zt: s.gable(m, e, zt, pieces, far, q)
        s.chimney(m, zt, pieces, far)
        if s.deck: s.do_deck(m, *s.deck, far)
        if s.porch: s.do_porch(m, *s.porch, far)
        for e, t in s.stoops: s.stoop(m, e, t, far, pieces)
        if not far and s.kind != 'flat' and zt and s.area > 45:
            for k in range(2): x, y = s.inside(R); z = zt(x, y); (pieces.append(('vent_stack', x, y, z - .02, 0, 1, 1)) if z else None)
        for i, f in enumerate(m.f):                                                                     # roles become the house's own colours
            if f[2] in roles: m.f[i] = (f[0], f[1], roles[f[2]], f[3])
    def inside(s, R):
        p = s.poly.buffer(-1.1)
        if p.is_empty: c = s.poly.centroid; return c.x, c.y
        for _ in range(30):
            x, y = R.uniform(p.bounds[0], p.bounds[2]), R.uniform(p.bounds[1], p.bounds[3])
            if p.contains(Point(x, y)): return x, y
        c = s.poly.representative_point(); return c.x, c.y
    def board(s, m, e, t0, t1, z0, z1, d, col, slot='paint'):
        P = lambda t, o, z: (*s.at(e, t, o), z); m.poly([P(t0, d, z0), P(t1, d, z0), P(t1, d, z1), P(t0, d, z1)], slot, col); m.poly([P(t0, d, z1), P(t1, d, z1), P(t1, 0, z1), P(t0, 0, z1)], slot, col); m.poly([P(t0, 0, z0), P(t0, d, z0), P(t0, d, z1), P(t0, 0, z1)], slot, col); m.poly([P(t1, d, z0), P(t1, 0, z0), P(t1, 0, z1), P(t1, d, z1)], slot, col)
    def post(s, m, x, y, z0, z1, w, slot='wood', col='#8a7a63', yaw=None):
        if z1 - z0 < .04: return
        c, d = math.cos(yaw or s.E[0]['yaw']), math.sin(yaw or s.E[0]['yaw']); P = [(x + (a * c - b * d) * w / 2, y + (a * d + b * c) * w / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for i in range(4): j = (i + 1) % 4; m.poly([(*P[i], z0), (*P[j], z0), (*P[j], z1), (*P[i], z1)], slot, col)
        m.poly([(*p, z1) for p in P], slot, col)
    def gable(s, m, e, zt, pieces, far, q):
        """What sits in the triangle under the ridge: a window, two, or a wall of glass when the gable looks at the lake."""
        T = np.linspace(.15, e['L'] - .15, 41); Z = np.array([zt(*s.at(e, t, -.03)) or 0 for t in T]); up = Z.max() - s.eave
        if up < 1.25 or e['L'] < 2.6 or s.kind in ('hip', 'shed') and up < 1.5: return
        t = float(T[Z.argmax()]); R = random.Random(e['i'] * 77 + zlib.crc32(s.key)); lake = e['lake'] > .5; roofat = lambda x: float(np.interp(x, T, Z)) - .3
        if lake and s.style in ('chalet', 'modern') and up > 1.7:                                       # glass follows the roof
            w = min(e['L'] * .36, 3.); z0 = s.eave + .12; n = 4; X = [t - w + 2 * w * k / n for k in range(n + 1)]; fr = '#2e2a26' if s.style == 'modern' else s.trim
            for a, b in zip(X, X[1:]):
                a1, b1 = a + .05, b - .05; h0, h1 = roofat(a1) - .18, roofat(b1) - .18
                if min(h0, h1) < z0 + .3: continue
                m.poly([(*s.at(e, a1, .03), z0), (*s.at(e, b1, .03), z0), (*s.at(e, b1, .03), h1), (*s.at(e, a1, .03), h0)], 'glass', '#26323a')
                if not far:
                    for (p, zp), (r_, zr) in (((a1, z0), (b1, z0)), ((b1, z0), (b1, h1)), ((b1, h1), (a1, h0)), ((a1, h0), (a1, z0))): self_bar(m, (*s.at(e, p, .045), zp), (*s.at(e, r_, .045), zr), .075, fr, e['n'])
            return
        h = min(1.25, up - .75); z = s.eave + .28
        if h < .55: return
        pc, w0, h0 = s.win if 'tall' not in s.win[0] else ('win_casement_pair', 1.3, 1.2); w = w0 * min(1, h / h0 + .15); k = 2 if up > 2.5 and e['L'] > 6 else 1
        for d in ([-w * .62, w * .62] if k == 2 else [0]):
            if roofat(t + d - w / 2) < z + h + .1 or roofat(t + d + w / 2) < z + h + .1 or not s.free(e, t + d, w, z, z + h): continue
            if far: m.poly(q(e, t + d - w / 2, t + d + w / 2, z, z + h, .012), 'glass', '#26323a')
            else: pieces.append((pc, *s.at(e, t + d), z, e['yaw'], w / w0, h / h0))
    def chimney(s, m, zt, pieces, far):
        R = random.Random(zlib.crc32(s.key) ^ 9); u = R.random()
        if s.area < 38 or not zt: return
        if u < .42:                                                                                     # masonry stack on a side wall
            E = [e for e in s.E if e is not s.main and e['L'] > 2.5 and not (s.deck and s.deck[0] is e)]
            for e in sorted(E, key=lambda e: abs(e['lake'])):
                for t in (e['L'] / 2, e['L'] * .3, e['L'] * .7, e['L'] * .2, e['L'] * .8):
                    if s.free(e, t, 1.2, -5, 9) and all(Polygon(s.ring).distance(Point(*s.at(e, t + k, .7))) > .5 for k in (-.6, .6)) and all(abs(tt - t) > 1.9 for ee, tt in s.stoops if ee is e):
                        top = max(s.info['ridge_z'] + .55, (zt(*s.at(e, t, -.2)) or 0) + 1.1); sl, co = R.choice([('brick', '#8a4b3a'), ('stone', '#8f8a80'), ('brick', '#7a4436'), ('block', '#a29d92')]); z0 = s.low - .35
                        for a, b, o, z1, zz in ((-.55, .55, .5, min(s.f0 + 1.7, top), z0), (-.36, .36, .42, top, min(s.f0 + 1.7, top))):
                            P = [(*s.at(e, t + a, 0), 0), (*s.at(e, t + a, o), 0), (*s.at(e, t + b, o), 0), (*s.at(e, t + b, 0), 0)]; F = [(P[0], P[1]), (P[1], P[2]), (P[2], P[3])] + ([(P[3], P[0])] if a > -.5 else [])
                            for p, r in F: m.poly([(p[0], p[1], zz), (r[0], r[1], zz), (r[0], r[1], z1), (p[0], p[1], z1)], sl, co)
                            m.poly([(x, y, z1) for x, y, _ in P], sl if a < -.5 else 'concrete', co if a < -.5 else '#9b978d')
                        return
        if u < .8:
            x, y = s.inside(R); z = zt(x, y); (pieces.append(('chimney_metal' if R.random() < .7 else 'chimney_brick', x, y, z, s.E[0]['yaw'], 1, 1)) if z and not far else None)
    def rail(s, m, a, b, z, kind, col):
        """Railing of a deck from a to b, seen from both sides."""
        L = math.dist(a[:2], b[:2])
        if L < .25: return
        z2 = b[2] if len(b) > 2 else z; z1 = a[2] if len(a) > 2 else z; u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (u[1], -u[0]); P = lambda t, h, o=0.: (a[0] + u[0] * t + n[0] * o, a[1] + u[1] * t + n[1] * o, z1 + (z2 - z1) * t / L + h); k = max(1, round(L / 1.7)); yaw = math.atan2(u[1], u[0])
        for i in range(k + 1): p = P(min(max(i * L / k, .05), L - .05), 0); s.post(m, p[0], p[1], p[2] - .25, p[2] + (1. if kind != 'glass' else .98), .09, 'wood' if kind != 'glass' else 'metal', col, yaw)
        bar(m, P(0, .94), P(L, .94), .09, .045, col)
        if kind == 'boards': [bar(m, P(0, h), P(L, h), .025, .12, col) for h in (.2, .45, .7)]
        elif kind == 'wire': [bar(m, P(0, h), P(L, h), .012, .012, '#5a5e60', 'metal') for h in (.15, .3, .45, .6, .76)]
        elif kind == 'glass':
            for i in range(k): t0, t1 = i * L / k + .08, (i + 1) * L / k - .08; f = [P(t0, .08), P(t1, .08), P(t1, .86), P(t0, .86)]; m.poly(f, 'glass', '#9fb4b8'); m.poly(f[::-1], 'glass', '#9fb4b8')
        else:
            bar(m, P(0, .1), P(L, .1), .04, .07, col); c = int(L / .15)
            for i in range(1, c):
                t = i * L / c
                if abs((t * k / L + .5) % 1 - .5) * L / k > .07: bar(m, P(t, .1), P(t, .92), .035, .035, col, ends=False, up=u)
    def stair(s, m, x, y, d, z, w, col, rail=True):
        """Wooden flight from (x, y, z) down along d to the ground. w wide, x, y the middle of its top edge."""
        n_ = 1; g = s.g(x + d[0], y + d[1])
        while n_ < 24 and z - n_ * .185 > s.g(x + d[0] * n_ * .27, y + d[1] * n_ * .27) + .06: n_ += 1
        v = (-d[1], d[0]); P = lambda o, t, h: (x + v[0] * o + d[0] * t, y + v[1] * o + d[1] * t, h)
        for i in range(n_ - 1): h = z - (i + 1) * .185; t = i * .27; bx(m, [P(-w / 2, t, 0), P(-w / 2, t + .29, 0), P(w / 2, t + .29, 0), P(w / 2, t, 0)], h - .045, h, 'wood', col)
        if n_ < 2: return
        e = (n_ - 1) * .27; h1 = z - (n_ - 1) * .185
        for o in (-w / 2 - .03, w / 2 + .03): bar(m, P(o, -.02, z - .16), P(o, e + .1, h1 - .16), .045, .24, col)
        if rail and n_ > 4: [s.rail(m, P(o, 0, z), P(o, e, h1), 0, 'boards' if 0 else 'plain', col) for o in (-w / 2 - .03, w / 2 + .03)]
    def do_deck(s, m, e, t0, t1, d, far):
        R = random.Random(zlib.crc32(s.key) ^ 31); z = s.f0 - .05; col = R.choice(['#8b7b66', '#9a8a72', '#7b5f48', '#8d8a84', '#6f3a2e', '#a08c6c']); rc = R.choice([col, col, s.trim, '#efece2', '#4a3b30']); kind = R.choice(['bal', 'bal', 'boards', 'wire' if s.style == 'modern' else 'bal', 'glass' if s.style == 'modern' else 'boards']); kind = 'boards' if kind == 'bal' and t1 - t0 + 2 * d > 17 else kind; A, B, C, E_ = s.at(e, t0, .02), s.at(e, t0, d), s.at(e, t1, d), s.at(e, t1, .02)
        bx(m, [A, B, C, E_], z - .05, z, 'wood', col, True)
        if far: [m.poly(f, 'wood', rc) for p, q_ in ((A, B), (B, C), (C, E_)) for f in ([(*p, z + .86), (*q_, z + .86), (*q_, z + .96), (*p, z + .96)], [(*q_, z + .86), (*p, z + .86), (*p, z + .96), (*q_, z + .96)])]; m.poly([(*B, z - .3), (*C, z - .3), (*C, z - .05), (*B, z - .05)], 'wood', col); return
        for p, q_ in ((A, B), (B, C), (C, E_)): bar(m, (*p, z - .17), (*q_, z - .17), .05, .23, col)
        g0 = min(s.g(*B), s.g(*C)); k = max(1, round((t1 - t0) / 2.4))
        for i in range(k + 1):
            for o in ([d - .12] if d < 3.2 else [d - .12, d * .5]): x, y = s.at(e, min(max(t0 + i * (t1 - t0) / k, t0 + .1), t1 - .1), o); s.post(m, x, y, s.g(x, y) - .3, z - .056, .14, 'wood', col)
        if z - g0 > 1.4:
            for i in range(k): p, q_ = s.at(e, t0 + i * (t1 - t0) / k + .1, d - .12), s.at(e, t0 + (i + 1) * (t1 - t0) / k - .1, d - .12); bar(m, (*p, z - 1.1 if i % 2 else z - .3), (*((p[0] + q_[0]) / 2, (p[1] + q_[1]) / 2), z - .3 if i % 2 else z - 1.1), .05, .1, col) if 0 else None
        w = 1.05; side = R.choice([0, 1, 2]) if z - s.g(*s.at(e, (t0 + t1) / 2, d + 2.2)) < 1.5 else R.choice([0, 1]); ts = {0: t0 + w / 2 + .05, 1: t1 - w / 2 - .05, 2: (t0 + t1) / 2}[side]; high = z - s.g(*s.at(e, ts, d + .5)) > .16; turnit = z - s.g(*s.at(e, ts, d + 2.2)) > 1.5
        need = z - min(s.g(*s.at(e, t0, d + .4)), s.g(*s.at(e, t1, d + .4))) > .45
        if need:
            s.rail(m, A, B, z, kind, rc); s.rail(m, E_, C, z, kind, rc); a, b = ts - w / 2, ts + w / 2
            if a > t0 + .3: s.rail(m, B, s.at(e, a, d), z, kind, rc)
            if b < t1 - .3: s.rail(m, s.at(e, b, d), C, z, kind, rc)
        if high and not turnit: s.stair(m, *s.at(e, ts, d + .03), e['n'], z, w - .1, col)
        elif high:                                                                                      # a high deck: landing in front of it, flight along its face
            q = [s.at(e, ts - w / 2, d + .02), s.at(e, ts - w / 2, d + 1.05), s.at(e, ts + w / 2, d + 1.05), s.at(e, ts + w / 2, d + .02)]; k_ = -1 if side == 1 else 1; bx(m, q, z - .16, z, 'wood', col, True); v = (e['u'][0] * k_, e['u'][1] * k_); s.rail(m, q[1], q[2], z, 'plain', col); s.rail(m, *((q[0], q[1]) if k_ > 0 else (q[3], q[2])), z, 'plain', col)
            for o in (q[1], q[2]): s.post(m, o[0] - e['n'][0] * .1, o[1] - e['n'][1] * .1, s.g(*o) - .3, z - .16, .12, 'wood', col)
            s.stair(m, *s.at(e, ts + k_ * (w / 2 + .02), d + .54), v, z, w - .12, col)
    def do_porch(s, m, e, t0, t1, d, far):
        """Screened porch under its own low roof."""
        z = s.f0 - .02; A, B, C, E_ = s.at(e, t0, .01), s.at(e, t0, d), s.at(e, t1, d), s.at(e, t1, .01); top = min(s.eave - .12, z + 2.45); lo = top - .3; zb = min(s.g(*B), s.g(*C)) - .35; H = {A: top, B: lo, C: lo, E_: top}
        for p, q_ in ((A, B), (B, C), (C, E_)):
            m.poly([(*p, zb if s.style != 'camp' else z - .2), (*q_, zb if s.style != 'camp' else z - .2), (*q_, z + .75), (*p, z + .75)], s.slot, s.wall); m.poly([(*p, z + .75), (*q_, z + .75), (*q_, H[q_] - .1), (*p, H[p] - .1)], 'glass', '#39403f')
            if far: continue
            L = math.dist(p, q_); k = max(1, round(L / 1.1)); n = ((q_[1] - p[1]) / L, -(q_[0] - p[0]) / L); bar(m, (p[0] + n[0] * .02, p[1] + n[1] * .02, z + .77), (q_[0] + n[0] * .02, q_[1] + n[1] * .02, z + .77), .09, .06, s.trim, 'paint')
            for i in range(0 if p is A else 1, k + 1): f = i / k; x, y = p[0] + (q_[0] - p[0]) * f + n[0] * .01, p[1] + (q_[1] - p[1]) * f + n[1] * .01; s.post(m, x, y, z + .75, H[p] + (H[q_] - H[p]) * f - .05, .085, 'paint', s.trim)
        o = .28; a, b, c, f = s.at(e, t0 - .2, .02), s.at(e, t0 - .2, d + o), s.at(e, t1 + .2, d + o), s.at(e, t1 + .2, .02); sl = .3 / d; zt = [top + .06, lo - o * sl + .02, lo - o * sl + .02, top + .06]; Q = [(*p, h) for p, h in zip((a, b, c, f), zt)]; m.poly(Q, s.rslot, s.rcol); m.poly([(x, y, h - .1) for x, y, h in Q][::-1], 'wood', '#6b5d4a')
        for i in range(3): p, q_ = Q[i], Q[i + 1]; m.poly([(p[0], p[1], p[2] - .1), (q_[0], q_[1], q_[2] - .1), q_, p], 'paint', s.trim)
        if s.style == 'camp' and not far: [s.post(m, *s.at(e, t0 + .15 + i * (t1 - t0 - .3) / 2, d - .15), s.g(*s.at(e, t0 + .15 + i * (t1 - t0 - .3) / 2, d - .15)) - .3, z - .2, .22, 'block', '#97948c') for i in range(3)]
        if not far and .16 < z - s.g(*s.at(e, t0 + .8, d + .4)) < 1.9: s.stair(m, *s.at(e, t0 + .8, d + .05), e['n'], z, .95, '#8b7b66')
    def stoop(s, m, e, t, far, pieces):
        z = s.f0 - .03; g = s.g(*s.at(e, t, 1.3)); h = z - g; R = random.Random(zlib.crc32(s.key) ^ 5); w = R.choice([1.3, 1.6, 2.2]); col = R.choice(['#8b7b66', '#9a8a72', '#7b5f48'])
        if t - w / 2 < .05 or t + w / 2 > e['L'] - .05: w = 1.2
        if s.deck and s.deck[0] is e or s.porch and s.porch[0] is e: return
        if h < .1: return
        if h < .62: bx(m, [s.at(e, t - w / 2, .02), s.at(e, t - w / 2, 1.05), s.at(e, t + w / 2, 1.05), s.at(e, t + w / 2, .02)], g - .4, z, 'concrete', '#a5a199'); bx(m, [s.at(e, t - w / 2, 1.05), s.at(e, t - w / 2, 1.36), s.at(e, t + w / 2, 1.36), s.at(e, t + w / 2, 1.05)], g - .4, g + h / 2, 'concrete', '#a5a199') if h > .22 else None
        else:
            bx(m, [s.at(e, t - w / 2, .02), s.at(e, t - w / 2, 1.2), s.at(e, t + w / 2, 1.2), s.at(e, t + w / 2, .02)], z - .16, z, 'wood', col, True)
            if far: return
            for k in (-1, 1): x, y = s.at(e, t + k * (w / 2 - .08), 1.12); s.post(m, x, y, s.g(x, y) - .3, z - .16, .11, 'wood', col); (s.rail(m, s.at(e, t + k * (w / 2 - .05), .03), s.at(e, t + k * (w / 2 - .05), 1.15), z, 'plain', col) if h > .6 else None)
            s.stair(m, *s.at(e, t, 1.22), e['n'], z, min(w, 1.2) - .1, col, h > .8) if not s.tight else s.stair(m, *s.at(e, t + w / 2 + .02, .65), e['u'], z, 1., col, h > .8)
        if R.random() < .5 and s.eave - s.f0 > 2.45 and not far:                                          # a small roof over the door
            z1 = min(s.f0 + 2.75, s.eave - .02 if s.floors == 1 else s.f0 + 2.55); a, b, c, d = s.at(e, t - w / 2 - .1, .02), s.at(e, t - w / 2 - .1, 1.05), s.at(e, t + w / 2 + .1, 1.05), s.at(e, t + w / 2 + .1, .02); Q = [(*a, z1), (*b, z1 - .3), (*c, z1 - .3), (*d, z1)]
            if s.free(e, t, w + .2, z1 - .35, z1 + .02): m.poly(Q, s.rslot, s.rcol); m.poly([(x, y, h_ - .09) for x, y, h_ in Q][::-1], 'wood', '#6b5d4a'); [m.poly([(p[0], p[1], p[2] - .09), (q[0], q[1], q[2] - .09), q, p], 'paint', s.trim) for p, q in zip(Q, Q[1:])]; [bar(m, (*s.at(e, t + k * w / 2, .03), z1 - .95), (*s.at(e, t + k * w / 2, .85), z1 - .36), .06, .08, s.trim, 'paint') for k in (-1, 1)]
def bx(m, q, z0, z1, slot, col, under=False):
    """Slab on four plan corners, either winding."""
    q = [(p[0], p[1]) for p in q]; a = sum(p[0] * r[1] - r[0] * p[1] for p, r in zip(q, q[1:] + q[:1])); q = q if a > 0 else q[::-1]; m.poly([(*p, z1) for p in q], slot, col); [m.poly([(*p, z0), (*r, z0), (*r, z1), (*p, z1)], slot, col) for p, r in zip(q, q[1:] + q[:1])]
    if under: m.poly([(*p, z0) for p in q[::-1]], slot, col)
def bar(m, a, b, w, h, col, slot='wood', ends=True, up=None):
    """Beam from a to b, w wide sideways, h high, centred on the line."""
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); d /= L; s = np.cross(d, (0, 0, 1.)) if abs(d[2]) < .95 else np.array([*(up or (1, 0)), 0.]); s /= np.linalg.norm(s); u = np.cross(s, d); C = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; P = lambda o, c: tuple(o + s * c[0] * w / 2 + u * c[1] * h / 2)
    for c, e in zip(C, C[1:] + C[:1]): m.poly([P(a, c), P(b, c), P(b, e), P(a, e)], slot, col)
    if ends: m.poly([P(a, c) for c in C], slot, col); m.poly([P(b, c) for c in C[::-1]], slot, col)
def self_bar(m, a, b, w, col, n): bar(m, a, b, w, .05, col, 'paint') if abs(b[2] - a[2]) < .02 else bar(m, a, b, w, .05, col, 'paint', True, (-n[1], n[0]))
def outbuilding(b, g):
    """Shed, garage or boat house for the small outlines."""
    R = random.Random(zlib.crc32(b['id'].encode())); ring = [tuple(p) for p in b['ring']]; P = Polygon(ring); r = b.get('roof'); s, w = R.choice([('board_batten', '#6b4f38'), ('board_batten', '#7f7360'), ('clapboard', '#8a3b2e'), ('clapboard', '#d9d5c8'), ('wood', '#9a7c55'), ('metal_panel', '#8f9698'), ('clapboard', '#4d5a48')]); trim = R.choice(['#efece2', '#e6e1d2', '#3d3a33', '#4a5a45']); eave = max(1.95, min(2.9, (r['eave'] + b.get('z0', 0)) if r and r['fit'] < .4 else R.uniform(2., 2.4))); rc = R.choice(ROOFS); tin = R.random() < .35; low = min(g(*p) for p in ring) - .35; n = len(ring)
    fr = b['front'] if b.get('front') is not None and b['front'] < n else 0; E = [(ring[i], ring[(i + 1) % n]) for i in range(n)]; L = [math.dist(*e) for e in E]; k = fr if L[fr] > 2 else L.index(max(L)); kind = 'gable' if not r or r['kind'] in ('flat', 'hip') else r['kind']; c = list(P.minimum_rotated_rectangle.exterior.coords); a_, b_ = (c[0], c[1]) if math.dist(c[0], c[1]) > math.dist(c[1], c[2]) else (c[1], c[2]); ax = r['axis'] if r and r['fit'] < .4 and kind != 'flat' else (b_[0] - a_[0], b_[1] - a_[1])
    def draw(_, lod, m, pieces):
        roof(m, ring, kind, eave, R.choice([24]) if kind == 'gable' else 11, .22, 'roof_seam' if tin else 'roof_asphalt', METAL[2] if tin else rc, s, w, axis=tuple(ax), trim=trim, lod=lod, **(dict(back=(-ax[0], -ax[1])) if kind == 'shed' else {}))
        for i, (p, q) in enumerate(E):
            m.poly([(*p, low), (*q, low), (*q, eave), (*p, eave)], s, w); u = ((q[0] - p[0]) / L[i], (q[1] - p[1]) / L[i]); nrm = (u[1], -u[0]); at = lambda t, o: (p[0] + u[0] * t + nrm[0] * o, p[1] + u[1] * t + nrm[1] * o)
            if i == k:
                wd = 2.6 if L[i] > 3.4 and P.area > 17 else min(1.5, L[i] - .5); hd = min(2.05, eave - .2); t0 = (L[i] - wd) / 2; z0 = g(*at(L[i] / 2, .2)) + .05; z1 = min(z0 + hd, eave - .1); q4 = lambda a, b, za, zb, o: [(*at(a, o), za), (*at(b, o), za), (*at(b, o), zb), (*at(a, o), zb)]
                m.poly(q4(t0 - .09, t0 + wd + .09, z0, z1 + .09, .015), 'paint', trim) if not lod else None
                if lod: m.poly(q4(t0, t0 + wd, z0, z1, .025), 'paint', '#cfcabd' if wd > 2 else trim); continue
                h = 2 if wd < 2 else 1; [m.poly(q4(t0 + j * wd / h + .02, t0 + (j + 1) * wd / h - .02, z0 + .03, z1, .03), 'paint' if h == 1 else 'board_batten', '#dcd8cb' if h == 1 else w) for j in range(h)]
                if h == 2: [bar(m, (*at(t0 + j * wd / 2 + .06, .045), z0 + .15 if j else z1 - .15), (*at(t0 + (j + 1) * wd / 2 - .06, .045), z1 - .15 if j else z0 + .15), .03, .08, trim, 'paint') for j in range(2)]
                else: [m.poly(q4(t0 + .05, t0 + wd - .05, z0 + zz, z0 + zz + .02, .036), 'paint', '#a9a598') for zz in (.5, 1., 1.5) if z0 + zz < z1 - .1]
            elif L[i] > 2.2 and not lod and R.random() < .5 and eave > 2.05: pieces.append(('win_awning_low', *at(L[i] / 2, 0), eave - .75, math.atan2(u[1], u[0]), 1, 1))
    return draw
