"""Reliance Auto sales office, edge 9 toward the forecourt. Standalone landmark.

MEASURED  Town ring and USGS 2015 EPT, front ridge at about 4.2 m across,
5.2 m above local ground. Rear roof falls toward the trees. Low south end.
FOUND  https://www.relianceautoamherst.com/ and /inventory show the brick,
two three-light windows, lettering, side doors, stepped landing and planter.
https://gis.amherstma.gov/images/cards/306.pdf corroborates the gambrel.
INFERRED  Dimensions of openings, canopy and corner recess, newer dark frames,
blind levels, transition to the rear wing and roof thickness.
MADE UP  Unseen openings, hardware, rear utility fittings and cladding layout.
Rear and south elevations LOOKS UNPROVEN. See toa-8993.md.
"""
from math import atan2, cos, dist, pi, sin

from mesh import Mesh
from letters import sign, width


def basis(a, b):
    angle = atan2(b[1]-a[1], b[0]-a[0])
    return angle, dist(a, b)


def local(ring, edge):
    ox, oy = ring[edge]
    yaw, _ = basis(ring[edge], ring[edge+1])
    c, s = cos(yaw), sin(yaw)
    return yaw, [((x-ox)*c+(y-oy)*s, (y-oy)*c-(x-ox)*s) for x, y in ring]


def panel(f, l, r, lo, hi, y, slot, color):
    f.poly([(l, y, lo), (r, y, lo), (r, y, hi), (l, y, hi)], slot, color)


def wall(f, length, top, cuts, slot, color, base):
    """Wall in edge coordinates. Positive y runs into the building."""
    def pier(l, r, low, high):
        if r-l < 1e-5:
            return
        if low < base:
            panel(f, l, r, low, min(base, high), 0, 'concrete', PLINTH)
        if high > max(low, base):
            panel(f, l, r, max(low, base), high, 0, slot, color)

    crown = min(h for _, h in top)
    x = 0
    for l, r, low, high, depth in cuts:
        assert x <= l < r <= length and -1.2 < low < high <= crown
        pier(x, l, -1.2, crown)
        pier(l, r, -1.2, low)
        pier(l, r, high, crown)
        p = [(l, low), (r, low), (r, high), (l, high)]
        for (u, z), (v, h) in zip(p, p[1:]+p[:1]):
            f.poly([(u, 0, z), (v, 0, h), (v, depth, h), (u, depth, z)], slot, color)
        x = r
    pier(x, length, -1.2, crown)
    for (l, a), (r, b) in zip(top, top[1:]):
        cap = [(l, 0, crown), (r, 0, crown)]
        if b > crown:
            cap.append((r, 0, b))
        if a > crown:
            cap.append((l, 0, a))
        if len(cap) > 2:
            f.poly(cap, slot, color)


def surround(f, cut, col, w=.065, proud=.085):
    l, r, low, high, y = cut
    for x in (l, r-w):
        f.box(x, x+w, y-proud, y, low, high, 'paint', col, 'b')
    for z in (low, high-w):
        f.box(l+w, r-w, y-proud, y, z, z+w, 'paint', col, 'blr')


def post(f, x, y, lo, hi, rad, col):
    f.tube((x, y, lo), (x, y, hi), rad, n=10, slot='metal', color=col)


def vent(f, x, z, w, h, lod):
    f.box(x-w/2, x+w/2, -.065, 0, z, z+h, 'metal', DARK, 'b')
    if not lod:
        for i in range(7):
            a = z+i*h/7
            f.box(x-w*.47, x+w*.47, -.112, -.065, a+.012, a+h*.112, 'paint', ZINC, 'b')


def pipe(f, x, top, bottom, color):
    post(f, x, -.076, bottom, top, .054, color)
    for z in (bottom+.24, top-.28):
        f.box(x-.07, x+.07, -.142, 0, z, z+.045, 'paint', ZINC, 'b')


IDS = ['toa-8993']
NAME = 'codex_reliance_office'
BRICK, REAR = '#a06152', '#bfb199'
SAND, STONE, PLINTH = '#bda28d', '#998971', '#837969'
DARK, ZINC, GLASS = '#232629', '#848887', '#33414a'
WHITE, ROOF = '#f0eee7', '#565250'
DETAIL = True


def windows(f, cut, shade, lod):
    l, r, z, h, d = cut
    panel(f, l, r, z, h, d, 'glass', GLASS)
    surround(f, cut, DARK, .063, .086)
    for k in (1, 2):
        x = l+(r-l)*k/3
        f.box(x-.033, x+.033, d-.092, d, z+.063, h-.063, 'paint', DARK, 'bud')
    f.box(l-.045, r+.045, -.068, .005, z-.118, z-.008, 'brick', '#8a4836', 'b')
    if lod:
        return
    for j in range(3):
        a, b = l+j*(r-l)/3+.04, l+(j+1)*(r-l)/3-.04
        panel(f, a, b, h-shade, h-.06, d-.012, 'paint', '#788483')
        if DETAIL:
            for k in range(1, int((shade-.05)/.043)):
                u = h-shade+.043*k
                panel(f, a, b, u, u+.009, d-.019, 'paint', '#626c6e')
            f.box(a, b, d-.035, d-.012, h-shade-.022, h-shade, 'paint', '#939995', 'b')
    if DETAIL:
        for j in range(1, 26):
            x = l-.045+(r-l+.09)*j/26
            panel(f, x-.005, x+.005, z-.115, z-.01, -.075, 'stucco', '#b7a48e')


def entrance(f, cut, lod):
    l, r, z, h, d = cut
    mid = (l+r)/2
    panel(f, l, r, z, h, d, 'glass', '#273438')
    surround(f, cut, '#e1d8c6', .092, .112)
    for a in (l+.092, mid):
        b = a+(mid-l)-.092
        f.box(a, b, d-.082, d, z+.092, z+.325, 'paint', '#c6c1b7', 'bldr')
        f.box(a, b, d-.08, d, h-.20, h-.092, 'paint', SAND, 'blru')
    f.box(mid-.072, mid+.072, d-.12, d-.085, z+.092, h-.092, 'paint', '#dcd6c9', 'bdu')
    f.box(mid-.072, mid+.072, d-.084, d, z+.325, h-.20, 'paint', '#dcd6c9', 'fdu')
    if lod or not DETAIL:
        return
    for s in (-1, 1):
        x = mid+s*.123
        post(f, x, d-.205, z+.83, z+1.22, .019, '#d1cabb')
        for ht in (.85, 1.20):
            f.tube((x, d-.205, z+ht), (x, d, z+ht), .015, n=8, slot='metal', color=ZINC)
        for ht in (.28, 1.03, 1.84):
            post(f, mid+s*((r-l)/2-.086), d-.115, z+ht, z+ht+.118, .016, ZINC)
    f.box(mid+.23, mid+.57, d-.112, d-.082, z+.16, z+.235, 'metal', DARK, 'b')
    f.box(l+.15, l+.46, d-.16, d-.082, h-.19, h-.12, 'metal', ZINC, 'b')
    f.box(l+.04, r-.04, -.03, d-.115, z, z+.025, 'metal', ZINC, 'bd')


def planter(f, lod):
    # Low retaining blocks and a continuous brick coping, no detached yard props.
    f.box(.02, 8.02, -.59, -.015, -.2, .355, 'block', STONE, 'bd')
    f.box(.02, 8.02, -.60, -.42, .355, .47, 'brick', BRICK, 'd')
    for x in (.02, 7.84):
        f.box(x, x+.18, -.42, 0, .355, .47, 'brick', BRICK, 'fd')
    f.box(.2, 7.84, -.42, -.012, .355, .397, 'stucco', '#503b2c', 'dflr')
    if lod or not DETAIL:
        return
    for k in range(1, 17):
        x = k*.47
        panel(f, x-.005, x+.005, .012, .35, -.597, 'concrete', '#706551')
    for j, x in enumerate((.66, 1.31, 2.22, 2.76, 3.49, 4.33, 5.44, 6.05, 6.73, 7.37)):
        for k in range(12):
            t = k*2.4 + .34*j
            px, py = x+.17*cos(t), -.22+.083*sin(t)
            a, b = px+.28*cos(t), py+.08*sin(t)
            h = .53+.19*sin(k*2+j)**2+.07*cos(j)**2
            v = [(px, py, .38), (a-.093*sin(t), b+.05*cos(t), h-.084),
                 (a+.078*cos(t), b+.03*sin(t), h), (a+.093*sin(t), b-.05*cos(t), h-.084)]
            f.poly(v, 'paint', ('#596034', '#405332', '#6c723e')[k % 3])
            f.poly([(u, y+.007, z-.009) for u, y, z in v[::-1]], 'paint', '#3d4929')


def gambrel(m, lod):
    # Two changes of slope on the entrance side. The skirt shelters the steps.
    sect = [(-.20, 2.62), (2.28, 4.58), (4.12, 5.26), (6.04, 4.64),
            (7.65, 3.42), (9.47, 2.71)]
    for (x, z), (u, h) in zip(sect, sect[1:]):
        p = [(x, -.30, z), (u, -.30, h), (u, 4.54, h), (x, 4.54, z)]
        m.poly(p, 'roof_asphalt', ROOF)
        m.poly([(a, b, c-.17) for a, b, c in p[::-1]], 'paint', SAND)
        for a, b in ((p[0], p[1]), (p[2], p[3])):
            m.poly([(*a[:2], a[2]-.17), (*b[:2], b[2]-.17), b, a], 'paint', SAND)
            if not lod:
                m.tube(a, b, .027, n=6, slot='metal', color=ZINC)
    for x, z in (sect[0], sect[-1]):
        m.box(x-.034, x+.034, -.312, 4.55, z-.186, z+.01, 'paint', SAND)
    if not lod:
        m.box(4.08, 4.16, -.32, 4.565, 5.232, 5.283, 'metal', ZINC, 'd')
        for x, z in ((-.24, 2.59), (9.51, 2.68)):
            m.box(x-.04, x+.04, -.32, 4.57, z-.081, z+.024, 'paint', '#9f896f')
    return sect


def rear(m, r, lod):
    # Fold at the narrow, low end of the angled wing.
    t = tuple(a+.39*(b-a) for a, b in zip(r[7], r[8]))
    high = [*r[1:6], t, r[8], (r[1][0], r[8][1])]
    low = [*r[5:8], t]

    def shed(x, y):
        return 3.22-.084*(y-4.2)+.008*(x-3)

    def lean(x, y):
        return 2.13+.072*(x+2.15)

    for ring, fn, roof, skip, slot, col in (
            (high, shed, '#78685f', (4, 6), 'clapboard', REAR),
            (low, lean, '#858383', (3,), 'metal_panel', '#888785')):
        m.poly([(*p, fn(*p)) for p in ring], 'roof_membrane', roof)
        for i, (a, b) in enumerate(zip(ring, ring[1:]+ring[:1])):
            if i in skip:
                continue
            yaw, L = basis(a, b)
            f = Mesh()
            h, k = fn(*a), fn(*b)
            door = [(1.03, 2.01, .053, 2.153, .16)] if fn is shed and i == 1 else []
            wall(f, L, [(0, h), (L, k)], door, slot, col, .18 if fn is shed else -.24)
            if door:
                l, u, z, top, d = door[0]
                panel(f, l, u, z, top, d, 'paint', '#666a66')
                surround(f, door[0], SAND)
                f.box(l-.05, u+.05, -.26, 0, -.17, z, 'concrete', PLINTH, 'bd')
                if not lod:
                    f.box(u-.27, u-.11, .045, d, .97, 1.01, 'metal', ZINC, 'b')
                vent(f, 4.75, 1.8, .75, .45, lod)
            if not lod and L > 3:
                pipe(f, .15, h, -.43, REAR)
            f.tube((0, -.03, h), (L, -.03, k), .056, n=6, slot='paint', color=ZINC)
            m.add(f, (*a, 0), yaw)
    a, b = r[5], t
    m.poly([(*a, lean(*a)), (*b, lean(*b)), (*b, shed(*b)), (*a, shed(*a))], 'clapboard', REAR)
    # The shed meets the back of the front volume under its eaves.
    y = r[8][1]
    m.poly([(0, y, 2.52), (7.5, y, 2.52), (7.5, y, shed(7.5, y)),
            (0, y, shed(0, y))], 'clapboard', REAR)


def build(b, lod, m, pieces):
    yaw, r = local(b['ring'], 9)
    f = Mesh()
    section = gambrel(f, lod)
    cuts = [(.98, 3.39, 1.20, 2.725, .166), (4.62, 7.03, 1.20, 2.725, .166)]
    profile = [(0, 2.774), *section[1:-1], (8.04, 3.26)]
    wall(f, 8.04, profile, cuts, 'brick', BRICK, .28)
    for cut, shade in zip(cuts, (.68, .22)):
        windows(f, cut, shade, lod)
    for word, z, w in [('Reliance', 3.595, 3.81), ('Auto', 2.91, 2.02)]:
        label = Mesh()
        cap = .60
        sign(label, word, 0, 0, 0, cap, depth=.079, color=WHITE)
        if lod:  # keep the flat letter faces at distance
            label.f = [face for face in label.f if len(face[0]) == 3]
        label.v = [(x+.15*(u-cap/2), y, u) for x, y, u in label.v]
        f.add(label, (4.02, 0, z), scale=(w/width(word, cap), 1, 1))
    planter(f, lod)
    side = Mesh()
    cut = (1.04, 3.30, .445, 2.55, .24)
    wall(side, 4.51, [(0, 3.26), (4.51, 3.26)], [cut], 'brick', BRICK, .28)
    entrance(side, cut, lod)
    side.box(0, 4.51, -1.08, 0, -1.2, .439, 'block', STONE, 'bd')
    for j, z in enumerate((.276, .125)):
        a = -1.08-.30*j
        side.box(.68, 3.73, a-.30, a, -.22, z, 'concrete', '#ad9f86', 'bd')
    for a in (.02, 3.76):
        side.box(a, a+.65, -1.10, 0, .439, .515, 'brick', BRICK, 'bd')
    if DETAIL and not lod:
        for a in (.45, 3.97):
            side.lathe([(.19, .515), (.19, .558), (.108, .57), (.11, .66), (.21, .74),
                        (.245, .86), (.245, .895), (.20, .895), (.19, .817), (0, .817)],
                       n=14, center=(a, -.79), slot='stone', color='#b7ab92')
        side.box(1.76, 2.65, -.69, -.39, 2.784, 2.93, 'paint', '#e1d8c6', 'u')
        side.box(1.82, 2.59, -.66, -.42, 2.766, 2.784, 'lit_glass', '#ede2c7', 'u')
        side.lathe([(0, 2.64), (.062, 2.673), (.084, 2.73), (.094, 2.82)],
                   n=12, center=(.39, -.91), slot='metal', color=DARK)
    f.add(side, (8.04, 0, 0), pi/2)
    f.poly([(0, 4, -1.2), (0, 0, -1.2), (0, 0, 2.78), (0, 4, 2.78)], 'clapboard', REAR)
    f.poly([(x, 4.51, z) for x, z in [(8.04, -1.2), (7.48, -1.2),
            (7.48, 2.57), (0, 2.57), *profile, (8.04, 2.57)]], 'clapboard', REAR)
    rear(f, r, lod)
    m.add(f, (*b['ring'][9], 0), yaw)
