"""Ranch: one low storey, long gable or hip with broad eaves, picture or paired windows, attached garage."""
import period


def design(b, rng):
    b.found = round(rng.uniform(.35, .45), 2)
    hip = rng.random() < .22
    win = 'win_slider' if period.spend(rng, 5) == 0 else period.sash(b.look)
    walls = dict(window=win, bay=rng.uniform(2.9, 3.5), margin=.55, corner_boards=period.board(b.look), shutters=rng.random() < .3,
                 rhythm='even', blank=.15)
    period.spend(rng, 4)
    front = dict(window=win, bay=rng.uniform(3.0, 3.8))
    stories = 1.0 if b.storeys(1) < 1.75 else 2.0
    masses = b.house_masses(stories, 'hip' if hip else 'gable', 22, (14, 30), walls=walls, front=front,
                            overhang=rng.uniform(.4, .55), sill=.8)
    period.spend(rng)
    slot, wall = period.siding(b.look, .1)
    if slot == 'clapboard' and b.look.era in ('postwar', 'seventies') and rng.random() < .1:
        slot, wall = 'board_batten', period.stain(b.look)
    # a brick wainscot is common on the street front of a ranch
    if rng.random() < .15:
        masses[0]['front'].update(base=('brick', '#8f4a3b', .7))
    scheme = period.paint(b.look, wall)
    return dict(
        scheme=scheme, masses=masses, wall=(slot, wall),
        roof=period.roofing(b.look), foundation=period.foundation(b.look),
        door=rng.choice(['door_panel', 'door_half_glass', 'door_sidelights']), door_at=rng.choice([.38, .5, .62]),
        back_door='door_patio' if rng.random() < .5 else 'door_half_glass',
        garage={'doors': 2 if b.area > 230 else 1} if b.area >= 125 and (b.garage_wing() or rng.random() < .6) else None,
        feature=dict(window=period.feature(b.look)) if b.look.rng('has feature').random() < .8 else None,
        porch=dict(post='post_square', rail=None, pitch=10), stoop=rng.choice(['steps_stone_3', 'steps_wood_3']),
        chimneys=[dict(kit=rng.choice(['chimney_brick', 'chimney_wide', 'chimney_brick']), at=rng.choice([.3, .68]))]
        if rng.random() < .8 else [],
        extras=[dict(kit='electric_meter', edge='side', near=.1), dict(kit='ac_condenser', edge='back', near=.3),
                dict(kit='hose_bib', edge='front', z=.4, near=.8), dict(kit='bulkhead_door', edge='back', near=.75)],
    )
