"""Prescott House, a third block of student mods of Hampshire College, Amherst, toa-451 (family builder:
cloud_hampshire_college_prescott_common.py; sources and looks: out/research/toa-435.md).

MEASURED (2015 public laser scan): the long middle gable and the shorter north gable (ridges 15.2 m, 45 degrees) set side by side, the
 low gabled wing at the south end (ridge 9.7 m), the terraces at 8.7 m, the low flat rooms (3.3 m), the mono-pitch head at the north
 end and the galleries at 5.8 m. MEASURED (record and ground file): outline, stair places, ground along the walls.
INFERRED: the materials and colours of the family's pictures (none is known to show this block), floors of 2.9 m, the court side being
 the one with the galleries and stairs (it faces west).
MADE UP: every window and door, how high the block goes on each wall, the cream wall behind the middle gallery, the two stair flights
 running straight on, the flight from the low roof, lamps, downspouts, meters, bench, notice board.
LEFT OUT: the scan shows a flat piece at 8.7 m running from the court side towards the next block; it lies outside the record.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_hampshire_college_prescott_common import *

NAME = 'cloud_hampshire_college_prescott_c'
IDS = ['toa-451']

L0, L1, L2, L3 = 0.0, 2.9, 5.8, 8.7
S, E, N, W_ = 'S', 'E', 'N', 'W'


def M(n, u, v, prof, **k):
    return dict(n=n, u=u, v=v, prof=prof, **k)


def flat(n, u, v, z, **k):
    return M(n, u, v, [(v[0], z), (v[1], z)], **k)


def win(side, at, w, level, h=1.35, sill=.9):
    return (side, 'win', at, w, level + sill, level + sill + h)


def column(side, at, w, levels):
    """The same window on several floors."""
    return [win(side, at, w, l) for l in levels]


def strip(side, at, w, z0, z1):
    return (side, 'strip', at, w, z0, z1)


def door(side, at, level):
    return (side, 'door', at, level)


def glass(side, at, w, level, h=1.7, sill=.6):
    return (side, 'glass', at, w, level + sill, level + sill + h)


ALL = (L0, L1, L2)

MASSES = [
    # low gabled wing at the south end
    M('g1', (-22.1, -19.4), (-7.4, 0.0), [(-7.4, 6.4), (-3.9, 9.7), (0.0, 6.0)], brick=dict(S=2.9, N=2.9, W=5.8)),
    M('g2', (-19.4, -17.5), (-8.3, 0.0), [(-8.3, 5.6), (-3.9, 9.7), (0.0, 6.0)], brick=dict(S=5.8, N=2.9)),
    M('g2n', (-17.5, -13.3), (-8.3, 2.0), [(-8.3, 5.6), (-3.9, 9.7), (2.0, 3.8)], brick=dict(S=5.8, N=2.9)),
    M('g3', (-13.3, -10.3), (-7.4, -1.6), [(-7.4, 6.6), (-3.9, 9.7), (-2.9, 8.7), (-1.6, 8.7)], brick=dict(S=2.9)),
    flat('g_bay', (-10.3, -9.1), (-6.6, -4.6), 3.3),
    flat('t1', (-13.3, -11.9), (-1.6, 4.5), 8.7, brick=5.8),
    flat('t1b', (-11.9, -10.3), (-1.6, 0.0), 8.7, brick=5.8),
    flat('w1', (-17.5, -13.3), (2.0, 4.5), 3.3),
    M('b0', (-11.9, -10.3), (0.0, 4.5), [(0.0, 9.2), (3.0, 12.6), (4.5, 11.2)], brick=8.7),
    flat('w2', (-13.3, -10.3), (4.5, 9.0), 3.3),
    # long middle gable
    M('b1', (-10.3, -8.1), (-1.6, 9.0), [(-1.6, 11.0), (2.6, 15.2), (9.0, 9.1)], brick=dict(S=2.9, N=2.9, W=8.7)),
    M('b1n', (-8.1, -6.3), (-1.6, 10.0), [(-1.6, 11.0), (2.6, 15.2), (10.0, 8.2)], brick=dict(S=5.8, N=5.8, E=2.9, W=2.9)),
    M('b2', (-6.3, -4.5), (-1.6, 6.7), [(-1.6, 11.0), (2.6, 15.2), (6.7, 11.1)], cream='N', brick=dict(S=8.7, N=0.0)),
    M('b3', (-4.5, 0.7), (-0.6, 6.7), [(-0.6, 12.0), (2.6, 15.2), (6.7, 11.1)], cream='N', brick=dict(S=2.9, N=0.0)),
    M('b4', (0.7, 2.7), (-1.5, 6.7), [(-1.5, 11.1), (2.6, 15.2), (6.7, 11.1)], cream='N', brick=dict(S=5.8, N=0.0)),
    M('b5', (2.7, 6.4), (-1.5, 8.2), [(-1.5, 11.1), (2.6, 15.2), (8.2, 9.6)], brick=dict(S=2.9, N=5.8, E=2.9, W=2.9)),
    M('b6', (6.4, 7.0), (0.1, 8.2), [(0.1, 12.7), (2.6, 15.2), (8.2, 9.6)], brick=dict(E=5.8, N=5.8)),
    flat('b_bay1', (-7.7, -5.6), (-2.6, -1.6), 3.3),
    flat('b_bay2', (1.8, 3.9), (-2.7, -1.5), 3.3),
    # low rooms north-west of the middle gable
    flat('n1', (7.0, 9.9), (4.4, 9.0), 3.3),
    # north gable
    flat('c_bay', (5.3, 6.4), (-6.6, -4.5), 3.3),
    M('c1', (6.4, 9.2), (-7.4, 0.1), [(-7.4, 11.7), (-3.9, 15.2), (0.1, 11.2)], brick=dict(S=8.7, W=5.8)),
    M('c2', (9.2, 13.7), (-8.3, 1.6), [(-8.3, 10.8), (-3.9, 15.2), (1.6, 9.7)], brick=dict(S=2.9, N=8.7)),
    M('c3', (13.7, 15.4), (-8.3, 0.1), [(-8.3, 10.8), (-3.9, 15.2), (0.1, 11.2)], brick=dict(S=2.9, N=5.8)),
    M('c4', (15.4, 18.4), (-7.4, 0.1), [(-7.4, 11.7), (-3.9, 15.2), (0.1, 11.2)], brick=dict(S=5.8, E=5.8, N=2.9)),
    flat('t2', (7.0, 9.2), (0.1, 4.4), 8.7, brick=5.8),
    flat('t3', (9.2, 13.7), (1.6, 4.4), 8.7, brick=5.8),
    # north end: flat room and mono-pitch head
    flat('e1', (18.4, 21.5), (-4.8, 1.6), 3.3, brick=2.9),
    M('e2', (21.5, 24.4), (-4.8, 1.6), [(21.5, 5.2), (22.6, 6.0), (24.4, 4.1)], axis='u', brick=dict(S=2.9, N=2.9, E=2.9, W=2.9)),
]

ALL = (L0, L1, L2)

OPEN = {
    # low wing
    'g1': [win(S, -20.8, 1.2, L0), win(S, -20.8, 1.2, L1), strip(W_, -3.7, 1.2, .7, 8.2), *column(W_, -6.0, .9, (L0, L1)),
           *column(W_, -1.4, .9, (L0,)), win(N, -20.8, 1.2, L1, 1.2, 1.0)],
    'g2': [*column(S, -18.45, 1.3, (L0,)), win(S, -18.45, 1.1, L1, 1.1, .8), door(N, -18.5, L0), win(N, -18.4, 1.2, L1, 1.1, .8)],
    'g2n': [*column(S, -16.0, 1.5, (L0,)), *column(S, -14.4, 1.2, (L0,)), win(S, -16.4, 1.1, L1, 1.1, .8), win(S, -14.6, 1.1, L1, 1.1, .8),
            ],
    'g3': [*column(S, -11.9, 1.3, (L0, L1))],
    'g_bay': [win(E, -5.6, 1.0, L0)],
    't1': [win(W_, 3.2, 1.1, L2)],
    'w1': [win(W_, 3.3, 1.6, L0, 1.3, .9), door(N, -16.4, L0), win(N, -14.6, 1.0, L0)],
    'w2': [win(N, -11.8, 1.4, L0), win(W_, 6.8, 1.2, L0)],
    # middle gable, back (east): paired and single room windows
    'b0': [door(W_, 2.3, L3 + .05), win(W_, 3.7, .7, L3, 1.1, .7)],
    'b1': [*column(S, -9.2, 1.2, ALL), win(W_, 6.4, 1.1, L2), win(W_, 6.4, 1.1, L3, 1.0, .5), win(W_, 7.4, 1.1, L1),
           *column(N, -9.2, 1.1, (L1,)), *column(W_, -.3, .9, (L3,))],
    'b1n': [*column(N, -7.2, 1.1, (L0, L1)), strip(E, 8.4, 1.0, .7, 5.3), *column(S, -6.9, .8, (L1, L2))],
    'b2': [*column(S, -5.1, .9, ALL), win(S, -5.2, 1.2, L3, 1.1, .6), glass(N, -5.4, 1.4, L0, 1.9, .45), door(N, -5.4, L2),
           win(N, -5.4, 1.1, L1), win(N, -5.4, 1.2, L3, 1.1, .55)],
    'b3': [*column(S, -3.1, 1.2, ALL), *column(S, -.8, 1.2, ALL), win(S, -1.9, 2.2, L3, 1.1, .7),
           door(N, -3.4, L0), glass(N, -1.0, 2.8, L0, 1.9, .45), glass(N, -3.0, 1.4, L1), door(N, -1.4, L1), win(N, .0, .9, L1),
           door(N, -3.5, L2), win(N, -1.9, 1.2, L2), door(N, -.3, L2), win(N, -3.0, 1.5, L3, 1.1, .55), win(N, -.7, 1.5, L3, 1.1, .55)],
    'b4': [strip(S, 1.3, .7, .7, 8.3), door(N, 2.0, L0), win(N, 1.8, 1.2, L1), win(N, 1.8, 1.2, L2), win(N, 1.7, 1.2, L3, 1.1, .55)],
    'b_bay1': [win(S, -6.65, 1.1, L0, 1.2, 1.0)],
    'b_bay2': [door(S, 2.55, L0), win(S, 3.45, .5, L0, .9, 1.3)],
    'b5': [*column(S, 4.9, 1.3, ALL), *column(S, 3.3, .9, (L1, L2)), *column(N, 4.0, 1.1, ALL), strip(N, 5.6, 1.2, .7, 8.3)],
    'b6': [win(E, 6.0, 1.1, L2), door(E, 2.2, L3 + .05)],
    'n1': [door(N, 7.8, L0), win(N, 9.2, .8, L0, .9, 1.3)],
    # north gable
    'c_bay': [win(S, 5.85, .7, L0, .9, 1.3)],
    'c1': [*column(S, 7.9, 1.2, (L0, L1, L2, L3))],
    'c2': [*column(S, 10.6, 1.4, ALL), *column(S, 12.5, .9, ALL), win(S, 11.3, 2.4, L3, 1.0, .5),],
    'c3': [strip(S, 14.55, 1.2, .7, 10.2), door(N, 14.4, L2), *column(N, 14.5, .9, (L0, L1))],
    'c4': [*column(S, 16.9, 1.2, ALL), win(S, 16.9, 1.2, L3, 1.15, .7), (E, 'win', -3.9, .8, 11.9, 13.3),
           strip(E, -2.4, 1.3, 3.6, 11.0), win(E, -5.6, 1.1, L2), win(E, -5.6, 1.1, L3, 1.2, .6), win(N, 17.0, 1.3, L1),
           win(N, 17.0, 1.3, L2), door(N, 16.5, L0)],
    't2': [door(N, 8.4, L2), *column(N, 8.4, 1.0, (L1,))],
    't3': [*column(N, 10.5, 1.2, ALL), *column(N, 12.6, 1.2, ALL)],
    # north end
    'e1': [door(N, 19.3, L0), win(N, 20.6, .9, L0, .9, 1.3), win(S, 19.9, 1.5, L0)],
    'e2': [win(E, -3.3, 1.2, L0), win(E, .1, 1.2, L0), win(N, 22.9, 1.1, L0), win(S, 22.9, 1.1, L0)],
}

WALKS = [(-6.3, -4.7, 6.7, 11.0, L2, 'EW'), (-6.6, -4.7, 11.08, 12.45, L2, 'EN'), (-4.7, 1.5, 6.7, 7.7, L2, 'N'),
         (1.5, 2.7, 6.7, 12.2, L2, 'EWN'), (-9.45, -9.25, 10.9, 12.3, L1, 'NS'),
         (13.7, 15.6, 0.1, 4.8, L2, 'EWN')]

STAIRS = [((-6.6, 11.6), (-9.2, 11.6), L2, L1, 1.1), ((-9.5, 11.6), (-12.3, 11.6), L1, L0, 1.1),   # court: two flights straight on
          ((8.4, 9.12), (8.4, 12.2), 3.36, L0, 1.1)]                                                 # down from the low roof

# ground along the walls (rows of scan/ground-hampshire-college.txt, by edge of the record ring)
WALLS = {0: [-0.0, -0.01], 1: [-0.01, -0.01], 2: [-0.01, -0.03], 3: [-0.03, -0.03], 4: [-0.03, -0.01], 5: [-0.01, 0.04], 6: [0.04, 0.01], 7: [0.01,
         -0.02], 8: [-0.02, -0.04], 9: [-0.04, -0.01], 10: [-0.01, -0.02], 11: [-0.02, 0.01], 12: [0.01, 0.01], 13: [0.01, -0.02], 14:
         [-0.02, -0.02], 15: [-0.02, -0.06], 16: [-0.06, -0.03], 17: [-0.03, 0.01], 18: [0.01, 0.03], 19: [0.03, -0.04], 20: [-0.04, -0.06],
         21: [-0.06, -0.1], 22: [-0.1, -0.09], 23: [-0.09, -0.1], 24: [-0.1, -0.09], 25: [-0.09, -0.1], 26: [-0.1, -0.13], 27: [-0.13,
         -0.08], 28: [-0.08, -0.12], 29: [-0.12, -0.03], 30: [-0.03, -0.25], 31: [-0.25, -0.29], 32: [-0.29, -0.08], 33: [-0.08, 0.02], 34:
         [0.02, 0.09], 35: [0.09, -0.23], 36: [-0.23, -0.19], 37: [-0.19, -0.51], 38: [-0.51, -0.49], 39: [-0.49, -0.47], 40: [-0.47,
         -0.47], 41: [-0.47, -0.39], 42: [-0.39, -0.36], 43: [-0.36, -0.49], 44: [-0.49, -0.48], 45: [-0.48, -0.48], 46: [-0.48, -0.46], 47:
         [-0.46, -0.25], 48: [-0.25, -0.31], 49: [-0.31, -0.07], 50: [-0.07, -0.22], 51: [-0.22, 0.01], 52: [0.01, 0.0], 53: [0.0, 0.01],
         54: [0.01, -0.0], 55: [-0.0, -0.0]}

PLAN = dict(
    angle=94.3, brick=2.9, seed=3, cap='#959da2', capslot='paint', texture=(.56, .5), walls=WALLS, masses=MASSES, open=OPEN,
    walks=WALKS, stairs=STAIRS,
    vents=[('g2n', -16.4, -5.6), ('b1', -9.0, .6), ('b3', -3.6, 1.0), ('b3', -.2, 4.4), ('b5', 4.6, 4.6), ('c1', 8.0, -2.2),
           ('c2', 11.8, -5.8), ('c4', 16.8, -1.8)],
    rails=[(-13.2, 4.4, -10.4, 4.4, 8.7), (-13.2, -1.5, -13.2, 4.4, 8.7), (7.7, 4.3, 13.6, 4.3, 8.7), (7.1, 8.9, 7.7, 8.9, 3.3),
           (9.2, 4.5, 9.8, 4.5, 3.3), (9.8, 4.5, 9.8, 8.9, 3.3)],
    lamps=[(N, -2.5, 6.7, 2.45), (N, -2.5, 6.7, 8.2), (N, -17.5, 4.5, 2.4), (N, 20.0, 1.6, 2.4), (S, 3.2, -2.7, 2.4),
           (N, 9.0, 9.0, 2.45), (N, 15.8, 0.1, 2.4)],
    pipes=[(S, -19.2, -8.3, .1, 5.3), (S, -10.0, -1.6, 3.4, 10.7), (S, 6.0, -1.5, .1, 10.8), (S, 18.2, -7.4, .1, 11.4),
           (N, -10.1, 9.0, 3.4, 8.8), (S, 6.6, -7.4, .1, 11.4)],
    things=[('step', 1.4, 2.9, -3.4, -2.7, -.6, .06), ('bench', -.2, 1.3, 6.9, 7.4, -.4, .07),
            ('boardn', .55, 1.3, 6.7, 6.79, 1.0, 1.9), ('platen', -2.55, -2.2, 6.7, 6.73, 1.55, 1.8),
            ('meter', -22.35, -22.1, -5.2, -4.7, .9, 1.6), ('meter', -22.35, -22.1, -2.4, -1.9, .9, 1.6),
            ('meter', 24.4, 24.65, -2.0, -1.5, .9, 1.6)],
)

build = mod(PLAN)
