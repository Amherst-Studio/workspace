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
_near = None


def era_of(year):
    return next(e for y, e in ERAS if year < y)


def index(recs):
    """Dated houses by 200 m cell, to guess the year of an undated one."""
    global _near
    _near = {}
    for r in recs:
        if r['kind'] == 'house' and r.get('year'):
            x, y = r['origin'][:2]
            _near.setdefault((int(x // 200), int(y // 200)), []).append((x, y, r['year'], r['id']))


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
    def __init__(s, b):
        s.id = b.rec['id']
        s.dated = bool(b.year)
        s.year = b.year or neighbours_year(b.rec)
        s.era = era_of(s.year)
        s.old = s.year < 1905

    def rng(s, purpose):
        return random.Random(zlib.crc32(f'{s.id}/{purpose}'.encode()))

    def pick(s, purpose, table):
        return s.rng(purpose).choices([v for v, _ in table], [w for _, w in table])[0]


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
