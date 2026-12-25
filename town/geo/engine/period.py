"""What the year of a house says about its looks (HOUSES.md). Everything here is chosen from the facts in the record
and a fixed seed per id and purpose, so one house always comes out the same and one choice never shifts another.

  look = period.Look(b)            b: compile.Building
  look.year, look.dated            the record's year; without one, what the nearest dated houses say (inferred)
  look.era                         'colonial' <1790 | 'federal' <1830 | 'greek' <1865 | 'victorian' <1905 | 'early' <1945
                                   | 'postwar' <1970 | 'seventies' <1985 | 'late' <2005 | 'recent'
  look.rng('garage')               a random.Random of its own for each purpose
  look.pick('garage', [(value, weight)..])
"""
import json, math, os, random, zlib

G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ERAS = [(1790, 'colonial'), (1830, 'federal'), (1865, 'greek'), (1905, 'victorian'), (1945, 'early'), (1970, 'postwar'),
        (1985, 'seventies'), (2005, 'late'), (9999, 'recent')]
_near = _homes = None


def era_of(year):
    return next(e for y, e in ERAS if year < y)


def index(recs):
    """Dated houses by 200 m cell, to guess the year of an undated one."""
    global _near, _homes
    _near, _homes = {}, {}
    for r in recs:
        if r['kind'] == 'house':
            x, y = r['origin'][:2]
            _homes.setdefault((int(x // 50), int(y // 50)), []).append(r)
            if r.get('year'):
                _near.setdefault((int(x // 200), int(y // 200)), []).append((x, y, r['year'], r['id']))


def home_of(rec):
    """Look of the house an outbuilding belongs to: the nearest one within 45 m, None without one."""
    x, y = rec['origin'][:2]
    neighbours_year(rec) if _near is None else None
    i, j = int(x // 50), int(y // 50)
    near = [(math.hypot(r['origin'][0] - x, r['origin'][1] - y), r['id'], r) for u in range(i - 1, i + 2)
            for v in range(j - 1, j + 2) for r in _homes.get((u, v), [])]
    d, _, r = min(near, key=lambda q: q[:2], default=(99, 0, None))
    return Look(rec=r) if d < 45 else None


def neighbours_year(rec):
    """Middle year of the five nearest dated houses within 400 m, else 1960, about the middle of the two towns."""
    if _near is None:
        index(json.load(open(G + '/records/buildings.json')))
    x, y = rec['origin'][:2]
    i, j = int(x // 200), int(y // 200)
    near = sorted((math.hypot(a - x, c - y), yr, k) for u in range(i - 2, i + 3) for v in range(j - 2, j + 3)
                  for a, c, yr, k in _near.get((u, v), []) if k != rec['id'])
    near = [q for q in near[:5] if q[0] < 400]
    return sorted(q[1] for q in near)[len(near) // 2] if near else 1960


class Look:
    def __init__(s, b=None, rec=None):
        rec = rec or b.rec
        s.id = rec['id']
        s.dated = bool(rec.get('year'))
        s.year = rec.get('year') or neighbours_year(rec)
        s.era = era_of(s.year)
        s.old = s.year < 1905

    def rng(s, purpose):
        return random.Random(zlib.crc32(f'{s.id}/{purpose}'.encode()))

    def pick(s, purpose, table):
        return s.rng(purpose).choices([v for v, _ in table], [w for _, w in table])[0]


def spend(rng, n=0):
    """Draws from a style's own rng what an older choice of colour or sash used to draw, so that the plan of the house
    (cuts, wings, bays), which is drawn from the same rng afterwards, stays as it was matched with the scan."""
    return rng.choice(range(n)) if n else rng.random()


def shade(hexs, f):
    """A colour darker (f<1) or lighter (f>1)."""
    return '#' + ''.join(f'{max(0, min(255, round(int(hexs[i:i + 2], 16) * f))):02x}' for i in (1, 3, 5))


# ---- garage doors: white or almond steel on most, stained or brown boards on older and 1970s houses

GARAGE = [('#e9e8e2', 46), ('#d9d0bb', 18), ('#c4b9a2', 8), ('#8d8f8e', 7), ('#6b5138', 7), ('wall', 10), ('#4c3d30', 4)]
GARAGE_OLD = [('#e4e2da', 34), ('#7a6248', 14), ('#5d4a38', 12), ('#6d322b', 8), ('#8a8880', 10), ('wall', 22)]


def garage_door(look, wall):
    """-> dict(color, kind 'raised'|'flush'|'boards'|'carriage', lites)"""
    r = look.rng('garage')
    table = GARAGE_OLD if look.year < 1945 else GARAGE
    col = r.choices([c for c, _ in table], [w for _, w in table])[0]
    if look.era == 'seventies' and r.random() < .3:
        col = '#5b4635'
    if col == 'wall':
        col = wall
    if look.year < 1945:
        kind = r.choices(['boards', 'raised', 'carriage'], [4, 4, 2])[0]
    elif look.year >= 2000:
        kind = r.choices(['raised', 'carriage', 'flush'], [6, 3, 1])[0]
    else:
        kind = r.choices(['raised', 'flush', 'boards'], [6, 3, 1])[0]
    return dict(color=col, kind=kind, lites=r.random() < (.8 if kind == 'carriage' else .45))


# ---- siding, roof, foundation and paint by period. Weights are a judgement from the text sources in HOUSES.md, not a
# count: white leads in every period, strong colours are rare, stains belong to the 1970s, vinyl tints to 1985 and later.

WHITE, CREAM = '#e4e2da', '#dcd5bf'
SHINGLE = [('#8b857a', 4), ('#9a9284', 4), ('#7b6a57', 2), ('#a08a6c', 1)]                  # weathered to fresh cedar
SIDING = {
    'old': [(WHITE, 46), (CREAM, 9), ('#80443a', 7), ('#c7b993', 5), ('#b2b2aa', 7), ('#9fa29d', 5), ('#bfb6a4', 6),
            ('#8f978d', 4), ('#7a8378', 2), ('#959ea1', 4)],
    'early': [(WHITE, 38), (CREAM, 11), ('#c0c2bc', 9), ('#a6a9a5', 6), ('#bbb19d', 8), ('#a0a897', 6), ('#9d9482', 5),
              ('#9ba6a9', 5), ('#80443a', 3), ('#cdc3a0', 5)],
    'postwar': [(WHITE, 34), (CREAM, 10), ('#d4cbad', 8), ('#c8c9c5', 9), ('#b0b5b4', 6), ('#a5b0b2', 7), ('#b2b8a7', 6),
                ('#c1b7a2', 8), ('#80443a', 4), ('#9b8f80', 4)],
    'seventies': [(WHITE, 18), (CREAM, 10), ('#9a8a76', 11), ('#8c7d6b', 9), ('#b7a991', 11), ('#a8a8a0', 9),
                  ('#82483d', 7), ('#949b8c', 6), ('#9da4a4', 7), ('#c6bea8', 8)],
    'late': [(WHITE, 24), ('#d9d4c4', 13), ('#cfc7b4', 12), ('#c5c6c2', 11), ('#b1b5b4', 8), ('#adb6b7', 8),
             ('#d6ceb0', 7), ('#b1b6a6', 7), ('#bab19f', 7), ('#959c9f', 3)],
    'recent': [(WHITE, 22), ('#cec9bc', 10), ('#b4b5b0', 12), ('#9d9f9e', 11), ('#b9b19f', 9), ('#a3ab9c', 7),
               ('#899399', 7), ('#7b8081', 5), ('#a1abae', 7), ('#cbc6af', 6)]}
STAINS = [('#9e9990', 5), ('#918373', 4), ('#a49885', 4), ('#827567', 3), ('#a0a394', 2), ('#8b8f8f', 2), ('#afaca2', 4),
          ('#7b7770', 1), ('#beb9ac', 2)]                                                   # vertical boards, 1965 on
# asphalt is renewed every 20 to 30 years, so its colour says little about the age of the house
ASPHALT = [('#4a4b4e', 24), ('#3d3e42', 14), ('#5a534b', 20), ('#66625b', 10), ('#54483e', 9), ('#67686a', 12),
           ('#76746e', 4), ('#4d5450', 4)]


def group(look):
    return 'old' if look.year < 1905 else look.era


def siding(look, shingles=0.):
    """(slot, colour) of the walls; shingles: the chance of weathered or stained wood shingles."""
    r = look.rng('siding')
    if r.random() < shingles:
        return 'wall_shingle', r.choices([c for c, _ in SHINGLE], [w for _, w in SHINGLE])[0]
    t = SIDING[group(look)]
    return 'clapboard', r.choices([c for c, _ in t], [w for _, w in t])[0]


def stain(look):
    return look.pick('siding', STAINS)


def second(look, wall):
    """A colour next to the wall's, for a wing or a lower storey: the same paint darker or lighter, or plain shingles."""
    r = look.rng('second')
    return shade(wall, r.choice([.72, .8, .86])) if light(wall) > 120 else shade(wall, 1.25)


def light(hexs):
    return sum(int(hexs[i:i + 2], 16) * w for i, w in ((1, .3), (3, .59), (5, .11)))


def roofing(look):
    """(slot, colour). Slate and standing seam stay on some houses built before 1930."""
    r = look.rng('roof')
    if look.year < 1930:
        x = r.random()
        if x < .1 and look.year > 1850:
            return 'roof_slate', r.choice(['#55565c', '#4f5458', '#5a5554'])
        if x < .19:
            return 'roof_seam', r.choice(['#7d8180', '#6d7276', '#5d4a44', '#5c645f'])
    return 'roof_asphalt', r.choices([c for c, _ in ASPHALT], [w for _, w in ASPHALT])[0]


def foundation(look):
    """(slot, colour): fieldstone and granite, then brick, then rusticated block, then poured concrete."""
    r = look.rng('foundation')
    if look.year < 1830:
        t = [(('stone', '#8a857b'), 7), (('stone', '#9b978d'), 2), (('brick', '#80584a'), 1)]
    elif look.year < 1905:
        t = [(('brick', '#80584a'), 5), (('stone', '#8a857b'), 3), (('stone', '#9b978d'), 2)]
    elif look.year < 1935:
        t = [(('block', '#a09c93'), 4), (('brick', '#80584a'), 2), (('stone', '#8a857b'), 2), (('concrete', '#a5a198'), 3)]
    else:
        t = [(('concrete', '#bab7ae'), 6), (('concrete', '#aaa79e'), 4), (('concrete', '#c6c2b8'), 3)]
    return r.choices([v for v, _ in t], [w for _, w in t])[0]


def paint(look, wall):
    """Index into lib/schemes.json that goes with this wall: trim, shutters and front door."""
    r = look.rng('paint')
    red = int(wall[1:3], 16) - int(wall[5:7], 16)
    if light(wall) < 118 and red > 14 or red > 20 and light(wall) < 150 and look.year >= 1965:                    # brown stains and barn red
        t = [(6, 4), (0, 3), (5, 3), (1, 1)] if red < 60 else [(0, 4), (5, 4), (1, 3)]
    elif wall == WHITE:
        t = [(1, 9), (0, 7), (4, 4), (3, 3), (9, 2), (2, 1)]
    elif look.year < 1905:
        t = [(0, 4), (1, 4), (4, 2), (3, 1), (5, 2), (9, 1)]
    elif look.year < 1970:
        t = [(1, 4), (0, 3), (4, 2), (3, 2), (5, 3), (2, 1), (9, 1)]
    else:
        t = [(1, 4), (0, 2), (5, 5), (9, 2), (11, 2), (3, 1), (2, 1), (7, 1)]
    return r.choices([v for v, _ in t], [w for _, w in t])[0]


def sash(look):
    """The double-hung kit piece: small panes on old houses, 2 over 2 on Victorians, 6 over 1 on the 1910s to 1930s, then
    snap-in 6 over 6 grilles or none. Many old houses carry replacement sash of 1 over 1."""
    y = look.year
    if y < 1790:
        t = [('win_dh_12x12', 6), ('win_dh_6x6', 4)]
    elif y < 1860:
        t = [('win_dh_6x6', 7), ('win_dh_12x12', 1), ('win_dh_2x2', 2)]
    elif y < 1905:
        t = [('win_dh_2x2', 7), ('win_dh_6x6', 1), ('win_dh_1x1', 2)]
    elif y < 1945:
        t = [('win_dh_6x1', 6), ('win_dh_6x6', 2), ('win_dh_1x1', 2)]
    elif y < 1970:
        t = [('win_dh_6x6', 5), ('win_dh_1x1', 3), ('win_dh_2x2', 2)]
    else:
        t = [('win_dh_6x6', 5), ('win_dh_1x1', 5)]
    return look.pick('sash', t)


BRICK = [('#8f5a4a', 4), ('#94503f', 3), ('#7d4a3e', 3), ('#a0705e', 1)]


def chimney(look, wall):
    """-> dict(half (along, across the ridge), slot, color, cap 'corbel'|'slab'|'chase', flues). Before 1830 one broad
    stack serves all hearths; Victorian ones are slim; later ones carry clay flues on a concrete cap; from 1978 on many are
    a metal flue boxed in with the siding."""
    r = look.rng('chimney')
    brick = r.choices([c for c, _ in BRICK], [w for _, w in BRICK])[0]
    if look.year < 1830:
        return dict(half=(.55, .42), slot='brick', color=brick, cap='corbel', flues=0)
    if look.year < 1905:
        return dict(half=(.32, .3), slot='brick', color=brick, cap='corbel', flues=0)
    if look.year >= 1978 and r.random() < .45:
        return dict(half=(.48, .36), slot=wall[0], color=wall[1], cap='chase', flues=1)
    stone = 1940 < look.year < 1980 and r.random() < .08
    return dict(half=(r.choice([.36, .45, .52]), .3), slot='stone' if stone else 'brick', color='#99948a' if stone else brick,
                cap='slab', flues=r.choice([1, 1, 2]))


def brick(look):
    return look.pick('brick', BRICK)


def outside(look):
    """Does this house's end chimney stand outside the wall? Common from 1920 to 1990, never on old houses."""
    return look.year >= 1915 and look.rng('outside').random() < .6


SHUTTERS = [('#26292b', 8), ('#2b3a33', 5), ('#4c2b2b', 3), ('#2d3a4a', 3), ('#4b4640', 2), ('#5d6b66', 1)]


def shutter(look, wall):
    dark = [(c, w) for c, w in SHUTTERS if abs(light(c) - light(wall)) > 45]
    return look.pick('shutter', dark) if dark else '#e4e2da'


def cellar(look):
    """dict(gap: every how many-th window has one below it, None for none; frame colour)."""
    r = look.rng('cellar')
    return dict(gap=None if r.random() < .12 else r.choice([1, 2]), frame='trim' if r.random() < .6 else '#8a8983')


def keeps(look, kit):
    """Does this house have the thing its style lists beside the walls? Not every back yard has a condenser and a hatch."""
    late = look.year >= 1985
    share = dict(ac_condenser=.6 if late else .3, bulkhead_door=.45 if late else .7, gas_meter=.4, oil_fill=.6, woodpile=.7,
                 hose_bib=.7).get(kit, 1)
    return look.rng('keeps ' + kit).random() < share


def gutters(look):
    r = look.rng('gutters')
    return r.random() < (.45 if look.old else .8)


def board(look):
    """Width of the corner boards: broad on Greek Revival and Victorian houses, the thin strip of vinyl siding later."""
    r = look.rng('board')
    lo, hi = dict(greek=(.2, .28), victorian=(.13, .18), federal=(.12, .16), colonial=(.11, .14), early=(.1, .13),
                  postwar=(.09, .12)).get(look.era, (.08, .1))
    return round(r.uniform(lo, hi), 3)


def feature(look):
    """The living-room window of a ranch, raised ranch or split level: a picture window between narrow sash, else a pair,
    a bay or a bow."""
    return look.pick('feature', [('win_picture_flank', 11), ('win_dh_pair', 4), ('win_bow', 3), ('win_bay', 2)]
                     if look.year < 1985 else [('win_picture_flank', 5), ('win_dh_pair', 5), ('win_bay', 3), ('win_casement_pair', 2)])


def entrance(look, style):
    """What frames the front door where no porch covers it (HOUSES.md):
    'frame'     pilasters, an entablature and a cap, on old houses and the colonial revival
    'pediment'  the same with a small gable
    'hood'      a little gable on two brackets
    'shed'      a sloping hood on two brackets
    'portico'   a gable on two posts over the landing
    None        plain casing, or the main eave shelters it"""
    era = look.era
    if style in ('ranch', 'split_level', 'contemporary'):
        t = [(None, 8), ('shed', 1), ('hood', 1)]
    elif look.year < 1830:
        t = [('frame', 6), ('pediment', 2), (None, 2)]
    elif look.year < 1905:
        t = [('frame', 5), ('hood', 2), ('portico', 1), ('shed', 1), (None, 1)]
    elif style == 'cape_cod':
        t = [(None, 4), ('frame', 3), ('hood', 2), ('pediment', 1), ('portico', 1)]
    else:
        t = [('frame', 4), ('portico', 3), ('pediment', 2), ('hood', 2), (None, 2)]
    return look.pick('entrance', t)
