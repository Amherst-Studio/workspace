"""How far a spot is from a road or sidewalk, so that nothing we add to a house stands on one.
clearance(x, south) in metres of the game map: positive outside pavement, negative on it, capped near +2.
Sources, all the ones ground.py and pack.py use: out/ground.bin (asphalt and walk distances), the game's walks.bin
where those pages leave the old ground, and routes.bin with pack.on_road's street widths."""
import json, math, struct, zlib
import numpy as np
import ground as GR

FAR = 2.1
CORRIDOR = 5.0                  # beyond the street width: verge plus sidewalk
_d = {}


def _pages(path, magic=None):
    try:
        b = open(path, 'rb').read()
    except OSError:
        return b'', {}
    out = {}
    for i in range(struct.unpack_from('<i', b, 4)[0]):
        x, y, pos, size = struct.unpack_from('<hhii', b, 8 + i * 12)
        out[x, y] = (pos, size)
    return b, out


def _load():
    if _d:
        return _d
    _d['new'], _d['old'] = _pages(GR.G + '/out/ground.bin'), _pages(GR.STREAM + 'walks.bin')
    if not _d['new'][1]:
        raise SystemExit('pavement: no ground pages in ' + GR.G + '/out/ground.bin, porches and steps cannot be checked')
    seg = {}                                                      # 32 m hash of street segments
    try:
        for road in json.load(open(GR.STREAM + 'routes.bin'))['roads']:
            kind, a = road[1], road[2]
            if kind == 0:
                continue
            half = GR.HALF[kind] * .8
            for i in range(0, len(a) - 3, 2):
                s = (a[i], a[i + 1], a[i + 2], a[i + 3], half)
                for cx in range(int((min(s[0], s[2]) - 10) // 32), int((max(s[0], s[2]) + 10) // 32) + 1):
                    for cy in range(int((min(s[1], s[3]) - 10) // 32), int((max(s[1], s[3]) + 10) // 32) + 1):
                        seg.setdefault((cx, cy), []).append(s)
    except OSError:
        print('pavement: no routes.bin')
    _d['seg'] = seg
    _d['cache'] = {}
    return _d


def _page(which, key):
    d = _load()
    c = d['cache']
    if (which, key) not in c:
        b, index = d[which]
        if key not in index:
            c[which, key] = None
        else:
            if len(c) > 80:
                c.clear()
            pos, size = index[key]
            c[which, key] = np.frombuffer(zlib.decompress(b[pos:pos + size], -15), np.uint8).reshape(GR.N, GR.N, 4)
    return c[which, key]


def clearance(x, south):
    """Only public pavement counts: the street itself, and whatever is paved within CORRIDOR of its edge (the
    sidewalk and drive aprons). A front walk or a drive further in is where steps are meant to land."""
    d = _load()
    road, near = FAR, False
    for x0, y0, x1, y1, half in d['seg'].get((int(x // 32), int(south // 32)), ()):
        dx, dy = x1 - x0, y1 - y0
        t = max(0.0, min(1.0, ((x - x0) * dx + (south - y0) * dy) / (dx * dx + dy * dy or 1.0)))
        off = math.hypot(x - x0 - t * dx, south - y0 - t * dy) - half
        road = min(road, off)
        near = near or off < CORRIDOR
    return min(road, _paved(x, south)) if near else road


def _paved(x, south):
    """Distance from the asphalt and walks of the ground pages."""
    i, j = math.floor(x / GR.CELL), math.floor(south / GR.CELL)
    k = min(GR.N - 1, max(0, int(round((x - i * GR.CELL) / GR.STEP + .5))))
    r = min(GR.N - 1, max(0, int(round((south - j * GR.CELL) / GR.STEP + .5))))
    best, owned = FAR, 0
    new = _page('new', (i, j))
    if new is not None:
        p = new[r, k]
        owned = int(p[3])
        if owned > 0:
            best = min(best, (128 - int(max(p[0], p[1]))) / 60)
    if owned < 255:
        old = _page('old', (i, j))
        if old is not None:
            v = int(max(old[r, k][2], old[r, k][3]))
            if v > 1:
                best = min(best, (128 - v) / 120)
    return best


def over(origin, ring, step=.25):
    """Smallest clearance over a polygon given in record metres (x east, y north) from `origin`."""
    pts = []
    for a, b in zip(ring, list(ring[1:]) + [ring[0]]):
        n = max(1, int(math.dist(a, b) / step))
        pts += [(a[0] + (b[0] - a[0]) * t / n, a[1] + (b[1] - a[1]) * t / n) for t in range(n)]
    cx, cy = sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring)
    pts += [(cx + (p[0] - cx) * f, cy + (p[1] - cy) * f) for p in pts[::3] for f in (.35, .7)] + [(cx, cy)]
    return min(clearance(origin[0] + x, origin[1] - y) for x, y in pts)
