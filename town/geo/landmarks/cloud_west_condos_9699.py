"""Amity Place condominium, Amherst, built 1985: the row of three units west of the drive, one long garage at its north end (toa-9699).
MEASURED (scan/toa-9699.npz): row turned 183.4 degrees (front to the east); ridge 9.75 m, roof pitch 0.7; three front gables about 7.25 m
and three back bays; two chimneys to 9.7 m low on the back slope; lower gabled pieces on both ends (ridge 6.0 m); garage ridge 5.45 m with
a long slope to the back; ground.
FOUND (see cloud_west_condos_rows_common.py and out/research/toa-9699.md): sage clapboard, white trim, red front doors, bays, gables,
windows, patios, chimneys, garages, white lattice fences along the front gardens (views of this pair of rows; which of the two rows a
ground view shows is not certain).
INFERRED: six garage doors; three front doors, two in the wide notch.
MADE UP: everything that differs between the units, the windows of the end pieces.
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_west_condos_rows_common import *

NAME, IDS = 'cloud_west_condos_9699', ['toa-9699']
SEAT = {'toa-9699': -.47}

P = dict(col=SAGE, xr=2.25, zr=9.75, k=.7, Y=(-.45, 15.35), front=(-3.0, -4.1), back=(7.45, 8.55), eave_z=5.6, gable_z=7.25,
         fbays=[(-.45, 3.2), (4.5, 8.4), (11.6, 15.35)],
         bbays=[(.8, 3.8), (5.9, 9.0), (11.0, 14.0)],
         doors=[3.85, 9.1, 10.9], storm=False,
         ground_front=[(-1, .08), (8, .1), (16, .1)], ground_back=[(-1, .75), (8, .75), (16, .7)],
         chimneys=[(6.4, 4.8, 9.7), (6.4, 10.25, 9.7)],
         skylights=[(4.4, 2.0), (4.4, 7.2), (4.4, 12.6)],
         end_wins=(False, False), skirt=.8)

GARAGE = dict(at=(-7.5, -.5), yaw=-math.pi/2, L=22.3, D=7.55, rt=2.5, zr=5.45, zf=3.65, zb=1.9,
              ground=((.0, .0), (.73, .73)), doors=[(1.95+3.7*i, 2.75) for i in range(6)], ends=(False, False))

def build(b, lod, m, pieces):
    r = Mesh()
    row(r, lod, P)
    patios(r, lod, P)
    front_garden(r, lod, P)
    garage(r, lod, GARAGE, P['col'])
    end_piece(r, lod, P['col'], (-.4, 6.8), (15.35, 20.1), 3.1, 6.0, 3.4, .4, (1.8, 4.5, 1.0))
    end_piece(r, lod, P['col'], (.12, 6.85), (-.45, -5.3), 3.1, 6.0, 3.4, .4)
    front_fence(r, lod, P['col'], -6.3, [(.1, 3.0), (4.7, 8.2), (11.8, 15.0)], lambda y: .1)
    turned(m, r, 183.4)
