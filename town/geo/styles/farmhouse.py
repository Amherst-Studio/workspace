"""New England farmhouse (Farmhouse, Old Style, Conventional, Antique, Family Conver.): gable front with a lower ell
behind, or upright-and-wing on a wide footprint; full porch with the door off centre; board barn at the back.
The massing helpers here are shared with victorian.py."""
import math
import numpy as np
from shapely.geometry import Polygon
import period
from compile import ccw, parts, edges, clamp


def clip(b, ring, u0=-1e4, u1=1e4, v0=-1e4, v1=1e4):
    """Part of a ring inside a box in (along the street, towards the street) coordinates."""
    box = Polygon([tuple(b.along * u + b.front_n * v) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))])
    g = parts(Polygon(ring).intersection(box), 6)
    return ccw(g[0]) if g else None


def extent(b, ring):
    P = np.array(ring)
    u, v = P @ b.along, P @ b.front_n
    return u.min(), u.max(), v.min(), v.max()


def farm_masses(b, rng, stories, pitch, walls, front, sill, barn, overhang=.3):
    """-> (masses, info). masses[0] is the gable-front upright."""
    base = b.house_masses(stories, 'gable', pitch, (30, 44), walls=walls, front=front, sill=sill,
                          overhang=overhang, storey=(2.55, 2.8, 3.0))
    ring = base[0]['ring']
    adds = base[1:]
    u0, u1, v0, v1 = extent(b, ring)
    width, depth = u1 - u0, v1 - v0
    kw = dict(walls=walls, front=front, sill=sill, overhang=overhang, storey=(2.55, 2.8, 3.0))
    left = rng.random() < .5
    upright = wing = ell = None
    if width >= 10.5 and width > depth * 1.15:                      # upright-and-wing
        w = clamp(width * .5, 6.0, 8.4)
        cut = u0 + w if left else u1 - w
        upright = clip(b, ring, u1=cut) if left else clip(b, ring, u0=cut)
        wing = clip(b, ring, u0=cut) if left else clip(b, ring, u1=cut)
        if not (upright and wing):
            upright, wing = None, None
    elif depth >= 11.5:                                             # gable front, ell behind
        cut = v1 - clamp(depth * .62, 7.0, 11.0)
        upright, ell = clip(b, ring, v0=cut), clip(b, ring, v1=cut)
        if not (upright and ell):
            upright, ell = None, None
    upright = upright or ring
    main = b.mass(upright, stories, 'gable', pitch, (30, 44), **kw)
    main['roof']['axis'] = tuple(b.front_n)
    out = [main]
    if wing:
        a = b.mass(wing, 1.5 if stories >= 2 else 1, 'gable', 32, (25, 38), eave=max(b.found + 2.7, main['eave'] - 1.3),
                   **kw)
        a['roof']['axis'] = tuple(b.along)
        out.append(a)
    if ell:
        a = b.mass(ell, 1.5 if stories >= 2 else 1, 'gable', 32, (25, 40), eave=max(b.found + 2.7, main['eave'] - 1.1),
                   **kw)
        a['roof']['axis'] = tuple(b.front_n)
        # the back ell was built as service rooms: fewer, smaller, uneven openings, often in boards
        a['walls'] = dict(a['walls'], window='win_dh_6x6', win_size=None, bay=3.6, rhythm='random_offset',
                          **(barn if barn else {}))
        a['front'] = {}
        out.append(a)
    for a in adds:
        c = np.array(Polygon(a['ring']).centroid.coords[0])
        if barn and c @ b.front_n < (v0 + v1) / 2 and not a.get('garage_wing'):
            a['walls'] = dict(a['walls'], window='win_dh_1x1', shutters=False, bay=3.2, **barn)
        out.append(a)
    return out, dict(left=left, wing=wing, ell=ell, upright=upright)


def front_wall(b, ring):
    """(p0, p1, outward normal) of the longest street edge of a ring."""
    _, a, c = b.front_edge(ring)
    d = (c - a) / np.linalg.norm(c - a)
    return a, c, np.array([d[1], -d[0]])


def barn_finish(rng):
    return dict(slot='board_batten', color=rng.choice(['#76392f', '#7d4034', '#827a6c', '#8d877a']))


def design(b, rng):
    b.found = round(rng.uniform(.45, .65), 2)
    converted = b.style == 'Family Conver.'
    stories = b.storeys(2)
    stories = 1.5 if stories < 1.5 else min(stories, 2.5)
    period.spend(rng, 10), period.spend(rng, 3)
    slot, wall = period.siding(b.look, .05)
    win = period.sash(b.look)
    walls = dict(window=win, win_size=(.88, 1.68), bay=rng.uniform(2.6, 3.1), margin=.55, corner_boards=period.board(b.look),
                 rhythm='even')
    front = dict(rhythm='symmetric', bay=rng.uniform(2.1, 2.5), shutters=rng.random() < .3)
    barn = barn_finish(rng) if rng.random() < .75 else None
    masses, info = farm_masses(b, rng, stories, 37, walls, front, .6, barn)
    if b.look.era == 'greek' or b.look.era == 'federal' and b.look.rng('greek').random() < .4:
        masses[0]['frieze'], masses[0]['returns'] = 'all', True      # the temple front of the Greek Revival
    if b.look.old:
        for M in masses:
            M['walls'].setdefault('base', ('paint', 'trim', .16))
    a, c, n = front_wall(b, masses[0]['ring'])
    width = float(np.linalg.norm(c - a))
    porch = dict(post=rng.choice(['post_turned', 'post_square', 'post_square']),
                 rail='rail_straight' if rng.random() < .55 else None, pitch=12,
                 add=(99 if rng.random() < .8 else 3.0, rng.uniform(1.8, 2.2)))
    if not b.style:                                          # a guessed farmhouse gets no porch nobody has seen
        porch.pop('add')
    scheme = period.paint(b.look, wall)
    roof = period.roofing(b.look)
    chimneys = [dict(kit='chimney_brick', at=rng.choice([.35, .5, .65]))]
    extras = [dict(kit='electric_meter', edge='side', near=.1), dict(kit='bulkhead_door', edge='back', near=.7),
              dict(kit='gas_meter', edge='side', near=.7), dict(kit='ac_condenser', edge='back', near=.2)]
    if converted:
        extras += [dict(kit='electric_meter', edge='side', near=.2), dict(kit='mail_slotbox', edge='front', near=.5, z=1.2)]
    elif rng.random() < .35:
        extras.append(dict(kit='woodpile', edge='back', near=.4))
    return dict(scheme=scheme, masses=masses, wall=(slot, wall), roof=roof,
                foundation=period.foundation(b.look),
                door='door_panel' if not converted else 'door_half_glass',
                door_at=(.25 if info['left'] else .75) if width > 5 else .5,
                back_door='door_half_glass',
                garage={'doors': 1} if b.garage_wing() and (b.year or 0) > 1930 else None,
                porch=porch, stoop='steps_wood_3', chimneys=chimneys, extras=extras)
