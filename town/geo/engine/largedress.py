"""Last pass over a large building's near shell, after its walls exist:
  clad      a second material on the ground or top storey, cut round everything already on the wall
  fill      no long bare wall: pilasters, joints, louvres, downpipes, service doors, lamps, meters, by building type
  entrances every door whose sill stands above the datum gets a landing, steps down past grade and handrails
A style returns finish(b, D, cls, ...). The game stands a shell up to 1.35 m above the lowest ground round it, so
steps and plinths run to -1.35 and are simply buried where the ground is level. Far shells are not touched."""
import math, random, zlib
import numpy as np
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
from mesh import Mesh
import dressing as Dr
import pavement

LOW = -1.35                       # deepest ground below a shell's datum (Fabric.cs Datum)
DARK, METAL, CONC, STEEL = '#3a3c3f', '#8b8e90', '#9a968d', '#54585a'


def use_class(b):
    """Building type from the record. A guess from the assessor's parcel use wherever there is no building style."""
    u, st = (b.use or '').lower(), (b.rec.get('style') or '')
    if st in ('Warehouse', 'Light Indust', 'Garage/Office', 'Service Shop') or any(
            w in u for w in ('warehouse', 'storage', 'distribution', 'auto repair', 'tanks holding', 'manufactur')):
        return 'industrial'
    if any(w in u for w in ('agricultur', 'crops', 'pasture', 'tobacco', 'farm')):
        return 'farm'
    if st in ('Office Bldg', 'Profess. Bldg', 'Branch Bank', 'Condo Office') or 'office' in u or 'bank' in u:
        return 'office'
    if 'family' in u:
        return 'home'
    return 'hall'


class _Late(dict):
    """compile.lidar_apply splits a mass in two only when a style has no 'shell'. Keep that true for the styles that
    had none: show our wrapper only once porch_geometry has started (it asks for 'porch' just before 'shell')."""
    armed = False

    def get(s, k, d=None):
        if k == 'porch':
            s.armed = True
        if k == 'shell' and not s.armed:
            return s.had
        return dict.get(s, k, d)


def finish(b, D, cls, clad=(), fill=True, basement=False, stooped=False):
    """clad: [(storey 'ground'|'top', slot, colour)]; cls picks the fill set; stooped: the style already draws steps
    down to the datum at its front doors."""
    if b.rec.get('kind') != 'large':
        return D
    D = _Late(D)
    D.had = prev = dict.get(D, 'shell')
    D['stoop'] = None                                   # our flights replace the single stoop piece
    seed = zlib.crc32(b.id.encode())

    def shell(m, lod):
        if prev:
            prev(m, lod)
        if lod:
            return
        import compile as C
        masses = D['masses']
        segs = [s for s in C.wall_segments(masses) if s['under'] is None and s['L'] > .6]
        if basement:
            _basement(m, b, masses, segs)
        if fill:
            _fill(m, b, D, masses, segs, cls, random.Random(seed))
        _entrances(m, b, D, masses, stooped)
        for where, slot, col in clad:
            _clad(m, masses, segs, where, slot, col)

    D['shell'] = shell
    return D


# ------------------------------------------------------------------ what is on a wall already

def _faces(m):
    V = np.array(m.v, float).reshape(-1, 3)
    n = np.array([len(f[0]) for f in m.f])
    start = np.array([f[0][0] for f in m.f])              # poly() appends its corners together
    idx = np.arange(int(n.max()))[None, :]
    P = V[start[:, None] + np.minimum(idx, n[:, None] - 1)]
    return P


def _on_wall(P, s, lo=.0039, hi=1.65):
    """(u0, u1, z0, z1) of everything standing lo..hi proud of segment s."""
    a, L, nn = s['p0'], s['L'], s['n']
    d = (s['p1'] - a) / L
    o = (P[..., 0] - a[0]) * nn[0] + (P[..., 1] - a[1]) * nn[1]
    u = (P[..., 0] - a[0]) * d[0] + (P[..., 1] - a[1]) * d[1]
    u0, u1 = u.min(1), u.max(1)
    k = (o.max(1) > lo) & (o.max(1) < hi) & (o.min(1) > -.02) & (u1 > .03) & (u0 < L - .03)
    return np.column_stack([u0[k], u1[k], P[k, :, 2].min(1), P[k, :, 2].max(1)])


def _frame(m, s, w):
    d = (s['p1'] - s['p0']) / s['L']
    m.add(w, at=(float(s['p0'][0]), float(s['p0'][1]), 0.0), yaw=math.atan2(d[1], d[0]))


# ------------------------------------------------------------------ cladding

def _clad(m, masses, segs, where, slot, col):
    P = _faces(m)
    for s in segs:
        M = masses[s['mass']]
        fl = M['floors']
        if len(fl) < 2 or s['L'] < 2.5:
            continue
        if where == 'ground':
            z0, z1 = M['z0'], M['z0'] + fl[0]['h']
        else:
            z0, z1 = M['eave'] - fl[-1]['h'], M['eave']
        R = _on_wall(P, s)
        R = R[(R[:, 3] > z0 + .01) & (R[:, 2] < z1 - .01) & (R[:, 1] - R[:, 0] > .004)]
        L = s['L']
        cuts = np.unique(np.clip(np.concatenate([[0, L], R[:, 0], R[:, 1]]), 0, L).round(3))
        spans = []                                        # [u0, u1, free z intervals]
        for a, c in zip(cuts, cuts[1:]):
            mid = (a + c) / 2
            z, free = z0, []
            for q0, q1 in sorted((r[2], r[3]) for r in R if r[0] < mid < r[1]):
                if q0 > z + .02:
                    free.append((z, min(q0, z1)))
                z = max(z, q1)
            if z1 > z + .02:
                free.append((z, z1))
            free = [(round(float(x), 3), round(float(y), 3)) for x, y in free if y - x > .02]
            if spans and spans[-1][2] == free and abs(spans[-1][1] - a) < 1e-6:
                spans[-1][1] = c
            else:
                spans.append([a, c, free])
        w = Mesh()
        for a, c, free in spans:
            for x, y in free:
                if c - a > .02:
                    w.poly([(a, -.016, x), (c, -.016, x), (c, -.016, y), (a, -.016, y)], slot, col)
        if w.f:
            _frame(m, s, w)


# ------------------------------------------------------------------ bare walls

def _pilaster(w, x, z0, top, slot, col):
    w.box(x - .3, x + .3, -.13, -.001, z0, top - .5, slot, col, skip='bd')
    w.box(x - .37, x + .37, -.19, -.001, top - .5, top - .34, 'concrete', '#bcb7aa', skip='b')


def _joint(w, x, z0, top, col='#5d5a54'):
    w.box(x - .022, x + .022, -.013, -.011, z0 + .02, top - .06, 'paint', col, skip='blrud')


def _downpipe(w, x, top):
    w.box(x - .06, x + .06, -.17, -.05, 0, top - .55, 'metal', METAL, skip='bd')
    w.box(x - .17, x + .17, -.21, -.002, top - .55, top - .24, 'metal', '#6f7376', skip='b')


def _lamp(w, x, z):
    w.box(x - .2, x + .2, -.2, -.002, z, z + .18, 'metal', DARK, skip='b')


def _meters(w, x, z):
    for i in range(3):
        w.box(x - .55 + i * .4, x - .25 + i * .4, -.14, -.002, z + 1.0, z + 1.45, 'metal', '#a5a9a6', skip='b')
    w.box(x - .6, x + .65, -.1, -.002, z + .72, z + .86, 'metal', '#6f7376', skip='b')
    w.box(x + .5, x + .58, -.09, -.002, 0, z + .72, 'metal', '#6f7376', skip='bud')


def _man_door(w, x, z):
    w.box(x - .56, x + .56, -.011, -.009, z, z + 2.2, 'paint', '#b9b5aa', skip='blrud')
    w.box(x - .475, x + .475, -.017, -.015, z, z + 2.12, 'paint', STEEL, skip='blrud')
    w.box(x - .85, x + .85, -.85, -.002, z + 2.4, z + 2.5, 'metal', DARK, skip='b')


def _blind(w, x, z, col):
    """A bricked panel under a stone head, on a stone sill: the rhythm of a window where none was ever needed."""
    w.box(x - .6, x + .6, -.011, -.009, z + 1.0, z + 2.5, 'brick', col, skip='blrud')
    w.box(x - .72, x + .72, -.09, -.002, z + .88, z + 1.0, 'concrete', '#c4bfb3', skip='b')
    w.box(x - .72, x + .72, -.06, -.002, z + 2.5, z + 2.68, 'concrete', '#c4bfb3', skip='b')


def _dock(w, x, z, top):
    h = min(3.2, top - .7)
    w.box(x - 1.6, x + 1.6, -.013, -.011, .05, h, 'metal_panel', '#8d9194', skip='blrud')
    for i in range(1, int(h / .5)):
        w.box(x - 1.55, x + 1.55, -.03, -.02, i * .5, i * .5 + .03, 'metal', '#6b6f72', skip='blr')
    w.box(x - 1.85, x + 1.85, -.9, -.002, h + .2, h + .3, 'metal', DARK, skip='b')
    for bx in (x - 1.95, x + 1.8):
        w.box(bx, bx + .15, -.55, -.4, -1.3, 1.0, 'paint', '#c9a227', skip='d')


def _shade(hexs, k):
    return '#' + ''.join(f'{max(0, min(255, int(int(hexs[i:i + 2], 16) * k))):02x}' for i in (1, 3, 5))


SETS = dict(                      # what a type of building carries on its bare stretches: front, side, back
    hall=(('pilaster', 'blind'), ('pilaster', 'pipe', 'pilaster', 'louvre'), ('pipe', 'mandoor', 'pilaster', 'meters', 'louvre')),
    office=(('pilaster', 'blind'), ('joint', 'pipe', 'louvre'), ('mandoor', 'joint', 'meters', 'pipe')),
    home=(('pipe', 'blind'), ('pipe', 'louvre'), ('pipe', 'meters', 'mandoor')),
    modern=(('joint', 'lamp'), ('joint', 'louvre', 'joint', 'pipe'), ('pipe', 'mandoor', 'louvre', 'meters', 'joint')),
    industrial=(('joint', 'lamp'), ('joint', 'pipe', 'louvre'), ('dock', 'pipe', 'mandoor', 'meters', 'louvre')),
    retail=(('pilaster', 'lamp'), ('pilaster', 'pipe', 'louvre'), ('mandoor', 'pipe', 'dock', 'meters', 'louvre')),
    farm=(('post', 'hatch'), ('post', 'hatch', 'post'), ('hatch', 'post', 'mandoor')),
    school=(('pilaster', 'lamp'), ('pilaster', 'louvre', 'pipe'), ('mandoor', 'pipe', 'louvre', 'meters', 'pilaster')),
)


def _fill(m, b, D, masses, segs, cls, rng):
    P = _faces(m)
    house = [Polygon(M['ring']) for M in masses]
    porches = [Polygon(p) for p in b.porches]
    pieces = D.get('pieces') or []
    wall = D.get('wall', ('brick', '#8f4a3b'))
    for s in segs:
        M = masses[s['mass']]
        L, top, z0 = s['L'], M['eave'], M['z0']
        if L < 9 or top - z0 < 1.8:
            continue
        a, nn = s['p0'], s['n']
        d = (s['p1'] - a) / L
        R = _on_wall(P, s)
        R = R[(R[:, 1] - R[:, 0] <= 6.0) & (R[:, 2] < z0 + 4.5) & (R[:, 3] > z0 + .2)]
        taken = [(float(x), float(y)) for x, y in R[:, :2]]
        for name, x, y, z, *_ in pieces:
            q = np.array([x, y]) - a
            if -.3 < q @ nn < 1.0 and -.2 < q @ d < L + .2 and z < z0 + 4.5:
                h = 1.8 if name.startswith(('entry', 'dock')) else .7
                taken.append((float(q @ d) - h, float(q @ d) + h))
        taken.sort()
        gaps, end = [], 0.0
        for x, y in taken + [(L, L)]:
            if x - end > 7.8:
                gaps.append((end, x))
            end = max(end, y)
        if not gaps:
            continue
        rules = dict(slot=wall[0], color=wall[1])
        rules.update(M['walls'])
        face = float(nn @ b.front_n)
        kinds = SETS[cls][0 if face > .7 else 2 if face < -.6 else 1]
        i = rng.randrange(len(kinds)) if face > -.6 else 0
        w = Mesh()
        for x0, x1 in gaps:
            n = max(1, int(round((x1 - x0) / 7.0)))
            for j in range(n):
                x = x0 + (x1 - x0) * (j + .5) / n
                if x < 1.0 or x > L - 1.0:
                    continue
                pt = a + d * x + nn * .5
                if any(h.contains(Point(*pt)) for h in house) or any(q.distance(Point(*pt)) < .4 for q in porches):
                    continue
                kind = kinds[i % len(kinds)]
                i += 1
                if max(b.site.g(*(a + d * (x + u) + nn * .3)) for u in (-1.5, 0, 1.5)) > z0 + .3:
                    continue                              # the hill is against this bay: a plain bank wall
                if kind == 'louvre' and top - z0 < 2.9:
                    kind = 'pipe'
                room = min(x - x0, x1 - x, x, L - x)
                if kind == 'dock' and (room < 2.3 or top < 3.6 or pavement.over(
                        b.rec['origin'], [tuple(a + d * (x + u) + nn * v) for u, v in ((-2, .1), (2, .1), (2, 1), (-2, 1))]) < .1):
                    kind = 'louvre'
                if kind == 'post':
                    w.box(x - .09, x + .09, -.07, -.002, z0, top - .15, 'wood', '#5c544a', skip='bd')
                elif kind == 'hatch':
                    h0 = z0 + min(1.3, top - z0 - 1.0)
                    w.box(x - .6, x + .6, -.014, -.012, h0, h0 + .75, 'wood', '#2b251f', skip='blrud')
                    w.box(x - .7, x + .7, -.07, -.002, h0 + .75, h0 + .86, 'wood', '#9a9184', skip='b')
                elif kind == 'pilaster':
                    slot = rules['slot'] if rules['slot'] in ('brick', 'block', 'stone', 'stucco', 'concrete') else 'concrete'
                    _pilaster(w, x, z0, top, slot, _shade(rules['color'], .86))
                elif kind == 'joint':
                    _joint(w, x, z0, top)
                elif kind == 'pipe':
                    _downpipe(w, x, top)
                elif kind == 'louvre':
                    _joint(w, x + 1.0, z0, top)
                    Dr.louvre(w, x - .6, x + .5, z0 + 1.9, min(top - .4, z0 + 2.7), 0)
                elif kind == 'lamp':
                    _lamp(w, x, z0 + min(2.7, top - z0 - .5))
                elif kind == 'meters':
                    _meters(w, x, z0)
                elif kind == 'mandoor' and top - z0 > 2.8 and room > 1.0:
                    _man_door(w, x, z0)
                elif kind == 'blind' and top - z0 > 2.9 and rules['slot'] == 'brick':
                    _blind(w, x, z0, _shade(rules['color'], .78))
                elif kind == 'dock':
                    _dock(w, x, z0, top)
                else:
                    _downpipe(w, x, top)
        if w.f:
            _frame(m, s, w)


def _basement(m, b, masses, segs):
    """Low lights in the plinth of older halls: mostly buried on level ground, they break up the base on a slope."""
    for s in segs:
        if s['L'] < 8 or masses[s['mass']]['z0'] < .4 or s['n'] @ b.front_n < -.6:
            continue
        w = Mesh()
        k = int((s['L'] - 2) / 4.2)
        for j in range(k):
            x = s['L'] / 2 + (j - (k - 1) / 2) * 4.2
            z1 = masses[s['mass']]['z0'] - .12
            d = (s['p1'] - s['p0']) / s['L']
            if max(b.site.g(*(s['p0'] + d * (x + u) + s['n'] * .3)) for u in (-.62, 0, .62)) > z1 - .66:
                continue                                  # it would be in the earth
            w.box(x - .62, x + .62, -.011, -.009, z1 - .62, z1, 'paint', 'trim', skip='blrud')
            w.box(x - .52, x + .52, -.017, -.015, z1 - .54, z1 - .08, 'glass', '#26313a', skip='blrud')
        if w.f:
            _frame(m, s, w)


# ------------------------------------------------------------------ entrances

def _doors(m):
    """Painted doors of the shell: (centre on the wall plane, outward normal, width, sill)."""
    out = []
    for idx, slot, col, _ in m.f:
        kind = 'door' if slot == 'paint' and col in ('door', STEEL) else \
               'dock' if slot == 'metal_panel' and col == '#8d9194' else None
        if not kind:
            continue
        P = np.array([m.v[i] for i in idx])
        n = np.cross(P[1] - P[0], P[2] - P[0])
        if abs(n[2]) > 1e-6 or len(P) != 4:
            continue
        n = n[:2] / np.linalg.norm(n[:2])
        z0 = float(P[:, 2].min())
        w = float(np.linalg.norm(P[:, :2].max(0) - P[:, :2].min(0)))
        if not (.08 < z0 < .9) or w < .5 or P[:, 2].max() - z0 < 1.7:
            continue
        c = P[:, :2].mean(0)
        for o in out:
            if np.hypot(*(o[0] - c)) < 1.2 and abs(o[3] - z0) < .1:       # second leaf or a second face
                o[2] = max(o[2], w)
                break
        else:
            out.append([c, n, w, z0, kind])
    return out


def _flight(w, half, y0, z, run_to=LOW, rail=True):
    """Steps down from height z, starting y0 out from the wall (local frame, -y out)."""
    k = max(0, int(math.ceil((z - run_to) / .19 - .01)))
    rise = (z - run_to) / k if k else 0
    for i in range(1, k + 1):
        top = z - i * rise
        w.box(-half, half, -(y0 + i * .3), -(y0 + (i - 1) * .3), -1.5, max(top, -1.45), 'concrete', CONC, skip='bd')
    if rail and k and z > .25:
        seen = min(k, int(z / rise) + 2)
        for side in (-half + .08, half - .08):
            a = (side, -(y0 - .1), z + .92)
            c = (side, -(y0 + seen * .3), z - seen * rise + .92)
            w.tube(a, c, .028, n=4, slot='metal', color=DARK, caps=False)
            for q in (.04, .96):
                y, zt = a[1] + (c[1] - a[1]) * q, a[2] + (c[2] - a[2]) * q
                w.box(side - .025, side + .025, y - .025, y + .025, zt - 1.1, zt, 'metal', DARK, skip='ud')


def _entrances(m, b, D, masses, stooped=False):
    porches = [Polygon(p) for p in b.porches]
    origin = b.rec['origin']
    done = []
    done_doors = _doors(m)
    for c, n, width, z, kind in done_doors:
        if any(np.hypot(*(c - q)) < 2.0 for q in done):
            continue
        done.append(c)
        t = np.array([-n[1], n[0]])
        wall = c - n * .016
        yaw = math.atan2(n[0], -n[1])
        half = max(.95, width / 2 + .45)
        w = Mesh()

        def clear(y1, hw=half):
            """The ground out to y1 in front of the door stays clear of roads and walks."""
            return pavement.over(origin, [tuple(wall + t * u + n * v) for u, v in ((-hw, .1), (hw, .1), (hw, y1), (-hw, y1))]) >= .1

        near = [p for p in porches if p.distance(Point(*(wall + n * .2))) < .6]
        if near:                                          # the porch is the landing: carry it on down
            p = max(near, key=lambda q: q.area)
            out = max(float((np.array(q) - wall) @ n) for q in p.exterior.coords)
            out = min(out, 6.0)
            if clear(out + 3.5):
                _flight(w, 1.1, out + .9, 0.0, rail=False)
        elif stooped and float(n @ b.front_n) > .7:
            if clear(5.2):
                _flight(w, .7, 1.9, 0.0, rail=False)
        elif kind == 'dock':
            w.box(-half, half, -1.1, -.03, -1.5, z - .004, 'concrete', CONC, skip='bd')
        else:
            canopy = D.get('canopy') == 'entry_portico' and D.get('door_near') is not None \
                and np.hypot(*(np.array(D['door_near']) - c)) < 2.5
            if canopy:
                _flight(w, 1.4, 2.86, 0.0, rail=False)
            elif clear(1.15):
                w.box(-half, half, -1.1, -.03, -1.5, z - .006, 'concrete', CONC, skip='bd')
                if clear(1.1 + 3.4):
                    _flight(w, half - .05, 1.1, z - .006)
                else:                                    # no further than the ground at the datum
                    _flight(w, half - .05, 1.1, z - .006, run_to=0.0 if clear(1.1 + z / .17 * .3) else z - .17)
            else:                                        # a walk at the door: one step, as a house gets
                w.box(-half, half, -.34, -.03, -1.5, z - .006, 'concrete', CONC, skip='bd')
        if w.f:
            m.add(w, at=(float(wall[0]), float(wall[1]), 0.0), yaw=yaw)
    # porches of large buildings stand on a stone base (compile.porch_skirt); one that nothing climbs gets steps
    for p in porches:
        ring = list(p.exterior.coords)[:-1]
        if not p.exterior.is_ccw:
            ring.reverse()
        if any(p.exterior.distance(Point(*q)) < .35 for q in b.site.tops) \
                or any(p.distance(Point(*(c + n * .2))) < .6 for c, n, *_ in done_doors):
            continue
        house = unary_union([Polygon(M['ring']) for M in masses])
        sides = []
        for a, c in zip(ring, ring[1:] + ring[:1]):
            a, c = np.array(a), np.array(c)
            L = float(np.linalg.norm(c - a))
            mid = (a + c) / 2
            if L < 1.2:
                continue
            nn = np.array([c[1] - a[1], a[0] - c[0]]) / L
            if house.distance(Point(*(mid + nn * .4))) < .3:
                continue
            sides.append((float(np.linalg.norm(nn - b.front_n)), -L, mid, nn, L))
        for _, _, mid, nn, L in sorted(sides, key=lambda t: t[:2]):
            z = b.found
            half = min(1.3, L / 2 - .08)
            t = np.array([-nn[1], nn[0]])
            run = max(.3, math.ceil((z - b.site.g(*(mid + nn * .6))) / .19) * .3)
            foot = min(b.site.g(*(mid + nn * run + t * u)) for u in (-half, 0, half))
            run = math.ceil(max(0, z - foot) / .19 - .01) * .3
            if z - foot <= .22:
                break
            if pavement.over(origin, [tuple(mid + t * u + nn * v) for u, v in
                                      ((-half, .05), (half, .05), (half, run), (-half, run))]) < .1:
                continue
            w = Mesh()
            _flight(w, half, 0.0, z, run_to=foot - .02)
            m.add(w, at=(float(mid[0]), float(mid[1]), 0.0), yaw=math.atan2(nn[0], -nn[1]))
            break
