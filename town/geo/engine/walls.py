"""Split grammar for one wall: corner margins -> bay columns -> floors -> openings -> base, belts, boards, cornice.

facade(m, pieces, p0, p1, z0, floors, rules, rng, front=False, lod=0) -> info
  p0, p1   wall ends (x, y); the OUTSIDE is to the right of p0->p1 (a counter-clockwise ring).
  z0       bottom of the wall. floors: [{'h':2.7,'sill':.8,'use':'living'}, ..] from the ground up.
           use: 'blank' (no openings), 'attic' (smaller windows), ground floor may say 'storefront'|'garage'|'door'.
  rules    slot, color          wall finish
           margin               blank distance from corners (default .5)
           bay                  preferred column spacing (default 2.4)
           rhythm               even | symmetric | paired | ribbon | random_offset
           window, win_size     kit name (default win_dh_6x6; None = no windows) and wanted glazed (w,h)
           shutters             True (painted flat in 'accent', only where they fit)
           ground               storefront | garage | door | blank | same
           door, door_at        kit name (or True), fraction of the wall or 'centre'. Door only if front or ground=='door'.
           base                 (slot, colour, height)
           belt                 True or (slot, colour, height): course at every floor line
           cornice              True or (projection, height, bracket spacing in m, 0 = none[, colour, drop]) or dict.
                                Its top is the wall top minus drop: under a pitched roof give drop >= projection*tan(pitch)
           pilasters            True or n (every n-th column boundary)
           blank                fraction of columns left empty when front is False
           corner_boards        True or width; only at ends whose turn is outward (> 0.3 rad)
           door_size            (w,h) of the painted door while the door kit piece does not exist
           turns                (t0,t1) outward turn of the ring at p0 and p1 in radians, default +90 deg each.
                                Trim is mitred to it; 0 = straight or free end (square, capped).
           far_merge            True: in the far shell a group of windows is one pane
           keep_clear           [(u0, u1) or (u0, u1, z0, z1)..] nothing goes there (a chimney, the roof of a wing)
           shop_window, shop_bay, garage_door / garage_door2 (single / double kit), garages (max cars)
  lod=1    wall and glass rectangles only, no pieces. Give the same rng seed as for lod 0 to get the same layout.
  info     {'openings':[{u0,u1,z0,z1,kind,floor,col}], 'columns':[u..], 'top', 'length', 'margin'}
           u is metres along the wall from p0; an opening's box includes its casing and shutters.

gable_window(m, pieces, p0, p1, z0, peak_z, rules, lod=0) -> info
  Attic window(s) in the triangle over the wall p0-p1 (eave z0, ridge peak_z). The gable surface is roofs.py's.
"""
import os, math, json, importlib.util
import numpy as np
from mesh import Mesh

G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GLASS = '#26313a'
FALLBACK = 'win_dh_6x6'
RAISE = 1.5                     # most a door stands above the ground floor where the hill is against the wall
FRAME, PANE, SHUT, LINE = .008, .014, .012, .02          # offsets proud of the wall
BOARD, BELT, BASE, FRIEZE, PILASTER = .02, .03, .04, .045, .055
GAP = .12                                                # least wall between two openings
_cache = {}


def kit(name):
    """{'w','h','half','z0','z1'}: glazed size, footprint half width and footprint bottom/top. None if not made yet."""
    if not name or not isinstance(name, str):
        return None
    if name in _cache:
        return _cache[name]
    info = None
    npz, py = f'{G}/out/kit/{name}.npz', f'{G}/kit/{name}.py'
    try:
        if os.path.exists(npz):
            z = np.load(npz, allow_pickle=False)
            meta = json.loads(str(z['meta']))
            P = np.concatenate([z[f'pos{i}'] for i in range(meta['lods'])])
            size = meta['size']
        elif os.path.exists(py):
            s = importlib.util.spec_from_file_location(name, py)
            k = importlib.util.module_from_spec(s)
            s.loader.exec_module(k)
            a, b = Mesh(), Mesh()
            k.lod0(a)
            k.lod1(b)
            P, size = np.array(a.v + b.v), k.SIZE
        else:
            return None                                  # not cached: it may appear later
        lo, hi = P.min(0), P.max(0)
        info = dict(w=float(size[0]), h=float(size[1]), half=float(max(-lo[0], hi[0])),
                    z0=float(min(lo[2], 0)), z1=float(max(hi[2], size[1])))
    except Exception as e:                               # a half-written kit file must not stop the town
        print(f'walls: kit {name} unreadable ({e})')
        return None
    _cache[name] = info
    return info


def clamp(x, a, b):
    return max(a, min(b, x))


class Wall:
    def __init__(s, m, pieces, p0, p1, lod=0):
        s.m, s.pieces, s.lod = m, pieces, lod
        s.p0 = np.array(p0[:2], float)
        d = np.array(p1[:2], float) - s.p0
        s.L = float(np.linalg.norm(d))
        s.d = d / s.L if s.L > 1e-9 else np.array([1., 0.])
        s.n = np.array([s.d[1], -s.d[0]])
        s.yaw = math.atan2(s.d[1], s.d[0])
        s.openings = []
        s.merge = False                         # see far_merge
        s.g = None                              # ground height at a local (x, y), where the yard meets this wall

    def ground(s, u0, u1):
        """Highest ground against this stretch of wall; far below anything where no ground was given."""
        if s.g is None:
            return -99.
        u0, u1 = max(u0, 0.), min(u1, s.L)
        k = max(1, int((u1 - u0) / .5) + 1)
        return max(s.g(*(s.p0 + s.d * (u0 + (u1 - u0) * i / k) + s.n * o)) for i in range(k + 1) for o in (.05, .35))

    def pt(s, u, z, o=0.):
        x, y = s.p0 + s.d * u + s.n * o
        return (x, y, z)

    def quad(s, u0, u1, z0, z1, o, slot, color):
        if u1 - u0 > .002 and z1 - z0 > .002:
            s.m.poly([s.pt(u0, z0, o), s.pt(u1, z0, o), s.pt(u1, z1, o), s.pt(u0, z1, o)], slot, color)

    def piece(s, name, u, z, sx, sz):
        if s.lod == 0:
            x, y, _ = s.pt(u, z)
            s.pieces.append([name, round(float(x), 4), round(float(y), 4), round(float(z), 4),
                             round(s.yaw, 5), round(sx, 4), round(sz, 4)])

    def open(s, kind, u0, u1, z0, z1, floor=0, col=-1):
        s.openings.append(dict(kind=kind, u0=u0, u1=u1, z0=z0, z1=z1, floor=floor, col=col))

    # ---- trim: a strip standing `o` proud of the wall, mitred into the corners ----
    def strip(s, u0, u1, z0, z1, o, slot, color, turns, top=True, bottom=True):
        if u1 - u0 < .02 or z1 - z0 < .004 or s.lod:
            return
        ends = []
        for u, edge, t, sign in ((u0, u0 < 1e-6, turns[0], -1), (u1, u1 > s.L - 1e-6, turns[1], 1)):
            mitre = edge and abs(t) > 1e-3 and s.L > 4 * o
            ext = o * clamp(math.tan(t / 2), -1.5, 1.5) * sign if mitre else 0.
            ends.append((u, u + ext, not mitre))
        (a, af, acap), (b, bf, bcap) = ends
        if bf - af < .01:
            return
        P, m = s.pt, s.m
        m.poly([P(af, z0, o), P(bf, z0, o), P(bf, z1, o), P(af, z1, o)], slot, color)
        if top:
            m.poly([P(af, z1, o), P(bf, z1, o), P(b, z1), P(a, z1)], slot, color)
        if bottom:
            m.poly([P(a, z0), P(b, z0), P(bf, z0, o), P(af, z0, o)], slot, color)
        if acap:
            m.poly([P(a, z0), P(a, z0, o), P(a, z1, o), P(a, z1)], slot, color)
        if bcap:
            m.poly([P(b, z0, o), P(b, z0), P(b, z1), P(b, z1, o)], slot, color)

    def course(s, z0, z1, o, slot, color, turns, **k):
        """A horizontal strip over the whole wall, broken where an opening is in the way."""
        pad = lambda p: 0 if p['kind'] == 'board' else .01
        cut = sorted((p['u0'] - pad(p), p['u1'] + pad(p)) for p in s.openings
                     if p['z0'] < z1 - .001 and p['z1'] > z0 + .001)
        u = 0.
        for a, b in cut:
            s.strip(u, min(a, s.L), z0, z1, o, slot, color, turns, **k)
            u = max(u, b)
        s.strip(u, s.L, z0, z1, o, slot, color, turns, **k)

    def clear(s, u0, u1, z0, z1):
        return not any(p['u0'] < u1 and p['u1'] > u0 and p['z0'] < z1 and p['z1'] > z0 for p in s.openings)


# ---- window units ------------------------------------------------------------

def window_spec(rules, name_key='window', size_key='win_size'):
    """Which kit, how many units side by side, and their scales (never more than 15 % off)."""
    name = rules.get(name_key, rules.get('window', FALLBACK))
    if name is None:
        return None
    info = kit(name)
    if info is None:
        name, info = FALLBACK, kit(FALLBACK)
    want = rules.get(size_key) or (info['w'], info['h'])
    k = 1
    if want[0] > info['w'] * 1.15:
        k = max(2, round(want[0] / info['w']))
    return dict(name=name, info=info, k=k, sx=clamp(want[0] / (k * info['w']), .85, 1.15),
                sz=clamp(want[1] / info['h'], .85, 1.15))


def group_half(spec, sx=None, k=None):
    sx, k = sx or spec['sx'], k or spec['k']
    return k * spec['info']['half'] * sx + (k - 1) * .002


def fit_height(info, sz, sill_z, lo, hi):
    """Bottom of glass and vertical scale so that the footprint stays in [lo,hi]; None if it cannot."""
    for s in (sz, min(sz, .925), .85):
        zmin, zmax = lo - info['z0'] * s, hi - info['z1'] * s
        if zmin <= zmax + 1e-9:
            return clamp(sill_z, zmin, zmax), s
    return None


def paint_window(w, spec, uc, zs, sx, sz, k):
    info = spec['info']
    ww, h = info['w'] * sx, info['h'] * sz
    pitch = 2 * info['half'] * sx + .004
    casing = clamp(info['half'] * sx - ww / 2, 0, .08)
    if w.lod and w.merge and k > 1:                      # far away a group is one pane
        half = (k - 1) / 2 * pitch + ww / 2
        w.quad(uc - half, uc + half, zs, zs + h, PANE, 'glass', GLASS)
        return
    for i in range(k):
        c = uc + (i - (k - 1) / 2) * pitch
        if not w.lod:
            w.quad(c - ww / 2 - casing, c + ww / 2 + casing, zs - min(.05, -info['z0'] * sz),
                   zs + h + min(.1, info['z1'] * sz - h), FRAME, 'paint', 'trim')
        w.quad(c - ww / 2, c + ww / 2, zs, zs + h, PANE, 'glass', GLASS)
        w.piece(spec['name'], c, zs, sx, sz)


def paint_door(w, name, uc, z, sx, sz, ww, h):
    if not w.lod:
        w.quad(uc - ww / 2 - .08, uc + ww / 2 + .08, z, z + h + .1, FRAME, 'paint', 'trim')
        w.quad(uc - ww / 2, uc + ww / 2, z, z + h, PANE, 'paint', 'door')
        if ww > 1.4:                                     # two leaves
            w.quad(uc - .015, uc + .015, z, z + h, LINE, 'paint', 'trim')
    if kit(name):
        w.piece(name, uc, z, sx, sz)


def door_spec(rules, floor_lo, floor_hi, room):
    """The wanted door piece if it fits this storey and wall, else door_panel, else none."""
    want = rules.get('door')
    dw, dh = rules.get('door_size') or (.91, 2.03)
    plain = dict(w=dw, h=dh, half=dw / 2 + .11, z0=0, z1=dh + .14)
    tries = [(want, kit(want) or plain)]
    if kit('door_panel'):
        tries.append(('door_panel', kit('door_panel')))
    for name, info in tries:
        for sz in (1., .925, .85):
            for sx in (1., .85):
                if floor_lo + info['z1'] * sz <= floor_hi and 2 * info['half'] * sx <= room:
                    return dict(name=name, info=info, sx=sx, sz=sz, half=info['half'] * sx,
                                w=info['w'] * sx, h=info['h'] * sz, top=floor_lo + info['z1'] * sz)
    return None


# ---- ground floors that are not rows of windows ------------------------------

def storefront(w, rules, z0, lo_u, hi_u, hi_z, want_door, door_u):
    U = hi_u - lo_u
    if U < 1.2:
        return
    n = max(1, round(U / rules.get('shop_bay', 3.2)))
    cw = U / n
    top = min(z0 + 3.0, hi_z - .7)
    sign = True
    if top - z0 < 2.3:                                   # low storey: no sign band
        top, sign = min(z0 + 2.7, hi_z - .02), False
    if top - z0 < 1.6:
        return
    dcol = min(n - 1, max(0, int((door_u - lo_u) / cw))) if want_door else -1
    kname = rules.get('shop_window')
    info = kit(kname)
    for i in range(n):
        a, b = lo_u + i * cw + .06, lo_u + (i + 1) * cw - .06
        if w.ground(a, b) > z0 + .45:                    # the yard is over the kick plate: plain wall here
            continue
        w.open('shop', a, b, z0, top, 0, i)
        if not w.lod:
            w.quad(a, b, z0, top, FRAME / 2, 'paint', 'accent')
        ga, gb = a + .08, b - .08
        if i == dcol and gb - ga >= 1.0:
            di = kit(rules.get('door'))
            if di and (2 * di['half'] > min(gb - ga, b - a) or z0 + di['z1'] > top):
                di = None
            dw, dh = (di['w'], di['h']) if di else (.95, min(2.15, top - z0 - .15))
            edge = max(dw / 2, di['half'] - .08 if di else 0)
            left = rules.get('door_at', .5) != 'centre'
            dc = ga + edge if left else (ga + gb) / 2
            if di:
                paint_door(w, rules['door'], dc, z0, 1., 1., dw, dh)
            elif not w.lod:
                w.quad(dc - dw / 2, dc + dw / 2, z0, z0 + dh, PANE, 'paint', 'door')
                w.quad(dc - dw / 2 + .12, dc + dw / 2 - .12, z0 + .9, z0 + dh - .12, LINE, 'glass', GLASS)
            if w.lod:
                w.quad(dc - dw / 2, dc + dw / 2, z0 + .9, z0 + dh, LINE, 'glass', GLASS)
            spans = [(ga, dc - dw / 2 - .08), (dc + dw / 2 + .08, gb)]
        else:
            spans = [(ga, gb)]
        for x, y in spans:
            if y - x < .3:
                continue
            w.quad(x, y, z0 + .5, top - .1, PANE, 'glass', GLASS)
            if not w.lod:
                tz = min(z0 + 2.25, top - .45)
                if tz > z0 + 1.2:
                    w.quad(x, y, tz, tz + .06, LINE, 'paint', 'trim')
                panes = max(1, round((y - x) / 1.2))
                for j in range(1, panes):
                    u = x + (y - x) * j / panes
                    for c, d in ((z0 + .5, tz), (tz + .06, top - .1)) if tz > z0 + 1.2 else ((z0 + .5, top - .1),):
                        w.quad(u - .025, u + .025, c, d, LINE, 'paint', 'trim')
            if info:
                k = max(1, int((y - x) / (2 * info['half'] * .95)))
                sx = (y - x) / (k * 2 * info['half'])
                sz = (top - .1 - z0 - .5) / info['h']
                if .85 <= sx <= 1.15 and .85 <= sz <= 1.15 and z0 + .5 + info['z1'] * sz <= top:
                    for j in range(k):
                        w.piece(kname, x + (y - x) * (j + .5) / k, z0 + .5, sx, sz)
    if sign:
        a, b, c = lo_u, hi_u, top + .1
        d = min(c + .55, hi_z - .02)
        if d - c > .2:
            w.open('sign', a, b, c, d, 0)
            if not w.lod:
                w.quad(a, b, c, d, BASE - .01, 'wood', 'accent')


def garage(w, rules, z0, lo_u, hi_u, hi_z, rng):
    U = hi_u - lo_u
    one, two = rules.get('garage_door', 'garage_one'), rules.get('garage_door2', 'garage_two')
    small = kit(one) or dict(w=2.45, h=2.1, half=1.355, z1=2.3)
    big = kit(two) or dict(w=4.9, h=2.1, half=2.58, z1=2.3)
    most = rules.get('garages', 2)
    if most >= 2 and U >= 2 * big['half'] * .9:          # one double door
        doors = [(two, big, lo_u + U / 2)]
    else:
        n = min(int((U + .3) / (2 * small['half'] + .3)), most)
        if n == 0 and U >= 2 * small['half'] * .9:
            n = 1
        doors = [(one, small, lo_u + U * (i + .5) / n) for i in range(n)]
    for i, (name, info, uc) in enumerate(doors):
        sx = min(1., U / len(doors) / (2 * info['half']))
        sz = min(1., (hi_z - z0) / info['z1'])
        if sx < .85 or sz < .85:
            continue
        half, wide, h = info['half'] * sx, info['w'] * sx, info['h'] * sz
        a, b = uc - wide / 2, uc + wide / 2
        if w.ground(a, b) > z0 + .2:
            continue
        w.open('garage', uc - half, uc + half, z0, z0 + info['z1'] * sz, 0, i)
        if not w.lod:
            w.quad(a - .09, b + .09, z0, z0 + h + .09, FRAME, 'paint', 'trim')
            w.quad(a, b, z0, z0 + h, PANE, 'paint', 'sash')
            for j in range(1, 4):
                w.quad(a + .06, b - .06, z0 + h * j / 4 - .012, z0 + h * j / 4 + .012, LINE, 'paint', '#a8a8a2')
        if kit(name):
            w.piece(name, uc, z0, sx, sz)


# ---- the wall ----------------------------------------------------------------

def parse_band(v, default):
    if not v:
        return None
    if v is True:
        return default
    if isinstance(v, dict):
        return (v.get('slot', default[0]), v.get('color', default[1]), v.get('height', default[2]))
    return tuple(v)


def parse_cornice(v):
    if not v:
        return None
    c = dict(projection=.3, height=.45, brackets=0, color='trim', drop=0.)
    if isinstance(v, dict):
        c.update(v)
    elif v is not True:
        c.update(zip(('projection', 'height', 'brackets', 'color', 'drop'), v))
    c['projection'] = max(c['projection'], .09)
    return c


def columns(w, rules, spec, lo_u, hi_u, rhythm, odd, rng):
    """Column centres shared by all floors, units per column and their x scale."""
    U = hi_u - lo_u
    if spec is None or U <= 0:
        return [], 0, 1., 0.
    k, sx = spec['k'], spec['sx']
    if rhythm == 'paired' and k == 1 and 2 * group_half(spec, k=2) <= U:
        k = 2
    half = spec['info']['half']
    while 2 * group_half(spec, sx, k) > U:               # too big: squeeze, then drop units
        need = U / (2 * k * half) - .002
        if need >= .85:
            sx = min(sx, need)
            break
        if k == 1:
            return [], 0, 1., 0.
        k -= 1
    gh = group_half(spec, sx, k)
    if rhythm == 'ribbon':
        unit = 2 * half * sx + .004
        k = max(1, int((U + .004) / unit))
        sx = clamp((U / k - .004) / (2 * half), .85, 1.15)
        while k > 1 and k * (2 * half * sx + .004) > U:
            k -= 1
        return [(lo_u + hi_u) / 2], k, sx, k * half * sx + (k - 1) * .002
    most = max(1, int((U + 1e-9) / (2 * gh + GAP)))
    n = int(clamp(round(U / max(rules.get('bay', 2.4), .5)), 1, most))
    if odd and n % 2 == 0:
        n = n + 1 if n + 1 <= most else n - 1
    cols = [lo_u + U * (i + .5) / n for i in range(n)]
    if rhythm == 'random_offset':
        slack = max(0, (U / n - 2 * gh - GAP) / 2)
        cols = [c + (rng.random() * 2 - 1) * slack for c in cols]
    return cols, k, sx, gh


def facade(m, pieces, p0, p1, z0, floors, rules, rng, front=False, lod=0):
    w = Wall(m, pieces, p0, p1, lod)
    w.g = rules.get('ground_at')
    w.merge = rules.get('far_merge', False)
    L = w.L
    top = z0 + sum(f['h'] for f in floors)
    for a, c, *z in rules.get('keep_clear') or []:
        w.open('kept', a, c, *(z or (z0, top)))
    margin = rules.get('margin', .5)
    result = dict(openings=w.openings, columns=[], top=top, length=L, margin=margin)
    if L < .02 or top - z0 < .02:
        return result
    turns = rules.get('turns', (math.pi / 2, math.pi / 2))
    w.quad(0, L, z0, top, 0, rules.get('slot', 'clapboard'), rules.get('color', '#dcdccf'))

    base = parse_band(rules.get('base'), ('stone', '#8a857c', .4))
    belt = parse_band(rules.get('belt'), ('paint', 'trim', .2))
    cor = parse_cornice(rules.get('cornice'))
    if cor:
        cor['height'] = min(cor['height'], floors[-1]['h'] * .35)
    cb = rules.get('corner_boards')
    cb = (.14 if cb is True else float(cb)) if cb else 0.
    if cb:
        margin = max(margin, cb + .02)
    result['margin'] = margin
    lo_u, hi_u = margin, L - margin

    # clear height of each floor
    zones, z = [], z0
    for i, f in enumerate(floors):
        lo = z + (base[2] if base and i == 0 else belt[2] / 2 if belt and i else 0) + .02
        hi = z + f['h'] - (cor['height'] + cor['drop'] if cor and i == len(floors) - 1 else
                           belt[2] / 2 if belt and i < len(floors) - 1 else 0) - .02
        zones.append((z, lo, hi))
        z += f['h']

    ground = rules.get('ground') or floors[0].get('use')
    if ground not in ('storefront', 'garage', 'door', 'blank'):
        ground = 'same'
    narrow = L < 1.6
    rhythm = rules.get('rhythm', 'even')
    spec = window_spec(rules)
    want_door = not narrow and (ground == 'door' or (front and bool(rules.get('door')) and ground != 'blank'))
    at = rules.get('door_at', 'centre')
    at = .5 if at == 'centre' else float(at)

    # ---- columns
    if narrow:
        cols, k, sx, gh = [], 0, 1., 0.
        if spec and rng.random() < .5 and hi_u - lo_u >= 2 * spec['info']['half'] * .85:
            sx = .85
            cols, k, gh = [L / 2], 1, spec['info']['half'] * sx
    else:
        odd = want_door and ground in ('same', 'door') and abs(at - .5) < .01
        cols, k, sx, gh = columns(w, rules, spec, lo_u, hi_u, rhythm, odd, rng)
    blank = 0 if front else rules.get('blank', 0)
    if blank and cols:
        keep = [rng.random() >= blank for _ in cols]
        if rhythm == 'symmetric':
            keep = [keep[min(i, len(cols) - 1 - i)] for i in range(len(cols))]
        cols = [c for c, q in zip(cols, keep) if q]
    result['columns'] = cols

    # ---- shutters: as wide as the columns and the margins allow
    sw = 0.
    if rules.get('shutters') and cols and spec and k <= 2 and rhythm != 'ribbon' and not narrow:
        room = min(min(c - lo_u, hi_u - c) for c in cols) - gh - .01
        if len(cols) > 1:
            room = min(room, (min(b - a for a, b in zip(cols, cols[1:])) - 2 * gh - .02 - GAP) / 2)
        sw = min(room, .46, spec['info']['w'] * sx * .5)
        sw = sw if sw >= .24 else 0.

    # ---- door (first, so windows make way for it)
    door = None
    zd = z0
    if want_door and ground != 'storefront':
        d = door_spec(rules, z0, zones[0][2], hi_u - lo_u)
        if d:
            u = at * L
            gcols = cols if ground == 'same' else []
            if gcols:                                    # line it up with a column
                u = min(gcols, key=lambda c: abs(c - at * L))
            u = clamp(u, lo_u + d['half'], hi_u - d['half'])
            if rules.get('raise_door') and ground != 'garage':
                # the yard is over the floor all along: the door stands at ground level, on its own landing inside
                steps = int((hi_u - lo_u - 2 * d['half']) / .25)          # not k: that is the windows per column
                xs = [u] + [lo_u + d['half'] + .25 * i for i in range(steps + 1)]
                low = min(w.ground(x - d['half'], x + d['half']) for x in xs)
                u = min((x for x in xs if w.ground(x - d['half'], x + d['half']) <= low + .15), key=lambda x: abs(x - u))
                zd = max(z0, w.ground(u - d['half'], u + d['half']) + .14)
                d = door_spec(rules, zd, zones[0][2], hi_u - lo_u) if zd - z0 <= RAISE else None
        if d:
            buried = lambda x: w.ground(x - d['half'], x + d['half']) > zd + .06
            if ground != 'garage' and buried(u):         # slide the door to where the yard is below its sill
                steps = int((hi_u - lo_u - 2 * d['half']) / .25)
                free = [x for x in (lo_u + d['half'] + .25 * i for i in range(steps + 1)) if not buried(x)]
                if free:
                    u = min(free, key=lambda x: abs(x - u))
                else:
                    d = None
        if d:
            door = dict(d, u=u)
            if ground != 'garage':
                w.open('door', u - d['half'], u + d['half'], zd, d['top'], 0,
                       cols.index(u) if u in cols else -1)
                paint_door(w, d['name'], u, zd, d['sx'], d['sz'], d['w'], d['h'])

    # ---- ground floors with their own layout
    if ground == 'storefront' and not narrow:
        storefront(w, rules, z0, lo_u, hi_u, zones[0][2], want_door, at * L)
    elif ground == 'garage' and not narrow:
        if door:                                         # man door at one end, garages beside it
            d = door
            u = lo_u + d['half'] if at <= .5 else hi_u - d['half']
            if w.ground(u - d['half'], u + d['half']) <= z0 + .06:
                w.open('door', u - d['half'], u + d['half'], z0, d['top'], 0)
                paint_door(w, d['name'], u, z0, d['sx'], d['sz'], d['w'], d['h'])
            a, b = (u + d['half'] + .25, hi_u) if at <= .5 else (lo_u, u - d['half'] - .25)
        else:
            a, b = lo_u, hi_u
        garage(w, rules, z0, a, b, zones[0][2], rng)

    # ---- windows
    for i, f in enumerate(floors):
        use = f.get('use')
        if use in ('blank', 'storefront', 'garage', 'door') or (i == 0 and ground != 'same'):
            continue
        fb, lo, hi = zones[i]
        if not cols:
            break
        sz = .85 if use == 'attic' else spec['sz'] * f.get('small', 1)
        fit = fit_height(spec['info'], sz, fb + f.get('sill', .8), lo, hi)
        if not fit:
            continue
        zs, sz = fit
        info = spec['info']
        za, zb = zs + info['z0'] * sz, zs + info['z1'] * sz
        hw = gh + (.01 + sw if sw else 0)
        pending = []
        for j, c in enumerate(cols):
            if not w.clear(c - hw - GAP + .001, c + hw + GAP - .001, za - .02, zb + .02):
                if not w.clear(c - gh - GAP + .001, c + gh + GAP - .001, za - .02, zb + .02):
                    if rhythm == 'ribbon' and k > 1:     # the band stops either side of the door
                        uh = info['half'] * sx
                        for q in range(k):
                            u = c + (q - (k - 1) / 2) * (2 * uh + .004)
                            if w.clear(u - uh - GAP, u + uh + GAP, za - .02, zb + .02):
                                pending.append((u, uh))
                    continue                             # a door or its frame is in the way
                shut = 0.
            else:
                shut = sw
            half = gh + (.01 + shut if shut else 0)
            if w.ground(c - half, c + half) > za - .08:  # never a window below the ground line
                continue
            w.open('window', c - half, c + half, za, zb, i, j)
            paint_window(w, spec, c, zs, sx, sz, k)
            if shut and not w.lod:
                h = info['h'] * sz
                for a in (c - gh - .01 - shut, c + gh + .01):
                    w.quad(a, a + shut, zs, zs + h, SHUT, 'wood', 'accent')
        for u, uh in pending:
            if w.ground(u - uh, u + uh) > za - .08:
                continue
            w.open('window', u - uh, u + uh, za, zb, i, 0)
            paint_window(w, spec, u, zs, sx, sz, 1)

    if lod:
        return result

    # ---- base, belts, boards, pilasters, cornice
    foot = z0 + (base[2] if base else 0)
    head = top - (cor['height'] + cor['drop'] if cor else 0)
    pil = rules.get('pilasters') if not narrow else None
    boards = min(cb, margin - .01) if cb else 0
    pw = .34
    if pil and margin >= pw + .02:
        boards = pw
    if boards < .04 or L <= 2 * boards + .05:
        boards = 0
    ends = [a for a, t in zip((0., L - boards), turns)        # boards belong to outward corners only
            if boards and t > .3 and w.clear(a, a + boards, foot, head)]
    if base:
        w.course(z0, z0 + base[2], BASE, base[0], base[1], turns, bottom=False)
    if belt:                                             # courses butt against the corner boards
        stops = [dict(kind='board', u0=a, u1=a + boards, z0=foot, z1=head) for a in ends]
        w.openings += stops
        for fb, _, _ in zones[1:]:
            w.course(fb - belt[2] / 2, fb + belt[2] / 2, BELT, belt[0], belt[1], turns)
        del w.openings[len(w.openings) - len(stops):]
    for a in ends:
        o = PILASTER if pil and boards > .3 else BOARD
        w.strip(a, a + boards, foot, head, o, 'paint', 'trim', turns, top=not cor or cor['drop'] > 0, bottom=False)
    if pil:
        every = 1 if pil is True else max(1, int(pil))
        for c in [(a + b) / 2 for a, b in zip(cols, cols[1:])][every - 1::every]:
            if w.clear(c - pw / 2 - .02, c + pw / 2 + .02, foot, head):
                w.strip(c - pw / 2, c + pw / 2, foot, head, PILASTER, 'paint', 'trim', turns, top=not cor or cor['drop'] > 0, bottom=False)
    if cor:
        P, H, col = cor['projection'], cor['height'], cor['color']
        crown = top - cor['drop']
        zf, zc = crown - H, crown - H * .5
        zk = crown - H * .2
        w.strip(0, L, zf, zc, FRIEZE, 'paint', col, turns, top=False)
        w.strip(0, L, zc, zk, max(P * .7, FRIEZE + .02), 'paint', col, turns, top=False)
        w.strip(0, L, zk, crown, max(P, FRIEZE + .035), 'paint', col, turns)
        every = cor['brackets']
        if every and P > .15:
            n = int((L - .3) / every) + 1
            bh = min(.22, H * .45)
            for j in range(max(n, 0)):
                u = L / 2 + (j - (n - 1) / 2) * every
                a, b, o0, o1 = u - .05, u + .05, FRIEZE, P * .62
                P_, za = w.pt, zc - bh
                m.poly([P_(a, za + bh * .5, o1), P_(b, za + bh * .5, o1), P_(b, zc, o1), P_(a, zc, o1)], 'paint', col)
                m.poly([P_(a, za, o0), P_(b, za, o0), P_(b, za + bh * .5, o1), P_(a, za + bh * .5, o1)], 'paint', col)
                m.poly([P_(a, za, o0), P_(a, za + bh * .5, o1), P_(a, zc, o1), P_(a, zc, o0)], 'paint', col)
                m.poly([P_(b, za, o0), P_(b, zc, o0), P_(b, zc, o1), P_(b, za + bh * .5, o1)], 'paint', col)
    return result


# ---- gables -------------------------------------------------------------------

def gable_window(m, pieces, p0, p1, z0, peak_z, rules, lod=0):
    w = Wall(m, pieces, p0, p1, lod)
    L, rise = w.L, peak_z - z0
    result = dict(openings=w.openings, length=L, top=peak_z)
    spec = window_spec(rules, 'attic_window', 'attic_size')
    if spec is None or L < 1.6 or rise < 1.0:
        return result
    info = spec['info']
    margin = rules.get('margin', .5)
    roof = lambda u: z0 + rise * (1 - abs(u - L / 2) / (L / 2))          # underside of the rake
    sill = z0 + rules.get('attic_sill', .35)
    two = [L / 2 - L * .13, L / 2 + L * .13] if L >= 9 and rise >= 2.8 else None
    for centres in filter(None, (two, [L / 2])):
        for s in (1., .925, .85):
            sx = sz = s
            half = info['half'] * sx
            zs = max(sill, z0 + .08 - info['z0'] * sz)
            za, zb = zs + info['z0'] * sz, zs + info['z1'] * sz
            if all(c - half >= margin and c + half <= L - margin and
                   zb <= min(roof(c - half), roof(c + half)) - .1 for c in centres) and \
               (len(centres) == 1 or centres[1] - centres[0] >= 2 * half + GAP):
                for j, c in enumerate(centres):
                    w.open('window', c - half, c + half, za, zb, -1, j)
                    paint_window(w, spec, c, zs, sx, sz, 1)
                return result
    return result
