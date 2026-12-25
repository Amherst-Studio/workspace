"""New England colonial: two storeys, symmetric windows with shutters, centred door, side gable, end chimney.
georgian.py, antique.py, dutch_colonial.py and saltbox.py are the same house with other proportions and trim (KINDS)."""
import period

# roof, pitch, its range, overhang and what else sets a kind apart; a measured roof overrides the first three
KINDS = dict(colonial=dict(roof='gable', pitch=33, prange=(24, 42), over=.3),
             georgian=dict(roof='hip', pitch=27, prange=(20, 34), over=.42),
             antique=dict(roof='gable', pitch=36, prange=(28, 45), over=.16),
             dutch=dict(roof='gambrel', pitch=26, prange=(20, 30), over=.3),
             saltbox=dict(roof='saltbox', pitch=38, prange=(30, 46), over=.16))


def design(b, rng, kind='colonial'):
    K = KINDS[kind]
    b.found = round(rng.uniform(.45, .6), 2)
    stories = b.storeys(2)
    stories = 2.0 if stories < 1.5 else min(stories, 3.0)
    old = b.look.old
    period.spend(rng, 4)
    win = period.sash(b.look)
    walls = dict(window=win, bay=rng.uniform(2.3, 2.8), margin=.6, corner_boards=period.board(b.look) + 0 * period.spend(rng, 2),
                 rhythm='even', shutters=False)
    front = dict(rhythm='symmetric', shutters=rng.random() < .65, bay=rng.uniform(2.2, 2.6))
    r = b.look.rng('colonial')
    if kind in ('antique', 'saltbox') or kind == 'colonial' and b.look.year < 1830:
        front['shutters'] = r.random() < .3                  # plain fronts, the windows close under the eave
    if kind == 'georgian':
        front['shutters'] = r.random() < .45
    if old or kind == 'georgian' or r.random() < .2:
        walls['base'] = ('paint', 'trim', .16)               # water table
    brick = kind == 'colonial' and 1955 < b.look.year < 2000 and r.random() < .13
    masses = b.house_masses(stories, K['roof'], K['pitch'], K['prange'], walls=walls, front=front, overhang=K['over'], sill=.75)
    if brick:                                                # a brick-faced ground floor under clapboard
        masses[0]['front'].update(base=('brick', period.brick(b.look), masses[0]['floors'][0]['h'] - .1))
    if b.look.era == 'greek' and kind in ('colonial', 'antique'):
        for M in masses[:1]:
            M['frieze'], M['returns'] = 'all', True
    period.spend(rng), period.spend(rng, 8)
    slot, wall = period.siding(b.look, .04)
    scheme = period.paint(b.look, wall)
    chimneys = [dict(kit='chimney_brick', at=rng.choice([.04, .96]))]
    if old and rng.random() < .6 or kind in ('antique', 'saltbox') and b.look.year < 1850:
        chimneys = [dict(kit='chimney_wide', at=.5)]
    elif rng.random() < .25:
        chimneys.append(dict(kit='chimney_brick', at=1 - chimneys[0]['at']))
    if kind == 'georgian':
        chimneys = [dict(kit='chimney_brick', at=.06), dict(kit='chimney_brick', at=.94)]
    porch = dict(post=rng.choice(['column_tuscan', 'post_square']), rail='rail_straight' if rng.random() < .5 else None, pitch=12)
    return dict(
        scheme=scheme, masses=masses, wall=(slot, wall),
        roof=period.roofing(b.look), foundation=period.foundation(b.look),
        door=rng.choice(['door_panel', 'door_fan', 'door_sidelights', 'door_panel']), door_at=.5,
        back_door='door_half_glass',
        garage={'doors': 2 if b.area > 250 else 1} if b.garage_wing() and not old else None,
        porch=porch, stoop=rng.choice(['steps_stone_3', 'steps_stone_3', 'steps_wood_3']),
        chimneys=chimneys,
        extras=[dict(kit='electric_meter', edge='side', near=.1), dict(kit='gas_meter', edge='side', near=.6),
                dict(kit='ac_condenser', edge='back', near=.2), dict(kit='bulkhead_door', edge='back', near=.8)],
    )
