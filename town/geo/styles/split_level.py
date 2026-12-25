"""Split level: the footprint cut across the street front into a one storey living wing and a half-level-offset
two storey bedroom wing with the garage (or den) under, each with its own gable."""
import numpy as np
import period
import terrain
from shapely.geometry import Polygon
from compile import ccw, parts, style_module


def cut(b, ring, f):
    """Ring cut across the street front at fraction f -> (left, right) rings or None."""
    P = np.array(ring)
    u, v = P @ b.along, P @ b.front_n
    at = u.min() + (u.max() - u.min()) * f
    out = []
    for lo, hi in ((u.min() - 1, at), (at, u.max() + 1)):
        q = [b.along * x + b.front_n * y for x, y in ((lo, v.min() - 1), (hi, v.min() - 1), (hi, v.max() + 1),
                                                      (lo, v.max() + 1))]
        g = parts(Polygon(ring).intersection(Polygon(q).buffer(0)))
        if not g or g[0].area < 24:
            return None
        out.append(ccw(g[0]))
    return out


def design(b, rng):
    R = style_module('raised_ranch')
    b.found = .25
    main_ring, adds = b.split()
    tall_right = rng.random() < .5
    two = cut(b, main_ring, .52 if tall_right else .48) if b.front_width() >= 8.5 else None
    if not two:
        return R.design(b, rng)
    low_ring, tall_ring = two if tall_right else two[::-1]
    period.spend(rng, 10)
    slot, wall = period.siding(b.look, .08)
    brick = ('brick', rng.choice(['#8a5344', '#7e4c40', '#96644f']))
    brick_wing = rng.random() < .7
    win = 'win_slider' if period.spend(rng, 4) == 0 else period.sash(b.look)
    walls = dict(window=win, bay=rng.uniform(2.7, 3.3), margin=.5, corner_boards=period.board(b.look), rhythm='even', blank=.12)
    ax = (float(b.along[0]), float(b.along[1]))
    low_front = dict(bay=3.2)
    if brick_wing:
        low_front.update(slot=brick[0], color=brick[1], corner_boards=None)
    pitch = rng.uniform(20, 26)
    low = b.mass(low_ring, 1, 'gable', pitch, (18, 28), walls=walls, front=low_front, eave=b.found + 2.75,
                 overhang=.45, sill=.7, axis=ax)
    tall = b.mass(tall_ring, 2, 'gable', pitch, (18, 28), walls=walls,
                  front=dict(ground='blank', shutters=rng.random() < .35), eave=b.found + 4.35, overhang=.45, axis=ax)
    h0 = 1.95
    tall['floors'] = [dict(h=h0, sill=.8, use='living'), dict(h=tall['eave'] - b.found - h0, sill=.75, use='living')]
    tall['half'] = h0
    masses = [low, tall]
    garage_wing = b.garage_wing()
    for ring, away, w, d in adds:
        is_g = garage_wing is not None and ring == garage_wing[0]
        a = b.mass(ring, 1, 'shed', 14, walls=walls, eave=b.found + 2.4, overhang=.25, frieze=False)
        a['roof'].update(back=tuple(away), max_rise=.4)
        a['garage_wing'] = is_g
        masses.append(a)

    pieces, draws = [], []
    span = R.free_front(b, tall_ring, [r for r, *_ in adds])
    if span:
        F = R.Front(*span)
        low_finish = brick if rng.random() < .7 else ('board_batten', period.second(b.look, wall))
        draws.append(R.lower_front(F, .02, F.L - .02, b.found, b.found + h0, low_finish, garage_wing is None, pieces,
                                   terrain.around(b.rec['origin'], b.rec['ring']), period.garage_door(b.look, wall)))

    def shell(m, lod):
        for f in draws:
            f(m, lod)

    # the door belongs to the living wing, next to the change of level
    span = R.free_front(b, low_ring, [r for r, *_ in adds])
    at = .5
    if span:
        L = float(np.linalg.norm(span[1] - span[0]))
        k = min(.3, 1.0 / L)
        at = 1 - k if tall_right else k
    return dict(
        scheme=period.paint(b.look, wall), masses=masses, wall=(slot, wall),
        roof=period.roofing(b.look), foundation=period.foundation(b.look), door=rng.choice(['door_panel', 'door_half_glass']), door_at=at,
        back_door='door_patio' if rng.random() < .5 else 'door_half_glass',
        garage={'doors': 1} if garage_wing else None,
        feature=dict(window=period.feature(b.look), mass=0),
        porch=dict(post='post_square', rail=None, pitch=10), stoop='steps_stone_3', shell=shell, pieces=pieces,
        canopy=None,
        chimneys=[dict(kit=rng.choice(['chimney_brick', 'chimney_wide']), at=rng.choice([.15, .85]))]
        if rng.random() < .8 else [],
        extras=[dict(kit='electric_meter', edge='side', near=.1), dict(kit='ac_condenser', edge='back', near=.3),
                dict(kit='bulkhead_door', edge='back', near=.75)],
    )
