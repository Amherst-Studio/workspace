"""Echo Hill townhouses, two rows of six joined at an angle by a low link (toa-16629), Amherst. Family: out/research/east-apartments-family.md.

MEASURED (laser scan): west row turned -3.5 degrees, gable ridge 9.13 m over the scan's zero, main floor 1.42, decks at 1.44; east
 row turned 31 degrees, ridge 9.43, main floor 1.7, decks at 1.75; pitch .42; six houses 6 to 6.8 m wide in each row, in pairs with
 small shifts; the link a low gable along the west row's line, ridge 5.7, eaves about 4.1, with a level patch at about 1.65 behind it.
 FOUND (listing photos of the complex): the family look. INFERRED: carports under the decks; the patch behind the link as a terrace.
 MADE UP: the link's doors and windows, yard-side openings, end walls, roof pipes, door colours.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_east_apartments_common import *

NAME = 'cloud_east_apartments_block_16629'; IDS = ['toa-16629']
SEAT = {'toa-16629': -0.4}
GROUND = {0: [0.87, 0.93, 1.04], 1: [1.04, 1.24], 2: [1.24, 1.17, 1.24, 1.21, 1.23, 1.33], 3: [1.33, 1.34], 4: [1.34, 1.24, 1.38], 5: [1.38, 1.14, 0.30], 6: [0.30, 0.32], 7: [0.32, -0.65], 8: [-0.65, -0.95, -1.08, -1.13, -1.15, -1.18, -1.21, -1.16], 9: [-1.16, -1.23], 10: [-1.23, -1.29], 11: [-1.29, -1.32, -1.33, -1.33, -1.34, -1.35, -1.36, -1.35], 12: [-1.35, -0.41, 0.68, 0.95], 13: [0.95, 0.94, 0.97], 14: [0.97, 0.93], 15: [0.93, 0.95, 0.98, 1.06, 1.05], 16: [1.05, 0.87]}
WEST = dict(angle=-3.5, cuts=[-40.15, -33.7, -27.6, -21.45, -15.3, -9.2, -3.0], floor=1.42,
    step=[(-.31, 0), (-.31, 0), (.2, 0), (.2, 0), (-.1, 0), (-.1, 0)],
    front=-12.45, back=-1.7, ridge=(9.13, -7.13), pitch=.422, yard=3.7, deck=1.44, screen=3.3,
    brick=[BRICK, BRICK, '#804738', '#804738', '#774235', '#774235'],
    door=[WHITE, WHITE, '#d9dcd9', WHITE, '#6b3a35', WHITE], first=0, style=2, pier=.9,
    vents=[(-37.0, -9.2), (-30.6, -5.0), (-24.4, -9.0), (-18.2, -5.4), (-12.2, -8.8), (-6.0, -5.1)],
    ends=([(-9.6, 5.05, .9, 1.3), (-4.4, 2.4, .9, 1.2)], []), seat=SEAT['toa-16629'], ground=GROUND)
EAST = dict(angle=31.0, cuts=[1.2, 7.6, 13.75, 19.9, 26.1, 32.3, 39.1], floor=1.7,
    step=[(0, 0), (-.05, 0), (.2, 0), (.2, 0), (-.37, 0), (-.37, 0)],
    front=-15.55, back=-4.75, ridge=(9.43, -10.2), pitch=.422, yard=1.0, deck=1.75, screen=3.6,
    brick=[BRICK2, BRICK2, BRICK, BRICK, '#804738', '#804738'],
    door=[WHITE, '#3f4f5c', WHITE, WHITE, WHITE, '#d9dcd9'], first=1, style=4, pier=.95,
    vents=[(4.0, -8.2), (10.4, -12.6), (16.6, -8.0), (22.8, -12.4), (29.0, -8.6), (35.4, -12.2)],
    ends=([], [(-12.6, 5.35, .9, 1.3), (-7.4, 2.7, .9, 1.2)]), seat=SEAT['toa-16629'], ground=GROUND)

def build(b, lod, m, pieces):
    row(m, b, lod, WEST)
    row(m, b, lod, EAST)
    link(m, b, lod)

def edge(v):
    """u (west row's frame) of the east row's west end wall at v."""
    return 3.26 - 6.57 * (v + 2.6) / 9.6

def link(m, b, lod):
    """The one-storey link between the rows: a low gable, an entrance toward the south, a door to a small terrace behind."""
    f = Mesh(); g = slope(uv(b['ring'], WEST['angle']), GROUND, SEAT['toa-16629'])
    u0, vf, vb, vm, zr, s = -3.02, -9.95, -2.4, -6.15, 5.7, .41
    ze = zr - s * (vb - vm)
    low = round(min(g(u, v) for u in (u0, edge(vf)) for v in (vf, vb)) - .25, 2)
    zd = round(g(u0 + 3.6, vf) + .08, 2)
    def front(w, L):
        ops = [win(1.4, 1.3, zd + .95, zd + 2.15), win(6.9, 1.3, zd + .95, zd + 2.15), win(9.3, 1.3, zd + .95, zd + 2.15)]
        door = W(3.6, 1.05, zd, zd + 2.15, door=True, frame=SASH, leaf=WHITE, depth=.18)
        bwall(w, L, low, ze + .02, BRICK, ops + [door], lod)
        if lod: return
        for o in ops: brickwork(w, o, lod)
        bx(w, 2.85, 4.35, 0, .45, zd - .14, zd - .005, CONC, 'concrete')
        bx(w, 4.45, 4.57, 0, .1, zd + 1.6, zd + 1.9, IRON, 'metal')
        q(w, 4.47, 4.55, zd + 1.64, zd + 1.84, .105, '#f1e3ae', 'lit_glass')
    face(f, (u0, vf), (edge(vf), vf), front)
    zt = 1.66                                                                   # the terrace behind
    def rear(w, L):
        ops = [win(1.2, 1.2, zt + .95, zt + 2.1)]
        door = W(L - 1.6, .98, zt, zt + 2.12, door=True, frame=SASH, leaf=TRIM, depth=.16)
        bwall(w, L, low, ze + .02, BRICK2, ops + [door], lod)
        if not lod: brickwork(w, ops[0], lod)
    face(f, (edge(vb), vb), (u0, vb), rear)
    for v_e, sgn in ((vf - OV, -1), (vb + OV, 1)):
        z = zr - s * abs(v_e - vm)
        P = [(u0, v_e, z), (edge(v_e), v_e, z), (edge(vm), vm, zr), (u0, vm, zr)]
        f.poly(P if sgn < 0 else P[::-1], 'roof_asphalt', ROOF)
        F = [(u0, v_e, z - .17), (edge(v_e), v_e, z - .17), (edge(v_e), v_e, z), (u0, v_e, z)]
        f.poly(F if sgn < 0 else F[::-1], 'wood', TRIM)
        if not lod:
            vw = v_e - sgn * OV
            S_ = [(u0, v_e, z - .17), (u0, vw, z - .17), (edge(vw), vw, z - .17), (edge(v_e), v_e, z - .17)]
            f.poly(S_ if sgn < 0 else S_[::-1], 'wood', SOFFIT)
    T = [(u0, vb), (edge(vb), vb), (edge(1.6), 1.6), (u0, 2.1)]
    f.poly([(u, v, zt - .004) for u, v in T], 'concrete', CONC)
    nl = round(min(g(u0, 2.1), g(edge(1.6), 1.6)) - .25, 2)
    face(f, (edge(1.6), 1.6), (u0, 2.1), lambda w, L: bwall(w, L, nl, zt - .004, BRICK2, [], lod))
    a, c = (edge(1.6) - .05, 1.55), (u0 + .05, 2.04)
    if lod:
        for p0, p1 in ((a, c), (c, a)):
            f.poly([(*p0, zt), (*p1, zt), (*p1, zt + .95), (*p0, zt + .95)], 'wood', WOOD)
    else:
        for i in range(9):
            t = i / 8; u, v = a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t
            f.box(u - .04, u + .04, v - .04, v + .04, zt, zt + .9, 'wood', WOOD, 'd')
        f.tube((*a, zt + .95), (*c, zt + .95), .06, n=6, slot='wood', color=shade(WOOD, .85))
    m.add(f, yaw=math.radians(WEST['angle']))
