"""W. E. B. Du Bois Library tower (toa-15029), UMass Amherst. Edward Durell Stone, finished 1973-74.

KNOWN (record + USGS 2015 lidar + Wikipedia): footprint with stepped corners; roof deck about 90 m over the
southern two thirds and about 87 m along the north side; two roof houses to 94 m; a low 4 m wing on the south;
brick veneer; 28 storeys; floors planned in groups of three (two stack floors, one carrel floor).
INFERRED (from memory of the building, no photograph was available to this modeller): deep red brick, tall narrow
vertical window strips between brick piers, seven strips a face, window heights following the 2+1 floor rhythm.
INVENTED: the lobby glazing, doors, canopies, steps, plinth, service doors, louvres and every item of roof plant.
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from campus_icons_common import Face, place, turn, edges, cap, tone
import numpy as np

NAME = 'campus_icons_library'
IDS = ['toa-15029']
DEG = 16.2

BRICK, PIER, SPAN, DARK = '#8d4737', '#98503d', '#7b3e31', '#5f352d'
STONE, CONC, FRAME = '#a9a297', '#98938a', '#3a3d40'
GLASS = ('#2a3441', '#303b49', '#26303b')
LOBBY, TOP_S, TOP_N, PITCH, BASE_W, NFL = 7.4, 90.9, 87.6, 3.0, 8.2, 26
STRIP, NSTRIP = 1.15, 7


def strips(L):
    end = 2.05
    gap = (L - 2 * end - NSTRIP * STRIP) / (NSTRIP - 1)
    return [(end + i * (STRIP + gap), end + i * (STRIP + gap) + STRIP) for i in range(NSTRIP)]


def build(b, lod, m, pieces):
    from mesh import Mesh
    g = Mesh()
    rng = np.random.default_rng(1973)
    R = turn(b['ring'], DEG)
    # main faces: u0..u1 at constant v (or the other way about)
    W = Face(R[4], R[5])
    S = Face((R[11][0], -14.42), (R[20][0], -14.36))
    E = Face(R[26], R[27])
    N = Face(R[33], R[0])
    faces = {'W': W, 'S': S, 'E': E, 'N': N}
    # stepped corners, plain brick: walk the ring between the main faces
    chains = {'sw': [R[i] for i in range(5, 12)] + [S.p.tolist()],
              'se': [S.pt(S.L, 0)[:2]] + [R[i] for i in range(20, 27)],
              'ne': [R[i] for i in range(27, 34)],
              'nw': [R[i] for i in range(0, 5)]}
    for key, ch in chains.items():
        top = {'sw': TOP_S, 'se': TOP_S, 'ne': TOP_N, 'nw': TOP_N}[key]
        for k, (p, q) in enumerate(zip(ch, ch[1:])):
            if math.dist(p, q) < .05:
                continue
            f = Face(p, q)
            f.wall(g, -1.2, top, 'brick', BRICK if k % 2 else SPAN)
            if lod == 0:
                f.block(g, -.02, f.L + .02, top - .45, top + .12, -.3, .09, 'concrete', STONE, 'd', back=True)
    z_hi = {'W': TOP_S, 'S': TOP_S, 'E': TOP_S, 'N': TOP_N}
    for key, f in faces.items():
        top = z_hi[key]
        # north parts of the west and east faces drop with the roof
        step = None
        if key == 'W':
            step = R[4][1] - 9.0                       # s from the north end where the deck rises
        if key == 'E':
            step = 9.0 - R[26][1]
        S7 = strips(f.L)
        last = top - 3.4
        holes = [(a, c, BASE_W, min(last, TOP_N - 3.4) if (key == 'N') else last) for a, c in S7]
        if step is not None:
            low = (lambda a: a < step) if key == 'W' else (lambda a: a > step)
            holes = [(a, c, BASE_W, (TOP_N - 3.4) if low((a + c) / 2) else last) for a, c in S7]
        # ground storey opening
        lob = (2.05, f.L - 2.05, .15, 5.7) if key in 'NE' else None
        allh = holes + ([lob] if lob else [])
        if step is None:
            f.wall(g, -1.2, top, 'brick', BRICK, allh)
        else:
            if key == 'W':
                f.wall(g, -1.2, TOP_N, 'brick', BRICK, allh, 0, step)
                f.wall(g, -1.2, TOP_S, 'brick', BRICK, allh, step, f.L)
            else:
                f.wall(g, -1.2, TOP_S, 'brick', BRICK, allh, 0, step)
                f.wall(g, -1.2, TOP_N, 'brick', BRICK, allh, step, f.L)
        # window strips
        for j, (a, c, z0, z1) in enumerate(holes):
            if lod:
                f.quad(g, a, c, z0, z1, -.05, 'glass', GLASS[0])
                z = z0 + 2 * PITCH
                while z + 1.0 < z1:                      # one brick band per three floors, to match the near model from afar
                    f.quad(g, a, c, z, z + 1.0, -.044, 'brick', SPAN)
                    z += 3 * PITCH
                continue
            f.reveal(g, a, c, z0, z1, .5, 'brick', DARK)
            f.quad(g, a, c, z0, z1, -.5, 'glass', GLASS[j % 3])
            f.quad(g, (a + c) / 2 - .03, (a + c) / 2 + .03, z0, z1, -.47, 'metal', FRAME)
            z = z0
            for i in range(NFL):
                carrel = i % 3 == 2
                head = z + (2.55 if carrel else 1.95)
                if z + PITCH > z1 + .01:
                    break
                # brick spandrel set part way back, with a stone sill on the carrel floors
                f.block(g, a, c, head, z + PITCH, -.5, -.2, 'brick', tone(SPAN if not carrel else DARK, (1.0, .93, 1.07, .97)[(i // 3 + j) % 4]), 'lr')
                if carrel:
                    f.block(g, a, c, z, z + .14, -.5, -.08, 'concrete', CONC, 'lrd')
                # blinds drawn to different heights, and a few lit rooms: no two bays alike
                r_ = rng.random()
                if r_ < .3:
                    drop = (head - z) * (.25 + .6 * rng.random())
                    f.quad(g, a + .07, c - .07, head - drop, head - .02, -.49, 'paint', ('#8c887c', '#a19c8e', '#6f7378')[int(rng.integers(3))])
                elif r_ < .34:
                    f.quad(g, a + .07, c - .07, z + .2, head - .1, -.49, 'lit_glass', '#d9c38a')
                z += PITCH
            if z < z1 - .05:
                f.block(g, a, c, z, z1, -.5, -.2, 'brick', SPAN, 'lr')
        # piers standing proud between the strips
        if lod == 0:
            edges_s = [2.05] + [v for a, c in S7 for v in (a, c)] + [f.L - 2.05]
            for i in range(1, NSTRIP):
                a, c = S7[i - 1][1] + .28, S7[i][0] - .28
                t = top
                if step is not None and ((key == 'W' and a < step) or (key == 'E' and a > step)):
                    t = TOP_N
                f.block(g, a, c, 6.5, t - 2.3, 0, .24, 'brick', PIER)
            for a, c in S7:
                f.block(g, a - .08, c + .08, 7.95, 8.27, -.1, .12, 'concrete', STONE)
        # crown: stone band, then coping
        if step is None:
            runs = [(0, f.L, top)]
        elif key == 'W':
            runs = [(0, step, TOP_N), (step, f.L, TOP_S)]
        else:
            runs = [(0, step, TOP_S), (step, f.L, TOP_N)]
        for s0, s1, t in runs:
            f.block(g, s0, s1, t - 2.3, t - 1.85, 0, .3, 'concrete', CONC)
            f.block(g, s0, s1, t - .45, t + .14, -.35, .14, 'concrete', STONE, 'd' if lod else '', back=True)
            if lod == 0:                               # deep slots in the crown, in line with the window strips
                for a_, c_ in S7:
                    if a_ >= s0 and c_ <= s1:
                        f.block(g, a_ - .12, c_ + .12, t - .75, t - .55, 0, .2, 'concrete', CONC)
                        for x_ in (a_, c_ - .42):
                            f.quad(g, x_, x_ + .42, t - 1.7, t - .8, .012, 'metal', '#2c2a2a')
        f.block(g, 0, f.L, 6.0, 6.55, 0, .35, 'concrete', CONC)
        # ground storey
        if lob:
            a, c, z0, z1 = lob
            f.reveal(g, a, c, z0, z1, 1.3, 'concrete', CONC)
            f.quad(g, a, c, z0, z1, -1.3, 'glass', '#333f49')
            if lod == 0:
                n = 10
                for i in range(n + 1):
                    x = a + (c - a) * i / n
                    f.block(g, x - .05, x + .05, z0, z1, -1.3, -1.15, 'metal', FRAME, 'ud')
                for z in (2.35, 4.0):
                    f.quad(g, a, c, z - .05, z + .05, -1.22, 'metal', FRAME)
                for i in (2, 5, 8):                    # brick columns in the recess
                    x = a + (c - a) * i / n
                    f.block(g, x - .4, x + .4, z0, z1, -.7, -.05, 'brick', PIER, 'ud')
    if lod == 0:
        # entrances: doors, canopy, steps and lamps on the north and east; service on the west
        for f, mid, main in ((N, N.L * .5, True), (E, E.L * .5, True), (W, W.L * .3, False)):
            if main:
                x0 = mid - 2.1
                for i in range(4):
                    s = x0 + i * 1.05
                    f.block(g, s + .03, s + 1.02, .15, 2.4, -1.28, -1.19, 'metal', FRAME, 'd')
                    f.quad(g, s + .13, s + .92, .35, 2.25, -1.17, 'glass', '#56676f')
                    f.block(g, s + (.75 if i % 2 == 0 else .15), s + (.85 if i % 2 == 0 else .25), 1.0, 1.35, -1.17, -1.09, 'metal', '#b9bcbc')
                f.block(g, mid - 4.2, mid + 4.2, 3.35, 3.75, -1.2, 2.2, 'concrete', CONC)
                for x in (mid - 3.9, mid + 3.9):
                    f.block(g, x - .15, x + .15, 0, 3.35, 1.7, 2.0, 'concrete', CONC, 'ud')
                for x in (mid - 2.9, mid + 2.9):
                    f.block(g, x - .12, x + .12, 2.2, 2.65, -1.3, -1.05, 'lit_glass', '#f0dca8')
                for k in range(3):
                    f.block(g, mid - 5.0 + .05 * k, mid + 5.0 - .05 * k, -.3, .14 - .055 * k if k else .15, .02 + k * .42, .44 + k * .42, 'concrete', tone(CONC, 1 - .05 * k), 'd')
            else:
                # service side: steel doors, a roller door on a low dock, hood, louvres and pipes
                for x in (mid - 1.2, mid + .15):
                    f.block(g, x, x + 1.05, .1, 2.35, -.02, .05, 'metal', '#5a5f5c', 'd')
                    f.quad(g, x + .82, x + .92, 1.0, 1.15, .06, 'metal', '#b9bcbc')
                f.block(g, mid - 1.7, mid + 1.7, 2.6, 2.75, -.02, .9, 'metal', '#4a4d4f')
        W.block(g, 11.6, 17.4, -.6, .9, -.02, 1.3, 'concrete', CONC, 'd')
        W.block(g, 12.3, 16.7, .9, 4.2, -.02, .05, 'metal', '#787b77', 'd')
        for i in range(11):
            W.quad(g, 12.35, 16.65, 1.1 + i * .28, 1.13 + i * .28, .056, 'metal', '#4c4f4c')
        for x in (11.9, 17.0):
            W.block(g, x, x + .2, .9, 1.9, .2, .45, 'metal', '#b08d2a', 'd')
        for x in (19.0, 20.7, 22.2):
            W.block(g, x, x + 1.2, 2.6, 4.6, -.02, .08, 'metal', '#6d6f6c', 'd')
            for i in range(6):
                W.quad(g, x + .08, x + 1.12, 2.75 + i * .3, 2.87 + i * .3, .09, 'metal', '#3b3d3c')
        for x in (2.7, 3.2, 10.8):
            g.tube(W.pt(x, -.2, .12), W.pt(x, 5.9, .12), .07, n=6, slot='metal', color='#55585a', caps=False)
    # terrace round the foot of the tower: paving, steps, planters, benches, lamps and racks
    us, vs_ = [p[0] for p in R], [p[1] for p in R]
    for grow, top_ in ((0.0, .1), (.42, -.06), (.84, -.22)):
        # one continuous paved terrace with two steps down all round (chamfered, each step lower)
        x0, x1 = min(us) - 2.0 - grow, max(us) + 3.4 + grow
        y0, y1 = -15.3 - grow, max(vs_) + 3.9 + grow
        c = 4.2 + .4 * grow
        T = [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]
        col = tone('#9a958b', 1 - grow * .12)
        for f_ in edges(T):
            f_.wall(g, -1.2 - grow * .1, top_, 'concrete', col)
        cap(g, T, top_, 'concrete', col)
    for f in (N, E):
        if lod:
            continue
        for k in range(1, int((f.L + 4) / 2.4)):          # paving joints
            f.block(g, k * 2.4 - 2.02, k * 2.4 - 1.98, .1, .106, .05, 4.1, 'concrete', '#77736b', 'd')
        for s in (1.6, 7.0, f.L - 10.6, f.L - 5.2):       # brick planters with clipped shrubs
            f.block(g, s, s + 3.6, .1, .68, 2.7, 3.9, 'brick', PIER, 'd')
            f.block(g, s - .06, s + 3.66, .68, .8, 2.64, 3.96, 'concrete', STONE)
            for i in range(4):
                p_ = f.pt(s + .5 + i * .87, .8, 3.3)
                g.lathe([(.42, .8), (.46, 1.05), (.3, 1.32), (0, 1.45)], n=7, center=(p_[0], p_[1]), slot='wood',
                        color=('#3d5232', '#465a38', '#37492e')[i % 3], smooth=True)
            f.block(g, s + .5, s + 3.1, .5, .58, 3.96, 4.14, 'wood', '#7a5a3c', '')
        for s in (-2.4, 5.6, f.L - 5.8, f.L + 2.2):       # lamp posts
            p_ = f.pt(s, 0, 3.4)
            g.tube((p_[0], p_[1], .1), (p_[0], p_[1], 3.6), .07, .05, n=6, slot='metal', color='#35383a')
            g.box(p_[0] - .2, p_[0] + .2, p_[1] - .2, p_[1] + .2, 3.6, 3.95, 'lit_glass', '#efdcab')
            g.box(p_[0] - .26, p_[0] + .26, p_[1] - .26, p_[1] + .26, 3.95, 4.02, 'metal', '#35383a')
    if lod == 0:
        for i in range(6):                                # bicycle hoops beside the north door
            s = N.L * .5 + 6.0 + i * .7
            for v in (1.2, 2.2):
                g.tube(N.pt(s, .1, v), N.pt(s, .9, v), .035, n=5, slot='metal', color='#8a8d8f', caps=False)
            g.tube(N.pt(s, .9, 1.2), N.pt(s, .9, 2.2), .035, n=5, slot='metal', color='#8a8d8f')
        for f, mid in ((N, N.L * .5), (E, E.L * .5)):     # soffit band and piers flanking the doors
            for s in (mid - 5.4, mid + 4.9):
                f.block(g, s, s + .5, .1, 5.7, -.05, .3, 'concrete', CONC, 'd')

    # south face ground: blank behind the low wing
    a0, a1 = R[13], R[18]
    wing = [R[13], R[14], R[15], R[16], R[17], R[18], (R[18][0], -14.2), (R[13][0], -14.2)]
    for k, f in enumerate(edges(wing)):
        if k == 6:
            continue
        holes = []
        if f.L > 6:
            n = int(f.L // 2.6)
            holes = [(1.0 + i * (f.L - 2.0) / n + .25, 1.0 + (i + 1) * (f.L - 2.0) / n - .25, .7, 3.0) for i in range(n)]
        f.wall(g, -1.2, 4.3, 'brick', BRICK, holes)
        for a, c, z0, z1 in holes:
            if lod:
                f.quad(g, a, c, z0, z1, -.05, 'glass', GLASS[1])
            else:
                f.window(g, a, c, z0, z1, .3, 'brick', DARK, frame=FRAME, mull=1, trans=(2.4,))
        if lod == 0:
            f.block(g, -.03, f.L + .03, 3.85, 4.42, -.25, .12, 'concrete', STONE)
    cap(g, wing, 4.05, 'roof_membrane', '#6c6a66')
    # roof decks
    south = [R[i] for i in range(5, 12)] + [(R[11][0], -14.42), (R[20][0], -14.36)] + [R[i] for i in range(20, 27)] + [(16.83, 9.0), (-17.03, 9.0)]
    north = [(-17.03, 9.0), (16.83, 9.0)] + [R[i] for i in range(27, 34)] + [R[i] for i in range(0, 5)]
    cap(g, south, TOP_S - .6, 'roof_membrane', '#777470')
    cap(g, north, TOP_N - .7, 'roof_membrane', '#6f6c68')
    # the step between the decks
    Face((16.83, 9.0), (-17.03, 9.0)).wall(g, TOP_N - .7, TOP_S, 'brick', BRICK)
    if lod == 0:
        Face((-17.03, 9.0), (16.83, 9.0)).wall(g, TOP_S - .6, TOP_S, 'brick', SPAN)
        Face((16.83, 9.0), (-17.03, 9.0)).block(g, .45, 33.4, TOP_S - .25, TOP_S + .1, -.35, .1, 'concrete', STONE)
    # two roof houses up to 94 m
    for u0, u1 in ((-10.7, -3.6), (2.6, 9.9)):
        g.box(u0, u1, 8.2, 12.7, TOP_N - .8, 93.6, 'brick', SPAN, 'd')
        g.box(u0 - .2, u1 + .2, 8.0, 12.9, 93.6, 94.0, 'concrete', CONC)
        if lod == 0:
            for i in range(4):
                x = u0 + .7 + i * 1.6
                g.box(x, x + 1.0, 12.7, 12.76, 91.0, 92.6, 'metal', '#4a4a48', 'fd')
    if lod == 0:
        for u, v in ((-11, -3), (-6, -7), (8, -4), (3, -9)):
            g.box(u - 1.3, u + 1.3, v - .9, v + .9, 90.25, 91.7, 'metal_panel', '#8b8d8b', 'd')
            g.tube((u - .5, v, 91.7), (u - .5, v, 92.2), .45, n=8, slot='metal', color='#5d5f5e')
        for u, v, h in ((-7, 10.4, 98.5), (6, 10.4, 97.0)):
            g.tube((u, v, 94.0), (u, v, h), .09, .04, n=6, slot='metal', color='#8a8c8e')
        for u, v in ((-13, 15), (12, 14)):
            g.box(u - .8, u + .8, v - .8, v + .8, 86.85, 88.2, 'metal_panel', '#85857f', 'd')
    place(m, g, DEG)
