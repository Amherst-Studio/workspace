"""60 random walls and rule sets against the promises of engine/walls.py. ./run.sh py engine/test_walls.py"""
import os, sys, math, random, time
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [G + '/lib', G + '/engine']
import numpy as np
from mesh import Mesh, save, SLOTS
from check import check
import walls
from walls import facade, gable_window

E = 1e-3
TMP = G + '/out/tmp/walls'
DOORS = sorted(f[:-4] for f in os.listdir(G + '/out/kit') if f.startswith('door_') and f.endswith('.npz'))
WINDOWS = sorted(f[:-4] for f in os.listdir(G + '/out/kit') if f.startswith('win_') and f.endswith('.npz'))


def bbox(name):
    """Footprint of a kit piece read straight from its npz, independently of walls.py."""
    z = np.load(f'{G}/out/kit/{name}.npz')
    P = np.concatenate([z[k] for k in z.files if k.startswith('pos')])
    return P[:, 0].min(), P[:, 0].max(), min(P[:, 2].min(), 0), P[:, 2].max()


def boxes(pieces, p0, p1):
    d = np.subtract(p1, p0).astype(float)
    d /= np.linalg.norm(d)
    out = []
    for name, x, y, z, yaw, sx, sz in pieces:
        assert .85 - E <= sx <= 1.15 + E and .85 - E <= sz <= 1.15 + E, f'{name} scaled {sx} {sz}'
        # yaw 0 faces -Y: the piece must face out of the wall, and sit on it
        assert np.allclose([math.sin(yaw), -math.cos(yaw)], [d[1], -d[0]], atol=1e-3), 'piece faces the wrong way'
        rel = np.subtract((x, y), p0)
        assert abs(rel[0] * d[1] - rel[1] * d[0]) < E, 'piece off the wall'
        u = rel @ d
        a, b, c, e = bbox(name)
        out.append((u + a * sx, u + b * sx, z + c * sz, z + e * sz, u, z, name))
    return out


def overlap(a, b, pad=0.):
    return a[0] < b[1] + pad - E and b[0] < a[1] + pad - E and a[2] < b[3] - E and b[2] < a[3] - E


def verify(m, pieces, info, p0, p1, z0, floors, rules, front):
    L = info['length']
    mg = info['margin']
    assert mg >= rules.get('margin', .5) - E
    lines = [z0]
    for f in floors:
        lines.append(lines[-1] + f['h'])
    ops = [(o['u0'], o['u1'], o['z0'], o['z1'], o) for o in info['openings']]
    for a in ops:
        o = a[4]
        assert a[0] >= mg - E and a[1] <= L - mg + E, f"{o['kind']} {a[0]:.3f}..{a[1]:.3f} inside margin {mg} of L {L:.3f}"
        assert any(lines[i] - E <= a[2] and a[3] <= lines[i + 1] + E for i in range(len(floors))), f"{o['kind']} crosses a floor line"
    for i, a in enumerate(ops):
        for b in ops[i + 1:]:
            assert not overlap(a, b), f"{a[4]['kind']} overlaps {b[4]['kind']}"
    # windows line up: one u per column
    cols = {}
    for a in ops:
        if a[4]['kind'] == 'window' and rules.get('rhythm') != 'ribbon':
            cols.setdefault(a[4]['col'], []).append((a[0] + a[1]) / 2)
    for c, us in cols.items():
        assert max(us) - min(us) < E, f'column {c} not vertical {us}'
    if L < 1.6:
        assert len(pieces) <= 1 and len(ops) <= 1, f'narrow wall has {len(ops)} openings'
    # the kit pieces themselves
    bx = boxes(pieces, p0, p1)
    for i, a in enumerate(bx):
        assert a[0] >= mg - E and a[1] <= L - mg + E, f'{a[6]} piece {a[0]:.3f}..{a[1]:.3f} past margin {mg}, L {L:.3f}'
        door = a[6].startswith(('door', 'garage'))
        assert any(lines[k] - (.3 if door else E) <= a[2] and a[3] <= lines[k + 1] + E for k in range(len(floors))), f'{a[6]} piece crosses a floor line'
        for b in bx[i + 1:]:
            assert not overlap(a, b), f'pieces {a[6]} and {b[6]} overlap at u {a[4]:.2f} {b[4]:.2f}'
        assert any(o[0] - E <= a[0] and a[1] <= o[1] + E and o[2] - E <= a[2] + (.3 if door else 0) and a[3] <= o[3] + E for o in ops), f'{a[6]} piece outside its painted opening'
    # painted glass stays off the corners
    d = np.subtract(p1, p0) / L
    for idx, slot, col, sm in m.f:
        if slot == 'glass':
            u = [(np.subtract(m.v[i][:2], p0)) @ d for i in idx]
            assert min(u) >= mg - E and max(u) <= L - mg + E, 'glass crosses the margin'


def mesh_check(m, name):
    path = f'{TMP}/{name}.npz'
    save(path, [m], dict(name=name, kind='shell'))
    _, bad, warn, T = check(path)
    os.remove(path)
    assert not bad and not warn, f'{name}: {bad} {warn}'


def random_case(r):
    L = r.choice([r.uniform(.4, 1.6), r.uniform(1.6, 5), r.uniform(5, 14), r.uniform(5, 14), r.uniform(14, 45)])
    a = r.uniform(0, 2 * math.pi)
    p0 = (r.uniform(-20, 20), r.uniform(-20, 20))
    p1 = (p0[0] + L * math.cos(a), p0[1] + L * math.sin(a))
    campus = r.random() < .3
    floors = [dict(h=r.uniform(3.6, 4.2) if campus else r.uniform(2.5, 2.9), sill=r.uniform(.4, 1.1), use='living')
              for _ in range(r.randint(1, 4))]
    if len(floors) > 2 and r.random() < .2:
        floors[-1]['use'] = 'attic'
    rules = dict(slot=r.choice(['clapboard', 'brick', 'stucco']), color=r.choice(['#dcdccf', '#7d3b2e']),
                 margin=r.choice([.25, .5, .7, 1.2]), bay=r.uniform(1.4, 4.5),
                 rhythm=r.choice(['even', 'symmetric', 'paired', 'ribbon', 'random_offset']),
                 window=r.choice(WINDOWS + ['win_not_made_yet']),
                 win_size=r.choice([None, (.9, 1.4), (.75, 1.2), (1.1, 2.0), (2.4, 1.4)]),
                 shutters=r.random() < .4, ground=r.choice(['same', 'same', 'storefront', 'garage', 'door', 'blank']),
                 door=r.choice(DOORS + ['door_not_made_yet', None]), door_at=r.choice(['centre', 'centre', .15, .7]),
                 base=r.choice([None, ('stone', '#8a857c', .35), ('concrete', '#9b988f', .9)]),
                 belt=r.choice([None, True, ('stone', '#c9c3b4', .3)]),
                 cornice=r.choice([None, True, (.45, .6, 1.2), (.2, .3, 0), (.2, .3, 0, 'trim', .15)]),
                 pilasters=r.choice([None, None, True, 2]), blank=r.choice([0, .3, .7]),
                 corner_boards=r.random() < .5,
                 turns=r.choice([(math.pi / 2, math.pi / 2), (0, 0), (math.pi / 2, -math.pi / 2)]))
    return p0, p1, r.uniform(-1, 1), floors, rules, r.random() < .5


def main():
    t = time.time()
    r = random.Random(7)
    count = dict(window=0, door=0, garage=0, shop=0, sign=0)
    fails = []
    for n in range(60):
        p0, p1, z0, floors, rules, front = random_case(r)
        try:
            m, pieces = Mesh(), []
            info = facade(m, pieces, p0, p1, z0, floors, rules, random.Random(n), front)
            verify(m, pieces, info, p0, p1, z0, floors, rules, front)
            mesh_check(m, f'case{n}')
            far, none = Mesh(), []
            i2 = facade(far, none, p0, p1, z0, floors, rules, random.Random(n), front, lod=1)
            key = lambda i: [(o['kind'], round(o['u0'], 3), round(o['z0'], 3)) for o in i['openings']]
            assert not none and key(i2) == key(info), 'far shell has a different layout'
            assert far.tris <= m.tris
            for o in info['openings']:
                count[o['kind']] += 1
        except AssertionError as e:
            fails.append(f'case {n}: {e} | {rules} floors={len(floors)} front={front}')
    # gables
    attic = 0
    for n in range(40):
        L, rise = r.uniform(1, 16), r.uniform(.4, 5)
        m, pieces = Mesh(), []
        rules = dict(margin=r.choice([.2, .5]), win_size=r.choice([None, (.7, 1.0)]))
        info = gable_window(m, pieces, (0, 0), (L, 0), 5., 5. + rise, rules)
        try:
            bx = boxes(pieces, (0, 0), (L, 0))
            for a in bx:
                assert a[0] >= rules['margin'] - E and a[1] <= L - rules['margin'] + E, 'attic window past margin'
                assert a[2] >= 5 and all(a[3] <= 5 + rise * (1 - abs(u - L / 2) / (L / 2)) - .08 for u in a[:2]), 'attic window through the roof'
            for i, a in enumerate(bx):
                assert not any(overlap(a, b) for b in bx[i + 1:])
            attic += len(bx)
        except AssertionError as e:
            fails.append(f'gable {n}: {e} L={L:.2f} rise={rise:.2f}')
    # a whole rectangle: trim of neighbouring walls must meet at the corners without fighting
    ring = [(0, 0), (11, 0), (11, 8), (0, 8)]
    for k, style in enumerate([dict(corner_boards=True, base=True, belt=True, cornice=(.4, .5, 1.)),
                               dict(pilasters=True, margin=.8, base=True, cornice=True, rhythm='symmetric')]):
        m, pieces = Mesh(), []
        for i in range(4):
            facade(m, pieces, ring[i], ring[(i + 1) % 4], 0, [dict(h=2.8, sill=.8, use='living')] * 2,
                   dict(style, door='door_panel'), random.Random(i), front=i == 0)
        try:
            mesh_check(m, f'box{k}')
        except AssertionError as e:
            fails.append(str(e))
    for n, door in enumerate(DOORS + [None]):
        for at in (.2, 'centre'):
            m, pieces = Mesh(), []
            facade(m, pieces, (0, 0), (8, 0), 0, [dict(h=3.8, sill=.8, use='shop')], dict(ground='storefront', door=door, door_at=at),
                   random.Random(n), True)
            try:
                mesh_check(m, f'shop{n}')
            except AssertionError as e:
                fails.append(f'storefront {door} {at}: {e}')
    for f in fails:
        print('FAIL', f)
    print(f'60 walls, 40 gables, 2 boxes; openings {count}, attic windows {attic}; {len(fails)} failed; {time.time() - t:.1f} s')
    sys.exit(bool(fails))


main()
