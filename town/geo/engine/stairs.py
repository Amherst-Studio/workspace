"""Steps from a door, porch or deck edge down to the yard as the game shapes it (terrain.py).

A flight is kit pieces laid end to end with one rise and one tread, so it reads as a single stair; the walker
gets a ramp from each piece (FabricFloors.cs). Rises over RAILED get a plain handrail. A flight that would
reach public pavement, run into the house or cross another flight turns along the wall from a landing."""
import math
import numpy as np
from shapely.geometry import Polygon
import pavement
import terrain

STEP_UP = .22           # a sill this far above the ground needs nothing
RAILED = .75
HALF = .65              # half width of the narrow kit flights
STYLES = dict(                                  # tread, {risers in a piece: (kit, its height)}
    wood=(.28, {5: ('steps_wood_5', .9), 3: ('steps_wood_3', .54)}),
    stone=(.30, {3: ('steps_stone_3', .54)}),
    wide=(.32, {4: ('steps_wide_4', .66)}))
SIDE = dict(wood=('paint', 'trim'),          # one painted side, the same as the kit flight's stringers
            stone=('stone', '#9d9a93'), wide=('concrete', '#9a968d'))
TOP = dict(wood=('wood', '#8d877c'), stone=('stone', '#9d9a93'), wide=('concrete', '#9a968d'))
HAND = dict(wood=('paint', 'trim'), stone=('metal', '#2f3134'), wide=('metal', '#2f3134'))


def style_of(kit):
    return 'stone' if kit == 'steps_stone_3' else 'wide' if kit == 'steps_wide_4' else 'wood'


def _pieces_for(n, style):
    """n risers as whole kit pieces, or None."""
    sizes = sorted(STYLES[style][1], reverse=True)
    if len(sizes) == 1:
        return sizes * (n // sizes[0]) if n and n % sizes[0] == 0 else None
    big, small = sizes
    for k in range(n // small + 1):
        if (n - k * small) % big == 0:
            return [big] * ((n - k * small) // big) + [small] * k
    return None


def _risers(h, style):
    fits = [n for n in range(3, 25) if _pieces_for(n, style)]
    return min(fits, key=lambda n: abs(h / n - .175))


class Site:
    def __init__(self, b, house):
        self.b, self.house = b, house.buffer(-.03)
        self.origin = b.rec['origin']
        self.g = terrain.around(self.origin, b.rec['ring'])
        self.reset()

    def reset(self):
        self.taken = []         # footprints of the flights and landings placed
        self.tops = []          # where one leaves a porch, deck or wall
        self.flights = []       # [x, y, top, foot, has a handrail]

    def low(self, pts):
        return min(self.g(*p) for p in pts)

    def clear(self, rings, margin=.1):
        """No part on public pavement, inside the house or across another flight."""
        for ring in rings:
            if pavement.over(self.origin, ring) < margin:
                return False
            p = Polygon(ring)
            if p.intersection(self.house).area > .04 or any(p.intersection(q).area > .08 for q in self.taken):
                return False
        return True

    # ------------------------------------------------------------ one flight
    def plan(self, top, d, z, style):
        """A flight leaving `top` (height z) along d: where it meets the ground, and its footprint."""
        top, d = np.array(top, float), np.array(d, float) / np.linalg.norm(d)
        side = np.array([-d[1], d[0]])
        tread = STYLES[style][0]
        half = 2.0 if style == 'wide' else HALF
        foot = lambda s: self.low([top + d * s + side * o for o in (-half, 0, half)]) - .02
        n = _risers(z - foot(.6), style)
        for _ in range(4):
            m = _risers(z - foot(n * tread), style)
            if m == n:
                break
            n = max(m, n) if _ > 1 else m
        zb = foot(n * tread)
        rise = (z - zb) / n
        if not .085 <= rise <= .29:
            return None
        run = n * tread
        ring = [tuple(top - side * half), tuple(top + d * run - side * half), tuple(top + d * run + side * half),
                tuple(top + side * half)]
        return dict(top=top, d=d, side=side, z=z, zb=zb, n=n, rise=rise, run=run, tread=tread, half=half,
                    style=style, ring=ring)

    def build(self, m, pieces, f):
        top, d, side, z, zb, rise, tread, style = (f[k] for k in ('top', 'd', 'side', 'z', 'zb', 'rise', 'tread', 'style'))
        slot, col = SIDE[style]
        s, high = 0.0, z
        for n in _pieces_for(f['n'], style):
            kit, nom = STYLES[style][1][n]
            h = rise * n
            c = top + d * (s + n * tread / 2)
            pieces.append([kit, round(float(c[0]), 3), round(float(c[1]), 3), round(float(high - h), 3),
                           round(math.atan2(d[0], -d[1]), 5), 1.0, round(h / nom, 3)])
            if high - h - zb > .05:                              # closed under the upper pieces
                edge = f['half'] - .025
                for o, ends in ((edge, (s + n * tread, s)), (-edge, (s, s + n * tread))):
                    a, c2 = (top + d * q + side * o for q in ends)
                    m.poly([(*a, zb - .05), (*c2, zb - .05), (*c2, high - h), (*a, high - h)], slot, col)
            s, high = s + n * tread, high - h
        railed = style == 'wide'                                 # the wide kit flight carries its own
        if (z - zb > RAILED or f.get('rail')) and style != 'wide':
            self.handrail(m, f)
            railed = True
        self.taken.append(Polygon(f['ring']))
        self.flights.append([round(float(top[0]), 3), round(float(top[1]), 3), round(float(z), 3), round(float(zb), 3),
                             int(railed)])

    def handrail(self, m, f):
        top, d, side, z, rise, tread, run = (f[k] for k in ('top', 'd', 'side', 'z', 'rise', 'tread', 'run'))
        slot, col = HAND[f['style']]
        nose = lambda s: z - rise * max(0.0, s - tread / 2) / tread          # the middle of each tread
        ends = (tread / 2, run - tread / 2)
        posts = [ends[0], ends[1]] + ([sum(ends) / 2] if run > 2.4 else [])
        half = f.get('half', HALF)
        for o in (half - .045, -(half - .045)):
            at = lambda s, w=0.0: top + d * s + side * (o + w)
            for s in posts:
                p = at(s)
                m.box(p[0] - .032, p[0] + .032, p[1] - .032, p[1] + .032, nose(s) - .14, nose(s) + .87, slot, col, skip='ud')
            a, c = ends
            za, zc = nose(a) + .92, nose(c) + .92
            L, R = .032, -.032
            top_ = [(*at(a, R), za), (*at(c, R), zc), (*at(c, L), zc), (*at(a, L), za)]
            m.poly(top_, slot, col)
            m.poly([(*p[:2], p[2] - .06) for p in top_[::-1]], slot, col)
            m.poly([(*at(c, L), zc - .06), (*at(a, L), za - .06), (*at(a, L), za), (*at(c, L), zc)], slot, col)
            m.poly([(*at(a, R), za - .06), (*at(c, R), zc - .06), (*at(c, R), zc), (*at(a, R), za)], slot, col)

    # ------------------------------------------------------------ a way down from an edge
    def landing(self, m, at, out, z, width, depth, style, open_sides, flight=None):
        """open_sides: of 'front', 'left' (+side), 'right'. With `flight` the rail runs out to its top post."""
        side = np.array([-out[1], out[0]])
        a, b = at - side * width / 2, at + side * width / 2
        c, e = b + out * depth, a + out * depth
        ring = [a, e, c, b]                                     # counter-clockwise from above
        low = self.low(ring) - .25
        m.poly([(*p, z) for p in ring], *TOP[style])
        for p, q in ((a, e), (e, c), (c, b)):
            m.poly([(*p, low), (*q, low), (*q, z), (*p, z)], *SIDE[style])
        if flight and (z - flight['zb'] > RAILED or z - (low + .25) > RAILED) and style != 'wide':
            flight['rail'] = True                               # both or neither: a rail leads somewhere
            d, fs, half, tread = flight['d'], flight['side'], flight['half'], flight['tread']
            post = lambda sgn: flight['top'] + d * tread / 2 + fs * sgn * (half - .045)
            inset = width / 2 - .045
            runs = []
            if 'front' in open_sides:                           # the flight leaves sideways
                turn = 1.0 if d @ side > 0 else -1.0
                outer = 1.0 if fs @ out > 0 else -1.0
                far = at - side * turn * inset
                runs.append([far + out * .045, far + out * (depth - .045), post(outer)])
            else:                                               # straight on: both sides run down into the flight
                for sgn in (-1.0, 1.0):
                    k = at + side * sgn * inset
                    p = post(1.0 if fs @ side * sgn > 0 else -1.0)
                    runs.append([k + out * .045] + ([k + out * (depth - .03)] if abs(inset - half + .045) > .02 else []) + [p])
            for run in runs:
                self.rail_run(m, run, z, HAND[style])
        self.taken.append(Polygon(ring))

    def rail_run(self, m, pts, z, finish):
        """Posts and a top bar along pts; the last point is a post the flight already has."""
        for p in pts[:-1]:
            m.box(p[0] - .032, p[0] + .032, p[1] - .032, p[1] + .032, z, z + .87, *finish, skip='ud')
        for p, q in zip(pts, pts[1:]):
            L = float(np.linalg.norm(q - p))
            if L < .02:
                continue
            u = (q - p) / L
            v = np.array([u[1], -u[0]]) * .032
            top = [(*(p + v), z + .92), (*(q + v), z + .92), (*(q - v), z + .92), (*(p - v), z + .92)]
            m.poly(top, *finish)
            m.poly([(x, y, h - .06) for x, y, h in top[::-1]], *finish)
            for k in (v, -v):
                r, s = (p, q) if k is v else (q, p)
                m.poly([(*(r + k), z + .86), (*(s + k), z + .86), (*(s + k), z + .92), (*(r + k), z + .92)], *finish)

    def access(self, m, pieces, at, out, z, style='wood', width=1.0):
        """Steps down from the edge point `at` (height z) facing `out`. False only when nothing fits."""
        at, out = np.array(at, float), np.array(out, float) / np.linalg.norm(out)
        side = np.array([-out[1], out[0]])
        ahead = self.low([at + out * .35 + side * o for o in (-.5, 0, .5)])
        drop = z - ahead
        if drop <= STEP_UP:
            return True
        lw = max(1.3, width + .3)
        box = lambda dp, w: [tuple(at - side * w / 2), tuple(at - side * w / 2 + out * dp),
                             tuple(at + side * w / 2 + out * dp), tuple(at + side * w / 2)]
        if drop <= .46:                                          # one step: two easy risers
            for w, dp in ((1.3, .34), (1.1, .26)):
                if self.clear([box(dp, w)]):
                    low = self.low([at - side * w / 2 + out * dp, at + side * w / 2 + out * dp, at]) - .25
                    mid = z - drop / 2
                    yaw = math.atan2(out[0], -out[1])
                    from mesh import Mesh
                    step = Mesh()
                    if style == 'wood':                  # painted sides under a tread that stands proud, like the kit
                        step.box(-w / 2 + .03, w / 2 - .03, -dp + .025, 0, low, mid - .035, 'paint', 'trim', skip='dbu')
                        step.box(-w / 2, w / 2, -dp, 0, mid - .035, mid, *TOP['wood'], skip='b')
                    else:
                        step.box(-w / 2, w / 2, -dp, 0, low, mid, *TOP[style], skip='db')
                    m.add(step, at=(float(at[0]), float(at[1]), 0.0), yaw=yaw)
                    self.taken.append(Polygon(box(dp, w)))
                    self.tops.append(at)
                    return True
        deep = .8 if drop > RAILED else 0.0
        ways = [(deep, out, None)]
        ways += [(1.3, side, 1), (1.3, -side, -1)]
        if deep:
            ways.append((0.0, out, None))
        if style == 'stone' and drop > RAILED:              # a tall flight is a wooden stair
            style = 'wood'
        kinds = [style] if style != 'wide' else ['wide', 'stone']
        for kind in kinds:
            for depth, d, turn in ways:
                if turn is None:
                    start, rings = at + out * depth, [box(depth, lw)] if depth else []
                else:
                    start, rings = at + out * depth / 2 + d * lw / 2, [box(depth, lw)]
                f = self.plan(start, d, z, kind)
                if f is None or not self.clear(rings + [f['ring']]):
                    continue
                if depth:
                    open_sides = ['left', 'right'] if turn is None else ['front', 'right' if turn > 0 else 'left']
                    self.landing(m, at, out, z, lw, depth, kind, open_sides, f)
                self.build(m, pieces, f)
                self.tops.append(at)
                return True
        return self.compact(m, at, out, z, style)

    def compact(self, m, at, out, z, style):
        """Where the walk is too close for a flight: short steep steps of stone or boards, straight or along the wall."""
        side = np.array([-out[1], out[0]])
        kind = 'stone' if style == 'wide' else style
        tread = .2
        for depth, d, turn in ((0.0, out, None), (1.3, side, 1), (1.3, -side, -1), (.56, side, 1), (.56, -side, -1)):
            start = at if turn is None else at + out * depth / 2 + d * .65
            across = np.array([-d[1], d[0]])
            run = tread
            for _ in range(3):
                foot = self.low([start + d * run + across * o for o in (-.6, 0, .6)]) - .02
                n = max(2, math.ceil((z - foot) / .23))
                run = (n - 1) * tread
            rise = (z - foot) / n
            half = HALF if turn is None else depth / 2           # the narrow ones hug the wall
            ring = [tuple(start - across * half), tuple(start + d * run - across * half),
                    tuple(start + d * run + across * half), tuple(start + across * half)]
            landing = [] if turn is None else [[tuple(at - side * .65), tuple(at - side * .65 + out * depth),
                                                tuple(at + side * .65 + out * depth), tuple(at + side * .65)]]
            if n > 12 or not self.clear(landing + [ring], 0.0):
                continue
            flight = dict(top=start, d=d, side=across, z=z, zb=foot, rise=rise, tread=tread, run=run, style=kind,
                          half=half)
            if landing:
                self.landing(m, at, out, z, 1.3, depth, kind, ['front', 'right' if turn > 0 else 'left'], flight)
            for i in range(n - 1):
                a, c = start + d * tread * i, start + d * tread * (i + 1)
                q = [a - across * half, c - across * half, c + across * half, a + across * half]
                top = z - rise * (i + 1)
                m.poly([(*p, top) for p in q], *TOP[kind])
                for e, f in ((q[0], q[1]), (q[1], q[2]), (q[2], q[3])):
                    m.poly([(*e, foot - .2), (*f, foot - .2), (*f, top), (*e, top)], *SIDE[kind])
            railed = z - foot > RAILED or flight.get('rail', False)
            if railed:
                self.handrail(m, flight)
            self.taken.append(Polygon(ring))
            self.flights.append([round(float(start[0]), 3), round(float(start[1]), 3), round(float(z), 3),
                                 round(float(foot), 3), int(railed)])
            self.tops.append(at)
            return True
        return False

    def platform(self, m, pieces, ring, z, door=None, out=None, style='wood', width=1.0):
        """A way down from a porch or deck that a door opens onto: straight ahead of the door where that fits,
        else from another open edge, nearest first."""
        poly = Polygon(ring)
        if any(poly.exterior.distance(_point(q)) < .2 and (door is None or np.linalg.norm(q - door) < 3.0)
               for q in self.tops):
            return True
        pts = []
        for a, b in zip(ring, list(ring[1:]) + [ring[0]]):
            a, b = np.array(a, float), np.array(b, float)
            length = float(np.linalg.norm(b - a))
            if length < 1.2:
                continue
            u = (b - a) / length
            n = np.array([u[1], -u[0]])
            for t in (.5, .72 / length, 1 - .72 / length):
                p = a + (b - a) * t
                if not self.house.buffer(.3).contains(_point(p + n * .35)):
                    pts.append((p, n))
        if door is not None:
            door = np.array(door, float)
            pts.sort(key=lambda q: float(np.linalg.norm(q[0] - door)) - float(q[1] @ out))
            from shapely.geometry import LineString
            hit = LineString([door + out * .1, door + out * 12]).intersection(poly.exterior)
            if not hit.is_empty:
                q = max((np.array(g.coords[0]) for g in getattr(hit, 'geoms', [hit])),
                        key=lambda p: np.linalg.norm(p - door))
                pts.insert(0, (q, np.array(out, float)))
        return any(self.access(m, pieces, p, n, z, style, width) for p, n in pts)


def _point(p):
    from shapely.geometry import Point
    return Point(float(p[0]), float(p[1]))
