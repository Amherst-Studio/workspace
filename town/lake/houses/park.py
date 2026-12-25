"""The four buildings of the state park beach: lodge hall (lw-91), staff house and workshop (lw-99), bath house (lw-94), ticket booth (lw-95).
Each is drawn square to its own walls, then turned onto its record ring."""
import math, os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D + '/../models', D + '/../../geo/engine', D + '/../../geo/lib']
from mesh import Mesh
from roofs import roof
from _parts import text, beam, pole

IDS = ['lw-91', 'lw-94', 'lw-95', 'lw-99']
BROWN, BROWN2, CREAM, GREEN, ROOF = '#6b5240', '#735944', '#e6dcc0', '#3d5243', '#56585d'
STONE, BLOCK, CONC, DARK, GLASS, WOOD, GALV = '#918b7f', '#ded5b9', '#a29e94', '#2b2d2e', '#26313a', '#8a7355', '#9ea2a3'
PI = math.pi

class Face:
    """One wall of a building. u runs left to right as seen from outside, o outward from the wall."""
    def __init__(s, H, x, y, yaw, half): s.H, s.x, s.y, s.yaw, s.half = H, x, y, yaw, half
    def p(s, u, o, z):
        c, n = math.cos(s.yaw), math.sin(s.yaw)
        return (s.x + u * c + o * n, s.y + u * n - o * c, z)
    def box(s, u0, u1, o0, o1, z0, z1, slot='paint', color=CREAM, skip='b'):
        t = Mesh(); t.box(u0, u1, -o1, -o0, z0, z1, slot, color, skip=skip); s.H.m.add(t, (s.x, s.y, 0), s.yaw)
    def quad(s, u0, u1, z0, z1, o, slot, color): s.H.m.poly([s.p(u0, o, z0), s.p(u1, o, z0), s.p(u1, o, z1), s.p(u0, o, z1)], slot, color)
    def piece(s, name, u, z, sx=1., sz=1., o=0.):
        x, y, _ = s.p(u, o, z); s.H.q.append((name, x, y, z, s.yaw, sx, sz))
    def band(s, z, h, t=.035, color=CREAM, gaps=(), slot='paint'):
        end = s.half + (t if abs(math.sin(s.yaw)) < .5 else 0)          # the two end walls stop short, so bands never overlap
        a = -end
        for g0, g1 in sorted(gaps) + [(end, None)]:
            if g0 - a > .02: s.box(a, g0, 0, t, z, z + h, slot, color)
            a = g1
    def corners(s, z0, z1, w=.16, t=.03):
        for u in (-s.half, s.half - w): s.box(u, u + w, 0, t, z0, z1)

class House:
    def __init__(s, lod, m, q): s.lod, s.m, s.q = lod, m, q
    def faces(s, x0, x1, y0, y1):
        cx, cy, hx, hy = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
        return dict(S=Face(s, cx, y0, 0, hx), E=Face(s, x1, cy, PI / 2, hy), N=Face(s, cx, y1, PI, hx), W=Face(s, x0, cy, -PI / 2, hy))
    def walls(s, F, layers):
        """layers: (z0, z1, slot, colour) bottom to top."""
        for f in F.values():
            for z0, z1, slot, col in layers: f.quad(-f.half, f.half, z0, z1, 0, slot, col)
    def win(s, f, u, z, name='win_dh_6x6', w=.92, h=1.5, sx=1., sz=1., shutters=False):
        W, Hh = w * sx, h * sz
        if s.lod:
            f.quad(u - W / 2 - .08, u + W / 2 + .08, z - .06, z + Hh + .1, .02, 'glass', GLASS)
        else:
            f.piece(name, u, z, sx, sz)
        if shutters:
            for k in (-1, 1):
                c = u + k * (W / 2 + .38)
                if s.lod: f.quad(c - .17, c + .17, z, z + Hh, .02, 'paint', GREEN); continue
                f.box(c - .18, c + .18, 0, .035, z, z + Hh, 'wood', GREEN)
                for a, b in ((.1, .46), (.54, .9)): f.box(c - .12, c + .12, .035, .048, z + a * Hh, z + b * Hh, 'paint', '#344739')
    def door(s, f, u, z, w=1., h=2.1, pair=False, glazed=False):
        if s.lod:
            f.quad(u - w / 2, u + w / 2, z, z + h, .025, 'paint', GREEN); return
        a, b = u - w / 2, u + w / 2
        f.box(a - .12, a, 0, .09, z, z + h + .12); f.box(b, b + .12, 0, .09, z, z + h + .12); f.box(a, b, 0, .085, z + h, z + h + .12)
        f.box(a, b, 0, .04, z, z + h, 'wood', GREEN)
        leaves = [(a, u - .008), (u + .008, b)] if pair else [(a, b)]
        if pair: f.box(u - .008, u + .008, .04, .046, z, z + h, 'paint', DARK)
        for i, (p, r) in enumerate(leaves):
            f.box(p + .11, r - .11, .04, .055, z + .2, z + h * .43, 'wood', GREEN)
            if glazed:
                f.box(p + .11, r - .11, .04, .048, z + h * .52, z + h - .14, 'glass', GLASS); m = (p + r) / 2
                for c in ((p + .11) * 2 / 3 + (r - .11) / 3, (p + .11) / 3 + (r - .11) * 2 / 3): f.box(c - .012, c + .012, .048, .06, z + h * .52, z + h - .14)
                for t in (.66, .8): f.box(p + .11, r - .11, .048, .055, z + h * t, z + h * t + .025)
            else: f.box(p + .11, r - .11, .04, .055, z + h * .52, z + h - .14, 'wood', GREEN)
            k = r - .08 if (i == 0) else p + .08
            f.box(k - .025, k + .025, .04, .11, z + 1., z + 1.05, 'metal', '#b09a62')
    def garage(s, f, u, w=2.6, h=2.4):
        if s.lod:
            f.quad(u - w / 2, u + w / 2, 0, h, .025, 'paint', GREEN); return
        a, b = u - w / 2, u + w / 2
        f.box(a - .14, a, 0, .09, -.05, h + .14); f.box(b, b + .14, 0, .09, -.05, h + .14); f.box(a, b, 0, .085, h, h + .14)
        f.box(a, b, 0, .03, -.05, h, 'wood', GREEN)
        for i in range(1, 4): f.box(a, b, .03, .042, i * h / 4 - .015, i * h / 4 + .015, 'paint', '#2c3d31')
        for i in range(4):
            c = a + w * (i + .5) / 4
            f.box(c - .25, c + .25, .03, .045, h * .78, h * .95); f.box(c - .2, c + .2, .045, .052, h * .8, h * .93, 'glass', GLASS)
        f.box(u - .12, u + .12, .03, .07, .85, .9, 'metal', DARK)

def gable(H, ring, eave, ridge, axis, wall_slot, wall_color, over=.45, kind='gable'):
    xs = [p[0] for p in ring]; ys = [p[1] for p in ring]; half = (max(xs) - min(xs) if axis[1] else max(ys) - min(ys)) / 2
    return roof(H.m, ring, kind, eave, math.degrees(math.atan((ridge - eave) / half)), over, 'roof_asphalt', ROOF, wall_slot, wall_color, axis=axis, lod=H.lod)

def rect(x0, x1, y0, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

def slab(H, q, t, top=('roof_asphalt', ROOF), under=('wood', CREAM)):
    """Sloped roof board: q counter-clockwise from above, thickness t downward."""
    m = H.m; b = [(x, y, z - t) for x, y, z in q]
    m.poly(q, *top); m.poly(b[::-1], *under)
    for i in range(len(q)): j = (i + 1) % len(q); m.poly([b[i], b[j], q[j], q[i]], 'paint', CREAM)

# ------------------------------------------------------------ lodge hall
def hall(H):
    m, lod = H.m, H.lod; X, Y = 6.19, 8.31; F = H.faces(-X, X, -Y, Y); S = F['S']
    H.walls(F, [(-.6, .9, 'stone', STONE), (.9, 6.43, 'clapboard', BROWN)])
    r = gable(H, rect(-X, X, -Y, Y), 6.43, 9.6, (0, 1), 'clapboard', BROWN, .55)
    door_u, floor = 3.3, .36
    for k, f in F.items():
        gaps = [(door_u - 1.2, door_u + 1.2)] if k == 'S' else [(-.75, .75)] if k == 'N' else []
        f.band(.86, .12, .06, gaps=gaps)
        if not lod: f.band(3.62, .2); f.band(6.12, .31, .04); f.corners(.98, 6.12, .2)
    for f in (F['E'], F['W']):
        for u in (-6.55, -3.93, -1.31, 1.31, 3.93, 6.55):
            H.win(f, u, 1.3, shutters=True); H.win(f, u, 4.15, shutters=True)
    N = F['N']
    for u in (-4.1, 4.1): H.win(N, u, 1.3, shutters=True)
    for u in (-4.1, -1.4, 1.4, 4.1): H.win(N, u, 4.15, shutters=True)
    H.door(N, 0, floor, 1.1, 2.15, glazed=True); N.box(-.9, .9, 0, .9, -.6, .18, 'stone', STONE); N.box(-.75, .75, 0, .5, .18, .36, 'concrete', CONC)
    for u in (-4.6, -2.3, 0, 2.3, 4.6): H.win(S, u, 4.15, shutters=abs(u) >= 0)
    for f in (S, N):
        H.win(f, 0, 6.85, 'win_dh_6x6', sx=.9, sz=.9)
        for u in (-1.5, 1.5): H.win(f, u, 6.75, 'win_dh_6x6', sx=.7, sz=.75)
    for u in (-4.6, -2.3): H.win(S, u, 1.3)
    H.win(S, 5.35, 1.3, sx=.75)
    # wide double door with its own small gable roof
    H.door(S, door_u, floor, 1.9, 2.4, pair=True, glazed=True)
    S.box(door_u - 1.3, door_u + 1.3, 0, 1.5, -.6, .18, 'stone', STONE); S.box(door_u - 1.15, door_u + 1.15, 0, 1.0, .18, floor, 'concrete', CONC)
    z0, z1, dep, hw = 3.02, 3.72, 1.5, 1.55
    for k in (-1, 1):
        q = [S.p(door_u + k * hw, 0, z0), S.p(door_u + k * hw, dep, z0), S.p(door_u, dep, z1), S.p(door_u, 0, z1)]
        slab(H, q if k < 0 else q[::-1], .1)
    m.poly([S.p(door_u - hw + .1, dep - .08, z0 - .02), S.p(door_u + hw - .1, dep - .08, z0 - .02), S.p(door_u, dep - .08, z1 - .12)], 'clapboard', CREAM)
    if not lod:
        S.box(door_u - hw + .1, door_u + hw - .1, dep - .16, dep - .06, z0 - .14, z0 - .02)
        for k in (-1, 1):
            u = door_u + k * 1.32
            beam(m, S.p(u, .05, 2.25), S.p(u, dep - .2, z0 - .12), .1, .1, 'paint', CREAM)
            S.box(u - .06, u + .06, 0, .07, 2.15, z0 - .08); S.box(u - .05, u + .05, .07, dep - .1, z0 - .13, z0 - .03)
        H.piece_lamps = [S.piece('sconce', door_u - 1.3, 1.75)]
    # open porch on the lake end, left of the door
    a, b, d = -6.19, .9, 2.5
    S.box(a, b, 0, d, .22, floor, 'wood', WOOD, 'b'); S.box(a + .03, b - .03, 0, d - .08, -.6, .22, 'wood', '#4a3b2e', 'bu')
    slab(H, [S.p(a - .3, d + .35, 3.0), S.p(b + .3, d + .35, 3.0), S.p(b + .3, 0, 3.55), S.p(a - .3, 0, 3.55)], .13)
    S.box(a, b, d - .24, d - .08, 2.72, 2.9)
    for u in (a + .14, b - .14): S.box(u - .07, u + .07, 0, d - .24, 2.72, 2.9)
    posts = [a + .14, -3.85, -1.45, b - .14]
    for u in posts:
        if lod: S.box(u - .08, u + .08, d - .24, d - .08, floor, 2.72)
        else: S.piece('post_square', u, floor, 1.0, (2.72 - floor) / 2.4, o=d - .16)
    if not lod:
        for u0, u1 in zip(posts, posts[1:]):
            if u0 == -3.85: continue                                    # the way in from the beach side
            S.piece('rail_straight', (u0 + u1) / 2, floor, (u1 - u0 - .14) / 1.2, 1., o=d - .16)
        for u in (a + .14, b - .14):
            x, y, z = S.p(u, d / 2 - .1, floor); H.q.append(('rail_straight', x, y, z, PI / 2, (d - .3) / 1.2, 1.))
        S.piece('steps_stone_3', -2.65, 0, 1.6, floor / .54, o=d + .42)
        for f, u, o in ((F['E'], 7.9, .06), (F['W'], -7.9, .06)): f.piece('downspout_2st', u, .9, o=o)
        for x, y, n in ((2.6, 3.0, 'chimney_wide'),): H.q.append((n, x, y, r['z_at'](x, y) - .02, 0, 1., 1.15))
        for x, y in ((-3.0, -2.0), (-3.4, 4.5)): H.q.append(('vent_stack', x, y, r['z_at'](x, y), 0, 1., 1.))
    else:
        x, y = 2.6, 3.0; m.box(x - .65, x + .65, y - .4, y + .4, 7.8, r['z_at'](x, y) + 1.8, 'brick', '#8d4a3a', 'd')

# ------------------------------------------------------------ staff house and workshop
def staff(H):
    m, lod = H.m, H.lod
    parts = dict(A=(-11.3, 3.08, 3.03, 11.69, 4.45, 6.05, (1, 0)), B=(-3.69, 6.08, -5.5, 5.175, 6.35, 7.9, (0, 1)), C=(.33, 8.74, -15.07, -4.585, 4.2, 6.0, (0, 1)))
    F, R = {}, {}
    for k, (x0, x1, y0, y1, eave, ridge, ax) in parts.items():
        F[k] = H.faces(x0, x1, y0, y1); H.walls(F[k], [(-.6, .45, 'concrete', CONC), (.45, eave, 'board_batten', BROWN2)])
        R[k] = gable(H, rect(x0, x1, y0, y1), eave, ridge, ax, 'board_batten', BROWN2, .4)
    A, B, C = F['A'], F['B'], F['C']
    if not lod:
        A['W'].corners(.45, 4.45); A['E'].corners(.45, 4.45); C['S'].corners(.45, 4.2)
        C['E'].box(-C['E'].half, -C['E'].half + .16, 0, .032, .45, 4.2); C['W'].box(C['W'].half - .16, C['W'].half, 0, .032, .45, 4.2)
        B['E'].corners(.45, 6.35); B['W'].corners(.45, 6.35)
    # middle part: two storeys
    E = B['E']                                                            # u = y + .16
    for u in (-3.6, -1.2, 3.7): H.win(E, u, 1.25, sx=.9, sz=.9)
    for u in (-3.6, -1.2, 1.3, 3.7): H.win(E, u, 3.95, sx=.9, sz=.9)
    H.door(E, 1.3, .54, .95, 2.1, glazed=True)
    if not lod:
        E.piece('steps_wood_3', 1.3, 0, 1.1, 1., o=.45); E.piece('sconce', 2.2, 1.95)
        slab(H, [E.p(.45, .75, 2.95), E.p(2.15, .75, 2.95), E.p(2.15, 0, 3.3), E.p(.45, 0, 3.3)], .08)
        for u in (.55, 2.05): beam(m, E.p(u, .03, 2.55), E.p(u, .6, 2.93), .07, .07, 'paint', CREAM)
    W = B['W']                                                            # u = -(y + .16); A starts at u = -3.19
    for u in (-.9, 1.7, 4.0):
        H.win(W, u, 1.25, sx=.9, sz=.9); H.win(W, u, 3.95, sx=.9, sz=.9)
    for u in (-3.5, -1.95): H.win(B['S'], u, 3.95, sx=.9, sz=.9)        # clear of the workshop roof
    H.win(B['S'], -3.4, 1.25, sx=.9, sz=.9)
    if not lod: B['S'].piece('gable_louver', 0, 6.35, 1.2, 1.)
    for u in (-2.4, .6): H.win(B['N'], u, 6.55 - 1.0, sx=.6, sz=.45)
    H.win(B['N'], -3.4, 1.25, sx=.9, sz=.9)
    # north wing: the staff house
    for f, us in ((A['N'], (-5.2, -2.4, .6, 3.4, 5.6)), (A['S'], (-5.2, -2.4))):
        for u in us: H.win(f, u, 1.2, sx=.9, sz=.9); H.win(f, u, 3.1, sx=.8, sz=.62)
    for u in (-2.3, 2.3): H.win(A['E'], u, 1.2, sx=.9, sz=.9); H.win(A['E'], u, 3.1, sx=.8, sz=.62)
    # outside stair up the west gable end
    f = A['W']; top = 2.7                                                 # u = -(y - 7.36)
    H.door(f, -.4, top, .9, 2.05, glazed=True)
    H.win(f, -2.6, 1.0, sx=.75, sz=.75)          # none under the stair: it would cross the glass
    f.box(-1.2, .5, 0, 1.3, top - .16, top, 'wood', WOOD, 'b')
    n = 15; run = .26
    for i in range(n - 1):
        u = .5 + (n - 2 - i) * run; z = (i + 1) * top / n
        f.box(u, u + run + .03, .08, 1.22, z - .06, z, 'wood', WOOD, '')
    foot = .5 + (n - 1) * run
    for o in (.1, 1.2): beam(m, f.p(.5, o, top - .22), f.p(foot + .05, o, -.03), .06, .26, 'wood', '#6e5a44')
    for u, o in ((-1.13, 1.23), (.43, 1.23), (-1.13, .1)): f.box(u - .06, u + .06, o - .06, o + .06, -.6, top - .16, 'wood', WOOD, '')
    for u, z in ((-1.14, top), (.5, top), (.5 + 7 * run, top - 7.5 * top / n), (foot - .1, .15)):
        f.box(u - .05, u + .05, 1.22, 1.32, z - .1, z + 1.0, 'wood', CREAM, '')
    f.box(-1.14, .5, 1.23, 1.31, top + .92, top + 1.0, 'wood', CREAM, '')
    f.box(-1.18, -1.1, .05, 1.31, top + .915, top + .995, 'wood', CREAM, '')
    beam(m, f.p(.5, 1.27, top + .96), f.p(foot - .1, 1.27, 1.11), .08, .07, 'wood', CREAM)
    if not lod:
        beam(m, f.p(.5, 1.27, top + .5), f.p(foot - .1, 1.27, .65), .05, .06, 'wood', CREAM)
        f.box(-1.13, .5, 1.245, 1.295, top + .46, top + .52, 'wood', CREAM, '')
    # workshop end: two garage doors
    S = C['S']
    for u in (-2.05, 2.05): H.garage(S, u)
    H.win(S, 0, 4.25, sx=.9, sz=.75)
    for f, us in ((C['E'], (-3.0, 0, 3.0)), (C['W'], (-2.6, 1.0))):
        for u in us: H.win(f, u, 2.45, 'win_awning_low', .9, .45, sx=1.15, sz=1.2)
    H.door(C['E'], -4.3, .05, .9, 2.05)
    if not lod:
        H.win(C['W'], 3.3, 1.1, sx=.8, sz=.8)
        S.piece('sconce', 0, 2.0)
        C['S'].box(-4.0, 4.0, 0, 1.1, -.6, .02, 'concrete', CONC)
        for x, y, k in ((1.5, 0., 'B'), (2.8, -10.5, 'C'), (-6.0, 8.5, 'A')): H.q.append(('vent_stack', x, y, R[k]['z_at'](x, y), 0, 1., 1.))
        x, y = -7.5, 7.0; H.q.append(('chimney_brick', x, y, R['A']['z_at'](x, y) - .02, 0, 1.2, 1.))

# ------------------------------------------------------------ bath house
def bath(H):
    m, lod = H.m, H.lod; X, Y, bx = 6.3, 4.25, 2.7; F = H.faces(-X, bx, -Y, Y)
    H.walls(F, [(-.6, 1.9, 'block', BLOCK), (1.9, 3.43, 'board_batten', BROWN)])
    r = gable(H, rect(-X, X, -Y, Y), 3.43, 6.2, (1, 0), 'board_batten', BROWN, .6)
    S, N, W, E = F['S'], F['N'], F['W'], F['E']                           # S, N: u = +-(x + 1.8)
    for f in F.values():
        f.band(1.86, .1, .045)
        if not lod: f.corners(1.96, 3.43)
    for u, word in ((-2.3, 'WOMEN'), (2.3, 'MEN')):
        H.door(S, u, .06, 1.0, 2.15)
        S.box(u - .7, u + .7, 0, .1, 2.4, 2.82, 'wood', CREAM)
        if not lod:
            x, y, _ = S.p(u, .1, 0); text(m, word, x, y, 2.49, .25, '#2f3f33')
            S.box(u - .75, u + .75, 0, .75, -.6, .06, 'concrete', CONC)
    for u in (-3.8, -.65, .65, 3.8): H.win(S, u, 2.35, 'win_awning_low', .9, .45, sx=1.0 if abs(u) < 1 else .9, sz=1.3)
    for u in (-3.2, -1.1, 1.1, 3.2): H.win(N, u, 2.35, 'win_awning_low', .9, .45, sx=1.2, sz=1.3)
    for u in (-2.2, 2.2): H.win(W, u, 2.35, 'win_awning_low', .9, .45, sx=1.2, sz=1.3)
    H.door(E, 2.4, .06, .9, 2.05)
    H.win(E, -1.8, 2.35, 'win_awning_low', .9, .45, sx=1.2, sz=1.3)
    # open shelter bay at the east end
    m.box(bx, X + .15, -Y - .1, Y + .1, -.6, .06, 'concrete', CONC, 'dl')
    m.poly([(bx, Y, 3.36), (X, Y, 3.36), (X, -Y, 3.36), (bx, -Y, 3.36)], 'wood', '#b39a76')
    for x, y in ((X - .12, -Y + .12), (X - .12, 0), (X - .12, Y - .12), ((bx + X) / 2, -Y + .12), ((bx + X) / 2, Y - .12)):
        m.box(x - .09, x + .09, y - .09, y + .09, .06, 3.2, 'wood', CREAM, 'ud')
        if not lod: m.box(x - .13, x + .13, y - .13, y + .13, .06, .3, 'wood', GREEN, 'd')
    for y in (-Y + .12, Y - .12): m.box(bx, X - .03, y - .08, y + .08, 3.18, 3.42, 'wood', CREAM, 'l')
    m.box(X - .2, X - .035, -Y + .2, Y - .2, 3.18, 3.42, 'wood', CREAM)
    if lod: return
    # picnic table
    tx, ty = 4.45, .9
    m.box(tx - .42, tx + .42, ty - .95, ty + .95, .76, .81, 'wood', WOOD)
    for s in (-1, 1):
        m.box(tx + s * .74 - .14, tx + s * .74 + .14, ty - .95, ty + .95, .44, .49, 'wood', WOOD)
        for y in (ty - .7, ty + .7):
            beam(m, (tx + s * .75, y, .06), (tx + s * .25, y, .76), .09, .05, 'wood', '#6e5a44')
    for y in (ty - .7, ty + .7): m.box(tx - .85, tx + .85, y - .035, y + .035, .37, .44, 'wood', '#6e5a44')
    # shower post on its pad, and the drinking fountain
    sx, sy = 5.6, -5.3
    m.box(sx - .6, sx + .6, sy - .6, sy + .6, -.6, .05, 'concrete', CONC, 'd')
    pole(m, sx, sy, .05, 2.35, .05, GALV)
    beam(m, (sx, sy, 2.3), (sx, sy - .35, 2.3), .05, .05, 'metal', GALV)
    pole(m, sx, sy - .35, 2.19, 2.28, .09, GALV); m.box(sx - .03, sx + .03, sy - .11, sy - .045, 1.05, 1.15, 'metal', DARK)
    dx, dy = 3.7, -4.95
    m.box(dx - .4, dx + .4, dy - .4, dy + .35, -.6, .04, 'concrete', CONC, 'd')
    pole(m, dx, dy, .04, .86, .11, '#5d6b60'); pole(m, dx, dy, .86, .96, .12, GALV, r1=.24); pole(m, dx + .1, dy, .96, 1.02, .022, DARK)
    W.piece('gable_louver', 0, 4.5, 1.3, 1.2); F2 = H.faces(-X, X, -Y, Y); F2['E'].piece('gable_louver', 0, 4.5, 1.3, 1.2)
    for x, y, k in ((-3.5, 1.2, 'roof_vent'), (.2, 1.2, 'roof_vent'), (-1.6, -1.5, 'vent_stack'), (1.3, 1.8, 'vent_stack')):
        H.q.append((k, x, y, r['z_at'](x, y), 0, 1.2, 1.2))
    N.piece('hose_bib', 4.0, .5); E.piece('sconce', 1.5, 1.8)

# ------------------------------------------------------------ ticket booth
def booth(H):
    m, lod = H.m, H.lod; X = 1.85; F = H.faces(-X, X, -X, X)
    H.walls(F, [(-.6, .2, 'concrete', CONC), (.2, 2.3, 'board_batten', BROWN)])
    r = gable(H, rect(-X, X, -X, X), 2.3, 3.45, (1, 0), 'board_batten', BROWN, .5, 'hip')
    for f in F.values():
        f.corners(.2, 2.3, .13)
        if not lod: f.band(2.15, .12, .04)
    S, E, W = F['S'], F['E'], F['W']
    for f in (S, E):
        H.win(f, 0, 1.02, 'win_slider', 1.5, 1.05)
        f.box(-1.05, 1.05, 0, .34, .88, .95, 'wood', CREAM)
        if not lod:
            for u in (-.85, .85): beam(m, f.p(u, .02, .62), f.p(u, .27, .87), .05, .05, 'wood', CREAM)
        for k in (-1, 1):
            c = k * 1.32
            f.box(c - .25, c + .25, 0, .04, 1.0, 2.05, 'wood', GREEN)
    H.door(W, 0, .08, .85, 1.95)
    H.win(F['N'], 0, 1.15, sx=.75, sz=.6)
    if not lod:
        W.box(-.65, .65, 0, .7, -.6, .08, 'concrete', CONC)
        W.piece('sconce', .75, 1.6)

def build(b, lod, m, pieces):
    ring = b['ring']
    # edge of the record ring that the drawing's -Y side lies on
    i, draw = {'lw-91': (2, hall), 'lw-94': (3, bath), 'lw-95': (3, booth), 'lw-99': (None, staff)}[b['id']]
    if i is None: yaw, c = math.atan2(-.502, .865), (0., 0.)
    else:
        p, q = ring[i], ring[(i + 1) % len(ring)]; yaw = math.atan2(q[1] - p[1], q[0] - p[0])
        c = (sum(v[0] for v in ring) / len(ring), sum(v[1] for v in ring) / len(ring))
    H = House(lod, Mesh(), []); draw(H)
    m.add(H.m, (c[0], c[1], 0), yaw)
    co, si = math.cos(yaw), math.sin(yaw)
    for n, x, y, z, a, sx, sz in H.q: pieces.append((n, c[0] + x * co - y * si, c[1] + x * si + y * co, z, a + yaw, sx, sz))
