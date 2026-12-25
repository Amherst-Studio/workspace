"""Multi-unit housing: condos, apartment blocks, duplexes and three-family houses.
The footprint is cut across its long axis into bays of one or two units; bays step back in plan, up and down in
height and change finish. Unit fronts (doors, canopies, balconies, stacked porches) are drawn here: the engine's
walls are left blank on the street face and filled by shell()."""
import math
import numpy as np
from shapely.geometry import Polygon, Point, box as sbox
import walls as W
import period
from compile import ccw, parts, edges, unit, yaw_of, door_steps, wall_segments
import pavement
import largedress as Ld

BRICK = ['#8a5344', '#7f4a3e', '#955d48', '#76493f']
SIDING = ['#c9c3b2', '#b4b9b6', '#d6d0bf', '#a7a08e', '#8e9a9c', '#9aa08c', '#b59f84', '#7d8a94']
SHINGLE = ['#4a4a4c', '#55504c', '#625a52', '#47494e']


def _frame(b):
    """(A, F): unit vector along the long side, unit normal of the long side that faces the street best."""
    r = list(b.poly.minimum_rotated_rectangle.exterior.coords)
    e = [np.subtract(r[1], r[0]), np.subtract(r[2], r[1])]
    A = unit(max(e, key=np.linalg.norm))
    F = np.array([A[1], -A[0]])
    if F @ b.front_n < -.05:
        F = -F
    return np.array([-F[1], F[0]]), F


def _strip(A, F, u0, u1, v1=500.):
    return Polygon([A * u + F * v for u, v in ((u0, -500), (u1, -500), (u1, v1), (u0, v1))])


def _slices(b, A, F, n, step):
    """Cut into n bays; every other one steps back from the front. -> [(ring, bay index, set back)]"""
    U = np.array(b.ring) @ A
    lo, hi = float(U.min()), float(U.max())
    cuts = [lo - 1]
    for i in range(1, n):
        c = lo + (hi - lo) * i / n
        for off in (0, .5, -.5, 1.0, -1.0, 1.5, -1.5):          # keep away from footprint corners
            if np.abs(U - (c + off)).min() > .45:
                c += off
                break
        cuts.append(c)
    cuts.append(hi + 1)
    out = []
    for i, (u0, u1) in enumerate(zip(cuts, cuts[1:])):
        g = b.poly.intersection(_strip(A, F, u0 + (.012 if i else 0), u1))   # 12 mm joint: no shared planes
        back = 0.
        if n > 1 and i % 2 == 1 and not g.is_empty:
            V = np.array(g.convex_hull.exterior.coords) @ F
            if V.max() - V.min() > 7:
                back = step
                g = g.intersection(_strip(A, F, u0, u1, float(V.max()) - step))
        out += [(ccw(q), i, back) for q in parts(g, 6)]
    return out


def _fronts(masses, F):
    """The open wall pieces the engine treats as street fronts (and leaves blank). -> [(mass, p0, p1, L, n)]"""
    return [(q['mass'], q['p0'], q['p1'], q['L'], q['n']) for q in wall_segments(masses)
            if q['under'] is None and not q['hole'] and q['n'] @ F > .7 and q['L'] >= 1.0]


class Face:
    """Drawing on one wall: u along it, o out of it."""
    def __init__(s, m, pieces, a, c, lod):
        s.w = W.Wall(m, pieces, a, c, lod)
        s.m, s.lod, s.pieces = m, lod, pieces
        s.L, s.d, s.n, s.yaw = s.w.L, s.w.d, s.w.n, s.w.yaw

    def pt(s, u, z, o=0.):
        return s.w.pt(u, z, o)

    def box(s, u0, u1, o0, o1, z0, z1, slot='paint', col='trim'):
        if s.lod and (u1 - u0 < 2.0 or z1 - z0 > 1):    # far shell: no posts, stoops or canopy bits
            return
        q = [(u0, o0), (u0, o1), (u1, o1), (u1, o0)]
        P = lambda i, z: s.pt(q[i][0], z, q[i][1])
        def face(v):
            v = [np.array(x, float) for x in v]
            mid = np.mean(v, axis=0)
            cen = np.array(s.pt((u0 + u1) / 2, (z0 + z1) / 2, (o0 + o1) / 2))
            if np.cross(v[1] - v[0], v[2] - v[0]) @ (mid - cen) < 0:
                v = v[::-1]
            s.m.poly([tuple(map(float, x)) for x in v], slot, col)
        face([P(0, z1), P(1, z1), P(2, z1), P(3, z1)])
        face([P(0, z0), P(1, z0), P(2, z0), P(3, z0)])
        for i, j in ((0, 1), (1, 2), (2, 3)):
            face([P(i, z0), P(j, z0), P(j, z1), P(i, z1)])

    def win(s, name, u, z, sx=1., sz=1.):
        spec = W.window_spec(dict(window=name))
        half = spec['info']['half'] * spec['sx'] * sx
        if s.w.ground(u - half, u + half) <= z - .12:            # never a window below the ground line
            W.paint_window(s.w, spec, u, z, sx, sz, 1)

    def door(s, name, u, z):
        if s.w.ground(u - .55, u + .55) <= z + .06:
            W.paint_door(s.w, name, u, z, 1., 1., .91, 2.03)

    def rail(s, u0, o0, u1, o1, z, name):
        if s.lod:
            return
        a, c = np.array(s.pt(u0, z, o0)), np.array(s.pt(u1, z, o1))
        L = float(np.linalg.norm(c - a))
        if L < .5:
            return
        k = max(1, round(L / 1.2))
        yaw = math.atan2(c[1] - a[1], c[0] - a[0])
        for j in range(k):
            p = a + (c - a) * (j + .5) / k
            s.pieces.append([name, round(float(p[0]), 3), round(float(p[1]), 3), round(z, 3), round(yaw, 5),
                             round(L / k / 1.2, 3), 1.0])

    def piece(s, name, u, z, o=0., sx=1., sz=1.):
        if not s.lod:
            x, y, _ = s.pt(u, z, o)
            s.pieces.append([name, round(float(x), 3), round(float(y), 3), round(z, 3), round(s.yaw, 5), sx, sz])

    def steps(s, u, o, z, kit):
        x, y, _ = s.pt(u, z, o)
        door_steps(s.m, s.pieces, s.b, np.array([x, y]), s.n, z, kit, s.lod)

    def clear(s, u0, u1, deep):
        """How far the ground in front of this stretch of wall stays from roads and walks."""
        return pavement.over(s.b.rec['origin'], [s.pt(u, 0, o)[:2] for u, o in ((u0, .02), (u1, .02), (u1, deep), (u0, deep))])


def _balcony(f, u0, u1, z, deep=1.15):
    f.box(u0, u1, .002, deep, z - .18, z, 'concrete', '#a6a298')
    f.rail(u0, deep - .08, u1, deep - .08, z, 'rail_modern')
    f.rail(u0 + .06, 0, u0 + .06, deep - .08, z, 'rail_modern')
    f.rail(u1 - .06, deep - .08, u1 - .06, 0, z, 'rail_modern')


def _canopy(f, u, z, roof_col, kind):
    if f.lod:
        return
    if kind == 'hood':                       # little pitched-looking hood on two brackets
        v = [f.pt(u - .85, z + .28, .01), f.pt(u - .85, z, .85), f.pt(u + .85, z, .85), f.pt(u + .85, z + .28, .01)]
        f.m.poly(v, 'roof_asphalt', roof_col)
        f.m.poly(v[::-1], 'paint', 'trim')
        f.box(u - .85, u + .85, .75, .86, z - .12, z - .008)
        for s in (-.72, .66):
            f.box(u + s, u + s + .07, .002, .55, z - .14, z - .06)
    else:
        f.box(u - .95, u + .95, .002, 1.0, z, z + .14, 'metal', '#565a5e')


def design(b, rng):
    st = b.style or ''
    three = st == 'Three family'
    duplex = st == 'Family Duplex'
    condo = st in ('Res Condo', 'Condominium')
    apart = not (three or duplex or condo)
    b.found = round(rng.uniform(.38, .55), 2)
    A, F = _frame(b)
    U, V = np.array(b.ring) @ A, np.array(b.ring) @ F
    length, depth = float(U.max() - U.min()), float(V.max() - V.min())

    thick = min(depth, 2 * b.half_width)                # real wing depth, not the box round an L or a chevron
    h = b.height if b.height and b.height > 3.2 else None
    if b.stories:
        n = max(1, int(b.stories + .25))
    elif h:
        n = 1 if h < 5.2 else 2 if h < 10.8 else max(3, int((h - 1.5) / 3.1))
    else:
        n = 2
    n = min(n, 9)
    if three:
        n = max(2, min(n, 3))
    flat = (apart and (n >= 3 or thick > 19)) or thick > 22
    if duplex:
        nb = 2 if length > 12.5 else 1
    elif three:
        nb = 1
    else:
        nb = max(1, int(round(length / rng.uniform(8.0, 10.5))))
    slices = _slices(b, A, F, nb, rng.uniform(.7, 1.3) if not duplex else .6) or [(b.ring, 0, 0.)]

    fh = rng.uniform(2.75, 2.95)
    if h:
        half = min(thick, 16) / 2
        rise = .7 if flat else half * math.tan(math.radians(27))
        fh = min(3.3 if apart else 3.0, max(2.55, (h - rise - b.found) / n))
    eave = b.found + n * fh

    brick = rng.choice(BRICK)
    c1, c2, c3 = rng.sample(SIDING, 3)
    roof_col = rng.choice(SHINGLE)
    if apart:
        finish = [('brick', brick), ('clapboard', rng.choice(['#cfc9b8', '#b9bbb4', '#a99f8b']))]
    elif condo:
        finish = [('clapboard', c1), ('clapboard', c2)]
        if rng.random() < .4:
            finish[1] = ('brick', brick)
    else:
        period.spend(rng)
        w = period.siding(b.look)[1]
        finish = [('clapboard', w), ('clapboard', w if three or rng.random() < .5 else c3)]

    side_win = rng.choice(['win_slider', 'win_dh_1x1']) if apart else rng.choice(['win_dh_1x1', 'win_dh_6x1', 'win_dh_2x2'])
    pitch = rng.uniform(23, 29) if not (three or duplex) else rng.uniform(28, 35)
    if h and not flat:
        half = max(2.0, min(thick, 24) / 2)
        pitch = min(36, max(18, math.degrees(math.atan(max(.5, h - eave) / half))))
    masses = []
    for ring, i, back in slices:
        dz = 0. if nb == 1 else (0., -.42, .0, .36)[i % 4] if not flat else (0., -.55, .35, -.3)[i % 4]
        slot, col = finish[1 if back else 0]
        walls = dict(slot=slot, color=col, window=side_win, bay=rng.uniform(2.9, 3.7), margin=.8, rhythm='even',
                     blank=0, corner_boards=.14 if slot == 'clapboard' else None,
                     belt=('stone', '#b9b3a6', .16) if slot == 'brick' and n > 1 else None)
        e = eave + dz
        floors = [dict(h=(e - b.found) / n, sill=.85, use='living') for _ in range(n)]
        roof = dict(kind='flat', parapet=.6 + (.2 if i % 2 else 0), pitch=0, overhang=0) if flat else \
            dict(kind='gable', pitch=pitch, overhang=.28, axis=(float(A[0]), float(A[1])))
        masses.append(dict(ring=ring, floors=floors, z0=b.found, eave=e, walls=walls, front=dict(window=None),
                           frieze=not flat, roof=roof))
    masses_bays = [(s[1], s[2]) for s in slices]

    door = rng.choice(['door_half_glass', 'door_panel'])
    front_win = rng.choice(['win_dh_1x1', 'win_dh_6x1']) if not apart else 'win_dh_1x1'
    wide = rng.choice(['win_dh_pair', 'win_slider', 'win_casement_pair'])
    canopy = 'slab' if apart and flat else 'hood'
    balcony_every = 2 if apart else 3
    mirror0 = rng.random() < .5
    pieces = []

    def unit_front(f, mass, u0, u1, k, idx):
        z0, floors = mass['z0'], mass['floors']
        wd = u1 - u0
        flip = (idx + mirror0) % 2 == 1
        at = lambda t: u1 - t if flip else u0 + t
        du = at(min(1.15, wd / 2))
        rest = wd - 2.1                                     # room beside the door bay
        cu = at(2.1 + rest / 2)
        f.door(door, du, z0)
        _canopy(f, du, z0 + 2.3, roof_col, canopy)
        sill = 1.0 if f.clear(du - .75, du + .75, 1.0) >= .1 else .3
        base = min(z0 - .14, f.b.site.low([f.pt(du + k, 0, sill)[:2] for k in (-.75, .75)]) - .2)
        f.box(du - .75, du + .75, .002, sill, base, z0 - .01, 'concrete', '#99958c')
        f.steps(du, sill, z0 - .01, 'steps_stone_3' if apart else 'steps_wood_3')
        if not f.lod:
            f.piece('sconce', du + (.72 if not flip else -.72), z0 + 1.6)
        ground = wide if rest > 2.4 else front_win if rest > 1.2 else None
        if ground:
            f.win(ground, cu, z0 + .8 if ground.startswith('win_dh') else z0 + 1.0)
        z = z0
        for i, fl in enumerate(floors[1:], 1):
            z += floors[i - 1]['h']
            if wd >= 4.2:
                f.win('win_awning_low', du, z + 1.45)          # bathroom or stair
            if rest > 3.0 and (apart or (condo and k % balcony_every == 0 and i == 1)) and (apart and (i + k) % 3 != 0 or condo):
                bw = min(3.0, rest - .5)
                _balcony(f, cu - bw / 2, cu + bw / 2, z + .04)
                if f.w.ground(cu - .9, cu + .9) <= z + .11:
                    W.paint_door(f.w, 'door_patio', cu, z + .05, 1., 1., 1.8, 2.03)
            elif rest > 3.6:
                f.win(front_win, cu - rest / 4, z + .8)
                f.win(front_win, cu + rest / 4, z + .8)
            elif ground:
                f.win(wide if rest > 2.4 else front_win, cu, z + .8 if rest <= 2.4 else z + .95)

    def porches(f, mass):
        """Three-family: a porch on every floor, stacked, doors behind and windows beside."""
        z0, floors = mass['z0'], mass['floors']
        L = f.L
        pw = min(L, max(3.6, L * rng.uniform(.6, .72))) if L > 6.5 else L
        p0 = .05 if mirror0 else L - pw - .05
        p1 = p0 + pw
        du = p0 + 1.0 if mirror0 else p1 - 1.0
        deep = next((dp for dp in (2.0, 1.7, 1.4, 1.2) if f.clear(p0 - .15, p1 + .15, dp + .2) >= .6), None)
        if deep is None:                                        # the walk is too close: plain doors and windows
            z = z0
            for i, fl in enumerate(floors):
                if i:
                    f.win(front_win, du, z + .75)
                else:
                    f.door(door, du, z)
                    f.steps(du, .02, z, 'steps_wood_3')
                if L > 4:
                    f.win(front_win, L - du, z + .75)
                z += fl['h']
            return
        z = z0
        for i, fl in enumerate(floors):
            top = z + fl['h']
            f.box(p0, p1, .002, deep, z - .2, z - .004)
            f.door(door if i == 0 else 'door_half_glass', du, z)
            if pw > 3.4:
                f.win('win_dh_1x1', p0 + pw * (.68 if mirror0 else .32), z + .75)
            posts = [p0 + .08, p1 - .08] + ([(p0 + p1) / 2] if pw > 5.5 else [])
            for u in posts:
                f.box(u - .075, u + .075, deep - .17, deep - .02, z - .004, top - .2)
            gap = (du - .7, du + .7)
            if i:
                f.rail(p0, deep - .1, p1, deep - .1, z, 'rail_straight')
            else:
                f.rail(p0, deep - .1, gap[0], deep - .1, z, 'rail_straight')
                f.rail(gap[1], deep - .1, p1, deep - .1, z, 'rail_straight')
            f.rail(p0 + .06, 0, p0 + .06, deep - .1, z, 'rail_straight')
            f.rail(p1 - .06, deep - .1, p1 - .06, 0, z, 'rail_straight')
            rest0, rest1 = (p1, L) if mirror0 else (0, p0)          # windows beside the porch
            if rest1 - rest0 > 1.6:
                f.win(front_win, (rest0 + rest1) / 2, z + .75)
                if rest1 - rest0 > 4:
                    f.win('win_dh_1x1', rest0 + .8 if mirror0 else rest1 - .8, z + .75, .85, .85)
            z = top
        v = [f.pt(p0 - .15, z + .12, .01), f.pt(p0 - .15, z - .28, deep + .2),
             f.pt(p1 + .15, z - .28, deep + .2), f.pt(p1 + .15, z + .12, .01)]
        f.m.poly(v, 'roof_asphalt', roof_col)
        f.m.poly(v[::-1], 'paint', 'trim')
        f.box(p0, p1, deep - .2, deep, z - .5, z - .29)
        base = min(-.3, f.b.site.low([f.pt(u, 0, deep)[:2] for u in (p0, du, p1)]) - .2)
        f.box(p0, p1, deep - .05, deep, base, z0 - .2, 'board_batten', 'trim')
        f.steps(du, deep, z0, 'steps_wood_3')

    b.front_n, b.along = F, np.array([-F[1], F[0]])    # the long side is the front, for the engine too
    faces = _fronts(masses, F)

    def shell(m, lod):
        state = rng.getstate()
        rng.seed(b.id)
        k = 0
        out = pieces if not lod else []
        main = max(faces, key=lambda t: t[3]) if faces else None
        for idx, (mi, a, c, L, nrm) in enumerate(sorted(faces, key=lambda t: float(t[1] @ A))):
            f = Face(m, out, a, c, lod)
            f.b = b
            f.w.g = b.site.g
            mass = masses[mi]
            if three and a is main[1]:
                porches(f, mass)
                continue
            if L < 3.4 or three:
                z = mass['z0']
                for fl in mass['floors']:
                    if L > 1.7:
                        f.win(front_win, L / 2, z + .8)
                    z += fl['h']
                continue
            nu = 1 if L < 9.5 else int(round(L / 6.4))
            if duplex and nb == 1 and L >= 8:
                nu = 2
            for j in range(nu):
                unit_front(f, mass, L * j / nu + .15, L * (j + 1) / nu - .15, k, j if nu > 1 else idx)
                k += 1
                if j and not lod:                      # downpipe between units
                    f.piece('downspout_2st' if len(mass['floors']) > 1 else 'downspout_1st', L * j / nu, 0.0,
                            sz=round(min(1.4, max(.7, (mass['eave'] - .1) / (5.2 if len(mass['floors']) > 1 else 2.6))), 3))
        rng.setstate(state)

    units = int(min(6, b.area // 220))
    D = dict(
        scheme=rng.choice([0, 1, 1, 6, 11] if apart else [0, 1, 3, 4, 5, 7, 9]),
        masses=masses, wall=finish[0],
        roof=('roof_membrane', '#5d5e61') if flat else ('roof_asphalt', roof_col),
        foundation=period.foundation(b.look),
        door=None, back_door='service_door' if apart else 'door_half_glass',
        porch=dict(post='post_square', rail='rail_straight', pitch=12),
        rooftop=[('rtu_small', units), ('vent_row', 1), ('exhaust_fan', units // 2)] if flat else None,
        chimneys=[dict(kit='chimney_brick', at=.3)] if (three or duplex) else [],
        downspouts=True, pieces=pieces, shell=shell,
        extras=[dict(kit='electric_meter', edge='side', near=.1), dict(kit='electric_meter', edge='side', near=.3),
                dict(kit='gas_meter', edge='side', near=.7), dict(kit='ac_condenser', edge='back', near=.2),
                dict(kit='ac_condenser', edge='back', near=.6)],
    )
    return Ld.finish(b, D, 'home', stooped=True)
