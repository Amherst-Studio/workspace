"""Amity Place condominium, Amherst, built 1985: the long block with garages under its west side and terraces on the east (toa-9570).
MEASURED (scan/toa-9570.npz): turned 3.1 degrees; ridge 9.65 m on the south half and 9.05 m on the north, pitch 0.72; four cross gables to
the east (9.2 and 8.65 m) with low gabled entry porches in front of them; gable walls of the same four over the west wall; four chimneys;
the drive level on the west; terraces 1.9 m (south) and 1.28 m (north) in scan height. Terrace edges and stairs from the record.
FOUND (photographs of the same design in this complex, one of them a sister block with six garages; sources in out/research/toa-9570.md):
blue-grey clapboard, grey casings and corner boards, white sashes, red entry doors, window groups, entry porches with a square open corner,
concrete retaining walls under lattice fences, stairs with lattice sides, white garage doors, gable walls with a taller middle window.
INFERRED: eight garage doors and their places; the window pattern of the west wall; the steps at the north-west corner.
MADE UP: the windows of the two end walls, furniture, plants, machines and pipes.
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_west_condos_rows_common import *

NAME, IDS = 'cloud_west_condos_9570', ['toa-9570']
SEAT = {'toa-9570': -.1}

C = dict(wall='#6f7b8a', trim='#adb1b2', sash='#dcddd9', door='#8d3430', gdoor='#cbcecb', fence='#d3d5d2', roof='#5f6365')
CONC, FRAME = '#a29f93', '#8f9597'
W, XC, XP, TX = -4.6, 5.4, 6.8, 6.4                             # west wall, cross gable wall, porch front, terrace edge
K = .72
SPLIT = -.4
ZR = lambda y: 9.65 if y < SPLIT else 9.05
Z = lambda x, y: ZR(y)-K*abs(x)
GW = [(-23, -.22), (-16, -.24), (-8, -.3), (-2, -.82), (10, -.94), (16, -1.0), (22, -.8)]    # drive on the west
GE = [(-23, .4), (-12, .1), (0, -.15), (10, -.35), (22, -.5)]                                # ground file on the east, under the scan's
CROSS = [(-13.35, 9.2, 9.0), (-2.3, 9.2, 9.0), (8.65, 8.65, 8.3), (19.65, 8.65, 8.3)]     # centre y, ridge east, ridge west
HW = 2.05
# flat stretches between the cross pieces: y0, y1, wall x, terrace level, stair place
FLATS = [(-22.8, -15.4, 3.0, 1.9, -18.2), (-11.3, -4.35, 2.95, 1.9, -7.4), (-.25, 6.6, 2.7, 1.28, 3.9), (10.7, 17.6, 2.7, 1.28, 14.6)]

def poly3(m, pts, lod, slot='clapboard', color=None):
    m.poly(pts, slot, color or C['wall'])

def win3(x, s, z0, z1, w=.78, gap=.06, tall=0.):
    """Three windows side by side about s; the middle one taller by `tall`."""
    return [(s+i*(w+gap)-w/2, s+i*(w+gap)+w/2, z0, z1+(tall if i == 0 else 0)) for i in (-1, 0, 1)]

def west(m, lod):
    """The long wall over the drive: eight garage doors, one row of windows, four gable walls."""
    y_hi, y_lo = 21.7, -22.8
    S = lambda y: y_hi-y                                         # the wall runs from north to south
    doors = [-20.0+5.56*i for i in range(8)]
    G = lambda y: lerp(GW, y)
    holes = [(S(y)-1.55, S(y)+1.55, G(y)+.02, G(y)+2.22) for y in doors]
    top = [(0, Z(W, 21))]
    for cy, _, zd in sorted(CROSS, key=lambda c: -c[0]):
        if cy < SPLIT and top[-1][1] < 6: top += [(S(SPLIT)-.001, Z(W, 5)), (S(SPLIT)+.001, Z(W, -5))]
        z, ze = Z(W, cy), zd-K*1.7
        top += [(S(cy+1.7), z), (S(cy+1.7)+.001, ze), (S(cy), zd-.06), (S(cy-1.7)-.001, ze), (S(cy-1.7), z)]
    top += [(S(y_lo), Z(W, -20))]
    groups = []
    for cy, _, zd in CROSS:                                      # gable windows
        groups.append(win3(0, S(cy), zd-2.95, zd-1.75, .72, .08, .5))
    wins = []
    for i, y in enumerate(doors):
        t = 1.9 if y < -4 else 1.28
        z0, z1 = t+1.05, t+2.4; s = S(y)
        kind = i % 4
        if kind == 0: wins.append((s-.42, s+.42, z0, z1))
        elif kind == 1: groups.append([(s-.85, s-.04, z0, z1), (s+.04, s+.85, z0, z1)])
        elif kind == 2: groups.append(win3(0, s, z0, z1, .62, .07, .15))
        else: wins += [(s-1.2, s-.5, z0+.1, z1), (s+.5, s+1.2, z0+.1, z1)]
    F = wall(m, (W, y_hi), (W, y_lo), -1.75, top, C, lod, holes=holes, wins=wins, groups=groups, k=3)
    for i, y in enumerate(doors):
        s, z = S(y), G(y)+.02
        if lod:
            quad(F, s-1.55, s+1.55, z, z+2.2, .004, C['gdoor']); continue
        quad(F, s-1.55, s+1.55, z, z+2.2, -.12, C['gdoor'])
        F.poly([(s-1.55, 0, z), (s-1.55, .12, z), (s-1.55, .12, z+2.2), (s-1.55, 0, z+2.2)][::-1], 'paint', C['sash'])
        F.poly([(s+1.55, 0, z), (s+1.55, .12, z), (s+1.55, .12, z+2.2), (s+1.55, 0, z+2.2)], 'paint', C['sash'])
        F.poly([(s-1.55, 0, z+2.2), (s-1.55, .12, z+2.2), (s+1.55, .12, z+2.2), (s+1.55, 0, z+2.2)], 'paint', C['sash'])
        for j in range(4):
            bar(F, s-1.5, s+1.5, z+.05+j*.55, z+.51+j*.55, -.12, -.095, shade(C['gdoor'], .97))
        for a, b in ((s-1.67, s-1.55), (s+1.55, s+1.67)):
            bar(F, a, b, z, z+2.2, 0, .03, C['sash'])
        bar(F, s-1.69, s+1.69, z+2.2, z+2.35, 0, .045, C['sash'])
        bar(F, s-.09, s+.09, z+.9, z+.95, -.095, -.06, METAL, 'metal')
        if i % 2 == 0: lamp(F, s+2.3, z+2.0)
    if not lod:
        for cy, _, zd in CROSS:
            s = S(cy)
            bar(F, s-.24, s+.24, zd-.62, zd-.27, 0, .02, C['trim'])
            for j in range(3): quad(F, s-.19, s+.19, zd-.58+j*.09, zd-.54+j*.09, .027, C['sash'])
    done(m, F)
    for cy, _, zd in CROSS:
        ze = zd-K*1.7; zr = ZR(cy)
        xi = -(zr-ze)/K; xt = -(zr-zd)/K
        for e, flip in ((-1.7, False), (1.7, True)):             # cheeks
            P = [(W, cy+e, Z(W, cy)), (xi, cy+e, ze), (W, cy+e, ze)]
            poly3(m, P[::-1] if flip else P, lod)
        h = 1.95; zl = zd-K*h; xl = -(zr-zl)/K; xf = W-.28
        roof4(m, [(xf, cy, zd+.04), (xf, cy-h, zl+.04), (xl, cy-h, zl+.04), (xt, cy, zd+.04)], C, lod)
        roof4(m, [(xf, cy+h, zl+.04), (xf, cy, zd+.04), (xt, cy, zd+.04), (xl, cy+h, zl+.04)], C, lod)
        if not lod:
            for e in (-h, h):
                beam(m, (xf+.01, cy+e, zl-.06), (xf+.01, cy, zd-.06), .06, .18, C['trim'])
    if not lod:
        for y in (21.55, 16.14, -.62, -6.1, -22.65):
            beam(m, (W-.09, y, lerp(GW, y)+.1), (W-.09, y, Z(W, y)-.15), .08, .08, C['trim'], 'metal')
        for y, z in ((-17.2, 4.6), (10.58, 4.2)):            # outside lamps high on the wall
            m.box(W-.09, W, y-.14, y+.14, z, z+.12, 'metal', DARK, 'r')
            for e in (-.1, .1):
                m.tube((W-.09, y+e, z+.06), (W-.2, y+e, z-.03), .05, .06, 7, 'metal', DARK)
        for y in (-18.0, -5.0, 6.5, 15.0):
            x = -1.7
            m.tube((x, y, Z(x, y)-.05), (x, y, Z(x, y)+.3), .055, .055, 7, 'metal', DARK)
        m.box(W-.03, W, -22.8, -21.9, -1.0, lerp(GW, -22.3)+.02, 'concrete', CONC, 'rd')
        for y in (21.62, -22.72):
            m.box(W-.035, W+.09, *((y-.07, y+.035) if y > 0 else (y-.035, y+.07)), lerp(GW, y)-.1, Z(W, y)-.1, 'paint', C['trim'], 'd')

def ends(m, lod):
    for y, s in ((-22.8, 1), (21.7, -1)):
        e = 3.0 if y < 0 else 2.7
        p0, p1 = ((W, y), (e, y)) if s > 0 else ((e, y), (W, y))
        S = (lambda x: x-W) if s > 0 else (lambda x: e-x)
        T = sorted((S(x), Z(x, y)-.05) for x in (W, 0, e))
        g = lerp(GW, y); c = S(0); t = 1.9 if y < 0 else 1.28
        wins = [(S(-2.4)-.42, S(-2.4)+.42, t+1.05, t+2.4), (S(.9)-.42, S(.9)+.42, t+3.6, t+4.85)]
        F = wall(m, p0, p1, min(g, lerp(GE, y))-.7, T, C, lod, wins=wins, k=5)
        if not lod:
            zr = ZR(y)
            bar(F, c-.26, c+.26, zr-1.15, zr-.65, 0, .025, C['trim'])
            for j in range(5): quad(F, c-.2, c+.2, zr-1.1+j*.09, zr-1.05+j*.09, .032, C['sash'])
        done(m, F)

def main_roof(m, lod):
    for y0, y1, e, a, b in ((-23.1, SPLIT, 3.0, W, 3.0), (SPLIT, 22.0, 2.7, W, 2.7)):
        ym = (y0+y1)/2; zr = ZR(ym); xw, xe = W-.3, e+.3
        roof4(m, [(xw, y0, Z(xw, ym)), (0, y0, zr), (0, y1, zr), (xw, y1, Z(xw, ym))], C, lod)
        roof4(m, [(0, y0, zr), (xe, y0, Z(xe, ym)), (xe, y1, Z(xe, ym)), (0, y1, zr)], C, lod)
        if not lod:
            beam(m, (0, y0, zr+.02), (0, y1, zr+.02), .26, .07, shade(C['roof'], .88), 'roof_asphalt')
            beam(m, (xw-.07, y0, Z(xw, ym)-.12), (xw-.07, y1, Z(xw, ym)-.12), .12, .11, C['trim'], 'metal')
    if not lod:
        for y0, y1, x, _, _ in FLATS:
            yy = (y0+y1)/2
            beam(m, (x+.37, y0+.05, Z(x+.3, yy)-.12), (x+.37, y1-.05, Z(x+.3, yy)-.12), .12, .11, C['trim'], 'metal')
        for y, s in ((-22.8, -1), (21.7, 1)):
            e = 3.0 if y < 0 else 2.7
            for x in (W-.3, e+.3):
                beam(m, (x, y+s*.33, Z(x, y)-.07), (0, y+s*.33, ZR(y)-.07), .07, .18, C['trim'])
    # the step in the ridge
    yy = SPLIT+.03
    P = [(W, yy, Z(W, 5)), (0, yy, ZR(5)), (2.7, yy, Z(2.7, 5)), (2.7, yy, Z(2.7, -5)), (0, yy, ZR(-5)), (W, yy, Z(W, -5))]
    for a, b, c, d in ((P[0], P[1], P[4], P[5]), (P[1], P[2], P[3], P[4])):
        poly3(m, [b, a, d, c], lod)

def chimneys(m, lod):
    for y, top in ((-12.0, 10.4), (-1.45, 10.3), (10.0, 10.0), (21.0, 9.9)):
        x = -.65; z0 = Z(x-.55, y)-.15
        m.box(x-.55, x+.55, y-.38, y+.38, z0, top-.2, 'clapboard', C['wall'], 'du')
        if lod: continue
        for dx in (-.55, .55):
            for dy in (-.38, .38):
                m.box(x+dx-.06, x+dx+.06, y+dy-.06, y+dy+.06, z0, top-.2, 'clapboard', shade(C['wall'], 1.08), 'du')
        m.box(x-.64, x+.64, y-.47, y+.47, top-.199, top-.08, 'metal', '#6e716f')
        for dx in (-.25, .25):
            m.tube((x+dx, y, top-.1), (x+dx, y, top+.04), .11, .11, 8, 'metal', DARK)
    if lod: return
    for y in (-19.5, -8.0, 4.0, 14.0):
        x = 1.6
        m.tube((x, y, Z(x, y)-.05), (x, y, Z(x, y)+.32), .055, .055, 7, 'metal', DARK)

def flat_stretch(m, lod, i, y0, y1, x, t, ys):
    """East wall between two cross pieces, its terrace, fence and stair."""
    L = y1-y0; ym = (y0+y1)/2; g = lerp(GE, ym)
    up = [win3(0, L*.27, t+3.6, t+4.85, .74), win3(0, L*.73, t+3.6, t+4.85, .74)]
    low_ = [win3(0, L*.27, t+.95, t+2.3, .74)]
    d = L*.73
    side = [(d-1.3, d-.58, t+.95, t+2.3), (d+.58, d+1.3, t+.95, t+2.3)]
    F = wall(m, (x, y0), (x, y1), g-.7, Z(x, ym), C, lod, groups=up+low_, wins=side, holes=[(d-.46, d+.46, t+.08, t+2.18)], k=i*5)
    door(F, d, t+.08, C, lod, storm=True)
    if not lod:
        lamp(F, d+1.55, t+1.9)
    done(m, F)
    # terrace: floor, retaining wall, fence, stair
    if i == 0:                                                   # the open south end
        m.box(x, TX-.221, y0, y0+.22, g-.6, t-.201, 'concrete', CONC, 'du')
        lattice(m, (x+.1, y0+.1), (TX-.25, y0+.1), t+.1, 1.12, C['fence'], lod, 2.4)
    m.box(x, TX-.22, y0, y1, t-.2, t+.004*i, 'brick', '#8b8078', 'dl')
    m.box(TX-.22, TX, y0, y1, g-.55, t+.06, 'concrete', CONC, 'd')
    s0, s1 = ys-1.0, ys+.9
    for a, b in ((y0+.06, s0), (s1, y1-.06)):
        if b-a > .5:
            lattice(m, (TX-.11, a), (TX-.11, b), t+.1, 1.12, C['fence'], lod, 2.4)
            if not lod:
                n_ = max(1, round((b-a)/2.4))
                for k in range(n_+1):
                    yy = a+(b-a)*k/n_
                    m.box(TX-.175, TX-.045, yy-.065, yy+.065, t+.05, t+1.36, 'paint', FRAME, 'd')
                    m.box(TX-.19, TX-.03, yy-.08, yy+.08, t+1.361, t+1.42, 'paint', C['fence'], 'd')
                beam(m, (TX-.11, a, t+1.25), (TX-.11, b, t+1.25), .1, .07, FRAME)
    if not lod:
        for k in range(int(L//1.25)):
            yy = y0+.6+1.25*k
            m.box(TX, TX+.006, yy, yy+.025, g-.3, t, 'concrete', shade(CONC, .8), 'ld')
    n = 1 if lod else max(3, round((t-g)/.18))
    r = (t-g)/n
    for j in range(n):                                           # steps rising northward beside the wall
        a = s0+(s1-s0)*j/n
        m.box(TX+.02, TX+1.0, a, s1, g-.45+(0 if j == 0 else .45+r*j), g+r*(j+1), 'paint', '#777f84', 'd' if j == 0 else '')
    if not lod:
        xx = TX+1.04
        top = lambda a: t+1.05 if a >= s1-.5 else g+1.05+(t-g)*(a-s0)/(s1-.5-s0)
        for a in (s0, (s0+s1-.5)/2, s1-.5, s1):
            m.box(xx-.04, xx+.05, a-.045, a+.045, g-.3, top(a), 'paint', FRAME, 'd')
        for a, b in ((s0, s1-.5), (s1-.5, s1)):
            beam(m, (xx+.005, a, top(a)-.03), (xx+.005, b, top(b)-.03), .1, .08, FRAME)
        beam(m, (xx+.005, s0, g+.12), (xx+.005, s1, g+.12), .07, .08, FRAME)
        for d in (1, -1):                                        # crossed laths
            for k in range(-14, 30):
                c = s0+k*.24
                pts = [c+d*(v/40*3.0) for v in range(41)]
                inside = [(a, g+.14+v/40*3.0) for v, a in enumerate(pts) if s0 <= a <= s1 and g+.14+v/40*3.0 <= top(a)-.05]
                if len(inside) > 1:
                    (a, za), (b, zb) = inside[0], inside[-1]
                    beam(m, (xx+.009*d, a, za), (xx+.009*d, b, zb), .008, .035, C['fence'])
        m.box(TX+.05, TX+1.0, s0-.9, s0-.02, g-.4, g+.03, 'brick', '#8b8078', 'd')
        # furniture, machine, plants
        px, py = (x+TX)/2+.2, y0+1.9+(.4 if i % 2 else 0)
        m.tube((px, py, t), (px, py, t+.72), .04, .04, 7, 'metal', DARK)
        m.lathe([(0, t+.72), (.45, t+.72), (.45, t+.75), (0, t+.75)], 10, (px, py), 'metal', '#5d6466', False)
        for s in (-.75, .75):
            col = ('#6b7a6a', '#8a8d8f', '#7b5a4a', '#59707d')[i]
            m.box(px-.25, px+.25, py+s-.25, py+s+.25, t+.4, t+.46, 'wood', col)
            m.box(px-.25, px+.25, py+s+(.19 if s > 0 else -.25), py+s+(.25 if s > 0 else -.19), t+.461, t+.92, 'wood', col)
            for dx in (-.2, .2):
                for dy in (-.2, .2):
                    m.box(px+dx-.025, px+dx+.025, py+s+dy-.025, py+s+dy+.025, t, t+.399, 'wood', DARK, 'du')
        pot(m, x+.45, y0+L*.73+(.75 if i % 2 else -.75), t, i)
        for j, yy in enumerate((y0+.7, y0+1.9, y1-1.0, y1-2.3)):
            if s0-.5 < yy < s1+.5: continue
            shrub(m, TX+.55, yy, lerp(GE, yy), .34+.08*((i+j) % 3), ('#4f6440', '#5d6e45', '#6d5c4e')[(i+j) % 3])

def cross_piece(m, lod, i, cy, zc):
    """The two-storey cross gable with its entry porch."""
    t = 1.9 if cy < -1 else 1.28
    if i == 2: t = 1.28
    g = lerp(GE, cy); x = 3.0 if cy < -5 else 2.7
    ze = zc-K*HW; y0, y1 = cy-HW, cy+HW
    for a, p0, p1 in ((y0, (x, y0), (XC, y0)), (y1, (XC, y1), (x, y1))):
        L = XC-x
        wins = [(L/2-.42, L/2+.42, t+3.6, t+4.85), (L/2-.42, L/2+.42, t+.95, t+2.3)]
        done(m, wall(m, p0, p1, g-.7, ze, C, lod, wins=wins, k=i*3+1))
    # gable wall
    up = win3(0, HW, t+4.3, t+5.35, .76, .08, .42)
    F = wall(m, (XC, y0), (XC, y1), g-.7, [(0, ze), (HW, zc-.06), (2*HW, ze)], C, lod, groups=[up],
             holes=[(.75, 1.67, t+.08, t+2.18), (2.55, 3.47, t+.08, t+2.18)], k=i*7)
    door(F, 1.21, t+.08, C, lod, storm=True)
    door(F, 3.01, t+.08, C, lod, storm=False)
    if not lod:
        lamp(F, 2.1, t+1.95)
        bar(F, HW-.25, HW+.25, zc-.85, zc-.45, 0, .02, C['trim'])
        for j in range(3): quad(F, HW-.2, HW+.2, zc-.8+j*.1, zc-.76+j*.1, .027, C['sash'])
        bar(F, 1.95, 2.22, t+1.0, t+1.55, 0, .12, '#c5c6c0', 'metal')
    done(m, F)
    h = HW+.22; zl = zc-K*h; zr = ZR(cy)
    xl = (zr-zl)/K; xt = (zr-zc)/K; xf = XC+.28
    roof4(m, [(xf, cy, zc+.04), (xf, cy+h, zl+.04), (xl, cy+h, zl+.04), (xt, cy, zc+.04)], C, lod)
    roof4(m, [(xf, cy-h, zl+.04), (xf, cy, zc+.04), (xt, cy, zc+.04), (xl, cy-h, zl+.04)], C, lod)
    if not lod:
        for e in (-h, h):
            beam(m, (xf-.01, cy+e, zl-.06), (xf-.01, cy, zc-.06), .06, .18, C['trim'])
        for yy in (y0+.04, y1-.04):
            m.box(XC-.09, XC+.035, yy-.06, yy+.06, t-.1, ze-.1, 'paint', C['trim'], 'd')
    # porch: a gabled box with a square opening in front, on a concrete base
    a, b, top, peak = cy-2.0, cy+2.0, t+2.75, t+4.05
    m.box(XC, XP, a, b, g-.6, t, 'concrete', CONC, 'dl')
    op = (.5, 2.35, t+1.0, t+2.35)
    F = wall(m, (XP, a), (XP, b), t, [(0, top), (2.0, peak-.05), (4.0, top)], C, lod, holes=[op], k=i)
    if lod:
        quad(F, *op, .004, '#3a3f49')
    else:
        for u, v, c, e in ((op[0]-.1, op[0], op[2], op[3]), (op[1], op[1]+.1, op[2], op[3]), (op[0]-.1, op[1]+.1, op[3], op[3]+.12),
                           (op[0]-.1, op[1]+.1, op[2]-.12, op[2])):
            bar(F, u, v, c, e, -.1, .03, C['trim'], 'paint', '')
    done(m, F)
    done(m, wall(m, (XP, b), (XC, b), t, top, C, lod))
    done(m, wall(m, (XC, a), (XP, a), t, top, C, lod))
    if not lod:                                                  # what shows through the opening
        inner = shade(C['wall'], .9)
        poly3(m, [(XC, a+.02, t), (XC, a+.02, top), (XP-.02, a+.02, top), (XP-.02, a+.02, t)], lod, color=inner)
        poly3(m, [(XC, b-.02, t), (XC, b-.02, top), (XP-.02, b-.02, top), (XP-.02, b-.02, t)][::-1], lod, color=inner)
        m.poly([(XC, a, top-.02), (XC, b, top-.02), (XP, b, top-.02), (XP, a, top-.02)], 'paint', C['trim'])
        m.poly([(XC, a, t+.01), (XP, a, t+.01), (XP, b, t+.01), (XC, b, t+.01)], 'wood', '#777f84')
        rest = [(XP-.02, a, t), (XP-.02, a+op[0], t), (XP-.02, a+op[0], top), (XP-.02, a, top)]
        for u0, u1, v0, v1 in ((0, op[0], 0, 2.75), (op[1], 4.0, 0, 2.75), (op[0], op[1], 0, 1.0), (op[0], op[1], 2.35, 2.75)):
            poly3(m, [(XP-.02, a+u0, t+v0), (XP-.02, a+u0, t+v1), (XP-.02, a+u1, t+v1), (XP-.02, a+u1, t+v0)], lod, color=inner)
    ql = top-(peak-top)/2.0*.25
    roof4(m, [(XC+.01, cy, peak+.04), (XP+.3, cy, peak+.04), (XP+.3, b+.25, ql+.04), (XC+.01, b+.25, ql+.04)], C, lod)
    roof4(m, [(XC+.01, a-.25, ql+.04), (XP+.3, a-.25, ql+.04), (XP+.3, cy, peak+.04), (XC+.01, cy, peak+.04)], C, lod)
    if not lod:
        for e in (a-.25, b+.25):
            beam(m, (XP+.29, e, ql-.05), (XP+.29, cy, peak-.05), .06, .16, C['trim'])
        for yy in (a+.05, b-.05):
            m.box(XP-.09, XP+.035, yy-.06, yy+.06, t-.1, top-.05, 'paint', C['trim'], 'd')
        for j, yy in enumerate((cy-1.2, cy+.1)):                 # machines at the foot of the base
            zz = lerp(GE, yy)
            m.box(XP+.12, XP+.85, yy-.36, yy+.36, zz+.08, zz+.85-.1*j, 'metal', '#a2a7a6', 'd')
            m.box(XP+.08, XP+.9, yy-.4, yy+.4, zz-.3, zz+.078, 'concrete', STEPC, 'd')
        shrub(m, XP+.45, cy+1.35, lerp(GE, cy), .5, '#4f6440')

def north_steps(m, lod):
    x0, x1 = -6.3, -4.75
    n = 1 if lod else 5
    for j in range(n):
        d = 2.6*(1-j/n)
        m.box(x0, x1, 21.75, 21.75+d, -1.2 if j == 0 else -.8+.8*j/n, -.8+.8*(j+1)/n, 'concrete', STEPC, 'd' if j == 0 else '')
    if not lod:
        beam(m, (x0+.05, 21.8, .95), (x0+.05, 24.3, .15), .05, .06, DARK, 'metal')
        for y, z in ((21.85, 0), (23.1, -.4), (24.28, -.65)):
            m.box(x0+.03, x0+.07, y-.02, y+.02, z-.2, z+.95-.0, 'metal', DARK)

def build(b, lod, m, pieces):
    r = Mesh()
    west(r, lod); ends(r, lod); main_roof(r, lod); chimneys(r, lod); north_steps(r, lod)
    for i, f in enumerate(FLATS): flat_stretch(r, lod, i, *f)
    for i, (cy, zc, _) in enumerate(CROSS): cross_piece(r, lod, i, cy, zc)
    turned(m, r, 3.14)
