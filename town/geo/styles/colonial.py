"""New England colonial: two storeys, symmetric windows with shutters, centred door, side gable, end chimney."""
import period


def design(b, rng):
    b.found = round(rng.uniform(.45, .6), 2)
    stories = b.storeys(2)
    stories = 2.0 if stories < 1.5 else min(stories, 3.0)
    old = b.look.old
    period.spend(rng, 4)
    win = period.sash(b.look)
    walls = dict(window=win, bay=rng.uniform(2.3, 2.8), margin=.6, corner_boards=period.board(b.look) + 0 * period.spend(rng, 2),
                 rhythm='even', shutters=False)
    front = dict(rhythm='symmetric', shutters=rng.random() < .65, bay=rng.uniform(2.2, 2.6))
    masses = b.house_masses(stories, 'gable', 33, (24, 42), walls=walls, front=front, overhang=.3, sill=.75)
    period.spend(rng), period.spend(rng, 8)
    slot, wall = period.siding(b.look, .04)
    scheme = period.paint(b.look, wall)
    chimneys = [dict(kit='chimney_brick', at=rng.choice([.04, .96]))]
    if old and rng.random() < .6:
        chimneys = [dict(kit='chimney_wide', at=.5)]
    elif rng.random() < .25:
        chimneys.append(dict(kit='chimney_brick', at=1 - chimneys[0]['at']))
    porch = dict(post=rng.choice(['column_tuscan', 'post_square']), rail='rail_straight' if rng.random() < .5 else None, pitch=12)
    return dict(
        scheme=scheme, masses=masses, wall=(slot, wall),
        roof=period.roofing(b.look), foundation=period.foundation(b.look),
        door=rng.choice(['door_panel', 'door_fan', 'door_sidelights', 'door_panel']), door_at=.5,
        back_door='door_half_glass',
        garage={'doors': 2 if b.area > 250 else 1} if b.garage_wing() and not old else None,
        porch=porch, stoop=rng.choice(['steps_stone_3', 'steps_stone_3', 'steps_wood_3']),
        canopy='entry_portico' if rng.random() < .12 and b.front_width() > 9 else None,
        chimneys=chimneys,
        extras=[dict(kit='electric_meter', edge='side', near=.1), dict(kit='gas_meter', edge='side', near=.6),
                dict(kit='ac_condenser', edge='back', near=.2), dict(kit='bulkhead_door', edge='back', near=.8)],
    )
