"""Echo Hill townhouses, one row of six (toa-16652), Amherst. Family: out/research/east-apartments-family.md.

MEASURED (laser scan): gable ridge 7.78 m over the main floor, pitch .41, eaves 5.4 m; six houses 6.2 to 6.7 m wide from the walls
 between the decks; the middle two set .42 m toward the yard side; decks 6 m deep with walls to 2.05 m; grade .1 m in front,
 2.4 m lower behind. FOUND (listing photos of the complex): dark red brick, arched recessed doors, tall window bays, chimney piers.
INFERRED: the decks stand over two-car carports. MADE UP: yard-side openings, end walls, roof pipes.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_east_apartments_common import *

NAME = 'cloud_east_apartments_block_16652'; IDS = ['toa-16652']
SEAT = {'toa-16652': 1.2}
GROUND = {0: [.20, .16], 1: [.16, -1.20], 2: [-1.20, -1.30, -1.34, -1.35, -1.35, -1.35, -1.31, -1.19], 3: [-1.19, .45, 1.11, 1.30],
          4: [1.30, 1.22, 1.24], 5: [1.24, 1.23], 6: [1.23, 1.16, 1.25, 1.17, 1.24, 1.32], 7: [1.32, 1.10, .20]}
ROW = dict(angle=46.1, cuts=[-18.95, -12.45, -6.2, 0.0, 6.2, 12.45, 19.05],
    step=[(0, 0), (0, 0), (.42, 0), (.42, 0), (0, 0), (0, 0)],
    front=-8.45, back=2.62, ridge=(7.78, -2.9), pitch=.41, yard=8.4, deck=.2, screen=2.0,
    seat=SEAT['toa-16652'], ground=GROUND,
    brick=[BRICK, BRICK, '#804738', '#804738', '#774235', '#774235'],
    door=[WHITE, WHITE, WHITE, '#d9dcd9', WHITE, '#6b3a35'], first=0, pier=.95,
    vents=[(-15.2, -.9), (-9.3, -4.6), (-2.6, -.4), (3.4, -4.3), (9.6, -.9), (15.8, -4.6)], stack=[],
    ends=([(-5.6, 3.6, .9, 1.3), (.2, -1.45, 1.1, .9)], [(-.6, 3.6, .9, 1.3), (-5.9, 1.0, .9, 1.2)]))

def build(b, lod, m, pieces):
    row(m, b, lod, ROW)
