"""Country Nissan, Hadley. Exterior only. Standalone landmark module.

MEASURED  ma-108849_899467, unprotected 17 point plan. Local u along the
  showroom at 14 degrees. Repository scan and USGS MA Western B24 tile
  18TXM696689. Low wings, folded central roof, north pitch, two tall RTUs.
FOUND  https://www.dealerrater.com/dealer/Country-Nissan-review-22348/
  Gallery shows the silver and red diagonal entry, braced canopies, single
  display light, separate service lane and man door, and EV wall. Compare
  https://www.countrynissan.com/about-us/ and MassGIS 2025 aerial.
INFERRED  Edge 5 is intake, 9 is the projecting public entry, 12 the signed
  highway front. Service fascia adapted to the cadastral return. Relative
  dimensions, glazing divisions, panel joints and low thresholds estimated.
MADE UP  Unseen north and end elevations LOOKS UNPROVEN. Rear openings,
  workshop fit-out glimpsed through the bay, detailing and plant casings
  are interpretations. No site props, ground changes, logos or image maps.
"""
import math

from mesh import Mesh
from letters import sign as kit_sign

NAME = "codex_country_nissan"
IDS = ["ma-108849_899467"]
ANGLE = math.radians(14)
PANEL = "#b4b6bd"
SEAM = "#807b79"
RIB = "#d5d6d4"
RED = "#a45964"
TYPE = "#ac2830"
WHITE = "#e3e4e2"
SILVER = "#bfc5c6"
FRAME = "#868d8f"
RUBBER = "#33373a"
GLASS = "#34474c"
GLINT = "#496164"
BASE = "#97928a"
DECK = "#c9c6bf"
CAP = "#bbbdbb"
DOOR = "#71848d"
FOOT = -1.20


def sign(f, text, x, y, z, height, depth, color, lod=0):
    """At distance retain the plain glyph fronts, losing the returns."""
    if not lod:
        kit_sign(f, text, x, y, z, height, depth=depth, color=color)
        return
    letters = Mesh()
    kit_sign(letters, text, x, y, z, height, depth=depth, color=color)
    for idx, slot, tone, _ in letters.f:
        if len(idx) == 3:
            f.poly([letters.v[i] for i in idx], slot, tone)


def plan(b):
    c, s = math.cos(ANGLE), math.sin(ANGLE)
    return [(x*c+y*s, -x*s+y*c) for x, y in b["ring"]]


def between(a, b, f):
    return tuple(u+(v-u)*f for u, v in zip(a, b))


def skin(m, points, z, color, slot="roof_membrane"):
    m.poly([(x, y, z(x, y) if callable(z) else z) for x, y in points], slot, color)


def section(m, a, b, low, high, color, slot="metal_panel"):
    """A vertical closure. The right hand side of a -> b is outside."""
    def end(p, h):
        return (*p, h(*p) if callable(h) else h)
    m.poly([end(a, low), end(b, low), end(b, high), end(a, high)], slot, color)


def fold(poly, fn):
    """Intersect a convex half-plane with this roof in plan."""
    result = []
    for a, b in zip(poly, poly[1:]+poly[:1]):
        u, v = fn(*a), fn(*b)
        if u >= 0:
            result.append(a)
        if u*v < 0:
            result.append(between(a, b, u/(u-v)))
    return result


def roof(m, poly, lod):
    # Two shallow pitches meeting a short hipped street end. No terracing.
    planes = [lambda x, y: 6.60+.041*(x+3.65),
              lambda x, y: 6.60-.041*(x+3.65),
              lambda x, y: 6.23+.041*(y+19.30)]
    for i, z in enumerate(planes):
        part = poly
        for alt in planes:
            if alt is not z:
                part = fold(part, lambda x, y: alt(x, y)-z(x, y))
        skin(m, part, z, (DECK, "#d0cdc6", "#c7c3bb")[i])
        # Close the edge to the fascia datum under the coping.
        for a, b in zip(part, part[1:]+part[:1]):
            if any(abs(alt(*a)-z(*a))+abs(alt(*b)-z(*b)) < .001
                   for alt in planes if alt is not z):
                continue
            section(m, a, b, 6.08, z, PANEL, "paint")
    for x, y, w, d, z0, top in ((-4.77, -13.64, 2.46, 1.94, 6.39, 8.57),
                                 (-.72, -10.23, 1.67, 1.87, 6.32, 7.98)):
        a, b, c, e = x-w/2, x+w/2, y-d/2, y+d/2
        m.box(a, b, c, e, z0, top, "metal_panel", "#96958d", "d")
        if not lod:
            m.box(a-.04, b+.04, c-.05, e+.05, top, top+.065, "metal", CAP, "d")
            m.box(b, b+.53, c+.21, e-.21, top-.92, top-.15, "metal", FRAME, "l")
            m.box(a+.14, b-.15, c-.04, c, top-1.1, top-.15, "metal", RUBBER, "b")
            for i in range(8):
                z = top-1.03+i*.11
                m.box(a+.16, b-.17, c-.08, c-.04, z, z+.04, "metal", FRAME, "b")
    if not lod:
        for x, y, t in ((-12.9, -11.1, 6.91), (4.7, -16.55, 7.07), (-8.7, -4.4, 6.83)):
            m.tube((x, y, 6.12), (x, y, t), .117, n=8, slot="metal", color=FRAME)
            m.tube((x, y, t), (x, y, t+.12), .17, .13, n=8, slot="metal", color=CAP)
        m.tube((6.8, 6.6, 5.24), (6.8, 6.6, 6.57), .135, n=8, slot="metal", color=FRAME)


class Face:
    """Wall coordinates are distance along edge, height, positive offset OUT."""
    def __init__(self, m, a, b, lod):
        self.m, self.f, self.lod = m, Mesh(), lod
        self.a, self.b = a, b
        self.L = math.dist(a, b)

    def place(self):
        a, b = self.a, self.b
        self.m.add(self.f, (*a, 0), math.atan2(b[1]-a[1], b[0]-a[0]))

    def sheet(self, a, b, z, t, d, col, slot="metal_panel"):
        if b-a > .001 and t-z > .001:
            self.f.poly([(a, -d, z), (b, -d, z), (b, -d, t), (a, -d, t)], slot, col)

    def box(self, a, b, z, t, start, end, col, slot="metal", skip="b"):
        self.f.box(a, b, -end, -start, z, t, slot, col, skip)

    def bar(self, a, b, r, col=WHITE, n=8):
        self.f.tube(a, b, r, n=n, slot="metal", color=col, caps=False)

    def wall(self, top, holes=(), col=PANEL, band=False):
        # Cut all openings, including the service lane, through the entire skin.
        L = self.L
        stops = sorted({0, L, *(u for h in holes for u in h[:2])})
        assert stops[0] == 0 and stops[-1] == L, (L, holes)
        for a, b in zip(stops, stops[1:]):
            low = FOOT
            spans = [(z, t) for l, r, z, t in holes if l < b and a < r]
            for z, t in sorted(spans)+[(top, top)]:
                assert low <= z
                self.sheet(a, b, low, min(.14, z), 0, BASE, "concrete")
                self.sheet(a, b, max(.14, low), z, 0, col, "paint" if band else "metal_panel")
                if band and not self.lod:
                    for k in range(1, 7):
                        h = .19+.888*k
                        if low < h and h+.019 < z:
                            self.sheet(a, b, h, h+.019, .009, SEAM, "paint")
                low = t
        if band:
            self.box(0, L, top-.03, top+.064, -.084, .064, CAP, "metal", "")

    def reveal(self, h, depth, col=SILVER):
        a, b, z, t = h
        # Sides, soffit and sill face into the opening.
        for x, flip in ((a, False), (b, True)):
            q = [(x, 0, z), (x, depth, z), (x, depth, t), (x, 0, t)]
            self.f.poly(q[::-1] if flip else q, "metal_panel", col)
        for y, flip in ((z, False), (t, True)):
            q = [(a, 0, y), (b, 0, y), (b, depth, y), (a, depth, y)]
            self.f.poly(q[::-1] if flip else q, "metal_panel", col)

    def glass(self, h, n, d=.19, frame=FRAME, transom=None, door=False):
        a, b, z, t = h
        self.reveal(h, d, frame)
        xs = [a+(b-a)*j/n for j in range(n+1)]
        for i, (u, v) in enumerate(zip(xs, xs[1:])):
            self.sheet(u, v, z, t, -d, GLASS if i%3 != 1 else GLINT, "glass")
        if self.lod:
            for x in xs[1:-1]:
                self.sheet(x-.035, x+.035, z, t, .01, frame)
            return
        for x in xs:
            head = 2.225 if door and n == 4 and abs(x-(a+b)/2) < .01 else t-.07
            self.box(max(a, x-.038), min(b, x+.038), z+.07, head, -d, .024, frame, skip="bdu")
        for k in [z+.035, t-.035]+([transom] if transom else []):
            self.box(a, b, k-.035, k+.035, -d+.018, .04, frame, skip="blr")
        if door:
            self.box(a-.05, b+.05, -.16, z, -.01, .21, BASE, "concrete", "bd")
        else:
            self.box(a-.036, b+.036, z-.05, z, -.01, .102, SILVER)

    def exit(self, x, z):
        h = (x-.49, x+.49, z, z+2.1)
        self.reveal(h, .13)
        self.sheet(*h, -.13, DOOR)
        if not self.lod:
            self.box(x-.42, x+.42, z+.05, z+2.03, -.13, -.097, "#788994")
            self.box(x+.27, x+.42, z+.96, z+1, -.097, .008, WHITE)
            self.box(x-.54, x+.54, -.16, z, 0, .19, BASE, "concrete", "bd")
        return h


def pull(f, x, z, side):
    """Brushed metal D pull, end brackets, thumb cylinder."""
    for h in (z+.77, z+1.21):
        f.bar((x, .095, h), (x, -.119, h), .019, SILVER)
    f.f.tube((x, -.119, z+.75), (x, -.119, z+1.23), .022, n=10, slot="metal", color=WHITE)
    f.f.tube((x+side*.076, -.053, z+1.06), (x+side*.076, -.08, z+1.06),
             .024, n=8, slot="metal", color=FRAME)


def leaves(f, h, double):
    a, b, z, t = h
    mid = (a+b)*.5
    w = (b-a)/4 if double else b-a
    if double:
        a, b = mid-w, mid+w
    top = 2.215 if double else t-.065
    for i, (u, v) in enumerate([(a, mid), (mid, b)] if double else [(a, b)]):
        f.sheet(u+.046, v-.046, z+.07, top-.05, -.103, "#243338", "glass")
        f.sheet(u+.047, v-.047, z+.28, z+.32, -.087, SILVER, "paint")
        f.sheet(u+.047, v-.047, z+.98, z+1.025, -.081, FRAME, "metal")
        if f.lod:
            continue
        for x in (u+.061, v-.061):
            f.box(x-.024, x+.024, z+.065, top, -.10, .047, SILVER, skip="bdu")
        f.box(u+.085, v-.085, z+.073, z+.177, -.086, .029, FRAME, skip="blr")
        f.box(u+.082, v-.082, top-.072, top, -.07, .042, WHITE, skip="blr")
        hinge = u+.064 if i == 0 else v-.064
        for k in (.26, 1.00, 1.84):
            f.f.tube((hinge, -.061, z+k), (hinge, -.061, z+k+.108),
                     .018, n=8, slot="metal", color=FRAME)
        x = u+.215 if i == 0 else v-.215
        f.box(x-.127, x+.127, top-.135, top-.079, -.04, .068, FRAME)
        f.bar((x, -.058, top-.10), (x+.096, -.092, top+.04), .013, SILVER)
        pull(f, v-.14 if i == 0 else u+.14, z, 1 if i == 0 else -1)
    if double and not f.lod:
        for txt, high, size in (("COUNTRY", 2.81, .183), ("NISSAN", 2.52, .216)):
            sign(f.f, txt, mid, .153, high, size, depth=.009, color=WHITE)


def post(f, x, d, z, col):
    f.f.tube((x, -d, -.18), (x, -d, z), .067, n=10, slot="paint", color=col)
    if not f.lod:
        for h in (z-.21, z-.13):
            f.bar((x, -d, h), (x, -d, h+.034), .071, WHITE, 10)
        f.f.tube((x, -d, -.16), (x, -d, .17), .111, n=10, slot="metal", color=FRAME)


def lamp(f, x, z, scale=1):
    w = .15*scale
    f.box(x-w, x+w, z-.074, z+.103, .014, .22, FRAME, skip="b")
    f.box(x-w*.9, x+w*.9, z-.08, z-.006, .216, .248, "#e9dfc0", "lit_glass")
    f.box(x-w*1.17, x+w*1.17, z+.103, z+.145, 0, .25, SILVER, skip="bd")


def drain(f, x, h):
    if f.lod:
        return
    f.box(x-.062, x+.062, .26, h, .025, .14, SILVER)
    for z in (.48, h-.69):
        f.box(x-.082, x+.082, z, z+.045, 0, .159, FRAME)
    f.bar((x, -.081, .31), (x, -.245, .137), .069, SILVER, 6)


def intake(f, bay):
    a, b, z, t = bay
    # Plate at grade, recessed guide tracks, modest view of the write-up desk.
    f.f.extrude([(-1.12, -.045), (0, z), (0, -.14), (-1.12, -.14)],
                a-.04, b+.04, "concrete", BASE)
    post(f, 4.345, .29, 1.26, "#dfb743")
    if f.lod:
        return
    for x in (a+.047, b-.047):
        f.box(x-.038, x+.038, z, t, -.34, -.022, FRAME, skip="bdu")
    f.box(a, b, t-.09, t, -.40, -.07, RUBBER, skip="bulr")
    f.box(a+.03, a+.68, z, 1.19, -4.35, -.82, "#9f3633", "paint", "d")
    f.box(a+.015, a+.73, 1.19, 1.255, -4.42, -.78, "#d7d2c7", "paint", "d")
    f.box(a+.07, a+.64, z+.10, 1.155, -.82, -.804, "#a9a297", "paint")
    for y in (1.55, 3.98, 6.43):
        f.box(a+.31, a+1.41, t-.06, t, -y-.14, -y, "#e5e0c4", "lit_glass", "u")
    for i in range(1, 6):
        f.sheet(a, b, z+i*.42, z+i*.42+.029, -8.61, FRAME)
    for i in range(3):
        x = a+.52+i*1.02
        f.sheet(x-.398, x+.398, 1.44, 1.82, -8.57, "#92a3a2", "lit_glass")
    for height in (3.22, 4.08):
        f.bar((.62, -.017, height), (.62, -.38, height+.158), .032, WHITE)
        f.f.tube((.62, -.34, height+.167), (.62, -.51, height+.132),
                 .065, .098, n=10, slot="paint", color=WHITE)
    f.box(4.253, 4.45, 1.00, 1.39, .02, .156, RUBBER)
    f.sheet(4.276, 4.423, 1.25, 1.35, .165, "#718e9d", "glass")
    f.box(4.296, 4.391, 1.49, 1.61, 0, .084, RED)


def charging(f):
    # Cabinet and two tethered wall outlets next to the dark paired light.
    for x in (.66, 1.86):
        post(f, x, .88, 1.52, "#b93932")
    f.box(.77, 1.77, -.15, .245, 0, .72, BASE, "concrete", "bd")
    f.box(.84, 1.70, .245, 2.06, .07, .61, SILVER, "metal_panel", "d")
    if f.lod:
        return
    f.box(.927, 1.605, 1.19, 1.56, .61, .643, WHITE)
    f.sheet(.992, 1.28, 1.26, 1.49, .651, RUBBER, "glass")
    for x in (2.19, 5.03):
        f.box(x-.127, x+.127, 1.18, 1.58, 0, .116, FRAME)
        f.f.tube((x, -.124, 1.426), (x, -.201, 1.426), .157, n=12, slot="paint", color=WHITE)
        f.bar((x, -.149, 1.27), (x+.208, -.165, .81), .021, RUBBER, 6)
        for k in range(2):
            pts = [(x+.236*math.cos(t)+k*.036, -.14-.055*k, .756+.419*math.sin(t)+k*.051)
                   for t in [math.pi*i/8 for i in range(17)]]
            for a, b in zip(pts, pts[1:]):
                f.bar(a, b, .017, RUBBER, 5)
    for x, t in ((1.97, 1.57), (5.43, 1.51), (5.79, 3.4)):
        f.box(x-.035, x+.035, -.12, t, 0, .081, FRAME)
        f.box(x-.093, x+.093, t-.19, t, .071, .156, SILVER)
    f.box(6.05, 6.65, 1, 2.17, 0, .203, SILVER, "metal_panel")
    lamp(f, 6.51, 2.85)
    drain(f, 9.49, 6.08)


def working_wall(f, edge):
    if f.lod:
        return
    if edge == 1:
        for x in (.35, 15.36, f.L-.38):
            drain(f, x, 4.92)
        lamp(f, 31.4, 2.59)
        for i in range(3):
            x = 10.7+i*.53
            f.box(x, x+.42, .64, 1.39, 0, .16, FRAME)
            f.f.tube((x+.21, -.153, 1.22), (x+.21, -.243, 1.22),
                     .127, n=10, slot="metal", color=WHITE)
            f.bar((x+.21, -.063, .64), (x+.21, -.063, 0), .032, FRAME)
    if edge in (0, 2):
        for x in (4.74, 8.96):
            post(f, x, .35, 1.17, "#c39336")
        lamp(f, 6.85, 4.33, 1.75)
        f.box(9.23, 9.44, 1.05, 1.42, 0, .135, FRAME)
        f.box(1.10, 2.91, 2.61, 3.63, 0, .031, RUBBER)
        for i in range(9):
            h = 2.66+i*.105
            f.box(1.15, 2.86, h, h+.056, .031, .103, SILVER)
    if edge == 16:
        lamp(f, 3.6, 2.79)
        drain(f, f.L-.23, 5.69)


def shutter(f, h):
    a, b, z, t = h
    f.reveal(h, .24)
    f.sheet(*h, -.24, "#b3b9b8")
    if not f.lod:
        for j in range(1, 7):
            h0 = z+(t-z)*j/7
            f.sheet(a, b, h0, h0+.025, -.215, FRAME)
    for j in range(4):
        x = a+(j+.5)*(b-a)/4
        f.sheet(x-.31, x+.31, z+1.55, z+1.92, -.2, GLASS, "glass")


def service(f):
    """High silver false front on the lower corrugated west wing."""
    bay = (1.18, 4.24, .18, 2.81)
    walk = (4.46, 5.43, .19, 2.33)
    f.wall(6.16, (bay, walk), band=True)
    f.glass(walk, 1, .12, "#c4d8e8", door=True)
    leaves(f, walk, False)
    intake(f, bay)
    f.reveal(bay, .25, FRAME)
    # Model a shadowed, open intake with a floor and real returns. This is
    # exterior scenery. The deep end is a closed sectional door.
    a, b, z, t = bay
    depth = 8.65
    f.f.box(a, b, .25, depth, -.17, z, "concrete", "#847f75", "lrfbd")
    f.f.box(a, b, .25, depth, t, t+.14, "metal_panel", "#abaea7", "lrfbu")
    f.f.box(a-.1, a, .25, depth, z, t, "block", "#c9c4b6", "lfbdu")
    f.f.box(b, b+.1, .25, depth, z, t, "block", "#aba899", "rfbdu")
    f.sheet(a, b, z, t, -depth, "#666d68")
    f.box(1.59, 3.81, 3.47, 4.94, 0, .18, WHITE, "paint")
    sign(f.f, "NISSAN", 2.70, -.18, 4.42, .33, depth=.035, color=TYPE, lod=f.lod)
    sign(f.f, "Service", 2.70, -.18, 3.76, .31, depth=.033, color=RUBBER, lod=f.lod)


def entry(m, r, lod):
    # The record includes the cantilevered lip. Glazing sits back under it.
    a, b, c, d = r[8:12]
    l, h = between(b, a, .24), between(c, d, .24)
    f = Face(m, l, h, lod)
    L = f.L
    opening = (.14, L-.14, .12, 3.24)
    f.wall(3.32, [opening], WHITE)
    f.glass(opening, 4, .16, WHITE, 2.26, True)
    leaves(f, opening, True)
    f.place()
    for u, v in ((a, l), (h, d)):
        side = Face(m, u, v, lod)
        cut = (.12, side.L-.12, .16, 3.20)
        side.wall(3.32, [cut], WHITE)
        side.glass(cut, 2, .11, WHITE, 2.26)
        side.place()
    skin(m, [a, b, c, d], 3.60, CAP)
    skin(m, [d, c, b, a], 3.32, WHITE, "metal_panel")
    for u, v in ((a, b), (b, c), (c, d)):
        section(m, u, v, 3.32, 3.60, WHITE)
    f = Face(m, b, c, lod)
    f.bar((-.07, -.035, 3.46), (f.L+.07, -.035, 3.46), .15)
    if not lod:
        f.box(0, f.L, 3.54, 3.66, -.18, .083, SILVER, skip="d")
    f.bar((0, 1.02, 4.58), (f.L, 1.02, 4.58), .075, n=5 if lod else 8)
    for x in (.08, f.L-.08):
        f.bar((x, .02, 3.56), (x, 1.02, 4.58), .053, n=5 if lod else 8)
        f.bar((x, 1.02, 4.58), (x, 4.14, 4.58), .064, n=5 if lod else 8)
        if not lod:
            f.bar((x, 1.02, 4.58), (f.L/2, .11, 3.58), .019)
            f.bar((x, 1.02, 3.60), (x, 1.02, 4.58), .065)
    f.place()


def highway(m, r, corner, lod):
    for i, j in ((7, 8), (8, 11), (11, 12)):
        f = Face(m, r[i], r[j], lod)
        if i == 8:
            f.sheet(0, f.L, FOOT, 3.60, 0, GLASS, "glass")
            f.sheet(0, f.L, 3.60, 6.08, 0, PANEL, "paint")
            f.box(0, f.L, 6.05, 6.144, -.084, .064, CAP, "metal", "")
        else:
            f.wall(6.08, band=True)
        start, end = (.36 if i == 7 else 0), f.L
        f.sheet(start, end, .16 if i != 8 else 3.60, 4.10, .017, RED, "paint")
        if not lod:
            for z in (1.08, 1.96, 2.85, 3.74, 4.63, 5.52):
                if i == 8 and z < 3.61:
                    continue
                if z < 4.1 or i == 8:
                    f.sheet(start, end, z, z+.018, .026, "#7d3837" if z < 4.1 else SEAM)
        f.place()
    entry(m, r, lod)
    f = Face(m, r[12], corner, lod)
    display = (3.79, 7.80, .45, 3.50)
    f.wall(6.08, [display], band=True)
    f.glass(display, 3, .37, PANEL)
    if not lod:
        for x in (13.02, 13.82):
            f.box(x-.085, x+.085, .09, 6.09, 0, .129, SILVER, skip="bd")
        for z in (2.34, 3.52, 4.49, 5.68):
            f.box(13.104, 13.736, z, z+.114, .02, .096, CAP, skip="blr")
    sign(f.f, "Country", 2.55, -.018, 4.84, .68, depth=.11, color=WHITE, lod=lod)
    sign(f.f, "NISSAN", 10.48, -.018, 4.84, .82, depth=.105, color=TYPE, lod=lod)
    f.place()


def east(m, r, corner, lod):
    # Low glazed return under a cable-supported roof.
    pts = [corner, r[13], r[14], r[15]]
    skin(m, pts, 3.60, "#98968d")
    for i, (u, v) in enumerate(zip(pts, pts[1:])):
        f = Face(m, u, v, lod)
        h = (.115, f.L-.115, .19, 3.28)
        f.wall(3.60, [h], SILVER)
        f.glass(h, (4, 5, 4)[i], .145, SILVER, 2.41)
        f.box(0, f.L, 3.35, 3.66, 0, .14, WHITE)
        if i != 1:
            x = .24 if i == 0 else f.L-.24
            f.box(x-.13, x+.13, -.16, 5.99, 0, .27, SILVER, "metal_panel", "d")
            f.bar((x, -.17, 5.86), (f.L-x, -.17, 3.62), .053)
        f.place()
    f = Face(m, r[15], r[16], lod)
    h = (2.66, 4.51, 1.23, 2.37)
    f.glass(h, 2, .16)
    f.wall(6.08, [h, f.exit(7.96, .14)], RIB)
    charging(f)
    f.place()


def shop(m, r, h, e, d, lod):
    def slope(x, y):
        return 5.61-.041*y

    skin(m, [r[16], r[0], r[1], r[2], r[3], h, e, d], slope, "#b6b6ae", "roof_seam")
    section(m, d, e, slope, 6.08, RIB)
    section(m, r[16], d, slope, 6.08, RIB)
    for i, j in ((0, 1), (1, 2), (2, 3), (16, 0)):
        a, b = r[i], r[j]
        f = Face(m, a, b, lod)
        holes = []
        if i == 1:
            for x in (3.3, 9.1, 15.0, 20.8, 27.2):
                cut = (x-1.26, x+1.26, 3.37, 4.10)
                holes.append(cut)
                f.glass(cut, 2)
            holes.append(f.exit(31.4, .045))
        if i in (0, 2):
            cut = (5.0, 8.70, .21, 4.05)
            holes.append(cut)
            shutter(f, cut)
        if i == 16:
            holes.append(f.exit(3.6, .15))
            for x in (7.1, 11.9):
                cut = (x-1.15, x+1.15, 3.44, 4.26)
                f.glass(cut, 2)
                holes.append(cut)
        f.wall(4.79, holes, RIB)
        working_wall(f, i)
        section(m, a, b, 4.79, slope, RIB)
        top_a, top_b = slope(*a), slope(*b)
        f.f.poly([(0, -.045, top_a-.14), (f.L, -.045, top_b-.14),
                  (f.L, -.045, top_b), (0, -.045, top_a)], "metal", CAP)
        f.place()
    section(m, r[3], h, 4.34, slope, RIB)
    section(m, h, e, 4.34, slope, RIB)


def west(m, r, h, e, lod):
    f = Face(m, r[5], r[6], lod)
    service(f)
    f.place()

    def slope(x, y):
        return 4.34+.034*(x+14.13)

    skin(m, [r[4], r[5], r[6], h], slope, "#cfccc4", "roof_seam")
    for a, b in ((h, r[4]), (r[4], r[5])):
        f = Face(m, a, b, lod)
        holes = []
        if a == h:
            cut = (1.44, 4.54, .17, 2.92)
            shutter(f, cut)
            holes.append(cut)
        else:
            for x in (2.14, 7.88):
                cut = (x-.53, x+.53, .91, 2.25)
                f.glass(cut, 1)
                holes.append(cut)
        f.wall(4.04, holes, RIB)
        drain(f, .29, 4.08)
        section(m, a, b, 4.04, slope, RIB)
        f.place()
    # Back of the raised screen.
    f = Face(m, r[5], r[6], lod)
    f.f.box(0, f.L, .015, .28, 4.11, 6.14, "metal_panel", FRAME, "fdu")
    f.place()
    section(m, e, r[6], slope, 6.08, RIB)
    f = Face(m, r[6], r[7], lod)
    cut = (2.17, 3.17, .98, 2.23)
    f.wall(6.08, [cut], band=True)
    f.glass(cut, 1, .23)
    if not lod:
        lamp(f, 4.29, 2.94)
        drain(f, 4.90, 6.07)
    f.place()


def build(b, lod, m, pieces):
    if b.get("protected") or b["id"] not in IDS:
        raise ValueError("Unassigned or protected record")
    r = plan(b)
    house = Mesh()
    h = between(r[3], r[4], (r[6][0]-r[3][0])/(r[4][0]-r[3][0]))
    e, d = (h[0], 1.65), (r[16][0], 1.65)
    corner = between(r[12], r[13], (r[15][0]-r[12][0])/(r[13][0]-r[12][0]))
    core = [e, r[6], r[7], r[8], r[11], r[12], corner, r[15], r[16], d]
    roof(house, core, lod)
    section(house, corner, r[15], 3.60, 6.08, PANEL)
    highway(house, r, corner, lod)
    east(house, r, corner, lod)
    west(house, r, h, e, lod)
    shop(house, r, h, e, d, lod)
    m.add(house, yaw=ANGLE)
