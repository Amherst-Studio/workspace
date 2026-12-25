"""Shops, plazas, supermarkets and big boxes: tenant bays of differing height and material, glass fronts, canopies,
entrance portals, blank sign panels, jointed side walls, docks at the back and rooftop units in rows."""
import math
import numpy as np
from shapely.geometry import Polygon, Point, box as sbox
from shapely.affinity import affine_transform
from mesh import Mesh
from compile import ccw, parts, edges
import dressing as Dr
import largedress as Ld

FIN = [('brick', '#8a5344'), ('brick', '#96705a'), ('stucco', '#c9bea8'), ('stucco', '#b7ab97'), ('stucco', '#d6cfbf'),
       ('block', '#a8a296'), ('brick', '#7d5248'), ('metal_panel', '#8e9193')]
SIGN = ['#4d5a63', '#6b4a3f', '#d8d3c6', '#56605a', '#7a6a55', '#3f4650']
DARK, METAL, CONC = '#3a3c3f', '#8b8e90', '#9a968d'


def design(b, rng):
    b.found = .15
    a, n = b.along, b.front_n
    P = np.array(b.ring)
    u, v = P @ a, P @ n
    U = u.max() - u.min()
    big = b.area > 2200
    H = min(max(b.height or (7.5 if big else 5.2), 5.4), 11.0)
    main_fin = rng.choice(FIN[:6])
    side_fin = main_fin if rng.random() < .5 else ('block', '#a39d91')

    # ---- tenant bays: slices across the street front
    if U < 14:
        cuts = [0, U]
    elif big and rng.random() < .5:
        w = min(16, U * .26)
        c = U * rng.uniform(.35, .65)
        cuts = [0, c - w / 2, c + w / 2, U]
    else:
        k = max(2, min(8, int(round(U / rng.uniform(9, 14)))))
        ws = np.array([rng.uniform(.7, 1.35) for _ in range(k)])
        cuts = [0] + list(np.cumsum(ws) / ws.sum() * U)
    k = len(cuts) - 1
    portal = 1 if k == 3 else rng.randrange(k)
    masses, info = [], []
    prev = None
    for i in range(k):
        u0, u1 = u.min() + cuts[i] - (.001 if i else 1), u.min() + cuts[i + 1] + (1 if i == k - 1 else 0)
        strip = Polygon([tuple(a * s + n * t) for s, t in ((u0, v.min() - 1), (u1, v.min() - 1), (u1, v.max() + 1), (u0, v.max() + 1))])
        got = parts(b.poly.intersection(strip), 6)
        if not got:
            continue
        dh = rng.choice([-.9, -.45, 0, .4])
        if i == portal and k > 1:
            dh = rng.choice([.9, 1.3])
        eave = max(4.6, H - 1.0 + dh)
        if prev is not None and abs(eave - prev) < .35:
            eave += .45
        prev = eave
        fin = main_fin if k == 1 else rng.choice([f for f in FIN if not info or f != info[-1]['fin']])
        if i == portal and k > 1:
            fin = rng.choice([('brick', '#8a5344'), ('stucco', '#d6cfbf'), ('stone', '#a79f90')])
        for q in got:
            masses.append(dict(ring=ccw(q), floors=[dict(h=eave - b.found, sill=.8, use='living')], z0=b.found, eave=eave,
                               walls=dict(slot=side_fin[0], color=side_fin[1], window=None, margin=.3),
                               front=dict(slot=fin[0], color=fin[1], ground='storefront', window=None, shop_window='storefront_bay', door_at=.5,
                                          shop_bay=rng.uniform(2.8, 3.4), margin=rng.uniform(.35, .8),
                                          cornice=(.14, .28, 0, rng.choice(['#cfc8b8', '#8d8578', '#b9b2a3']), 0),
                                          base=('concrete', '#8f8a80', .12)),
                               frieze=False, roof=dict(kind='flat', pitch=0, overhang=.2, parapet=rng.choice([.5, .65, .8]))))
            info.append(dict(fin=fin, portal=i == portal, sign=rng.choice(SIGN), canopy=rng.choice(['slab', 'slab', 'awning', 'deep']),
                             cz=rng.uniform(3.02, 3.2)))
    polys = [Polygon(m['ring']) for m in masses]

    def outer(j):
        """Wall runs of mass j that no neighbour covers."""
        for i, p0, p1, L, nn in edges(masses[j]['ring']):
            mid = (p0 + p1) / 2 + nn * .15
            if L > 1.5 and not any(q.contains(Point(*mid)) for t, q in enumerate(polys) if t != j):
                yield p0, p1, L, nn

    # ---- the main entrance: a portal on the longest street run of one tenant, with the door in it
    runs = lambda j: [r for r in outer(j) if float(r[3] @ n) > .7 and r[2] > 5]
    order = sorted(range(len(masses)), key=lambda j: (not info[j]['portal'], -max([r[2] for r in runs(j)], default=0)))
    main = next(((j, max(runs(j), key=lambda r: r[2])) for j in order if runs(j)), None)
    door_near = None
    if main:
        door_near = tuple(float(c) for c in (main[1][0] + main[1][1]) / 2)

    def shell(m, lod):
        for j, M in enumerate(masses):
            I, eave = info[j], M['eave']
            for p0, p1, L, nn in outer(j):
                d = (p1 - p0) / L
                w = Mesh()                       # x along the wall, -y out
                face = float(nn @ n)
                if face > .7:
                    if L < 2.5:
                        continue
                    cz = min(I['cz'], eave - 1.0)
                    if main and j == main[0] and np.allclose(p0, main[1][0]):
                        pw, top = min(6.4, L - .8), eave + 1.0
                        x0, x1 = L / 2 - pw / 2, L / 2 + pw / 2
                        col = '#cbc3b2' if I['fin'][1] != '#d6cfbf' else '#8a5344'
                        for x in (x0, x1 - .8):
                            w.box(x, x + .8, -.9, -.06, 0, top - .7, 'stucco', col, skip='bd')
                        w.box(x0 - .12, x1 + .12, -1.0, -.06, top - .7, top, 'stucco', col, skip='b')
                        w.box(x0 - .24, x1 + .24, -1.12, -.04, top, top + .18, 'concrete', CONC)
                        w.box(x0 + 1.1, x1 - 1.1, -1.06, -1.01, top - .6, top - .1, 'paint', I['sign'], skip='b')
                        for xa, xb in ((.15, x0 - .3), (x1 + .3, L - .15)):
                            if xb - xa > 1:
                                w.box(xa, xb, -1.3, -.06, cz, cz + .28, 'metal', DARK, skip='b')
                    else:
                        c = I['canopy']
                        if c == 'awning':
                            col = I['sign'] if I['sign'] != '#d8d3c6' else '#56605a'
                            x0, x1 = .35, L - .35
                            A, B, C, D = (x0, -.06, cz + .7), (x1, -.06, cz + .7), (x1, -1.15, cz + .1), (x0, -1.15, cz + .1)
                            w.poly([D, C, B, A], 'paint', col)
                            w.poly([(x0, -1.15, cz - .15), (x1, -1.15, cz - .15), C, D], 'paint', col)
                            w.poly([(x0, -.06, cz - .15), (x1, -.06, cz - .15), (x1, -1.15, cz - .15), (x0, -1.15, cz - .15)], 'paint', col)
                            w.poly([(x0, -.06, cz - .15), (x0, -1.15, cz - .15), D, A], 'paint', col)
                            w.poly([(x1, -1.15, cz - .15), (x1, -.06, cz - .15), B, C], 'paint', col)
                        else:
                            dep = 2.1 if c == 'deep' else 1.2
                            w.box(.15, L - .15, -dep, -.06, cz, cz + .3, 'metal' if c == 'slab' else 'stucco', DARK if c == 'slab' else '#cfc8b8', skip='b')
                            if c == 'deep':
                                q = max(1, round((L - .8) / 4))
                                for t in range(q + 1):
                                    x = .4 + (L - .8) * t / q
                                    w.box(x - .09, x + .09, -dep + .12, -dep + .3, 0, cz, 'metal', DARK, skip='ud')
                        sz0 = cz + (.82 if I['canopy'] == 'awning' else .45)
                        sz1 = min(eave - .34, sz0 + .85)
                        if sz1 - sz0 > .4 and L > 4:
                            sw = min(L - 1.6, rng2.uniform(3.5, 7))
                            w.box(L / 2 - sw / 2, L / 2 + sw / 2, -.2, -.065, sz0, sz1, 'paint', I['sign'], skip='b')
                        # end pilasters standing above the parapet
                        for x in (0.02, L - .47):
                            w.box(x, x + .45, -.17, -.001, 0, eave + .75, 'brick' if I['fin'][0] != 'brick' else 'stucco',
                                  '#8a5344' if I['fin'][0] != 'brick' else '#c9bea8', skip='bd')
                elif face < -.7:
                    if L > 6:                    # docks and service doors
                        if big or rng2.random() < .4:
                            nd = 2 if L > 16 else 1
                            for t in range(nd):
                                x = L * .28 + t * 3.8
                                w.box(x - 1.7, x + 1.7, -1.4, -.001, 0, 1.1, 'concrete', CONC, skip='bd')
                                w.box(x - 1.45, x + 1.45, -.03, -.012, 1.1, 4.0 if eave > 4.5 else 3.5, 'metal_panel', '#6f7375', skip='b')
                                w.box(x - 1.9, x + 1.9, -1.2, -.001, 4.15, 4.3, 'metal', DARK, skip='b') if eave > 4.6 else None
                                for bx in (x - 1.3, x + 1.1):
                                    w.box(bx, bx + .2, -1.52, -1.41, .7, 1.05, 'paint', '#222222', skip='b')
                        for x in ((L * .72, L - 1.2) if L * .28 > 3.0 else (L - 1.2,)):
                            w.box(x - .5, x + .5, -.035, -.012, .15, 2.3, 'paint', '#5f625f', skip='b')
                            w.box(x - .7, x + .7, -.7, -.001, 2.45, 2.55, 'metal', DARK, skip='b')
                        docks = [L * .28 + t * 3.8 for t in range(2 if L > 16 else 1)]
                        for x in np.arange(2.0, L - 1, 9.0):
                            if any(abs(x - c) < 2.1 for c in docks):
                                continue
                            w.box(x, x + .1, -.14, -.02, .1, eave + .17, 'metal', METAL, skip='bd')
                            w.box(x - .14, x + .24, -.2, -.001, eave - .15, eave + .2, 'metal', '#6f7376', skip='b')
                        if L > 8 and eave > 4.4:
                            for x in (L * .55, L * .86):
                                if not any(abs(x - c) < 2.6 for c in docks):
                                    Dr.louvre(w, x - .6, x + .6, 2.9, 3.6, lod)
                else:                            # side: pilasters, expansion joints, a painted band
                    q = max(1, int(L // 6.5))
                    for t in range(q + 1):
                        x = min(max(L * t / q - .25, .02), L - .52)
                        w.box(x, x + .5, -.13, -.001, 0, eave + .1, M['walls']['slot'], '#918b7f', skip='bd')
                        if t < q:
                            x2 = L * (t + .5) / q
                            w.box(x2 - .02, x2 + .02, -.012, -.006, .2, eave, 'paint', '#5d5a54', skip='b')
                    w.box(.06, L - .06, -.075, -.014, eave - .75, eave - .5, 'paint', '#7c766b', skip='b')
                if lod == 0 or face > .7:
                    m.add(w, at=(p0[0], p0[1], 0), yaw=math.atan2(d[1], d[0]))

    class _R:                                    # same choices in both lods
        def __init__(s): s.seed = rng.getrandbits(30)
    seed = _R().seed
    import random
    rng2 = random.Random(seed)
    def both(m, lod):
        rng2.seed(seed)
        shell(m, lod)

    # ---- roof plant: one grouped set per tenant, hatch and vent pipes beside it
    x = Dr.Extras()
    for j, M in enumerate(masses):
        Dr.plant(x, b, polys[j].buffer(-.3, join_style=2), M['eave'] + .05, rng, polys[j].area)

    def all_(m, lod):
        both(m, lod)
        x.shell(m, lod)
    D = dict(scheme=rng.choice([0, 1, 6, 11]), masses=masses, wall=side_fin, roof=('roof_membrane', '#66676a'),
                foundation=('concrete', '#8f8a80'), door='storefront_door', door_near=door_near, back_door=None, garage=None, porch=None,
                stoop=None, rooftop=None, downspouts=False, pieces=x.pieces, shell=all_,
                extras=[dict(kit='electric_meter', edge='back', near=.1), dict(kit='gas_meter', edge='back', near=.9)])
    return Ld.finish(b, D, 'retail')
