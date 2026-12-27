"""East side of North Pleasant Street, Amherst: Antonio's (toa-9591), the Oyster Bar block (toa-9647),
Stackers Pub (toa-9659) and the Bistro 63 / Moge Tee block (toa-9689). All street fronts face west.

KNOWN (records): footprint rings, heights (6.1, 8.8, 8.2, 9.4 m), years, names and positions (OSM); Moge Tee porch,
rear deck and rear stair outlines of toa-9689.
FROM GAME DATA (not surveyed): colours, bay counts (Oyster Bar 5 hooded, brown front 4, Stackers 4, Bistro 4,
Moge 3), storeys.
INFERRED from the ring: the south-to-north order in toa-9647 is brown 9.1 m, then cream 4.9 m, then the Oyster Bar
(the job note had cream first; the ring jogs and the game anchors agree with this order). The canted projection in
the ring south of the Oyster Bar front is modelled as a two-storey bay with the entrance.
Except for the surveyed Antonio’s roof and photographed frontage (see out/research/toa-9591.md),
INVENTED: cornices, hoods, shopfront joinery, awnings, window contents, weathering, all rears, roof plant,
the split of rear heights. Door thresholds and back steps follow engine/seat.py (ground heights typed in as numbers).
"""
import math
from mesh import Mesh
from letters import sign, signband, blade

NAME = 'north_pleasant_east'
# Fabric datum 0.565 m, paved approach 1.216 m at the lip. Keep the sill clear.
SEAT = {'toa-9591': .68}
IDS = ['toa-9591', 'toa-9647', 'toa-9659', 'toa-9689']

GLASS, STONE, DARK, METAL, GALV = '#2b3944', '#b9ae9a', '#2a2a2c', '#565b5f', '#8f969a'
Z0 = -2.0                                   # walls carried below grade (ground falls 1.7 m behind Antonio's)
RD = .22                                    # window reveal depth


def shade(c, k):
    return '#' + ''.join(f'{max(0, min(255, int(int(c[i:i+2], 16) * k))):02x}' for i in (1, 3, 5))


# ------------------------------------------------------------------ wall-frame helpers (x along wall, -y outward)
class Wall:
    def __init__(s, p0, p1):
        s.p0 = p0
        s.L = math.dist(p0, p1)
        s.yaw = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
        s.t = Mesh()

    def done(s, m):
        m.add(s.t, (s.p0[0], s.p0[1], 0), s.yaw)


def quad(t, u0, u1, z0, z1, y, slot, col):
    if u1 - u0 > 1e-3 and z1 - z0 > 1e-3:
        t.poly([(u0, y, z0), (u1, y, z0), (u1, y, z1), (u0, y, z1)], slot, col)


def pierced(t, u0, u1, z0, z1, holes, slot, col):
    """Wall plane y=0 with rectangular holes [(a,b,zb,zt)]."""
    xs = sorted({u0, u1, *[h[0] for h in holes], *[h[1] for h in holes]})
    for a, b in zip(xs, xs[1:]):
        z = z0
        for h in sorted([h for h in holes if h[0] <= a + 1e-6 and h[1] >= b - 1e-6], key=lambda h: h[2]):
            quad(t, a, b, z, h[2], 0, slot, col)
            z = h[3]
        quad(t, a, b, z, z1, 0, slot, col)


def reveal(t, a, b, zb, zt, d, slot, col, floor=True):
    t.poly([(a, 0, zb), (a, d, zb), (a, d, zt), (a, 0, zt)], slot, col)
    t.poly([(b, d, zb), (b, 0, zb), (b, 0, zt), (b, d, zt)], slot, col)
    t.poly([(a, 0, zt), (a, d, zt), (b, d, zt), (b, 0, zt)], slot, col)
    if floor:
        t.poly([(a, 0, zb), (b, 0, zb), (b, d, zb), (a, d, zb)], slot, col)


def prism(t, pts, o0, o1, slot, col):
    """Polygon in (u,z), counter-clockwise, standing from o0 to o1 proud of the wall."""
    t.poly([(u, -o1, z) for u, z in pts], slot, col)
    for a, b in zip(pts, pts[1:] + pts[:1]):
        t.poly([(a[0], -o0, a[1]), (b[0], -o0, b[1]), (b[0], -o1, b[1]), (a[0], -o1, a[1])], slot, col)


def box(t, u0, u1, o0, o1, z0, z1, slot, col, skip='b'):
    """o = distance proud of the wall (negative = recessed)."""
    t.box(u0, u1, -o1, -o0, z0, z1, slot, col, skip + ('d' if abs(z0) < .001 else ''))


def streak(t, a, b, ztop, drop, col, o=.006):
    """Run-off stain: a tapering darker patch just proud of the wall."""
    k = a + (b - a) * .62
    t.poly([(k - (b - a) * .09, -o, ztop - drop), (k + (b - a) * .07, -o, ztop - drop), (b, -o, ztop), (a, -o, ztop)], 'brick', col)


def sash(t, a, b, zb, zt, wallslot, wallcol, frame, sill=True, hood=None, hoodcol=STONE, split=True):
    """Glazing and joinery for an opening already cut in the wall."""
    d = RD
    reveal(t, a, b, zb, zt, d, wallslot, shade(wallcol, .85))
    quad(t, a, b, zb, zt, d, 'glass', GLASS)
    f = .07
    h = int(abs(a * 37 + zb * 11)) % 5                       # blinds drawn to different heights
    if h < 4:
        drop = (zt - zb) * (.16, .34, .5, .24)[h]
        quad(t, a + f, b - f, zt - drop, zt - f, d - .006, 'paint', ('#b9ac8e', '#8f938c', '#c4bba4', '#77634f')[h])
    if sill and zb > 2.5:
        streak(t, a - .06, a + .22 + .06 * (h % 3), zb - .12, .25 + .09 * h, shade(wallcol, .9))
        streak(t, b - .18, b + .06, zb - .12, .15 + .07 * ((h + 2) % 5), shade(wallcol, .92))
    for x0, x1 in ((a, a + f), (b - f, b)):
        box(t, x0, x1, -d, -d + .06, zb, zt, 'paint', frame)
    for z0, z1 in ((zb, zb + f), (zt - f, zt)):
        box(t, a + f, b - f, -d, -d + .06, z0, z1, 'paint', frame, 'blr')
    if split:
        mz = zb + (zt - zb) * .52
        box(t, a + f, b - f, -d, -d + .063, mz - .035, mz + .035, 'paint', frame, 'blr')
        for z0, z1 in ((zb + f, mz - .035), (mz + .035, zt - f)):
            box(t, (a + b) / 2 - .018, (a + b) / 2 + .018, -d, -d + .03, z0, z1, 'paint', frame, 'bdu')
    if sill:
        box(t, a - .1, b + .1, -.02, .11, zb - .12, zb - .004, 'stone', STONE, '')
    if hood == 'arch':                       # segmental hood with drop ears
        n = 6
        lo = [(a - .14 + (b - a + .28) * i / n, zt + .02 + .16 * math.sin(math.pi * i / n)) for i in range(n + 1)]
        for p, q in zip(lo, lo[1:]):
            prism(t, [p, q, (q[0], q[1] + .17), (p[0], p[1] + .17)], 0, .13, 'stone', hoodcol)
        for u in (a - .14, b + .02):
            box(t, u, u + .12, 0, .1, zt - .22, zt + .015, 'stone', hoodcol)
        k = (a + b) / 2
        prism(t, [(k - .09, zt + .14), (k + .09, zt + .14), (k + .13, zt + .44), (k - .13, zt + .44)], .13, .18, 'stone', shade(hoodcol, 1.07))
    elif hood == 'lintel':
        box(t, a - .12, b + .12, 0, .07, zt + .005, zt + .24, 'stone', hoodcol)
    elif hood == 'cap':
        box(t, a - .1, b + .1, 0, .05, zt + .005, zt + .2, 'stone', hoodcol)
        box(t, a - .16, b + .16, 0, .14, zt + .2, zt + .28, 'stone', shade(hoodcol, 1.06))


def punched(t, u0, u1, z0, z1, holes, slot, col, frame, lod, **k):
    """Wall with windows. holes [(a,b,zb,zt)]."""
    if lod:
        quad(t, u0, u1, z0, z1, 0, slot, col)
        for a, b, zb, zt in holes:
            quad(t, a, b, zb, zt, -.03, 'glass', GLASS)
        return
    pierced(t, u0, u1, z0, z1, holes, slot, col)
    for h in holes:
        sash(t, *h, slot, col, frame, **k)


def bays(L, n, w, margin=.35):
    p = (L - 2 * margin) / n
    return [(margin + p * (i + .5) - w / 2, margin + p * (i + .5) + w / 2) for i in range(n)]


def _shop(t, u0, u1, ztop, door_at, frame, lod, door_w=1.05, pane=1.25, bulk=None, door_col=None, kind='goods'):
    """Glazed front in the hole u0..u1, 0..ztop. door_at = left edge of the door (in wall units)."""
    bulk = bulk or shade(frame, 1.15)
    if lod and kind != 'pizza':
        quad(t, u0, u1, .6, ztop, -.03, 'glass', GLASS)
        quad(t, u0, u1, Z0, .6, -.02, 'paint', frame)
        return
    d = .2
    D0, D1 = door_at, door_at + (door_w or 0)
    reveal(t, u0, u1, 0, ztop, d, 'paint', frame, floor=False)
    quad(t, u0, u1, Z0, 0, 0, 'concrete', '#77736c')
    head = min(2.45, ztop - .35)                              # transom bar
    for a, b in (((u0, D0), (D1, u1)) if door_w else ((u0, u1),)):
        if b - a < .3:                                        # too narrow to glaze: a solid post
            quad(t, a, b, 0, head, d, 'wood', frame)
            continue
        if kind == 'pizza':
            slice_window(t, a, b, d, head, frame, lod)
            continue
        # stall riser with raised panels
        quad(t, a, b, 0, .55, d, 'wood', bulk)
        t.poly([(a, 0, 0), (b, 0, 0), (b, d, 0), (a, d, 0)], 'stone', '#6f6b64')
        n = max(1, round((b - a) / pane))
        w = (b - a) / n
        for i in range(n):
            box(t, a + i * w + .12, a + (i + 1) * w - .12, -d, -d + .05, .1, .44, 'wood', frame)
        box(t, a, b, -d, -d + .14, .55, .64, 'wood', frame, 'b')
        quad(t, a, b, .64, head, d, 'glass', GLASS)
        for i in range(n):
            dress(t, kind, a + i * w + .06, a + (i + 1) * w - .06, head, d, i + int(a * 3))
        for i in range(n + 1):
            x = min(max(a + i * w, a + .035), b - .035)
            box(t, x - .035, x + .035, -d, -d + .09, .64, head, 'wood', frame)
    # transom lights over everything
    quad(t, u0, u1, head + .1, ztop, d, 'glass', shade(GLASS, 1.25))
    box(t, u0, u1, -d, -d + .12, head, head + .1, 'wood', frame, 'blr')
    n = max(2, round((u1 - u0) / .55))
    for i in range(1, n):
        x = u0 + (u1 - u0) * i / n
        box(t, x - .02, x + .02, -d, -d + .05, head + .1, ztop, 'wood', frame, 'bdu')
    if not door_w:
        return
    # recessed door with stiles, rails, glass and handle
    e = .55
    dc = door_col or frame
    for x, s in ((D0, 1), (D1, -1)):                          # splayed returns of the recess
        xi = x + s * .1
        pts = [(x, d, 0), (xi, e, 0), (xi, e, head), (x, d, head)]
        t.poly(pts if s > 0 else pts[::-1], 'wood', frame)
    a, b = D0 + .1, D1 - .1
    t.poly([(D0, d, head), (a, e, head), (b, e, head), (D1, d, head)], 'wood', shade(frame, .8))
    t.poly([(D0, 0, .02), (D1, 0, .02), (D1, d, .02), (b, e, .02), (a, e, .02), (D0, d, .02)], 'stone', '#8b857a')
    box(t, D0, D1, 0, .3, -.45, .016, 'stone', '#8b857a')       # step
    quad(t, a, b, 2.2, head, e, 'glass', GLASS)
    quad(t, a + .11, b - .11, .95, 2.08, e + .04, 'glass', GLASS)
    for x0, x1 in ((a, a + .11), (b - .11, b)):
        box(t, x0, x1, -e - .05, -e + .0, .02, 2.2, 'wood', dc, 'b')
    for z0, z1 in ((.02, .95), (2.08, 2.2)):
        box(t, a + .11, b - .11, -e - .05, -e + 0, z0, z1, 'wood', dc, 'blr')
    box(t, b - .22, b - .17, -e, -e + .07, 1.0, 1.35, 'metal', '#b59a5a')


def dress(t, kind, a, b, head, d, i):
    """What stands in one pane, laid just in front of the glass. Different for every trade."""
    w, c = b - a, (a + b) / 2

    def q(x0, x1, z0, z1, col, o=.006, slot='paint'):
        quad(t, max(a, x0), min(b, x1), z0, z1, d - o, slot, col)
    # slanted sky reflection, different on each pane
    x = a + w * (.1 + .17 * (i % 4))
    t.poly([(x, d - .003, .66), (x + w * .16, d - .003, .66), (min(b, x + w * .5), d - .003, head - .02),
            (min(b, x + w * .34), d - .003, head - .02)], 'glass', '#3d5263')

    def lamp(x, z, col):
        box(t, x - .006, x + .006, -d, -d + .006, z + .1, head, 'metal', DARK, 'bdu')
        t.poly([(x - .12, d - .012, z), (x + .12, d - .012, z), (x + .045, d - .012, z + .11), (x - .045, d - .012, z + .11)], 'lit_glass', col)

    def person(x, z, col, k=1.0):                             # a diner seen from outside
        def P(pts):
            t.poly([(x + u * k, d - .014, z + v * k) for u, v in pts], 'paint', col)
        x = min(max(x, a + .21 * k), b - .21 * k)
        P([(-.2, 0), (.2, 0), (.15, .34), (.06, .42), (-.06, .42), (-.15, .34)])
        lean = (-.04, .0, .05)[i % 3]
        P([(-.08 + lean, .44), (.08 + lean, .44), (.1 + lean, .55), (.06 + lean, .66), (-.06 + lean, .66), (-.1 + lean, .55)])

    def table(z):                                             # two-top with a candle
        q(c - .28, c + .28, z, z + .05, '#8a6a48', .019, 'wood')
        q(c - .03, c + .03, .64, z, '#3a3128', .017)
        q(c - .03, c + .03, z + .05, z + .17, '#f0cf8a', .02, 'lit_glass')

    def outline(cx, cz, rx, rz, n, col, turn=0.0, o=.02):    # bent neon tube
        pts = [(cx + rx * math.cos(turn + j * 2 * math.pi / n), cz + rz * math.sin(turn + j * 2 * math.pi / n)) for j in range(n)]
        for j, ((x0, z0), (x1, z1)) in enumerate(zip(pts, pts[1:] + pts[:1])):
            y = d - o - .0045 * j                              # staggered so crossing tubes never share a plane
            L = math.dist((x0, z0), (x1, z1))
            nx, nz = -(z1 - z0) / L * .016, (x1 - x0) / L * .016
            t.poly([(x0 - nx, y, z0 - nz), (x1 - nx, y, z1 - nz), (x1 + nx, y, z1 + nz), (x0 + nx, y, z0 + nz)], 'lit_glass', col)
    if kind == 'oyster':
        if i % 3 == 1:                                        # a table by the window
            q(a, b, .64, .9, '#33241a', .006, 'wood')
            person(c - .24, .7, '#161b20', 1.05)
            person(c + .24, .7, '#20242a', .9)
            table(1.02)
        else:                                                 # back bar with bottles
            q(a, b, 1.3, 1.92, '#4a3020', .006, 'wood')
            for n, z in enumerate((1.34, 1.64)):
                q(a, b, z, z + .022, '#b98d50', .009, 'lit_glass')
                x, j = a + .04 + .03 * ((i + n) % 3), i * 3 + n * 5
                while x < b - .08:
                    bw = .035 + .012 * (j * 7 % 4)
                    q(x, x + bw, z + .022, z + .11 + .032 * (j * 5 % 5), ('#6d7a52', '#8f5c32', '#a29d8c', '#4f6674', '#7a4038')[j * 3 % 5], .011)
                    x += bw + .025 + .03 * (j * 11 % 3)
                    j += 1
            if i % 3 == 0:
                person(c - .1, .66, '#161b20', 1.1)
        if i % 2 == 0:
            lamp(c, 2.02, '#e9c37a')
    elif kind == 'pub':                                       # neon shapes, drinkers, dim room
        q(a, b, .64, 1.0, '#2a1c14', .006, 'wood')
        k = i % 6 if c < 5 else (i + 3) % 6                   # the two windows carry different signs
        if k == 0:                                            # a mug
            outline(c - .04, 1.72, .15, .2, 4, '#e8c04a', math.pi / 4)
            outline(c + .14, 1.72, .07, .09, 6, '#e8c04a', o=.04)
            outline(c - .04, 1.91, .14, .05, 8, '#e8e2d0', o=.07)
        elif k == 3:                                          # a ball and two cues
            outline(c, 1.72, .12, .12, 8, '#5fd08a')
            for s_, o_ in ((1, .065), (-1, .075)):
                t.poly([(c - .26 * s_ - .012, d - o_, 1.5), (c - .26 * s_ + .012, d - o_, 1.5), (c + .26 * s_ + .012, d - o_, 1.96), (c + .26 * s_ - .012, d - o_, 1.96)], 'lit_glass', '#e0563c')
        elif i % 3 == 1:
            person(c - .13, 1.0, '#14181c')
            person(c + .2, .92, '#1d2126', .85)
        else:
            person(c + .08, .86, '#14181c', 1.2)
            lamp(c - .2, 1.98, '#d9a35e')
    elif kind == 'bistro':                                    # half curtains on a brass rail, table lamps
        if i % 3 != 2:
            for j in range(6):
                q(a + w * j / 6, a + w * (j + 1) / 6, .66, 1.3 + .04 * (i % 2), ('#a89d84', '#938870')[j % 2], .012)
            q(a, b, 1.3 + .04 * (i % 2), 1.37, '#b59a5a', .016, 'metal')
        else:
            table(1.05)
            person(c + .2, .72, '#1b1f25')
        lamp(c - .15 + .15 * (i % 3), 1.9 + .06 * (i % 2), '#f0cf8a')
        if i % 4 == 1:
            person(c + .1, 1.37, '#1b1f25', .9)
    elif kind == 'tea':                                       # menu board, shelf of cups, stools
        q(a, b, .64, .86, '#5e7a70', .006)
        if i % 3 == 0:
            q(a + .08, b - .08, 1.55, 2.14, '#d9ceb2', .007, 'lit_glass')
            for j in range(5):
                q(a + .14, b - .14 - .09 * (j * 3 % 3), 1.64 + j * .09, 1.67 + j * .09, '#4d5a52', .01)
        elif i % 3 == 1:
            for z in (1.12, 1.5):
                q(a, b, z - .03, z, '#a98a62', .009, 'wood')
                x, j = a + .08, i + int(z * 2)
                while x < b - .12:
                    q(x, x + .08, z, z + .11 + .03 * (j % 3), ('#8fae8a', '#c99a96', '#d0c29a', '#938ab0')[j % 4], .012)
                    x, j = x + .13 + .03 * (j % 2), j + 1
        else:
            table(1.0)
            person(c - .15, .7, '#24302e', .95)
            lamp(c + .1, 1.95, '#f0e0b0')
    else:                                                     # goods on shelves, plants, a poster
        if i % 3 == 0:
            q(c - .2, c + .2, .9, 1.5, ('#d8d0bc', '#b9573f', '#6f8f8a')[i // 3 % 3], .008)
            q(c - .14, c + .14, 1.32, 1.4, '#34302c', .012)
        else:
            for z in (.9, 1.3):
                q(a, b, z, z + .04, '#8a6a48', .008, 'wood')
                x, j = a + .06 + .04 * (i % 3), i + int(z * 3)
                while x < b - .14:
                    bw = .07 + .03 * (j * 7 % 3)
                    q(x, x + bw, z + .04, z + .16 + .05 * (j * 5 % 4), ('#a4503c', '#4f6f86', '#c2ab72', '#6b7f56', '#cfc6b0')[j % 5], .011)
                    x, j = x + bw + .05 + .05 * (j % 3), j + 1
        if i % 2:
            lamp(c, 2.04, '#e9c37a')


def shopfront(t, u0, u1, ztop, door_at, frame, lod, zf=0.0, **k):
    """zf = height of this shop's threshold, so it stands on the sloping pavement."""
    s = Mesh()
    _shop(s, u0, u1, ztop - zf, door_at, frame, lod, **k)
    t.add(s, (0, 0, zf))


def awning(t, u0, u1, ztop, out, drop, col, lod, stripe=None):
    n = 1 if (lod or not stripe) else max(2, round((u1 - u0) / .35))
    if lod and stripe:                                        # far away the stripes average out
        col = '#' + ''.join(f'{(int(col[i:i+2], 16) + int(stripe[i:i+2], 16)) // 2:02x}' for i in (1, 3, 5))
        stripe = None
    for i in range(n):
        a, b = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n
        c = stripe if (stripe and i % 2) else col
        zf = ztop - drop
        top = [(a, -out, zf), (b, -out, zf), (b, -.01, ztop), (a, -.01, ztop)]
        t.poly(top, 'paint', c)
        t.poly([(x, y, z - .02) for x, y, z in top[::-1]], 'paint', shade(c, .7))
        quad(t, a, b, zf - .22, zf, -out - .006, 'paint', c)
    for u, s in ((u0, -1), (u1, 1)):
        tri = [(u, -.01, ztop - drop - .02), (u, -.01, ztop), (u, -out, ztop - drop)]
        t.poly(tri if s < 0 else tri[::-1], 'paint', shade(col, .9))


def cornice(t, u0, u1, z, kind, brick, stonec, lod):
    """Parapet dressing; z is the underside."""
    if lod:
        box(t, u0, u1, 0, .12, z, z + .3, 'stone' if kind == 'stone' else 'brick', stonec if kind == 'stone' else shade(brick, .85))
        return
    if kind == 'corbel':
        n = int((u1 - u0) / .28)
        w = (u1 - u0) / n
        for i in range(n):
            box(t, u0 + i * w + .05, u0 + i * w + w - .08, 0, .06, z, z + .12, 'brick', shade(brick, .82), 'bu')
            box(t, u0 + i * w + .03, u0 + i * w + w - .05, 0, .11, z + .12, z + .22, 'brick', shade(brick, .9), 'bu')
        box(t, u0, u1, 0, .15, z + .22, z + .34, 'brick', brick)
        box(t, u0, u1, 0, .08, z - .3, z - .2, 'brick', shade(brick, 1.03))
    elif kind == 'stone':
        box(t, u0, u1, 0, .07, z - .16, z, 'stone', shade(stonec, .9))
        n = int((u1 - u0) / .45)
        w = (u1 - u0) / n
        for i in range(n):
            box(t, u0 + i * w + w / 2 - .07, u0 + i * w + w / 2 + .07, 0, .18, z, z + .16, 'stone', stonec, 'bu')
        box(t, u0, u1, 0, .26, z + .16, z + .28, 'stone', stonec, '')
        box(t, u0, u1, 0, .2, z + .28, z + .36, 'stone', shade(stonec, 1.06))


# ------------------------------------------------------------------ masses: walls, parapet, roof
def inset(P, d):
    """Mitred offset of a counter-clockwise polygon; d>0 goes outward."""
    out = []
    n = len(P)
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]
        def nrm(p, q):
            L = math.dist(p, q)
            return ((q[1] - p[1]) / L, -(q[0] - p[0]) / L)
        n1, n2 = nrm(a, b), nrm(b, c)
        k = max(.3, 1 + n1[0] * n2[0] + n1[1] * n2[1])
        out.append((b[0] + d * (n1[0] + n2[0]) / k, b[1] + d * (n1[1] + n2[1]) / k))
    return out


def inside(p, P):
    c = False
    for i in range(len(P)):
        a, b = P[i - 1], P[i]
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < a[0] + (p[1] - a[1]) / (b[1] - a[1]) * (b[0] - a[0]):
            c = not c
    return c


def runs(masses, k, i):
    """Exposed parts of edge i of mass k: [(u0,u1,zbottom)] ; hidden parts dropped."""
    P, H = masses[k]
    a, b = P[i], P[(i + 1) % len(P)]
    L = math.dist(a, b)
    nx, ny = (b[1] - a[1]) / L, -(b[0] - a[0]) / L
    n = max(1, int(L / .2))
    out = []
    for j in range(n):
        s = (j + .5) / n
        p = (a[0] + (b[0] - a[0]) * s + nx * .2, a[1] + (b[1] - a[1]) * s + ny * .2)
        z = Z0
        for o, (Q, h) in enumerate(masses):
            if o != k and inside(p, Q):
                z = max(z, h - .6)
        u0, u1 = L * j / n, L * (j + 1) / n
        if out and abs(out[-1][2] - z) < 1e-6:
            out[-1] = (out[-1][0], u1, z)
        else:
            out.append((u0, u1, z))
    return [r for r in out if r[2] < H - .65]


def shell(m, lod, masses, styles, fronts):
    """masses [(polygon,H)]; styles[k]=(slot,colour); fronts = {(k,i)} edges drawn by the caller."""
    for k, (P, H) in enumerate(masses):
        slot, col = styles[k]
        O, I = inset(P, .07), inset(P, -.26)
        n = len(P)
        for i in range(n):
            j = (i + 1) % n
            vis = runs(masses, k, i)
            w = Wall(P[i], P[j])
            if (k, i) not in fronts:
                for u0, u1, z in vis:
                    quad(w.t, u0, u1, z, H, 0, slot, col)
            w.done(m)
            if not vis:
                continue
            # inner face of parapet and the coping
            m.poly([(*I[j], H - .6), (*I[i], H - .6), (*I[i], H), (*I[j], H)], slot, shade(col, .8))
            zc = H + .1
            m.poly([(*O[i], zc), (*O[j], zc), (*I[j], zc), (*I[i], zc)], 'stone', STONE)
            m.poly([(*O[i], H - .02), (*O[j], H - .02), (*O[j], zc), (*O[i], zc)], 'stone', STONE)
            if not lod:
                m.poly([(*I[j], H), (*I[i], H), (*I[i], zc), (*I[j], zc)], 'stone', shade(STONE, .85))
                m.poly([(*O[j], H - .02), (*O[i], H - .02), (*P[i], H - .02), (*P[j], H - .02)], 'stone', shade(STONE, .7))
        m.poly([(*p, H - .6) for p in inset(P, -.2)], 'roof_membrane', ['#4b4b4e', '#57544f', '#45484c'][k % 3])


# ------------------------------------------------------------------ rear and roof kit
def rtu(m, x, y, z, sx, sy, sz, lod):
    m.box(x - sx / 2, x + sx / 2, y - sy / 2, y + sy / 2, z + .12, z + .12 + sz, 'metal_panel', GALV)
    if lod:
        return
    m.box(x - sx / 2 + .1, x + sx / 2 - .1, y - sy / 2 + .1, y + sy / 2 - .1, z - .02, z + .12, 'metal', DARK, 'ud')
    m.tube((x, y, z + .12 + sz), (x, y, z + .2 + sz), min(sx, sy) * .32, n=12, slot='metal', color='#3b4043')
    for i in range(4):
        zz = z + .28 + i * (sz - .3) / 4
        m.box(x - sx / 2 + .12, x + sx / 2 - .12, y - sy / 2 - .025, y - sy / 2 - .006, zz, zz + .06, 'metal', METAL, 'b')


def vent(m, x, y, z, r=.16, h=.55):
    m.tube((x, y, z - .05), (x, y, z + h), r, n=8, slot='metal', color=GALV, caps=False)
    m.lathe([(r * 1.7, z + h), (r * 1.5, z + h + .1), (0, z + h + .2)], n=8, center=(x, y), slot='metal', color=METAL)
    m.poly([(x + r * 1.7 * math.cos(-a * math.pi / 4), y + r * 1.7 * math.sin(-a * math.pi / 4), z + h) for a in range(8)], 'metal', DARK)


def service_door(t, u, frame='#5b6166'):
    box(t, u - .57, u + .57, 0, .05, 0, 2.22, 'metal', '#3d4143')
    box(t, u - .48, u + .48, .05, .075, .03, 2.13, 'metal', frame)
    box(t, u + .28, u + .38, .075, .13, 1.0, 1.07, 'metal', '#c3c7c9')
    box(t, u - .65, u + .65, 0, .3, -.1, .02, 'concrete', '#8d8a83')
    box(t, u - .7, u + .7, 0, .5, 2.34, 2.42, 'metal', DARK)
    box(t, u - .1, u + .1, 0, .14, 2.5, 2.66, 'lit_glass', '#e8d9a8')


def louvre(t, u, z, w=.9, h=.6):
    box(t, u - w / 2, u + w / 2, 0, .04, z, z + h, 'metal', '#43474a')
    for i in range(5):
        zz = z + .06 + i * (h - .1) / 5
        box(t, u - w / 2 + .05, u + w / 2 - .05, .04, .085, zz, zz + .045, 'metal', GALV)


def meters(t, u):
    for i in range(3):
        a = u + i * .34
        box(t, a, a + .26, 0, .14, 1.15, 1.6, 'metal', GALV)
        box(t, a + .06, a + .2, .14, .18, 1.32, 1.5, 'glass', GLASS)
        box(t, a + .11, a + .15, 0, .05, 1.6, 2.75, 'metal', METAL)
    box(t, u, u + .95, 0, .1, 2.75, 2.87, 'metal', METAL)


def downpipe(t, u, ztop, zb=0.0):
    t.tube((u, -.09, zb + .15), (u, -.09, ztop), .055, n=6, slot='metal', color='#474b4e')
    box(t, u - .13, u + .13, 0, .2, ztop, ztop + .25, 'metal', '#474b4e')


def duct(t, u, z0, z1):
    box(t, u - .28, u + .28, .03, .45, z0, z1, 'metal_panel', GALV, '')
    box(t, u - .36, u + .36, 0, .55, z1, z1 + .35, 'metal', METAL, '')
    z = z0 + .5
    while z < z1 - .2:
        box(t, u - .31, u + .31, 0, .48, z, z + .06, 'metal', METAL)
        z += 1.1


def weather(t, L, H, col, seed, plates=True, drop=0.0):
    """Repointed patches, a damp base and iron tie plates so a long brick wall is not one flat sheet."""
    rnd = lambda k: (math.sin(seed * 12.9898 + k * 78.233) * 43758.5453) % 1
    for k in range(int(L / 3)):
        u = .2 + 3.0 * k + 1.1 * rnd(k)
        z = .4 + rnd(k + 40) * max(.1, H - 2.4) + k * .011
        w, h = .7 + rnd(k + 80) * 1.7, .35 + rnd(k + 120) * .8
        quad(t, u, min(u + w, L - .1), z, min(z + h, H - .1), -.0108, 'brick', shade(col, (.9, 1.08, .94, 1.04)[k % 4]))
    u = 0.0
    k = 0
    while u < L - .05:                                        # ragged damp line along the foot
        v = min(L, u + 1.3 + rnd(k + 200))
        quad(t, u, v, -drop - .3, .25 + .3 * rnd(k + 240) - drop, -.0156, 'brick', shade(col, .78))
        u, k = v, k + 1
    if plates:
        for i in range(int(L / 2.6)):
            u = 1.3 + i * 2.6
            z = min(H - 1.2, 3.75)
            prism(t, [(u - .07, z), (u, z - .07), (u + .07, z), (u, z + .07)], 0, .08, 'metal', '#3d3634')
    for i in range(int(L / 4)):                               # stains below the coping
        u = 1.1 + i * 4 + rnd(i + 300)
        streak(t, u, u + .3 + .6 * rnd(i + 320), H - .06, .35 + .6 * rnd(i + 340), shade(col, .93), .0204)


def win(t, a, b, zb, zt, col, lod, frame='#cfc8b8', bars=False):
    """Plain service window: frame and sill standing proud so the glass sits in shadow."""
    if lod:
        quad(t, a, b, zb, zt, -.03, 'glass', GLASS)
        return
    quad(t, a, b, zb, zt, -.014, 'glass', GLASS)
    for x0, x1 in ((a - .08, a), (b, b + .08)):
        box(t, x0, x1, 0, .09, zb, zt, 'paint', frame)
    box(t, a - .08, b + .08, 0, .09, zt, zt + .08, 'paint', frame)
    box(t, a, b, .014, .05, (zb + zt) / 2 - .03, (zb + zt) / 2 + .03, 'paint', frame, 'blr')
    box(t, a - .14, b + .14, 0, .15, zb - .12, zb, 'stone', STONE, '')
    box(t, a - .14, b + .14, 0, .1, zt + .08, zt + .24, 'brick', shade(col, .8))
    streak(t, a - .1, a + .35, zb - .12, .5, shade(col, .88), .026)
    if bars:
        for i in range(1, 5):
            u = a + (b - a) * i / 5
            box(t, u - .012, u + .012, .09, .115, zb, zt, 'metal', DARK, '')


def steps(t, u, drop, L, run=.27):
    """Concrete landing at a back door with a flight down to the ground, along the wall."""
    if drop < .25:
        return
    n = max(1, math.ceil(drop / .19))
    rise = drop / n
    sgn = 1 if u + .75 + run * n <= L + .2 else -1
    box(t, u - .75, u + .75, 0, 1.0, -drop - .3, 0, 'concrete', '#85827b')
    for i in range(n - 1):
        a = u + sgn * (.75 + run * i)
        box(t, min(a, a + sgn * run), max(a, a + sgn * run), 0, .95, -drop - .3, -rise * (i + 1), 'concrete', ('#8d8a83', '#85827b')[i % 2])
    e = u + sgn * (.75 + run * (n - 1))
    for x, z in ((u - sgn * .72, 0), (u + sgn * .72, 0), (e, -drop + rise)):
        box(t, x - .025, x + .025, .9, .95, z, z + .95, 'metal', DARK, '')
    t.tube((u - sgn * .72, -.925, .97), (u + sgn * .72, -.925, .97), .028, n=5, slot='metal', color=DARK)
    t.tube((u + sgn * .72, -.925, .97), (e, -.925, -drop + rise + .97), .028, n=5, slot='metal', color=DARK)


def rear(m, lod, p0, p1, H, col, door=True, ducted=True, upper=True, drop=0.0, run=.27):
    """Service elevation laid over the plain wall from p0 to p1."""
    w = Wall(p0, p1)
    t, L = w.t, w.L
    zs = [3.7] if (upper and H > 6) else []
    n = max(1, int(L / 2.8))
    for z in zs:
        for a, b in bays(L, n, .9, .5):
            if lod:
                quad(t, a, b, z + .5, z + 1.9, -.03, 'glass', GLASS)
            else:
                win(t, a, b, z + .5, z + 1.9, col, lod)
    if not lod:
        quad(t, 0, L, -drop - .3, .22, -.012, 'brick', shade(col, .72))    # base course
        if door and L > 2.2:
            service_door(t, L * .28)
            steps(t, L * .28, drop, L, run)
        if L > 4:
            meters(t, L * .56)
            louvre(t, L * .82, 2.45)
        elif L > 2.2:
            louvre(t, L * .72, 2.45, .7, .5)
        downpipe(t, .28, H - .45, -drop)
    if ducted and L > 3:
        duct(t, L - .75, 2.9 if not lod else 0, H + .35)
    w.done(m)


def dumpster(m, x, y, lod):
    m.box(x - .7, x + .7, y - 1.0, y + 1.0, .15, 1.35, 'metal', '#2f5a43')
    if not lod:
        m.box(x - .74, x + .74, y - 1.04, y + 1.04, 1.354, 1.44, 'metal', '#1f2321')
        for a in (-.55, .55):
            for b in (-.8, .8):
                m.box(x + a - .08, x + a + .08, y + b - .08, y + b + .08, 0, .15, 'metal', DARK, 'u')


# ------------------------------------------------------------------ toa-9591 Antonio's
def slice_window(t, a, b, d, head, frame, lod):
    """Low masonry sill and an open display recess with a glazed backdrop."""
    box(t, a, b, -.22, .01, 0, .31, 'brick', '#99472f')
    back = 1.18
    box(t, a, b, -back, .045, .31, .36, 'stone', '#ada390', '')
    lining = Mesh()
    reveal(lining, a, b, .36, head, back - d, 'brick', '#82412e', floor=False)
    t.add(lining, (0, d, 0))
    for x in (a, b - .055):
        box(t, x, x + .055, -d, .015, .36, head, 'metal', frame)
    quad(t, a, b, .36, head, back, 'glass', '#60534a')
    # Keep the counter behind the window lettering and clear of the door return.
    box(t, a + .06, b - .06, -1.14, -.73, .36, .97, 'wood', '#b47d4e')
    box(t, a + .04, b - .04, -1.15, -.67, .97, 1.035, 'metal', '#dad2bf', '')
    box(t, a + .07, b - .07, -.75, -.71, .88, .96, 'lit_glass', '#ffe1a1')
    for x in (a + .1, b - .13):
        box(t, x, x + .03, -.78, -.75, 1.035, 1.32, 'metal', GALV)
    box(t, a + .08, b - .08, -1.05, -.73, 1.32, 1.35, 'metal', GALV, '')
    for j in range(3):
        x = a + .32 + j * .71
        box(t, x, x + .45, -1.16, -.58, 2.24, 2.3, 'lit_glass', '#fff2c9', '')
    if lod:
        return
    sign(t, "ANTONIO'S", (a + b) / 2, -d, 1.76, .15, depth=.008, color='#efe9d8')
    sign(t, 'PIZZA', (a + b) / 2, -d, 1.59, .12, depth=.008, color='#efe9d8')


def antonios(b, lod, m):
    P = [tuple(p) for p in b['ring']]
    red, frame = '#a64d32', '#201f20'
    H = 4.58
    # The deck falls east behind a nearly level parapet. Keep the shell on the record.
    def deck(p):
        return 4.02 - .071 * p[0]

    I = inset(P, -.18)
    for i in range(4):
        j = (i + 1) % 4
        if i != 3:
            m.poly([(*P[i], Z0), (*P[j], Z0), (*P[j], H), (*P[i], H)], 'brick', red)
        m.poly([(*I[j], deck(I[j])), (*I[i], deck(I[i])), (*I[i], H), (*I[j], H)], 'brick', red)
        m.poly([(*P[i], H), (*P[j], H), (*I[j], H), (*I[i], H)], 'stone', STONE)
    m.poly([(*p, deck(p)) for p in I], 'roof_membrane', '#85817a')

    w = Wall(P[3], P[0])
    t, L = w.t, w.L
    a, c = .3, L - .3
    pierced(t, 0, L, Z0, H, [(a, c, Z0, 2.92)], 'brick', red)
    # Looking east, wall station increases to the right (south).
    jamb = c - .08 - 1.05
    shopfront(t, a, c, 2.92, jamb, frame, lod, door_col=frame, kind='pizza')
    box(t, 0, L, 0, .05, H - .09, H, 'stone', STONE)
    signband(t, 'PIZZA BY THE SLICE', .46, L - .46, 0, 3.24, 3.61,
             color='#fff6d9', band='#154733', lod=0, proud=.1, margin=.11)
    sign(t, "ANTONIO'S", L / 2, -.035, 3.69, .43, color='#ed332e')
    fabric = '#1d211f'
    awning(t, a, c, 3.18, .85, .42, fabric, lod)
    # Both levels keep the scalloped hem and the full-width dark canopy.
    pitch = (c - a) / 11
    segments = 4 if lod else 8
    for i in range(11):
        x = a + pitch * i
        pts = [(x + pitch * j / segments, 2.54 - .09 * math.sin(math.pi * j / segments))
               for j in range(segments + 1)]
        prism(t, pts, .845, .857, 'paint', fabric)
    if not lod:
        for z in (3.23, 3.61):
            box(t, .4, L - .4, .07, .13, z, z + .035, 'metal', '#e8dfa6')
        # Shallow contrasting brick courses above the canopy.
        for j in range(9):
            z = 3.2 + j * .145
            box(t, .02, L - .02, 0, .005, z, z + .009, 'brick', '#be8764')
            for i in range(10):
                u = .1 + .41 * i + .205 * (j % 2)
                box(t, u, u + .009, 0, .005, z + .009, z + .145, 'brick', '#be8764')
    w.done(m)
    rear(m, lod, P[1], P[2], H, red, ducted=False, upper=False, drop=2.14, run=.21)
    # Raised clusters from the scan. Equipment functions are uncertain.
    rtu(m, -2.1, -.28, 4.09, 1.98, 1.62, 1.37, lod)
    rtu(m, 4.68, 1.25, 3.65, .82, .76, 1.26, lod)
    if not lod:
        vent(m, -4.7, -1.10, 4.33, .2, 1.05)
        vent(m, 4.85, -.56, 3.64, .18, .45)


# ------------------------------------------------------------------ toa-9647 Oyster Bar block
def oyster(b, lod, m):
    A = [(-13.9, -16.55), (-.3, -16.24), (-.3, -14.8), (2.74, -14.73), (2.72, -12.72), (4.34, -12.69), (4.22, -7.42), (-13.42, -7.45)]
    B = [(-13.42, -7.45), (4.22, -7.42), (4.17, -5.5), (1.39, -5.57), (1.32, -2.43), (-13.25, -2.64)]
    C = [(-13.25, -2.64), (4.0, -2.36), (4.0, 18.46), (-15.04, 18.08), (-14.69, 2.9), (-16.12, 1.36), (-16.06, -1.14), (-14.39, -3.24)]
    E = [(4.0, -2.36), (11.96, -2.45), (13.0, -2.01), (12.92, 1.52), (8.91, 1.43), (8.8, 6.09), (10.54, 6.13), (10.43, 11.2),
         (9.63, 11.18), (9.47, 17.8), (5.74, 18.55), (4.0, 18.46)]
    D = [(5.58, -16.59), (17.73, -16.31), (17.68, -14.01), (20.13, -13.95), (19.86, -2.45), (5.25, -2.45)]
    brown, cream, red, back = '#70503b', '#d0bf98', '#8c382d', '#86503f'
    masses = [(A, 8.7), (B, 5.6), (C, 7.75), (E, 4.9), (D, 4.3)]
    styles = [('brick', brown), ('brick', cream), ('brick', red), ('brick', back), ('block', '#9c968a')]
    fronts = {(0, 7), (1, 5), (2, 3), (2, 4), (2, 5), (2, 6)}
    shell(m, lod, masses, styles, fronts)

    # ---- brown two-storey, four bays (south)
    H = 8.7
    w = Wall(A[7], A[0])
    t, L = w.t, w.L
    up = [(a, c, 4.35, 6.55) for a, c in bays(L, 4, 1.05, .35)]
    sf = (.45, L - .45, 0, 3.5)
    if lod:
        punched(t, 0, L, 3.5, H, up, 'brick', brown, '', lod)
        quad(t, 0, sf[0], Z0, 3.5, 0, 'brick', brown)
        quad(t, sf[1], L, Z0, 3.5, 0, 'brick', brown)
    else:
        pierced(t, 0, L, 0, H, up + [sf], 'brick', brown)
        quad(t, 0, sf[0], Z0, 0, 0, 'brick', brown)
        quad(t, sf[1], L, Z0, 0, 0, 'brick', brown)
        for h in up:
            sash(t, *h, 'brick', brown, '#e4dcc6', hood='cap')
        for u in (.04, L - .4):
            box(t, u, u + .36, 0, .09, 0, 3.5, 'stone', '#9d8f79')
            box(t, u - .03, u + .39, 0, .12, 0, .85, 'stone', '#77716a')
        box(t, .02, L - .02, 0, .2, 4.08, 4.18, 'stone', STONE, '')
    shopfront(t, sf[0], sf[1], 3.5, L / 2 - .55, '#2f4436', lod, pane=1.3, zf=.5)
    box(t, .1, L - .1, 0, .1, 3.52, 4.04, 'wood', '#2f4436')
    awning(t, .55, 3.85, 3.5, .95, .5, '#35503f', lod)
    awning(t, L - 3.85, L - .55, 3.5, .95, .5, '#35503f', lod)
    cornice(t, .02, L - .02, 7.6, 'stone', brown, '#b7a98e', lod)
    if not lod:                                              # raised centre tablet
        box(t, L / 2 - 1.3, L / 2 + 1.3, 0, .06, 8.06, 8.6, 'stone', '#b7a98e')
    w.done(m)

    # ---- cream one-storey (middle)
    H = 5.6
    w = Wall(B[5], B[0])
    t, L = w.t, w.L
    sf = (.35, L - .35, 0, 3.0)
    if lod:
        quad(t, 0, L, 3.0, H, 0, 'brick', cream)
        quad(t, 0, sf[0], Z0, 3, 0, 'brick', cream)
        quad(t, sf[1], L, Z0, 3, 0, 'brick', cream)
    else:
        pierced(t, 0, L, 0, H, [sf, (.6, L - .6, 3.95, 4.6)], 'brick', cream)
        quad(t, 0, sf[0], Z0, 0, 0, 'brick', cream)
        quad(t, sf[1], L, Z0, 0, 0, 'brick', cream)
        reveal(t, .6, L - .6, 3.95, 4.6, .07, 'brick', shade(cream, .8))
        quad(t, .6, L - .6, 3.95, 4.6, .07, 'brick', shade(cream, .93))
    shopfront(t, sf[0], sf[1], 3.0, .55, '#3b5568', lod, pane=1.0, zf=.24)
    box(t, .12, L - .12, 0, .12, 3.04, 3.55, 'wood', '#3b5568')
    awning(t, .35, L - .35, 3.0, .7, .36, '#d9d2bd', lod, stripe='#3b5568')
    cornice(t, .02, L - .02, 4.92, 'corbel', cream, STONE, lod)
    w.done(m)

    # ---- Amherst Oyster Bar, five hooded bays
    H = 7.75
    w = Wall(C[3], C[4])
    t, L = w.t, w.L
    up = [(a, c, 4.2, 6.2) for a, c in bays(L, 5, 1.12, .45)]
    s1, s2 = (.55, 6.55, 0, 3.0), (7.45, L - .55, 0, 3.0)
    black = '#22282b'
    if lod:
        punched(t, 0, L, 3.0, H, up, 'brick', red, '', lod)
        for a, c in ((0, s1[0]), (s1[1], s2[0]), (s2[1], L)):
            quad(t, a, c, Z0, 3, 0, 'brick', red)
    else:
        pierced(t, 0, L, 0, H, up + [s1, s2], 'brick', red)
        for a, c in ((0, s1[0]), (s1[1], s2[0]), (s2[1], L)):
            quad(t, a, c, Z0, 0, 0, 'brick', red)
            box(t, a + .06, c - .06, 0, .1, .0, 3.0, 'stone', '#8f8577')
            box(t, a + .02, c - .02, 0, .13, 0, .4, 'stone', '#6d675f')
        for h in up:
            sash(t, *h, 'brick', red, '#e9e1cd', hood='arch')
        box(t, .02, L - .02, 0, .2, 3.78, 3.9, 'stone', STONE, '')
    shopfront(t, s1[0], s1[1], 3.0, s1[1] - 1.3, black, lod, pane=1.25, zf=-.18, kind='oyster')
    shopfront(t, s2[0], s2[1], 3.0, s2[0] + .25, black, lod, pane=1.3, zf=-.13, kind='oyster')
    signband(t, 'Amherst Oyster Bar', 2.6, L - 2.6, 0, 3.08, 3.72, color='#e8cd88', band=black, style='serif', lod=lod, proud=.14)
    for u0, u1 in ((.3, 2.55), (L - 2.55, L - .3)):
        box(t, u0, u1, 0, .1, 3.08, 3.72, 'wood', black)
    cornice(t, .02, L - .02, 6.95, 'corbel', red, STONE, lod)
    if not lod:
        for u0, u1 in ((.02, .4), (L - .4, L - .02)):        # end piers above the roof line
            box(t, u0, u1, -.28, .18, 7.3, 8.15, 'brick', red, '')
            box(t, u0 - .02, u1 + .02, -.32, .22, 8.15, 8.27, 'stone', STONE, '')
        for u in (.2, L - .2):
            box(t, u - .08, u + .08, 0, .2, 2.35, 2.75, 'lit_glass', '#f0d9a0')
    w.done(m)

    # ---- canted two-storey bay with the corner entrance
    trim = '#d9cfb8'
    for e, i in enumerate((4, 5, 6)):
        w = Wall(C[i], C[(i + 1) % len(C)])
        t, L = w.t, w.L
        wd = min(1.5, L - .7)
        up = [(L / 2 - wd / 2, L / 2 + wd / 2, 4.2, 6.2)]
        door = e == 1
        g = (.28, L - .28, 0, 3.0)
        if lod:
            punched(t, 0, L, 3.0, H, up, 'brick', red, '', lod)
            quad(t, 0, g[0], Z0, 3, 0, 'brick', red)
            quad(t, g[1], L, Z0, 3, 0, 'brick', red)
        else:
            pierced(t, 0, L, 0, H, up + [g], 'brick', red)
            quad(t, 0, g[0], Z0, 0, 0, 'brick', red)
            quad(t, g[1], L, Z0, 0, 0, 'brick', red)
            sash(t, *up[0], 'brick', red, '#e9e1cd', hood='arch')
            box(t, 0, L, 0, .16, 6.72, 6.9, 'paint', trim)
            box(t, 0, L, 0, .12, 3.78, 3.9, 'stone', STONE)
        shopfront(t, g[0], g[1], 3.0, L / 2 - .6, black, lod, door_w=1.2 if door else 0,
                  pane=1.1, door_col='#6e2a22', zf=.14, kind='oyster')
        box(t, .04, L - .04, 0, .1, 3.08, 3.72, 'wood', black)
        if door and not lod:
            sign(t, 'Oyster Bar', L / 2, -.1, 3.24, .26, color='#e8cd88', style='serif', depth=.03)
        cornice(t, 0, L, 6.95, 'corbel', red, STONE, lod)
        w.done(m)
    # low hipped metal cap over the bay
    apex = (-14.7, .1, 8.55)
    pts = [C[4], C[5], C[6], C[7], C[0]]
    if not lod:
        for a, c in zip(pts, pts[1:]):
            m.poly([(a[0], a[1], 7.86), (c[0], c[1], 7.86), apex], 'roof_seam', '#4f6b60')
        m.tube((apex[0], apex[1], 8.4), (apex[0], apex[1], 8.8), .05, .01, n=6, slot='metal', color=DARK)
    else:
        for a, c in zip(pts, pts[1:]):
            m.poly([(a[0], a[1], 7.86), (c[0], c[1], 7.86), apex], 'roof_seam', '#4f6b60')

    # ---- backs
    rear(m, lod, (-.3, -16.24), (-.3, -14.8), 8.7, brown, door=False, ducted=False, drop=.9)
    rear(m, lod, (4.34, -12.69), (4.22, -7.42), 8.7, brown, door=False, ducted=False, drop=1.12)
    rear(m, lod, (9.47, 17.8), (5.74, 18.55), 4.9, back, ducted=False, upper=False, drop=1.2)
    rear(m, lod, (10.54, 6.13), (10.43, 11.2), 4.9, back, upper=False, drop=1.22)
    rear(m, lod, (13.0, -2.01), (12.92, 1.52), 4.9, back, ducted=False, upper=False, drop=1.28)
    rear(m, lod, (19.86, -13.9), (19.86, -2.45), 4.3, '#9c968a', drop=1.28)
    rear(m, lod, (5.58, -16.59), (17.73, -16.31), 4.3, '#9c968a', ducted=False, drop=1.22)
    w = Wall((4.0, 4.0), (4.0, 16.0))                        # upper back wall of the Oyster Bar over the kitchen
    for a, c in bays(w.L, 4, .9, .4):
        win(w.t, a, c, 5.42, 6.68, red, lod)
    w.done(m)
    # north gable end, seen up the alley
    w = Wall(C[2], C[3])
    for a, c in bays(w.L, 6, .85, .8):
        win(w.t, a, c, 4.4, 6.0, red, lod, frame='#8d8574')
    if not lod:
        downpipe(w.t, w.L - .5, 7.2, -1.2)
        weather(w.t, w.L, 3.9, red, 11, plates=False)
    w.done(m)

    w = Wall(A[0], A[1])                                     # party wall seen over Antonio's roof
    if not lod:
        for k in range(4):                                   # bricked-up openings above the neighbour
            u = 2.2 + k * 2.6
            box(w.t, u, u + 1.0, 0, .015, 6.45, 7.75, 'brick', shade(brown, [1.12, .9, 1.08, .93][k]))
            box(w.t, u - .08, u + 1.08, 0, .07, 6.34, 6.446, 'stone', '#948a78')
            box(w.t, u - .08, u + 1.08, 0, .05, 7.754, 7.92, 'brick', shade(brown, .82))
        downpipe(w.t, w.L - .6, 8.1)
        weather(w.t, w.L, 6.2, brown, 7, drop=.1)
    w.done(m)

    # ---- roof plant
    rtu(m, -5, -11.5, 8.1, 2.4, 1.6, 1.0, lod)
    rtu(m, -6, 8.0, 7.15, 2.8, 1.9, 1.05, lod)
    rtu(m, -2, 13.5, 7.15, 1.8, 1.4, .8, lod)
    rtu(m, 12.5, -9, 3.7, 2.6, 2.0, 1.1, lod)
    rtu(m, 7, 2, 4.3, 1.4, 1.4, .7, lod)
    m.box(-2.6, -.6, 2.0, 4.4, 7.13, 8.05, 'metal_panel', '#6d7175')          # roof access bulkhead
    m.box(-2.75, -.45, 1.85, 4.55, 8.05, 8.14, 'metal', DARK, '')
    if not lod:
        for x, y, z in ((-9, -5, 5.0), (-4, -4, 5.0), (-8, 3, 7.15), (-9, 14, 7.15), (8, 15, 4.3), (9, -5, 3.7), (-2, -9, 8.1)):
            vent(m, x, y, z)
        m.box(-9, -6, -5.4, -4.6, 5.0, 5.35, 'metal_panel', GALV)             # duct run
        m.box(14, 17.6, -5.2, -4.6, 3.7, 4.15, 'metal_panel', GALV)
        m.box(-11, -9.6, -13.5, -12.1, 8.08, 8.42, 'glass', '#6b8694')         # skylight


# ------------------------------------------------------------------ toa-9659 Stackers
def stackers(b, lod, m):
    P = [tuple(p) for p in b['ring']]
    H = 8.0
    red, green, gold = '#93432f', '#1f3a2e', '#e6c77a'
    shell(m, lod, [(P, H)], [('brick', red)], {(0, 3), (0, 2)})
    w = Wall(P[3], P[0])
    t, L = w.t, w.L
    up = [(a, c, 4.3, 6.25) for a, c in bays(L, 4, 1.1, .4)]
    sf = (.5, L - .5, 0, 3.05)
    if lod:
        punched(t, 0, L, 3.05, H, up, 'brick', red, '', lod)
        quad(t, 0, sf[0], Z0, 3.05, 0, 'brick', red)
        quad(t, sf[1], L, Z0, 3.05, 0, 'brick', red)
    else:
        pierced(t, 0, L, 0, H, up + [sf], 'brick', red)
        quad(t, 0, sf[0], Z0, 0, 0, 'brick', red)
        quad(t, sf[1], L, Z0, 0, 0, 'brick', red)
        for h in up:
            sash(t, *h, 'brick', red, '#d8cfb6', hood='lintel')
        for u in (.04, L - .46):
            box(t, u, u + .42, 0, .14, 0, 3.05, 'wood', green)
            box(t, u + .09, u + .33, .14, .17, .55, 2.6, 'wood', shade(green, 1.35))
            box(t, u - .02, u + .44, 0, .2, 3.05, 3.85, 'wood', green)
        box(t, .02, L - .02, 0, .26, 3.85, 3.97, 'wood', green, '')
    shopfront(t, sf[0], sf[1], 3.05, L / 2 - .6, green, lod, door_w=1.2, pane=1.15, door_col='#6b241c', kind='pub')
    signband(t, 'Stackers Pub', .5, L - .5, 0, 3.12, 3.82, color=gold, band=green, style='serif', lod=lod, proud=.13)
    cornice(t, .02, L - .02, 6.92, 'corbel', red, STONE, lod)
    # stepped parapet
    mid = L / 2
    for half, z1 in ((2.1, 8.45), (1.1, 8.75)):
        box(t, mid - half, mid + half, -.24, .03, H + .1 if half > 2 else 8.35, z1 - .1, 'brick', red, 'd')
        box(t, mid - half - .06, mid + half + .06, -.3, .1, z1 - .1, z1, 'stone', STONE, '') if half < 2 else None
    for s in (-1, 1):
        box(t, mid + s * 1.6 - .5, mid + s * 1.6 + .5, -.3, .1, 8.35, 8.46, 'stone', STONE, '')
    if not lod:
        box(t, mid - .55, mid + .55, .03, .06, 8.1, 8.55, 'stone', STONE)
        for u in (.27, L - .27):
            box(t, u - .09, u + .09, .2, .34, 2.4, 2.8, 'lit_glass', '#f0d9a0')
            box(t, u - .12, u + .12, .17, .37, 2.8, 2.86, 'metal', DARK, '')
        blade(t, 'PUB', L - .2, 0, 4.55, .26, color=gold, band=green, style='serif')
    w.done(m)
    # north side on the 2 m alley
    w = Wall(P[2], P[3])
    t, L = w.t, w.L
    low, high = bays(L, 6, .9, 1.0), bays(L, 6, .9, 1.0)
    holes = [(a, c, 4.4, 6.0) for a, c in high] + [(a, c, 1.55 if k in (1, 4) else 1.0, 2.35 if k in (1, 4) else 2.6) for k, (a, c) in enumerate(low) if k not in (0, 2)]
    punched(t, 0, L, Z0, H, holes, 'brick', shade(red, .92), '#cfc7b0', lod, hood='cap', hoodcol=shade(red, .7))
    if not lod:
        a, c = low[2]
        box(t, a - .08, c + .08, 0, .04, .9, 2.72, 'brick', shade(red, .76))        # bricked-up opening
        box(t, a - .14, c + .14, 0, .1, .76, .896, 'stone', STONE)
        weather(t, L, H, shade(red, .92), 5, plates=False, drop=.35)
        downpipe(t, .5, 7.4, -.3)
        meters(t, L - 1.6)
    w.done(m)
    rear(m, lod, P[1], P[2], H, red, drop=.62)
    w = Wall(P[0], P[1])                                      # party wall against the Oyster Bar block
    if not lod:
        weather(w.t, w.L, H, red, 9, drop=.3)
    w.done(m)
    # fire stair up the back to a first floor door
    w = Wall(P[1], P[2])
    t, L = w.t, w.L
    box(t, L - 3.88, L - 2.72, .02, 1.14, 3.55, 3.65, 'metal', DARK, '')
    n = 2 if lod else 18
    for i in range(n):
        u = L - 2.7 + 2.45 * i / n
        z = 4.17 * (1 - (i + 1) / n) - .62
        box(t, u, u + 2.45 / n, .1, 1.1, z - (.0 if not lod else 1.0), z + .06 + (.9 if lod else 0), 'metal', '#3a3d40', 'd' if lod else '')
    if not lod:
        box(t, L - 3.8, L - 2.85, .0, .04, 3.65, 5.75, 'metal', '#4a3a30')
        for u, z in ((L - 3.9, 3.65), (L - 2.75, 3.65), (L - .3, -.62)):
            box(t, u, u + .05, 1.1, 1.15, z, z + 1.05, 'metal', DARK, '')
        for u in (L - 3.84, L - 2.78):                        # landing posts
            box(t, u, u + .07, 1.04, 1.11, -.92, 3.55, 'metal', DARK, '')
        box(t, L - 3.92, L - 2.68, 1.09, 1.16, 4.65, 4.72, 'metal', DARK, '')
        t.tube((L - 2.72, -1.125, 4.7), (L - .27, -1.125, .43), .03, n=6, slot='metal', color=DARK)
    w.done(m)
    zr = H - .6
    rtu(m, -2.5, .2, zr, 2.4, 1.7, 1.0, lod)
    rtu(m, 4.5, -1.0, zr, 1.6, 1.3, .8, lod)
    m.box(7.3, 8.3, 1.6, 2.7, zr - .02, H + .9, 'brick', red)                  # chimney
    m.box(7.2, 8.4, 1.5, 2.8, H + .9, H + 1.02, 'stone', STONE, '')
    if not lod:
        vent(m, 1, 2.6, zr)
        vent(m, 2.2, -2.8, zr, .12, .4)


# ------------------------------------------------------------------ toa-9689 Bistro 63 and Moge Tee
def bistro(b, lod, m):
    Bi = [(-21.4, -8.65), (-20.65, -9.05), (1.42, -8.78), (1.42, -.66), (-.15, -.66), (-13.71, -.74), (-13.73, .45), (-21.42, .42)]
    Mo = [(-18.04, 1.4), (-10.66, 1.47), (-10.63, -.73), (-.16, -.66), (-.17, 10.36), (-14.43, 10.25), (-14.42, 9.57), (-18.08, 9.54)]
    Co = [(-.17, 1.55), (6.26, 1.63), (6.17, 8.59), (5.46, 8.6), (5.44, 11.36), (-2.7, 11.28), (-2.7, 10.36), (-.17, 10.36)]
    Ea = [(1.41, -7.66), (10.82, -7.53), (10.83, -8.55), (18.78, -8.4), (18.56, 7.19), (17.0, 7.16), (16.96, 9.9),
          (14.07, 9.87), (14.05, 11.4), (8.47, 11.32), (8.61, .84), (6.83, .83), (6.85, -.56), (1.42, -.66)]
    Ga = [(12.33, -14.86), (18.12, -14.79), (18.05, -8.42), (12.27, -8.52)]
    dred, cream, back = '#6e2b27', '#cbc3a2', '#85503e'
    masses = [(Bi, 9.3), (Mo, 7.7), (Co, 5.2), (Ea, 6.6), (Ga, 3.8)]
    styles = [('brick', dred), ('brick', cream), ('brick', back), ('brick', back), ('block', '#9a9488')]
    shell(m, lod, masses, styles, {(0, 7), (1, 7)})

    # ---- Bistro 63, four bays
    H = 9.3
    w = Wall(Bi[7], Bi[0])
    t, L = w.t, w.L
    black = '#1d1b1c'
    up = [(a, c, 4.55, 7.0) for a, c in bays(L, 4, 1.15, .35)]
    sf = (.45, L - .45, 0, 3.1)
    if lod:
        punched(t, 0, L, 3.1, H, up, 'brick', dred, '', lod)
        quad(t, 0, sf[0], Z0, 3.1, 0, 'brick', dred)
        quad(t, sf[1], L, Z0, 3.1, 0, 'brick', dred)
    else:
        pierced(t, 0, L, 0, H, up + [sf], 'brick', dred)
        quad(t, 0, sf[0], Z0, 0, 0, 'brick', dred)
        quad(t, sf[1], L, Z0, 0, 0, 'brick', dred)
        for h in up:
            sash(t, *h, 'brick', dred, black, hood='cap', hoodcol='#c3b7a0')
        for u in (.03, L - .42):
            box(t, u, u + .39, 0, .12, 0, 3.1, 'stone', '#57514c')
            box(t, u - .02, u + .41, 0, .17, 3.1, 3.3, 'stone', '#c3b7a0')
        box(t, .02, L - .02, 0, .18, 4.12, 4.24, 'stone', '#c3b7a0', '')
    shopfront(t, sf[0], sf[1], 3.1, 1.2, black, lod, door_w=1.3, pane=1.3, door_col='#551d1b', zf=.2, kind='bistro')
    signband(t, 'Bistro 63', 1.9, L - 1.9, 0, 3.22, 4.02, color='#f0e2c0', band=black, style='serif', lod=lod, proud=.12)
    awning(t, .5, 2.95, 3.12, 1.1, .55, '#201c1d', lod)
    awning(t, 3.1, L - .5, 3.12, .8, .4, '#201c1d', lod)
    cornice(t, .02, L - .02, 8.25, 'stone', dred, '#c3b7a0', lod)
    if not lod:
        for a, c in bays(L, 4, 1.3, .35):                    # panels in the parapet
            box(t, a, c, 0, .04, 8.72, 9.12, 'brick', shade(dred, .75))
    w.done(m)

    # ---- Moge Tee, three hooded bays
    H = 7.7
    w = Wall(Mo[7], Mo[0])
    t, L = w.t, w.L
    teal = '#2f5d55'
    up = [(a, c, 3.95, 5.75) for a, c in bays(L, 3, 1.15, .4)]
    sf = (.4, L - .4, 0, 2.95)
    if lod:
        punched(t, 0, L, 2.95, H, up, 'brick', cream, '', lod)
        quad(t, 0, sf[0], Z0, 2.95, 0, 'brick', cream)
        quad(t, sf[1], L, Z0, 2.95, 0, 'brick', cream)
    else:
        pierced(t, 0, L, 0, H, up + [sf], 'brick', cream)
        quad(t, 0, sf[0], Z0, 0, 0, 'brick', cream)
        quad(t, sf[1], L, Z0, 0, 0, 'brick', cream)
        for h in up:
            sash(t, *h, 'brick', cream, teal, hood='arch', hoodcol='#a9987a')
        box(t, .02, L - .02, 0, .15, 3.62, 3.72, 'stone', STONE, '')
    shopfront(t, sf[0], sf[1], 2.95, L / 2 - .55, '#3a3330', lod, pane=1.1, door_col=teal, kind='tea')
    signband(t, 'Moge Tee', 1.5, L - 1.5, 0, 2.97, 3.58, color='#fdf6e4', band=teal, lod=lod, proud=.11)
    awning(t, .4, 1.55, 3.0, .75, .4, teal, lod)
    awning(t, L - 1.55, L - .4, 3.0, .75, .4, teal, lod)
    cornice(t, .02, L - .02, 6.85, 'corbel', cream, STONE, lod)
    w.done(m)

    # ---- Moge Tee terrace (porch outline in the record)
    m.box(-21.1, -18.1, 1.65, 8.85, -.9, .012, 'concrete', '#99958c', 'd')
    if not lod:
        def rail(p0, p1):
            r = Wall(p0, p1)
            n = max(1, round(r.L / 1.2))
            for i in range(n + 1):
                box(r.t, r.L * i / n - .025, r.L * i / n + .025, -.025, .025, 0, 1.0, 'metal', DARK, '')
            box(r.t, 0, r.L, -.03, .03, 1.0, 1.05, 'metal', DARK, '')
            for i in range(int(r.L / .15)):
                u = .075 + i * .15
                box(r.t, u - .008, u + .008, -.008, .008, .1, 1.0, 'metal', DARK, 'du')
            r.done(m)
        rail((-21.04, 8.8), (-21.04, 6.3))                  # gap in front of the door
        rail((-21.04, 4.7), (-21.04, 1.7))
        rail((-20.95, 8.83), (-18.2, 8.83))
        for y in (3.0, 7.6):                                 # cafe tables with stools
            m.tube((-19.7, y, .012), (-19.7, y, .73), .035, n=6, slot='metal', color=DARK)
            m.lathe([(0, .73), (.38, .73), (.38, .77), (0, .77)], n=10, center=(-19.7, y), slot='wood', color='#7a5a3a')
            for dy in (-.65, .65):
                m.lathe([(0, .012), (.16, .012), (.03, .05), (.03, .44), (.19, .45), (.19, .5), (0, .5)], n=8, center=(-19.7, y + dy), slot='metal', color='#3f4447')

    # ---- exposed sides: odd sizes, one bricked up, a kitchen door, an air conditioner
    w = Wall(Bi[1], Bi[2])                                    # south wall on the alley beside Stackers
    t, L = w.t, w.L
    for a, c, zb, zt in ((1.3, 2.5, .95, 2.65), (3.4, 4.6, .95, 2.65), (11.0, 11.7, 1.7, 2.5), (12.5, 13.2, 1.7, 2.5), (18.4, 19.4, 1.2, 2.5)):
        win(t, a, c, zb, zt, dred, lod, bars=zt - zb < 1.0)
    for k, (a, c) in enumerate(((1.4, 2.4), (4.3, 5.3), (7.2, 8.2), (12.1, 13.1), (15.0, 16.0), (19.0, 20.0))):
        if k == 2:
            if not lod:
                box(t, a - .05, c + .05, 0, .04, 4.6, 6.3, 'brick', shade(dred, .76))
                box(t, a - .14, c + .14, 0, .12, 4.48, 4.596, 'stone', STONE)
            continue
        win(t, a, c, 4.6, 6.3, dred, lod)
    if not lod:
        service_door(t, 8.4)
        meters(t, 15.2)
        louvre(t, 6.3, 2.45)
        box(t, 15.1, 15.9, .09, .42, 4.62, 5.08, 'metal_panel', GALV, '')       # window air conditioner
        downpipe(t, L - .4, 8.8, -.2)
        downpipe(t, 9.9, 8.8, -.1)
        weather(t, L, 9.3, dred, 13, drop=.05)
    w.done(m)
    w = Wall(Mo[4], Mo[5])                                    # Moge Tee north side
    t, L = w.t, w.L
    for a, c, zb, zt in ((1.5, 2.45, 4.0, 5.6), (5.0, 5.95, 4.0, 5.6), (8.6, 9.55, 4.0, 5.6), (11.6, 12.3, 4.6, 5.6),
                         (2.2, 3.15, 1.0, 2.6), (10.6, 11.3, 1.6, 2.4)):
        win(t, a, c, zb, zt, cream, lod, bars=zt - zb < 1.0)
    if not lod:
        service_door(t, 6.6)
        steps(t, 6.6, .75, L)
        downpipe(t, L - .4, 7.2, -.8)
        weather(t, L, 7.7, cream, 17, drop=.7)
    w.done(m)

    # ---- backs
    rear(m, lod, (18.75, -7.9), (18.57, 6.9), 6.6, back, drop=1.27)
    rear(m, lod, (14.0, 11.4), (8.5, 11.33), 6.6, back, ducted=False, drop=1.18)
    rear(m, lod, (5.4, 11.36), (-2.6, 11.28), 5.2, back, ducted=False, upper=False, drop=.95)
    rear(m, lod, (10.83, -8.55), (12.2, -8.54), 6.6, back, door=False, ducted=False, drop=.62)
    rear(m, lod, (12.33, -14.86), (18.12, -14.79), 3.8, '#9a9488', ducted=False, upper=False, drop=.75)
    rear(m, lod, (18.12, -14.7), (18.05, -8.5), 3.8, '#9a9488', upper=False, drop=.95)
    # rear deck and outside stair (both outlined in the record)
    m.box(-.1, 6.8, -.55, 1.5, 3.05, 3.2, 'wood', '#6d5842', '')
    m.box(6.8, 8.45, .9, 4.0, 3.05, 3.2, 'wood', '#6d5842', '')
    n = 2 if lod else 22
    for i in range(n):
        y = 4.0 + 3.5 * i / n
        z = 4.3 * (1 - (i + 1) / n) - 1.1
        m.box(7.57, 8.34, y, y + 3.5 / n, z - (1.0 if lod else .06), z + (.6 if lod else 0), 'wood', '#7a644c', '')
    if not lod:
        for x, y in ((0, -.45), (3.4, -.45), (6.7, -.45), (6.7, 1.4), (8.35, 1.0), (8.35, 3.9)):
            m.box(x - .07, x + .07, y - .07, y + .07, -1.3, 3.05, 'wood', '#5c4a37', 'du')
        m.box(8.36, 8.42, .9, 4.0, 4.15, 4.23, 'wood', '#5c4a37', '')
        for y in (1.0, 2.0, 3.0, 3.95):
            m.box(8.36, 8.42, y - .03, y + .03, 3.2, 4.15, 'wood', '#5c4a37', 'du')
        m.tube((8.39, 4.0, 4.19), (8.39, 7.5, -.1), .035, n=6, slot='wood', color='#5c4a37')

    # ---- roof plant and stair penthouse
    m.box(-4.2, -1.2, -7.6, -4.6, 8.68, 10.0, 'brick', shade(dred, .85))
    m.box(-4.35, -1.05, -7.75, -4.45, 10.0, 10.12, 'metal', DARK, '')
    rtu(m, -14, -4.5, 8.7, 2.8, 1.9, 1.0, lod)
    rtu(m, -9, -4.0, 8.7, 1.7, 1.4, .8, lod)
    rtu(m, -8, 5.5, 7.1, 2.4, 1.7, .95, lod)
    rtu(m, 13.5, 1.0, 6.0, 3.0, 2.1, 1.2, lod)
    rtu(m, 14.5, -4.5, 6.0, 1.8, 1.5, .85, lod)
    rtu(m, 2.5, 6.0, 4.6, 1.5, 1.3, .7, lod)
    if not lod:
        for x, y, z in ((-17, -2, 8.7), (-12, -7, 8.7), (-13, 7, 7.1), (-4, 8, 7.1), (10, 6, 6.0), (16.5, 4, 6.0), (4, -4, 6.0), (15, -11.5, 3.2)):
            vent(m, x, y, z)
        m.box(-12.6, -10.4, -4.4, -3.6, 8.72, 9.12, 'metal_panel', GALV)
        m.box(-18.6, -17.2, -5.6, -4.2, 8.68, 9.02, 'glass', '#6b8694')
        m.box(6, 7.2, -5.4, -4.2, 5.98, 6.3, 'metal', METAL)
        for k in range(2):                                    # chimneys on the party line
            x = -16 + k * 9
            m.box(x, x + .7, -.55, .15, 8.68, 10.05, 'brick', dred)
            m.box(x - .08, x + .78, -.63, .23, 10.05, 10.17, 'stone', STONE, '')


def build(b, lod, m, pieces):
    {'toa-9591': antonios, 'toa-9647': oyster, 'toa-9659': stackers, 'toa-9689': bistro}[b['id']](b, lod, m)
