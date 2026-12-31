"""Reliance Auto service workshop, blue east wall on edge 6.

MEASURED  Town ring and USGS 2015 EPT. Asymmetric metal roof about 5.02 m
at the ridge, east eave 4.1 m, separate lower north and southwest sheds.
FOUND  https://www.relianceautoamherst.com/inventory (IMG_2139, IMG_1348,
IMG_2216) shows blue ribs, pale trim, two adjacent vehicle doors, the start
of a third, a small board, lamps and dark stacks. Assessor plans and metal
roof description at https://gis.amherstma.gov/images/cards/306.pdf.
INFERRED  Bay widths, heights, window count, pipe locations and closed leaves.
MADE UP  Walk door below board, protections, meter, vents and rear windows.
All but the upper east elevation LOOKS UNPROVEN. See toa-9001.md.
"""
from math import atan2, cos, dist, sin

from mesh import Mesh
from letters import sign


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


IDS = ['toa-9001']
NAME = 'codex_reliance_service'
BLUE, SIDE = '#7bb4c9', '#709dbb'
TRIM, DOOR = '#d9dad4', '#e6e7df'
DARK, ZINC, PLINTH = '#2d353b', '#90928c', '#868178'
DETAIL = True


def lamp(f, x, z):
    f.tube((x, 0, z), (x, -.105, z), .092, n=10, slot='paint', color=TRIM)
    for s in (-1, 1):
        f.tube((x, -.085, z), (x+s*.09, -.135, z), .022, n=8, slot='metal', color=ZINC)
        p = (x+s*.17, -.23, z-.075)
        f.tube((x+s*.09, -.135, z), p, .042, .078, 10, 'paint', TRIM)
        f.tube(p, (p[0]+s*.01, -.242, z-.085), .067, n=10, slot='glass', color='#c8cabe')


def jambs(f, cut):
    l, r, z, h, _ = cut
    for x in [l-.079, r]:
        f.box(x, x+.079, -.086, 0, z-.045, h, 'paint', TRIM, 'bu')
    f.box(l-.079, r+.079, -.09, 0, h, h+.076, 'paint', TRIM, 'b')


def overhead(f, cut, lod, index):
    l, r, z, h, d = cut
    jambs(f, cut)
    mid = (l+r)/2
    color = [DOOR, '#e0dfd9', '#e6e7e3'][index]
    panel(f, l, r, z, h, d, 'metal_panel', color)
    # Short approach, running back to the drive at about 1 in 13.
    f.extrude([(-.57, -.28), (0, -.28), (0, z-.007), (-.57, z-.05)],
              l, r, 'concrete', '#a19f95')
    f.box(l, r, d-.04, d, z, z+.064, 'paint', DARK, 'b')
    gap = (h-z)/7
    for j in range(1, 7):
        u = z+j*gap
        panel(f, l, r, u-.011, u+.011, d-.016, 'paint', '#898e8b')
    if not lod:
        for a in [l, r-.039]:
            f.box(a, a+.039, d-.051, d, z+.064, h, 'paint', DARK, 'b')
        if DETAIL:
            for row in range(7):
                if row == 3:
                    continue
                for k in range(1, 4):
                    u = z+row*gap+gap*k/4
                    f.box(l+.04, r-.04, d-.019, d, u-.01, u+.01, 'paint', color, 'b')
            for a in [l+.075, r-.155]:
                f.box(a, a+.08, d-.09, d, z+.13, z+.36, 'metal', ZINC, 'b')
            f.box(mid-.155, mid+.155, d-.102, d-.081, z+.28, z+.308, 'metal', DARK)
            for a in [mid-.147, mid+.125]:
                f.box(a, a+.022, d-.081, d, z+.28, z+.308, 'metal', DARK, 'fb')
    for x in [mid-.84, mid, mid+.84]:
        lo = z+3.5*gap
        f.box(x-.336, x+.336, d-.065, d, lo-.155, lo+.155, 'paint', DARK, 'b')
        panel(f, x-.292, x+.292, lo-.114, lo+.114, d-.074, 'glass', '#35434d')


def personnel(f, cut, lod, public):
    l, r, z, h, d = cut
    jambs(f, cut)
    panel(f, l, r, z, h, d, 'paint', '#526574' if public else '#868b8d')
    surround(f, cut, '#aeafb0')
    f.box(l, r, -.27, 0, -.28, z-.006, 'concrete', '#a7a39c', 'bd')
    if public:
        f.box(l+.2, r-.2, d-.046, d, z+.92, h-.22, 'paint', DARK, 'b')
        panel(f, l+.24, r-.24, z+.96, h-.26, d-.055, 'glass', '#32464e')
    if lod or not DETAIL:
        return
    f.box(l+.075, r-.075, d-.023, d, z+.075, z+.25, 'metal', ZINC, 'b')
    f.box(l+.092, l+.168, d-.072, d, z+.88, z+1.15, 'metal', ZINC, 'b')
    f.tube((l+.13, d-.071, z+1), (l+.13, d-.14, z+1), .024, n=8, slot='metal', color=ZINC)
    f.tube((l+.13, d-.14, z+1), (l+.265, d-.14, z+1), .018, n=8, slot='metal', color=DARK)
    f.box(r-.39, r-.1, d-.11, d, h-.157, h-.079, 'metal', ZINC, 'b')
    for u in [.32, 1.08, 1.82]:
        post(f, r-.06, d-.096, z+u, z+u+.119, .018, ZINC)


def ribs(f, length, cuts, top):
    for i in range(1, int(length/.305)):
        x = i*.305
        start = .42
        for l, r, _, h, _ in cuts:
            if l-.11 < x < r+.11:
                start = h+.085
        end = top(x)-.18
        if end > start:
            f.box(x-.017, x+.017, -.029, 0, start, end, 'metal_panel', BLUE, 'b')


def workshop(f, lod):
    # An open door in edge 6. Local x runs along the frontage, y into the shop.
    # The ground is the streamed pavement. Keep a single surface under the car.
    navy, red, yellow = '#1e3a4b', '#be402f', '#f6b526'
    cement, white = '#839197', '#e9ebdc'
    f.box(.29, .46, 0, 10.8, -1.1, 3.89, 'block', cement, 'lfbdu')
    f.box(8.82, 8.96, 0, 10.8, -1.1, 3.89, 'block', cement, 'rfbdu')
    f.box(.3, 8.94, 10.62, 10.76, -1.1, 3.89, 'block', white, 'lrbdu')
    f.box(.3, 8.94, 0, 10.8, 3.84, 3.95, 'metal', ZINC, 'lrfbu')
    for lo, hi, color in [(-1.05, 1.29, navy), (1.29, 1.39, yellow)]:
        f.box(.46, 8.82, 10.58, 10.62, lo, hi, 'paint', color, 'lrbdu')
        for x in (.46, 8.78):
            f.box(x, x+.04, .04, 10.62, lo, hi, 'paint', color, 'fbdu')
    # Raised sectional door and a visible entry header.
    f.box(2.81, 6.88, -.15, 0, 3.52, 4.06, 'paint', navy, 'b')
    sign(f, "SERVICE", 4.85, -.16, 3.625, .31, color=white, depth=.014, lod=lod)
    for x in (2.844, 6.765):
        f.box(x, x+.09, -.105, .23, -.65, 1.26, 'paint', yellow, 'du')
        f.box(x, x+.09, .12, 3.55, 3.53, 3.75, 'metal', DARK)
    if lod:
        return
    f.box(2.96, 6.74, .1, 3.46, 3.59, 3.68, 'metal', DOOR)
    for i in range(7):
        y = .13+i*.54
        f.box(2.96, 6.74, y, y+.033, 3.56, 3.59, 'metal', ZINC)
    for y in (3.85, 6.52, 9.16):
        f.box(.47, 8.82, y-.09, y+.09, 3.58, 3.83, 'metal', navy)
        for x in (1.19, 4.01, 6.4):
            f.box(x-.04, x+1.62, y-.18, y+.18, 3.49, 3.6, 'metal', DARK)
            f.box(x, x+1.58, y-.145, y+.145, 3.46, 3.5, 'lit_glass', '#fff9da')
    # Two-post lift in its parked position. The arms are tucked against the posts.
    for x, side in ((2.76, -1), (6.94, 1)):
        f.box(x-.134, x+.134, 4.26, 4.67, -.72, 3.48, 'paint', '#196590')
        f.box(x-.066, x+.066, 4.19, 4.26, .06, 3.4, 'metal', DARK)
        f.box(x-.21, x+.21, 4.21, 4.75, -.47, .36, 'paint', yellow)
        f.box(x-.18, x+.18, 4.12, 4.34, 1.11, 1.51, 'metal', '#404548')
        for j, color in enumerate(('#46d691', red)):
            f.box(x-.046, x+.046, 4.095, 4.13, 1.35-j*.13, 1.43-j*.13, 'paint', color)
        for y in (3.29, 4.73):
            f.box(x-.12, x+.12, y, y+.94, .14, .29, 'paint', yellow)
            post(f, x, y+.46, .28, .34, .112, DARK)
    # Pegboard, spanners, roll cabinets, worktop and fluid shelves.
    f.box(.68, 4.18, 10.44, 10.58, 1.41, 2.62, 'metal', navy)
    for i in range(11):
        x = 1.04+i*.265
        length = .26+.043*(i%6)
        post(f, x, 10.396, 2.39-length, 2.39, .022, '#bcc3bb')
        f.tube((x,10.36,2.39), (x,10.425,2.39), .054, n=8, slot='metal', color=TRIM)
    for i in range(3):
        x = .8+i*1.12
        f.box(x, x+1.04, 9.71, 10.57, -.34, 1.06, 'paint', red)
        for j in range(5):
            z = .31+j*.144
            f.box(x+.042, x+.998, 9.66, 9.71, z-.12, z, 'paint', '#982721')
            f.box(x+.09, x+.95, 9.615, 9.66, z-.043, z, 'metal', ZINC)
    f.box(.62, 4.22, 9.59, 10.59, 1.06, 1.14, 'metal', DARK)
    for z in (.48, 1.15, 1.82):
        f.box(6.52, 8.51, 9.96, 10.57, z, z+.064, 'metal', navy)
        for i in range(6):
            x = 6.7+i*.313
            top = z+.38+(i%2)*.086
            f.box(x-.115, x+.115, 10.05, 10.362, z+.064, top, 'paint', (red, TRIM, yellow)[i%3])
            post(f, x+.03, 10.2, top, top+.061, .066, DARK)
    f.box(4.54, 6.28, 10.49, 10.57, 1.68, 3.15, 'paint', navy)
    sign(f, "02", 5.41, 10.46, 1.94, .9, color=white, depth=.02)
    # Spare tires and a wall rack.
    for x in (1.11, 7.96):
        for i in range(4):
            z = .04+i*.245
            post(f, x, 8.89, z, z+.226, .36, '#25282a')
            post(f, x, 8.89, z+.227, z+.239, .31, '#16191a')
        for j in range(4):
            f.box(x-.22, x+.22, 10.3, 10.43, 2.94+j*.105, 3.012+j*.105, 'metal', ZINC)


def east(f, lod, length, height):
    bays = [(.38, 2.68, .328, 3.54, .18), (2.93, 6.77, -1.1, 3.54, .18),
            (9.18, 11.94, .35, 3.54, .18)]
    door = (7.235, 8.345, .356, 2.456, .17)
    cuts = [*bays[:2], door, bays[2]]
    wall(f, length, [(0, height), (length, height)], cuts, 'metal_panel', BLUE, .40)
    for i, cut in enumerate(bays):
        if i == 1:
            jambs(f, cut)
            workshop(f, lod)
            continue
        overhead(f, cut, lod, i)
        if not lod:
            lamp(f, (cut[0]+cut[1])/2, 3.765)
    personnel(f, door, lod, True)
    if not lod:
        ribs(f, length, cuts, lambda x: height)
        if DETAIL:
            for x in (6.98, 8.805):
                post(f, x, -.348, -.15, 1.09, .081, '#c79b3b')
                post(f, x, -.348, .05, .366, .125, PLINTH)
                for z in (.814, .969):
                    post(f, x, -.348, z, z+.052, .087, '#323436')
    f.box(6.89, 8.69, -.104, -.025, 2.727, 3.526, 'paint', '#e3d5b6')
    for word, h in [('RELIANCE', 3.16), ('AUTO', 2.866)]:
        letters = Mesh()
        sign(letters, word, 7.79, -.104, h, .218, color='#833a31', depth=.013)
        if lod:
            letters.f = [face for face in letters.f if len(face[0]) == 3]
        f.add(letters)


def roof(m, lod):
    def height(x):
        return 5.026-.084*abs(x-6.38)

    # Main roof continues without a step at the change of panel colour.
    for a, b, col in [(1.47, 6.38, '#a19f95'), (6.38, 11.27, '#b6b5ac'),
                      (11.27, 17.37, '#dadbd5')]:
        h, k = height(a), height(b)
        p = [(a, -.116, h), (b, -.116, k), (b, 12.63, k), (a, 12.63, h)]
        m.poly(p, 'roof_seam', col)
        m.poly([(x, y, z-.097) for x, y, z in p[::-1]], 'paint', ZINC)
        for s, t in [(p[0], p[1]), (p[2], p[3])]:
            m.poly([(*s[:2], s[2]-.097), (*t[:2], t[2]-.097), t, s], 'paint', TRIM)
        if not lod:
            for j in range(1, 14):
                y = -.116+12.746*j/14
                x0, x1 = a+.03 if a == 6.38 else a, b-.03 if b == 6.38 else b
                m.tube((x0, y, height(x0)+.015), (x1, y, height(x1)+.015), .022, n=5,
                       slot='metal', color=col, caps=False)
    for x in (1.47, 17.37):
        h = height(x)
        m.box(x-.044, x+.044, -.133, 12.65, h-.156, h+.026, 'paint', TRIM)
    m.box(6.251, 6.509, -.145, 12.66, 5.011, 5.074, 'metal', ZINC, 'd')
    for x, y, top in ((12.14, 1.12, 4.95), (12.88, 2.38, 5.17), (11.39, 3.12, 5.35)):
        z = height(x)
        post(m, x, y, z-.063, z+.066, .155, ZINC)
        post(m, x, y, z+.063, top, .064, DARK)
        if not lod:
            post(m, x, y, top-.041, top+.02, .076, ZINC)
    for a, b, y, t, h, k in [(1.49, 9.89, 12.41, 16.99, 3.435, 3.052),
                              (-.077, 1.625, -.07, 3.24, 2.68, 2.82)]:
        p = [(a, y, h), (b, y, h), (b, t, k), (a, t, k)]
        m.poly(p, 'roof_seam', '#c1c4c1')
        m.poly([(x, v, z-.094) for x, v, z in p[::-1]], 'paint', ZINC)
        for s, u in zip(p, p[1:]+p[:1]):
            m.poly([(*s[:2], s[2]-.094), (*u[:2], u[2]-.094), u, s], 'paint', TRIM)
    return height


def build(b, lod, m, pieces):
    yaw, ring = local(b['ring'], 5)
    f = Mesh()
    high = roof(f, lod)
    for i, (a, b1) in enumerate(zip(ring, ring[1:]+ring[:1])):
        k, L = basis(a, b1)
        g = Mesh()
        if i == 6:
            east(g, lod, L, high(a[0]))
        else:
            cuts = []
            if i == 5:
                profile = [(0, 2.687), (1.60, 2.687), (1.60, high(1.60)),
                           (6.38, 5.026), (L, high(L))]
                cuts = [(3.46, 4.50, -.008, 2.092, .163)]
                personnel(g, cuts[0], lod, False)
                vent(g, 7.92, 2.64, 1.08, .61, lod)
                if not lod:
                    pipe(g, L-.27, 4.05, -.20, ZINC)
                    vent(g, 11.32, 2.68, .62, .48, lod)
                    g.box(5.15, 5.73, -.165, 0, 1.01, 1.76, 'metal', ZINC, 'b')
                    for x in (5.29, 5.58):
                        post(g, x, -.09, -.30, 1.01, .028, ZINC)
                        g.tube((x, -.165, 1.48), (x, -.255, 1.48), .099,
                               n=12, slot='glass', color='#51616b')
            elif i == 2:
                profile = [(0, 3.073), (4.38, 3.435), (4.38, high(1.60)), (L, high(1.60))]
                for x in (2.0, 7.09, 10.94):
                    cut = (x-.79, x+.79, 1.56, 2.53, .136)
                    cuts.append(cut)
                    panel(g, cut[0], cut[1], 1.56, 2.53, .136, 'glass', '#415463')
                    surround(g, cut, TRIM)
                    g.box(x-.035, x+.035, .031, .136, 1.625, 2.465, 'paint', TRIM, 'bdu')
                if not lod:
                    pipe(g, .23, 3.04, -.18, TRIM)
            elif i == 7:
                profile = [(0, high(a[0])), (L, high(b1[0]))]
                vent(g, 1.73, 2.37, .74, .68, lod)
                cuts = [(4.39, 5.45, .404, 2.504, .164)]
                personnel(g, cuts[0], lod, False)
            else:
                h, t = {0: (3.435, 3.073), 1: (3.073, 3.073),
                        3: (2.82, 2.82), 4: (2.82, 2.687)}[i]
                profile = [(0, h), (L, t)]
            wall(g, L, profile, cuts, 'metal_panel', SIDE if i in (2, 4, 5) else BLUE, .31)
        for u in (0, L-.069):
            h = high(a[0]) if i == 6 else profile[0 if u == 0 else -1][1]
            g.box(u, u+.069, -.056, 0, -.15, h-.068, 'paint', TRIM, 'bd')
        f.add(g, (*a, 0), k)
    # Gable end above north lean-to and side of the tall hall above the small store.
    p = [(1.60, 3.32), (9.79, 3.32), (9.79, high(9.79)), (6.38, 5.026), (1.60, high(1.60))]
    f.poly([(x, ring[0][1], z) for x, z in p[::-1]], 'metal_panel', BLUE)
    f.poly([(1.60, 3.14, 2.69), (1.60, 0, 2.56), (1.60, 0, high(1.6)),
            (1.60, 3.14, high(1.6))], 'metal_panel', SIDE)
    m.add(f, (*b['ring'][5], 0), yaw)
