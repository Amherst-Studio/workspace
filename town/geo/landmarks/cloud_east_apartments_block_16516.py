"""Echo Hill townhouses, one row of six (toa-16516), Amherst. Family: out/research/east-apartments-family.md.

MEASURED (laser scan): gable ridge 9.19 m over the scan's zero, pitch .415; main floor 1.56, grade 1.6 at the doors (east) and
 about -.6 in the yard; six houses 5.9 to 6.3 m wide, the middle pair set .42 m toward the yard; decks at 1.96 with walls between.
 brick fire walls .25 to .45 m over the roof between the pairs. FOUND (listing photos of the complex): the family look. INFERRED: carports under the decks. MADE UP: yard-side openings, end
 walls, roof pipes, door colours.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_east_apartments_common import *
from cloud_east_apartments_block_16565 import firewalls

NAME = 'cloud_east_apartments_block_16516'; IDS = ['toa-16516']
SEAT = {'toa-16516': -0.75}
GROUND = {0: [-1.32, -1.30, -1.32], 1: [-1.32, -1.35], 2: [-1.35, -1.36, -1.29, -1.10, -0.86], 3: [-0.86, -0.53, -0.31, -0.18], 4: [-0.18, 0.64, 0.91], 5: [0.91, 0.90], 6: [0.90, 0.87, 0.90, 0.90, 0.73], 7: [0.73, 0.31, -0.74, -1.32]}
ROW = dict(angle=87.6, cuts=[-18.45, -12.5, -6.3, -.1, 6.05, 12.2, 18.45], floor=1.56,
    step=[(0, 0), (0, 0), (.42, 0), (.42, 0), (0, 0), (0, 0)],
    front=-8.42, back=2.34, ridge=(9.17, -3.16), pitch=.415, yard=8.3, deck=1.96, screen=3.75,
    brick=['#804738', '#804738', BRICK2, BRICK2, BRICK, BRICK],
    door=[WHITE, '#3f4f5c', WHITE, WHITE, '#d9dcd9', WHITE], first=1, style=2, pier=.85,
    vents=[(-15.0, -5.4), (-9.6, -1.1), (-3.0, -4.6), (3.0, -.7), (9.4, -5.3), (15.6, -1.2)],
    ends=([(-.8, 5.25, .9, 1.3), (-5.8, 2.6, .9, 1.2)], [(-5.4, 5.25, .9, 1.3), (-.2, 2.6, 1.0, 1.2)]),
    seat=SEAT['toa-16516'], ground=GROUND)

def build(b, lod, m, pieces):
    row(m, b, lod, ROW)
    firewalls(m, ROW, lod, {1: .42, 3: .45, 5: .45})
