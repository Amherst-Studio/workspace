"""Echo Hill townhouses, one row of six (toa-16673), Amherst. Family: out/research/east-apartments-family.md.

MEASURED (laser scan): gable ridge 7.66 m over the door grade, pitch .41; six houses about 6.2 m wide; the middle pair set .25 m
 toward the yard, the right pair .24 m to the entrance side; no fire walls over the roof; deck walls to 2.0 m; grade at the doors
 level, 2.3 m lower behind. Trees hang over both ends of the row (most over the right end) and are not modelled.
FOUND (listing photos of the complex): see the family file. INFERRED: the decks stand over two-car carports.
MADE UP: yard-side openings, end walls, roof pipes, door colours, brick tone of each house.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_east_apartments_common import *

NAME = 'cloud_east_apartments_block_16673'; IDS = ['toa-16673']
SEAT = {'toa-16673': 1.0}
RAISED = .99                                    # the ground file's "raised", added back to its rows
GROUND = {k: [round(z + RAISED, 2) for z in row_] for k, row_ in {0: [.25, -.06, -.49, -1.50], 1: [-1.50, -2.28, -2.25],
          2: [-2.25, -2.34], 3: [-2.34, -2.29, -2.31, -2.19, -2.08], 4: [-2.08, -.84, -.34, -.05],
          5: [-.05, .00, -.03, -.01, .03, .05, .02, .25]}.items()}
ROW = dict(angle=50.1, cuts=[-18.5, -12.45, -6.25, -.2, 5.97, 12.15, 18.71],
    step=[(0, 0), (0, 0), (.25, 0), (.25, 0), (-.24, 0), (-.24, 0)],
    front=-8.4, back=2.72, ridge=(7.66, -2.7), pitch=.41, yard=8.4, deck=.12, screen=1.95, floor=-.12,   # low eaves: windows a bit lower
    seat=SEAT['toa-16673'], ground=GROUND,
    brick=['#824939', '#824939', '#75402f', '#75402f', BRICK, BRICK],
    door=[WHITE, WHITE, '#d8d2c0', WHITE, '#4a5563', '#d9dcd9'], first=1, pier=.93, style=5,
    vents=[(-15.8, -.4), (-9.6, -.6), (-3.1, -4.2), (1.9, -.3), (8.8, -4.5), (15.2, -.8)], stack=[],
    ends=([(-5.1, 3.5, 1.1, 1.3), (-1.2, -1.45, 1.1, .9)], [(-5.8, 3.5, .9, 1.2), (.0, 3.5, .9, 1.2), (-5.8, 1.0, .9, 1.2)]))

def build(b, lod, m, pieces):
    row(m, b, lod, ROW)
