"""Amity Place condominium, Amherst, built 1985: the row of five units east of the drive, one long garage at its north end (toa-9701).
MEASURED (scan/toa-9701.npz): row turned 3.1 degrees; ridge 9.85 m, roof pitch 0.72; five front gables about 7.3 m and five back bays;
four chimneys to 9.1 m far down the back slope; lower gabled pieces on both ends (ridge 5.9 to 6.0 m); garage ridge 4.65 m with a long
slope to the back; ground, lower by 1.5 m on the drive side of the garage.
FOUND (see cloud_west_condos_rows_common.py and out/research/toa-9701.md): sage clapboard, white trim, red front doors, bays, gables,
windows, patios, chimneys, garages, front gardens with white lattice fences and timber steps along the drive (aerial drone views with the
garages labelled and ground views of this pair of rows; which of the two rows a ground view shows is not certain).
INFERRED: six garage doors; five front doors, two in the wide notch; the retaining wall along this row where the ground falls.
MADE UP: everything that differs between the units, the windows of the end pieces.
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_west_condos_rows_common import *

NAME, IDS = 'cloud_west_condos_9701', ['toa-9701']
SEAT = {'toa-9701': -.5}

P = dict(col=SAGE, xr=1.5, zr=9.85, k=.72, Y=(-20.7, 4.85), front=(-3.45, -4.4), back=(6.9, 8.1), eave_z=5.8, gable_z=7.35,
         fbays=[(-20.7, -16.9), (-15.6, -11.7), (-10.5, -6.5), (-5.2, -1.4), (1.8, 4.85)],
         bbays=[(-19.4, -16.4), (-14.3, -11.3), (-9.0, -6.1), (-3.9, -.8), (1.3, 4.4)],
         doors=[-16.25, -11.1, -5.85, -.6, 1.0], storm=False,
         ground_front=[(-21, .5), (-8, .58), (5, .6)], ground_back=[(-21, .56), (5, .54)],
         chimneys=[(5.75, -16.2, 9.1), (5.75, -10.8, 9.1), (5.75, -5.5, 9.1), (5.75, .2, 9.1)],
         skylights=[(3.7, -18.0), (3.7, -12.7), (3.7, -7.6), (3.7, -2.4), (3.7, 2.8)],
         end_wins=(False, False), skirt=.8)

GARAGE = dict(at=(-7.8, 29.0), yaw=-math.pi/2, L=24.2, D=7.25, rt=2.8, zr=4.65, zf=3.05, zb=1.45,
              ground=((-.97, -.97), (.15, .15)), doors=[(2.1+4.0*i, 2.8) for i in range(6)], ends=(False, False))

def build(b, lod, m, pieces):
    r = Mesh()
    row(r, lod, P)
    patios(r, lod, P)
    front_garden(r, lod, P)
    garage(r, lod, GARAGE, P['col'])
    end_piece(r, lod, P['col'], (-.48, 6.3), (4.85, 10.3), 2.9, 5.9, 3.5, .2, (1.1, 4.5, 1.1))
    end_piece(r, lod, P['col'], (-.85, 6.5), (-20.7, -25.3), 2.8, 6.0, 3.4, .5, (1.4, 4.1, 1.1))
    front_fence(r, lod, P['col'], -7.15, [(-20.4, -17.0), (-15.5, -11.8), (-10.4, -6.6), (-5.1, -1.3), (1.9, 4.2)],
                lambda y: .56, low=-.45)
    turned(m, r, 3.1)
