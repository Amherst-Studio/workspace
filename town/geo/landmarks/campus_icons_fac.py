"""Fine Arts Center (toa-10700), UMass Amherst. Kevin Roche John Dinkeloo and Associates, about 1972-75.

KNOWN (record; USGS 2015 lidar; web pages): raw poured concrete; a studio bridge about 196 x 12.5 m along the pond
side, raised over an entrance portico; studios in the bridge; concert hall, theatre and galleries behind.
From lidar: the bridge's flat edges at 15 m and its long sloped roof light rising to 20 m; the fly tower at 20 m,
concert hall 15 m, theatre 12.7 m with its pointed north end, wings at 6 to 9 m, and the saw-toothed walls of the
north-east wing (from the footprint).
INFERRED (memory, no photograph available): deep windows in the bridge between concrete fins, the pier rows, the
soffit beams and the board-formed ribs.
INVENTED: all window sizes, doors, canopy, steps, lamps, roof plant and the service side.
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from campus_icons_common import Face, place, turn, edges, cap, tone

NAME = 'campus_icons_fac'
IDS = ['toa-10700']
DEG = 17.6

C1, C2, C3, CD = '#a8a296', '#9e988c', '#b0aa9e', '#7f796f'
GL, FR, ROOF = '#2c3843', '#39393a', '#77736c'
U0, U1, VS, VN, SOFF, EDGE, NB = -99.6, 96.9, -32.4, -20.1, 9.0, 15.1, 32
BAY = (U1 - U0) / NB


def bridge(g, lod):
    south = Face((U0, VS), (U1, VS))
    north = Face((U1, VN), (U0, VN))
    L = U1 - U0
    for f, depth, top in ((south, .75, EDGE), (north, .4, 15.0)):
        holes = [(i * BAY + .7, (i + 1) * BAY - .7, 10.0, 14.25) for i in range(NB)]
        if lod:
            f.wall(g, SOFF, top, 'concrete', C1)
            for a, b, c, d in holes:
                f.quad(g, a, b, c, d, .03, 'glass', GL)
            continue
        f.wall(g, SOFF, top, 'concrete', C1, holes)
        for i, (a, b, c, d) in enumerate(holes):
            f.window(g, a, b, c, d, depth, 'concrete', C2, glass=GL, frame=FR, mull=3)
            f.block(g, a, b, 11.95, 12.3, -depth, -.12, 'concrete', C3, 'lr')          # studio floor slab
            x = a + (b - a) * (.33 if i % 3 else .62)
            f.block(g, x - .09, x + .09, c, d, -depth, .0, 'concrete', C3, 'ud')        # fin
            for k in range(3):                                                       # streaks under the sill
                x = a + .15 + ((i * 7 + k * 5) % 11) / 11 * (b - a - .7)
                f.quad(g, x, x + .12 + .09 * ((i + k) % 3), 9.45 + .12 * ((i * 3 + k) % 4), 10.0, .006 + .001 * k, 'concrete', CD)
            f.block(g, a - .12, b + .12, 14.25, 14.45, -.02, .32, 'concrete', C3, '')     # drip hood over each studio
        for i in range(NB + 1):                                                        # form joints
            f.quad(g, i * BAY - .04 if i else 0, i * BAY + .04 if i < NB else L, SOFF, top - .4, .009, 'concrete', CD)
        f.block(g, -.05, L + .05, top - .32, top + .12, -.5, .14, 'concrete', C3, back=True)
        f.block(g, -.05, L + .05, SOFF - .12, SOFF + .35, -.25, .12, 'concrete', C2, 'u')
    # soffit, ends, deck
    g.poly([(U0, VN, SOFF), (U1, VN, SOFF), (U1, VS, SOFF), (U0, VS, SOFF)], 'concrete', CD)
    prof = [(VS, SOFF), (VN, SOFF), (VN, 15.0), (-22.3, 15.0), (-22.3, 20.2), (-29.3, 14.6), (-29.3, EDGE), (VS, EDGE)]
    prof = [(VS, 13.9), (VN, 13.9)] + prof[2:]
    g.poly([(U1, v, z) for v, z in prof], 'concrete', C2)
    g.poly([(U0, v, z) for v, z in prof[::-1]], 'concrete', C2)
    for f in (Face((U1, VS), (U1, VN)), Face((U0, VN), (U0, VS))):      # ends of the bridge: one deep studio window
        hole = (1.3, f.L - 1.3, SOFF + 1.0, 13.4)
        f.wall(g, SOFF, 13.9, 'concrete', C2, [hole])
        if lod:
            f.quad(g, *hole, .03, 'glass', GL)
            continue
        f.window(g, *hole, 1.0, 'concrete', C1, glass=GL, frame=FR, mull=5, trans=(11.9,))
        for s in (.02, f.L - .62):                                       # cheek walls
            f.block(g, s, s + .6, SOFF - .1, 14.6, -.02, .55, 'concrete', C3)
    g.poly([(U0, VS, EDGE - .05), (U1, VS, EDGE - .05), (U1, -29.3, EDGE - .05), (U0, -29.3, EDGE - .05)], 'roof_membrane', ROOF)
    g.poly([(U0, -29.3, 14.6), (U1, -29.3, 14.6), (U1, -29.3, EDGE - .05), (U0, -29.3, EDGE - .05)][::-1], 'concrete', C2)
    g.poly([(U0, -22.3, 14.95), (U1, -22.3, 14.95), (U1, VN, 14.95), (U0, VN, 14.95)], 'roof_membrane', ROOF)
    # the long sloped roof
    g.poly([(U0, -29.3, 14.6), (U1, -29.3, 14.6), (U1, -22.3, 20.2), (U0, -22.3, 20.2)], 'concrete', C1)
    Face((U1, -22.3), (U0, -22.3)).wall(g, 14.95, 20.2, 'concrete', C2)
    slope = lambda u, t, lift: (u, -29.3 + 7.0 * t - .62 * lift, 14.6 + 5.6 * t + .78 * lift)
    for i in range(NB):
        a, b = U0 + i * BAY + .55, U0 + (i + 1) * BAY - .55
        g.poly([slope(a, .1, .04), slope(b, .1, .04), slope(b, .9, .04), slope(a, .9, .04)], 'glass', '#313b42' if i % 3 else '#2a343c')
        if lod == 0:
            for k in (1, 2, 3):
                x = a + (b - a) * k / 4
                g.poly([slope(x - .05, .1, .08), slope(x + .05, .1, .08), slope(x + .05, .9, .08), slope(x - .05, .9, .08)], 'metal', FR)
            f = Face((U1, -22.3), (U0, -22.3))
            f.quad(g, U1 - b, U1 - a, 16.3, 18.9, .03, 'glass', GL)
            f.block(g, U1 - b - .15, U1 - a + .15, 18.9, 19.15, -.02, .35, 'concrete', C3)
    for i in range(0, NB + 1, 1 if lod == 0 else 2):          # ribs standing up between the lights
        x = min(max(U0 + i * BAY, U0 + .22), U1 - .22)
        A, B = [slope(x + s, .0, .0) for s in (-.2, .2)], [slope(x + s, 1.0, .0) for s in (-.2, .2)]
        C, D = [slope(x + s, .0, .9) for s in (-.2, .2)], [slope(x + s, 1.0, .9) for s in (-.2, .2)]
        g.poly([C[0], C[1], D[1], D[0]], 'concrete', C3)
        if lod == 0:
            g.poly([A[0], C[0], D[0], B[0]], 'concrete', C3)
            g.poly([C[1], A[1], B[1], D[1]], 'concrete', C3)
            g.poly([A[0], A[1], C[1], C[0]], 'concrete', C3)
    # piers: two rows of blades that spread into the underside
    for i in range(0, NB + 1, 2):
        x = min(max(U0 + i * BAY, U0 + .9), U1 - .9)
        for v0, v1 in ((-31.9, -28.9), (-23.6, -20.6)):
            w, h = .55, 1.25
            if lod:
                if v0 < -28:
                    g.box(x - .8, x + .8, v0, v1, -1.2, SOFF, 'concrete', C2, 'du')
                continue
            g.box(x - w, x + w, v0, v1, -1.2, 6.4, 'concrete', C2, 'du')
            g.box(x - w - .12, x + w + .12, v0 - .12, v1 + .12, -1.2, .45, 'concrete', CD, 'd')
            for s in (-1, 1):
                q = [(x + s * w, v0, 6.4), (x + s * h, v0, SOFF), (x + s * h, v1, SOFF), (x + s * w, v1, 6.4)]
                g.poly(q if s < 0 else q[::-1], 'concrete', C2)
            g.poly([(x - w, v0, 6.4), (x + w, v0, 6.4), (x + h, v0, SOFF), (x - h, v0, SOFF)], 'concrete', C2)
            g.poly([(x + w, v1, 6.4), (x - w, v1, 6.4), (x - h, v1, SOFF), (x + h, v1, SOFF)], 'concrete', C2)
        if lod == 0:                                         # cross beam
            g.box(x - .45, x + .45, -28.9, -23.6, SOFF - .7, SOFF, 'concrete', C3, 'ufb')
    if lod == 0:
        for i in range(NB):
            x = U0 + (i + .5) * BAY
            g.box(x - .22, x + .22, VS + .3, VN - .3, SOFF - .35, SOFF, 'concrete', C2, 'u')
            if i % 2:
                g.box(x - .25, x + .25, -26.5, -26.0, SOFF - .5, SOFF - .35, 'lit_glass', '#e8d6a4', 'u')


def mass(g, lod, poly, h, col, ribs=0.0, slots=None, top=ROOF, z0=-1.2, fin=.3):
    """A concrete volume: walls, coping, flat roof; ribs = spacing of vertical fins; slots = (z0,z1,width,gap)."""
    for k, f in enumerate(edges(poly)):
        if f.L < .05:
            continue
        holes = []
        if slots and f.L > slots[2] + 1.6:
            s0, s1, w, gap = slots
            n = max(1, int((f.L - 1.0) // (w + gap)))
            pad = (f.L - n * w - (n - 1) * gap) / 2
            holes = [(pad + i * (w + gap), pad + i * (w + gap) + w, s0, s1) for i in range(n)]
        shade = col if k % 2 == 0 else tone(col, .95)
        f.wall(g, z0, h, 'concrete', shade, holes)
        for a, b, c, d in holes:
            if lod:
                f.quad(g, a, b, c, d, .03, 'glass', GL)
                f.quad(g, a, b, c, d, -.02, 'concrete', shade)
            else:
                f.window(g, a, b, c, d, .45, 'concrete', tone(col, .88), glass=GL, frame=FR, mull=int((b - a) // 1.2))
        if lod == 0 and f.L > 1.5:
            f.block(g, .03, f.L - .03, h - .35, h + .1 + .004 * (k % 3), -.3, .1, 'concrete', C3, 'lr', back=True)
            z = 3.9
            while z < h - 1.5:                               # pour lines, broken at the openings
                if not any(c - .1 < z < d + .1 for a, b, c, d in holes):
                    f.quad(g, .1, f.L - .1, z, z + .07, .007, 'concrete', CD)
                z += 3.7
            if ribs and f.L > ribs * 1.5 and not holes:
                n = int(f.L / ribs)
                for i in range(1, n):
                    s = f.L * i / n
                    if fin <= .3:
                        f.block(g, s - .2, s + .2, .2, h - .9, -.02, fin, 'concrete', C3, 'd')
                    else:                                      # deep blade carrying a heavy roof beam
                        f.block(g, s - .28, s + .28, z0 + 1.2, h - 1.5, -.02, fin, 'concrete', '#bcb6aa', 'du')
                if fin > .3:
                    f.block(g, .25, f.L - .25, h - 1.5, h - .45 - .006 * (k % 3), -.02, fin + .2, 'concrete', C3, '')
            for i in range(int(f.L / 2.3)):                    # rain streaks below the coping
                s = .4 + i * 2.3 + (i * 13 + k * 7) % 9 * .16
                if s + .2 < f.L and not any(a - .2 < s < b + .2 and d > h - 2.6 for a, b, c, d in holes):
                    f.quad(g, s, s + .09 + (i % 3) * .06, h - .9 - (i * 5 + k) % 4 * .35, h - .35, .005, 'concrete', CD)
    cap(g, poly, h - .32, 'roof_membrane', top)


def build(b, lod, m, pieces):
    from mesh import Mesh
    g = Mesh()
    R = turn(b['ring'], DEG)
    bridge(g, lod)
    mass(g, lod, [(-75.8, -19.6), (-65.1, -19.6), (-65.0, 8.6), (-75.9, 8.6)], 20.2, C2, ribs=3.4, fin=.6)  # fly tower
    mass(g, lod, [(-65.3, -12), (-61, -17), (-45, -17), (-41, -12), (-41, 4.4), (-65.3, 3.7)], 12.7, C1, ribs=3.0)
    mass(g, lod, [(-65.0, 3.55), (-41.8, 3.4), (-40.2, 5.3), (-43.5, 8.5), (-46.5, 8.5), (-53.4, 15.6)], 9.8, C3,
         slots=(1.0, 7.6, 1.1, 1.7))
    mass(g, lod, [(-41.15, -17.2), (-23.6, -17.2), (-23.6, 3.45), (-41.15, 3.45)], 8.0, C2, slots=(2.2, 4.6, 2.6, .8))
    mass(g, lod, [(-39, -9.3), (-27, -9.3), (-27, .2), (-39, .2)], 12.3, C1, z0=7.6)
    mass(g, lod, [(-28.6, -17.4), (-17.55, -17.4), (-17.55, 21.4), (-22.0, 27.3), (-23.3, 27.1), (-23.3, 18.4),
                  (-27.2, 18.4), (-28.6, 3.2)], 7.7, C1, ribs=2.6)
    mass(g, lod, [(-17.4, -12), (22, -12), (22, 18.8), (-17.4, 18.8)], 15.0, C1, ribs=3.2, fin=1.25)          # concert hall
    mass(g, lod, [(21.8, -7.8), (34, -7.8), (37.6, -2.8), (37.6, 9.6), (34, 14.4), (21.8, 14.4)], 14.6, C3, ribs=2.4, fin=.7)
    mass(g, lod, [(-13.5, -8), (16, -8), (16, 13), (-13.5, 13)], 16.4, C2, z0=14.4)                          # roof of the auditorium
    mass(g, lod, [(20.95, 16.0), (34.2, 16.0), (34.2, 27.75), (20.95, 27.75)], 4.6, C2, slots=(1.0, 3.2, 2.2, .7))
    mass(g, lod, [(34.0, -17), (54.55, -17), (54.55, 30.55), (37.5, 30.55), (37.5, 21.4), (34.0, 21.4)], 3.1, C1,
         slots=(.5, 2.4, 2.4, 2.0))
    mass(g, lod, [(53.3, -20.3), (66.55, -20.3), (66.55, 18.4), (62.8, 18.4), (62.8, 20.9), (60.3, 18.4), (53.3, 18.4)],
         14.72, C2, slots=(8.8, 13.2, .7, 1.9))
    mass(g, lod, [(-84.4, -20.35), (-75.7, -20.35), (-75.7, -12.5), (-79.4, -10.0), (-84.4, -10.0)], 14.68, C1,
         slots=(8.8, 13.2, .7, 1.6))
    mass(g, lod, R[77:88], 8.9, C1, slots=(1.0, 6.8, 1.5, 1.4))                                              # north-west wing
    mass(g, lod, [(-94.85, -.9), (-79.3, -.9), (-79.3, 24.15), (-94.85, 24.1)], 6.2, C2, slots=(1.1, 4.4, 1.8, 1.6))
    mass(g, lod, [(-79.45, -.8), (-75.8, -.8), (-75.85, 29.0), (-79.45, 29.0)], 5.7, C3)
    # north-east wing with its saw-toothed studio walls
    ne = [R[47]] + R[102:131] + R[0:47]
    if lod:
        ne = [R[47], R[102], R[103], R[117], R[125], R[128], R[129], R[130], R[0], R[17]]
    for k, f in enumerate(edges(ne)):
        if f.L < .05:
            continue
        holes = []
        if lod and f.L > 6:
            holes = [(1.0, f.L - 1.0, 1.0, 6.6)]
        elif 1.6 < f.L < 6:
            holes = [(.35, f.L - .35, .9, 6.7)]
        elif f.L >= 9:
            n = int(f.L // 3.6)
            holes = [(.8 + i * (f.L - 1.6) / n + .4, .8 + (i + 1) * (f.L - 1.6) / n - .4, 4.6, 6.6) for i in range(n)]
        f.wall(g, -1.2, 8.05, 'concrete', C1 if k % 2 else C2, holes)
        for a, c, z0, z1 in holes:
            if lod:
                f.quad(g, a, c, z0, z1, -.05, 'glass', GL)
                continue
            f.window(g, a, c, z0, z1, .3, 'concrete', C2, glass=GL, frame=FR, mull=1, trans=(z0 + 1.6,))
        if lod == 0 and f.L > 1.2:
            f.block(g, .02, f.L - .02, 7.7, 8.15 + .005 * (k % 3), -.22, .08, 'concrete', C3, 'lr', back=True)
    cap(g, ne, 7.75, 'roof_membrane', ROOF)
    # entrance halls: one under the bridge, one on the north side
    for poly, front, h in (([(-17.3, -19.3), (22, -19.3), (22, -11.8), (-17.3, -11.8)], 0, 4.7),
                           ([(-17.45, 17.2), (20.8, 17.2), (20.8, 21.55), (-16.2, 21.55)], 2, 4.4)):
        fs = edges(poly)
        for k, f in enumerate(fs):
            if k != front:
                f.wall(g, -1.2, h, 'concrete', C2)
                continue
            a, c = 1.0, f.L - 1.0
            f.wall(g, -1.2, h, 'concrete', C2, [(a, c, .15, h - .9)])
            f.reveal(g, a, c, .15, h - .9, .7, 'concrete', C3)
            f.quad(g, a, c, .15, h - .9, -.7, 'glass', '#384955')
            if lod:
                continue
            n = int((c - a) // 1.5)
            for i in range(n + 1):
                x = a + (c - a) * i / n
                f.block(g, x - .045, x + .045, .15, h - .9, -.7, -.58, 'metal', FR, 'ud')
            f.quad(g, a, c, 2.45, 2.57, -.62, 'metal', FR)
            for i in (n // 2 - 3, n // 2 - 2, n // 2 + 1, n // 2 + 2):
                x = a + (c - a) * i / n
                w = (c - a) / n
                f.quad(g, x + .05, x + w - .05, .15, 2.45, -.66, 'metal', '#4d5154')
                f.quad(g, x + .2, x + w - .2, .4, 2.25, -.64, 'glass', '#5a6d78')
                f.block(g, x + w - .28, x + w - .2, 1.0, 1.35, -.64, -.56, 'metal', '#c2c4c4')
        cap(g, poly, h - .25, 'roof_membrane', ROOF)
        if lod == 0:
            f = fs[front]
            f.block(g, .2, f.L - .2, h - .25, h + .15, -.25, .12, 'concrete', C3, back=True)
    front = edges([(-17.45, 17.2), (20.8, 17.2), (20.8, 21.55), (-16.2, 21.55)])[2]
    if lod == 0:
        mid = front.L / 2
        front.block(g, mid - 8, mid + 8, 3.5, 3.95, -.1, 2.6, 'concrete', C3)
        for s in (mid - 7.4, mid - 2.6, mid + 2.6, mid + 7.4):
            front.block(g, s - .18, s + .18, 0, 3.5, 2.0, 2.4, 'concrete', C2, 'ud')
        for k in range(3):
            front.block(g, mid - 10 + k * .06, mid + 10 - k * .06, -.3, .15 - k * .05, k * .45 + .02, k * .45 + .47,
                        'concrete', tone(C2, 1 - .05 * k), 'd')
        for s in (mid - 5, mid, mid + 5):
            front.block(g, s - .3, s + .3, 3.4, 3.5, .8, 1.4, 'lit_glass', '#ecd9a6', 'u')
        # service side: loading dock and louvres behind the fly tower, roof plant, paving under the bridge
        west = Face((-75.9, 8.6), (-75.8, -.8))
        west.block(g, 1.2, 7.8, -.3, 1.0, -.02, 1.6, 'concrete', CD, 'd')
        west.block(g, 2.0, 6.4, 1.0, 4.6, -.02, .06, 'metal', '#6f7370', 'd')
        for i in range(11):
            west.quad(g, 2.05, 6.35, 1.2 + i * .3, 1.23 + i * .3, .066, 'metal', '#45484a')
        fly = Face((-75.9, 8.6), (-75.9, -19.6))
        north = Face((-65.0, 8.6), (-75.9, 8.6))
        for s in (1.4, 4.2, 7.0):
            north.block(g, s, s + 2.0, 12.0, 14.4, -.02, .09, 'metal', '#5f6260', 'd')
            for i in range(7):
                north.quad(g, s + .1, s + 1.9, 12.2 + i * .3, 12.32 + i * .3, .1, 'metal', '#37393a')
        g.tube((-76.05, 4, -.2), (-76.05, 4, 19.5), .12, n=6, slot='metal', color='#55585a', caps=False)
        for u, v, h, w in ((-33, -6, 12.0, 2.2), (-33, -13, 7.7, 1.8), (-86, 12, 5.9, 2.0), (-10, 2, 16.1, 1.6),
                           (10, 4, 16.1, 1.6), (29, 3, 14.3, 2.0), (45, 2, 2.8, 1.5), (73, 50, 7.75, 1.8), (-90, 37, 8.6, 1.8),
                           (59, 2, 14.55, 1.6), (-57, -5, 12.4, 2.4)):
            g.box(u - w / 2, u + w / 2, v - w / 3, v + w / 3, h - .05, h + 1.3, 'metal_panel', '#8d8f8c', 'd')
            g.tube((u, v, h + 1.3), (u, v, h + 1.6), w * .2, n=8, slot='metal', color='#5c5f60')
        g.box(U0 + .5, U1 - .5, VS + .2, VN - .1, -.6, .08, 'concrete', '#8b877f', 'd')
        for k in range(3):                                   # long steps down toward the pond
            g.box(U0 + 6 - .3 * k, U1 - 6 + .3 * k, VS - .2 - .55 * (k + 1), VS + .2 - .55 * k, -1.2, -.02 - .15 * k, 'concrete', tone('#99948a', 1 - .05 * k), 'd')
        for i in range(1, NB, 2):
            x = U0 + (i + .5) * BAY
            if i % 4 == 1:                                   # concrete benches with timber seats
                for dx in (-1.3, .9):
                    g.box(x + dx, x + dx + .4, -26.6, -25.9, .08, .45, 'concrete', CD, 'd')
                g.box(x - 1.6, x + 1.6, -26.65, -25.85, .45, .55, 'wood', '#7c5c3e')
            else:                                            # bicycle hoops
                for k in range(5):
                    xx = x - 1.6 + k * .8
                    for v in (-26.6, -25.8):
                        g.tube((xx, v, .08), (xx, v, .9), .035, n=5, slot='metal', color='#83878a', caps=False)
                    g.tube((xx, -26.6, .9), (xx, -25.8, .9), .035, n=5, slot='metal', color='#83878a')
        for i in range(2, NB, 4):                            # bollard lights along the front edge
            x = U0 + (i + .5) * BAY
            g.tube((x, VS + .5, .08), (x, VS + .5, .95), .11, n=8, slot='metal', color='#3c3f41')
            g.tube((x, VS + .5, .95), (x, VS + .5, 1.12), .13, n=8, slot='lit_glass', color='#ecd9a6')
    place(m, g, DEG)
