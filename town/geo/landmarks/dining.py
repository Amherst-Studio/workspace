"""UMass dining commons: Berkshire (toa-10261), Hampden (toa-10366), Hampshire (toa-10450), Franklin (toa-10721) and the
older Worcester building (toa-3522).

KNOWN (records and 2015 public lidar): every footprint; roof heights and the plan of every raised part (Berkshire 8.0 m
  with a 12.3 m plant house and an 8.65 m east wing; Hampden 6.9 m with an 11.1 m centre; Hampshire 9.0 m with a 12.3 m
  core, 14.6 m lift overrun and four lower corner projections; Franklin 8.0 m ring round a 29 m square at 12.2 m with two
  wells; Worcester's bars, halls, courtyard and low recess). The ground round each wall (game terrain, engine/terrain.py).
READ (web, text only): Southwest built 1964-68, Hugh Stubbins; Hampshire a two-storey concrete building with largely
  glass walls (spaces4learning); Berkshire renovated 2006; Franklin built 1965, nicknamed for its copper roof (search
  summary of a UMass page that was not opened). The 2020 Worcester Commons is NOT toa-3522.
INFERRED: which sides carry entrances (record stairs, porches, front edge), service sides opposite them; that entrances
  on the uphill side come in at the upper level (every door, dock and window sill is set from the ground beside it).
INVENTED: window rhythms, concrete and brick colours, the deep roof edges and beam ends, columns, canopies, doors,
  docks, street furniture, rooflights, ducts, signs' positions and type, the Berkshire glass and terracotta front, the
  shape of Franklin's copper skirt. No photograph of any of the five was seen."""
import math
import os
import sys
from shapely.geometry import Polygon, box
import shapely
from shapely.geometry.polygon import orient
from mesh import Mesh
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
import terrain
import dining_common as DC
from dining_common import *

NAME = 'dining'
IDS = ['toa-10261', 'toa-10366', 'toa-10450', 'toa-10721', 'toa-3522']
SEAT = {'toa-10261': 0., 'toa-10366': 0., 'toa-10450': 0., 'toa-10721': 0., 'toa-3522': 2.5}


def rect(x0, y0, x1, y1):
    return box(x0, y0, x1, y1)


def spans(L, cuts, margin):
    """Free stretches of a wall of length L once the cut intervals are taken out."""
    out, x = [], margin
    for a, b in sorted(cuts):
        if a - x > .5:
            out.append((x, a))
        x = max(x, b)
    if L - margin - x > .5:
        out.append((x, L - margin))
    return out


def bays(a, b, w):
    n = max(1, round((b - a) / w))
    s = (b - a) / n
    return [(a + i * s, a + (i + 1) * s) for i in range(n)]


def coping_rings(p):
    """Outlines for a parapet: parts narrower than 1.2 m are dropped so the coping never folds over itself."""
    g = p.buffer(-.6, join_style='mitre').buffer(.6, join_style='mitre').intersection(p).simplify(.25)
    return [orient_ring(q) for q in clean(g)]


def side_of(f, ang):
    c, s = math.cos(ang), math.sin(ang)
    x, y = f.n[0] * c + f.n[1] * s, -f.n[0] * s + f.n[1] * c
    return ('E' if x > 0 else 'W') if abs(x) > abs(y) else ('N' if y > 0 else 'S')


def here(f, items):
    """Entrances or docks lying on this wall: [(x, width, item)]."""
    out = []
    for it in items:
        x, d = f.local(it[0])
        if abs(d) < 2.6 and 1.0 < x < f.L - 1.0:
            w = min(it[1], 2 * (x - .05), 2 * (f.L - x - .05))
            out.append((x, w, it))
    return out


# ------------------------------------------------------------------ entrances
def entrance(f, x, w, text, h, style):
    """A glazed porch bay at the ground beside it, under a canopy that carries the name."""
    a, b = x - w / 2, x + w / 2
    glass = 1.1
    fr = ALUD if style != 'copper' else '#5d4a3c'
    floor = min(f.g(x, 1.2) + .04, h - 3.5 if h > 6 else h - 3.0)
    apron(f, x, w + .2, floor, glass + 1.5)
    zt = max(floor + 2.62, min(floor + 3.45, h - 1.75))
    n = max(1, round(w / 2.2))
    for xa, xb in bays(a, b, 2.2):
        f.q(xa + .06, xb - .06, floor, zt, glass, GLASS2, 'glass')
        f.box(xa - .07, xa + .07, glass - .02, glass + .1, floor, zt, fr, 'metal')
    f.box(b - .07, b + .07, glass - .02, glass + .1, floor, zt, fr, 'metal')
    for xx in (a, b):                                                             # returns of the bay
        p = [(xx, 0, floor), (xx, -glass, floor), (xx, -glass, zt), (xx, 0, zt)]
        f.m.poly(p if xx == a else p[::-1], 'glass', GLASS)
    ndoor = 2 if w > 8 else 1
    for i in range(ndoor):
        cx = x + (i - (ndoor - 1) / 2) * w / 2.4
        doors(f, cx, floor, 2, glass + .06)
    # canopy and fascia with the name
    out = glass + 2.0
    f.box(a - .7, b + .7, 0, out, zt, zt + .2, CONCD)
    f.box(a - .7, b + .7, out - .25, out, zt + .2, zt + .72, '#4a4540', 'metal_panel', '')
    f.box(a - .72, b + .72, 0, out + .03, zt + .72, zt + .8, ALU, 'metal', '')
    hh = min(.4, (w + .6) / (len(text) * .82))
    letters(f, text, x, zt + .46 - hh / 2, hh, out)
    if not f.lod:
        for xx in (a - .45, b + .45):
            f.m.tube((xx, -out + .2, f.g(xx, out - .2) - .3), (xx, -out + .2, zt), .09, n=8, slot='metal', color=ALU, caps=False)
        for xx in (a - .35, b + .35):
            lamp(f, xx, floor + 2.0)
        for k in range(4):                                                        # bicycle hoops
            bx = a - 1.6 - k * .7
            if bx > .5:
                g = f.g(bx, .9)
                for yy in (.5, 1.3):
                    f.m.tube((bx, -yy, g - .15), (bx, -yy, g + .8), .028, n=5, slot='metal', color=METAL, caps=False)
                f.m.tube((bx, -.5, g + .8), (bx, -1.3, g + .8), .028, n=5, slot='metal', color=METAL, caps=False)
        # the forecourt: bollards, planters and benches
        for k in range(max(3, int(w / 1.8))):
            bx = a + .4 + k * 1.8
            if abs(bx - x) > 1.4 and bx < b - .3:
                bollard(f, bx, out + 2.6)
        for bx, fn in ((b + 2.0, planter), (b + 4.4, bench), (a - 5.4, bench)):
            if 1.0 < bx < f.L - 1.0:
                fn(f, bx, 1.1)


# ------------------------------------------------------------------ Southwest: Berkshire, Hampden, Hampshire
SW = {
    'toa-10261': dict(h=8.0, floor=3.7, bay=3.6, text='BERKSHIRE DINING COMMONS', short='BERKSHIRE', back='W',
                      fascia='#5d554d', pier='#cdc6b6', base='#aea696',
                      doors=[((14.8, -30.8), 12.0), ((-2.0, -31.6), 6.0), ((-25.0, 6.0), 4.0), ((30.0, 18.6), 4.5)],
                      docks=[((-24.3, -5.0), 10.0)]),
    'toa-10366': dict(h=6.9, floor=3.0, bay=2.3, text='HAMPDEN DINING COMMONS', short='HAMPDEN', back='W',
                      fascia='#bcae96', pier='#c9bda7', base='#a79b86',
                      doors=[((19.55, -31.0), 9.0), ((18.6, -11.0), 6.0), ((1.0, -42.8), 7.0)],
                      docks=[((-18.4, 4.0), 10.0)]),
    'toa-10450': dict(h=9.0, floor=4.1, bay=3.9, text='HAMPSHIRE DINING COMMONS', short='HAMPSHIRE', back='W',
                      fascia='#d0ccc0', pier='#d2cec2', base='#bbb6a9',
                      doors=[((-1.0, 29.3), 11.0), ((20.0, 1.0), 8.0), ((1.8, -29.3), 6.0)],
                      docks=[((-20.0, -2.0), 11.0)]),
}


def southwest(ident, b, lod, m, pieces):
    P = SW[ident]
    h, zf = P['h'], P['floor']
    ang = -.061
    ring = Polygon(b['ring'])
    wing = []
    if ident == 'toa-10261':
        core = [('pent', rect(-10.9, -5.6, 7.2, 5.1), 12.3)]
        wing = [('wing', Polygon([(8.0, 6.4), (40, 8.3), (40, 19.4), (8.0, 17.4)]), 8.65)]
    elif ident == 'toa-10366':
        core = [('pent', rect(-6.75, -7.0, 7.2, 11.3), 11.1)]
    else:
        core = [('cap', rect(-2.0, -1.2, 1.4, 2.0), 14.6), ('pent', rect(-6.5, -6.6, 6.4, 7.0), 12.3)]
    zones, used = [], None
    if ident == 'toa-10450':           # the four corner projections are lower
        bumps = [rect(18.0, -23.6, 24.0, -13.9), rect(17.5, 16.6, 22.0, 26.0),
                 rect(-24.0, 14.0, -19.9, 23.3), rect(-22.0, -26.0, -18.6, -16.6)]
        for i, r in enumerate(bumps):
            for p in clean(r.intersection(ring)):
                core.append(('tower', p, 8.2))
    for name, g, zh in core + wing + [('main', ring, h)]:
        g = g.intersection(ring)
        if used is not None:
            g = g.difference(used)
        for p in clean(g):
            zones.append((name, p, zh))
        used = g if used is None else used.union(g)

    def facade(f, zone, z0, z1, ground):
        side = side_of(f, ang)
        L = f.L
        if zone in ('pent', 'cap'):
            f.wall(0, L, z0, z1, '#8f8c85', 'metal_panel')
            if not lod:
                f.box(0, L, 0, .1, z1 - .25, z1 + .08, CONC)
                for a, bb in bays(.3, L - .3, 3.2):
                    f.box(a - .04, a + .04, 0, .05, z0, z1 - .25, METAL, 'metal')
                if L > 7:
                    louvre(f, L * .15, L * .45, z0 + .7, z1 - .7)
                    if side in 'EN':
                        doors(f, L * .72, z0, 1, 0, 1.0, False)
            return
        if zone == 'tower':
            g = f.gmax(L / 2 - .5, L / 2 + .5)
            slit = [O(L / 2 - .45, L / 2 + .45, max(1.0, g + .5), z1 - 1.2, .35, 1, (5.4,), GLASS)] if L > 6 else []
            f.wall(0, L, z0, z1, P['pier'], 'concrete', slit)
            if not lod:
                f.box(.13, L - .13, 0, .12, z1 - .3, z1 + .12, CONCD)
                if L > 6:
                    for x in (L * .2, L * .8):                        # board-formed ribs
                        for k in range(3):
                            f.box(x - .5 + k * .5, x - .3 + k * .5, 0, .1, DC.BOT, z1 - .3, P['pier'])
            return
        if not ground:                                                # wing stepping over the main roof
            f.wall(0, L, z0, z1, CONC, 'concrete')
            return
        ents = here(f, P['doors'])
        docks = here(f, P['docks'])
        back = side == P['back']
        if L < 2.6:
            f.wall(0, L, z0, z1, P['pier'], 'concrete')
            return
        curtain = ident == 'toa-10450' and not back                   # Hampshire: glass walls on both floors
        # ---- ground storey: board-formed concrete under the dining floor, plus a lower level where the hill falls away
        cuts = [(x - w / 2 - .4, x + w / 2 + .4) for x, w, _ in ents + docks]
        ops = []
        kit = []
        for a, bb in spans(L, cuts, .9):
            for i, (xa, xb) in enumerate(bays(a, bb, P['bay'] if P['bay'] > 3 else 3.4)):
                if xb - xa < 2.2:
                    continue
                c = (xa + xb) / 2
                gm, gl = f.gmax(xa, xb), f.g(c)
                if back:
                    kit.append((i % 4, c, gl))
                    continue
                if curtain:
                    lo = max(.45, gm + .3)
                    if zf - .5 - lo > .9:
                        ops.append(O(xa + .16, xb - .16, lo, zf - .5, .3, 3, (lo + (zf - .5 - lo) * .7,), GLASS))
                else:
                    lo = max(1.05, gm + .35)
                    if zf - .75 - lo > .8:
                        wide = 1.25 if ident == 'toa-10261' else .55
                        xs = (c,) if ident == 'toa-10261' else (c - .8, c + .8)
                        for cc in xs:
                            ops.append(O(cc - wide, cc + wide, lo, zf - .75, .28, 3 if wide > 1 else 1, (), GLASS))
                if gl < -1.05:                                        # a strip of lower-level windows
                    ops.append(O(c - 1.0, c + 1.0, gl + .5, -.2, .25, 3, (), GLASS))
        f.wall(0, L, z0, zf, P['base'], 'concrete', ops)
        if not lod:
            for a, bb in spans(L, [(x - w / 2, x + w / 2) for x, w, _ in ents], 0):
                for xa, xb in bays(a, bb, 3.0):
                    f.box(xa, xb, 0, .09, DC.BOT, f.g((xa + xb) / 2) + .4, CONCD, 'concrete', 'blr')
            if not curtain:                                           # form-board joints
                for z in (.55, 2.05):
                    for a, bb in spans(L, cuts, 0):
                        if z > f.gmax(a, bb) + .2 and not any(o[2] - .1 < z < o[3] + .1 for o in ops):
                            f.box(a, bb, 0, .035, z, z + .06, CONCD, 'concrete', 'blr')
            for k, c, g in kit:
                if g + 2.7 > zf + .3:
                    continue
                if k == 0:
                    louvre(f, c - 1.0, c + 1.0, g + .9, g + 2.5)
                elif k == 1:
                    doors(f, c, g + .03, 1, 0, 1.0, False)
                    f.box(c - .9, c + .9, 0, .9, g + 2.6, g + 2.73, CONCD)
                    f.box(c - .9, c + .9, 0, 1.0, DC.BOT, g + .03, CONC2)
                    lamp(f, c + .85, g + 2.0)
                elif k == 2:
                    pipe(f, c, g, zf - .3)
                    for j in range(3):
                        f.box(c + .5 + j * .5, c + .9 + j * .5, 0, .24, g + .8, g + 1.6, METAL, 'metal')
                else:
                    f.piece('duct_run', c, g + 1.3, 0, .8, 1.)
                    louvre(f, c - .8, c + .8, zf - 1.5, zf - .6)
        # ---- upper storey: the dining room between precast piers, under the deep roof
        top = z1 - .95
        ups, piers = [], []
        if L > 4:
            for xa, xb in bays(.9, L - .9, P['bay']):
                piers.append(xa)
                if back and len(piers) % 3 != 1:
                    continue
                lo = max(zf + .45, f.gmax(xa, xb) + .3)
                pw = {'toa-10261': .3, 'toa-10366': .28, 'toa-10450': .14}[ident]
                if xb - xa > pw * 2 + .5 and top - lo > .8:
                    nx = 1 if ident == 'toa-10366' else 3
                    gl = GLASS if len(piers) % 3 else GLASS2
                    ups.append(O(xa + pw, xb - pw, lo, top, .45 if ident != 'toa-10450' else .3, nx,
                                 (top - .85,) if top - lo > 1.3 else (), gl, ALU if ident != 'toa-10366' else ALUD))
            piers.append(L - .9)
        f.wall(0, L, zf, z1, P['pier'], 'concrete', ups)
        if not lod:
            f.box(0, L, 0, .42 if ident != 'toa-10450' else .22, zf - .12, zf + .32, CONC, 'concrete', 'blr')
            f.box(0, L, 0, .03, zf - .14, zf - .12, SOFFIT, 'concrete', 'blru')
            for k, x in enumerate(piers):
                foot = max(zf + .32, f.g(x))
                if foot > z1 - 1.6:
                    continue
                if ident == 'toa-10366':
                    f.box(x - .11, x + .11, 0, .75, foot, z1 - .9, P['pier'])
                elif ident == 'toa-10261':
                    f.box(x - .24, x + .24, 0, .36, foot, z1 - .9, P['pier'])
                    f.box(x - .07, x + .07, .36, .46, foot, z1 - .9, CONCD)
                elif not back:                                        # Hampshire: slim columns to the ground
                    f.m.tube((x, -.55, f.g(x, .55) - .3), (x, -.55, z1 - .9), .17, n=10, slot='concrete',
                             color=P['pier'], caps=False)
                if k % 4 == 2 and back:
                    pipe(f, x + .5, max(zf + .3, f.g(x + .5)), z1 - 1.0)
        # ---- doors and docks
        for x, w, it in ents:
            main = w > 7
            if main:
                if ident == 'toa-10261' and it[0][0] > 10:
                    berkshire_glass(f, x, w, P, h)
                else:
                    entrance(f, x, w - .8, P['text'] if w > 8.5 else P['short'], h, 'sw')
            else:
                entrance(f, x, w - 1.2, P['short'], h, 'sw')
        for x, w, it in docks:
            dock(f, x - w / 2, x + w / 2)

    massing(m, pieces, lod, zones, facade, roofcol=('#6f6e6a', 'roof_membrane'))
    # deep roof slab round the whole building (the corner towers of Hampshire stand outside it)
    main = max((p for n, p, z in zones if n == 'main'), key=lambda p: p.area)
    if ident == 'toa-10261':
        outline = max(clean(ring.difference(wing[0][1])), key=lambda p: p.area)
    elif ident == 'toa-10450':
        outline = ring.difference(shapely_union([p for n, p, z in zones if n == 'tower']).buffer(.01, join_style='mitre'))
        outline = max(clean(outline), key=lambda p: p.area)
    else:
        outline = ring
    R = list(outline.simplify(.05).exterior.coords)[:-1]
    if not outline.exterior.is_ccw:
        R = R[::-1]
    out, beams = {'toa-10261': (1.6, 0.), 'toa-10366': (2.2, 2.3), 'toa-10450': (1.9, 0.)}[ident]
    zlo = h - .95 if ident != 'toa-10450' else h - .72
    eave(m, outline, out, zlo, h + .4, h, P['fascia'], lod, beams)
    if not lod:                                        # metal drip at the top, shadow groove under the fascia
        for p in clean(outline.buffer(out + 1.4, join_style='mitre', mitre_limit=3).buffer(-1.4, join_style='mitre', mitre_limit=3).simplify(.3).buffer(.05, join_style='mitre')):
            Q = orient_ring(p)
            for i, a0 in enumerate(Q):
                a1 = Q[(i + 1) % len(Q)]
                m.poly([(*a0, h + .406), (*a1, h + .406), (*a1, h + .49), (*a0, h + .49)], 'metal', ALU)
                if ident == 'toa-10261':
                    m.poly([(*a0, zlo + .25), (*a1, zlo + .25), (*a1, zlo + .42), (*a0, zlo + .42)], 'metal', '#9a5f44')
    if wing:
        for n, p, z in zones:
            if n == 'wing':
                for Q in coping_rings(p):
                    band(m, Q, z - .5, z + .3, .12, .3, P['fascia'], 'concrete', '#cbc7bb', roofz=z, lod=lod)
    units = {
        'toa-10261': [(-13, 10.8, 8), (-6, 10.8, 8), (-11, -11.5, 8), (-3, -11.5, 8), (-17, 14, 8), (-18, -12, 8),
                      (8, -22, 8), (-6, 22, 8), (25, 12.5, 8.65)],
        'toa-10366': [(-10, -24, 6.9), (4, -30, 6.9), (-9, 26, 6.9), (7, 31, 6.9), (10, 2, 6.9)],
        'toa-10450': [(-6, 11, 9), (-2, 11, 9), (-5, -12, 9), (-1, -13, 9), (11, 18, 9), (13, -16, 9), (-12, 17, 9),
                      (-12, -18, 9), (-11, 2, 9)],
    }[ident]
    kinds = ['rtu_large', 'rtu_small', 'exhaust_fan', 'rtu_small']
    size = {'rtu_large': (5.5, 2.2, 2.0), 'rtu_small': (2.2, 1.4, 1.2), 'exhaust_fan': (.9, .9, .9)}
    plant(m, pieces, lod, [(kinds[i % 4], x, y, z, ang + (math.pi / 2 if i % 5 == 3 else 0), 1., size[kinds[i % 4]])
                           for i, (x, y, z) in enumerate(units)])
    if not lod:
        for i, (x, y, z) in enumerate(units):
            m.tube((x + 3.4, y + 1.2, z), (x + 3.4, y + 1.2, z + .9), .2, n=8, slot='metal', color=METAL)
            if i % 3 == 0:
                m.box(x - 3.6, x - 2.2, y - .9, y + .5, z, z + .45, 'metal', ALUD, 'd')
        # flues over the kitchens
        top = max(z for n, p, z in zones)
        ph = 12.3 if ident != 'toa-10366' else 11.1
        # ballast patches, walkway pavers, duct runs and rooflights: the roofs are looked down on from the towers
        rnd = [(-13, -19), (8, -12), (-14, 19), (7, 21), (13, 6), (-13, -6), (3, -26), (-2, 27)]
        for k, (x, y) in enumerate(rnd):
            if ring.buffer(-4).contains(shapely.Point(x, y)):
                roof_patch(m, x, y, 5 + k % 3 * 1.6, 3.5 + k % 2 * 2, h, ang, ('#77736b', '#5f5e5b', '#837e74')[k % 3],
                           .012 + .006 * k)
        for k in range(14):
            roof_patch(m, -9.5 - .06 * k * 1.25, -12 + k * 1.9, 1.1, 1.5, h, ang, '#99958a', .075, 'concrete')
        duct(m, 10.5, 1.0, h, 13, ang + math.pi / 2)
        duct(m, -5, 10.0 if ident != 'toa-10366' else 16.0, h, 9, ang)
        lights = {'toa-10261': [(13.5, -18, 9, 3.2, 1), (-17, 2, 9, 3.2, 1)],
                  'toa-10366': [(-6, 30, 7, 2.4, 0), (-4, -19, 7, 2.4, 0), (1, -34, 7, 2.4, 0)],
                  'toa-10450': [(x, y, 2.6, 2.6, 0) for x in (10.5, 15.0) for y in (-9, -3, 8)] + [(-14, -4, 2.6, 2.6, 0),
                                                                                          (-14, 4, 2.6, 2.6, 0)]}[ident]
        for x, y, w, d, turn in lights:
            if ring.buffer(-2.5).contains(shapely.Point(x, y)):
                skylight(m, x, y, h, w, d, ang + turn * math.pi / 2)
        for k in range(3):
            m.tube((-4.5 + k * 1.3, 4.0, ph), (-4.5 + k * 1.3, 4.0, ph + 1.5), .28, n=10, slot='metal', color=METAL)


def shapely_union(L):
    g = L[0]
    for p in L[1:]:
        g = g.union(p)
    return g


def berkshire_glass(f, x, w, P, h):
    """The 2006 front: a tall glass bay with terracotta panels, standing on the hillside, doors at the ground."""
    a, b = x - w / 2 + .2, x + w / 2 - .2
    d = 1.5
    top = h - 1.05
    e = min(f.g(x, d + .1) + .04, h - 3.5)
    for i, (xa, xb) in enumerate(bays(a, b, 1.8)):
        g = max(DC.BOT + .5, min(f.g((xa + xb) / 2, d) + .25, top - 1.0))
        if abs((xa + xb) / 2 - x) < 1.6:
            g = e
        f.box(xa + .012, xb - .012, d - .3, d + .06, DC.BOT, g - .012, CONCD, 'concrete')
        if i in (0, 1) or i == len(bays(a, b, 1.8)) - 1:
            f.q(xa, xb, g, top, d, '#9a5a3a' if i % 2 else '#ab6d45', 'metal_panel')
        else:
            f.q(xa, xb, g, top, d, GLASS3 if i % 2 else GLASS2, 'glass')
        f.box(xa - .05, xa + .05, d - .03, d + .14, g, top, ALUD, 'metal')
    f.box(b - .05, b + .05, d - .03, d + .14, DC.BOT, top, ALUD, 'metal')
    for xx, s in ((a, 1), (b, -1)):
        p = [(xx, 0, DC.BOT), (xx, -d, DC.BOT), (xx, -d, top), (xx, 0, top)]
        f.m.poly(p if s > 0 else p[::-1], 'glass', GLASS)
    f.box(a - .25, b + .25, 0, d + .25, top, top + .2, ALU, 'metal')
    apron(f, x, 5.0, e, d + 1.6)
    doors(f, x, e, 2, d + .02)
    zc = max(e + 2.62, min(e + 3.3, h - 1.7))
    f.box(x - 4.6, x + 4.6, d, d + 1.8, zc, zc + .18, '#44403c', 'metal_panel', '')
    f.box(x - 4.6, x + 4.6, d + 1.6, d + 1.8, zc + .18, zc + .72, '#44403c', 'metal_panel', '')
    letters(f, P['text'], x, zc + .24, min(.36, 8.6 / (len(P['text']) * .82)), d + 1.8)
    if not f.lod:
        for xx in (x - 4.3, x + 4.3):
            f.m.tube((xx, -d - 1.6, f.g(xx, d + 1.6) - .3), (xx, -d - 1.6, zc), .1, n=8, slot='metal', color=ALU, caps=False)
        for xx in (x - 3.0, x + 3.0):
            lamp(f, xx, e + 2.0, d)
            bollard(f, xx, d + 3.2)


# ------------------------------------------------------------------ Franklin
COP = '#7f543e'; COP2 = '#6f4d3b'; COP3 = '#66584a'; COPD = '#4f372e'


def franklin(b, lod, m, pieces):
    R = [tuple(p) for p in b['ring']]
    ang = math.atan2(R[1][1] - R[0][1], R[1][0] - R[0][0])
    ca, sa = math.cos(ang), math.sin(ang)
    W = lambda u, v: (u * ca - v * sa, u * sa + v * ca)
    sq = lambda u0, v0, u1, v1: Polygon([W(u0, v0), W(u1, v0), W(u1, v1), W(u0, v1)])
    ring = Polygon(R)
    H, HC = 8.0, 9.7
    drum = sq(-14.2, -14.9, 14.6, 14.4)
    zones = [('drum', drum, HC), ('main', max(clean(ring.difference(drum)), key=lambda p: p.area), H)]
    ents = [(W(3.3, -25.7), 11.0, 'FRANKLIN DINING COMMONS'), (W(25.7, 7.0), 8.0, 'FRANKLIN')]
    docks = [(W(-25.7, 6.0), 10.0)]

    def facade(f, zone, z0, z1, ground):
        side = side_of(f, ang)
        L = f.L
        if zone == 'drum':                                    # clerestory under the copper cap
            ops = [O(a + .12, bb - .12, z0 + .25, z1 - .2, .2, 2, (), GLASS2) for a, bb in bays(.6, L - .6, 2.4)]
            f.wall(0, L, z0, z1, COPD, 'metal_panel', ops, COP, COPD)
            return
        es = here(f, ents)
        ds = here(f, docks)
        cuts = [(x - w / 2 - .3, x + w / 2 + .3) for x, w, _ in es + ds]
        back = side == 'W'
        ops = []
        extra = []
        for a, bb in spans(L, cuts, 1.4):
            for i, (xa, xb) in enumerate(bays(a, bb, 3.2)):
                if xb - xa < 2.4:
                    continue
                c = (xa + xb) / 2
                if back:
                    extra.append((i % 3, c))
                else:
                    if i % 4 == 1:                             # a tall pair of lights between the plain bays
                        ops.append(O(c - 1.25, c + 1.25, .45, 2.95, .35, 4, (2.3,), GLASS2))
                    elif i % 4 != 3:
                        ops.append(O(c - .85, c + .85, 1.0, 2.75, .28, 2, (), GLASS))
        f.wall(0, L, z0, 3.45, BRICK, 'brick', ops)
        up = [O(a + .14, bb - .14, 4.1, 6.5, .35, 2, (5.95,), GLASS2 if i % 4 == 2 else GLASS)
              for i, (a, bb) in enumerate(bays(.7, L - .7, 2.4))]
        f.wall(0, L, 3.45, z1, CONC, 'concrete', up, soffit=COPD)
        if not lod:
            for a, bb in spans(L, [(x - w / 2, x + w / 2) for x, w, _ in es], 0):
                f.box(a, bb, 0, .09, DC.BOT, .42, CONCD, 'concrete', 'blr')
            f.box(0, L, 0, .55, 3.45, 3.8, CONC, 'concrete', 'blr')
            for a, bb in bays(.7, L - .7, 2.4)[1:]:
                f.box(a - .09, a + .09, 0, .28, 3.8, 6.45, CONC)
            for x in (.35, L - .35):
                f.box(x - .35, x + .35, 0, .3, DC.BOT, 6.45, CONC, 'concrete')
            for k, c in extra:
                if k == 0:
                    louvre(f, c - 1.0, c + 1.0, .8, 2.6)
                elif k == 1:
                    doors(f, c, 0, 1, 0, 1.0, False)
                    lamp(f, c + .9, 2.0)
                else:
                    pipe(f, c, 0, 3.3)
                    f.piece('electric_meter', c + 1.0, 0, 0)
        for x, w, it in es:
            entrance(f, x, w - 1.0, it[2], 5.6, 'copper')
        for x, w, it in ds:
            dock(f, x - w / 2, x + w / 2)

    massing(m, pieces, lod, zones, facade, roofcol=('#6d6660', 'roof_membrane'))

    # the two copper roofs: flared skirt over the dining windows, cap over the clerestory
    def skirt(P, zlo, zhi, out, inn, pitch, lip=True):
        A, B = offset(P, out), offset(P, -inn)
        n = len(P)
        for i in range(n):
            j = (i + 1) % n
            k = max(1, round(math.dist(P[i], P[j]) / 1.6)) if not lod else 1
            at = lambda p, q, t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
            for s in range(k):
                t0, t1 = s / k, (s + 1) / k
                col = (COP, COP2, COP, COP3, COP2)[(s * 7 + i * 3 + s // 4) % 5]
                m.poly([(*at(A[i], A[j], t0), zlo), (*at(A[i], A[j], t1), zlo),
                        (*at(B[i], B[j], t1), zhi), (*at(B[i], B[j], t0), zhi)], 'roof_seam', col)
                if s and not lod:
                    a3 = (*at(A[i], A[j], t0), zlo + .05)
                    b3 = (*at(B[i], B[j], t0), zhi + .05)
                    m.tube(a3, b3, .045, n=4, slot='metal', color='#85604a', caps=False)
            m.poly([(*A[i], zlo - .25), (*A[j], zlo - .25), (*A[j], zlo), (*A[i], zlo)], 'metal', COPD)
            m.poly([(*P[i], zlo - .25), (*P[j], zlo - .25), (*A[j], zlo - .25), (*A[i], zlo - .25)], 'metal', COPD)
            if not lod:
                m.tube((*A[i], zlo + .03), (*B[i], zhi + .06), .11, n=6, slot='metal', color=COPD, caps=False)
        if lip:
            band(m, B, zhi - .06, zhi + .18, .08, .3, COPD, 'metal', roofz=zhi - .05, lod=lod)

    outer = list(orient_ring(ring))
    skirt(outer, 6.75, 8.06, 1.25, 0, 0)
    D = list(orient_ring(drum))
    skirt(D, HC, 12.1, .55, .9, 0)
    top = Polygon(offset(D, -1.15))
    wells = [sq(-13.0, 4.8, -6.6, 11.6), sq(6.4, -12.6, 12.0, -6.4)]
    roof = top.difference(wells[0]).difference(wells[1])
    for t in shapely.constrained_delaunay_triangles(roof).geoms:
        c = list(orient(t, 1.).exterior.coords)[:3]
        m.poly([(x, y, 12.12) for x, y in c], 'roof_membrane', '#726a63')
    for w in wells:
        C = list(orient_ring(w))
        for i in range(4):
            a, c = C[i], C[(i + 1) % 4]
            m.poly([(*c, HC), (*a, HC), (*a, 12.12), (*c, 12.12)], 'metal_panel', COPD)
        if not lod:
            pieces.append(('rtu_small', *w.centroid.coords[0], HC + .02, ang, 1.2, 1.2))
    size = {'rtu_large': (5.5, 2.2, 2.0), 'rtu_small': (2.2, 1.4, 1.2), 'exhaust_fan': (.9, .9, .9)}
    units = [('rtu_large', 0, 0, 12.12), ('exhaust_fan', 7, 8, 12.12), ('exhaust_fan', -7, -8, 12.12),
             ('rtu_small', 3, 8, 12.12), ('rtu_small', -3, -6, 12.12), ('rtu_large', -19.5, 0, 8.0),
             ('rtu_small', 19.5, -12, 8.0), ('rtu_small', 5, 20, 8.0), ('exhaust_fan', -12, -20, 8.0)]
    plant(m, pieces, lod, [(n, *W(u, v), z, ang + (math.pi / 2 if abs(u) > 15 else 0), 1., size[n]) for n, u, v, z in units])
    for w in wells:                                       # plant standing in the two roof wells
        x, y = w.centroid.coords[0]
        duct(m, x, y - 1.4, HC, 4.6, ang)
        t = Mesh()
        t.box(-1.6, 1.6, -.2, 1.8, 0, 1.3, 'metal_panel', '#8f9496', 'd')
        m.add(t, (x, y, HC), ang)
    if not lod:
        for k, (u, v) in enumerate(((-19, -16), (-19, 15), (19, 4), (9, -19), (-8, 19), (16, 19), (-4, -19))):
            roof_patch(m, *W(u, v), 6 + k % 3, 4 + k % 2, H, ang, ('#7a746c', '#5e5955', '#857d72')[k % 3], .012 + .006 * k)
        for u, v, n, turn in ((-16, 0, 15, 1), (19, 4, 17, 1), (0, 19, 19, 0)):
            duct(m, *W(u, v + (4 if turn else 0)), H, n * .7, ang + turn * math.pi / 2)
        for u, v in ((-9, -2), (-9, 2.5), (9, -2), (9, 2.5)):
            skylight(m, *W(u, v), 12.12, 2.6, 2.6, ang)
    # the round kettle flue
    x, y = W(-2, 6)
    m.tube((x, y, 12.1), (x, y, 13.4), .7, n=8 if lod else 14, slot='metal', color=COP)
    m.lathe([(1.0, 13.4), (.75, 13.8), (0, 14.1)], 8 if lod else 14, (x, y), 'metal', COPD, False)


def orient_ring(p):
    return list(orient(p, 1.).exterior.coords)[:-1]


# ------------------------------------------------------------------ Worcester (the older building)
def worcester(b, lod, m, pieces):
    SEQ = [0]                                             # counts walls, so bands on nearly coincident walls differ
    ang = math.radians(23.3)
    ca, sa = math.cos(ang), math.sin(ang)
    W = lambda u, v: (u * ca - v * sa, u * sa + v * ca)
    pg = lambda pts: Polygon([W(*p) for p in pts])
    rc = lambda u0, v0, u1, v1: pg([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    ring = Polygon(b['ring'], b['holes'])
    parts = [('tower', rc(-23.2, 4.2, -12.5, 34), 12.6),
             ('west', rc(-37, -27, -23.2, 23.9), 10.4),
             ('north', rc(-12.5, 12.0, 9.3, 25), 10.45),
             ('mid', rc(-18, -8, 2.4, 4.2), 10.35),
             ('hall', pg([(15.6, -28), (36, -28), (36, 17.8), (15.6, 17.8), (15.6, 10), (9.4, -3), (14.4, -16)]), 10.85),
             ('porch', rc(-19.8, -21, -1.0, -15.9), 4.4),
             ('annex', rc(15.6, 17.8, 36, 28), 8.45),
             ('low', rc(-40, -40, 40, 40), 8.65)]
    zones, used = [], None
    for name, g, h in parts:
        g = g.intersection(ring)
        for p in clean(g if used is None else g.difference(used)):
            zones.append((name, p, h))
        used = g if used is None else used.union(g)
    ents = [(W(-10.5, -20.1), 12.0, 'WORCESTER'), (W(34.8, -5.0), 8.0, 'WORCESTER'), (W(-35.1, 2.0), 6.0, '')]
    docks = [(W(-37.0, -14.0), 9.0)]

    def facade(f, zone, z0, z1, ground):
        L = f.L
        side = side_of(f, ang)
        if zone == 'porch':
            if not ground:
                f.wall(0, L, z0, z1, CONC, 'concrete')
                return
            es = here(f, ents[:1])
            e = min(f.g(es[0][0], 1.0) + .04, .15) if es else 0
            ops = []
            for a, bb in bays(.3, L - .3, 2.4):
                lo = max(f.gmax(a, bb) + .15, DC.BOT + .5)
                if es and abs((a + bb) / 2 - es[0][0]) < 3.4:
                    lo = max(lo, e + 3.9)
                if 3.3 - lo > 1.0:
                    ops.append(O(a + .1, bb - .1, lo, 3.3, .5, 2, tuple(z for z in (-.5, 2.45) if lo + .3 < z), GLASS2))
            f.wall(0, L, z0, 3.6, BRICKD, 'brick', ops)
            f.wall(0, L, 3.6, z1, CONC, 'concrete')
            if es:
                x = es[0][0]
                for dx in (-1.3, 1.3):
                    doors(f, x + dx, e, 2)
                apron(f, x, 9.0, e, 2.2)
                zc = e + 3.3
                f.box(x - 6.5, x + 6.5, 0, 2.6, zc, zc + .22, CONCD, skip='')
                f.box(x - 6.5, x + 6.5, 2.35, 2.6, zc + .22, zc + 1.0, '#4a4540', 'metal_panel', '')
                letters(f, 'WORCESTER', x, zc + .36, .48, 2.6)
                if not lod:
                    for xx in (x - 6.2, x - 2.9, x + 2.9, x + 6.2):
                        f.m.tube((xx, -2.35, f.g(xx, 2.35) - .3), (xx, -2.35, zc), .09, n=8, slot='metal', color=ALU, caps=False)
                    lamp(f, x - 3.0, e + 2.2)
                    lamp(f, x + 3.0, e + 2.2)
                    for xx in (x - 4.8, x + 4.8):
                        planter(f, xx, 3.4)
                    for xx in (x - 2.0, x + 2.0):
                        bollard(f, xx, 5.0)
            return
        es = here(f, ents) if ground else []
        ds = here(f, docks) if ground else []
        cuts = [(x - w / 2 - .3, x + w / 2 + .3) for x, w, _ in es + ds]
        col = BRICK if zone != 'tower' else BRICK2
        ops = []
        piers = []
        extra = []
        pil = []
        service = (side == 'N' and zone in ('annex', 'north', 'tower'))
        for a, bb in (spans(L, cuts, 1.1) if L > 3.6 else []):
            for i, (xa, xb) in enumerate(bays(a, bb, 3.4 if zone != 'tower' else 2.8)):
                if xb - xa < 2.2:
                    continue
                c = (xa + xb) / 2
                gm = f.gmax(xa, xb) if ground else z0
                gl = f.g(c) if ground else 0
                if i % 2 == 0 and i:
                    pil.append(xa)
                if ground and gl < -2.6:                              # the lower storey the hill exposes
                    ops.append(O(c - .95, c + .95, gl + .8, gl + 2.3, .28, 3, (), GLASS))
                if zone == 'hall':
                    if z0 < 1 and 2.9 - max(.8, gm + .35) > .8:
                        ops.append(O(c - .9, c + .9, max(.8, gm + .35), 2.9, .28, 2, (), GLASS))
                    lo = max(z0 + .5, 4.4, gm + .35)
                    if z1 - 1.3 - lo > 1.2:
                        ops.append(O(xa + .5, xb - .5, lo, z1 - 1.3, .4, 3,
                                     tuple(z for z in (lo + 1.1, z1 - 2.1) if lo + .4 < z < z1 - 1.7), GLASS2))
                    piers.append(xa)
                    piers.append(xb)
                elif zone == 'tower':
                    for za in (1.0, 4.6, 8.2):
                        if za >= max(z0 + .6, gm + .35) and za + 2.4 < z1:
                            ops.append(O(c - .5, c + .5, za, za + 2.3, .28, 1, (za + 1.6,), GLASS))
                else:
                    if service and z0 < 1:
                        extra.append((i % 3, c, f.g(c)))
                    elif z0 < 1 and 2.8 - max(1.0, gm + .35) > .8:
                        ops.append(O(c - .95, c + .95, max(1.0, gm + .35), 2.8, .25, 3, (), GLASS))
                    za = 4.9
                    if za >= max(z0 + .5, gm + .35) and za + 2.0 < z1:
                        ops.append(O(c - .95, c + .95, za, za + 2.1, .25, 3, (za + 1.45,), GLASS))
        f.wall(0, L, z0, z1, col, 'brick', ops)
        if not lod:
            SEQ[0] += 1
            jit = SEQ[0] % 5 * .009
            if z0 < 1:
                for a, bb in spans(L, [(x - w / 2, x + w / 2) for x, w, _ in es], 0):
                    for xa, xb in bays(a, bb, 3.0):
                        gl = f.g((xa + xb) / 2)
                        f.box(xa, xb, 0, .09, DC.BOT, gl + .45 + jit, CONCD, 'concrete', 'blr')
                    if z1 > 6 and f.gmax(a, bb) < 3.4:
                        f.box(a, bb, 0, .12, 3.6 + jit, 3.95 + jit, '#bdb5a4', 'concrete', 'blr')
            if L > 1:
                f.box(0, L, 0, .1, z1 - .75, z1 - .4, '#bdb5a4', 'concrete', 'blr')
            if zone != 'hall':
                for x in pil:                                         # brick pilasters break the long walls
                    f.box(x - .32, x + .32, 0, .22, max(z0, f.g(x) + .4) if ground else z0, z1 - .75, BRICK2, 'brick', 'bd')
            if zone == 'hall' and L > 5:
                for x in sorted(set(round(p, 2) for p in piers)):
                    foot = max(z0, 3.95, f.g(x) if ground else z0)
                    f.box(x - .28, x + .28, 0, .34, foot, z1 - .75, BRICK3, 'brick', 'bd')
                    f.box(x - .34, x + .34, 0, .4, z1 - .77, z1 - .38, '#bdb5a4', 'concrete', 'b')
            for k, c, g in extra:
                if k == 0:
                    louvre(f, c - 1.1, c + 1.1, g + .7, g + 2.7)
                elif k == 1:
                    doors(f, c, g + .03, 1, 0, 1.0, False)
                    f.box(c - .9, c + .9, 0, 1.0, g + 2.6, g + 2.75, CONCD)
                    f.box(c - .9, c + .9, 0, 1.0, DC.BOT, g + .03, CONC2)
                    lamp(f, c + .85, g + 2.0)
                else:
                    pipe(f, c, g, min(z1 - .8, 8.0))
                    f.piece('gas_meter', c + 1.0, g, 0)
            if side == 'W' and zone == 'west' and ground and L > 12:
                for x in (.6, L - .6, L * .36):
                    pipe(f, x, f.g(x), z1 - .8)
        for x, w, it in es:
            entrance(f, x, w - 1.0 if it[2] else w - 1.6, it[2] or 'DINING', min(z1, f.g(x, 1.2) + 7.5), 'sw')
        for x, w, it in ds:
            dock(f, x - w / 2, x + w / 2)

    massing(m, pieces, lod, zones, facade, roofcol=('#77756f', 'roof_membrane'))
    for name, p, h in zones:
        if name != 'porch':
            for Q in coping_rings(p):
                band(m, Q, h - .28, h + .3, .14, .28, '#bab2a1', 'concrete', '#c8c2b3', roofz=h, lod=lod)
    size = {'rtu_large': (5.5, 2.2, 2.0), 'rtu_small': (2.2, 1.4, 1.2), 'exhaust_fan': (.9, .9, .9),
            'penthouse': (6.0, 4.0, 3.0)}
    units = [('rtu_large', 25, -12, 10.85, 1), ('rtu_large', 25, 4, 10.85, 1), ('rtu_small', 29, 13, 10.85, 0),
             ('exhaust_fan', 20, -18, 10.85, 0), ('exhaust_fan', 20, 10, 10.85, 0), ('rtu_small', -8, 1, 10.35, 0),
             ('rtu_small', -3, -3, 10.35, 0), ('rtu_large', -29, -10, 10.4, 1), ('rtu_small', -29, 8, 10.4, 0),
             ('exhaust_fan', -27, 18, 10.4, 0), ('rtu_small', -2, 18, 10.45, 0), ('rtu_small', -17.8, 25, 12.6, 0),
             ('exhaust_fan', -18, 14, 12.6, 0), ('exhaust_fan', -8, -12, 8.65, 0), ('exhaust_fan', 5, 7, 8.65, 0),
             ('rtu_small', 5, -12, 8.65, 0), ('rtu_small', 24, 22, 8.45, 0)]
    plant(m, pieces, lod, [(n, *W(u, v), z, ang + r * math.pi / 2, 1., size[n]) for n, u, v, z, r in units])
    if not lod:
        for k, (u, v, z) in enumerate(((-30, -18, 10.4), (-30, 2, 10.4), (26, -20, 10.85), (27, -3, 10.85), (-8, 18, 10.45),
                                       (-10, -4, 10.35), (-17.5, 20, 12.6))):
            roof_patch(m, *W(u, v), 5 + k % 3, 4 + k % 2 * 2, z, ang, ('#86827a', '#66645f', '#8d877b')[k % 3], .012 + .006 * k)
        duct(m, *W(30, -4), 10.85, 12, ang + math.pi / 2)
        duct(m, *W(-31, 0), 10.4, 11, ang + math.pi / 2)
        for u, v in ((-9, -33), (-3, -13), (6, -13)):
            skylight(m, *W(u, v if v > -20 else -12), 8.65, 4.0, 2.4, ang)
        for u in (20.5, 25.5, 30.5):
            skylight(m, *W(u, -7), 10.85, 3.2, 3.2, ang)
    x, y = W(-20.5, 8)
    m.tube((x, y, 12.6), (x, y, 13.5), .45, n=6 if lod else 12, slot='metal', color=METAL)


def build(b, lod, m, pieces):
    i = b['id']
    g = terrain.around(b['origin'], b['ring'])
    DC.set_ground(lambda x, y: g(x, y) - SEAT[i], [tuple(p) for p in b['ring']])
    if i == 'toa-10721':
        franklin(b, lod, m, pieces)
    elif i == 'toa-3522':
        worcester(b, lod, m, pieces)
    else:
        southwest(i, b, lod, m, pieces)
