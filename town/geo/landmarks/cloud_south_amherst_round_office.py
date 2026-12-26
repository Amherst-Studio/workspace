"""Star-roofed office building of 1990 in the Amherst Office Park on West Street, South Amherst (toa-15288).
MEASURED (scan 2015): the eight gables of the roof (four wide ones to north, east, south, west with ridges 7.1 m, pitch 20 degrees; four
narrower diagonal ones with ridges 6.3 and 6.8 m, pitch 26 degrees), eaves about 3.2 to 3.5 m, the small roof pipes' places.
FOUND (the park's own site and a local news blog with drone photographs of 2015; MassGIS aerial 2025): one storey of light grey-green
clapboard with white trim, grey roof shingles, pairs of white windows, two pairs on each side of the door in the south, east and north
gables, green fabric awnings over those doors, an oval sign panel above the south awning, three small windows in the south-east face,
solar panels on the south slopes of the east and west arms, condenser units on the ground at the south-east.
INFERRED: the faces the photographs do not show repeat those they do; half-round louvres in the gables as seen on one of them.
MADE UP: door furniture, lamps, downpipes, stoops, which other diagonal face has units, lettering left off the sign."""
import numpy as np, math
import shapely
from shapely.geometry import Polygon, LineString
from mesh import Mesh

NAME = 'south amherst round office'; IDS = ['toa-15288']
SIDE = '#c7ceca'; TRIM = '#e6e7e1'; ROOF = '#7c8488'; RIDGE = '#646b70'; AWN = '#1f6a54'; FOUND = '#8a7d73'; GLASS = '#3b4a55'; PANEL = '#232c3d'
TH = .14

A0 = math.radians(-2.26)
# arm: (axis angle, ridge offset, ridge height, pitch), direction along the axis (0 = both ways), half width
def arm(th, off, R, s, sense, hw):
    t = A0 + math.radians(th)
    return dict(n=np.array([-math.sin(t), math.cos(t)]), t=np.array([math.cos(t), math.sin(t)]), off=off, R=R, s=s, sense=sense, hw=hw)
EW = (0, -.649, 7.099, .370); NS = (90, .124, 7.106, .375); D45 = (45, -.329, 6.268, .491); D135 = (135, .514, 6.756, .492)

# outline without the small door stoop in the south
RING = np.array([[-9.93, 19.05], [-19.04, 10.5], [-22.75, 10.65], [-23.59, -10.09], [-18.55, -10.3], [-11.34, -18.01], [-11.55, -23.32],
                 [9.41, -24.29], [9.63, -18.87], [17.1, -11.92], [22.75, -12.15], [23.61, 8.93], [19.69, 9.09], [11.12, 18.39],
                 [11.33, 23.57], [-9.71, 24.43]])


def arms():
    A = []
    for spec, ends, sense in ((EW, [(2, 3), (10, 11)], 0), (NS, [(6, 7), (14, 15)], 0), (D45, [(8, 9)], -1), (D45, [(12, 13)], 1),
                              (D135, [(0, 1)], 1), (D135, [(4, 5)], -1)):
        a = arm(*spec, sense, 0)
        d = [abs(RING[k] @ a['n'] - a['off']) for e in ends for k in e]
        a['hw'] = max(d) + (.36 if sense == 0 else 1.6)
        A.append(a)
    # the diagonal arms point outwards: which way is +t
    for a, e in zip(A[2:], ((8, 9), (12, 13), (0, 1), (4, 5))):
        a['sense'] = 1 if (RING[e[0]] + RING[e[1]]) @ a['t'] > 0 else -1
    return A
ARMS = arms()


def inside(a, p, tol=.02):
    return abs(p @ a['n'] - a['off']) <= a['hw'] + tol and (a['sense'] == 0 or a['sense'] * (p @ a['t']) >= -tol)


def roof_z(p):
    z = [a['R'] - a['s'] * abs(p @ a['n'] - a['off']) for a in ARMS if inside(a, p)]
    return max(z) if z else 3.2


BIG = Polygon([(-80, -80), (80, -80), (80, 80), (-80, 80)])


def half(cx, cy, c):
    """Where cx*x + cy*y + c > 0."""
    g = np.array([cx, cy]); L = np.hypot(cx, cy)
    if L < 1e-9:
        return BIG if c > 0 else Polygon()
    g = g / L; p0 = -c / L * g; t = np.array([-g[1], g[0]])
    return Polygon([p0 + t * 200, p0 - t * 200, p0 - t * 200 + g * 200, p0 + t * 200 + g * 200])


def strip(a):
    g = half(*a['n'], a['hw'] - a['off']).intersection(half(*-a['n'], a['hw'] + a['off']))
    if a['sense']:
        g = g.intersection(half(*(a['sense'] * a['t']), 0))
    return g


def plane(a, sg):
    """z = cx*x + cy*y + c on side sg of the ridge."""
    g = -a['s'] * sg * a['n']
    return g[0], g[1], a['R'] + a['s'] * sg * a['off']


def faces():
    dom = Polygon(RING).buffer(.35, join_style=2, mitre_limit=2.5)
    S = [strip(a) for a in ARMS]; out = []
    for k, a in enumerate(ARMS):
        for sg in (1, -1):
            cx, cy, c = plane(a, sg)
            g = dom.intersection(S[k]).intersection(half(*(sg * a['n']), -sg * a['off']))
            for j, b in enumerate(ARMS):
                if j == k or g.is_empty:
                    continue
                w = S[j]
                for sh in (1, -1):
                    dx, dy, e = plane(b, sh); ex, ey, f = dx - cx, dy - cy, e - c
                    if abs(ex) + abs(ey) + abs(f) < 1e-6:
                        f = 1 if j < k else -1
                    w = w.intersection(half(ex, ey, f))
                g = g.difference(w)
            for q in getattr(g, 'geoms', [g]):
                if q.geom_type == 'Polygon' and q.area > .05:
                    out.append((shapely.geometry.polygon.orient(q.simplify(.01), 1.0), (cx, cy, c), k, sg))
    return dom, out
DOM, FACES = faces()


def plz(pl, p):
    return pl[0] * p[0] + pl[1] * p[1] + pl[2]


def breaks(a, d, L, off=.0):
    """Distances along the line a + d*u where roof faces begin or end (peaks and valleys)."""
    line = LineString([a, a + d * L]); out = []
    for g, pl, k, sg in FACES:
        for v in g.exterior.coords:
            v = np.array(v); u = (v - a) @ d
            if .02 < u < L - .02 and line.distance(shapely.Point(v)) < .5 + off:
                out.append(u)
    return out


# ---------------------------------------------------------------- roof
def roof(m, lod):
    for g, pl, k, sg in FACES:
        for tri in shapely.get_parts(shapely.constrained_delaunay_triangles(g)):
            if tri.area > 1e-3:
                pts = list(shapely.geometry.polygon.orient(tri, 1.0).exterior.coords)[:-1]
                m.poly([(x, y, plz(pl, (x, y))) for x, y in pts], 'roof_asphalt', ROOF)
    # fascia round the edge and the soffit of the overhang
    ring = list(shapely.geometry.polygon.orient(DOM, 1.0).exterior.coords)
    for a, b in zip(ring, ring[1:]):
        a, b = np.array(a), np.array(b); L = np.linalg.norm(b - a); d = (b - a) / L; inw = np.array([-d[1], d[0]])
        n = max(1, int(L / .5))
        ts = np.unique(np.round(np.r_[np.linspace(0, L, n + 1), breaks(a, d, L)], 3))
        for u0, u1 in zip(ts, ts[1:]):
            p, q = a + d * u0, a + d * u1
            zp, zq = roof_z(p + inw * .02), roof_z(q + inw * .02)
            m.poly([(*p, zp - .2), (*q, zq - .2), (*q, zq + .012), (*p, zp + .012)], 'paint', TRIM)
            if lod == 0:
                r, s = p + inw * .37, q + inw * .37
                m.poly([(*p, zp - TH - .01), (*r, roof_z(r) - TH - .01), (*s, roof_z(s) - TH - .01), (*q, zq - TH - .01)], 'paint', TRIM)
    if lod:
        return
    # ridge caps on the eight ridges
    for a in ARMS:
        for sense in ((1, -1) if a['sense'] == 0 else (a['sense'],)):
            u = 0.
            while u < 40:
                p = a['n'] * a['off'] + a['t'] * sense * u; q = a['n'] * a['off'] + a['t'] * sense * (u + .5)
                if not DOM.buffer(-.15).contains(shapely.Point(q)):
                    break
                if abs(roof_z(p) - a['R']) < .01 and abs(roof_z(q) - a['R']) < .01:
                    m.tube((*p, a['R'] + .02), (*q, a['R'] + .02), .07, n=5, slot='roof_asphalt', color=RIDGE, caps=False)
                u += .5


def panels(m, lod):
    """Solar modules on the south slopes of the east and west arms."""
    a = ARMS[0]
    for g, pl, k, sg in FACES:
        if k != 0 or (sg * a['n'])[1] > 0:
            continue
        safe = g.buffer(-.28)
        sl = math.hypot(1, a['s'])
        for row in range(6):
            d0 = .45 + row * 1.66 / sl; d1 = d0 + 1.60 / sl
            u = -23.6
            while u < 23.6:
                q = [a['t'] * uu + a['n'] * (a['off'] + sg * d) for uu, d in ((u, d0), (u + .98, d0), (u + .98, d1), (u, d1))]
                if safe.contains(Polygon(q)) and abs(u) > 1.5:
                    pts = [(*p, plz(pl, p) + .07) for p in q]
                    if Polygon(q).exterior.is_ccw is False:
                        pts = pts[::-1]
                    m.poly(pts, 'glass', PANEL)
                    if lod == 0:
                        o = pts
                        for i in range(4):
                            p, r = o[i], o[(i + 1) % 4]
                            m.poly([(p[0], p[1], p[2] - .06), (r[0], r[1], r[2] - .06), r, p], 'metal', '#9aa0a6')
                u += 1.0


# ---------------------------------------------------------------- walls
def window(f, u0, u1, z0, z1, lod, pair):
    if lod:
        f.poly([(u0, -.015, z0), (u1, -.015, z0), (u1, -.015, z1), (u0, -.015, z1)], 'glass', GLASS); return
    d = .08
    f.poly([(u0, d, z0), (u1, d, z0), (u1, d, z1), (u0, d, z1)], 'glass', GLASS)
    f.poly([(u0, 0, z0), (u1, 0, z0), (u1, d, z0), (u0, d, z0)], 'paint', TRIM)
    f.poly([(u0, d, z1), (u1, d, z1), (u1, 0, z1), (u0, 0, z1)], 'paint', TRIM)
    f.poly([(u0, 0, z0), (u0, d, z0), (u0, d, z1), (u0, 0, z1)], 'paint', TRIM)
    f.poly([(u1, d, z0), (u1, 0, z0), (u1, 0, z1), (u1, d, z1)], 'paint', TRIM)
    for a, b, c, e in ((u0 - .1, u0, z0, z1 + .1), (u1, u1 + .1, z0, z1 + .1), (u0, u1, z1, z1 + .1)):
        f.box(a, b, -.04, 0, c, e, 'paint', TRIM, skip='b')
    f.box(u0 - .14, u1 + .14, -.07, 0, z0 - .08, z0, 'paint', TRIM, skip='b')
    n = 2 if pair else 1; w = (u1 - u0) / n
    for i in range(n):
        x0 = u0 + i * w
        for a, b in ((x0, x0 + .06), (x0 + w - .06, x0 + w)):
            f.box(a, b, d - .035, d, z0, z1, 'paint', TRIM, skip='b')
        for c, e in ((z0, z0 + .07), ((z0 + z1) / 2 - .03, (z0 + z1) / 2 + .03), (z1 - .07, z1)):
            f.box(x0 + .06, x0 + w - .06, d - .03, d, c, e, 'paint', TRIM, skip='blr')
        for x in (x0 + w / 3, x0 + 2 * w / 3):
            for c, e in ((z0 + .07, (z0 + z1) / 2 - .03), ((z0 + z1) / 2 + .03, z1 - .07)):
                f.box(x - .009, x + .009, d - .015, d, c, e, 'paint', TRIM, skip='budlr' if False else 'bud')
    if pair:
        f.box((u0 + u1) / 2 - .05, (u0 + u1) / 2 + .05, -.02, d - .04, z0, z1, 'paint', TRIM, skip='bud')


def door(f, c, lod):
    """Glazed door with a sidelight, 2.1 m high, at u = c."""
    u0, u1 = c - .75, c + .75
    if lod:
        f.poly([(u0, -.015, .05), (u1, -.015, .05), (u1, -.015, 2.2), (u0, -.015, 2.2)], 'glass', GLASS); return
    d = .09
    f.poly([(u0, d, .05), (u1, d, .05), (u1, d, 2.2), (u0, d, 2.2)], 'glass', GLASS)
    f.poly([(u0, d, 2.2), (u1, d, 2.2), (u1, 0, 2.2), (u0, 0, 2.2)], 'paint', TRIM)
    f.poly([(u0, 0, .05), (u0, d, .05), (u0, d, 2.2), (u0, 0, 2.2)], 'paint', TRIM)
    f.poly([(u1, d, .05), (u1, 0, .05), (u1, 0, 2.2), (u1, d, 2.2)], 'paint', TRIM)
    for a, b in ((u0 - .1, u0), (u1, u1 + .1)):
        f.box(a, b, -.04, 0, .05, 2.3, 'paint', TRIM, skip='b')
    f.box(u0, u1, -.04, 0, 2.2, 2.3, 'paint', TRIM, skip='b')
    # leaf: stiles, rails, kick panel; sidelight mullion
    x0, x1 = u0 + .04, u0 + 1.02
    for a, b in ((x0, x0 + .12), (x1 - .12, x1)):
        f.box(a, b, d - .05, d, .07, 2.15, 'paint', TRIM, skip='b')
    for z0, z1 in ((.07, .36), (1.0, 1.08), (2.03, 2.15)):
        f.box(x0 + .12, x1 - .12, d - .045, d, z0, z1, 'paint', TRIM, skip='blr')
    f.box(x1 + .03, x1 + .1, d - .05, d, .05, 2.2, 'paint', TRIM, skip='b')
    f.box(u1 - .06, u1, d - .04, d, .05, 2.2, 'paint', TRIM, skip='b')
    f.box(x1 + .1, u1 - .06, d - .035, d, .05, .36, 'paint', TRIM, skip='blr')
    # pull handle near the meeting edge
    for z in (.93, 1.2):
        f.box(x1 - .09, x1 - .06, d - .1, d - .05, z, z + .03, 'metal', '#b9bcc0')
    f.box(x1 - .09, x1 - .06, d - .13, d - .1, .9, 1.26, 'metal', '#b9bcc0')
    f.box(u0, u1, -.05, d, .0, .05, 'metal', '#8c8f92')


def awning(f, c, lod):
    w = 1.25; y = -1.15; z0, z1 = 2.34, 2.9
    f.poly([(c - w, y, z0 + .1), (c + w, y, z0 + .1), (c + w, 0, z1), (c - w, 0, z1)], 'paint', AWN)
    f.poly([(c - w, 0, z1 - .04), (c + w, 0, z1 - .04), (c + w, y, z0 + .06), (c - w, y, z0 + .06)], 'paint', AWN)
    for x, s in ((c - w, -1), (c + w, 1)):
        tri = [(x, 0, z0 + .1), (x, y, z0 + .1), (x, 0, z1)]
        f.poly(tri[::-1] if s > 0 else tri, 'paint', AWN)
        back = [(x - s * .015, q[1], q[2]) for q in tri]
        f.poly(back if s > 0 else back[::-1], 'paint', AWN)
    f.poly([(c - w, y, z0 - .12), (c + w, y, z0 - .12), (c + w, y, z0 + .1), (c - w, y, z0 + .1)], 'paint', AWN)
    f.poly([(c + w, y + .016, z0 - .12), (c - w, y + .016, z0 - .12), (c - w, y + .016, z0 + .105), (c + w, y + .016, z0 + .105)], 'paint', AWN)
    if lod == 0:
        for x in (c - w, c + w):
            f.tube((x, 0, z0 + .08), (x, y + .08, z0 + .08), .02, n=6, slot='metal', color='#c8cac6')


def lamp(f, u, z=1.8):
    f.box(u - .05, u + .05, -.05, 0, z - .08, z + .08, 'metal', '#2c2e30', skip='b')
    f.box(u - .08, u + .08, -.17, -.05, z - .1, z + .12, 'lit_glass', '#e8ddb8')
    f.box(u - .1, u + .1, -.19, -.03, z + .12, z + .16, 'metal', '#2c2e30')


def facade(m, a, b, lod, wins=(), doors=(), extra=None, i=0):
    """wins: (centre u, width, sill, head, is pair)."""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); t = (b - a) / L; inw = np.array([-t[1], t[0]])
    top = lambda u: roof_z(a + t * min(max(u, .01), L - .01) + inw * .03) - TH
    f = Mesh('f'); holes = [(c - w / 2, c + w / 2, z0, z1) for c, w, z0, z1, p in wins] + [(c - .75, c + .75, .0, 2.2) for c in doors]
    cuts = sorted(set([0, L] + [x for h in holes for x in h[:2]] + list(np.arange(0, L, .25 if lod == 0 else .8)) + breaks(a, t, L)))
    for u0, u1 in zip(cuts, cuts[1:]):
        if u1 - u0 < 1e-4:
            continue
        z = -.3; mid = (u0 + u1) / 2
        for h in sorted([h for h in holes if h[0] < mid < h[1]], key=lambda h: h[2]):
            if lod == 0:
                if h[2] > z:
                    f.poly([(u0, 0, z), (u1, 0, z), (u1, 0, h[2]), (u0, 0, h[2])], 'clapboard', SIDE)
                z = h[3]
        f.poly([(u0, 0, z), (u1, 0, z), (u1, 0, top(u1)), (u0, 0, top(u0))], 'clapboard', SIDE)
    for c, w, z0, z1, p in wins:
        window(f, c - w / 2, c + w / 2, z0, z1, lod, p)
    for c in doors:
        door(f, c, lod)
    # base course and corner boards
    if lod == 0:
        segs = [0] + [x for c in doors for x in (c - .86, c + .86)] + [L]
        for u0, u1 in zip(segs[::2], segs[1::2]):
            f.box(u0, u1, -.05, 0, -.3, .24, 'concrete', FOUND, skip='bd')
        for u0, u1 in ((0, .12), (L - .12, L)):
            f.box(u0, u1, -.035, 0, .24, min(top(u0), top(u1)) - .01, 'paint', TRIM, skip='bd')
    if extra:
        extra(f, L, top)
    m.add(f, at=(a[0], a[1], 0), yaw=math.atan2(t[1], t[0]))


def downpipe(f, u, top):
    z = top(u) - .02
    f.tube((u, -.09, .15), (u, -.09, z), .045, n=6, slot='paint', color=TRIM)
    f.tube((u, -.09, .15), (u, -.3, .08), .045, n=6, slot='paint', color=TRIM)


def louvre(f, c, z, lod):
    r = .5; n = 10 if lod == 0 else 5
    pts = [(c + r * math.cos(x), -.02, z + r * math.sin(x)) for x in np.linspace(0, math.pi, n)]
    f.poly(pts, 'paint', '#c9cbc4')
    if lod == 0:
        for k in range(4):
            zz = z + .06 + k * .1; h = math.sqrt(max(r * r - (zz + .03 - z) ** 2, .01)) - .04
            f.box(c - h, c + h, -.05, -.022, zz, zz + .035, 'paint', TRIM, skip='b')
        for x0, x1 in zip(np.linspace(0, math.pi, 9), np.linspace(0, math.pi, 9)[1:]):
            f.tube((c + r * math.cos(x0), -.035, z + r * math.sin(x0)), (c + r * math.cos(x1), -.035, z + r * math.sin(x1)), .035, n=4, slot='paint', color=TRIM, caps=False)
        f.box(c - r - .05, c + r + .05, -.055, 0, z - .06, z, 'paint', TRIM, skip='b')


def oval(f, c, z, lod):
    n = 16 if lod == 0 else 8
    for d, ra, rb, col in ((-.05, .72, .24, TRIM), (-.07, .66, .19, '#24372f')):
        f.poly([(c + ra * math.cos(x), d, z + rb * math.sin(x)) for x in np.arange(n) * 2 * math.pi / n], 'paint', col)


def walls(m, lod):
    n = len(RING)
    for i in range(n):
        a, b = RING[i], RING[(i + 1) % n]; L = float(np.linalg.norm(b - a))
        wins, doors, ex = [], [], []
        if i in (6, 10, 14, 2):                      # cardinal gables: south, east, north, west
            for u in (2.35, 6.0, L - 6.0, L - 2.35):
                wins.append((u, 1.8, .95, 2.2, True))
            if i != 2:
                doors.append(L / 2 - .2)

                def ex1(f, L, top, i=i):
                    awning(f, L / 2 - .2, lod)
                    if i == 6:
                        oval(f, L / 2 - .2, 3.35, lod)
                    if lod == 0:
                        lamp(f, L / 2 + .95)
                ex.append(ex1)
            else:
                wins.append((L / 2, 1.8, .95, 2.2, True))

            def ex2(f, L, top):
                louvre(f, L / 2, 5.15, lod)
            ex.append(ex2)
        elif i in (0, 4, 8, 12):                     # diagonal gables
            for k in (-1, 0, 1):
                wins.append((L / 2 + k * L * .26, 1.15, 1.15, 2.15, False))
        else:                                        # short eave walls beside the arms
            wins.append((L / 2, 1.7 if L > 4.5 else 1.1, .95, 2.2, L > 4.5))
            if lod == 0:
                def ex3(f, L, top, i=i):
                    downpipe(f, .24 if i % 4 == 1 else L - .24, top)
                ex.append(ex3)
        facade(m, a, b, lod, wins, doors, lambda f, L, top, ex=ex: [e(f, L, top) for e in ex], i=i)


def outdoors(m, lod):
    """Stoops at the three doors, condenser units at two diagonal faces, roof pipes."""
    for i in (6, 10, 14):
        a, b = RING[i], RING[(i + 1) % len(RING)]; L = np.linalg.norm(b - a); t = (b - a) / L
        f = Mesh('s'); c = L / 2 - .2
        f.box(c - 1.15, c + 1.15, -1.1, -.01, -.3, .03 if lod == 0 else .05, 'concrete', '#a7a59f', skip='d')
        m.add(f, at=(a[0], a[1], 0), yaw=math.atan2(t[1], t[0]))
    if lod == 0:
        for i, us in ((8, (.22, .5)), (4, (.75,))):
            a, b = RING[i], RING[(i + 1) % len(RING)]; L = np.linalg.norm(b - a); t = (b - a) / L
            for k in us:
                f = Mesh('u'); c = L * k + .9
                f.box(c - .5, c + .5, -1.25, -.35, -.2, .08, 'concrete', '#a5a39d', skip='d')
                f.box(c - .42, c + .42, -1.18, -.42, .08, .82, 'metal', '#b7b9b4')
                for z in (.2, .34, .48, .62):
                    f.box(c - .36, c + .36, -1.2, -1.18, z, z + .05, 'metal', '#6d7072', skip='b')
                f.lathe([(.28, .82), (.28, .86), (.02, .88)], n=10, center=(c, -.8), slot='metal', color='#4c5052')
                f.tube((c + .2, -.42, .5), (c + .2, 0, .5), .03, n=6, slot='metal', color='#33363a')
                m.add(f, at=(a[0], a[1], 0), yaw=math.atan2(t[1], t[0]))
        for x, y in ((-20.0, 4.2), (-19.0, 2.1), (-17.0, -1.9), (20.4, 3.0), (17.4, -5.4), (-3.4, -16.3), (3.9, -18.4)):
            z = roof_z(np.array([x, y]))
            m.tube((x, y, z - .1), (x, y, z + .42), .09, n=8, slot='metal', color='#c3c5c2')
            m.tube((x, y, z + .42), (x, y, z + .5), .15, n=8, slot='metal', color='#8e9294')


def build(b, lod, m, pieces):
    roof(m, lod)
    walls(m, lod)
    panels(m, lod)
    outdoors(m, lod)
    proud(m)


def proud(m, d=.015):
    """Trim that lies in the plane of a wall is moved out a little, so the two do not flicker."""
    def plane_(i):
        P = np.array([m.v[k] for k in i], float); n = sum(np.cross(P[k] - P[0], P[k + 1] - P[0]) for k in range(1, len(P) - 1)); l = np.linalg.norm(n)
        return P, n / l if l > 1e-9 else None
    W = {}
    for i, s, c, sm in m.f:
        if s in ('block', 'clapboard', 'board_batten'):
            P, n = plane_(i)
            if n is not None and abs(n[2]) < .01:
                W.setdefault(tuple(np.round(n[:2], 2)), []).append((n @ P[0], P.min(0), P.max(0)))
    for j, (i, s, c, sm) in enumerate(m.f):
        if s != 'paint':
            continue
        P, n = plane_(i)
        if n is None or abs(n[2]) > .01:
            continue
        for a, lo, hi in W.get(tuple(np.round(n[:2], 2)), ()):
            if abs(n @ P[0] - a) < .004 and ((np.minimum(hi, P.max(0)) - np.maximum(lo, P.min(0))) > -.002).all():
                k0 = len(m.v); m.v.extend(tuple(p + n * d) for p in P); m.f[j] = (tuple(range(k0, k0 + len(P))), s, c, sm); break
