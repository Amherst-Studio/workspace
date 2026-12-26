"""Echo Hill townhouses, one row of eight (toa-16548), Amherst. Family: out/research/east-apartments-family.md.

MEASURED (laser scan): gable ridge 9.02 m over the scan's zero, pitch .41; main floor 1.6, grade 1.6 at the doors (southeast)
 and about -.6 in the yard; eight houses 4.6 to 5.1 m wide between the deck walls, in pairs with small shifts across the row;
 decks at 1.93 with walls between them. brick fire walls .25 to .45 m over the roof between the pairs. FOUND (listing photos of the complex): the family look. INFERRED: carports under the
 decks. MADE UP: yard-side openings, end walls, roof pipes, door colours.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloud_east_apartments_common import *
from cloud_east_apartments_block_16565 import firewalls

NAME = 'cloud_east_apartments_block_16548'; IDS = ['toa-16548']
SEAT = {'toa-16548': -0.75}
GROUND = {0: [-1.32, -1.33, -1.34, -1.35, -1.35, -1.33, -1.25, -1.15], 1: [-1.15, -0.68, 0.15, 0.85], 2: [0.85, 0.83, 0.88, 0.87, 0.81, 0.83, 0.96, 0.85], 3: [0.85, 0.43, -0.66, -1.32]}
ROW = dict(angle=53.0, cuts=[-19.75, -15.05, -10.1, -5.1, -.1, 4.9, 9.8, 14.65, 19.6], floor=1.6, narrow=True,
    step=[(-.25, 0), (-.25, 0), (-.05, 0), (-.05, 0), (.12, 0), (.12, 0), (.27, 0), (.27, 0)],
    front=-7.9, back=1.95, ridge=(9.0, -3.06), pitch=.41, yard=8.3, deck=1.93, screen=3.75,
    brick=['#774235', '#774235', BRICK, BRICK, '#804738', '#804738', BRICK2, BRICK2],
    door=[WHITE, WHITE, '#6b3a35', WHITE, WHITE, '#d9dcd9', WHITE, WHITE], first=1, style=1, pier=.9,
    vents=[(-17.4, -1.2), (-12.6, -5.0), (-7.4, -1.0), (-2.4, -4.6), (2.6, -.9), (7.4, -4.8), (12.4, -.8), (17.2, -4.4)],
    ends=([(-5.4, 5.25, .9, 1.3), (-.4, 2.6, .9, 1.2)], [(-.8, 5.25, .9, 1.3), (.3, .35, 1.0, .9)]),
    seat=SEAT['toa-16548'], ground=GROUND)

def build(b, lod, m, pieces):
    row(m, b, lod, ROW)
    firewalls(m, ROW, lod, {1: .3, 3: .4, 5: .42, 7: .38})
