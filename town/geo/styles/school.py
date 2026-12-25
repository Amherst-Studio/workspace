"""Public schools: long low brick wings with ribbon windows and panel bands, a taller gym and auditorium with
clerestories only, a raised glazed entrance with canopy, flat membrane roof with parapets and grouped plant."""
import math
import numpy as np
from shapely.geometry import Polygon, box as sbox
import dressing as Dr
import largedress as Ld


rect_in = Dr.rect_in


def mass(ring, z0, floors, walls, front=None, parapet=.6):
    return dict(ring=ring, floors=floors, z0=z0, eave=z0 + sum(f['h'] for f in floors), walls=walls,
                front=dict(front or {}), frieze=False, roof=dict(kind='flat', pitch=0, overhang=0, parapet=parapet))


def entrance(b, top, width, out=2.2):
    """A glazed pavilion standing `out` metres proud of the longest, foremost street wall."""
    # raised glazed entrance lobby on the street wall
    best = None
    for p0, p1 in zip(b.ring, b.ring[1:] + b.ring[:1]):
        a, c = np.array(p0), np.array(p1)
        L = float(np.linalg.norm(c - a))
        if L < 9:
            continue
        d = (c - a) / L
        nrm = np.array([d[1], -d[0]])
        if nrm @ b.front_n < .7:
            continue
        v = min(L, 40) + .5 * float((a + c) / 2 @ b.front_n)
        if not best or v > best[0]:
            best = (v, a, d, nrm, L)
    if best:
        _, a, d, nrm, L = best
        w = min(width, L - 2)
        c = a + d * L / 2
        # the two points on the wall line let compile cut the street wall there instead of dropping all of it
        q = [c - d * w / 2 + nrm * out, c + d * w / 2 + nrm * out, c + d * w / 2,
             c + d * w / 2 - nrm * 2.5, c - d * w / 2 - nrm * 2.5, c - d * w / 2]
        ring = [(float(x), float(y)) for x, y in q]
        if not Polygon(ring).exterior.is_ccw:
            ring.reverse()
        lw = dict(slot='metal_panel', color='#d8d5cc', window='curtain_panel', win_size=(1.5, top - b.found - .9),
                  rhythm='ribbon', bay=1.55, margin=.35, belt=None, base=None, pilasters=None,
                  cornice=(.25, .55, 0, '#4d5256', 0.))
        return mass(ring, b.found, [dict(h=top - b.found, sill=.12, use='living')], lw, parapet=.25)


def design(b, rng):
    H = b.height or 8.5
    b.found = .35
    brick = rng.choice(['#8a5344', '#96604a', '#7e4c40', '#9a6a52'])
    panel = rng.choice(['#7f9094', '#b9b4a4', '#8d977f', '#a8a49a'])
    two = H >= 9.5 and (b.stories or 2) >= 1.75         # the record's storey count wins over a tall gym
    low = min(H - 1.2, 7.9 if two else max(3.9, min(4.6, H - 2.8)))       # top of the wing parapet
    eave = low - .5
    n = 2 if two else 1
    floors = [dict(h=(eave - b.found) / n, sill=.95, use='living') for _ in range(n)]
    walls = dict(window='ribbon_window', win_size=(3.0, 1.6), rhythm='ribbon', bay=3.1, margin=2.2,
                 belt=('metal_panel', panel, .55) if two else None, cornice=(.12, .3, 0, '#c9c5ba', 0.),
                 base=('concrete', '#8f8b82', .5))
    if not two:                                     # a painted panel fascia instead of a floor band
        walls['cornice'] = (.16, .7, 0, panel, 0.)
    main = mass(b.ring, b.found, floors, walls)
    if b.holes:
        main['holes'] = b.holes
    masses = [main]

    ang = math.atan2(b.along[1], b.along[0])
    P = Polygon(b.ring, b.holes).buffer(0)
    longest = max(zip(b.ring, b.ring[1:] + b.ring[:1]), key=lambda e: math.dist(*e))
    ang = math.atan2(longest[1][1] - longest[0][1], longest[1][0] - longest[0][0])
    free = P.buffer(-2.5, join_style=2)
    tall = []
    if H - low >= 1.6 and b.area > 1500:
        for k, (w, d, top) in enumerate([(38, 32, H), (24, 21, max(low + 1.8, H - 1.4))]):
            if k and b.area < 5000:
                break
            r = rect_in(free, ang, w, d)
            if not r or r[1].area < 180:
                break
            ring, poly = r
            up = top - .6 - eave                        # wall showing above the wings
            fl = [dict(h=eave - b.found, use='blank'),
                  dict(h=up, sill=max(.5, up - 1.35), use='living' if up >= 2.2 else 'blank')]
            gw = dict(window='clerestory', win_size=(3.0, .9), rhythm='ribbon', bay=3.1, margin=3.0,
                      color=brick if k else '#c2b49c', slot='brick' if k else 'block',
                      cornice=(.15, .45, 0, '#6e6a62', 0.), pilasters=2)
            masses.append(mass(ring, b.found, fl, gw, parapet=.6))
            tall.append(poly)
            free = free.difference(poly.buffer(4, join_style=2))

    x = Dr.Extras()
    door_near = None
    lobby = entrance(b, max(eave + 1.3, 5.2), 12.0)
    if lobby:
        masses.append(lobby)
        ring = np.array(lobby['ring'])
        i, j = np.argsort(-(ring @ b.front_n))[:2]          # the outer face of the lobby: its two foremost corners
        door_near = tuple(float(c) for c in (ring[i] + ring[j]) / 2)

    # a stair tower with tall lights near one end of the street front
    for wall in Dr.walls_facing(b, b.front_n, 16.0)[:3]:
        L = wall[3]
        ut = L - 4.5 if rng.random() < .5 else 4.5
        ring = Dr.bay_ring(b, wall, ut, 4.4, .8, 3.0)
        if not ring or (lobby and Polygon(ring).distance(Polygon(lobby['ring'])) < 3):
            continue
        h = eave - b.found + 1.7
        tw = dict(slot='metal_panel', color=panel, window='win_tall_contemp', bay=1.6, margin=.9, rhythm='even',
                  belt=None, base=('concrete', '#8f8b82', .5), cornice=(.14, .32, 0, '#4d5256', 0.))
        masses.append(mass(ring, b.found, [dict(h=h, sill=max(.6, h - 3.3), use='living')], tw, parapet=.25))
        break

    annex = Dr.service_block(x, b, dict(slot='brick', color=brick, base=('concrete', '#8f8b82', .5)),
                             min(3.4, eave - b.found - .2)) if eave - b.found >= 3.3 else None
    if annex:
        masses.append(annex)
    Dr.downpipes(x, b, eave, spare=[m['ring'] for m in masses[1:]])
    deck = P
    for m in masses[1:]:
        deck = deck.difference(Polygon(m['ring']).buffer(1.5))
    Dr.plant(x, b, deck, eave + .05, rng, b.area)
    u = np.array([math.cos(ang), math.sin(ang)])
    for m in masses[1:]:                                    # fans on the gym and hall roofs
        poly = Polygon(m['ring'])
        if poly.area > 180 and m['eave'] > eave + 1:
            for k in (-1, 0, 1):
                x.piece('exhaust_fan', np.array(poly.centroid.coords[0]) + u * k * 4.0, m['eave'] + .05, ang)

    D = dict(scheme=rng.choice([0, 1, 11]), masses=masses, wall=('brick', brick),
                roof=('roof_membrane', '#66676a'), foundation=('concrete', '#8f8b82'),
                door='entry_glass', door_at=.5, back_door='service_door', stoop='steps_wide_4',
                canopy='entry_canopy', door_near=door_near, shell=x.shell, porch=dict(post='post_square', rail=None, roof=('roof_seam', '#5f666b')),
                pieces=x.pieces, downspouts=False,
                extras=[dict(kit='electric_meter', edge='back', near=.2), dict(kit='gas_meter', edge='back', near=.8),
                        dict(kit='service_door', edge='side', near=.5)])
    clad = [('ground', 'block', '#b3ab9a')] if two else []
    return Ld.finish(b, D, 'school', clad=clad)
