"""Victorian and Italianate. Gable front with ell, cross gable, two-storey bay, full or wrap porch with turned posts and
spindle frieze, tall two-over-two windows, shingled gable tops, muted body colours. Italianate (by STYLE): lower roof,
deep bracketed cornice, paired doors."""
import os, math, importlib.util
import numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union
from compile import ccw, parts, clamp, edges
from mesh import Mesh
from roofs import roof

_s = importlib.util.spec_from_file_location('farm_shared', os.path.join(os.path.dirname(__file__), 'farmhouse.py'))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)


def pt(b, u, v):
    return tuple(b.along * u + b.front_n * v)


def quad(b, uv):
    return ccw(Polygon([pt(b, u, v) for u, v in uv]))


def clear(b, ring, masses, least=.4):
    q = Polygon(ring)
    taken = [Polygon(m['ring']) for m in masses[1:]] + [Polygon(p) for p in b.porches + b.decks]
    return all(q.intersection(t).area < least for t in taken)


def design(b, rng):
    italian = b.style == 'Italianate'
    b.found = round(rng.uniform(.55, .7), 2)
    stories = b.storeys(2)
    stories = 2.0 if stories < 2 else min(stories, 2.5)
    wall, gable, scheme = rng.choice([
        ('#8e9678', '#6f5a4a', 10), ('#b39a68', '#7b4a3c', 10), ('#8a5b4d', '#a08f6e', 3), ('#66798a', '#4f5f6e', 1),
        ('#c5b794', '#7d8468', 4), ('#7c6870', '#5d5058', 0), ('#97a4a0', '#657a76', 9), ('#e4e2da', '#a9ab9c', 6)])
    walls = dict(window='win_dh_2x2', win_size=(.9, 1.78), bay=rng.uniform(2.5, 2.9), margin=.5, corner_boards=.17,
                 rhythm='even', attic_window=rng.choice(['win_dh_2x2', 'win_round']), attic_size=None)
    if walls['attic_window'] == 'win_dh_2x2':
        walls.pop('attic_size')
        walls.pop('attic_window')
    front = dict(rhythm='symmetric', bay=rng.uniform(2.0, 2.4))
    if italian:
        walls['cornice'] = dict(projection=.24, height=.3, brackets=1.0, drop=.12)
    barn = F.barn_finish(rng) if rng.random() < .4 else None
    pitch = 30 if italian else 40
    masses, info = F.farm_masses(b, rng, stories, pitch, walls, front, .55, barn, overhang=.45 if italian else .35)
    main = masses[0]
    if italian:
        main['roof']['pitch'] = min(main['roof']['pitch'], 32)
        if main['roof']['pitch'] < 30:
            main['roof']['pitch'] = 30
    u0, u1, v0, v1 = F.extent(b, main['ring'])
    left = info['left']
    shingled = [(main, tuple(b.front_n))]
    side = -1 if left else 1                                        # free side: away from the wing
    if info['wing']:
        side = -1 if left else 1
    edge = u0 if side < 0 else u1
    full = Polygon(main['ring']).area / max(1, (u1 - u0) * (v1 - v0)) > .85
    wrap = full and not b.porches and rng.random() < .45
    dep = rng.uniform(1.9, 2.3)
    if wrap:                                                        # porch turns the corner on the free side
        e = edge + side * dep
        other = u1 if side < 0 else u0
        b.porches = [quad(b, [(other, v1), (e, v1), (e, v1 + dep), (other, v1 + dep)]),
                     quad(b, [(edge, v1 - 3.6), (e, v1 - 3.6), (e, v1), (edge, v1)])]
    # cross gable: a shallow pavilion on one side, running back to the ridge
    depth, width = v1 - v0, u1 - u0
    cross_side = -side if wrap else side
    cedge = u0 if cross_side < 0 else u1
    blocked = info['wing'] is not None and ((cross_side < 0) != left)
    if full and depth >= 7.5 and not blocked and width >= 5.5:
        vc = v1 - depth * .55
        a, c = cedge + cross_side * .8, (u0 + u1) / 2
        ring = quad(b, [(c, vc - 1.8), (a, vc - 1.8), (a, vc + 1.8), (c, vc + 1.8)])
        if clear(b, ring, masses):
            x = b.mass(ring, stories, 'gable', pitch + 4, (pitch, pitch + 6), walls=walls, sill=.55, overhang=.3,
                       eave=main['eave'])
            x['roof']['axis'] = tuple(b.along)
            masses.append(x)
            shingled.append((x, tuple(b.along * cross_side)))
    # two-storey (or one) canted bay: on the other side near the front
    bay_side = -cross_side
    bedge = u0 if bay_side < 0 else u1
    blocked = info['wing'] is not None and ((bay_side < 0) != left)
    if full and depth >= 6 and not blocked:
        vc = v1 - (5.3 if wrap and bay_side == side else 2.3)
        out = bedge + bay_side * .75
        ring = quad(b, [(bedge - bay_side * .05, vc - 1.5), (out, vc - .8), (out, vc + .8), (bedge - bay_side * .05, vc + 1.5)])
        if vc - 1.5 > v0 and clear(b, ring, masses):
            tall = rng.random() < .5
            floors = [dict(f) for f in main['floors'][:2 if tall else 1]]
            eave = main['z0'] + sum(f['h'] for f in floors)
            eave = min(eave, main['eave'] - .15)
            floors[-1]['h'] = eave - main['z0'] - sum(f['h'] for f in floors[:-1])
            masses.append(dict(ring=ring, floors=floors, z0=main['z0'], eave=eave, front={}, frieze=True,
                               walls=dict(walls, margin=.04, bay=1.6, rhythm='even', win_size=(.75, 1.7), shutters=False,
                                          corner_boards=.1, cornice=(.12, .22, .5 if italian else 0, 'trim', .06)),
                               roof=dict(kind='hip', pitch=28, overhang=.18)))

    # shingled gable tops: traced from the roof itself, so the sheet can never stand proud of it
    def traced(tops, M, nd):
        nd = np.array(nd)
        R = dict(M['roof'])
        kind, p_, over = R.pop('kind'), R.pop('pitch'), R.pop('overhang')
        z_at = roof(Mesh(), M['ring'], kind, M['eave'], p_, over, **R)['z_at']
        front_most = (np.array(M['ring']) @ nd).max()
        for _, a, c, L, n in edges(M['ring']):
            if n @ nd < .99 or L < 2.4 or (a + c) / 2 @ nd < front_most - .3:
                continue
            ts = np.linspace(.03, .97, 25)
            z = [z_at(*(a + (c - a) * t - n * .06)) for t in ts]
            if None in z or max(z) - M['eave'] < 1.2 or max(z) < max(z[0], z[-1]) + .7:
                continue
            u = (c - a) / L
            if any(n @ n_ > .99 and abs((a_ - a) @ n) < .05 and max((a_ - a) @ u, (c_ - a) @ u) > .05
                   and min((a_ - a) @ u, (c_ - a) @ u) < L - .05 for a_, c_, n_, *_ in tops):
                continue                                    # two masses share this gable: one sheet is enough
            tops.append((a, c, n, M['eave'] + .1, ts, z))
    shingle = rng.random() < (.25 if italian else .85)

    def shell(m, lod):
        if not shingle:
            return
        # traced now, from the masses as they are finally roofed (the measured roof replaces the guess after design)
        tops = []
        for M in D['masses']:
            front = M['roof'].get('kind') in ('gable', 'gambrel', 'saltbox')
            ax = np.array(M['roof'].get('axis', tuple(b.front_n)), float)
            for _, nd in shingled:
                if front and abs(float(ax @ np.array(nd))) > .8 * np.linalg.norm(ax):
                    traced(tops, M, nd)
        for a, c, n, z0, ts, z in tops:
            at = lambda t, h: (*(a + (c - a) * t + n * .0042), h)
            for i in range(len(ts) - 1):                            # strips between the eave line and the rake
                h0, h1 = z[i] - .2, z[i + 1] - .2
                if min(h0, h1) > z0 + .02:
                    m.poly([at(ts[i], z0), at(ts[i + 1], z0), at(ts[i + 1], h1), at(ts[i], h0)], 'wall_shingle', gable)

    porch = dict(post='post_turned', rail='rail_straight', pitch=13, frieze='frieze_spindle' if not italian else None,
                 add=(99 if rng.random() < .65 else 3.2, dep))
    a, c, n = F.front_wall(b, main['ring'])
    extras = [dict(kit='electric_meter', edge='side', near=.9), dict(kit='bulkhead_door', edge='back', near=.7),
              dict(kit='gas_meter', edge='side', near=.8), dict(kit='ac_condenser', edge='back', near=.2)]
    chimneys = [dict(kit='chimney_brick', at=.3, side=.25)]
    if rng.random() < .5:
        chimneys.append(dict(kit='chimney_brick', at=.75, side=-.25))
    D = dict(scheme=scheme, masses=masses, wall=('clapboard', wall), shell=shell,
                roof=('roof_slate', '#55565c') if rng.random() < .4 else
                     ('roof_asphalt', rng.choice(['#4a4a4c', '#57504a', '#6b625a'])),
                foundation=('brick', '#7d5448') if rng.random() < .4 else ('stone', '#7f7a70'),
                door='door_double_vic' if italian or rng.random() < .4 else 'door_half_glass',
                door_at=.27 if left else .73, back_door='door_half_glass', garage=None, porch=porch,
                stoop='steps_wood_5', chimneys=chimneys, extras=extras)
    return D
