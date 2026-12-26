"""Echo Hill townhouses, one row of six (toa-16505), Amherst. Family: out/research/east-apartments-family.md.

MEASURED (laser scan): gable ridge 8.55 m over the scan's zero, pitch .41; main floor 1.1, grade 1.15 at the doors (north) and
 about -.95 in the yard (south); six houses 4.8 to 5 m wide in pairs, set across the row by up to .3 m; decks at 1.49 with walls
 between. brick fire walls .25 to .45 m over the roof between the pairs. FOUND (listing photos of the complex): the family look. INFERRED: carports under the decks. MADE UP: yard-side openings,
 end walls, roof pipes, door colours.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_east_apartments_common import *
from cloud_east_apartments_block_16565 import firewalls

NAME = 'cloud_east_apartments_block_16505'; IDS = ['toa-16505']
SEAT = {'toa-16505': -0.4}
GROUND = {0: [-1.33, -1.35], 1: [-1.35, -1.35], 2: [-1.35, -1.35, -1.31, -1.23, -1.13], 3: [-1.13, -0.66, 0.68, 0.96], 4: [0.96, 0.76, 0.75, 0.72], 5: [0.72, 0.77], 6: [0.77, 0.55, -0.04], 7: [-0.04, -0.25, -0.99, -1.33]}
ROW = dict(angle=178.7, cuts=[-14.75, -9.7, -4.8, .1, 5.1, 10.1, 14.95], floor=1.1, narrow=True,
    step=[(0, 0), (0, 0), (.24, 0), (.24, 0), (-.3, 0), (-.3, 0)],
    front=-8.1, back=1.8, ridge=(8.56, -3.14), pitch=.41, yard=8.25, deck=1.49, screen=3.3,
    brick=[BRICK, BRICK, '#804738', '#804738', BRICK2, BRICK2],
    door=[WHITE, WHITE, '#6b3a35', WHITE, WHITE, '#d9dcd9'], first=0, style=4, pier=.9,
    vents=[(-12.4, -1.0), (-7.2, -5.2), (-2.2, -.8), (2.8, -5.0), (7.6, -1.3), (12.4, -4.6)],
    ends=([(-5.4, 4.8, .9, 1.3), (-.6, 2.2, .9, 1.2)], [(-.8, 4.8, .9, 1.3), (-5.6, 2.2, .9, 1.2), (.2, -.1, 1.0, .8)]),
    seat=SEAT['toa-16505'], ground=GROUND)

def build(b, lod, m, pieces):
    row(m, b, lod, ROW)
    firewalls(m, ROW, lod, {1: .4, 3: .37, 5: .4})
