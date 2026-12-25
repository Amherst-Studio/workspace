"""Review tools for the ordinary houses (HOUSES.md). Run through run.sh py from town/geo:

  cloud/houses.py pick                              writes cloud/houses_samples.json: tune (60), check (60), scan (200)
  cloud/houses.py more <name> <seed>                adds a sample of 60 homes that no other sample holds
  cloud/houses.py merge <shells dir> <out dir> ids  one npz per house: shell + kit pieces + the game's ground round it,
                                                    street front to -Y, for cloud/houses_render.py
  cloud/houses.py sheet <out.jpg> <before dir> <after dir|-> ids      pictures side by side (street, three)
  cloud/houses.py stats <shells dir> [ids]          triangles, near and far, with and without the kit pieces
  cloud/houses.py fetch ids|scan                    2015 laser scan points of these houses -> out/tmp/scan/<id>.npz
  cloud/houses.py match <shells dir> ids|scan [--json f]   share of the roof within 0.75 m of the scan (lib/scan.py)
"""
import os, sys, json, math, random, zlib, collections
import numpy as np

G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [G + '/lib', G + '/engine']
from mesh import load, SLOTS
SAMPLES = G + '/cloud/houses_samples.json'
SCANS = G + '/out/tmp/scan'
GROUPS = {
    'Ranch': ('ranch', ['Ranch', None]), 'Cape': ('cape_cod', ['Cape Cod', 'Antique Cape', 'Bungalow']),
    'Colonial': ('colonial', ['Colonial', 'Dutch Colonial', 'Georgian Colon', 'Antique Coloni', 'ANTIQUE', 'Saltbox', 'Gambrel', None]),
    'Farmhouse': ('farmhouse', ['Farmhouse', 'Conventional', 'Old Style', 'Family Conver.', 'Victorian']),
    'Raised and split': ('raised_ranch', ['Raised Ranch', 'Split-Level']),
    'Contemporary': ('contemporary', ['Contemporary', 'Modern/Contemp'])}


def records():
    return json.load(open(G + '/records/buildings.json'))


def ordinary(recs):
    own = {f[:-4] for f in os.listdir(G + '/out/landmarks') if f.endswith('.npz')}
    return [r for r in recs if r['kind'] == 'house' and not r['protected'] and r['id'] not in own]


def decade(r):
    return r['year'] // 10 * 10 if r.get('year') else 0


def pick():
    """Ten houses of each main style; within a style spread over town and decade in their true shares."""
    import compile as C
    recs = ordinary(records())
    rng = random.Random(20261225)
    out = {'tune': {}, 'check': {}}
    for name, (module, styles) in GROUPS.items():
        pool = [r for r in recs if r['style'] in styles and r['area'] >= 60
                and (r['style'] or C.pick_style(r)[0] == module)]
        rng.shuffle(pool)
        # every n-th house of the list ordered by town and year: town and decade come out in their true shares
        pool.sort(key=lambda r: (r['town'], decade(r), zlib.crc32(r['id'].encode())))
        got = [pool[int((i + rng.random()) * len(pool) / 20)]['id'] for i in range(20)]
        out['tune'][name], out['check'][name] = got[::2], got[1::2]
    used = {i for g in out.values() for v in g.values() for i in v}
    fits = json.load(open(G + '/records/roofs.json'))
    rest = [r['id'] for r in recs if r['id'] not in used and r['id'] in fits and r['area'] >= 60]
    out['scan'] = rng.sample(rest, 200)
    json.dump(out, open(SAMPLES, 'w'), indent=1)
    R = {r['id']: r for r in recs}
    for part in ('tune', 'check'):
        for k, v in out[part].items():
            print(part, k.ljust(17), ' '.join(f"{R[i]['town'][0]}{decade(R[i]) or '?'}" for i in v))


def pick_more(name, seed):
    """Another ten of each main style that no sample holds yet, added to the samples under this name."""
    import compile as C
    out = json.load(open(SAMPLES))
    if name in out:
        sys.exit(f'{name} exists already')
    used = {i for v in out.values() for i in (v if isinstance(v, list) else [k for g in v.values() for k in g])}
    recs, rng, new = [r for r in ordinary(records()) if r['id'] not in used and r['area'] >= 60], random.Random(int(seed)), {}
    for group, (module, styles) in GROUPS.items():
        pool = [r for r in recs if r['style'] in styles and (r['style'] or C.pick_style(r)[0] == module)]
        pool.sort(key=lambda r: (r['town'], decade(r), zlib.crc32(r['id'].encode())))
        new[group] = [pool[int((i + rng.random()) * len(pool) / 10)]['id'] for i in range(10)]
    json.dump({**out, name: new}, open(SAMPLES, 'w'), indent=1)
    print(new)


def names(args):
    s = json.load(open(SAMPLES))
    out = []
    for a in args:
        out += s['scan'] if a == 'scan' else [i for v in s[a].values() for i in v] if a in s else [a]
    return out


KITS = {}


def kit(name):
    if name not in KITS:
        p = f'{G}/out/kit/{name}.npz'
        KITS[name] = load(p)[1][0] if os.path.exists(p) else None
    return KITS[name]


def whole(meta, lod, schemes, pieces=True, only=None):
    """Shell and kit pieces as one triangle soup: pos, nrm, uv, slot, colour strings."""
    sch = schemes[meta.get('scheme', 0) % len(schemes)]
    parts = [(lod, (0, 0, 0), 0., 1., 1.)]
    for name, x, y, z, yaw, sx, sz in (meta['pieces'] if pieces else []):
        if (only is None or name.startswith(only)) and kit(name) is not None:
            parts.append((kit(name), (x, y, z), yaw, sx, sz))
    out = []
    for d, at, yaw, sx, sz in parts:
        c, s = math.cos(yaw), math.sin(yaw)
        T = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], np.float32)
        nrm = (d['nrm'] / np.array([sx, 1, sz], np.float32)) @ T.T
        nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)
        cols = np.array([sch.get(str(k), str(k)) for k in d['colors']])
        out.append(((d['pos'] * np.array([sx, 1, sz], np.float32)) @ T.T + np.array(at, np.float32), nrm, d['uv'], d['slot'],
                    cols[d['color']]))
    return [np.concatenate(p) for p in zip(*out)]


def merge(shells, out, ids):
    import terrain
    R = {r['id']: r for r in records()}
    schemes = json.load(open(G + '/lib/schemes.json'))
    os.makedirs(out, exist_ok=True)
    for i in ids:
        landmark = f'{G}/out/landmarks/{i}.npz'
        p = f'{shells}/{i}.npz'
        meta, lods = load(p if os.path.exists(p) else landmark)
        pos, nrm, uv, slot, col = whole(meta, lods[0], schemes)
        r = R[i]
        a, b = (np.array(r['ring'][k % len(r['ring'])], float) for k in (r['front'] or 0, (r['front'] or 0) + 1))
        d = (b - a) / np.linalg.norm(b - a)
        ang = -math.pi / 2 - math.atan2(-d[0], d[1])
        c, s = math.cos(ang), math.sin(ang)
        T = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], np.float32)
        lo, hi = np.array(r['ring']).min(0) - 26, np.array(r['ring']).max(0) + 26
        g = terrain.around(r['origin'], r['ring'])
        up = 0
        if not os.path.exists(p):                                 # a landmark is raised to its street by the packer
            up = (meta.get('seat') or 0)
        X, Y = np.meshgrid(np.arange(lo[0], hi[0] + 1.5, 1.5), np.arange(lo[1], hi[1] + 1.5, 1.5))
        Z = np.array([[g(x, y) - up for x, y in zip(rx, ry)] for rx, ry in zip(X, Y)])
        V = np.stack([X, Y, Z], -1)
        q = np.stack([V[:-1, :-1], V[:-1, 1:], V[1:, 1:], V[:-1, :-1], V[1:, 1:], V[1:, :-1]], 2).reshape(-1, 3)
        np.savez(f'{out}/{i}.npz', pos=(pos @ T.T).astype(np.float32), nrm=(nrm @ T.T).astype(np.float32), uv=uv, slot=slot,
                 color=col, ground=(q @ T.T).astype(np.float32))
    print('merged', len(ids))


def label(r):
    return f"{r['id']}  {r['style'] or 'no style'}, {r['year'] or 'year ?'}, {r['town'].title()}, {r['stories'] or '?'} st"


def sheet(out, before, after, ids, cols=None):
    from PIL import Image, ImageDraw, ImageFont
    R = {r['id']: r for r in records()}
    sides = [before] + ([after] if after != '-' else [])
    font = ImageFont.load_default(15)
    views = ('street', 'three')
    first = Image.open(f'{before}/{ids[0]}-street.jpg')
    w, h = first.size
    cols = cols or (1 if len(sides) == 2 else 2)
    cw = w * len(views) * len(sides) + 10
    rows = math.ceil(len(ids) / cols)
    im = Image.new('RGB', (cw * cols, (h + 24) * rows + (24 if len(sides) == 2 else 0)), (24, 24, 26))
    D = ImageDraw.Draw(im)
    if len(sides) == 2:
        D.text((8, 4), 'BEFORE', fill=(255, 210, 120), font=font)
        D.text((w * 2 + 8, 4), 'AFTER', fill=(140, 230, 150), font=font)
    for n, i in enumerate(ids):
        x, y = (n % cols) * cw, (n // cols) * (h + 24) + (24 if len(sides) == 2 else 0)
        D.text((x + 6, y + 3), label(R[i]), fill=(255, 255, 255), font=font)
        for a, side in enumerate(sides):
            for b, v in enumerate(views):
                p = f'{side}/{i}-{v}.jpg'
                if os.path.exists(p):
                    im.paste(Image.open(p), (x + (a * 2 + b) * w, y + 24))
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    im.save(out, quality=84)
    print('saved', out, im.size)


def count(path):
    meta, lods = load(path)
    near = len(lods[0]['pos']) // 3
    kits = sum(len(kit(p[0])['pos']) // 3 for p in meta['pieces'] if kit(p[0]) is not None)
    return near, near + kits, len(lods[1]['pos']) // 3


def stats(shells, ids):
    if not ids:
        ids = [r['id'] for r in ordinary(records()) if os.path.exists(f"{shells}/{r['id']}.npz")]
    a = np.array([count(f'{shells}/{i}.npz') for i in ids])
    print(f'{len(a)} houses: near shell median {np.median(a[:, 0]):.0f} mean {a[:, 0].mean():.0f}; with kit pieces median '
          f'{np.median(a[:, 1]):.0f} mean {a[:, 1].mean():.0f}; far median {np.median(a[:, 2]):.0f} mean {a[:, 2].mean():.0f}')
    return a


# ------------------------------------------------------------------ the scan
EPT = 'https://s3-us-west-2.amazonaws.com/usgs-lidar-public/USGS_LPC_MA_ME_MA_QL1_UTM18_L1_2015_LAS_2018/'


def get(url, tries=4):
    import urllib.request, time
    for k in range(tries):
        try:
            return urllib.request.urlopen(url, timeout=60).read()
        except Exception as e:
            if k == tries - 1 or '404' in str(e):
                raise
            time.sleep(2 ** k)


def fetch(ids):
    """Points within 4 m of each outline, x east, y north, z above ground, cm. Same form as scan/<id>.npz."""
    import io, laspy, pyproj, terrain
    from concurrent.futures import ThreadPoolExecutor
    os.makedirs(SCANS, exist_ok=True)
    R = {r['id']: r for r in records()}
    ids = [i for i in ids if not os.path.exists(f'{SCANS}/{i}.npz')]
    head = json.loads(get(EPT + 'ept.json'))
    to = pyproj.Transformer.from_crs(4326, 3857, always_xy=True)
    back = pyproj.Transformer.from_crs(3857, 4326, always_xy=True)
    x0, y0, z0, x1, y1, z1 = head['bounds']
    H, seen = {}, set()

    def boxed(k):
        d, x, y, z = map(int, k.split('-'))
        w = (x1 - x0) / 2 ** d
        return x0 + x * w, y0 + y * w, x0 + (x + 1) * w, y0 + (y + 1) * w

    want = {}
    for i in ids:
        r = R[i]
        P = np.array(r['ring']) + [r['origin'][0], -r['origin'][1]]
        lon, lat = P[:, 0] / 82350 - 72.515, 42.39 + P[:, 1] / 111090
        X, Y = to.transform(lon, lat)
        want[i] = (min(X) - 6, min(Y) - 6, max(X) + 6, max(Y) + 6)
    hit = lambda a, b: a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]

    def walk(k):
        page = json.loads(get(EPT + f'ept-hierarchy/{k}.json'))
        more = []
        for q, n in page.items():
            if n == -1:
                if q != k and any(hit(boxed(q), b) for b in want.values()):
                    more.append(q)
            elif any(hit(boxed(q), b) for b in want.values()):
                H[q] = n
        for q in more:
            if q not in seen:
                seen.add(q)
                walk(q)
    walk('0-0-0-0')
    print(len(ids), 'houses', len(H), 'nodes', flush=True)
    got = {i: [] for i in ids}

    def node(k):
        l = laspy.read(io.BytesIO(get(EPT + f'ept-data/{k}.laz')))
        a = np.column_stack([l.x, l.y, l.z])
        c = np.asarray(l.classification)
        keep = ~np.isin(c, (7, 18))
        a, c = a[keep], c[keep]
        for i, b in want.items():
            if hit(boxed(k), b):
                q = (a[:, 0] > b[0]) & (a[:, 0] < b[2]) & (a[:, 1] > b[1]) & (a[:, 1] < b[3])
                if q.any():
                    got[i].append(np.column_stack([a[q], c[q]]))
    with ThreadPoolExecutor(16) as ex:
        list(ex.map(node, H))
    for i in ids:
        if not got[i]:
            print('no points for', i)
            continue
        a = np.concatenate(got[i])
        r = R[i]
        lon, lat = back.transform(a[:, 0], a[:, 1])
        x = (lon + 72.515) * 82350 - r['origin'][0]
        y = (lat - 42.39) * 111090 + r['origin'][1]
        ground = a[a[:, 3] == 2, 2]
        z = a[:, 2] - (np.median(ground) if len(ground) > 9 else np.percentile(a[:, 2], 2))
        np.savez_compressed(f'{SCANS}/{i}.npz', p=np.round(np.column_stack([x, y, z]) * 100).astype(np.int32))
    print('saved', len(ids))


ROOF = ('dormer', 'chimney')


def match(shells, ids, path=None):
    import scan
    R = {r['id']: r for r in records()}
    schemes = json.load(open(G + '/lib/schemes.json'))
    out = {}
    for i in ids:
        f = f'{SCANS}/{i}.npz'
        if not os.path.exists(f):
            continue
        meta, lods = load(f'{shells}/{i}.npz')
        T = whole(meta, lods[0], schemes, only=ROOF)[0].reshape(-1, 3, 3)
        P = np.load(f)['p'].astype(np.float32) / 100
        e = scan.compare(R[i], P, T)[0]
        out[i] = e['match']
    v = np.array(list(out.values()))
    print(f'{len(v)} houses: match median {np.median(v):.3f} mean {v.mean():.3f} worst {v.min():.2f}')
    if path:
        json.dump(out, open(path, 'w'))
    return out


def limits(before, after, ids):
    """Triangles and scan match, before against after, over the same houses."""
    both = [np.array([count(f'{d}/{i}.npz') for i in ids], float) for d in (before, after)]
    for k, name in enumerate(('near shell', 'near with kit', 'far')):
        x, y = both[0][:, k], both[1][:, k]
        print(f'{name}: median {np.median(x):.0f} -> {np.median(y):.0f} ({100 * np.median(y) / np.median(x) - 100:+.1f} %), '
              f'mean {x.mean():.0f} -> {y.mean():.0f}, houses with more {int((y > x).sum())}')
    seen = [i for i in ids if os.path.exists(f'{SCANS}/{i}.npz')]
    a, b = match(before, seen), match(after, seen)
    d = sorted((round(100 * (b[i] - a[i]), 1), i) for i in a)
    print('match change in points: worst', d[:6], 'best', d[-3:], '; fallen by more than 2:', sum(v < -2 for v, _ in d))


if __name__ == '__main__':
    a = sys.argv[1:]
    k = a.pop(0) if a else ''
    if k == 'pick':
        pick()
    elif k == 'more':
        pick_more(*a[:2])
    elif k == 'merge':
        merge(a[0], a[1], names(a[2:]))
    elif k == 'sheet':
        sheet(a[0], a[1], a[2], names(a[3:]))
    elif k == 'stats':
        stats(a[0], names(a[1:]))
    elif k == 'fetch':
        fetch(names(a))
    elif k == 'match':
        path = a.pop(a.index('--json') + 1) if '--json' in a else None
        match(a[0], names([x for x in a[1:] if x != '--json']), path)
    elif k == 'limits':
        limits(a[0], a[1], names(a[2:]))
    else:
        sys.exit(__doc__)
