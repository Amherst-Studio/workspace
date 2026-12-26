"""Prescott House, a second block of student mods of Hampshire College, Amherst, toa-441 (family builder:
cloud_hampshire_college_prescott_common.py; sources and looks: out/research/toa-435.md).

MEASURED (2015 public laser scan): the three gabled masses in a diagonal row (ridges 15.2 m, 45 degrees), each with its own eaves and
 the places where one slope runs on down to a terrace (8.7 m) or stops over a gallery; low flat rooms with a mono-pitch head at both
 ends (3.3 and 6.0 m); the galleries at 5.8 m. MEASURED (record and ground file): outline, stair places, ground along the walls, which
 falls about 1.2 m at the north end.
INFERRED: the materials and colours of the family's pictures (none is known to show this block), floors of 2.9 m, the court side being
 the one with most galleries and stairs (it faces west).
MADE UP: every window and door, how high the block goes on each wall, the cream wall behind the middle gallery, the switchback form of
 the stairs, lamps, downspouts, meters, bench, notice board.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_hampshire_college_prescott_common import *

NAME = 'cloud_hampshire_college_prescott_b'
IDS = ['toa-441']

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
    # south gable block
    M('a1', (-20.2, -15.6), (-11.6, -4.0), [(-11.6, 11.7), (-8.1, 15.2), (-4.0, 11.1)], brick=dict(S=5.8, W=8.7, N=2.9)),
    M('a2', (-15.6, -8.4), (-11.6, 0.2), [(-11.6, 11.7), (-8.1, 15.2), (-1.6, 8.7), (0.2, 8.7)],
      brick=dict(S=2.9, N=[(-15.6, -11.8, 5.8), (-11.8, -8.4, 8.7)], W=2.9)),
    flat('a_bay', (-17.7, -11.3), (-12.6, -11.3), 8.7, brick=8.7),
    # south end: flat room and mono-pitch head
    flat('w1', (-23.3, -20.2), (-8.9, -2.6), 3.3),
    M('w2', (-26.5, -23.3), (-8.9, -2.6), [(-26.5, 3.9), (-24.1, 6.0), (-23.3, 5.6)], axis='u', brick=dict(S=2.9, N=2.9, W=2.9)),
    flat('nw', (-11.8, -9.2), (0.0, 4.9), 3.3),
    # middle block
    M('b1', (-9.2, -4.6), (-5.8, 5.5), [(-5.8, 10.9), (-1.5, 15.2), (5.5, 8.2)], brick=dict(S=5.8, N=2.9, W=5.8, E=2.9)),
    M('b2', (-4.6, -2.7), (-5.8, 2.6), [(-5.8, 10.9), (-1.5, 15.2), (2.6, 11.1)], cream='N', brick=dict(S=2.9, N=0.0)),
    M('b3', (-2.7, 2.4), (-4.8, 2.6), [(-4.8, 11.9), (-1.5, 15.2), (2.6, 11.1)], cream='N', brick=dict(S=8.7, N=0.0)),
    M('b4', (2.4, 4.4), (-5.8, 2.6), [(-5.8, 10.9), (-1.5, 15.2), (2.6, 11.1)], cream='N', brick=dict(S=2.9, N=0.0)),
    M('b5', (4.4, 8.8), (-5.8, 6.9), [(-5.8, 10.9), (-1.5, 15.2), (5.0, 8.7), (6.9, 8.7)], brick=dict(S=5.8, N=5.8, E=2.9, W=2.9)),
    flat('b_bay1', (-6.0, -4.0), (-6.7, -5.6), 8.7, brick=5.8),
    flat('b_bay2', (3.6, 5.8), (-6.8, -5.6), 8.7, brick=2.9),
    # north gable block
    M('c1', (8.5, 11.4), (-2.6, 12.6), [(-2.6, 8.7), (2.7, 8.7), (9.2, 15.2), (12.6, 11.8)], brick=dict(S=2.9, W=5.8, N=5.8)),
    M('c2', (11.4, 15.3), (0.3, 12.6), [(0.3, 8.7), (2.7, 8.7), (9.2, 15.2), (12.6, 11.8)], brick=dict(S=5.8, N=2.9)),
    M('c3', (15.3, 20.2), (4.8, 12.6), [(4.8, 10.8), (9.2, 15.2), (12.6, 11.8)], brick=dict(S=2.9, N=2.9, E=5.8)),
    flat('c_bay', (11.1, 17.4), (12.0, 13.0), 8.7, brick=5.8),
    # north end: flat room and mono-pitch head
    flat('e1', (19.7, 23.4), (2.0, 9.5), 3.3, brick=2.9),
    M('e2', (23.4, 26.3), (2.9, 9.5), [(23.4, 5.7), (24.1, 6.0), (26.3, 4.0)], axis='u', brick=dict(S=2.9, N=2.9, E=2.9, W=2.9)),
]

OPEN = {
    # the back (east side): a column of room windows about every three metres
    'a1': [*column(S, -18.95, 1.2, ALL), win(S, -18.95, 1.2, L3, 1.15, .7), strip(W_, -8.1, 1.3, 3.8, 11.3), (W_, 'win', -8.1, .8, 12.0, 13.4),
           door(N, -16.7, L2), win(N, -18.7, 1.3, L2), win(N, -18.7, 1.3, L3, 1.15, .6), *column(N, -16.9, 1.1, (L0, L1)),
           *column(W_, -10.2, .9, ALL)],
    'a2': [*column(S, -9.9, 1.1, ALL), win(S, -14.4, 1.0, L3, 1.15, .6), win(S, -10.6, 1.6, L3, 1.15, .6),
           strip(N, -14.0, 1.8, .7, 8.3), win(N, -10.4, 1.4, L1), win(N, -10.4, 1.4, L2)],
    'a_bay': [*column(S, -16.3, 1.5, ALL), *column(S, -12.8, 1.5, ALL), win(W_, -11.95, .6, L1)],
    'w1': [win(S, -21.8, 1.5, L0, 1.2, 1.0), door(N, -21.7, L0)],
    'w2': [win(W_, -7.2, 1.0, L0), win(W_, -4.3, 1.0, L0), win(S, -24.9, 1.1, L0)],
    'nw': [door(N, -10.9, L0), win(N, -9.9, .8, L0, .9, 1.3), win(W_, 2.4, 1.6, L0)],
    'b1': [*column(S, -7.4, 1.2, ALL), win(N, -7.7, 1.4, L0), win(N, -5.7, .9, L0), glass(N, -6.9, 2.4, L1), *column(N, -6.9, 1.6, (L2,))],
    'b_bay1': [*column(S, -5.0, 1.4, ALL)],
    'b2': [strip(N, -3.65, 1.0, .7, 5.3), door(N, -3.6, L2), win(N, -3.6, .9, L3, 1.2, .6), *column(S, -3.3, .9, ALL)],
    'b3': [door(N, -1.6, L0), glass(N, .7, 2.2, L0, 1.9, .45), glass(N, -1.0, 2.6, L1), door(N, 1.4, L1),
           win(N, -1.7, 1.2, L2), door(N, .1, L2), win(N, 1.7, 1.1, L2), win(N, -1.2, 1.6, L3, 1.1, .55), win(N, 1.0, 1.6, L3, 1.1, .55),
           *column(S, -1.4, 1.2, ALL), *column(S, 1.1, 1.2, ALL), win(S, -.15, 1.8, L3, 1.1, .7)],
    'b4': [*column(N, 3.4, 1.0, (L0, L1)), door(N, 3.6, L2), *column(S, 3.0, .8, ALL)],
    'b_bay2': [*column(S, 4.7, 1.4, ALL)],
    'b5': [*column(S, 7.3, 1.3, ALL), strip(N, 5.6, 1.6, .7, 8.3), win(N, 7.8, 1.0, L0), win(N, 7.8, 1.0, L1), door(N, 7.6, L2),
           *column(E, -4.2, 1.0, ALL)],
    'c1': [*column(S, 9.9, 1.2, ALL), door(W_, 11.4, L1), *column(W_, 8.4, 1.1, (L0, L1, L2)),
           (W_, 'win', 9.2, .8, 12.0, 13.4), strip(N, 9.7, 1.4, .7, 11.0)],
    'c2': [*column(S, 12.6, 1.2, ALL), strip(S, 14.3, 1.3, .7, 8.3)],
    'c_bay': [*column(N, 12.4, 1.2, ALL), *column(N, 14.2, 1.2, ALL), *column(N, 16.1, 1.2, ALL)],
    'c3': [door(S, 16.4, L2), win(S, 18.6, 1.4, L2), strip(S, 18.7, 1.6, .7, 5.4), door(S, 16.0, L0), win(S, 17.0, 2.0, L3, 1.2, .55),
           *column(N, 18.8, 1.2, ALL), win(N, 18.8, 1.2, L3, 1.15, .7),
           (E, 'win', 9.2, .8, 12.0, 13.4), strip(E, 10.9, 1.2, 3.6, 11.1), win(E, 7.0, 1.2, L2), win(E, 7.0, 1.2, L3, 1.2, .7)],
    'e1': [door(S, 21.2, L0), win(S, 22.6, .9, L0, .9, 1.3), win(N, 21.5, 1.5, L0)],
    'e2': [win(E, 4.6, 1.2, L0), win(E, 7.6, 1.2, L0), win(S, 24.8, 1.1, L0)],
}

WALKS = [(-17.8, -15.6, -4.0, 1.0, L2, 'EW'), (-19.8, -17.8, -4.2, -3.2, L2, 'SW'),
         (-4.6, -2.5, 2.6, 7.8, L2, 'EWN'), (-2.5, 4.4, 2.6, 3.6, L2, 'N'), (3.1, 4.4, 3.6, 6.7, L2, 'WN'), (-2.5, 3.1, 2.6, 3.6, L1, 'Nx'),
         (15.3, 17.4, 0.3, 4.8, L2, 'EW'), (6.6, 8.5, 10.7, 11.9, L1, 'WS')]

STAIRS = [((-17.8, .5), (-20.6, .5), L2, L1, 1.1), ((-20.6, 1.65), (-17.8, 1.65), L1, L0, 1.1),     # south court
          ((-4.6, 7.3), (-7.6, 7.3), L2, L1, 1.0), ((-7.6, 6.25), (-4.6, 6.25), L1, L0, 1.0),       # middle court
          ((7.35, 11.9), (7.35, 14.4), L1, L0, 1.3),                                                # up to the north block
          ((16.6, .3), (16.6, -3.6), L2, L1, 1.1), ((17.75, -3.6), (17.75, .3), L1, L0, 1.1)]       # back from the north gallery

# ground along the walls (rows of scan/ground-hampshire-college.txt, by edge of the record ring)
WALLS = {0: [-0.11, -0.12], 1: [-0.12, -0.08], 2: [-0.08, -0.08], 3: [-0.08, -0.04], 4: [-0.04, -0.03], 5: [-0.03, 0.02], 6: [0.02, -0.03], 7:
         [-0.03, -0.04], 8: [-0.04, -0.07], 9: [-0.07, -0.06], 10: [-0.06, -0.08], 11: [-0.08, -0.08], 12: [-0.08, -0.09], 13: [-0.09,
         -0.11], 14: [-0.11, -0.12], 15: [-0.12, -0.15], 16: [-0.15, -0.17], 17: [-0.17, -0.14], 18: [-0.14, -0.16], 19: [-0.16, -0.05], 20:
         [-0.05, -0.11], 21: [-0.11, -0.07], 22: [-0.07, -0.16], 23: [-0.16, -0.09], 24: [-0.09, -0.23], 25: [-0.23, -0.19], 26: [-0.19,
         -0.21], 27: [-0.21, -0.25], 28: [-0.25, -0.35], 29: [-0.35, -1.22], 30: [-1.22, -0.58], 31: [-0.58, -0.81], 32: [-0.81, -0.62], 33:
         [-0.62, -0.74], 34: [-0.74, -0.84], 35: [-0.84, -0.72], 36: [-0.72, -0.61], 37: [-0.61, -0.08], 38: [-0.08, -0.13], 39: [-0.13,
         0.01], 40: [0.01, -0.03], 41: [-0.03, -0.2], 42: [-0.2, -0.17], 43: [-0.17, -0.11], 44: [-0.11, -0.07], 45: [-0.07, 0.13], 46:
         [0.13, -0.08], 47: [-0.08, -0.02], 48: [-0.02, -0.07], 49: [-0.07, -0.07], 50: [-0.07, -0.15], 51: [-0.15, 0.01], 52: [0.01,
         -0.08], 53: [-0.08, -0.08], 54: [-0.08, -0.1], 55: [-0.1, -0.12], 56: [-0.12, -0.13], 57: [-0.13, -0.11]}

PLAN = dict(
    angle=77.5, brick=2.9, seed=2, cap='#959da2', capslot='paint', walls=WALLS, texture=(.56, .5), masses=MASSES, open=OPEN, walks=WALKS, stairs=STAIRS,
    vents=[('a1', -18.4, -6.0), ('a2', -13.0, -10.0), ('a2', -11.0, -5.2), ('b1', -7.0, .8), ('b3', .4, -3.0), ('b5', 6.4, 1.4),
           ('c1', 10.2, 7.0), ('c2', 13.4, 11.0), ('c3', 18.0, 7.2)],
    rails=[(-15.5, .1, -8.6, .1, 8.7), (4.5, 6.8, 8.7, 6.8, 8.7), (8.6, -2.5, 11.3, -2.5, 8.7), (11.5, .4, 15.2, .4, 8.7),
           (-11.7, 4.8, -9.3, 4.8, 3.3), (-11.7, .3, -11.7, 4.8, 3.3), (19.8, 2.1, 23.3, 2.1, 3.3)],
    lamps=[(N, -.7, 2.6, 2.45), (N, -10.0, 4.9, 2.4), (S, 16.9, 4.8, 2.45), (N, -20.7, -2.6, 2.4), (S, 20.2, 2.0, 2.4),
           (N, -.9, 2.6, 8.2), (W_, 8.5, 10.4, 5.2)],
    pipes=[(S, -20.0, -11.6, .1, 11.5), (S, 8.2, -5.8, .1, 10.6), (N, 19.9, 12.6, -.9, 11.5), (N, -8.9, 5.5, .0, 7.9),
           (S, -8.7, -11.6, .1, 11.5)],
    things=[('step', -2.6, -.6, 2.6, 3.6, -.5, .08), ('step', -2.9, -.3, 3.6, 4.2, -.5, .04), ('bench', 1.4, 3.0, 2.75, 3.25, 0, .46),
            ('boardn', 1.9, 2.7, 2.6, 2.69, 1.0, 1.9), ('platen', -.85, -.45, 2.6, 2.63, 1.55, 1.8),
            ('meter', -26.75, -26.5, -6.4, -5.9, .9, 1.6), ('meter', -26.75, -26.5, -5.7, -5.2, .9, 1.6),
            ('meter', 8.55, 9.05, -2.85, -2.6, .9, 1.6)],
)

build = mod(PLAN)
