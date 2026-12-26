"""Echo Hill townhouses, one row of six (toa-16621), Amherst. Family: out/research/east-apartments-family.md.

MEASURED (laser scan): gable ridge 9.37 m over the scan's zero, pitch .415; main floor 1.62, grade 1.6 at the doors (southeast)
 and about -.8 in the yard; six houses about 6.2 m wide, the middle pair set .4 m toward the yard; decks at 1.67 with walls
 between. FOUND (listing photos of the complex): the family look. INFERRED: carports under the decks. MADE UP: yard-side openings,
 end walls, roof pipes, door colours.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_east_apartments_common import *

NAME = 'cloud_east_apartments_block_16621'; IDS = ['toa-16621']
SEAT = {'toa-16621': -0.55}
GROUND = {0: [-0.54, -0.50], 1: [-0.50, -1.29], 2: [-1.29, -1.32, -1.34, -1.35, -1.35, -1.34, -1.29, -1.14], 3: [-1.14, -0.06, 0.78, 0.47], 4: [0.47, 1.12, 1.19, 1.10, 1.08, 1.04, 1.05, 1.02], 5: [1.02, 0.65, -0.54]}
ROW = dict(angle=50.9, cuts=[-18.7, -12.5, -6.3, -.3, 6.0, 12.2, 18.75], floor=1.62,
    step=[(0, 0), (0, 0), (.4, 0), (.4, 0), (0, 0), (0, 0)],
    front=-7.95, back=2.85, ridge=(9.37, -2.7), pitch=.415, yard=8.3, deck=1.67, screen=3.5,
    brick=['#774235', '#774235', BRICK, BRICK, '#804738', '#804738'],
    door=['#d9dcd9', WHITE, WHITE, '#3f4f5c', WHITE, WHITE], first=0, style=5, pier=1.0,
    vents=[(-15.8, -.8), (-9.0, -4.8), (-3.6, -.9), (2.6, -4.5), (9.4, -1.1), (15.2, -5.2)],
    ends=([(-.2, 5.22, .9, 1.3), (-5.6, 2.55, 1.0, 1.2), (1.2, .2, 1.0, .9)], [(-5.2, 5.22, .9, 1.3), (-.4, 2.55, .9, 1.2)]),
    seat=SEAT['toa-16621'], ground=GROUND)

def build(b, lod, m, pieces):
    row(m, b, lod, ROW)
