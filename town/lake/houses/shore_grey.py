"""Grey house with dark red shutters, after the description in LAKE.md: gable to the lake, cupola, lower glazed room in front, red-railed deck."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shore import *
NAME = 'shore_grey'; SCHEME = 3; W, L = 3.9, 11.6; RING = [(-4.6, -4.8), (4.6, -4.8), (4.6, 0), (W, 0), (W, L), (-W, L), (-W, 0), (-4.6, 0)]
GREY, RED, WHITE, TILE, BLOCK, WOOD = '#c4c8c6', '#6b2623', '#f2f0e8', '#55504c', '#a7a49b', '#8f7d68'; F0, F1, EAVE, LOW = .62, 3.3, 5.75, 3.02
def build(b, lod, m, P):
    k = K(NAME); near = lod == 0
    main = [(-W, 0), (W, 0), (W, L), (-W, L)]; front = [(-4.6, -4.8), (4.6, -4.8), (4.6, -.01), (-4.6, -.01)]
    r = roof(m, main, 'gable', EAVE, 40, .38, 'roof_asphalt', TILE, 'clapboard', GREY, axis=(0, 1), trim=WHITE, lod=lod); f = roof(m, front, 'gable', LOW, 24, .42, 'roof_asphalt', TILE, 'clapboard', GREY, axis=(0, 1), trim=WHITE, lod=lod); rz = r['ridge_z']
    s, e, w, n = Wall('s', 0, 0), Wall('e', W, L / 2), Wall('w', -W, L / 2), Wall('n', 0, L); fs, fe, fw = Wall('s', 0, -4.8), Wall('e', 4.6, -2.4), Wall('w', -4.6, -2.4)
    s.quad(m, -W, W, LOW - .4, EAVE, 'clapboard', GREY); [q.quad(m, -h, h, F0 - .16, z, 'clapboard', GREY) for q, h, z in ((e, L / 2, EAVE), (w, L / 2, EAVE), (n, W, EAVE), (fs, 4.6, LOW), (fe, 2.4, LOW), (fw, 2.4, LOW))]
    BOT = k.low(-W, W, -6, L)
    [q.quad(m, -h, h, BOT, F0 - .16, 'block', BLOCK) for q, h in ((e, L / 2), (w, L / 2), (n, W), (fs, 4.6), (fe, 2.4), (fw, 2.4))]
    for q in (Wall('n', -4.25, 0), Wall('n', 4.25, 0)): q.quad(m, -.35, .35, F0 - .16, LOW + .3, 'clapboard', GREY); q.quad(m, -.35, .35, BOT, F0 - .16, 'block', BLOCK)
    if near:
        for q, h, z in ((e, L / 2, EAVE), (w, L / 2, EAVE), (n, W, EAVE), (fs, 4.6, LOW)):
            trim_board(m, q, -h, h, F0 - .18, F0, WHITE, .03); [trim_board(m, q, a, a + .12, F0, z - .02, WHITE) for a in (-h, h - .12)]
        [trim_board(m, s, a, a + .12, LOW + .5, EAVE - .02, WHITE) for a in (-W, W - .12)]
    # upper gable to the lake: arched window left, pair of tall windows right, square vent between and above
    s.piece(m, P, lod, 'win_arch', -1.35, 5.05, .9, 1.7, 1.12, 1.0); [s.piece(m, P, lod, 'win_dh_6x6', x, 5.12, .92, 1.42, .82, 1.12) for x in (.78, 1.6)]
    trim_board(m, s, -.3, .3, 7.1, 7.7, WHITE); s.quad(m, -.23, .23, 7.17, 7.63, 'wood', '#4b4a46', .03)
    if near: [bar(m, s.p(-.23, 7.2 + i * .09, .04), s.p(.23, 7.2 + i * .09, .04), .03, .03, '#d9d7ce', 'paint') for i in range(5)]
    # glazed room: three doors, low arched window above, two lamps
    for x in (-2.75, 0, 2.75): fs.piece(m, P, lod, 'door_patio', x, F0, 1.8, 2.03, 1.12, 1.06)
    R, h, z0, c = 1.5, .72, LOW + .28, 12; arc = lambda rr, hh, o: [fs.p(rr * math.cos(math.pi * i / c), z0 + hh * math.sin(math.pi * i / c), o) for i in range(c + 1)]
    m.poly(arc(R, h, .02), 'glass', '#26323a')
    if near:
        A, B = arc(R + .1, h + .1, .05), arc(R, h, .05); [m.poly([A[i], A[i + 1], B[i + 1], B[i]], 'paint', WHITE) for i in range(c)]; bar(m, fs.p(-R - .1, z0 - .03, .04), fs.p(R + .1, z0 - .03, .04), .1, .09, WHITE, 'paint'); [bar(m, fs.p(0, z0, .035), fs.p(R * .96 * math.cos(a), z0 + h * .96 * math.sin(a), .035), .03, .035, WHITE, 'paint', False, (0, -1)) if abs(a - math.pi / 2) > .01 else fs.quad(m, -.018, .018, z0, z0 + h * .97, 'paint', WHITE, .045) for a in (math.pi * .25, math.pi * .5, math.pi * .75)]
        [P.append(('sconce', *fs.p(x, F0 + 1.75), 0, 1, 1)) for x in (-1.38, 1.38)]
    # long sides: small windows with red shutters on both floors, cellar windows below
    for q in (e, w):
        for z in (F0 + .95, F1 + .85):
            for i in range(4 if q is e else 3):
                t = -4.3 + i * 2.75 if q is e else -3.9 + i * 3.5; q.piece(m, P, lod, 'win_dh_6x6', t, z, .92, 1.42, .88, .9)
                for d in (-.66, .66): (P.append(('shutter_louver', *q.p(t + d, z - .02), q.yaw, .95, .86)) if near else q.quad(m, t + d - .17, t + d + .17, z, z + 1.28, 'wood', RED, .012))
        for t in (-3.6, 0, 3.6): q.quad(m, t - .4, t + .4, -.02 + .06, .4, 'glass', '#1c2428', .01); (trim_board(m, q, t - .46, t + .46, .4, .45, WHITE) if near else None)
    n.piece(m, P, lod, 'door_half_glass', 1.2, F0, .95, 2.05); [n.piece(m, P, lod, 'win_dh_6x6', t, z, .92, 1.42) for t, z in ((-1.6, F0 + .9), (-1.9, F1 + .75), (1.9, F1 + .75), (0, 6.15))]
    slab(m, -1.9, -.5, L + .02, L + 1.2, -.4, F0 - .04, 'concrete', '#a7a49b'); slab(m, -1.9, -.5, L + 1.2, L + 1.5, -.4, F0 - .23, 'concrete', '#a7a49b'); slab(m, -1.9, -.5, L + 1.5, L + 1.8, -.4, F0 - .42, 'concrete', '#a7a49b')
    # red-brown open cupola with a weathervane, small chimney
    y, a, z = 3.4, .5, rz - .32; cu = '#7a3a2c'; slab(m, -a, a, y - a, y + a, z, rz + .3, 'board_batten', cu)
    if near:
        [k.post(m, sx * (a - .06), y + sy * (a - .06), rz + .3, rz + 1.0, .1, 'wood', cu) for sx in (-1, 1) for sy in (-1, 1)]; [slab(m, sx * (a - .03) - .03, sx * (a - .03) + .03, y - a + .1, y + a - .1, rz + .3, rz + .42, 'wood', cu) for sx in (-1, 1)]; [slab(m, -a + .1, a - .1, y + sy * (a - .03) - .03, y + sy * (a - .03) + .03, rz + .3, rz + .42, 'wood', cu) for sy in (-1, 1)]
    else: slab(m, -a + .02, a - .02, y - a + .02, y + a - .02, rz + .3, rz + 1.0, 'wood', '#3b221c')
    o, t0, t1 = .68, rz + 1.0, rz + 1.55; Q = [(-o, y - o), (o, y - o), (o, y + o), (-o, y + o)]; [m.poly([(*p, t0), (*q, t0), (0, y, t1)], 'roof_seam', '#6e3226') for p, q in zip(Q, Q[1:] + Q[:1])]; m.poly([(*p, t0) for p in Q[::-1]], 'wood', cu)
    if near:
        bar(m, (0, y, t1 - .05), (0, y, t1 + .75), .025, .025, '#2b2b2b', 'metal'); bar(m, (-.32, y + .1, t1 + .5), (.32, y - .1, t1 + .5), .02, .03, '#2b2b2b', 'metal')
        for q in ([(.18, y - .056, t1 + .4), (.4, y - .125, t1 + .5), (.18, y - .056, t1 + .6)], [(-.4, y + .125, t1 + .42), (-.16, y + .05, t1 + .47), (-.16, y + .05, t1 + .53), (-.4, y + .125, t1 + .62)], [(-.1, y + .03, t1 + .52), (.12, y - .04, t1 + .52), (.1, y - .03, t1 + .68), (-.04, y + .012, t1 + .63), (-.12, y + .037, t1 + .74)]): m.poly(q, 'metal', '#2b2b2b'); m.poly(q[::-1], 'metal', '#2b2b2b')
    slab(m, .9, 1.42, 8.2, 8.72, rz - 1.6, rz + .55, 'brick', '#8a4b3a'); slab(m, .85, 1.47, 8.15, 8.77, rz + .55, rz + .64, 'concrete', '#a5a198')
    # deck on posts round the glazed room, dark red railings, stairs toward the lake and on the left
    z = F0 - .06; dy = -8.3; x0, x1 = -6.4, 5.6; ds = (-4.6, -4.8)
    slab(m, x0, x1, dy, -4.8, z - .05, z, 'wood', WOOD, True); slab(m, x0, -4.6, -4.8, -.6, z - .05, z, 'wood', WOOD, True)
    if not near:
        for p, q in (((x0, dy), (-2.2, dy)), ((-.8, dy), (x1, dy)), ((x1, dy), (x1, -4.8)), ((x0, -.6), (x0, dy))): [m.poly([(*c, z + a), (*d, z + a), (*d, z + a + .12), (*c, z + a + .12)], 'wood', RED) for a in (.5, .86) for c, d in ((p, q), (q, p))]
        m.poly([(x0, dy, z - .3), (x1, dy, z - .3), (x1, dy, z - .05), (x0, dy, z - .05)], 'wood', WOOD); return
    for p, q in (((x0, dy), (x1, dy)), ((x1, dy), (x1, -4.82)), ((x0, -.6), (x0, dy))): bar(m, (*p, z - .17), (*q, z - .17), .05, .24, WOOD)
    for x in (x0 + .1, -3.4, -.4, 2.6, x1 - .1): k.post(m, x, dy + .15, k.g(x, dy) - .4, z - .056, .15, 'wood', WOOD)
    for x, y in ((x0 + .1, -4.8), (x0 + .1, -.8), (x1 - .1, -5.1)): k.post(m, x, y, k.g(x, y) - .4, z - .056, .15, 'wood', WOOD)
    for p, q in (((x0, dy), (-2.2, dy)), ((-.8, dy), (x1, dy)), ((x1, dy), (x1, -4.83)), ((x0, -1.9), (x0, dy)), ((-4.63, -.6), (x0, -.6))): k.rail(m, p, q, z, 'bal', RED)
    k.stair(m, -1.5, dy - .03, (0, -1), z, 1.25, WOOD); k.stair(m, x0 - .03, -1.25, (-1, 0), z, 1.15, WOOD)
