"""Shared by the cloud_east_apartments_block_*.py files (not a landmark itself): one row of the Echo Hill townhouse condominiums.
What is known about the family and what is invented: out/research/east-apartments-family.md.

A row is drawn in its own frame: u along the row, v across it, and the YARD (deck and carport) side is always +v, so the
entrance side is -v. z=0 is the main floor, which is the grade on the entrance side; the ground is a storey lower on the yard side.

row(m, b, lod, p) draws one row. p (all metres, in the row's frame, measured per block):
  angle   degrees: turns the frame so that u runs along the row and +v is the yard side
  cuts    u of the unit boundaries, both end walls included (n units -> n+1 numbers)
  step    per unit (dv, dz): this unit's shift toward the yard and up (roof steps of the scan)
  front, back   v of the entrance wall and of the yard wall of the house, unshifted
  ridge   (z, v) of the ridge, unshifted;  pitch  metres of rise per metre
  yard    v of the outer edge of the decks;  deck  z of the deck floor;  screen  z of the top of the walls between decks
  seat, ground  how far the game raises the model, and the rows of scan/ground-east-apartments.txt for this record
  brick   wall colour of each unit (list);  door  leaf colour of each unit;  first  0 or 1: which way the pairs are mirrored
  pier    height of the brick chimney piers above the entrance wall
  style   optional whole number: shifts which doors have a plain storm panel and a mail box, so blocks differ
  vents   [(u, v)] pipes on the roof;  stack  [u] brick chimneys on the ridge
  ends    openings on the two end walls: (west, east), each a list of (v, z0, width, height)
  open    which end walls to draw (west, east); False where a link or another row joins
  floor   optional: z of the main floor where the scan's zero is not the door-side grade (default 0). Moves the doors, the windows of
          both long sides above the basement and the meter boxes; ridge, deck, screen and the end-wall openings stay absolute
  narrow  optional: True for houses about 5 m wide; the yard-side openings are then drawn closer together and narrower
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_common import *

NAME, IDS = 'cloud_east_apartments_common', []

BRICK = '#7c4537'; BRICK2 = '#734034'; DARK = '#45291f'; SILL = '#5e2e27'
TRIM = '#453b35'; SASH = '#6f665d'; PANEL = '#6c645c'; WHITE = '#e3e1da'; ROOF = '#5f6263'; CAP = '#a4a7a5'
CONC = '#aaa69c'; DECK = '#7d7466'; WOOD = '#6a5444'; SOFFIT = '#5a514a'; SHADE = '#4a2a25'
OV = .24                                          # eave overhang

def bwall(f, L, z0, z1, color, ops=(), lod=0):
    """wall() of old_campus_common, without its darker band below .55 m (here the walls go a storey below z=0)."""
    t = Mesh(); up = 8
    wall(t, L, z0 + up, z1 + up, color, [dict(o, z0=o['z0'] + up, z1=o['z1'] + up) for o in ops], lod, 'brick')
    f.add(t, at=(0, 0, -up))

def win(x, w, z0, z1, **k):
    return W(x, w, z0, z1, bars=(1, 0), frame=SASH, depth=.13, sill=False, head=None, **k)

def brickwork(f, o, lod):
    """Brick sill and soldier course of one window."""
    if lod: return
    bx(f, o['x0'] - .06, o['x1'] + .06, 0, .055, o['z0'] - .09, o['z0'], SILL, 'brick')
    bx(f, o['x0'] - .08, o['x1'] + .08, 0, .012, o['z1'], o['z1'] + .2, DARK, 'brick')

def sash(f, x0, x1, z0, z1, d):
    """Two casements in the plane d metres behind the wall face."""
    q(f, x0, x1, z0, z1, -d, GLASS, 'glass')
    e = -d + .025
    for a, b_ in ((x0, x0 + .07), ((x0 + x1) / 2 - .045, (x0 + x1) / 2 + .045), (x1 - .07, x1)): q(f, a, b_, z0, z1, e, SASH, 'wood')
    for a, b_ in ((x0 + .07, (x0 + x1) / 2 - .045), ((x0 + x1) / 2 + .045, x1 - .07)):
        q(f, a, b_, z0, z0 + .09, e, SASH, 'wood'); q(f, a, b_, z1 - .08, z1, e, SASH, 'wood')

def reveal(f, x0, x1, z0, z1, d, color, slot='brick'):
    """The four inner faces of a hole d deep."""
    f.poly([(x0, 0, z0), (x0, d, z0), (x0, d, z1), (x0, 0, z1)][::-1], slot, color)
    f.poly([(x1, 0, z0), (x1, d, z0), (x1, d, z1), (x1, 0, z1)], slot, color)
    f.poly([(x0, d, z1), (x1, d, z1), (x1, 0, z1), (x0, 0, z1)], slot, color)
    f.poly([(x0, 0, z0), (x1, 0, z0), (x1, d, z0), (x0, d, z0)], 'concrete', CONC)

def entry(f, cx, zg, door, brick, left, lod, style=0):
    """The recessed front door under a flat (segmental) brick arch; the hole (cx-.66..cx+.66, zg..zg+2.45) is already in the wall."""
    x0, x1, zs, zt = cx - .66, cx + .66, zg + 2.17, zg + 2.45
    n = 8; arc_ = [(x0 + (x1 - x0) * i / n, zs + (zt - .001 - zs) * (1 - (2 * i / n - 1) ** 2)) for i in range(n + 1)]
    if lod:
        q(f, x0, x1, zg, zs, .02, SHADE); q(f, cx - .2, cx + .46, zg, zg + 2.1, .03, door, 'wood'); return
    for (a, za), (b_, zb) in zip(arc_, arc_[1:]):
        f.poly([(a, 0, za), (b_, 0, zb), (b_, 0, zt), (a, 0, zt)], 'brick', brick)
        f.poly([(a, .5, za), (b_, .5, zb), (b_, 0, zb), (a, 0, za)], 'brick', SILL)
        f.poly([(a, -.012, za), (b_, -.012, zb), (b_, -.012, zb + .22), (a, -.012, za + .22)], 'brick', DARK)
    f.poly([(x0, 0, zg), (x0, .5, zg), (x0, .5, zs), (x0, 0, zs)][::-1], 'brick', SHADE)
    f.poly([(x1, 0, zg), (x1, .5, zg), (x1, .5, zs), (x1, 0, zs)], 'brick', SHADE)
    f.poly([(x0, 0, zg), (x1, 0, zg), (x1, .5, zg), (x0, .5, zg)], 'concrete', CONC)
    q(f, x0, x1, zg, zt, -.5, TRIM, 'wood')                                    # dark back wall of the porch
    s = 1 if left else -1                                                      # the door is toward the pier side
    dx = cx + s * .14; a, b_ = dx - .47, dx + .47
    q(f, a - .07, b_ + .07, zg + .02, zg + 2.2, -.485, WHITE, 'wood')
    q(f, a, b_, zg + .03, zg + 2.13, -.47, door, 'wood')
    q(f, a + .14, b_ - .14, zg + 1.05, zg + 1.95, -.455, GLASS2, 'glass')      # storm door: glass above, crossed panel below
    if style % 3 == 2:                                                         # some storm doors have a plain panel instead
        q(f, a + .13, b_ - .13, zg + .2, zg + .85, -.447, shade(door, .9), 'wood')
    for u0, u1 in (() if style % 3 == 2 else (((a + .13, zg + .2), (b_ - .13, zg + .85)), ((b_ - .13, zg + .2), (a + .13, zg + .85)))):
        ex, ez = u1[0] - u0[0], u1[1] - u0[1]; l = math.hypot(ex, ez); px, pz = -ez / l * .025, ex / l * .025
        P = [(u0[0] - px, u0[1] - pz), (u1[0] - px, u1[1] - pz), (u1[0] + px, u1[1] + pz), (u0[0] + px, u0[1] + pz)]
        f.poly([(x, .45 if ex > 0 else .447, z) for x, z in P], 'wood', shade(door, .9))
    bx(f, (b_ - .1) if left else (a + .06), (b_ - .06) if left else (a + .1), -.47, -.42, zg + .95, zg + 1.12, '#b09a5e', 'metal')
    sx = cx - s * .52
    q(f, sx - .09, sx + .09, zg + .25, zg + 2.05, -.48, GLASS, 'glass')        # narrow sidelight
    bx(f, x0 - .08, x1 + .08, 0, .42, zg - .14, zg - .005, CONC, 'concrete')      # step
    bx(f, x1 + .12, x1 + .24, 0, .1, zg + 1.62, zg + 1.92, IRON, 'metal')         # lamp
    q(f, x1 + .14, x1 + .22, zg + 1.66, zg + 1.86, .105, '#f1e3ae', 'lit_glass')
    if style % 2 == 0: bx(f, x0 - .42, x0 - .14, 0, .1, zg + 1.15, zg + 1.42, IRON if style % 4 else '#6b5a3a', 'metal')   # mail box

def front_unit(f, L, left, zg, low, top, brick, door, lod, style, fl=0):
    """One house on the entrance side: arched door with a window over it, and the tall two-storey window bay."""
    dc = 1.55 if left else L - 1.55; bc = L - 1.45 if left else 1.45
    bw = 1.14; z0, z1, z2, z3 = .82 + fl, 2.18 + fl, 3.28 + fl, 5.17 + fl
    over = win(dc, 1.08, 3.55 + fl, 5.17 + fl)
    hole_d = dict(x0=dc - .66, x1=dc + .66, z0=zg, z1=zg + 2.45)
    hole_b = dict(x0=bc - bw / 2, x1=bc + bw / 2, z0=z0, z1=z3)
    # wall around the two special holes: split the width so that wall() handles the plain window only
    cuts = sorted([hole_d, hole_b], key=lambda h: h['x0']); x = 0
    for h in cuts + [None]:
        e = h['x0'] if h else L
        if e - x > .01: q(f, x, e, low, top, 0, brick)
        if h is None: break
        if h is hole_b: q(f, h['x0'], h['x1'], low, z0, 0, brick); q(f, h['x0'], h['x1'], z3, top, 0, brick)
        else:
            t = Mesh(); bwall(t, h['x1'] - h['x0'], zg + 2.45, top, brick, [dict(over, x0=over['x0'] - h['x0'], x1=over['x1'] - h['x0'])], lod)
            f.add(t, at=(h['x0'], 0, 0))
            q(f, h['x0'], h['x1'], low, zg, 0, brick)
        x = h['x1']
    brickwork(f, over, lod)
    entry(f, dc, zg, door, brick, left, lod, style)
    a, b_ = hole_b['x0'], hole_b['x1']
    if lod:
        q(f, a, b_, z0, z1, .02, GLASS, 'glass'); q(f, a, b_, z1, z2, .02, PANEL, 'wood'); q(f, a, b_, z2, z3, .02, GLASS, 'glass'); return
    reveal(f, a, b_, z0, z3, .13, SHADE)
    sash(f, a, b_, z0, z1, .13)
    bx(f, a + .006, b_ - .006, -.13, -.07, z1, z2, PANEL, 'wood')
    for x in (a + .02, (a + b_) / 2 - .03, b_ - .08): bx(f, x, x + .06, -.07, -.05, z1 + .08, z2 - .08, SASH, 'wood')
    sash(f, a, b_, z2, z3, .13)
    bx(f, a - .06, b_ + .06, 0, .055, z0 - .09, z0, SILL, 'brick')
    bx(f, a - .08, b_ + .08, 0, .012, z3, z3 + .2, DARK, 'brick')

def back_unit(f, L, left, zb, low, top, deck, brick, lod, fl=0, k=1):
    """The yard side of one house: walk-out door and window under the deck, sliding door on the deck, bedroom windows above."""
    X = (lambda x: x * k) if left else (lambda x: L - x * k)
    ops = [win(X(1.75), 2.3 * k, deck + .03, deck + 2.12), win(X(4.55), 1.2 * k, deck + .95, deck + 2.12),
           win(X(1.7), 1.55 * k, 3.6 + fl, 5.05 + fl), win(X(4.55), 1.15 * k, 3.6 + fl, 5.05 + fl)]
    ground = [win(X(4.4), 1.2 * k, zb + 1.0, zb + 2.0)]
    door = W(X(1.3), .98, zb + .06, zb + 2.12, door=True, frame=SASH, leaf=TRIM, depth=.16)
    bwall(f, L, low, top, brick, ops + ground + [door], lod)
    if lod: return
    for o in ops[1:] + ground: brickwork(f, o, lod)
    o = ops[0]; bx(f, o['x0'] - .08, o['x1'] + .08, 0, .012, o['z1'], o['z1'] + .2, DARK, 'brick')

def profile(p, i):
    """-> ridge v, ridge z, front wall v, back wall v of unit i."""
    dv, dz = p['step'][i]
    return p['ridge'][1] + dv, p['ridge'][0] + dz, p['front'] + dv, p['back'] + dv

def height(p, i):
    vm, zr, _, _ = profile(p, i)
    return lambda v: zr - p['pitch'] * abs(v - vm)

def quadx(m, x, pts, facing, slot, color):
    """Polygon in the plane u=x; pts (v,z) counter-clockwise seen from +u."""
    P = [(x, v, z) for v, z in pts]
    m.poly(P if facing > 0 else P[::-1], slot, color)

def infill(m, x, p, i, j, color):
    """The brick between two neighbouring roofs that stand at different places (party wall at a roof step)."""
    A, B = height(p, i), height(p, j); a, b = profile(p, i), profile(p, j)
    v0 = min(a[2], b[2]) - .02; v1 = max(a[3], b[3]) + .02
    V = sorted({v0, v1, *[t for t in (a[0], b[0]) if v0 < t < v1]})
    for s, e in list(zip(V, V[1:])):
        if (A(s) - B(s)) * (A(e) - B(e)) < -1e-9:
            V.append(s + (e - s) * (A(s) - B(s)) / ((A(s) - B(s)) - (A(e) - B(e))))
    V.sort()
    for s, e in zip(V, V[1:]):
        d = (A((s + e) / 2) - B((s + e) / 2))
        if abs(d) < .02 or e - s < .02: continue
        H, L_ = (A, B) if d > 0 else (B, A)
        P = [(s, L_(s)), (e, L_(e)), (e, H(e) + .03), (s, H(s) + .03)]
        P = [t for k, t in enumerate(P) if math.dist(t, P[k - 1]) > .01]
        quadx(m, x, P, 1 if d > 0 else -1, 'brick', color)

def row(m, b, lod, p):
    f = Mesh()
    ring = uv(b['ring'], p['angle'])
    g = slope(ring, p['ground'], p['seat'])
    C = p['cuts']; n = len(C) - 1; s = p['pitch']; deck = p['deck']; sc = p['screen']
    fl = p.get('floor', 0)
    zg = [round(max(fl - .05, min(fl + .35, max(g(C[i] + 1.5, p['front'] + p['step'][i][0]), g(C[i + 1] - 1.5, p['front'] + p['step'][i][0])))) + .08, 2) for i in range(n)]
    low = round(min(g(u, v) for u in C for v in (p['front'], p['back'], p['yard'])) - .25, 2)
    zb = round(g((C[0] + C[-1]) / 2, p['back']) + .04, 2)                      # basement floor behind
    for i in range(n):
        u0, u1 = C[i], C[i + 1]; L = u1 - u0; vm, zr, vf, vb = profile(p, i); H = height(p, i)
        brick = p['brick'][i]; left = (i + p.get('first', 0)) % 2 == 0
        topf, topb = H(vf) - .005, H(vb) - .005
        face(f, (u0, vf), (u1, vf), lambda w, L_: front_unit(w, L_, left, zg[i], low, topf, brick, p['door'][i], lod, i + p.get('style', 0), fl))
        face(f, (u1, vb), (u0, vb), lambda w, L_: back_unit(w, L_, not left, zb, low, topb, deck, brick, lod, fl, L_ / 6.2 if p.get('narrow') else 1))
        # roof: two planes, fascia, soffit and gutter
        for v_e, sgn in ((vf - OV, -1), (vb + OV, 1)):
            ze = H(v_e)
            P = [(u0, v_e, ze), (u1, v_e, ze), (u1, vm, zr), (u0, vm, zr)]
            f.poly(P if sgn < 0 else P[::-1], 'roof_asphalt', ROOF)
            F = [(u0, v_e, ze - .17), (u1, v_e, ze - .17), (u1, v_e, ze), (u0, v_e, ze)]
            f.poly(F if sgn < 0 else F[::-1], 'wood', TRIM)
            if not lod:
                vw = v_e - sgn * OV
                S_ = [(u0, v_e, ze - .17), (u0, vw, ze - .17), (u1, vw, ze - .17), (u1, v_e, ze - .17)]
                f.poly(S_ if sgn < 0 else S_[::-1], 'wood', SOFFIT)
                f.box(u0 + .02, u1 - .02, v_e, v_e + sgn * .1, ze - .13, ze - .02, 'metal', TRIM, 'f' if sgn > 0 else 'b')
        # deck over the carport
        vy = p['yard'] + p['step'][i][0]
        f.box(u0, u1, vb, vy, deck - .26, deck, 'wood', DECK, '' if not lod else 'd')
        f.box(u0, u1, vy, vy + .05, deck - .3, deck + .02, 'wood', WOOD, 'f')
        zr_ = deck + .95
        if lod:
            f.poly([(u1, vy, deck), (u0, vy, deck), (u0, vy, zr_), (u1, vy, zr_)], 'wood', WOOD)
            f.poly([(u0, vy - .02, deck), (u1, vy - .02, deck), (u1, vy - .02, zr_), (u0, vy - .02, zr_)], 'wood', WOOD)
        else:
            x = u0 + .2; k = 0
            while x < u1 - .34:
                f.box(x, x + .16, vy - .04, vy - .005, deck + .06, zr_ - .06, 'wood', shade(WOOD, 1.0 + .07 * ((k + i) % 3 - 1)), 'du'); x += .19; k += 1
            f.box(u0 + .15, u1 - .15, vy - .07, vy + .03, zr_ - .06, zr_, 'wood', shade(WOOD, .85))
            f.box((u0 + u1) / 2 - .09, (u0 + u1) / 2 + .09, vy - .2, vy - .02, g((u0 + u1) / 2, vy) - .2, deck - .26, 'wood', WOOD, 'du')   # post between the two cars
            f.box(u0 + .15, u1 - .15, vy - .22, vy, deck - .5, deck - .26, 'wood', TRIM, 'u')                   # beam
    # party walls: the chimney pier on the entrance side and the brick wall between the decks and carports
    for k in range(n + 1):
        near = [i for i in (k - 1, k) if 0 <= i < n]
        vf = min(profile(p, i)[2] for i in near); vf1 = max(profile(p, i)[2] for i in near)
        vb = min(profile(p, i)[3] for i in near); vy = max(p['yard'] + p['step'][i][0] for i in near)
        u = C[k]; end = k in (0, n)
        ua, ub = (u - .02, u + .34) if k == 0 else (u - .34, u + .02) if k == n else (u - .16, u + .16)
        if not end or p.get('open', (True, True))[k == n]:
            zt = max(height(p, i)(vf) for i in near) + p['pier']
            pa, pb = (ua - .06, ub) if k == 0 else (ua, ub + .06) if k == n else (u - .23, u + .23)
            zfoot = min(g(u, vf) - .25, zg[near[0]] - .3)
            f.box(pa, pb, vf - .2, vf1 + .22, zfoot, zt, 'brick', BRICK2, 'd')
            if not lod:
                f.box(pa - .04, pb + .04, vf - .24, vf1 + .26, zt, zt + .07, 'metal', CAP, 'd')
                if not end: f.tube((pb + .07, vf - .06, zg[near[0]] - .1), (pb + .07, vf - .06, zt - p['pier'] - .1), .04, n=6, slot='metal', color=TRIM, caps=False)
        f.box(ua, ub, vb, vy + .06, min(g(u, vb), g(u, vy)) - .25, sc, 'brick', BRICK2, 'd')
        if not lod: f.box(ua - .03, ub + .03, vb, vy + .1, sc, sc + .08, 'concrete', CONC, 'd')
    # steps in the roof
    for k in range(1, n):
        if p['step'][k - 1] != p['step'][k]:
            infill(f, C[k], p, k - 1, k, BRICK2)
            a, c_ = profile(p, k - 1), profile(p, k)
            for t in (2, 3):                                  # the little return of the wall at the step
                v0, v1 = sorted((a[t], c_[t]))
                if v1 - v0 < .03: continue
                higher = k - 1 if (a[t] < c_[t]) == (t == 2) else k
                H = height(p, higher); toward = 1 if higher == k - 1 else -1
                quadx(f, C[k], [(v0, low), (v1, low), (v1, H(v1)), (v0, H(v0))], toward, 'brick', BRICK2)
    # gable end walls with a low parapet and its metal coping
    for side_, i in ((0, 0), (1, n - 1)):
        if not p.get('open', (True, True))[side_]: continue
        vm, zr, vf, vb = profile(p, i); H = height(p, i); u = C[0] if side_ == 0 else C[-1]
        ops = [win(0, w, z0, z0 + h) | dict(v=v) for v, z0, w, h in p['ends'][side_]]
        p0, p1 = ((u, vb), (u, vf)) if side_ == 0 else ((u, vf), (u, vb))
        L = vb - vf
        for o in ops:
            x = vb - o['v'] if side_ == 0 else o['v'] - vf; w = o['x1'] - o['x0']; o['x0'], o['x1'] = x - w / 2, x + w / 2
        zlow = min(H(vf), H(vb)) - .005
        def end_wall(w, L_):
            bwall(w, L_, low, zlow, BRICK if side_ else BRICK2, ops, lod)
            for o in ops: brickwork(w, o, lod)
            if lod: return
            x = L_ * .68 if side_ else L_ * .25
            bx(w, x, x + .5, 0, .12, .9 + fl, 1.45 + fl, '#8c8f8d', 'metal'); bx(w, x + .7, x + .95, 0, .1, 1.0 + fl, 1.35 + fl, '#8c8f8d', 'metal')   # meter boxes
        face(f, p0, p1, end_wall)
        over = .26
        quadx(f, u, [(vf, zlow), (vb, zlow), (vb, H(vb) + over), (vm, zr + over), (vf, H(vf) + over)], -1 if side_ == 0 else 1, 'brick', BRICK)
        ui = u + (.28 if side_ == 0 else -.28); a, c_ = sorted((u, ui))
        for va, vc in ((vf - OV, vm), (vm, vb + OV)):
            za, zc = H(va) + over, H(vc) + over
            f.poly([(a, va, za), (c_, va, za), (c_, vc, zc), (a, vc, zc)], 'metal', CAP)
            quadx(f, ui, [(va, H(va)), (vc, H(vc)), (vc, zc), (va, za)], 1 if side_ == 0 else -1, 'brick', BRICK2)
        for v_, z_, sg in ((vf - OV, H(vf - OV), -1), (vb + OV, H(vb + OV), 1)):    # face of the parapet at the eave
            v_ += sg * .012
            P = [(a, v_, z_ - .17), (c_, v_, z_ - .17), (c_, v_, z_ + over), (a, v_, z_ + over)]
            f.poly(P if sg < 0 else P[::-1], 'brick', BRICK2)
        if not lod:
            vw = vf - .07
            f.tube((u + (-.07 if side_ == 0 else .07), vf + .2, g(u, vf) - .2), (u + (-.07 if side_ == 0 else .07), vf + .2, H(vf) - .1), .04, n=6, slot='metal', color=TRIM, caps=False)
    # things on the roof
    unit = lambda u: max(0, min(n - 1, sum(u >= c for c in C) - 1))
    for u, v in p.get('vents', ()):
        z = height(p, unit(u))(v)
        if not lod: f.tube((u, v, z - .08), (u, v, z + .42), .07, n=8, slot='metal', color=METAL)
    for u in p.get('stack', ()):
        vm, zr, _, _ = profile(p, unit(u))
        f.box(u - .3, u + .3, vm - .5, vm + .05, zr - .4, zr + .55, 'brick', BRICK2, 'd')
        if not lod: f.box(u - .34, u + .34, vm - .54, vm + .09, zr + .55, zr + .63, 'concrete', CONC, 'd')
    m.add(f, yaw=math.radians(p['angle']))
