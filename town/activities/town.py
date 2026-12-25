"""The town as the activities need it: roads and paths one can travel, buildings and water one cannot stand in.

Reads only files of this repository: src/map.json (OpenStreetMap, ODbL), src/road-survey.json, town/geo/records/buildings.json and
town/map/*.npz. Game map metres, x east, y south. Headings in degrees, 0 = north, clockwise, as WorldData.Heading in the game.
"""
import heapq, json, math, os
import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
HALF = {-2: 1, -1: 1.7, 0: 2.85, 1: 4.3, 2: 5, 3: 5.9, 4: 7}         # half widths, town/map/MAP.md and src/geo.js
LIMIT = {0: 15, 1: 25, 2: 30, 3: 35, 4: 55}                          # mph where the survey has none: my guess by road class
CELL = 60


def load(*p):
    with open(os.path.join(ROOT, *p)) as f: return json.load(f)


def heading(dx, dy): return math.degrees(math.atan2(dx, -dy)) % 360


def inside(x, y, ring):
    c = False
    for i in range(len(ring)):
        (a, b), (u, v) = ring[i], ring[i - 1]
        if (b > y) != (v > y) and x < (u - a) * (y - b) / (v - b) + a: c = not c
    return c


def to_segment(x, y, a, b, u, v):
    dx, dy = u - a, v - b; d = dx * dx + dy * dy
    t = 0 if d == 0 else min(1, max(0, ((x - a) * dx + (y - b) * dy) / d))
    return math.hypot(x - a - t * dx, y - b - t * dy), t


class Town:
    def __init__(self):
        m = load('src', 'map.json'); survey = load('src', 'road-survey.json'); ids = iter(survey['wayIds'])
        self.roads = []; self.nodes = {}; self.xy = []; self.out = []; self.back = []; self.grid = {}
        for name, kind, p in m['roads']:
            tags = survey['tags'].get(str(next(ids)), {}) if kind >= 0 else {}   # wayIds lists the roads of kind 0 and up, in order
            r = len(self.roads); pts = [(p[i], p[i + 1]) for i in range(0, len(p), 2)]
            way = {'yes': 1, '-1': -1}.get(tags.get('oneway'), 0)
            mph = float(tags['maxspeed'].split()[0]) if 'maxspeed' in tags else LIMIT.get(kind, 12)
            self.roads.append((name or '', kind, pts, way, mph))
            for k in range(1, len(pts)):
                a, b = self.node(pts[k - 1]), self.node(pts[k])
                if a == b: continue
                d = math.dist(pts[k - 1], pts[k])
                for f, t, w in ((a, b, 1), (b, a, -1)):
                    legal = kind >= 0 and way * w >= 0
                    self.out[f].append((t, d, r, legal)); self.back[t].append((f, d, r, legal))
                self.fill(('road', r, k), *pts[k - 1], *pts[k])
        self.solid = []
        for b in m['buildings']:
            ring = b[7] if len(b) > 7 and b[7] else None
            if ring: self.solid.append((b[6] or '', [(ring[i], ring[i + 1]) for i in range(0, len(ring), 2)]))
            else:
                x, y, w, d, a = b[:5]; c, s = math.cos(a), math.sin(a)
                self.solid.append((b[6] or '', [(x + u * c - v * s, y + u * s + v * c) for u, v in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]))
        for b in load('town', 'geo', 'records', 'buildings.json'):
            ox, oy = b['origin']; self.solid.append((b['id'], [(ox + u, oy + v) for u, v in b['ring']]))
        self.water = [('water', [(a[1][i], a[1][i + 1]) for i in range(0, len(a[1]), 2)]) for a in m['areas'] if a[0] == 'lake']
        self.farms = [[(a[1][i], a[1][i + 1]) for i in range(0, len(a[1]), 2)] for a in m['areas'] if a[0] in ('farm', 'field')]
        self.lots = [[(a[1][i], a[1][i + 1]) for i in range(0, len(a[1]), 2)] for a in m['areas'] if a[0] == 'lot']
        for tag, group in (('solid', self.solid), ('water', self.water)):
            for i, (_, ring) in enumerate(group):
                xs, ys = [p[0] for p in ring], [p[1] for p in ring]
                for u in range(int(min(xs) // CELL), int(max(xs) // CELL) + 1):
                    for v in range(int(min(ys) // CELL), int(max(ys) // CELL) + 1): self.grid.setdefault((u, v), []).append((tag, i, 0))
        self.core = self.strong(); self.foot = self.linked(); self.maps = {}
        for a in ('downtown', 'umass-core', 'malls'):
            z = np.load(os.path.join(ROOT, 'town', 'map', a + '.npz')); self.maps[a] = (float(z['x0']), float(z['y0']), z['kind'])

    def node(self, p):
        k = (round(p[0] * 10), round(p[1] * 10))
        if k not in self.nodes: self.nodes[k] = len(self.xy); self.xy.append(p); self.out.append([]); self.back.append([])
        return self.nodes[k]

    def fill(self, item, a, b, u, v):
        n = max(1, int(math.dist((a, b), (u, v)) // (CELL / 2)) + 1); seen = set()
        for i in range(n + 1):
            c = (int((a + (u - a) * i / n) // CELL), int((b + (v - b) * i / n) // CELL))
            if c not in seen: seen.add(c); self.grid.setdefault(c, []).append(item)

    def around(self, x, y, r=1):
        u, v = int(x // CELL), int(y // CELL)
        for i in range(u - r, u + r + 1):
            for j in range(v - r, v + r + 1): yield from self.grid.get((i, j), ())

    def strong(self):
        """Street nodes from which one can drive, by the one-way signs, to the rest of town and back: around Cherry Lane."""
        start = self.near(660, -1045, 'Cherry Lane')[4]
        def flood(links):
            seen = {start}; q = [start]
            for n in q:
                for t, d, r, legal in links[n]:
                    if legal and t not in seen: seen.add(t); q.append(t)
            return seen
        return flood(self.out) & flood(self.back)

    def linked(self):
        """Everything one can walk to from the common; leaves out pieces of path the map does not join to anything."""
        n = self.near(-398, 1660, 'South Pleasant Street')[4]; seen = {n}; q = [n]
        for n in q:
            for t, *_ in self.out[n] + self.back[n]:
                if t not in seen: seen.add(t); q.append(t)
        return seen

    def near(self, x, y, name=None, low=0, core=False, reach=3):
        """The nearest road: (distance, x, y, road, node before or after, heading along the line, segment)."""
        best = (1e9,)
        for tag, r, k in self.around(x, y, reach):
            if tag != 'road': continue
            n, kind, p, way, mph = self.roads[r]
            if kind < low or name is not None and n != name: continue
            (a, b), (u, v) = p[k - 1], p[k]; d, t = to_segment(x, y, a, b, u, v)
            if d < best[0]:
                nd = self.node(p[k - 1] if t < .5 else p[k])
                net = self.foot if core == 'foot' else self.core if core else ()
                if core and (self.node(p[k - 1]) not in net or self.node(p[k]) not in net): continue
                best = (d, a + t * (u - a), b + t * (v - b), r, nd, heading(u - a, v - b), k)
        return best

    def building(self, x, y, margin=0.0):
        for tag, i, _ in self.around(x, y):
            if tag != 'solid': continue
            name, ring = self.solid[i]
            if inside(x, y, ring) or margin and any(to_segment(x, y, *ring[j - 1], *ring[j])[0] < margin for j in range(len(ring))): return name or f'building {i}'
        return None

    def wet(self, x, y): return any(tag == 'water' and inside(x, y, self.water[i][1]) for tag, i, _ in self.around(x, y))

    def cell(self, x, y):
        for a, (x0, y0, kind) in self.maps.items():
            i, j = int((y - y0) * 2), int((x - x0) * 2)
            if 0 <= i < kind.shape[0] and 0 <= j < kind.shape[1]: return a, int(kind[i, j])
        return None, None

    def route(self, a, b, mode='car'):
        """Quickest legal way between two points as (metres, points). mode: car (streets, one-way signs), bike and foot (all roads and paths)."""
        low = 0 if mode == 'car' else -2; net = mode == 'car' or 'foot'
        s = self.near(*a, low=low, core=net); e = self.near(*b, low=low, core=net)
        if s[0] > 1e8 or e[0] > 1e8: return None
        start, goal = s[4], e[4]; seen = {}; q = [(0, start, -1)]; gx, gy = self.xy[goal]
        top = 30 if mode == 'car' else 1
        while q:
            f, n, prev = heapq.heappop(q)
            if n in seen: continue
            seen[n] = prev
            if n == goal: break
            g = f - math.dist(self.xy[n], (gx, gy)) / top
            for t, d, r, legal in self.out[n]:
                if t in seen: continue
                kind, mph = self.roads[r][1], self.roads[r][4]
                if mode == 'car':
                    if not legal: continue
                    c = d / (mph * .447)
                else:
                    if kind == 4 and mph > 40: continue
                    c = d * (1 if kind < 0 else 1.15)
                heapq.heappush(q, (g + c + math.dist(self.xy[t], (gx, gy)) / top, t, n))
        if goal not in seen: return None
        p = []; n = goal
        while n != -1: p.append(self.xy[n]); n = seen[n]
        p = [(s[1], s[2])] + p[::-1] + [(e[1], e[2])]; keep = [p[0]]
        for k in range(1, len(p)):
            if math.dist(keep[-1], p[k]) > .05: keep.append(p[k])
        if len(keep) > 2 and math.dist(keep[0], keep[2]) < math.dist(keep[1], keep[2]): keep.pop(1)
        if len(keep) > 2 and math.dist(keep[-1], keep[-3]) < math.dist(keep[-2], keep[-3]): keep.pop(-2)
        return sum(math.dist(keep[i - 1], keep[i]) for i in range(1, len(keep))), keep
