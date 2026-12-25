"""Dormers the laser scan measured (records/roofs.json `dormers`). Every one is built: the kit dormer where it sits on
the roof, otherwise one made to fit in the shell mesh, its cheeks and roof ending where they meet the roof behind.
A point on a flat roof or against a wall that rises above it was not a dormer and is left off."""
import math
import numpy as np
from shapely.geometry import Polygon, Point
from mesh import Mesh
import walls as W

SHIFTS = (0, .25, -.25, .5, -.5, .75, -.75, 1., -1.)       # metres down (+) or up (-) the slope from the measured spot
TALL = (1.25, 1.1, .95, .8, .65, .55)                          # front wall from the roof to the dormer's eave
HALF = (.75, .62, .52, .45, .38)
GS, T, OV, FY = .75, .09, .10, -.14                        # gable slope, roof thickness, side and front overhang
FIT = sorted(((abs(t) + 2 * (TALL[0] - h) + 2 * (HALF[0] - w), t, h, w) for t in SHIFTS for h in TALL for w in HALF))
KIT_HW, KIT_TOP = .87, 2.07


def top_of(roof):
    return lambda p: roof['z_at'](float(p[0]), float(p[1]))


class Spot:
    """The roof round a measured point: which way it falls, and the dormer's own axes (u across, v up the slope)."""
    def __init__(s, q, roof, measured=None):
        s.q, s.z_at = np.array(q[:2], float), top_of(roof)
        s.measured = s.q if measured is None else measured
        s.ridge = roof['ridge_z']
        z = s.z_at(s.q)
        g = []
        for e in (np.array([1., 0.]), np.array([0., 1.])):
            a, b = s.z_at(s.q + e * .2), s.z_at(s.q - e * .2)
            if a is None and b is None:
                a = b = z
            g.append((a - b) / .4 if a is not None and b is not None else (a - z) / .2 if a is not None else (z - b) / .2)
        g = np.array(g)
        s.m = float(np.linalg.norm(g))
        s.n = -g / s.m if s.m > 1e-6 else np.array([0., -1.])          # downhill
        s.yaw = math.atan2(s.n[0], -s.n[1])
        s.ax = np.array([math.cos(s.yaw), math.sin(s.yaw)])

    def near(s, t):
        """Is a shift of t down the slope still within a metre of where the scan saw it?"""
        return float(np.linalg.norm(s.q + s.n * t - s.measured)) <= 1.02

    def xy(s, u, v, t):
        return s.q + s.ax * u - s.n * (v - t)

    def h(s, u, v, t):
        return s.z_at(s.xy(u, v, t))

    def meet(s, u, t, z0, slope):
        """First v at which the roof at u comes up to the plane z0 + slope * v. None if it never does."""
        lo = 0.
        h = s.h(u, 0, t)
        if h is None or h >= z0:
            return None
        for i in range(1, 56):
            v = i * .1
            h = s.h(u, v, t)
            if h is None:
                return None
            if h >= z0 + slope * v:
                hi = v
                for _ in range(10):
                    mid = (lo + hi) / 2
                    h = s.h(u, mid, t)
                    lo, hi = (mid, hi) if h is None or h < z0 + slope * mid else (lo, mid)
                a, b = s.h(u, 0, t), s.h(u, hi / 2, t)
                if b is None or abs(b - (a + s.h(u, hi, t)) / 2) > .14:       # a crease under it: it would float
                    return None
                return hi
            lo = v
        return None


def spots_round(q, roof):
    """The measured point, and, for a point that sits on a ridge or a crease of the fitted roof (where no one slope
    can be read), points up to a metre from it that lie straight down a slope from it."""
    first = Spot(q, roof)
    yield first
    for r in (.5, .9):
        for k in range(8):
            d = np.array([math.cos(k * math.pi / 4), math.sin(k * math.pi / 4)])
            if first.z_at(q + d * r) is None:
                continue
            s = Spot(q + d * r, roof, first.measured)
            if s.m > .1 and abs(float(s.n @ d)) > .85:
                yield s


def footprint(s, t, hw, back):
    return Polygon([tuple(s.xy(u, v, t)) for u, v in ((-hw, FY), (hw, FY), (hw, back), (-hw, back))])


def kit_fit(s, others, taken, chimneys):
    """The stock gable dormer (kit/dormer_gable.py) if it sits properly within a metre of the spot -> (t, z, poly)."""
    deep = 1.57 / math.tan(math.radians(35))
    for t in SHIFTS:
        if not s.near(t):
            continue
        r = s.h(0, 0, t)
        if r is None:
            continue
        z = r - .03
        if z + KIT_TOP > s.ridge - .15:
            continue
        tests = [(u, 0, -.15, .12, .65) for u in (-.75, 0, .75)]
        tests += [(u, deep / 2, -.15 + .7 * deep / 2, .25, None) for u in (-.75, .75)]
        tests += [(u, deep, 1.42, .2, None) for u in (-.75, .75)]
        tests += [(0, 2.94, 2.07, .25, None)]
        ok = True
        for u, v, dz, under, over in tests:
            h = s.h(u, v, t)
            if h is None or h < z + dz - under or over is not None and h > z + over:
                ok = False
                break
        poly = footprint(s, t, KIT_HW, deep)
        if ok and not blocked(s, t, KIT_HW, deep, z + 1.4, poly, others, taken, chimneys):
            return t, z, poly
    return None


def blocked(s, t, hw, back, high, poly, others, taken, chimneys):
    if any(poly.intersection(q).area > .04 for q in taken):
        return True
    if any(poly.buffer(.1).contains(Point(*c)) for c in chimneys):
        return True
    for u, v in ((-hw, 0), (hw, 0), (0, back / 2), (0, back * .9)):          # a higher wing in the way
        h = s.h(u, v, t)
        for f in others:
            o = f(s.xy(u, v, t))
            if o is not None and h is not None and o > h + .25:
                return True
    return False


def shape(s, kind, t, tall, hw):
    """Heights and back ends of a made-to-fit dormer, or None if it does not fit."""
    zl, zr = s.h(-hw, 0, t), s.h(hw, 0, t)
    if zl is None or zr is None or abs(zl - zr) > .5 or any(s.h(u, FY, t) is None for u in (-hw, 0, hw)):
        return None
    eave = max(zl, zr) + tall
    xe = hw + OV
    if kind == 'gable':
        sl, peak = 0., eave + T + hw * GS
        ze = peak - xe * GS
        ends = [s.meet(-xe, t, ze, 0.), s.meet(0, t, peak, 0.), s.meet(xe, t, ze, 0.)]
        cheek = [s.meet(u, t, eave, 0.) for u in (-hw, hw)]
    else:
        sl = min(.22, max(.02, s.m - .25))
        ends = [s.meet(u, t, eave + T, sl) for u in (-xe, 0, xe)]
        cheek = [s.meet(u, t, eave, sl) for u in (-hw, hw)]
    if None in ends or None in cheek or min(ends + cheek) < .15:
        return None
    high = peak if kind == 'gable' else eave + T + sl * max(ends)
    if high > s.ridge - .15:
        return None
    return dict(eave=eave, sl=sl, zl=zl, zr=zr, ends=ends, cheek=cheek, back=max(ends), high=high)


def draw(m, d, hw, wall, roof_fin, lod):
    """Front wall, two cheeks and the roof, in the dormer's own axes (the front looks -Y, as the kit dormers do)."""
    eave, sl, zl, zr = d['eave'], d['sl'], d['zl'] - .05, d['zr'] - .05
    xe = hw + OV
    gable = len(d['ends']) == 3 and d['sl'] == 0.
    if gable:
        m.poly([(-hw, 0, zl), (hw, 0, zr), (hw, 0, eave), (0, 0, eave + hw * GS), (-hw, 0, eave)], *wall)
    else:
        m.poly([(-hw, 0, zl), (hw, 0, zr), (hw, 0, eave), (-hw, 0, eave)], *wall)
    for side, z, v in ((-1, zl, d['cheek'][0]), (1, zr, d['cheek'][1])):
        p = [(side * hw, 0, z), (side * hw, v + .03, eave + sl * (v + .03)), (side * hw, 0, eave)]
        m.poly(p if side > 0 else p[::-1], *wall)
    ends = d['ends']
    if gable:
        peak = eave + T + hw * GS
        ze = peak - xe * GS
        for side, ve in ((-1, ends[0]), (1, ends[2])):
            fo, fr = (side * xe, FY, ze), (0, FY, peak)
            br, bo = (0, ends[1] + .04, peak), (side * xe, ve + .04, ze)
            top = [fo, fr, br, bo]
            m.poly(top if side < 0 else top[::-1], *roof_fin)
            low = [(x, y, z - T) for x, y, z in top]
            m.poly(low[::-1] if side < 0 else low, 'paint', 'trim')
            rake = [(side * xe, FY, ze - T), (0, FY, peak - T), fr, fo]
            m.poly(rake if side < 0 else rake[::-1], 'paint', 'trim')
            if not lod:
                edge = [(side * xe, bo[1], ze - T), (side * xe, FY, ze - T), fo, bo]
                m.poly(edge if side < 0 else edge[::-1], 'paint', 'trim')
    else:
        z = lambda y: eave + T + sl * y
        a, b = ends[0] + .04, ends[2] + .04
        top = [(-xe, FY, z(FY)), (xe, FY, z(FY)), (xe, b, z(b)), (-xe, a, z(a))]
        m.poly(top, *roof_fin)
        low = [(x, y, h - T) for x, y, h in top]
        m.poly(low[::-1], 'paint', 'trim')
        m.poly([low[0], low[1], top[1], top[0]], 'paint', 'trim')
        if not lod:
            m.poly([low[1], low[2], top[2], top[1]], 'paint', 'trim')
            m.poly([low[3], low[0], top[0], top[3]], 'paint', 'trim')
    if not lod:
        for side, z in ((-1, zl), (1, zr)):                   # corner boards
            m.box(side * (hw - .08), side * (hw + .02), -.02, 0, z, eave - .005, 'paint', 'trim', skip='bd')
        if gable:
            m.box(-hw - .03, hw + .03, -.035, 0, eave - .07, eave - .002, 'paint', 'trim', skip='b')


def window(m, pieces, d, hw, rules, at, yaw, lod):
    """One of the house's own windows, sized to the dormer front."""
    spec = W.window_spec(rules) or W.window_spec(dict(window=W.FALLBACK))
    info = spec['info']
    sill = max(d['zl'], d['zr']) + .14
    room = d['eave'] - .1 - sill
    width = min(.82, 2 * hw - .26)
    sx = min(1.1, width / (2 * info['half']))
    sz = min(1.1, room / (info['h'] + max(0., info['z1'] - info['h'])))
    if room < .25:
        return
    if not lod:
        pieces.append([spec['name'], round(float(at[0]), 3), round(float(at[1]), 3), round(float(sill), 3),
                       round(float(yaw), 5), round(float(sx), 3), round(float(sz), 3)])
    else:
        w, h = info['w'] * sx, info['h'] * sz
        m.poly([(-w / 2, -.02, sill), (w / 2, -.02, sill), (w / 2, -.02, sill + h), (-w / 2, -.02, sill + h)],
               'glass', W.GLASS)


def build(near, far, pieces, points, lidar_parts, masses, roofs, wall, roof_fin):
    """Adds every measured dormer -> log rows [x, y, outcome, detail]; outcome kit / made / flat / wall / same / nofit."""
    log, taken = [], []
    chimneys = [(p[1], p[2]) for p in pieces if p[0].startswith('chimney')]
    for q in points:
        q = np.array(q[:2], float)
        under = [(r['z_at'](*q), i) for i, r in enumerate(roofs)]
        under = [(z, i) for z, i in under if z is not None]
        if not under:
            log.append([*q.tolist(), 'nofit', 'no roof here'])
            continue
        zmax = max(z for z, _ in under)
        cand = [i for z, i in under if z > zmax - .3]                   # only the roof you can see, never one below it
        part = [p for p in lidar_parts if Polygon(p['ring']).buffer(0).contains(Point(*q))]
        if all(roofs[i]['kind_used'] == 'flat' for i in cand) or part and all(p['kind'] == 'flat' for p in part):
            log.append([*q.tolist(), 'flat', ''])
            continue
        if any(o['eave'] > zmax + .3 and Polygon(o['ring']).exterior.distance(Point(*q)) < .5
               for i, o in enumerate(masses) if i not in cand):
            log.append([*q.tolist(), 'wall', ''])
            continue
        if any(t.distance(Point(*q)) < .35 for t in taken):
            log.append([*q.tolist(), 'same', 'inside the dormer already built'])
            continue
        spots = [(s, i) for i in cand if roofs[i]['kind_used'] != 'flat' for s in spots_round(q, roofs[i])]
        spots = [(s, i) for s, i in spots if s.m > .1]
        if not spots:
            log.append([*q.tolist(), 'flat', 'under 6 degrees'])
            continue
        done = None
        for s, i in spots:
            others = [top_of(r) for j, r in enumerate(roofs) if j not in cand]
            fit = kit_fit(s, others, taken, chimneys)
            if fit:
                t, z, poly = fit
                p = s.xy(0, 0, t)
                pieces.append(['dormer_gable', round(float(p[0]), 3), round(float(p[1]), 3), round(float(z), 3),
                               round(s.yaw, 5), 1.0, 1.0])
                taken.append(poly)
                done = [*q.tolist(), 'kit', f't={t}']
                break
        if not done:
            best = None
            for avoid in (chimneys, []):                              # a chimney may rise through, if it must
                for s, i in spots:
                    others = [top_of(r) for j, r in enumerate(roofs) if j not in cand]
                    kinds = ('gable', 'shed') if s.m >= math.tan(math.radians(30)) else ('shed',)
                    for k, kind in enumerate(kinds):
                        for cost, t, tall, hw in FIT:
                            cost += k * .8 + 1.5 * float(np.linalg.norm(s.q - q))
                            if best and cost >= best[0]:
                                break
                            if not s.near(t):
                                continue
                            d = shape(s, kind, t, tall, hw)
                            if not d:
                                continue
                            poly = footprint(s, t, hw + OV, d['back'])
                            if blocked(s, t, hw, d['back'], d['high'], poly, others, taken, avoid):
                                continue
                            best = (cost, s, kind, t, tall, hw, d, poly, i)
                            break
                if best:
                    break
            if best:
                _, s, kind, t, tall, hw, d, poly, i = best
                rules = masses[i]['walls']
                finish = (rules.get('slot', wall[0]), rules.get('color', wall[1]))
                at = s.xy(0, 0, t)
                for m, lod in ((near, 0), (far, 1)):
                    w = Mesh()
                    draw(w, d, hw, finish, roof_fin, lod)
                    if lod:
                        window(w, pieces, d, hw, rules, at, s.yaw, lod)
                    m.add(w, at=(float(at[0]), float(at[1]), 0.), yaw=s.yaw)
                window(None, pieces, d, hw, rules, at, s.yaw, 0)
                taken.append(poly)
                done = [*q.tolist(), 'made', f'{kind} t={t} h={tall} w={2 * hw:.2f}']
        if not done:
            s = spots[0][0]
            done = [*q.tolist(), 'nofit', f'pitch {math.degrees(math.atan(s.m)):.0f}, {s.ridge - zmax:.2f} m below ridge']
        log.append(done)
    return log
