"""The blue-grey office and apartment building at the north end of the Amherst Office Park, South Amherst (ma-115852_899585).
The record says 1998, two storeys: that is the parcel's older building. What stands on this outline was built 2014-2015 and has three
storeys (offices on the ground floor, apartments above).
MEASURED (scan 2015): the roof (middle gable 0.29 pitch with its ridge at 13.3 m, the two wing gables 0.73 pitch at 13.5 and 13.7 m,
the low-pitched shed dormers on the east and west slopes and the notches between them), the porch roof, the ground falling to the east.
FOUND (local news blog with drone and ground photographs, 2015; MassGIS aerial 2025): blue-grey clapboard, white trim, grey shingles;
the south front (two gabled wings with three rows of windows, skirt roofs, a recessed middle with porch, gabled portico and bay window);
the east side with stacked white balconies and a lean-to with six brown garage doors and a white door; balconies on the west; solar
panels on the south slope of the middle roof; a white-clad chimney; heat pump units along the south wall.
INFERRED: window places on the parts seen only at a slant; the west entrance from the aerial's parking and walk.
MADE UP: the north side (windows, the two ground-floor decks' railings and stairs), door furniture, lamps, downpipes."""
import numpy as np, math
import shapely
from shapely.geometry import Polygon, LineString, Point, box as sbox
from mesh import Mesh

NAME = 'south amherst office park apartments'; IDS = ['ma-115852_899585']
SEAT = {'ma-115852_899585': .7}
SIDE = '#b0c3cf'; TRIM = '#e9eae6'; ROOF = '#74757c'; RIDGE = '#5f6067'; GLASS = '#34424f'; CONC = '#9b9992'; DECK = '#8a6a52'; GARAGE = '#8a5a38'; PANEL = '#232c3d'
YAW = math.radians(6.67)

# ground of the ground file round the outline (record coordinates)
RECRING = [(-23.22, -13.48), (7.49, -9.89), (8.02, -14.44), (23.39, -12.64), (19.89, 17.31), (4.86, 15.55), (5.51, 10.0), (-10.9, 8.08), (-11.29, 11.44), (-25.94, 9.73)]
GROUND = [[1.47, 1.50, 1.38, 1.33, 1.27, 1.21, 1.14], [1.14, 1.10], [1.10, .85, .31, -.73], [-.73, -.99, -1.10, -1.23, -1.30, -1.34, -1.35],
          [-1.35, -1.14, -.95, -.45], [-.45, -.50], [-.50, -.40, -.45, -.30], [-.30, .04], [.04, .19, .64], [.64, 1.31, 1.67, 1.58, 1.47]]
_c, _s = math.cos(YAW), math.sin(YAW)
_G = []
for k, g in enumerate(GROUND):
    a, b = np.array(RECRING[k]), np.array(RECRING[(k + 1) % len(RECRING)])
    for t in np.linspace(0, 1, 40):
        p = a + (b - a) * t
        _G.append((p[0] * _c + p[1] * _s, -p[0] * _s + p[1] * _c, np.interp(t, np.linspace(0, 1, len(g)), g)))
_G = np.array(_G)


def gr(x, y):
    """Ground height (scan heights) near a point of the building frame."""
    d = np.hypot(_G[:, 0] - x, _G[:, 1] - y)
    return float(_G[np.argmin(d), 2]) - .7


# ---------------------------------------------------------------- roof planes: z = cx*x + cy*y + c over a rectangle
def P(x0, x1, y0, y1, z_at, x_at=None, y_at=None, sx=0., sy=0.):
    return dict(dom=sbox(x0, y0, x1, y1), pl=(sx, sy, z_at - sx * (x_at or 0) - sy * (y_at or 0)))


PLANES = [
    P(-17, 13.5, -9.05, .3, 13.75, y_at=.3, sy=.67), P(-17, 13.5, .3, 9.65, 13.75, y_at=.3, sy=-.67),
    P(-9.5, 5.7, -9.05, -.9, 12.45, y_at=-2, sy=.29), P(-9.5, 5.7, 1.1, 9.65, 11.8, y_at=4, sy=-.25),
    P(6.0, 11, -14.1, -8.7, 11.2, x_at=8, sx=.29), P(6.0, 11, 9.3, 13.9, 11.2, x_at=8, sx=.29),
    P(-24.98, -17, -11.05, 13.03, 13.7, x_at=-17, sx=.735), P(-17, -9.55, -11.05, 13.03, 13.7, x_at=-17, sx=-.735),
    P(5.95, 13.5, -15.65, 15.25, 13.5, x_at=13.5, sx=.73), P(13.5, 22.15, -15.65, 15.25, 13.5, x_at=13.5, sx=-.73),
    P(-25.15, -17, -9.9, .7, 11.7, x_at=-21, sx=.31), P(-25.15, -17, 2.4, 12.0, 11.7, x_at=-21, sx=.31),
    P(13.5, 22.3, -14.3, -9.1, 11.2, x_at=19, sx=-.29), P(13.5, 22.3, -8.2, 5.2, 11.2, x_at=19, sx=-.29),
    P(13.5, 22.3, 6.2, 13.9, 11.2, x_at=19, sx=-.29),
]
UNION = shapely.unary_union([p['dom'] for p in PLANES])


def pz(pl, x, y):
    return pl[0] * x + pl[1] * y + pl[2]


def roof_z(x, y, tol=1e-6):
    z = [pz(p['pl'], x, y) for p in PLANES if p['dom'].distance(Point(x, y)) <= tol]
    return max(z) if z else 8.2


BIG = Polygon([(-90, -90), (90, -90), (90, 90), (-90, 90)])


def half(cx, cy, c):
    g = np.array([cx, cy], float); L = np.hypot(*g)
    if L < 1e-9:
        return BIG if c > 0 else Polygon()
    g /= L; p0 = -c / L * g; t = np.array([-g[1], g[0]])
    return Polygon([p0 + t * 300, p0 - t * 300, p0 - t * 300 + g * 300, p0 + t * 300 + g * 300])


def faces():
    out = []
    for k, a in enumerate(PLANES):
        g = a['dom']
        for j, b in enumerate(PLANES):
            if j == k or g.is_empty:
                continue
            ex, ey, f = (b['pl'][i] - a['pl'][i] for i in range(3))
            if abs(ex) + abs(ey) < 1e-9 and abs(f) < 1e-6:
                f = 1 if j < k else -1
            g = g.difference(b['dom'].intersection(half(ex, ey, f)))
        for q in getattr(g, 'geoms', [g]):
            if q.geom_type == 'Polygon' and q.area > .05:
                out.append((shapely.geometry.polygon.orient(q.simplify(.005), 1.0), a['pl']))
    return out
FACES = faces()


FOOT = Polygon([(-24.63, -10.69), (-9.9, -10.69), (-9.9, -8.7), (6.3, -8.7), (6.3, -15.27), (21.76, -15.27), (21.76, 14.88), (6.63, 14.88), (6.63, 9.29),
                (-9.89, 9.29), (-9.88, 12.67), (-24.63, 12.68)])


def tris(m, g, pl, slot, col, dz=0.):
    for t in shapely.get_parts(shapely.constrained_delaunay_triangles(g)):
        if t.area > 2e-3:
            pts = list(shapely.geometry.polygon.orient(t, 1.0).exterior.coords)[:-1]
            m.poly([(x, y, pz(pl, x, y) + dz) for x, y in pts], slot, col)


def roof(m, lod):
    for g, pl in FACES:
        tris(m, g, pl, 'roof_asphalt', ROOF)
        ring = list(g.exterior.coords)
        for a, b in zip(ring, ring[1:]):
            a, b = np.array(a), np.array(b); L = np.linalg.norm(b - a)
            if L < .05:
                continue
            d = (b - a) / L; out = np.array([d[1], -d[0]]); n = max(1, int(L / 1.2) if lod == 0 else 1)
            ts = list(np.linspace(0, L, n + 1))
            x_ = LineString([a, b]).intersection(FOOT.exterior)
            for q_ in getattr(x_, 'geoms', [x_]):
                ts += [float((np.array(c_) - a) @ d) for c_ in q_.coords]
            ts = sorted(set(round(float(v), 3) for v in ts if -1e-3 < v < L + 1e-3))
            for u0, u1 in zip(ts, ts[1:]):
                if u1 - u0 < 2e-3:
                    continue
                p, q = a + d * u0, a + d * u1; mid = (p + q) / 2 + out * .03
                zp, zq = pz(pl, *p), pz(pl, *q)
                if not UNION.contains(Point(mid)):
                    # eave or rake: fascia board and a strip of soffit
                    m.poly([(*p, zp - .24), (*q, zq - .24), (*q, zq + .012), (*p, zp + .012)], 'paint', TRIM)
                    if lod == 0:
                        r, s = p - out * .36, q - out * .36
                        m.poly([(*p, zp - .16), (*r, pz(pl, *r) - .16), (*s, pz(pl, *s) - .16), (*q, zq - .16)], 'paint', TRIM)
                else:
                    z0, z1 = roof_z(*(p + out * .03)), roof_z(*(q + out * .03))
                    if zp - z0 > .12 or zq - z1 > .12:
                        face = [(*p, min(z0, zp)), (*q, min(z1, zq)), (*q, zq), (*p, zp)]
                        if zp - min(z0, zp) < .02 and zq - min(z1, zq) < .02:
                            continue
                        face = [v for k_, v in enumerate(face) if np.linalg.norm(np.array(v) - np.array(face[k_ - 1])) > .01]
                        if len(face) < 3:
                            continue
                        if FOOT.buffer(.06).contains(Point((p + q) / 2)):
                            m.poly(face, 'clapboard', SIDE)
                        else:                     # under the overhang: a board seen from both sides
                            m.poly(face, 'paint', SIDE)
                            m.poly([(v[0] - out[0] * .025, v[1] - out[1] * .025, v[2]) for v in face][::-1], 'paint', SIDE)
                            continue
                        if lod == 0:
                            o = out * .02
                            m.poly([(*(p + o), zp - .14), (*(q + o), zq - .14), (*(q + o), zq + .012), (*(p + o), zp + .012)], 'paint', TRIM)
    # chimney
    z = roof_z(.5, 2.5)
    m.box(-.15, 1.15, 2.0, 3.0, z - .8, 14.3, 'clapboard', '#d8d9d5', skip='d')
    m.box(-.28, 1.28, 1.87, 3.13, 14.3, 14.45, 'paint', TRIM)
    if lod == 0:
        for x, y in ((-12.5, 1.4), (-11.8, 1.4), (-11.1, 1.4), (7.6, 1.4), (8.3, 1.4), (9.0, 1.4), (-20.5, 6.), (17.5, -3.)):
            z = roof_z(x, y)
            m.tube((x, y, z - .1), (x, y, z + .35), .08, n=6, slot='metal', color='#d4d5d2')


def panels(m, lod):
    south = [(shapely.unary_union([g for g, p in FACES if p == pl]).buffer(-.04), pl) for pl in {p for g, p in FACES if p[1] > .1 and abs(p[0]) < .1}]
    for x0, x1, y0, rows in ((-13.6, 6.6, -3.15, 1), (-9.3, 4.2, -7.3, 2)):
        for r in range(rows):
            d0 = y0 + r * 1.2; d1 = d0 + 1.12
            u = x0
            while u < x1:
                r_ = sbox(u, d0, u + 1.66, d1)
                for free, pl in south:
                    if free.contains(r_):
                        pts = [(a, b, pz(pl, a, b) + .08) for a, b in ((u, d0), (u + 1.64, d0), (u + 1.64, d1), (u, d1))]
                        m.poly(pts, 'glass', PANEL)
                        if lod == 0:
                            for i in range(2):
                                p, q = pts[i], pts[(i + 1) % 4]
                                m.poly([(p[0], p[1], p[2] - .07), (q[0], q[1], q[2] - .07), q, p], 'metal', '#9aa0a6')
                u += 1.7


# ---------------------------------------------------------------- walls
def quad(f, u0, u1, y, z0, z1, slot, col):
    f.poly([(u0, y, z0), (u1, y, z0), (u1, y, z1), (u0, y, z1)], slot, col)


def opening(f, o, lod):
    u0, u1, z0, z1, kind = o
    if kind == 'garage':
        if lod:
            quad(f, u0, u1, -.012, z0, z1, 'paint', GARAGE); return
    elif lod:
        quad(f, u0, u1, -.012, z0, z1, 'glass', GLASS); return
    d = .12 if kind == 'garage' else .07
    quad(f, u0, u1, d, z0, z1, 'paint' if kind == 'garage' else 'glass', GARAGE if kind == 'garage' else GLASS)
    # reveals
    f.poly([(u0, 0, z0), (u1, 0, z0), (u1, d, z0), (u0, d, z0)], 'paint', TRIM)
    f.poly([(u0, d, z1), (u1, d, z1), (u1, 0, z1), (u0, 0, z1)], 'paint', TRIM)
    f.poly([(u0, 0, z0), (u0, d, z0), (u0, d, z1), (u0, 0, z1)], 'paint', TRIM)
    f.poly([(u1, d, z0), (u1, 0, z0), (u1, 0, z1), (u1, d, z1)], 'paint', TRIM)
    # casing: a flat frame proud of the boards
    w = .09; sill = kind == 'win'; y = -.035
    quad(f, u0 - w, u0, y, z0 - (w if sill else 0), z1 + w, 'paint', TRIM)
    quad(f, u1, u1 + w, y, z0 - (w if sill else 0), z1 + w, 'paint', TRIM)
    quad(f, u0, u1, y, z1, z1 + w, 'paint', TRIM)
    if sill:
        quad(f, u0, u1, y, z0 - w, z0, 'paint', TRIM)
    f.poly([(u0 - w, y, z1 + w), (u1 + w, y, z1 + w), (u1 + w, 0, z1 + w), (u0 - w, 0, z1 + w)], 'paint', TRIM)
    g = d - .012
    if kind == 'win':
        quad(f, u0, u1, g, (z0 + z1) / 2 - .03, (z0 + z1) / 2 + .03, 'paint', TRIM)
        for c in (u0, u1 - .05):
            quad(f, c, c + .05, g - .004, z0, z1, 'paint', TRIM)
        for c in (u0 + (u1 - u0) / 3, u0 + 2 * (u1 - u0) / 3):
            quad(f, c - .012, c + .012, g - .008, z0, z1, 'paint', TRIM)
        for c in (z0 + (z1 - z0) / 4, z0 + 3 * (z1 - z0) / 4):
            quad(f, u0, u1, g - .016, c - .012, c + .012, 'paint', TRIM)
        for c in (z0, z1 - .05):
            quad(f, u0, u1, g - .02, c, c + .05, 'paint', TRIM)
    elif kind in ('french', 'door', 'double'):
        n = {'door': 1, 'double': 2, 'french': max(2, round((u1 - u0) / .95))}[kind]; wd = (u1 - u0) / n
        for i in range(n):
            a = u0 + i * wd
            quad(f, a, a + .09, g, z0, z1, 'paint', TRIM)
            quad(f, a + wd - .09, a + wd, g, z0, z1, 'paint', TRIM)
            quad(f, a + .09, a + wd - .09, g, z0, z0 + .28, 'paint', TRIM)
            quad(f, a + .09, a + wd - .09, g, z1 - .11, z1, 'paint', TRIM)
            quad(f, a + .09, a + wd - .09, g, z0 + 1.0, z0 + 1.06, 'paint', TRIM)
        if kind == 'door':
            f.box(u1 - .17, u1 - .13, d - .08, d - .02, z0 + .95, z0 + 1.2, 'metal', '#b9bcc0')
        elif kind == 'double':
            for c in ((u0 + u1) / 2 - .09, (u0 + u1) / 2 + .06):
                f.box(c, c + .03, d - .1, d - .02, z0 + .9, z0 + 1.35, 'metal', '#b9bcc0')
    elif kind == 'garage':
        for k in range(1, 4):
            c = z0 + (z1 - z0) * k / 4
            quad(f, u0, u1, d - .012, c - .015, c + .015, 'paint', '#6c432a')
        f.box((u0 + u1) / 2 - .12, (u0 + u1) / 2 + .12, d - .06, d - .01, z0 + .75, z0 + .8, 'metal', '#2c2e30')


def facade(m, a, b, opens, lod, base=None, top=None, extra=None, corner=True, band=None):
    """opens: (u0, u1, z0, z1, kind). a->b with the outside to the right."""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); t = (b - a) / L; inw = np.array([-t[1], t[0]])
    if top is None:
        top = lambda u: roof_z(*(a + t * min(max(u, .02), L - .02) + inw * .04), tol=.0) - .15
    if base is None:
        base = lambda u: gr(*(a + t * u))
    f = Mesh('f')
    opens = [o for o in opens if o[3] < min(top(o[0] + .001), top(o[1] - .001)) - .04]
    cuts = [0, L] + ([x for o in opens for x in o[:2]] + list(np.arange(0, L, .5)) if lod == 0 else list(np.arange(0, L, 3.0)))
    for g, pl in FACES:                       # corners of the roof faces that lie on this wall
        for v in g.exterior.coords:
            u = (np.array(v) - a) @ t
            if 0 < u < L and abs((np.array(v) - a) @ inw) < .8:
                cuts.append(u)
    cuts = sorted(set(round(float(c), 3) for c in cuts))
    for u0, u1 in zip(cuts, cuts[1:]):
        if u1 - u0 < 2e-3:
            continue
        z = min(base(u0), base(u1)) - .4; mid = (u0 + u1) / 2
        for o in sorted([o for o in opens if o[0] < mid < o[1]], key=lambda o: o[2]):
            if lod == 0:
                if o[2] > z:
                    quad(f, u0, u1, 0, z, o[2], 'clapboard', SIDE)
                z = o[3]
        f.poly([(u0, 0, z), (u1, 0, z), (u1, 0, top(u1 - .001)), (u0, 0, top(u0 + .001))], 'clapboard', SIDE)
    for o in opens:
        opening(f, o, lod)
    if corner and lod == 0:
        for u0, u1, ue in ((0, .14, .01), (L - .14, L, L - .01)):
            f.box(u0, u1, -.045, 0, base(ue) - .3, min(top(u0 + .001), top(u1 - .001)) - .01, 'paint', TRIM, skip='bd')
    if band:                                  # skirt roof across the wall: (u0, u1, z)
        u0, u1, z = band
        f.poly([(u0, -.55, z), (u1, -.55, z), (u1, 0, z + .5), (u0, 0, z + .5)], 'roof_asphalt', ROOF)
        quad(f, u0, u1, -.55, z - .14, z, 'paint', TRIM)
        f.poly([(u0, 0, z - .14), (u1, 0, z - .14), (u1, -.55, z - .14), (u0, -.55, z - .14)], 'paint', TRIM)
        f.poly([(u0, 0, z - .14), (u0, -.55, z - .14), (u0, -.55, z), (u0, 0, z + .5)], 'paint', TRIM)
        f.poly([(u1, -.55, z - .14), (u1, 0, z - .14), (u1, 0, z + .5), (u1, -.55, z)], 'paint', TRIM)
    if extra:
        extra(f, L)
    m.add(f, at=(a[0], a[1], 0), yaw=math.atan2(t[1], t[0]))


def win(u, z0, z1, w=1.0):
    return (u - w / 2, u + w / 2, z0, z1, 'win')


R1, R2, R3 = (1.65, 3.15), (4.65, 6.2), (8.0, 9.45)


def rail(f, p, q, z, lod):
    """White railing from p to q (u, y) with its foot at z."""
    p, q = np.array(p, float), np.array(q, float); L = np.linalg.norm(q - p); d = (q - p) / L
    def bar(a, b, z0, z1, w):
        f.box(min(a[0], b[0]) - w, max(a[0], b[0]) + w, min(a[1], b[1]) - w, max(a[1], b[1]) + w, z0, z1, 'paint', TRIM, skip='d')
    bar(p, q, z + .98, z + 1.06, .035)
    bar(p, q, z + .08, z + .14, .025)
    for k in range(int(L / 1.8) + 2):
        c = p + d * min(k * L / (int(L / 1.8) + 1), L)
        bar(c, c, z, z + 1.12, .055)
    if lod == 0:
        n = int(L / .17)
        for k in range(1, n):
            c = p + d * k * L / n
            f.box(c[0] - .018, c[0] + .018, c[1] - .018, c[1] + .018, z + .14, z + .98, 'paint', TRIM, skip='ud')


def balcony(f, u0, u1, z, lod, depth=1.35):
    if lod:
        f.box(u0, u1, -depth, -.01, z - .22, z, 'paint', TRIM)
        quad(f, u0, u1, -depth, z + .5, z + 1.05, 'paint', TRIM)
        return
    f.box(u0, u1, -depth, -.01, z - .22, z, 'paint', TRIM, skip='b')
    rail(f, (u0 + .06, -depth + .06), (u1 - .06, -depth + .06), z, lod)
    rail(f, (u0 + .07, -depth + .2), (u0 + .07, -.1), z - .004, lod)
    rail(f, (u1 - .07, -depth + .2), (u1 - .07, -.1), z - .004, lod)


def lamp(f, u, z):
    f.box(u - .05, u + .05, -.05, 0, z - .08, z + .1, 'metal', '#232426', skip='b')
    f.box(u - .09, u + .09, -.22, -.05, z - .14, z + .12, 'lit_glass', '#e8ddb8')
    f.box(u - .12, u + .12, -.25, -.02, z + .12, z + .18, 'metal', '#232426')


def vent(f, u, z):
    f.box(u - .42, u + .42, -.05, 0, z, z + .55, 'paint', TRIM, skip='b')
    for k in range(4):
        quad(f, u - .34, u + .34, -.06, z + .06 + k * .12, z + .12 + k * .12, 'paint', '#7d8490')


def pump(f, u, g, lod):
    """Heat pump outdoor unit on a pad."""
    f.box(u - .5, u + .5, -.55, -.1, g - .05, g + .12, 'concrete', CONC, skip='d')
    f.box(u - .42, u + .42, -.5, -.14, g + .18, g + .88, 'paint', '#d6d7d2')
    if lod == 0:
        f.lathe([(.001, -.0), (.24, .0)], n=10, center=(0, 0), slot='metal', color='#44484b') if False else None
        n = 12
        f.poly([(u - .1 + .26 * math.cos(x), -.512, g + .53 + .26 * math.sin(x)) for x in np.arange(n) * 2 * math.pi / n], 'metal', '#3f4346')
        f.box(u - .36, u - .3, -.45, -.2, g + .12, g + .18, 'metal', '#3f4346')
        f.box(u + .3, u + .36, -.45, -.2, g + .12, g + .18, 'metal', '#3f4346')


def walls(m, lod):
    # south gable of the west wing
    op = [win(u, *R1) for u in (2.2, 4.3, 6.3, 8.5, 10.7, 13.1)] + [win(u, *R2) for u in (1.6, 3.6, 5.8, 8.1, 10.4, 12.6)] + [win(u, *R3) for u in (3.2, 5.4, 7.6, 10.0)]

    def ex_w(f, L):
        vent(f, 7.63, 11.6)
        for u in (3.2, 9.3, 12.0):
            pump(f, u, .66, lod)
        if lod == 0:
            for u in (5.3, 7.4, 9.6):
                lamp(f, u, 3.5)
    facade(m, (-24.63, -10.69), (-9.9, -10.69), op, lod, extra=ex_w, band=(.03, 14.7, 7.05))
    # south gable of the east wing
    op = [win(u, *R1) for u in (1.7, 4.2, 6.5, 8.9, 11.1, 13.2)] + [win(u, *R2) for u in (2.0, 4.4, 6.9, 9.3, 11.5, 13.7)] + [win(u, *R3) for u in (4.7, 7.2, 9.6, 11.8)]

    def ex_e(f, L):
        vent(f, 7.3, 11.4)
        for u in (2.9, 5.4, 10.0, 12.2, 14.2):
            pump(f, u, min(.55, gr(6.3 + u, -15.3)), lod)
        if lod == 0:
            for u in (3.0, 11.9):
                lamp(f, u, 3.5)
    facade(m, (6.3, -15.27), (21.76, -15.27), op, lod, extra=ex_e, band=(.03, 15.43, 7.05))
    # the recessed middle of the south front
    X = -9.9
    op = [win(x - X, *R2) for x in (-8.6, -6.3, -4.1, -1.9, .3, 2.5, 4.6)] + [win(x - X, *R3) for x in (-8.8, -6.6, 2.5, 4.6)]
    op += [(-2.6 - X, -.4 - X, 1.15, 3.35, 'double'), (-6.9 - X, -5.9 - X, 1.15, 3.35, 'door'), (2.6 - X, 3.6 - X, 1.15, 3.35, 'door')]
    op += [win(x - X, 2.0, 3.35, 1.2) for x in (-8.5, -4.3, 1.1, 5.0)]

    def ex_c(f, L):
        # bay window on the top floor
        c = -2.0 - X; z0, z1 = 7.95, 9.55
        pts = [(c - 1.55, 0), (c - 1.05, -.5), (c + 1.05, -.5), (c + 1.55, 0)]
        for (ua, ya), (ub, yb) in zip(pts, pts[1:]):
            f.poly([(ua, ya, z0 + .12), (ub, yb, z0 + .12), (ub, yb, z1 - .12), (ua, ya, z1 - .12)], 'glass', GLASS)
            for a0, a1 in ((z0 - .1, z0 + .12), (z1 - .12, z1 + .08)):
                f.poly([(ua, ya, a0), (ub, yb, a0), (ub, yb, a1), (ua, ya, a1)], 'paint', TRIM)
            if lod == 0:
                n = max(1, round(math.hypot(ub - ua, yb - ya) / .65))
                for k in range(n + (ub > c + 1.2)):
                    x, y = ua + (ub - ua) * k / n, ya + (yb - ya) * k / n
                    f.tube((x, y - .012, z0 + .1), (x, y - .012, z1 - .1), .04, n=4, slot='paint', color=TRIM, caps=False)
        f.poly([(u, y, z1 + .08) for u, y in pts], 'paint', TRIM)
        f.poly([(u, y, z0 - .1) for u, y in pts][::-1], 'paint', TRIM)
        if lod == 0:
            for x in (-3.4, .4, 4.5, -7.6):
                lamp(f, x - X, 3.0)
    facade(m, (X, -8.7), (6.3, -8.7), op, lod, extra=ex_c, corner=False, band=(.02, 16.18, 7.05))
    # returns of the recess
    facade(m, (-9.9, -10.69), (-9.9, -8.7), [], lod, corner=False)
    facade(m, (6.3, -8.7), (6.3, -15.27), [win(2.0, *R2), win(2.0, *R3), win(4.2, *R2), win(4.2, *R3)], lod, corner=False)

    # east side: u = y + 15.27
    u = lambda y: y + 15.27
    op = []
    for y0, y1 in ((-13.8, -10.8), (.7, 2.8), (10.9, 13.4)):
        op.append((u(y0), u(y1), 7.42, 9.65, 'french'))
    for y0, y1 in ((-14.0, -11.1), (-2.8, -.9), (1.6, 3.5), (10.6, 13.3)):
        op.append((u(y0), u(y1), 4.22, 6.45, 'french'))
    op += [win(u(y), 8.1, 9.45, .95) for y in (-9.5, -5.2, -4.0, -1.7, -.5, 4.6, 5.8, 9.7)]
    op += [win(u(y), 4.9, 6.25, .95) for y in (-9.5, -5.9, -4.7, 5.55, 6.75, 9.6)]
    op += [win(u(y), 2.5, 3.4, .8) for y in (-13.5, -10.6, -8.6, -6.4, -4.2, -1.4, .3, 2.5, 6.7, 8.9, 11.2, 13.0)]

    def ex_east(f, L):
        for y0, y1 in ((-14.7, -8.5), (-2.3, 3.8), (8.9, 14.6)):
            balcony(f, u(y0), u(y1), 7.4, lod)
        for y0, y1 in ((-14.7, -8.6), (-3.7, 0.), (1.1, 5.0), (8.9, 14.8)):
            balcony(f, u(y0), u(y1), 4.2, lod)
        if lod == 0:
            for y in (-10.2, -3.0, 4.0, 10.0):
                lamp(f, u(y), 6.0); lamp(f, u(y) + .25, 9.2)
    facade(m, (21.76, -15.27), (21.76, 14.88), op, lod, extra=ex_east, band=(u(-8.2), u(8.4), 7.0))
    garages(m, lod)

    # north side (not seen in any photograph)
    def nwin(L, n, rows=(R1, R2, R3), m0=1.6, skip=()):
        return [win(x, *r) for i, x in enumerate(np.linspace(m0, L - m0, n)) for k, r in enumerate(rows) if (i, k) not in skip]
    op = nwin(15.14, 5, m0=2.1, skip=((2, 0),)) + [(7.57 - .5, 7.57 + .5, 1.15, 3.35, 'door')]
    facade(m, (21.77, 14.88), (6.63, 14.88), op, lod, extra=lambda f, L: vent(f, L - 8.27, 11.4))
    facade(m, (6.63, 14.88), (6.63, 9.29), [win(2.8, *r) for r in (R1, R2, R3)], lod, corner=False)
    op = nwin(16.52, 6)
    facade(m, (6.63, 9.29), (-9.89, 9.29), op, lod, corner=False)
    facade(m, (-9.89, 9.29), (-9.88, 12.67), [], lod, corner=False)
    op = nwin(14.75, 5, m0=2.1, skip=((2, 0),)) + [(7.37 - .5, 7.37 + .5, 1.15, 3.35, 'door')]
    facade(m, (-9.88, 12.67), (-24.63, 12.68), op, lod, extra=lambda f, L: vent(f, 7.63, 11.6))

    # west side: u = 12.68 - y
    w = lambda y: 12.68 - y
    op = []
    for y in (10.4, -8.4):
        op += [(w(y) - .9, w(y) + .9, 4.22, 6.45, 'french'), (w(y) - .9, w(y) + .9, 7.42, 9.65, 'french')]
    op += [win(w(y), *r) for y in (6.6, 4.0, -.9, -3.6, -5.6) for r in (R2, R3)]
    op += [win(w(y), *R1) for y in (10.4, 8.0, 5.4, -3.2, -5.8, -8.4)]
    op += [(w(1.6) - .55, w(1.6) + .55, 1.15, 3.3, 'door')]

    def ex_west(f, L):
        for y in (10.4, -8.4):
            balcony(f, w(y) - 1.9, w(y) + 1.9, 4.2, lod)
            balcony(f, w(y) - 1.9, w(y) + 1.9, 7.4, lod)
        c = w(1.6); g = gr(-24.63, 1.6)
        # hood over the door and two steps
        for s in (-1, 1):
            pts = [(c + s * 1.2, -1.2, 3.55), (c, -1.2, 4.1), (c, -.01, 4.1), (c + s * 1.2, -.01, 3.55)]
            f.poly(pts if s < 0 else pts[::-1], 'roof_asphalt', ROOF)
            f.poly([(p[0], p[1], p[2] - .08) for p in (pts[::-1] if s < 0 else pts)], 'paint', TRIM)
            a, b = (c + s * 1.2, -1.2, 3.55), (c, -1.2, 4.1)
            q = [(a[0], a[1], a[2] - .14), (b[0], b[1], b[2] - .14), (b[0], b[1], b[2] + .012), (a[0], a[1], a[2] + .012)]
            f.poly(q if s < 0 else q[::-1], 'paint', TRIM)
            e = [(c + s * 1.2, -1.2, 3.41), (c + s * 1.2, -.01, 3.41), (c + s * 1.2, -.01, 3.562), (c + s * 1.2, -1.2, 3.562)]
            f.poly(e if s > 0 else e[::-1], 'paint', TRIM)
        for x in (c - 1.05, c + 1.05):
            f.box(x - .06, x + .06, -1.14, -1.02, g, 3.55, 'paint', TRIM, skip='d')
        f.box(c - 1.3, c + 1.3, -1.35, -.01, g - .2, 1.13, 'concrete', CONC, skip='bd')
        f.box(c - 1.3, c + 1.3, -1.7, -1.35, g - .2, (g + 1.13) / 2, 'concrete', CONC, skip='bd')
        if lod == 0:
            lamp(f, c - .95, 2.9)
    facade(m, (-24.63, 12.68), (-24.63, -10.69), op, lod, extra=ex_west)


def garages(m, lod):
    """The lean-to along the east side: six brown doors and a white one."""
    y0, y1, xf = -14.4, 13.2, 23.6
    u = lambda y: y - y0
    op = []
    for y in (-11.9, -7.7, -3.5, 3.3, 7.3, 11.0):
        g = gr(21.76, y)
        op.append((u(y) - 1.35, u(y) + 1.35, g + .02, g + 2.2, 'garage'))
    g = gr(21.76, 0)
    op.append((u(0) - .48, u(0) + .48, g + .05, g + 2.15, 'door'))
    facade(m, (xf, y0), (xf, y1), op, lod, top=lambda s: 1.1, base=lambda s: gr(21.76, y0 + s))
    for a, b in (((21.76, y0), (xf, y0)), ((xf, y1), (21.76, y1))):
        t = lambda s, a=a, b=b: 1.1 + (abs((a[0] + (b[0] - a[0]) * s / (xf - 21.76)) - xf)) * .55
        facade(m, a, b, [], lod, top=t, base=lambda s, a=a: gr(21.76, a[1]), corner=False)
    hi, lo, xo = 2.25, .99, 23.95
    m.poly([(xo, y0 - .3, lo + .16), (xo, y1 + .3, lo + .16), (21.76, y1 + .3, hi + .16), (21.76, y0 - .3, hi + .16)], 'roof_asphalt', ROOF)
    m.poly([(21.76, y0 - .3, hi), (21.76, y1 + .3, hi), (xo, y1 + .3, lo), (xo, y0 - .3, lo)], 'paint', TRIM)
    m.poly([(xo, y0 - .3, lo), (xo, y1 + .3, lo), (xo, y1 + .3, lo + .16), (xo, y0 - .3, lo + .16)], 'paint', TRIM)
    m.poly([(21.76, y0 - .3, hi), (xo, y0 - .3, lo), (xo, y0 - .3, lo + .16), (21.76, y0 - .3, hi + .16)], 'paint', TRIM)
    m.poly([(xo, y1 + .3, lo), (21.76, y1 + .3, hi), (21.76, y1 + .3, hi + .16), (xo, y1 + .3, lo + .16)], 'paint', TRIM)


def porch(m, lod):
    """South porch: deck, posts, shed roof and the gabled portico over the steps."""
    x0, x1, yw, yf, zf = -9.9, 6.3, -8.7, -12.1, 1.12
    m.box(x0, x1, yf, yw - .01, .25, zf, 'wood', DECK, skip='bd')
    m.box(-4.2, 1.2, -13.0, yf, .25, zf, 'wood', DECK, skip='bd')
    for k in range(3):
        m.box(-3.0, 0., -13.0 - .3 * (k + 1), -13.0 - .3 * k, .25, zf - .16 * (k + 1), 'wood', DECK, skip='bd')
    zr = lambda y: 4.55 + (y - yw) * (4.55 - 3.75) / (yw - yf)
    for a, b in ((x0, -4.2), (1.2, x1)):
        m.poly([(a, yf - .25, zr(yf - .25)), (b, yf - .25, zr(yf - .25)), (b, yw, zr(yw)), (a, yw, zr(yw))], 'roof_asphalt', ROOF)
        m.poly([(a, yw, zr(yw) - .15), (b, yw, zr(yw) - .15), (b, yf - .25, zr(yf - .25) - .15), (a, yf - .25, zr(yf - .25) - .15)], 'paint', TRIM)
        m.poly([(a, yf - .25, zr(yf - .25) - .2), (b, yf - .25, zr(yf - .25) - .2), (b, yf - .25, zr(yf - .25) + .012), (a, yf - .25, zr(yf - .25) + .012)], 'paint', TRIM)
    for a, b in ((x0, -4.2), (1.2, x1)):
        for x, s in ((a, -1), (b, 1)):
            q = [(x, yf - .25, zr(yf - .25) - .2), (x, yw, zr(yw) - .2), (x, yw, zr(yw) + .012), (x, yf - .25, zr(yf - .25) + .012)]
            m.poly(q if s > 0 else q[::-1], 'paint', TRIM)
    # portico
    c, hw, ze, zp, yo = -1.5, 2.8, 3.95, 5.0, -13.3
    for s in (-1, 1):
        pts = [(c + s * hw, yo, ze), (c, yo, zp), (c, yw, zp), (c + s * hw, yw, ze)]
        m.poly(pts if s < 0 else pts[::-1], 'roof_asphalt', ROOF)
        m.poly([(p[0], p[1], p[2] - .12) for p in (pts[::-1] if s < 0 else pts)], 'paint', TRIM)
        q = [(c + s * hw, yo, ze - .2), (c, yo, zp - .2), (c, yo, zp + .012), (c + s * hw, yo, ze + .012)]
        m.poly(q if s < 0 else q[::-1], 'paint', TRIM)
        e = [(c + s * hw, yo, ze - .2), (c + s * hw, yw, ze - .2), (c + s * hw, yw, ze + .012), (c + s * hw, yo, ze + .012)]
        m.poly(e if s > 0 else e[::-1], 'paint', TRIM)
    m.poly([(c - hw + .5, yo + .12, ze - .05), (c + hw - .5, yo + .12, ze - .05), (c, yo + .12, zp - .24)], 'clapboard', SIDE)
    m.box(c - hw + .25, c + hw - .25, yo + .08, yo + .24, ze - .3, ze - .05, 'paint', TRIM)
    for x in (c - hw + .4, c - 1.2, c + 1.2, c + hw - .4):
        outer = abs(x - c) > 2
        if not outer:
            continue
        m.box(x - .09, x + .09, yo + .07, yo + .25, .3, ze - .3, 'paint', TRIM, skip='d')
    for x in (-9.6, -6.9, -4.4, 1.4, 3.8, 6.0):
        m.box(x - .08, x + .08, yf + .02, yf + .18, zf, zr(yf + .1) - .16, 'paint', TRIM, skip='d')
    m.box(x0, -4.45, yf - .02, yf + .14, zr(yf) - .36, zr(yf) - .17, 'paint', TRIM)
    m.box(1.45, x1, yf - .02, yf + .14, zr(yf) - .36, zr(yf) - .17, 'paint', TRIM)
    if lod:
        return
    f = Mesh('r')
    for a, b in (((-9.5, yf + .1), (-4.4, yf + .1)), ((1.4, yf + .1), (6.0, yf + .1))):
        rail(f, a, b, zf, lod)
    for x in (-3.05, .05):
        pts = [(x, -13.0, zf + .9), (x, -13.9, zf + .9 - .48)]
        f.tube(*pts, .035, n=6, slot='metal', color='#2c2e30')
        for p in pts:
            f.tube((p[0], p[1], p[2] - 1.0), p, .03, n=6, slot='metal', color='#2c2e30')
    m.add(f)


def north_decks(m, lod):
    for x0, x1, y0, y1 in ((-18.6, -12.2, 12.69, 15.7), (7.6, 12.4, 14.9, 18.9)):
        z = 1.12; g = min(gr(x0, y0), gr(x1, y0))
        m.box(x0, x1, y0, y1, z - .25, z, 'wood', DECK)
        for x in (x0 + .12, x1 - .12):
            for y in (y0 + .4, y1 - .12):
                m.box(x - .1, x + .1, y - .1, y + .1, g - .3, z - .25, 'wood', '#7b604b', skip='du')
        if lod:
            continue
        f = Mesh('r')
        rail(f, (x0 + .08, y1 - .08), (x1 - .08, y1 - .08), z, lod)
        rail(f, (x0 + .08, y0 + .1), (x0 + .08, y1 - .2), z, lod)
        m.add(f)
        n = max(3, int(round((z - g) / .18)))
        for k in range(n):
            zz = z - (z - g) * (k + 1) / n
            m.box(x1 + .28 * k, x1 + .28 * (k + 1), y1 - 1.3, y1, zz - .2, zz, 'wood', DECK)


def build(b, lod, m, pieces):
    s = Mesh('b')
    roof(s, lod)
    walls(s, lod)
    porch(s, lod)
    north_decks(s, lod)
    panels(s, lod)
    proud(s)
    m.add(s, yaw=YAW)


def proud(m, d=.015):
    """Trim that lies in the plane of a wall is moved out a little, so the two do not flicker."""
    def plane_(i):
        P_ = np.array([m.v[k] for k in i], float); n = sum(np.cross(P_[k] - P_[0], P_[k + 1] - P_[0]) for k in range(1, len(P_) - 1)); l = np.linalg.norm(n)
        return P_, n / l if l > 1e-9 else None
    W = {}
    for i, s, c, sm in m.f:
        if s in ('block', 'clapboard', 'board_batten'):
            Q, n = plane_(i)
            if n is not None and abs(n[2]) < .01:
                W.setdefault(tuple(np.round(n[:2], 2)), []).append((n @ Q[0], Q.min(0), Q.max(0)))
    for j, (i, s, c, sm) in enumerate(m.f):
        if s != 'paint':
            continue
        Q, n = plane_(i)
        if n is None or abs(n[2]) > .01:
            continue
        for a, lo, hi in W.get(tuple(np.round(n[:2], 2)), ()):
            if abs(n @ Q[0] - a) < .004 and ((np.minimum(hi, Q.max(0)) - np.maximum(lo, Q.min(0))) > -.002).all():
                k0 = len(m.v); m.v.extend(tuple(p + n * d) for p in Q); m.f[j] = (tuple(range(k0, k0 + len(Q))), s, c, sm); break
