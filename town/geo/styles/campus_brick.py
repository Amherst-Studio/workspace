"""Brick institutional block (college halls, schools, and the safe fallback for any large building).
Low and older-looking halls get a hipped slate roof with a pedimented centre; big or tall blocks get a flat roof with
parapet and grouped plant. Both get a real front entrance, a change of rhythm and a working back."""
import math
import random
import zlib
import numpy as np
from shapely.geometry import Polygon
import dressing as Dr
import largedress as Ld
import compile as C

STONE = '#c4bfb3'


def design(b, rng):
    h = b.height or (b.storeys(2) * 3.8 + 1)
    b.found = round(rng.uniform(.45, .6), 2)
    pitched = h <= 17 and b.area < 1500 and not b.holes and rng.random() < .55 and len(b.ring) <= 24
    brick = rng.choice(['#8f4a3b', '#9a5442', '#84463a', '#a0604a', '#7d4a40'])
    storey = 3.7
    n = max(1, round((h - b.found - (3.0 if pitched else .8)) / storey))
    modern = b.year is not None and b.year >= 1955 or h > 20
    win = rng.choice(['dorm_window', 'punched_window']) if modern else rng.choice(['win_colleg', 'punched_window', 'win_arch_brick' if n <= 2 else 'win_colleg'])
    jogs = min(math.dist(p, q) for p, q in zip(b.ring, b.ring[1:] + b.ring[:1])) < 1.2
    proj = .1 if jogs else .3                                    # a deep cornice overlaps itself round little jogs
    walls = dict(window=win, bay=rng.uniform(3.0, 3.8), margin=1.0, rhythm='even',
                 base=('stone', '#a9a294', .72),
                 belt=('stone', STONE, .2) if n >= 3 or not modern and n >= 2 else None,
                 cornice=None if pitched else (proj, .5, 0, STONE, .0))
    front = dict(rhythm='symmetric')
    if pitched:
        walls['cornice'] = (.2, .4, .6, 'trim', .14)
        mass = b.mass(b.ring, n, 'hip', 28, (18, 36), storey=(3.2, 3.7, 4.3), walls=walls, front=front,
                      overhang=.45, frieze=False, sill=.95, ridge=h)
    else:
        lo = min(3.0, max(2.7, (h - b.found - .7) / n - .2))
        mass = b.mass(b.ring, n, 'flat', 0, storey=(lo, storey, 4.4), walls=walls, front=front, frieze=False,
                      sill=.95, ridge=h, parapet=.8)
    if b.holes:
        mass['holes'] = b.holes
    masses = [mass]
    x = Dr.Extras()
    eave, floors = mass['eave'], mass['floors']
    fh = floors[0]['h']

    # ---- the entrance bay, on the foremost street wall
    door = 'storefront_door' if modern else ('door_fan' if fh >= 3.45 else 'door_double_vic')
    door_near, canopy = None, 'entry_canopy' if modern else None
    taken = None
    runs = Dr.walls_facing(b, b.front_n, 9.0) or Dr.walls_facing(b, b.front_n, 6.0, .35)
    if runs:
        wall = runs[0]
        a, d, nn, L = wall
        W = min(11.0, max(6.6, L * .26))
        u = L / 2
        near = []                                               # where the record draws front steps, the door goes there
        for q in b.stairs:
            v = np.array(q.centroid.coords[0]) - a
            if W / 2 + 1.0 < v @ d < L - W / 2 - 1.0 and -1.0 < v @ nn < 7.0:
                near.append((q.area, float(v @ d)))
        if near:
            u = max(near)[1]
        out = 1.8 if modern else 1.1
        roof = None
        if pitched:                                               # a pediment facing the street
            roof = dict(kind='gable', pitch=28, overhang=.35, axis=(float(nn[0]), float(nn[1])))
        ring = Dr.bay_ring(b, wall, u, W, out, W / 2 + .5 if pitched else 2.5) if L >= W + 3 else None
        if ring:
            taken = (u, W)
            if modern:                                            # a glazed stair and lobby in a stone frame
                bw = dict(slot='stone', color='#cfc9bb', window='lab_window', rhythm='ribbon', bay=1.5, margin=1.0,
                          belt=None, base=('concrete', '#8f8b82', .3), cornice=(.2, .4, 0, '#4d5256', 0.))
                fl = [dict(f, sill=.55) for f in floors]
                if not pitched:
                    fl[-1]['h'] += 1.1
                else:
                    fl[-1]['h'] += .035
            else:
                bw = dict(walls, window='win_arch' if fh >= 2.9 else win, bay=2.3, margin=1.1, rhythm='symmetric',
                          pilasters=True, belt=('stone', STONE, .24))
                if not pitched:
                    bw['cornice'] = (proj + .08, .6, .7, STONE, 0.)
                fl = [dict(f) for f in floors]
                fl[-1]['h'] += .035 if pitched else .8            # its own eave height: soffits never share a plane
            masses.append(Dr.block(ring, b.found, fl, bw, parapet=.8, roof=roof))
        else:
            out = 0.0
        face = a + d * u + nn * out
        door_near = face
        if not canopy:                                            # stone piers, lintel and hood round the door
            top = b.found + (3.337 if door == 'door_fan' else 2.537)
            half = 1.05 if door == 'door_fan' else 1.15

            def surround(w, lod, z0=b.found, top=top, half=half):
                for s in (-1, 1):
                    w.box(s * half, s * (half + .38), -.2, -.02, z0, top, 'stone', STONE, skip='bd')
                w.box(-half - .5, half + .5, -.3, -.02, top, top + .34, 'stone', STONE, skip='b')
                w.box(-half - .62, half + .62, -.55, -.02, top + .34, top + .46, 'stone', '#b0aa9c', skip='b')
            x.local(surround, face, math.atan2(d[1], d[0]))

        # ---- a stair tower towards one end: narrow lights half a storey out of step, standing above the roof
        if not pitched and len(floors) >= 2 and L >= 30:
            tw = 4.6
            side = rng.choice([-1, 1])
            for s in (side, -side):
                ut = L / 2 + s * (L / 2 - tw / 2 - 2.6)
                if taken and abs(ut - taken[0]) < (taken[1] + tw) / 2 + 2.5:
                    continue
                ring = Dr.bay_ring(b, wall, ut, tw, .7, 3.0)
                if not ring:
                    continue
                fl = [dict(h=fh * 1.5, sill=fh * .5 + .5, use='living')] + [dict(h=f['h'], sill=.5, use='living') for f in floors[2:]]
                fl.append(dict(h=eave - b.found + 1.5 - sum(f['h'] for f in fl), sill=.5, use='living'))
                tower = dict(walls, window='win_tall_contemp' if modern else 'win_arch', win_size=None, bay=4.0,
                             margin=1.3, rhythm='even', belt=None, pilasters=None, cornice=(.22, .42, 0, STONE, 0.))
                masses.append(Dr.block(ring, b.found, fl, tower, parapet=.5))
                break
        # ---- end pavilions on a long pitched hall
        elif pitched and L >= 24 and len(floors) >= 2:
            for ue in (3.0, L - 3.0):
                if taken and abs(ue - taken[0]) < (taken[1] + 5) / 2 + 1.5:
                    continue
                ring = Dr.bay_ring(b, wall, ue, 5.2, .5, 2.9)
                if ring:
                    pw = dict(walls, rhythm='paired', bay=3.4, margin=.7, pilasters=None)
                    pf = [dict(f) for f in floors]
                    pf[-1]['h'] += .02
                    masses.append(Dr.block(ring, b.found, pf, pw,
                                           roof=dict(kind='gable', pitch=28, overhang=.35,
                                                     axis=(float(nn[0]), float(nn[1])))))

    # ---- the back: service block, downpipes; the roof: grouped plant
    annex = Dr.service_block(x, b, dict(slot='brick', color=brick, base=('concrete', '#8f8b82', .4)),
                             min(3.6, eave - b.found - .6)) if eave - b.found >= 3.9 else None
    if annex:
        masses.append(annex)
    if not pitched:
        Dr.downpipes(x, b, eave, spare=[m['ring'] for m in masses[1:]])
        deck = Polygon(b.ring, b.holes).buffer(0)
        for m in masses[1:]:
            deck = deck.difference(Polygon(m['ring']).buffer(1.0))
        Dr.plant(x, b, deck, eave + .05, rng, b.area)

    # ---- a second material where the building really changes, and the wall finish its use calls for
    cls = Ld.use_class(b)
    r2 = random.Random(zlib.crc32(b.id.encode()) + 1)
    wall = ('brick', brick)
    clad = []
    if cls == 'home' and h <= 12:                               # a big house or two-family: boards, not a college hall
        wall = ('clapboard', C.colour(r2))
        for M in masses:
            if M['walls'].get('slot') in (None, 'brick'):
                M['walls'].pop('slot', None)
                M['walls'].pop('color', None)
                M['walls']['belt'] = None
    elif modern:
        cls = 'modern' if cls == 'hall' else cls
        how = r2.choice(['precast', 'metal', 'block', 'plain'])
        if how == 'precast':
            clad = [('ground', 'concrete', r2.choice(['#bdb9ae', '#aaa69c', '#c8c1b0']))]
        elif how == 'metal' and len(floors) >= 3:
            clad = [('top', 'metal_panel', r2.choice(['#a7adb0', '#c9c6bb', '#6f7a80']))]
        elif how == 'block':
            clad = [('ground', 'block', r2.choice(['#9d978c', '#a89f8e']))]
        if annex:
            annex['walls'].update(slot='block', color='#a39d91')
    elif b.area > 350 and len(floors) >= 2:
        how = r2.choice(['stone', 'bond', 'stucco', 'plain', 'plain'])
        if how == 'stone':
            clad = [('ground', 'stone', r2.choice(['#8d857a', '#7b5b4e', '#a29b8d']))]
        elif how == 'bond':                                     # a darker ground storey laid in another brick
            clad = [('ground', 'brick', r2.choice(['#6b3a31', '#74453a']))]
        elif how == 'stucco' and not pitched and len(floors) >= 3:
            clad = [('top', 'stucco', '#c9bea8')]

    D = dict(
        scheme=rng.choice([0, 1, 11, 6]), masses=masses, wall=wall,
        roof=('roof_slate', rng.choice(['#4a4d54', '#55514f', '#3f464c'])) if pitched else ('roof_membrane', '#5d5e61'),
        foundation=('stone', '#9b958a'),
        door=door, door_at=.5, door_near=None if door_near is None else (float(door_near[0]), float(door_near[1])),
        back_door='service_door', stoop='steps_wide_4', porch=dict(post='column_tuscan', rail=None, roof=('roof_seam', '#6d7276')),
        canopy=canopy, rooftop=None, pieces=x.pieces, shell=x.shell,
        chimneys=[dict(kit='chimney_wide', at=.12), dict(kit='chimney_wide', at=.88)] if pitched and not modern else [],
        downspouts=pitched,
        extras=[dict(kit='electric_meter', edge='back', near=.1), dict(kit='gas_meter', edge='back', near=.9)],
    )
    return Ld.finish(b, D, cls, clad=clad, basement=not modern and cls == 'hall')
