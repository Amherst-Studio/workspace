"""Echo Hill townhouses, one row of six (toa-16667), Amherst. Family: out/research/east-apartments-family.md.

MEASURED (laser scan): gable ridge 7.85 m over the door grade, pitch .41; six houses about 6.2 m wide from the walls between the
 decks; the middle two set .36 m toward the yard side, the right pair .08 m; deck walls to 2.2 m; grade .1 m in front, 2.3 m lower
 behind. FOUND (listing photos of the complex): see the family file. INFERRED: the decks stand over two-car carports.
MADE UP: yard-side openings, end walls, roof pipes, door colours, brick tone of each house.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_east_apartments_common import *

NAME = 'cloud_east_apartments_block_16667'; IDS = ['toa-16667']
SEAT = {'toa-16667': 1.25}
GROUND = {0: [.90, .84], 1: [.84, -.86], 2: [-.86, -1.11, -1.16, -1.15, -1.16, -1.19, -1.24, -1.35], 3: [-1.35, -.07, .79, .98],
          4: [.98, 1.34, 1.38], 5: [1.38, 1.35], 6: [1.35, 1.27, 1.37, 1.36, 1.57, 1.84], 7: [1.84, 1.22, .90]}
ROW = dict(angle=21.6, cuts=[-18.9, -12.3, -6.17, 0.0, 6.17, 12.27, 19.18],
    step=[(0, 0), (0, 0), (.36, 0), (.36, 0), (.08, -.01), (.08, -.01)],
    front=-8.45, back=2.62, ridge=(7.85, -2.92), pitch=.41, yard=8.4, deck=.28, screen=2.15,
    seat=SEAT['toa-16667'], ground=GROUND,
    brick=['#76402f', '#76402f', BRICK, BRICK, '#824a39', '#824a39'],
    door=[WHITE, '#3f4f43', WHITE, WHITE, '#d8d2c0', WHITE], first=1, pier=.88, style=2,
    vents=[(-16.4, -4.5), (-8.2, -.8), (-4.1, -4.2), (2.2, -.3), (10.8, -.7), (14.1, -4.7)], stack=[],
    ends=([(-6.0, 3.7, .9, 1.2), (-1.0, 1.0, .9, 1.2)], [(-5.2, 3.6, 1.1, 1.3), (.4, -1.5, 1.1, .9)]))

def build(b, lod, m, pieces):
    row(m, b, lod, ROW)
