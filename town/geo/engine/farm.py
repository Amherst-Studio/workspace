"""Farm buildings and long sheds: which record is one, and of which kind.   ./run.sh py engine/farm.py [--ids kind]

The records call most of them 'house', and give them the style and year of the house on the same lot. Their measured
shape tells them apart: outline, ridge and eaves of the laser scans (records/hadley-heights.json, records/roofs.json).
  tobacco     a plain rectangle 8.5 to 12 m wide, eaves near 5.2 m, ridge 7 to 10 m
  greenhouse  a rectangle that the laser goes through, or a low arch beside such ones
  storage     rows of rented storage rooms: flat, 3.3 m high, up to 97 m long
  hall        a wide plain hall: riding, produce, machinery
  shed        a low rectangle on a farm: equipment
  bin         round, on a farm: a grain bin. Elsewhere round is a tank (high walls) or a dome (road salt)
  barn        what is left on farm land without a house style: higher, or of several parts
Everything else is None: really a house, a shop, a school. Such a record never reaches the builders (engine/farmbuild.py)."""
import json, math, os, sys
from shapely.geometry import Polygon

G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FARM = ('agricultur', 'crops', 'pasture', 'tobacco', 'farm', 'nurser')
HOMES = ('family', 'accessory land', 'multiple houses')
TOWNISH = ('housing', 'apartment', 'office', 'retail', 'school', 'elementary', 'church', 'eating', 'shopping', 'stores')
STORE = ('storage, warehouse', 'warehouses for storage')
# The assessor's house style belongs to the parcel. The 2023 review and
# 2025 CIR show separate farm buildings here (see FARMS.md). Match only
# the inspected outlines. usable() still gives authored models priority.
REVIEWED_BARNS = {'ma-111099_904418', 'ma-112340_906565'}
_data = None


def data():
    global _data
    if _data is None:
        j = lambda n: json.load(open(f'{G}/records/{n}'))
        records = j('buildings.json')
        recs = [r for r in records if r['town'] == 'hadley']
        own = {f[:-4] for f in os.listdir(G + '/out/landmarks') if f.endswith('.npz')}
        skip = j('hadley-heights-skip.json')
        own |= set(skip['protected']) | set(skip['own_model'])
        _data = dict(H=j('hadley-heights.json'), F=j('roofs.json'), own=own, glass={}, kind={})
        for r in recs:                                       # sure greenhouses first: their neighbours are judged by them
            if clear(r):
                _data['glass'][r['id']] = shape(r)
        _data['recs'] = recs
        _data['at'] = {}
        for r in recs:
            x, y = Polygon(r['ring']).centroid.coords[0]
            _data['at'][r['id']] = (r['origin'][0] + x, y - r['origin'][1])
        _data['all'] = {r['id']: kind(r) for r in recs}
        _data['amherst'] = amherst(records, own, _data['F'])
    return _data


def near_other(rec, ring, gap):
    """Does a polygon (record metres) come nearer than gap to another building?"""
    D = data()
    ox, oy = rec['origin'][0], -rec['origin'][1]
    q = Polygon([(float(p[0]) + ox, float(p[1]) + oy) for p in ring])
    x, y = D['at'][rec['id']]
    for r in D['recs']:
        if r['id'] != rec['id'] and math.dist(D['at'][r['id']], (x, y)) < 140:
            if q.distance(Polygon([(p[0] + r['origin'][0], p[1] - r['origin'][1]) for p in r['ring']]).buffer(0)) < gap:
                return True
    return False


def towards_others(rec, reach=90):
    """Unit vector to the middle of the buildings round it: where the farm yard is."""
    D = data()
    x, y = D['at'][rec['id']]
    v = [(p[0] - x, p[1] - y) for i, p in D['at'].items() if i != rec['id'] and math.dist(p, (x, y)) < reach]
    a, b = (sum(q[0] for q in v), sum(q[1] for q in v)) if v else (0., 1.)
    d = math.hypot(a, b) or 1.
    return a / d, b / d


def shape(rec):
    c = list(Polygon(rec['ring']).minimum_rotated_rectangle.exterior.coords)
    a, b = math.dist(c[0], c[1]), math.dist(c[1], c[2])
    i = 0 if a >= b else 1
    th = math.degrees(math.atan2(c[i + 1][1] - c[i][1], c[i + 1][0] - c[i][0])) % 180
    x, y = Polygon(rec['ring']).centroid.coords[0]
    return dict(L=max(a, b), W=min(a, b), fill=rec['area'] / max(1., a * b), th=th,
                x=rec['origin'][0] + x, y=y - rec['origin'][1])


def usable(rec):
    return rec['town'] == 'hadley' and not rec.get('protected') and rec['id'] not in _data['own']


def clear(rec):
    h = _data['H'].get(rec['id'], {}) if _data else {}
    s = shape(rec)
    return usable(rec) and 'greenhouse' in (h.get('why') or '') and s['fill'] > .93 and s['L'] >= 9 and s['W'] >= 4 \
        and (h.get('ridge') or 3) >= 2.4


def amherst(records, own, roofs):
    """Classify only unstyled agricultural structures in the measured Amherst stock.

    Keep colours and building groups separate from Hadley. Mixed businesses,
    houses on farms and plots merely beside a field do not qualify. FARMS.md
    lists the aerial checks for the parallel rows of ribbed structures.
    """
    kinds, at, tunnels = {}, {}, {}
    for rec in records:
        key = rec['id']
        if (rec['town'] != 'amherst' or rec.get('protected') or key in own or rec['kind'] != 'large'
                or not (rec.get('use') or '').startswith('Agricultural/Horticultural Land')
                or any(rec.get(k) for k in ('name', 'style', 'stories', 'decks', 'stairs', 'porches', 'holes'))
                or len(rec['ring']) != 4 or rec['street'] < 10):
            continue
        s = shape(rec)
        L, W = s['L'], s['W']
        if s['fill'] < .995 or L < 18:
            continue
        at[key] = (s['x'], s['y'])
        f = roofs.get(key)
        if not f:
            if rec.get('height') is None and 7 <= W <= 10 and 25 <= L <= 65 and L / W >= 2.8:
                tunnels[key] = s
            continue
        if (f.get('kind') != 'gable' or len(f.get('parts') or []) != 1 or f.get('confidence', 0) < .9
                or f.get('chimney') or f.get('dormers') or L / W < 1.7):
            continue
        eave, ridge = f['eave'], f['ridge']
        if 4 <= eave <= 6.5 and 7 <= ridge <= 10.5 and ridge - eave >= 2.5:
            if 8.5 <= W <= 12 and L / W >= 2.3:
                kinds[key] = 'tobacco'
            elif 9 <= W <= 16:
                kinds[key] = 'barn' if W < 14 else 'hall'

    # Parallel, similarly sized arches with a separate aisle, side by side.
    # The two ends of each candidate row must be nearly aligned.
    for key, a in tunnels.items():
        for other, b in tunnels.items():
            turn = (b['th'] - a['th'] + 90) % 180 - 90
            if other == key or abs(a['L'] - b['L']) > 4 or abs(turn) > 4:
                continue
            th = math.radians(a['th'] + turn / 2)
            u, v = math.cos(th), math.sin(th)
            dx, dy = b['x'] - a['x'], b['y'] - a['y']
            aisle = abs(dx * v - dy * u) - (a['W'] + b['W']) / 2
            if 1 <= aisle <= 8 and abs(dx * u + dy * v) <= 6:
                kinds[key] = 'greenhouse'
                break
    return dict(all=kinds, at=at, matched={r['id']: r for r in records if r['id'] in kinds})


def district(rec):
    D = data()
    return D['amherst'] if rec['town'] == 'amherst' else D


def kind(rec):
    """One of the kinds above, or None."""
    if rec['town'] == 'amherst':
        A = district(rec)
        return A['all'][rec['id']] if A['matched'].get(rec['id']) == rec else None
    if rec['town'] != 'hadley':
        return None
    D = data()
    if rec['id'] not in D['kind']:
        D['kind'][rec['id']] = _kind(rec, D) if usable(rec) else None
    return D['kind'][rec['id']]


def _kind(rec, D):
    if rec['id'] in REVIEWED_BARNS:
        return 'barn'
    if rec['id'] in D['glass']:
        return 'greenhouse'
    h, f, s = D['H'].get(rec['id'], {}), D['F'].get(rec['id']) or {}, shape(rec)
    use = (rec.get('use') or '').lower()
    L, W, fill, st = s['L'], s['W'], s['fill'], rec.get('style')
    ridge = h.get('ridge') if h.get('q') in ('A', 'B') else f.get('ridge') or h.get('ridge')
    eave = f.get('eave') or h.get('eave')
    farm, home, store = (any(w in use for w in t) for t in (FARM, HOMES, STORE))
    P = rec['ring']
    if len(P) >= 7 and 4 * math.pi * rec['area'] / sum(math.dist(p, q) for p, q in zip(P, P[1:] + P[:1])) ** 2 > .92 \
            and 20 < rec['area'] < 400 and L / W < 1.15 and not st and (ridge or 7) >= 7:
        return 'bin' if farm else 'tank' if (eave or 0) > .6 * (ridge or 9) else 'dome'
    rect = fill >= .95 and len(rec['ring']) <= 8
    flat = h.get('roof') == 'flat' and f.get('kind') in ('flat', None)
    if rec['kind'] == 'outbuilding' or L < 18 or (rec.get('name') or '') != '':
        return None
    if rect and W <= 11 and L / W >= 2.5 and (ridge or 3) <= 5.2 and (eave or 0) < 2.7 and not flat:   # a thin arch
        for g in D['glass'].values():
            turn = abs((g['th'] - s['th'] + 90) % 180 - 90)
            if math.hypot(g['x'] - s['x'], g['y'] - s['y']) < 60 and turn < 6:
                return 'greenhouse'
    if ridge is None:
        return None
    low = f.get('eave') or eave or 0
    plain = not st and not rec['porches'] and not rec.get('stories')
    steep = not flat and ridge - low >= 1.7
    if plain and store and flat and low < 3.6 and (ridge < 4.2 or f.get('kind') == 'flat') and L >= 25 and (W < 14 or fill < .6):
        return 'storage'
    if rect and plain and (farm or home) and ridge <= 5.1 and low < 3 and W <= 12.2 and L / W >= 2.4 \
            and (not f.get('kind') or farm and W <= 11.2):
        return 'greenhouse'                                  # an arch from the ground up
    if plain and farm and ridge < 4.7 and low < 2.7 and L >= 25:
        return 'greenhouse'                                  # several arches side by side
    if rect and fill >= .97 and steep and 7.4 <= W <= 13.4 and 6.8 <= ridge <= 10.8 and 3.8 <= low <= 7.1 \
            and not any(w in use for w in TOWNISH) \
            and not rec['porches'] and f.get('kind') != 'hip' and (W >= 8.4 or L >= 27) and (L >= 25 or plain and W <= 12.2) \
            and not (st and ((h.get('eave') or 9) < 3.6 or L < 27 or L / W < 2.75
                              or not f.get('kind') and low < 4.4)):
        return 'tobacco'
    if rect and steep and plain and L / W > 5 and ridge > 6.8 and low > 5 and farm:
        return 'tobacco'                                     # one half of a shed whose outline was drawn too narrow
    if plain and farm and steep and fill >= .6 and 6.8 <= ridge <= 10 and low >= 4.6 and L >= 30 and L / W >= 2 \
            and len(rec['ring']) <= 10 and rec['kind'] == 'house':
        return 'tobacco'                                     # a shed with a lean-to
    if not plain or fill < .53 and rec['street'] < 30 and L < 70:       # house, ell and barn in one outline
        return None
    if rec['kind'] == 'large' and 'umass' in use and 8.5 <= ridge < 11 and low < 3.9 and f.get('kind') == 'gable':
        return 'barn'                                        # the college farm: high roofs down to low eaves
    if not (farm or home or store) or f.get('kind') == 'hip' and rec['kind'] != 'large':
        return None
    big = rec['kind'] == 'large'
    if (L < 25 or rec['area'] < 200) and not (big and farm):
        return None
    if farm and not flat and rect and ridge < 6.7 and low >= 2.6 and W < 14:
        return 'shed'
    if rect and W >= 14 and ridge >= 5 and (farm or big):
        return 'hall'
    if farm and flat and rect and W < 14:
        return 'shed'
    if rect and farm or big and farm:
        return 'barn'
    if big and fill >= .85 and steep and ridge >= 7 and rec['street'] >= 60 and not store:
        return 'hall'
    if big and fill >= .72 and ridge >= 6 and W < 21 and L / W >= 2.4 and not store:
        return 'barn'
    if farm and fill >= .76 and len(rec['ring']) <= 9 and (rec['street'] >= 30 or W >= 14 and L / W > 3 or W >= 19):
        return 'barn'
    return None


if __name__ == '__main__':
    import collections
    recs = json.load(open(G + '/records/buildings.json'))
    K = {r['id']: kind(r) for r in recs}
    long = {r['id'] for r in recs if data() and usable(r) and r['area'] > 200 and shape(r)['L'] > 25}
    if '--amherst' in sys.argv:
        print(*sorted(data()['amherst']['all']))
    elif '--ids' in sys.argv:
        print(*[i for i, k in K.items() if k == sys.argv[-1]])
    else:
        print('farm buildings', dict(collections.Counter(k for k in K.values() if k).most_common()))
        print('of the', len(long), 'over 200 m2 and 25 m:', dict(collections.Counter(K[i] or 'house or shop' for i in long).most_common()))
