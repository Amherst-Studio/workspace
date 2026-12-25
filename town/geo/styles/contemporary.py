"""Contemporary (1970s-2000s New England): stained vertical boards, shed roofs at two heights, tall fixed
glass grouped off centre, dark trim, chimney flue, back deck."""
import numpy as np
from shapely.geometry import Polygon, Point
from compile import edges, parts, style_module

# weathered cedar, brown stain, grey-green, charcoal, natural tan, barn grey
STAINS = ['#a8937a', '#8b7560', '#b39b7c', '#8f9582', '#73797d', '#a39f94', '#7a6250', '#c9c3b3']


def design(b, rng):
    S = style_module('split_level')
    b.found = round(rng.uniform(.25, .4), 2)
    main_ring, adds = b.split()
    wall = rng.choice(STAINS)
    stories = 2 if b.storeys(2) >= 1.5 else 1
    walls = dict(window=rng.choice(['win_casement_pair', 'win_slider', 'win_dh_1x1']), bay=rng.uniform(2.9, 3.7),
                 margin=.6, corner_boards=.09, rhythm='random_offset', blank=.3)
    front = dict(window='win_tall_contemp', win_size=(.9, rng.choice([1.9, 2.2])), bay=rng.uniform(1.7, 2.6),
                 rhythm=rng.choice(['paired', 'random_offset']), margin=.75)
    two = S.cut(b, main_ring, rng.choice([.42, .58])) if b.front_width() >= 8 else None
    rings = two or [main_ring]
    tall_i = rng.randrange(len(rings))
    pitch = rng.uniform(17, 24)
    masses = []
    for i, ring in enumerate(rings):
        tall = i == tall_i
        n = stories if tall else max(1, stories - 1)
        eave = b.found + (2.65 * n + (.35 if tall else .15))
        # the two planes fall away from each other; a single mass falls to the back
        away = (-b.along if i == 0 else b.along) if len(rings) == 2 and not (tall and rng.random() < .4) else -b.front_n
        u = np.array(ring) @ np.array(away)
        # a shed over a ragged or angled outline leaves roof hanging over nothing: use a low gable there
        q = Polygon(ring)
        square = q.area / q.minimum_rotated_rectangle.area > .76
        m = b.mass(ring, n, 'shed' if square else 'gable', pitch if square else 22, (12, 30), walls=walls, front=front, eave=eave, overhang=.45,
                   frieze=False, sill=.45)
        if square:
            m['roof'].update(back=(float(away[0]), float(away[1])),
                             max_rise=float(min(2.0 if tall else 1.5, (u.max() - u.min()) * .42)))
        masses.append(m)
    garage_wing = b.garage_wing()
    lowest = min(m['eave'] for m in masses)
    for ring, away, w, d in adds:
        is_g = garage_wing is not None and ring == garage_wing[0]
        a = b.mass(ring, 1, 'shed', 14, walls=walls, front=dict(window='win_awning_low'),
                   eave=min(b.found + 2.45, lowest - .2), overhang=.3, frieze=False)
        a['roof'].update(back=tuple(away), max_rise=.6)
        a['garage_wing'] = is_g
        masses.append(a)

    # a back deck when the survey has none
    deck = None
    if not b.decks:
        house = Polygon(b.ring)
        cand = [(L, a, c, n) for i, a, c, L, n in edges(main_ring)
                if n @ b.front_n < -.8 and L >= 3.5 and not house.contains(Point(*((a + c) / 2 + n * 1.0)))]
        if cand:
            L, a, c, n = max(cand, key=lambda t: t[0])
            d = (c - a) / L
            w = min(L - .4, rng.uniform(3.6, 5.5))
            s = a + d * (L - w) / 2
            deck = [s, s + d * w, s + d * w + n * 2.8, s + n * 2.8]

    def shell(m, lod):
        if not deck:
            return
        z = max(.3, b.found - .05)
        q = [(float(x), float(y)) for x, y in deck]
        P = Polygon(q)
        if not P.exterior.is_ccw:
            q = q[::-1]
        m.poly([(x, y, z) for x, y in q], 'wood', '#8d877c')
        for i, a, c, L, n in edges(q):
            m.poly([(*a, z - .2), (*c, z - .2), (*c, z), (*a, z)], 'wood', '#776f62')
        for x, y in q:
            m.box(x - .06, x + .06, y - .06, y + .06, -.3, z - .2, 'wood', '#776f62', skip='ud')

    pieces = []
    if deck:
        z = max(.3, b.found - .05)
        cen = np.mean(deck, axis=0)
        for a, c in ((deck[1], deck[2]), (deck[2], deck[3]), (deck[3], deck[0])):
            d = c - a
            L = float(np.linalg.norm(d))
            k = max(1, round(L / 1.2))
            for j in range(k):
                p = a + d * (j + .5) / k
                p = p + (cen - p) / np.linalg.norm(cen - p) * .08
                pieces.append(['rail_modern', round(float(p[0]), 3), round(float(p[1]), 3), round(z, 3),
                               round(float(np.arctan2(d[1], d[0])), 5), round(L / k / 1.2, 3), 1.0])

    return dict(
        scheme=rng.choice([8, 8, 6]), masses=masses, wall=('board_batten', wall),
        foundation=('concrete', '#8f8b82'),
        roof=('roof_asphalt', rng.choice(['#4a4a4c', '#45474a', '#55504a', '#3f4043'])),
        door=rng.choice(['door_half_glass', 'door_sidelights', 'door_panel']), door_at=rng.choice([.22, .34, .68]),
        back_door='door_patio',
        garage={'doors': 2 if b.area > 250 else 1} if b.area >= 150 and (garage_wing or rng.random() < .45) else None,
        porch=dict(post='post_square', rail='rail_modern', pitch=12), stoop=rng.choice(['steps_wood_3', 'steps_stone_3']),
        shell=shell, pieces=pieces,
        chimneys=[dict(kit='chimney_metal', at=rng.choice([.25, .7]))] if rng.random() < .8 else [],
        extras=[dict(kit='electric_meter', edge='side', near=.1), dict(kit='sconce', edge='front', z=1.8, near=.45),
                dict(kit='ac_condenser', edge='back', near=.25), dict(kit='woodpile', edge='side', near=.7)],
    )
