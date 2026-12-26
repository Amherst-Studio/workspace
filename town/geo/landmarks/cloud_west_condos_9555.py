"""Amity Place condominium, Amherst, built 1985: the row of five units with a long garage across each end (toa-9555).
MEASURED (scan/toa-9555.npz): row turned 3.5 degrees; ridge 9.55 m, roof pitch 0.72, eaves 5.1 to 5.8 m; five front gables 7.2 m, 5.15 m
apart; five back bays; four chimneys to 10.4 m; north garage ridge 4.8 m with eaves 3.1 (doors) and 1.6 (toward the row), south garage
ridge 6.25 m with eaves 4.4 (doors) and 2.9, each with a small gable toward the row; small gabled bay on the east end of the south
garage; ground.
FOUND (see cloud_west_condos_rows_common.py and out/research/toa-9555.md): tan clapboard with grey-blue trim (winter aerial view of this
row, sunlit photographs of the same scheme next door), the form of bays, gables, windows, doors, patios, chimneys and garages.
INFERRED: five garage doors in each garage; five front doors, two of them in the wide notch.
MADE UP: everything that differs between the units (curtains, plants, chairs, grill, wreaths), the window in the small bay.
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_west_condos_rows_common import *

NAME, IDS = 'cloud_west_condos_9555', ['toa-9555']
SEAT = {'toa-9555': -.36}

P = dict(col=TAN, xr=-.1, zr=9.55, k=.72, Y=(-12.55, 13.3), front=(-5.5, -6.5), back=(5.1, 6.1), eave_z=5.45, gable_z=7.2,
         fbays=[(-12.55, -9.2), (-6.0, -2.1), (-.8, 3.0), (4.4, 8.2), (9.6, 12.75)],
         bbays=[(-11.7, -8.8), (-6.5, -3.5), (-1.3, 1.7), (3.8, 6.8), (8.9, 12.0)],
         doors=[-8.45, -6.75, -1.45, 3.7, 8.9], storm=True,
         ground_front=[(-12.5, .3), (-8, .27), (-4, .16), (1, .12), (6, .1), (13, .03)],
         ground_back=[(-12, .1), (-5, .13), (4, .13), (13, .11)],
         chimneys=[(1.35, -7.9, 10.4), (1.35, -1.6, 10.4), (1.35, 3.6, 10.4), (1.35, 8.75, 10.4)],
         skylights=[(3.1, -9.9), (3.0, -4.3), (3.2, 1.1), (3.0, 6.1), (3.1, 11.0)],
         end_wins=(False, True))

# north garage: doors to the north, its own frame runs from the east end to the west
NORTH = dict(at=(9.6, 20.3), yaw=math.pi, L=19.0, D=7.5, rt=2.5, zr=4.8, zf=3.1, zb=1.62,
             ground=((-.45, -.8), (.1, -.1)), doors=[(2.1+3.7*i, 2.75) for i in range(5)], cross=(8.8, 2.9, 3.7, 1), ends=(False, False))
SOUTH = dict(at=(-9.4, -20.1), yaw=0, L=19.0, D=7.7, rt=2.7, zr=6.2, zf=4.42, zb=2.8,
             ground=((.55, .5), (.05, .25)), doors=[(2.1+3.7*i, 2.75) for i in range(5)], cross=(8.9, 2.6, 4.9, 1), ends=(True, False))

def bump(m, lod):
    """The small gabled bay on the east end of the south garage."""
    C = P['col']
    for p0, p1, top, wins in (((9.6, -19.5), (10.8, -19.5), 3.3, []), ((10.8, -15.3), (9.6, -15.3), 3.3, []),
                              ((10.8, -19.5), (10.8, -15.3), [(0, 3.3), (2.1, 4.15), (4.2, 3.3)], [(1.55, 2.65, 1.45, 2.65)])):
        done(m, wall(m, p0, p1, -.3, top, C, lod, wins=wins, k=5))
    for a, b in ((( -19.75, 3.3), (-17.4, 4.22)), ((-17.4, 4.22), (-15.05, 3.3))):
        slab(m, [(9.45, a[0], a[1]), (11.05, a[0], a[1]), (11.05, b[0], b[1]), (9.45, b[0], b[1])], C['roof'], lod, edge=C['trim'])

def build(b, lod, m, pieces):
    r = Mesh()
    row(r, lod, P)
    patios(r, lod, P)
    front_garden(r, lod, P)
    garage(r, lod, NORTH, P['col'])
    garage(r, lod, SOUTH, P['col'])
    bump(r, lod)
    turned(m, r, 3.5)
