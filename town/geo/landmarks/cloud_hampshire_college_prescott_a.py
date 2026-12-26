"""Prescott House, a block of student mods of Hampshire College, Amherst, toa-435 (family builder: cloud_hampshire_college_prescott_common.py).

READ (text only): the college's housing page (Prescott House, one and two storey apartment "mods"), www.hampshire.edu/housing/prescott-house ;
 MIT DOME picture records "Prescott House", architect Arrowstreet, dome.mit.edu/handle/1721.3/69169 .
FOUND (pictures, looked at only): steep gabled roofs and upper walls of ribbed silver metal, roofs with standing seams and small hooded vents;
 lower walls of dark brown glazed block laid in a square grid; dark window strips with panels between the floors, painted cream in the 2013
 picture (commons.wikimedia.org/wiki/File:Hampshire_College,_Prescott_House.JPG); red doors; open steel galleries and zigzag steel stairs
 (rust red); low brick annexes with flat terraces and small metal gables.
MEASURED (2015 public laser scan): the three main gables (ridges 15.2 m, 45 degrees, eaves about 11 m), where each south slope stops
 (from 10.8 m down to 7.4 m), the cross roof between the west and middle gable, the south wing (ridge 9.75 m), the flat parts at
 3.2 and 8.7 m, the small mono-pitch on the east annex, the height of the galleries (5.8 m). MEASURED (record): outline, stair places.
INFERRED: that the pictures of the sisters apply to this block (same vocabulary; no picture is labelled with a block), floors of 2.9 m,
 which walls are brick how high, the switchback form of the stairs.
MADE UP: the exact place and size of every window and door, the back (north) side, lamps, downspouts, meters, bench, notice board,
 step stones. The blank name plate by the door stands where the real blocks carry a small sign.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_hampshire_college_prescott_common import *

NAME = 'cloud_hampshire_college_prescott_a'
IDS = ['toa-435']

L0, L1, L2, L3 = 0.0, 2.9, 5.8, 8.7


def M(n, u, v, prof, **k):
    return dict(n=n, u=u, v=v, prof=prof, **k)


def flat(n, u, v, z, **k):
    return M(n, u, v, [(v[0], z), (v[1], z)], **k)


MASSES = [
    # west gable block, its south slope running further down on the east half
    M('a1', (-20.7, -16.0), (3.0, 11.4), [(3.0, 10.7), (7.5, 15.2), (11.4, 11.3)], brick=dict(W=[(8.6, 11.4, 8.7), (3.0, 8.6, 5.8)], S=5.8, N=5.8)),
    M('a2', (-16.0, -11.1), (-0.3, 11.4), [(-0.3, 7.4), (7.5, 15.2), (11.4, 11.3)], brick=dict(S=2.9, N=[(-16.0, -13.4, 5.8), (-13.4, -11.1, 2.9)])),
    flat('abay', (-16.8, -14.8), (11.3, 12.4), 8.7, brick=dict(N=2.9, E=2.9, W=2.9)),
    M('link', (-11.2, -9.5), (-0.3, 6.8), [(-0.3, 7.9), (4.9, 12.9), (6.8, 11.0)], brick=dict(S=2.9, N=2.9)),
    flat('court_w', (-12.2, -9.3), (-4.9, 0.0), 3.2),
    # middle block
    M('b1', (-9.6, -5.0), (-7.2, 5.4), [(-7.2, 8.6), (-5.3, 8.6), (1.5, 15.2), (5.4, 11.3)], brick=dict(S=2.9, W=5.8, E=2.9, N=2.9)),
    M('b2', (-5.0, 4.0), (-2.9, 5.4), [(-2.9, 10.85), (1.5, 15.2), (5.4, 11.3)], cream='S', brick=dict(S=[(-5.0, -3.4, 5.8), (-3.4, 2.4, 0.0), (2.4, 4.0, 5.8)], N=5.8)),
    M('b3', (4.0, 8.4), (-5.7, 5.4), [(-5.7, 8.1), (1.5, 15.2), (5.4, 11.3)], brick=dict(S=5.8, W=5.8, E=2.9, N=2.9)),
    # east block with its terrace
    M('c1', (7.7, 16.0), (-0.7, 12.0), [(-0.7, 8.7), (1.85, 8.7), (8.3, 15.15), (12.0, 11.45)], brick=dict(S=5.8, W=2.9, N=[(7.7, 11.0, 5.8), (11.0, 16.0, 2.9)])),
    M('c2', (16.0, 19.9), (4.0, 12.0), [(4.0, 10.85), (8.3, 15.15), (12.0, 11.45)], brick=dict(E=[(4.0, 7.2, 8.7), (7.2, 12.0, 5.8)], S=5.8, N=5.8)),
    flat('c_low', (15.3, 19.9), (2.8, 4.0), 3.2),
    flat('court_e', (8.4, 11.2), (-5.2, -0.7), 3.2),
    # east annex: flat brick room with a small mono-pitch head
    flat('e1', (19.9, 23.2), (2.1, 8.5), 3.2),
    M('e2', (23.2, 26.0), (2.1, 8.5), [(23.2, 5.6), (23.9, 6.2), (26.0, 4.1)], axis='u', brick=dict(S=2.9, N=2.9, E=2.9, W=2.9)),
    # south wing
    M('d1', (-14.2, -5.0), (-19.0, -11.2), [(-19.0, 5.95), (-15.2, 9.75), (-11.2, 5.75)], brick=2.9),
    M('d2', (-5.0, -2.1), (-19.0, -13.3), [(-19.0, 5.95), (-15.2, 9.75), (-13.3, 7.85)], brick=dict(E=[(-19.0, -16.6, 5.8), (-16.6, -13.3, 2.9)], S=2.9, N=2.9)),
    M('d3', (-9.3, -5.0), (-11.2, -9.0), [(-11.2, 5.75), (-9.0, 3.55)], brick=2.9),
    flat('d_court', (-9.3, -5.0), (-9.0, -7.2), 3.2),
    flat('d_bay', (-16.0, -14.2), (-15.1, -11.2), 3.0),
    flat('d_box', (-11.4, -5.2), (-19.6, -18.7), 5.2, brick=2.9),
]

S, E, N, W_ = 'S', 'E', 'N', 'W'


def strip(side, at, w, z0, z1):
    return (side, 'strip', at, w, z0, z1)


def win(side, at, w, level, h=1.35, sill=.9):
    z = level + sill
    return (side, 'win', at, w, z, z + h)


def door(side, at, level):
    return (side, 'door', at, level)


def glass(side, at, w, level, h=2.1, sill=.35):
    return (side, 'glass', at, w, level + sill, level + sill + h)


OPEN = {
    'a1': [strip(W_, 5.2, 1.3, .7, 11.0), strip(W_, 9.1, 1.2, .7, 8.3), (W_, 'win', 7.5, .8, 11.9, 13.3),
           door(S, -18.6, L2), win(S, -17.0, 1.3, L2), strip(S, -18.0, 2.2, L3 + .5, 10.4), strip(S, -19.0, 1.6, .7, 5.4), door(S, -17.0, L0),
           strip(N, -18.6, 1.8, .7, 11.05)],
    'a2': [strip(S, -13.4, 2.0, .7, 5.4), win(S, -15.2, .9, L1), win(S, -11.9, .9, L1),
           strip(N, -12.9, 1.8, .7, 11.05), ],
    'abay': [win(N, -15.8, 1.6, L1), win(N, -15.8, 1.6, L2)],
    'link': [strip(N, -10.35, 1.3, .7, 10.6)],
    'court_w': [door(S, -10.8, L0), win(W_, -2.5, 1.4, L0)],
    'b1': [glass(S, -7.3, 2.6, L2, 1.7, .7), glass(S, -7.3, 2.6, L1, 1.7, .7), strip(W_, -5.9, 1.2, .7, 8.0), win(E, -5.0, 1.1, L1), win(E, -5.0, 1.1, L2), strip(N, -7.3, 2.0, .7, 11.05)],
    'b2': [door(S, -1.6, L0), glass(S, .3, 2.0, L0, 1.9, .45), win(S, -3.9, 1.0, L0), win(S, 3.2, 1.0, L0),
           glass(S, -2.3, 2.6, L1, 1.7, .6), door(S, .2, L1), win(S, 2.2, 1.2, L1), win(S, -4.3, .9, L1),
           door(S, -3.9, L2), glass(S, -1.4, 2.8, L2, 1.8, .55), door(S, 2.9, L2), win(S, 1.2, 1.1, L2),
           win(S, -2.3, 2.0, L3, 1.1, .55), win(S, 1.9, 2.0, L3, 1.1, .55),
           strip(N, -2.8, 2.0, .7, 11.05), strip(N, 1.9, 2.0, .7, 11.05)],
    'b3': [strip(S, 5.1, 1.5, .7, 7.9), win(S, 7.1, 1.2, L0), win(S, 7.1, 1.2, L2, 1.0), win(W_, -4.3, .9, L2),
           strip(N, 6.4, 1.8, .7, 11.05)],
    'c1': [strip(S, 12.4, 1.8, .7, 8.3), door(S, 14.2, L0), win(S, 14.3, 1.2, L1), win(S, 14.3, 1.2, L2),
           (W_, 'win', 8.3, .8, 12.0, 13.4), strip(W_, 8.0, 1.4, 9.3, 11.3), strip(N, 9.6, 2.0, .7, 11.05), strip(N, 13.8, 2.0, .7, 11.05)],
    'c2': [strip(S, 17.9, 2.6, L1 + .6, 10.5), 
           (E, 'win', 8.3, .8, 12.1, 13.5), strip(E, 6.0, 1.2, L1 + .7, 11.0), win(E, 10.0, 1.1, L2), win(E, 10.0, 1.1, L3, 1.2, .7),
           strip(N, 17.9, 2.0, .7, 11.05)],
    'e1': [door(S, 21.0, L0), win(S, 22.4, .8, L0, .9, 1.3), win(N, 21.5, 1.6, L0)],
    'e2': [win(S, 24.4, 1.1, L0), win(W_, 5.3, 1.6, L1, 1.0, 1.0)],
    'd1': [strip(W_, -15.2, 1.2, 3.6, 8.4), strip(S, -12.6, 1.6, .7, 5.4),
           win(N, -12.0, 1.1, L0), win(N, -12.0, 1.1, L1)],
    'd2': [strip(E, -15.8, 1.2, .7, 8.35), door(E, -14.0, L1), door(E, -17.8, L0), win(S, -3.6, 1.1, L0), win(S, -3.6, 1.1, L1)],
    'd_bay': [win(W_, -13.2, 1.8, L0)],
    'd_box': [win(S, -9.9, 1.3, L0), strip(S, -6.7, 1.5, .7, 5.0)],
}

WALKS = [(-5.0, -3.7, -11.3, -3.9, L2, 'EW'), (-5.0, 4.2, -3.9, -2.9, L2, 'S'), (2.9, 4.2, -8.2, -3.9, L2, 'EWS'),
         (-21.3, -16.0, 1.2, 3.0, L2, 'SW'), (15.3, 17.2, -1.5, 2.8, L2, 'SE'), (-3.7, 2.9, -3.9, -2.9, L1, 'Sx')]

STAIRS = [((-3.6, -8.6), (-.2, -8.6), L2, L1, 1.1), ((-.2, -7.4), (-3.6, -7.4), L1, L0, 1.1),          # court, against the long gallery
          ((4.2, -7.65), (7.4, -7.65), L2, L1, 1.1), ((7.4, -6.5), (4.3, -6.5), L1, L0, 1.0),          # record stair by the middle block
          ((-21.3, 1.75), (-24.4, 1.75), L2, L1, 1.1), ((-24.4, .55), (-21.3, .55), L1, L0, 1.1),      # west end
          ((17.2, -1.0), (20.0, -1.0), L2, L1, 1.0), ((20.0, .15), (17.2, .15), L1, L0, 1.0),          # east end
          ((-2.1, -13.9), (.7, -13.9), L1, L0, 1.0)]                                                    # south wing door

PLAN = dict(
    angle=32.6, brick=2.9, seed=1, masses=MASSES, open=OPEN, walks=WALKS, stairs=STAIRS,
    vents=[('a1', -19.3, 5.2), ('a2', -13.6, 4.2), ('a2', -12.6, 9.3), ('b1', -7.6, -1.0), ('b2', -1.8, -.2), ('b2', 2.4, 3.4), ('b3', 6.4, -2.0),
           ('c1', 10.2, 5.2), ('c1', 13.8, 10.0), ('c2', 17.8, 6.2), ('d1', -10.0, -13.2)],
    rails=[(8.0, -.6, 15.3, -.6, 8.7), (8.0, -.6, 8.0, 1.6, 8.7), (-9.5, -7.1, -5.1, -7.1, 8.6), (-12.1, -4.8, -9.4, -4.8, 3.2),
           (-12.1, -4.8, -12.1, -.4, 3.2), (8.5, -5.1, 11.1, -5.1, 3.2), (11.1, -5.1, 11.1, -.8, 3.2), (-15.9, -15.0, -15.9, -11.3, 3.0),
           (20.0, 2.2, 23.1, 2.2, 3.2)],
    lamps=[(S, -.7, -2.9, 2.45), (S, 13.3, -.7, 2.45), (S, -11.7, -4.9, 2.35), (E, -2.1, -18.6, 2.45), (S, 21.7, 2.1, 2.45),
           (S, -17.9, 3.0, 2.45), (S, -1.6, -2.9, 8.2)],
    pipes=[(S, -5.1, -7.2, .1, 8.4), (N, -20.5, 11.4, .1, 11.1), (N, 19.7, 12.0, .1, 11.2), (N, -.5, 5.4, .1, 11.1), (S, -13.9, -19.0, .1, 5.8)],
    things=[('step', -2.6, -.6, -3.9, -2.9, -.5, .09), ('step', -3.0, -.2, -4.5, -3.9, -.5, .05),
            ('bench', 1.7, 3.7, -3.55, -3.05, 0, .46), ('board', 1.6, 2.5, -2.99, -2.9, 1.0, 1.9),
            ('meter', -20.95, -20.7, 7.2, 7.7, .9, 1.6), ('meter', -20.95, -20.7, 7.9, 8.4, .9, 1.6),
            ('meter', 19.9, 20.15, 9.4, 9.9, .9, 1.6),
            ('plate', -.85, -.45, -2.93, -2.9, 1.55, 1.8)],            # the small name plate, left blank
)

build = mod(PLAN)
